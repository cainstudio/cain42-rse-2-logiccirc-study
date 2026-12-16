#!/usr/bin/env python3
import json, math, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sums=[json.loads(l) for l in (ROOT/'raw'/'rse2_seed_summaries.jsonl').read_text().splitlines() if l.strip()]
prov=[json.loads(l) for l in (ROOT/'raw'/'rse2_provenance.jsonl').read_text().splitlines() if l.strip()]
by=collections.defaultdict(list)
for s in sums: by[(s['domain'],s['arm'])].append(s)
for k in by: by[k].sort(key=lambda x:x['seed'])
def exact(k,n):
    m=min(k,n-k); return min(1.0,2*sum(math.comb(n,i) for i in range(m+1))/(1<<n))
def cmp(dom,a,b,metric='solve_rate'):
    A=by[(dom,a)]; B=by[(dom,b)]
    ds=[x[metric]-y[metric] for x,y in zip(A,B)]
    up=sum(1 for d in ds if d>1e-9); dn=sum(1 for d in ds if d<-1e-9)
    p=exact(up,up+dn) if up+dn>0 else 1.0
    return {'metric':metric,'mean_delta':sum(ds)/len(ds),'up':up,'down':dn,'ties':len(ds)-up-dn,'exact_p':p,
            'mean_a':sum(x[metric] for x in A)/len(A),'mean_b':sum(x[metric] for x in B)/len(B),
            'ops_ratio_a_over_b':sum(x['ops'] for x in A)/max(1,sum(x['ops'] for x in B)),
            'cpu_ratio_a_over_b':sum(x['cpu_s'] for x in A)/max(1e-9,sum(x['cpu_s'] for x in B))}
tests=[
 ('H1_search','LogicCircDSL','LC_BITPACK_MM','LC_BASE_FIRSTFIT','solve_rate'),
 ('H1b_wrong','LogicCircDSL','LC_BITPACK_MM','LC_BASE_FIRSTFIT','wrong_rate'),
 ('H2_informativeness',None,None,None,None),
 ('H3_meta_solve','LogicCircDSL','LC_BITPACK_MM_META','LC_BITPACK_MM','solve_rate'),
 ('H3_meta_wrong','LogicCircDSL','LC_BITPACK_MM_META','LC_BITPACK_MM','wrong_rate'),
 ('H4_transfer_solve','Grid2DDSL','GD_MDL_TRANSFER','GD_V13_FIRSTFIT','solve_rate'),
 ('H4b_transfer_wrong','Grid2DDSL','GD_MDL_TRANSFER','GD_V13_FIRSTFIT','wrong_rate'),
 ('H5_bu_meta','LogicCircDSL','LC_BITPACK_BU_META','LC_BASE_FIRSTFIT','solve_rate'),
]
out={'arms':{},'tests':{}}
for k,rows in by.items():
    out['arms'][f'{k[0]}|{k[1]}']={'solve_rate':sum(r['solve_rate'] for r in rows)/len(rows),
        'wrong_rate':sum(r['wrong_rate'] for r in rows)/len(rows),
        'mean_pool':sum(r['mean_pool'] for r in rows)/len(rows),
        'ops':sum(r['ops'] for r in rows),'cpu_s':round(sum(r['cpu_s'] for r in rows),3),
        'nodes':sum(r['nodes'] for r in rows),'n_seeds':len(rows),'n_evals':sum(r['n'] for r in rows)}
for name,dom,a,b,m in tests:
    if name=='H2_informativeness':
        rates=[p['cal_informative']/p['cal_multi'] for p in prov if p['cal_multi']>0]
        nonzero_w=sum(1 for p in prov if any(abs(w)>1e-9 for w in p['weights']))
        out['tests'][name]={'mean_informative_rate':sum(rates)/len(rates),'min':min(rates),'max':max(rates),
            'seeds_nonzero_weights':nonzero_w,'n_seeds':len(prov)}
    else:
        out['tests'][name]=cmp(dom,a,b,m)
(ROOT/'raw'/'rse2_analysis.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
