"""Fair version: practise on 10 families, test on the other 10, ten random splits; any held-out answer that also occurs in practice is dropped. Development only."""
import sys,os,tempfile
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from tie_bound import *
import subprocess,random
NS=int(sys.argv[1]) if len(sys.argv)>1 else 10; X=tempfile.mkdtemp()
w=n=0
for s in range(5001,5201):
    a,b=D.generate_procedural(seed=s,n_per_fam=2); A={spec(t)[0] for t in a}; w+=sum(spec(t)[0] in A for t in b); n+=len(b)
print(f'within one seed: {w} of {n} held-out answers also occur in that seed\'s practice',flush=True)
T=[t for s in range(6001,6031) for h in D.generate_procedural(seed=s,n_per_fam=2) for t in h]; F=sorted({t.family for t in T}); R2=random.Random(7)
tot=collections.defaultdict(list)
for k in range(NS):
    R2.shuffle(F); P=set(F[:10]); A=[spec(t) for t in T if t.family in P]; s=set(f for f,_ in A); B=[spec(t) for t in T if t.family not in P]; B=[x for x in B if x[0] not in s]
    open(X+'/in','w').write(''.join(f'{f} {m} 0\n' for f,m in A)+''.join(f'{f} {m} 1\n' for f,m in B))
    o=subprocess.run(['nice',os.path.abspath(sys.argv[2]),X+'/in',str(k+1),'120',X+'/out'],capture_output=True,text=True).stdout.split('\n')
    eq=float(o[0].split('held out')[1].strip(' %')); le=100*sum(int(x) for x in open(X+'/out'))/len(B); C=[(f,list(fits(f,m))) for f,m in B]; sm=100*sum(rnd(f,c) for f,c in C)/len(C)
    tot['smallest'].append(sm); tot['equal weights'].append(eq); tot['learned'].append(le); print(f'split {k+1}: {len(B)} tasks, smallest {sm:.1f}, equal weights {eq:.1f}, learned {le:.1f}',flush=True)
for k,v in tot.items(): print(f'{k:15} mean {sum(v)/len(v):.1f}%')
print('learned better than equal weights on',sum(a>b for a,b in zip(tot['learned'],tot['equal weights'])),f'of {NS} splits, worse on',sum(a<b for a,b in zip(tot['learned'],tot['equal weights'])))
