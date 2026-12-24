"""Planted days once: windows of the 40 uncut and 20 cut copies, saved to plant/K.pkl"""
import sys,os; sys.path.insert(0,'/home/user/lab/code')
import pickle,numpy as np, gate1
from concurrent.futures import ProcessPoolExecutor
def jobs(seed=1,base=100,skip=()):
    rng=np.random.default_rng(seed); C=[]
    for s in gate1.SRC:
        for i,f in enumerate(pickle.load(open(f'/home/user/lab/dt_{s}.pkl','rb'))['dives']):
            if f['whole'] and f['end']-f['start']>=720 and (s,i) not in skip: C.append((s,i))
    C=[C[k] for k in rng.permutation(len(C))[:40]]
    return [(k,*c,gate1.HOST[k%2],0,base+k) for k,c in enumerate(C)]+[(40+k,*c,gate1.HOST[k%2],1+k//2%2,base+k) for k,c in enumerate(C[:20])]
def go(a):
    a,d=a; f=f'{d}/{a[0]}.pkl'
    if os.path.exists(f): return a[0]
    z=gate1.plant(a)
    if z is None: pickle.dump(None,open(f,'wb')); return a[0]
    H,G,A,B,line,s,e,L,true,fd=z; R=gate1.wins(G[0][0],G[1][0],s-900,e+900)
    R=[{k:v for k,v in w.items() if k not in('X','Y','ty')} for w in R]
    pickle.dump(dict(a=a,R=R,s=s,e=e,true=true,ln=line(np.arange(s,e+1,5.)),A=A,B=B),open(f,'wb')); return a[0]
if __name__=='__main__':
    seed,base,d=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; os.makedirs(d,exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(go,[(j,d) for j in jobs(seed,base)]): print(k,end=' ',flush=True)
