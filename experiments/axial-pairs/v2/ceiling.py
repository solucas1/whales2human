"""Ceiling of any repair that uses click times only: the program is GIVEN the planted whale's true delay line and its echo line, and
(for the one-hydrophone test) its true clicks before the end. How often is the end within 60 s, and is a cut copy told from an uncut one?"""
import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1
from company import near
from oracle import chain
from concurrent.futures import ProcessPoolExecutor
V1={}
def ends(a,b,line,sep,true,s):
    lo,hi=max(s,true-600),true+600; x=a[(a>=lo)&(a<hi)]; p=line(x); f=lambda o:near(x+p+o,b,.006)|(near(x+p+o+sep(x),b,.006) if sep else False)
    hit=f(0.); e=np.arange(lo,hi+1,5.); u=np.histogram(x,e,weights=np.mean([f(o) for o in (-.09,-.07,-.05,.05,.07,.09)],0))[0]+.02; h=np.histogram(x[hit],e)[0]
    g=max(((h*np.log((u+r)/u)-r).cumsum().max(),int((h*np.log((u+r)/u)-r).cumsum().argmax())) for r in (.25,.5,1,2,3,5,8,12)); k=x[hit&(x<=lo+5*(g[1]+1))]
    return float(k[-1]-true) if len(k) else np.nan
def score(T,own,end):
    x=own[(own>end-300)&(own<=end)][-80:]; d=np.diff(x); d=d[(d>.25)&(d<2.2)]
    if len(d)<5: return np.nan
    ic=np.median(d); g=lambda c1,c2:chain(T[(T>=c1)&(T<c2)],np.ones(((T>=c1)&(T<c2)).sum()),ic*.85,ic*1.18); return g(end+20,end+120)/max(g(end-110,end-10),1)
def one(k):
    p=pickle.load(open(f'/home/user/lab/plant/{k}.pkl','rb')); _,src,i,host,cut,_=p['a']; q=pickle.load(open(f'/home/user/lab/plant/{k-40}.pkl','rb')) if cut else p; H=gate1.day(host); G=[gate1.merge(H[h],*p['AB'[h]])[0] for h in (0,1)]
    f=pickle.load(open(f'/home/user/lab/dt_{src}.pkl','rb'))['dives'][i]; t=f['track']; off=p['s']-f['X'][0]; g=np.arange(p['s'],p['e']+1,5.); line=lambda c:np.interp(c,g,p['ln']); h=t[:,2]==t[:,2]
    sep=(lambda c:np.interp(c-off,t[h,0],t[h,2])) if h.sum()>=4 else None; end=p['true']-(300 if cut else 0)
    return k,cut,ends(G[0],G[1],line,sep,end,p['s']) ,[score(G[u],q['AB'[u]][0],end) for u in (0,1)]
if __name__=='__main__':
    O=list(ProcessPoolExecutor(4).map(one,range(60))); import re
    found=[int(l.split()[0]) for l in open('/home/user/lab/gate1.log') if re.match(r'\d+ 2022',l) and "'cov': 0," not in l]
    U=[o for o in O if o[1]==0]; er=np.array([o[2] for o in U]); fd=np.isin([o[0] for o in U],found)
    print('true line given: end within 60 s, all',np.mean(np.abs(er)<=60).round(3),'| of those v1 finds',np.mean(np.abs(er[fd])<=60).round(3),fd.sum()); print(np.round(er).astype(int))
    u=np.array([max(o[3]) for o in U if o[0] in found]); u=u[u==u]; c=np.array([o[3][1 if o[1]==1 else 0] for o in O if o[1]]); c=c[c==c]
    print('one hydrophone, true clicks given: ratio of rhythm after/before; cut',np.sort(np.round(c,2)),'uncut (larger of two)',np.sort(np.round(u,2)))
    for z in (.6,.7,.8,.9,1.): print('limit',z,'cut refused',np.mean(c>=z).round(2),'uncut refused',np.mean(u>=z).round(2))
