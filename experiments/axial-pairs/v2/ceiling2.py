"""Same ceiling with other widths and rules, best of all, and with the end defined where the planted clicks are still dense."""
import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1, re
from company import near
from concurrent.futures import ProcessPoolExecutor
def one(k):
    p=pickle.load(open(f'/home/user/lab/plant/{k}.pkl','rb')); _,src,i,host,cut,_=p['a']; H=gate1.day(host); a,b=[gate1.merge(H[h],*p['AB'[h]])[0] for h in (0,1)]
    f=pickle.load(open(f'/home/user/lab/dt_{src}.pkl','rb'))['dives'][i]; t=f['track']; off=p['s']-f['X'][0]; g=np.arange(p['s'],p['e']+1,5.); h=t[:,2]==t[:,2]
    A=p['A'][0]; true=p['true']; x10=np.diff(A[-11:]); dense=A[-1]
    j=len(A)-1
    while j>10 and (A[(A>A[j]-60)&(A<=A[j])]).size<.5*np.median([(np.abs(A-c)<30).sum() for c in np.arange(p['s']+30,p['e']-30,30)]): j-=1
    dense=A[j]; lo,hi=max(p['s'],true-600),true+600; x=a[(a>=lo)&(a<hi)]; r={}
    for w in (.002,.003,.004,.006):
        for echo in (0,1):
            F=lambda o:near(x+np.interp(x,g,p['ln'])+o,b,w)|(near(x+np.interp(x,g,p['ln'])+o+np.interp(x-off,t[h,0],t[h,2]),b,w) if echo and h.sum()>=4 else False)
            hit=F(0.); e=np.arange(lo,hi+1,5.); u=np.histogram(x,e,weights=np.mean([F(o) for o in (-.09,-.07,-.05,.05,.07,.09)],0))[0]+.02; q=np.histogram(x[hit],e)[0]; c=[(q*np.log((u+z)/u)-z).cumsum() for z in (.25,.5,1,2,3,5,8,12)]
            m=max(c,key=lambda v:v.max()); r[w,echo]=lo+5*(int(m.argmax())+1)
    return k,true,dense,r
if __name__=='__main__':
    O=list(ProcessPoolExecutor(4).map(one,range(40)))
    fd=np.array([any(l.startswith(f'{k} 2022') and "'cov': 0," not in l for l in open('/home/user/lab/gate1.log')) for k in range(40)])
    print('planted clicks thin out more than 60 s before the last one in',sum(o[1]-o[2]>60 for o in O),'of 40')
    for key in O[0][3]:
        e=np.array([o[3][key]-o[1] for o in O]); d=np.array([min(abs(o[3][key]-o[1]),abs(o[3][key]-o[2])) for o in O])
        print('width',key[0],'echo',key[1],'| within 60 s: all',(np.abs(e)<=60).mean().round(3),'found',(np.abs(e[fd])<=60).mean().round(3),'| or of the dense end: found',(d[fd]<=60).mean().round(3))
