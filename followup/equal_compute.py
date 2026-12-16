"""Reruns RSE-2's equal-compute follow-up (its own script was not saved). Should match ../rse2/raw/equal_compute_followup.txt exactly."""
import os,sys
sys.dont_write_bytecode=True; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','rse2','engine'))
from domains import LOGIC_CIRC_DOMAIN as D
from rse2_engine import discover_bool_laws,synthesize_bool_mitm,select_first,eval_candidate_hidden
alg=discover_bool_laws(D); T=[0,0,0]
for s in range(141,151):
    r=[0,0,0]
    for t in D.generate_procedural(seed=s,n_per_fam=2)[1]+D.hand_authored_tasks():
        pool,ops,_,_=synthesize_bool_mitm(D,t,1500,alg=alg,pool_limit=8,max_cost=3); c=select_first(pool); r[2]+=ops
        if c is not None: r[0 if eval_candidate_hidden(D,c,t) else 1]+=1
    print(s,'solved',r[0],'wrong',r[1],'ops',r[2]); T=[a+b for a,b in zip(T,r)]
print('TOTAL solved',T[0],'wrong',T[1],'ops',T[2])
