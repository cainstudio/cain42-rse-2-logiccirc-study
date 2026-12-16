import sys,array,collections
sys.dont_write_bytecode=True; import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rse2','engine'))
from domains import LOGIC_CIRC_DOMAIN as D
C=array.array('d'); C.frombytes(open('count_programs.bin','rb').read()); SZ=[next((s for s in range(1,16) if C[f*16+s]>0),99) for f in range(65536)]
def row(e): return e['a']*8+e['b']*4+e['c']*2+e['d']
def spec(t): return sum(y<<row(e) for e,y in t.train+t.hidden),sum(1<<row(e) for e,_ in t.train)
def fits(f,m):
    fr=[i for i in range(16) if not m>>i&1]
    for k in range(256): yield (f&m)|sum(1<<i for j,i in enumerate(fr) if k>>j&1)
def weight(g,lam): return sum(C[g*16+s]*lam**s for s in range(1,16))
LAM=[1/4,1/6,1/8,1/10,1/12,1/16,1/24,1/40,1/80,1/200]
W={l:[weight(g,l) for g in range(65536)] for l in LAM}
def rnd(f,c): s=min(SZ[g] for g in c); k=[g for g in c if SZ[g]==s]; return (f in k)/len(k)
def upper(f,c): return float(SZ[f]==min(SZ[g] for g in c))
def pick(w): return lambda f,c: float(max(c,key=lambda g:(w[g],-g))==f)
R={'smallest, ties at random':rnd,'smallest, every tie broken right':upper,**{f'most programs, 1/{round(1/l)}':pick(W[l]) for l in LAM}}
def score(T): 
    o=collections.defaultdict(list)
    for t in T:
        f,m=spec(t); c=list(fits(f,m))
        for k,r in R.items(): o[k].append(r(f,c))
    return o
if __name__=='__main__':
    T=[t for s in range(141,151) for t in D.generate_procedural(seed=s,n_per_fam=2)[1]+D.hand_authored_tasks()]
    o=score(T); print(len(T),'tasks as RSE-2 scored them')
    for k in list(R)[:2]: print(f'{k:36}{100*sum(o[k])/len(T):6.1f}%')
