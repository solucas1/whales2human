"""With the true clicks known: can a cut whale be told from a finished one on one hydrophone?"""
import sys,pickle,glob,os; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1, numba
@numba.njit(cache=True)
def chain(t,w,lo,hi):
    """best sum of weights over rhythmic chains: interval in lo..hi, changing by at most 12% (or one missed click)"""
    n=len(t); P=40; S=np.full((n,P),-1e9); q=np.log(hi/lo)/(P-1); top=0.
    for i in range(n):
        for p in range(P): S[i,p]=w[i]-1.
        j=i-1
        while j>=0 and t[i]-t[j]<2*hi:
            d=t[i]-t[j]
            for m in (1,2):
                x=d/m
                if lo<=x<=hi:
                    p=int(np.log(x/lo)/q+.5)
                    for r in range(max(0,p-int(.12/q)-0),min(P,p+int(.12/q)+1)):
                        v=S[j,r]+w[i]-(1.5 if m==2 else 0.)-abs(r-p)*q*8
                        if v>S[i,p]: S[i,p]=v
            j-=1
        for p in range(P): top=max(top,S[i,p])
    return top
def template(T,L,S,x):
    k=np.searchsorted(T,x).clip(0,len(T)-1); s=S[k].astype(float); return np.median(s,0),np.median(np.abs(s-np.median(s,0)),0)*1.5+1e-3,np.median(L[k]),max(np.median(np.abs(L[k]-np.median(L[k])))*1.5,1.)
def weigh(T,L,S,c1,c2,tm,bg):
    k=(T>=c1)&(T<c2); f=lambda q:-.5*(((S[k]-q[0])/q[1])**2).mean(1)*4-np.log(q[1]).mean()*4-.5*((L[k]-q[2])/q[3])**2-np.log(q[3])
    return T[k],np.clip(f(tm)-f(bg),-3,3)
def stat(H,x,end):
    """chain score after the end over that before the end, own clicks x on this hydrophone"""
    T,L,S,_=H; S=S[:,0].astype(float) if S.ndim==3 else S; own=x[(x>end-300)&(x<=end)][-80:]
    if len(own)<15: return np.nan,np.nan
    k=(T>end-300)&(T<end+300); tm=template(T,L,S,own); bg=template(T,L,S,T[k]); d=np.diff(own); d=d[(d>.25)&(d<2.2)]
    if len(d)<5: return np.nan,np.nan
    ic=np.median(d); r=[]
    for c1,c2 in ((end-110,end-10),(end+20,end+120)):
        t,w=weigh(T,L,S,c1,c2,tm,bg); r.append(chain(t,w,ic*.7,ic*1.4) if len(t)>5 else 0.)
    return round(r[0],1),round(r[1],1)
if __name__=='__main__':
    for f in sorted(glob.glob('/home/user/lab/plant/*.pkl'),key=lambda f:int(os.path.basename(f)[:-4])):
        p=pickle.load(open(f,'rb')); k,src,i,host,cut,_=p['a']; H=gate1.day(host); G=[gate1.merge(H[0],*p['A']),gate1.merge(H[1],*p['B'])]
        f0=f'/home/user/lab/plant/{k-40}.pkl' if cut else f; q=pickle.load(open(f0,'rb')); end=p['true']-(300 if cut else 0); o=[]
        for h in (0,1): x=q['AB'[h]][0]; o.append(stat(G[h],x[x<=end+(1.5 if h else 0)],end))
        print(k,cut,host[5:],'surviving' if cut else '',('bottom' if cut==1 else 'top') if cut else '',o,flush=True)
