"""Absent or lost? For every LogicCirc task RSE-2 scored: was a fully correct circuit among the candidates, and was it the one chosen?
Uses hidden rows for DIAGNOSIS only, after the candidates are fixed. Also gives each search 1x, 10x and 100x the budget and room for more candidates. Exploratory."""
import sys,random
sys.dont_write_bytecode=True; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rse2','engine'))
from domains import LOGIC_CIRC_DOMAIN as D
from rse2_engine import *
alg=discover_bool_laws(D); T=[(s,t) for s in range(141,151) for t in D.generate_procedural(seed=s,n_per_fam=2)[1]+(D.hand_authored_tasks() if s==141 else [])]
print(len(T),'distinct tasks (each hand-written one counted once)')
def rows(e): return e['a']*8+e['b']*4+e['c']*2+e['d']
def fn(c): return sum(D.eval_ast(c,e)[0]<<i for i,e in enumerate(ALL))
ALL=[dict(a=i>>3&1,b=i>>2&1,c=i>>1&1,d=i&1,**{'0':0,'1':1}) for i in range(16)]
print(f"{'search':22}{'budget':>8}{'slots':>7}{'fits':>7}{'correct in pool':>17}{'chosen first':>14}{'chosen smallest':>17}{'different functions':>21}{'ops/task':>10}")
for nm,f,mc in (('bottom-up',synthesize_bool_bitpack,5),('meet in the middle',synthesize_bool_mitm,3)):
    for bud,lim in ((3000,8),(3000,64),(30000,64),(300000,256)):
        if '--quick' in sys.argv and bud>30000: continue
        fit=inp=first=small=div=o=0
        for s,t in T:
            pool,ops,_,_=f(D,t,bud,alg=alg,pool_limit=lim,max_cost=mc); o+=ops
            if not pool: continue
            true=sum(y<<rows(e) for e,y in t.train+t.hidden); F=[fn(c) for c in pool]; fit+=1; inp+=true in F; first+=F[0]==true; small+=fn(select_mdl(pool))==true; div+=len(set(F))
        n=len(T); print(f"{nm:22}{bud:8}{lim:7}{100*fit/n:6.1f}%{100*inp/n:16.1f}%{100*first/n:13.1f}%{100*small/n:16.1f}%{div/max(1,fit):21.1f}{o/n:10.0f}",flush=True)
