import sys,pickle,glob,json; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rng=np.random.default_rng(22); E,M=[],[]
for f in sorted(glob.glob('/home/user/lab/dt_2022*.pkl')):
    r=pickle.load(open(f,'rb')); D=r['dives']; n=len(D)
    for i,a in enumerate(D):
        if a['whole'] and any(r['pairs'][i,j] and D[j]['start']<a['end']-300 and D[j]['end']>a['end']+15 for j in range(n)): E.append((r['date'],i,a['end'],float(a['track'][-1,1]),1))
        if a['end']-a['start']>1200:
            c=rng.uniform(a['start']+480,a['end']-480); M.append((r['date'],i,c,float(np.interp(c,a['track'][:,0],a['track'][:,1])),0))
E=[E[k] for k in rng.permutation(len(E))[:20]]; M=[M[k] for k in rng.permutation(len(M))[:20]]; A=E+M; A=[A[k] for k in rng.permutation(40)]
json.dump([list(map(lambda v: v if isinstance(v,(str,int)) else float(v),a)) for a in A],open('/home/user/lab/eyes_key.json','w'))
for k in range(4):
    fig,ax=plt.subplots(5,2,figsize=(20,24))
    for q in range(10):
        date,i,c,d,_=A[10*k+q]; R=pickle.load(open(f'/home/user/lab/w2_{date}.pkl','rb')); x=ax.flat[q]
        for w in R:
            if abs(w['c']-c)<1230:
                x.plot((w['c']-c)/60,w['d']-d,'o',c='k',ms=2.5+min(w['n'],80)/14)
                for z in w['twin']: x.plot((w['c']-c)/60,z[0]-d,'.',c='.6',ms=4)
        x.set_xlim(-20,20); x.set_ylim(-.3,.3); x.axvline(0,c='r',lw=.8); x.axhline(0,c='b',lw=.4,ls=':'); x.set_title(f'picture {10*k+q+1}',fontsize=16); x.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'/home/user/lab/eyes/set{k+1}.png',dpi=55); plt.close()
print(len(E),len(M))
