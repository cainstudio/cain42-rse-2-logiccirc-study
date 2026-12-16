"""How far can ANY search go on LogicCircDSL? Exact, using the smallest circuit of all 65,536 functions.
Part 1 uses the ten seeds RSE-2 already scored (exploratory, after the fact). Part 2 uses new seeds 1001-1020 and asks which extra rows help."""
import sys,random,json,collections,itertools
import os; H=os.path.dirname(os.path.abspath(__file__)); RSE=os.path.join(H,'..','rse2'); sys.path.insert(0,os.path.join(RSE,'engine')); sys.dont_write_bytecode=True
from domains import LOGIC_CIRC_DOMAIN as D
SZ=open(os.path.join(H,'size.bin'),'rb').read()
def row(r): return r['a']*8+r['b']*4+r['c']*2+r['d']
def spec(t):
    seen=[row(r) for r,_ in t.train]; f=0
    for r,y in t.train+t.hidden: f|=y<<row(r)
    return f,seen
def fits(f,seen):
    m=sum(1<<i for i in seen); free=[i for i in range(16) if not m>>i&1]
    for k in range(1<<len(free)): yield (f&m)|sum(1<<i for j,i in enumerate(free) if k>>j&1)
def best(f,seen): # expected success of "pick a smallest fitting circuit", ties broken at random; and the rank of the truth
    c=[SZ[g] for g in fits(f,seen)]; s=min(c); t=SZ[f]; return (1/c.count(s) if t==s else 0),sum(x<t for x in c),c.count(s),s
def show(nm,T):
    r=[best(*spec(t)) for t in T]; n=len(T)
    print(f"{nm}: {n} tasks | smallest-circuit rule solves {100*sum(x[0] for x in r)/n:.1f}% | truth is strictly bigger than some fitting circuit in {100*sum(x[1]>0 for x in r)/n:.0f}% | median number of smaller wrong circuits {sorted(x[1] for x in r)[n//2]} of 255")
P=[t for s in range(141,151) for t in D.generate_procedural(seed=s,n_per_fam=2)[1]]; H=D.hand_authored_tasks()
A=[t for s in range(141,151) for t in D.generate_procedural(seed=s,n_per_fam=2)[1]+H]
print('rows shown',collections.Counter(len(t.train) for t in A)); show('procedural',P); show('hand-written (same 24 in every seed)',H); show('all 440 as RSE-2 scored them',A)
R=[json.loads(l) for l in open(os.path.join(RSE,'raw','rse2_rows.jsonl'))]
for a in ('LC_BASE_FIRSTFIT','LC_BITPACK_MM','LC_BITPACK_MM_META'):
    r=[x for x in R if x['arm']==a]; print(a,'solved',100*sum(x['hidden_ok'] and x['train_ok'] for x in r)/len(r),'% fitted the shown rows',100*sum(x['train_ok'] for x in r)/len(r),'%')
# Part 2: let the solver ask for more rows. RANDOM asks for any unseen row. SPLIT asks for the row on which the smallest fitting circuits disagree most.
def ask(f,seen,mode,rng):
    free=[i for i in range(16) if i not in seen]
    if mode=='random': return rng.choice(free)
    c=sorted((SZ[g],g) for g in fits(f,seen)); s=c[0][0]; w=collections.Counter()
    for z,g in c:
        p=2.0**(s-z)                      # smaller circuits count more: each extra node halves the weight
        for i in free: w[i]+=p if g>>i&1 else -p
    return min(free,key=lambda i:(abs(w[i]),i))
F=[]
for s in range(1001,1021): F.append(D.generate_procedural(seed=s,n_per_fam=2)[1])
res={}
for mode in('random','split'):
    for e in range(0,9):
        res[mode,e]=[]
    for s,T in zip(range(1001,1021),F):
        rng=random.Random(s); acc=collections.Counter()
        for t in T:
            f,seen=spec(t); seen=list(seen)
            for e in range(0,9):
                acc[e]+=best(f,seen)[0]
                if e<8: seen.append(ask(f,seen,mode,rng))
        for e in range(0,9): res[mode,e].append(acc[e]/len(T))
print('\nnew seeds 1001-1020, 400 procedural tasks: solved % by number of extra rows asked for'); print('extra rows      '+''.join(f'{e:7d}' for e in range(9)))
for mode in('random','split'): print(f'{mode:15}',''.join(f"{100*sum(res[mode,e])/20:7.1f}" for e in range(9)))
for e in (2,3,4):
    d=[a-b for a,b in zip(res['split',e],res['random',e])]; print(f'extra {e}: split better on {sum(x>1e-9 for x in d)} of 20 seeds, worse on {sum(x<-1e-9 for x in d)}')
