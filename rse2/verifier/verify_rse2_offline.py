#!/usr/bin/env python3
"""Offline verifier for RSE-2: checks file hashes, raw/summary consistency, arm aggregates and key contrasts."""
import json, hashlib, math, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]
def exact(k,n):
    if n<=0: return 1.0
    m=min(k,n-k); return min(1.0,2*sum(math.comb(n,i) for i in range(m+1))/(1<<n))
checks=[]
def rec(name,ok,detail): checks.append({'check':name,'passed':bool(ok),'detail':detail})

env=json.loads((ROOT/'raw'/'rse2_environment.json').read_text())
ok=all(sha(ROOT/'engine'/f)==h for f,h in env['files'].items() if 'engine' in f)
rec('source_hashes',ok,'all engine files match environment manifest')
prov=load(ROOT/'raw'/'rse2_provenance.jsonl')
rec('seed_count',len(prov)==10 and [p['seed'] for p in prov]==list(range(141,151)),f'{len(prov)} seeds')
rec('cal_informativeness_observed',sum(1 for p in prov if p['cal_informative']>0)==10,
    f'informative pools found in {sum(1 for p in prov if p["cal_informative"]>0)}/10 seeds')

rows=load(ROOT/'raw'/'rse2_rows.jsonl'); sums=load(ROOT/'raw'/'rse2_seed_summaries.jsonl')
by_seed_arm=collections.defaultdict(list)
for r in rows: by_seed_arm[(r['seed'],r['domain'],r['arm'])].append(r)
ok=True
for s in sums:
    rs=by_seed_arm[(s['seed'],s['domain'],s['arm'])]
    if not rs: ok=False; break
    n=len(rs); solved=sum(1 for r in rs if r['status']==1); wrong=sum(1 for r in rs if r['status']==-1)
    if not (n==s['n'] and solved==s['solved'] and wrong==s['wrong'] and abs(sum(r['ops'] for r in rs)-s['ops'])<=1e-6):
        ok=False; break
rec('raw_summary_consistency',ok,'all 70 seed-arm summaries recompute from raw rows')

by=collections.defaultdict(list)
for s in sums: by[(s['domain'],s['arm'])].append(s)
def contrast(dom,a,b,metric='solve_rate'):
    A=sorted(by[(dom,a)],key=lambda x:x['seed']); B=sorted(by[(dom,b)],key=lambda x:x['seed'])
    ds=[x[metric]-y[metric] for x,y in zip(A,B)]
    up=sum(1 for d in ds if d>1e-9); dn=sum(1 for d in ds if d<-1e-9)
    return sum(ds)/len(ds),up,dn,exact(up,up+dn)
md,up,dn,p=contrast('LogicCircDSL','LC_BITPACK_MM','LC_BASE_FIRSTFIT','solve_rate')
rec('H1_search_solve_not_supported',not(md>0 and p<0.05),f'delta={md:+.4f} up/down={up}/{dn} p={p:.4g}')
mdw,upw,dnw,pw=contrast('LogicCircDSL','LC_BITPACK_MM','LC_BASE_FIRSTFIT','wrong_rate')
rec('H1b_wrong_reduction_observed',mdw<0 and pw<0.05,f'delta={mdw:+.4f} p={pw:.4g} (wrong-rate only, not solve)')
mdr,upr,dnr,pr=contrast('LogicCircDSL','LC_BITPACK_MM_META','LC_BITPACK_MM','wrong_rate')
rec('H3_meta_no_gain',not(mdr<0 and pr<0.05),f'delta_wrong={mdr:+.4f} p={pr:.4g}')
mt,upt,dnt,pt=contrast('Grid2DDSL','GD_MDL_TRANSFER','GD_V13_FIRSTFIT','solve_rate')
rec('H4_transfer_regression_recorded',mt<0 and pt<0.05,f'delta={mt:+.4f} p={pt:.4g}')
rec('status_labels_preserved',all(x in (ROOT/'PREREGISTRATION.md').read_text() for x in ['AGI: NOT ESTABLISHED','RSI: EXPERIMENTAL','LEVEL E: NOT ESTABLISHED']),'labels present')
for c in checks: print(json.dumps(c))
print(json.dumps({'passed':sum(1 for c in checks if c['passed']),'total':len(checks)}))
