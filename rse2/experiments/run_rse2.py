#!/usr/bin/env python3
"""RSE-2 frozen runner: 10 seeds, LogicCirc + Grid transfer, preregistered arms."""
import sys, json, time, hashlib, random, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'engine'))
from domains import LOGIC_CIRC_DOMAIN, GRID_2D_DOMAIN
from base_v13_engine import (discover_algebraic_laws, mine_improved_library, synthesize_task,
    MetaEvaluator, hand_macro_library, hand_algebraic_knowledge)
from rse2_engine import (BoolTask, synthesize_bool_bitpack, synthesize_bool_mitm,
    make_synthetic_ambiguity_pools, fit_linear, select_first, select_mdl, select_meta,
    eval_candidate_hidden, ast_to_str, discover_bool_laws)

SEEDS=list(range(141,151))
OP_BUDGET=3000
POOL_LIMIT=8

def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def eval_bool_arm(dom, task, arm, alg, op_budget, selector='first', use_mitm=False):
    t0=time.process_time()
    if use_mitm:
        pool, ops, _, nodes = synthesize_bool_mitm(dom, task, op_budget, alg=alg, pool_limit=POOL_LIMIT, max_cost=3)
    else:
        pool, ops, _, nodes = synthesize_bool_bitpack(dom, task, op_budget, alg=alg, pool_limit=POOL_LIMIT, collect_target_pool=True, max_cost=5)
    if selector=='mdl': cand=select_mdl(pool)
    elif callable(selector): cand=selector(pool)
    else: cand=select_first(pool)
    train_ok=False; hidden_ok=False
    if cand is not None:
        tenvs=[e for e,_ in task.train]; tys=tuple(y for _,y in task.train)
        tp,_=dom.eval_batch(cand,tenvs,None); train_ok=(tp==tys)
        hidden_ok=eval_candidate_hidden(dom,cand,task)
    status=1 if (train_ok and hidden_ok) else (-1 if train_ok else 0)
    return {'task_id':task.task_id,'family':task.family,'source':task.source,'status':status,
            'train_ok':train_ok,'hidden_ok':hidden_ok,'program':ast_to_str(cand) if cand else None,
            'pool_size':len(pool),'ops':ops,'cpu_s':time.process_time()-t0,'nodes':nodes,'arm':arm}

def summarize(rows, arm, seed, domain):
    n=len(rows); solved=sum(1 for r in rows if r['status']==1); wrong=sum(1 for r in rows if r['status']==-1)
    return {'domain':domain,'arm':arm,'seed':seed,'n':n,'solved':solved,'wrong':wrong,
            'solve_rate':solved/n,'wrong_rate':wrong/n,
            'mean_pool':sum(r['pool_size'] for r in rows)/n,
            'ops':sum(r['ops'] for r in rows),'cpu_s':sum(r['cpu_s'] for r in rows),
            'nodes':sum(r['nodes'] for r in rows)}

