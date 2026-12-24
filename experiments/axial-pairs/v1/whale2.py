"""Whales per window with their surface echo. For one whale in a window: top clicks X, direct delay d (bottom minus top), and the
delay of its surface echo on the bottom hydrophone d2>d (same top clicks). Side beams one interval away share top clicks and go too."""
import sys; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, pair, track
from track import best,TOL,VS,W,STEP
def match(x,y,c,d,v,tol=TOL):
    e=x+d+v*(x-c); j=np.searchsorted(y,e); m=np.full(len(x),-1)
    for s in (j-1,j):
        k=np.clip(s,0,len(y)-1); g=(np.abs(y[k]-e)<=tol)&((m<0)|(np.abs(y[k]-e)<np.abs(y[np.maximum(m,0)]-e))); m[g]=k[g]
    return m
def samewhale(x1,x2,R=2.0,w=.008):
    """largest share of the smaller set of clicks that repeats the other at one lag within +-R s, and that lag"""
    D=(x2[None]-x1[:,None]).ravel(); D=np.sort(D[np.abs(D)<R])
    if len(D)<5: return 0.,0.
    n=np.searchsorted(D,D+w,'right')-np.arange(len(D)); q=n.argmax(); return n[q]/min(len(x1),len(x2)),D[q]+w/2
def window(x,y,c,lim=1.95,least=12,most=5):
    okx,oky=np.ones(len(x),bool),np.ones(len(y),bool); out=[]
    for _ in range(most):
        xi,yi=np.flatnonzero(okx),np.flatnonzero(oky)
        if len(xi)<least or len(yi)<least: break
        ok=np.ones((2,max(len(xi),len(yi))),bool)
        n,d,v=best(x[xi],y[yi],0,0,ok,lim,TOL,VS,c); e=len(xi)*len(yi)/(W+4)*2*TOL
        if n<least or n<e+6*np.sqrt(e+1): break
        m=match(x[xi],y[yi],c,d,v); X=xi[m>=0]; Y=yi[m[m>=0]]
        if len(X)<least: break
        # other beams of the same top clicks (echo or direct), bottom clicks not used by the first
        rest=np.setdiff1d(np.arange(len(y)),Y); twin=[]; r=rest
        for _ in range(3):
            if len(r)<8: break
            ok=np.ones((2,max(len(X),len(r))),bool)
            k,d2,v2=best(x[X],y[r],0,0,ok,lim+1.2,TOL,VS*1.6,c); e2=len(X)*len(r)/(W+6)*2*TOL
            if k<8 or k<e2+5*np.sqrt(e2+1): break
            m2=match(x[X],y[r],c,d2,v2); twin.append((d2,v2,int((m2>=0).sum()))); r=np.setdiff1d(r,r[m2[m2>=0]])
        ici=np.diff(x[X]); st=pair.steady(x[X]) if len(X)>6 else 9.; ic=float(np.median(ici[(ici>.3)&(ici<2)])) if ((ici>.3)&(ici<2)).any() else np.nan
        dup=False
        for o in out:
            for p1,p2 in ((o['tx'],x[X]),(o['ty'],y[Y])):
                sh,lag=samewhale(p1,p2)
                if sh>=.35:
                    dup=True
                    if p1 is o['tx'] and -.3<lag<-.004 and not o.get('sw'): o.update(d=d,v=v,twin=twin,sw=1)
        if not dup: out.append(dict(tx=x[X],ty=y[Y],c=c,d=d,v=v,n=len(X),e=e,ici=ic,st=st,twin=twin,X=X,Y=Y))
        # remove: these top clicks, their own surface echo on top, all their bottom clicks
        okx[X]=False; oky[Y]=False
        for d2,v2,k in twin:
            m2=match(x[X],y,c,d2,v2); oky[m2[m2>=0]]=False
        D=x[None]-x[X][:,None]; q=(D>.004)&(D<.30); h=np.histogram(D[q],bins=np.arange(.004,.304,.004))[0]
        if len(h) and h.max()>=max(5,.25*len(X)):
            z=.004+.004*h.argmax(); okx[np.nonzero((D>z-.006)&(D<z+.010))[1]]=False
        # late matches of the same whale on the bottom that top missed: interval filled in along the line
    return out
def dayrun(d,date,units=('303','302')):
    import calendar,time
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); A,B=(track.day(d,u,date,t0) for u in units)
    if A is None or B is None: return None
    a,b=A[0],B[0]; R=[]
    for c in np.arange(30,86400,30.):
        x=a[(a>=c-30)&(a<c+30)]; y=b[(b>=c-33)&(b<c+33)]
        if len(x)>1500 or len(y)<12 or len(x)<12: continue
        for w in window(x,y,c): R.append(w)
    return A,B,R
if __name__=='__main__':
    import pickle,time,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d,date=sys.argv[1:3]; t=time.time(); A,B,R=dayrun(d,date); pickle.dump([{k:v for k,v in w.items() if k not in ('X','Y','ty')} for w in R],open(f'/home/user/lab/w2_{date}.pkl','wb'))
    print(date,len(R),round(time.time()-t),'s')
    f,ax=plt.subplots(3,1,figsize=(24,20)); col=['k','r','b','g','m']
    import collections; cnt=collections.Counter(w['c'] for w in R); seen=collections.Counter()
    for w in R:
        i=seen[w['c']]; seen[w['c']]+=1; k=int(w['c']//28800); ax[k].plot(w['c']/3600,w['d'],'o',ms=2+w['n']/15,c=col[i])
        for z in w['twin']: ax[k].plot(w['c']/3600,z[0],'.',ms=3,c=col[i],alpha=.35)
    for k in range(3): ax[k].set_xlim(8*k,8*k+8); ax[k].set_ylim(-2,2.6); ax[k].grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'/home/user/lab/w2_{date}.png',dpi=50)
    print('windows with whales',len(cnt),'two or more',sum(v>1 for v in cnt.values()))
