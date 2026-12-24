"""Second pass over the found dives: narrow search along each line (holes and both ends), ends by the change of the match rate,
ghost dives removed, and the test whether the whale goes on on one hydrophone alone."""
import sys; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, whale2, pair
from track import best
SIG,REACH,HOLE=4.,.02,150.
def near(t,ref,w):
    if not len(ref): return np.zeros(len(t),bool)
    if len(ref)==1: return np.abs(t-ref[0])<w
    j=np.searchsorted(ref,t).clip(1,len(ref)-1); return np.minimum(np.abs(ref[j]-t),np.abs(ref[j-1]-t))<w
def probe(a,b,c,p,w,taken):
    """best line within +-w s of delay p in the 60 s around c; top clicks `taken` by other whales are left out"""
    x=a[(a>=c-30)&(a<c+30)]; x=x[~near(x,taken,.002)] if len(taken) else x; y=b[(b>=c+p-32)&(b<c+p+32)]
    if len(x)<8 or len(y)<8: return None
    e=len(x)*len(y)/64*.008; ok=np.ones((2,max(len(x),len(y))),bool)
    n,d,v=best(x,y-p,0,0,ok,w,.004,np.arange(-6,7,2)/1e4,c)
    if n<8 or n<e+SIG*np.sqrt(e+1): return None
    m=whale2.match(x,y,c,d+p,v); return d+p,v,int((m>=0).sum()),x[m>=0]
def grow(t,a,b,taken,lo,hi):
    """rows added in holes and beyond both ends; t rows: c,d,sep,n,ici,st,v"""
    rows={r[0]:r for r in t}; tx={}
    def step(c,known):
        q=np.array(sorted(known,key=lambda r:abs(r[0]-c))[:10]); k=q[:,0]; z=q[0]
        if len(q)>=4 and np.ptp(k)>=90:
            s=np.clip(np.polyfit(k-c,q[:,1],1)[0],-.0006,.0006)
        else: s=0.
        p=float(np.median(q[:4,1]+s*(c-q[:4,0]))); g=abs(z[0]-c); w=min(REACH+.0002*g,.05)
        for sh in [0.]+([float(np.nanmedian(q[:,2]))] if (q[:,2]==q[:,2]).any() else []):
            r=probe(a,b,c,p+sh,w,taken(c))
            if r: tx[c]=r[3]; return np.array([c,r[0]-sh,sh if sh else np.nan,r[2],np.nanmedian(t[:,4]),np.nanmedian(t[:,5]),r[1]])
    first,last=t[0,0],t[-1,0]
    for c in np.arange(first,last+1,30.):
        if c not in rows:
            r=step(c,list(rows.values()))
            if r is not None: rows[c]=r
    for sg in (1,-1):
        c=last if sg>0 else first; e=c
        while lo<c+30*sg<hi and abs(c+30*sg-e)<=HOLE:
            c+=30*sg; r=step(c,list(rows.values()))
            if r is not None: rows[c]=r; e=c
    # an outermost hit with nothing within 90 s of it does not count
    k=sorted(rows)
    while len(k)>8 and k[-1]-k[-2]>90 and k[-1]>last: rows.pop(k.pop())
    while len(k)>8 and k[1]-k[0]>90 and k[0]<first: rows.pop(k.pop(0))
    return np.array([rows[c] for c in k]),tx
def edge(t,a,b,taken,sg):
    """time (top clock) of the end (sg=1) or start (-1): the change of the match rate along the line, Poisson likelihood, 5 s bins"""
    z=t[-1] if sg>0 else t[0]; q=t[-8:] if sg>0 else t[:8]; s=np.clip(np.polyfit(q[:,0]-z[0],q[:,1],1)[0],-.0006,.0006) if len(q)>=4 else 0.
    lo,hi=z[0]-240,z[0]+240; x=a[(a>=lo)&(a<hi)]; x=x[~near(x,taken(z[0]),.002)]; sep=np.nanmedian(q[:,2]) if (q[:,2]==q[:,2]).any() else np.nan
    p=np.where((x-z[0])*sg>0,z[1]+s*(x-z[0]),np.interp(x,t[:,0],t[:,1])); hit=near(x+p,b,.006)
    if sep==sep: hit|=near(x+p+sep,b,.006)
    ctl=np.mean([near(x+p+o,b,.006) for o in (-.09,-.07,-.05,.05,.07,.09)],axis=0)*(2-(sep!=sep)); e=np.arange(lo,hi+1,5.)
    h=np.histogram(x[hit],e)[0].astype(float); u=np.histogram(x,e,weights=ctl)[0]+.02
    if sg<0: h,u=h[::-1],u[::-1]
    # inside: chance plus a steady rate r; outside: chance
    best_=(-1e9,None)
    for r in (.5,1,2,3,5,8,12):
        g=h*np.log((u+r)/u)-r; g=np.cumsum(g); i=int(g.argmax()); best_=max(best_,(g[i],i))
    i=best_[1]+1; cut=lo+5*i if sg>0 else hi-5*i
    k=x[hit]; k=k[k<=cut] if sg>0 else k[k>=cut]
    return float(k[-1] if sg>0 else k[0]) if len(k) else float(z[0]),z[1]+s*(cut-z[0])