def main():
    raw=ROOT/'raw'; raw.mkdir(exist_ok=True)
    rowf=(raw/'rse2_rows.jsonl').open('w')
    sumf=(raw/'rse2_seed_summaries.jsonl').open('w')
    provf=(raw/'rse2_provenance.jsonl').open('w')
    meta_by_seed={}
    t0w=time.monotonic()
    for seed in SEEDS:
        st=time.process_time()
        dom=LOGIC_CIRC_DOMAIN
        alg=discover_bool_laws(dom)
        learn,test_proc=dom.generate_procedural(seed=seed,n_per_fam=2)
        test=test_proc+dom.hand_authored_tasks()
        # calibration instruments: 40 synthetic tasks, NO hidden test involvement
        cal=make_synthetic_ambiguity_pools(dom,alg,n_tasks=40,pool_limit=POOL_LIMIT,op_budget=1200,seed=seed)
        weights,obj=fit_linear(cal['records'],seed=seed)
        meta_by_seed[seed]=weights
        # arms
        arms=[]
        for task in test:
            # V13-style baseline: bitpack bottom-up no-alg? use original V13 first-fit (OE on). We emulate with alg+firstfit over target pool=1
            arms.append(eval_bool_arm(dom,task,'LC_BASE_FIRSTFIT',alg,OP_BUDGET,selector='first',use_mitm=False))
            # bitpack MM search (first-fit)
            arms.append(eval_bool_arm(dom,task,'LC_BITPACK_MM',alg,OP_BUDGET,selector='first',use_mitm=True))
            # bitpack MM + mdl
            arms.append(eval_bool_arm(dom,task,'LC_BITPACK_MM_MDL',alg,OP_BUDGET,selector='mdl',use_mitm=True))
            # bitpack MM + synthetic-ambiguity meta-evaluator
            arms.append(eval_bool_arm(dom,task,'LC_BITPACK_MM_META',alg,OP_BUDGET,selector=lambda p: select_meta(p,weights),use_mitm=True))
            # bitpack bottom-up + meta (ablation: search vs meta)
            arms.append(eval_bool_arm(dom,task,'LC_BITPACK_BU_META',alg,OP_BUDGET,selector=lambda p: select_meta(p,weights),use_mitm=False))
        for r in arms:
            r['seed']=seed; r['domain']='LogicCircDSL'
            rowf.write(json.dumps(r)+'\n')
        for arm in ['LC_BASE_FIRSTFIT','LC_BITPACK_MM','LC_BITPACK_MM_MDL','LC_BITPACK_MM_META','LC_BITPACK_BU_META']:
            sumf.write(json.dumps(summarize([r for r in arms if r['arm']==arm],arm,seed,'LogicCircDSL'))+'\n')
        # Grid transfer: use V13 engine on Grid with alg/lib; compare V13 firstfit vs MDL (no Grid hidden leakage).
        gd=GRID_2D_DOMAIN
        g_learn,g_test_proc=gd.generate_procedural(seed=seed,n_per_fam=2)
        g_test=g_test_proc+gd.hand_authored_tasks()
        g_alg=discover_algebraic_laws(gd)
        g_lib,_=mine_improved_library(gd,g_learn,OP_BUDGET,g_alg,evaluator=None,prefix='m_g',max_unary=3,max_binary=2,use_inverses=True)
        g_rows=[]
        for task in g_test:
            # V13 firstfit (pool limit1)
            r=synthesize_task(gd,task,OP_BUDGET,g_alg,g_lib,MetaEvaluator(mode='first_fit',pool_limit=1,adaptive_pool=False),True,True)
            g_rows.append({'task_id':task.task_id,'family':task.family,'source':task.source,'status':r.status,'train_ok':r.train_ok,'hidden_ok':r.hidden_ok,
                           'program':r.program_str,'pool_size':r.pool_size,'ops':r.search_ops,'cpu_s':r.search_cpu_s,'nodes':0,'arm':'GD_V13_FIRSTFIT'})
            # inherited MDL selector (no training needed), target pool preserved (from V13 fork engine in base? base_v13 is original V13 no target fix; use pool_limit=8 on original V13 -> target collapsed mostly)
            r2=synthesize_task(gd,task,OP_BUDGET,g_alg,g_lib,MetaEvaluator(mode='hand_mdl',pool_limit=POOL_LIMIT,adaptive_pool=False),True,True)
            g_rows.append({'task_id':task.task_id,'family':task.family,'source':task.source,'status':r2.status,'train_ok':r2.train_ok,'hidden_ok':r2.hidden_ok,
                           'program':r2.program_str,'pool_size':r2.pool_size,'ops':r2.search_ops,'cpu_s':r2.search_cpu_s,'nodes':0,'arm':'GD_MDL_TRANSFER'})
        for r in g_rows:
            r['seed']=seed; r['domain']='Grid2DDSL'; rowf.write(json.dumps(r)+'\n')
        for arm in ['GD_V13_FIRSTFIT','GD_MDL_TRANSFER']:
            sumf.write(json.dumps(summarize([r for r in g_rows if r['arm']==arm],arm,seed,'Grid2DDSL'))+'\n')
        provf.write(json.dumps({'seed':seed,'alg_pruned':alg['pruned'].__len__(),'alg_comm':sorted(alg['comm']),
            'cal_informative':cal['informative'],'cal_multi':cal['multi'],'cal_ops':cal['cal_ops'],'weights':weights,'objective':obj,
            'cpu_s':time.process_time()-st})+'\n')
        print(f"seed {seed}: cal info={cal['informative']}/{cal['multi']} weights={[round(w,2) for w in weights]}",flush=True)
    rowf.close(); sumf.close(); provf.close()
    env={'timestamp':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'seeds':SEEDS,'op_budget':OP_BUDGET,
         'wall_s':time.monotonic()-t0w,'files':{p.name:sha_file(p) for p in [ROOT/'engine'/'domains.py',ROOT/'engine'/'base_v13_engine.py',ROOT/'engine'/'rse2_engine.py',Path(__file__)]}}
    (raw/'rse2_environment.json').write_text(json.dumps(env,indent=2))
    print('DONE',json.dumps(env))

if __name__=='__main__': main()
