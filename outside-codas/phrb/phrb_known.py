"""python3 phrb_known.py : how many known calls and encounters (6 h) of phr_b_13/15/16 pass the isolation rule; opens 3.5 s on each side of a public call, nothing later -> phrb/known.csv"""
import sys;sys.argv=['x','none']
import numpy as np,pandas as pd
from known_cards import *
import read
H=pd.read_pickle('/home/user/w/hours.pkl');F={(d,w.stamp(n)):(f[len(w.PREFIX):]+n,int(b)) for d,f,n,b in zip(H.dep,H.folder,H.name,H.bytes)}
L=table();L=L[(L.eye=='call')&L.dep.isin(['phr_b_13','phr_b_15','phr_b_16'])].copy();L['utc']=[w.clock(F[d,f][0])+s for d,f,s in zip(L.dep,L.file,L.start)]
def one(a):
    dep,name,size,start,gaps=a;e=start+sum(gaps)/1e3;x,t0=w.sound(name,size,max(0,start-4),e+3.05);z=w.clicks(x);T=start-t0+np.r_[0,np.cumsum(gaps)]/1e3;near=max(np.abs(z['t']-u).min() for u in T);m=[int(np.abs(z['t']-u).argmin()) for u in T]
    return near,read.isolated(z,T,np.array(gaps),float(np.median(z['s'][m])))
if __name__=='__main__':
    w.clicks(np.random.default_rng(0).normal(size=w.FS*2).astype('f4')*1e-3)
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as ex:R=list(ex.map(one,[(r.dep,*F[r.dep,r.file],r.start,[float(v) for v in r.gaps.split()]) for r in L.itertuples()]))
    L['near']=[r[0] for r in R];L['isolated']=[r[1] for r in R];L=L.sort_values(['dep','utc']);L['enc']=((L.dep!=L.dep.shift())|(L.utc.diff()>21600)).cumsum()
    L[['dep','file','start','clicks','level','near','isolated','enc']].to_csv('/home/user/w/phrb/known.csv',index=False);e=L.groupby('enc').agg(dep=('dep','first'),n=('dep','size'),iso=('isolated','sum'),files=('file','nunique'));print(e.to_string());print('calls',len(L),'isolated',L.isolated.sum(),'not rebuilt within 2 ms',(L.near>.002).sum());print('encounters',len(e),'with an isolated call',(e.iso>0).sum(),'first call isolated',L.groupby('enc').isolated.first().sum())
