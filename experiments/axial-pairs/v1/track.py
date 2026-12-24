"""Follow whales of one day on two far-apart hydrophones by the delay between them.
ridge(): greedy search, in 60 s windows every 30 s, for the delay line (drift up to 1.5 ms/s) that most clicks of both share."""
import sys,os,glob,json; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, numba, pair
W,STEP,TOL,VS=60.,30.,.004,np.arange(-1.5,1.51,.1)/1000
def unping(t,sec,known):
    keep=np.ones(len(t),bool)
    for p in known:
        g=np.arange(p*0.997,p*1.003,4e-6)
        for _ in range(8):
            k=np.flatnonzero(keep)
            if len(k)<40: break
            n,pp,ph=pair.fold(t[k],g,0.003)
            if n*pp/sec<0.3: break
            keep[k[np.abs(pair.off(t[k],pp,ph))<0.004]]=False
    return keep
def day(dirs,u,date,t0):
    T,L,SP,seg=[],[],[],[]
    for f in sorted(glob.glob(f'{dirs}/{u}_{date}_*.npz')):
        z=np.load(f); t=z['t']; k=unping(t,float(z['sec']),(0.7577,1.2231)); s=float(z['start'])-t0
        T.append(t[k]+s); L.append(z['l'][k]); SP.append(z['sp'][k]); seg.append((s,s+float(z['sec']),float(z['noise'])))
    if not T: return None
    T,L,SP=map(np.concatenate,(T,L,SP)); o=np.argsort(T,kind='stable'); return T[o],L[o],SP[o],np.array(seg)
@numba.njit(cache=True)
def best(a,b,ia,ib,ok,lim,tol,vs,mid):
    # all candidate pairs
    I=[];J=[]; j0=0
    for i in range(len(a)):
        while j0<len(b) and b[j0]<a[i]-lim: j0+=1
        j=j0
        while j<len(b) and b[j]<=a[i]+lim:
            if ok[0,i] and ok[1,j]: I.append(i);J.append(j)
            j+=1
    n=len(I); top=0; bd=0.; bv=0.
    if n<8: return top,bd,bv
    d=np.empty(n)
    for v in vs:
        for k in range(n): d[k]=b[J[k]]-a[I[k]]-v*(a[I[k]]-mid)
        s=np.sort(d); e=0
        for q in range(n):
            while e<n and s[e]<=s[q]+2*tol: e+=1
            if e-q>top: top=e-q;bd=s[q]+tol;bv=v
    return top,bd,bv
def beams(a,b,t1,t2,least=8,most=6,lim=1.95):
    out=[]
    for c in np.arange(t1+W/2,t2-W/2+1,STEP):
        x=a[(a>=c-W/2)&(a<c+W/2)]; y=b[(b>=c-W/2-2)&(b<c+W/2+2)]
        if len(x)<least or len(y)<least: continue
        ok=np.ones((2,max(len(x),len(y))),bool)
        for _ in range(most):
            n,d,v=best(x,y,0,0,ok,lim,TOL,VS,c)
            e=(ok[0,:len(x)].sum()*ok[1,:len(y)].sum()/(W+4))*2*TOL   # clicks expected by chance at a delay
            if n<least or n<e+5*np.sqrt(e+1): break
            D=y[None]-x[:,None]-d-v*(x[:,None]-c); i,j=np.nonzero(np.abs(D)<=TOL)
            k=ok[0,i]&ok[1,j]; i,j=i[k],j[k]
            xi=np.unique(x[i]); out.append((c,d,v,len(xi),e,float(np.median(np.diff(xi))) if len(xi)>1 else 0,pair.steady(xi) if len(xi)>5 else 9))
            ok[0,np.unique(i)]=False; ok[1,np.unique(j)]=False
    return np.array(out).reshape(-1,7)
def link(B,gap=360.,step=.03,rate=.0015,least=480.):
    """Join beams of successive windows: predicted delay from the last beams, at most `gap` s apart."""
    live,done=[],[]
    for c in np.unique(B[:,0]):
        now=B[B[:,0]==c]; pairs=[]
        for q,tr in enumerate(live):
            l=tr[-1]; dt=c-l[0]
            v=np.median([z[2] for z in tr[-4:]])
            for r,z in enumerate(now):
                e=abs(z[1]-l[1]-v*dt); m=.008+rate*dt*.5
                if e<min(m,.15) and (z[5]==0 or abs(np.log(z[5]/np.median([k[5] for k in tr[-4:]])))<.6): pairs.append((e/m,q,r))
        uq,ur=set(),set()
        for e,q,r in sorted(pairs):
            if q in uq or r in ur: continue
            uq.add(q);ur.add(r);live[q].append(now[r])
        for r in range(len(now)):
            if r not in ur: live.append([now[r]])
        keep=[]
        for tr in live: (keep if c-tr[-1][0]<=gap else done).append(tr)
        live=keep
    return [np.array(t) for t in done+live if t[-1][0]-t[0][0]+W>=least]
def run(d,date,units=('303','302')):
    import calendar,time
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); A,B=(day(d,u,date,t0) for u in units)
    if A is None or B is None: return None
    lo,hi=0,86400
    return A,B,beams(A[0],B[0],lo,hi)
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,time
    d,date=sys.argv[1:3]; t=time.time(); A,B,b=run(d,date); T=link(b); print(date,'clicks',len(A[0]),len(B[0]),'beams',len(b),'tracks',len(T),round(time.time()-t),'s')
    np.savez(f'/home/user/lab/trk_{date}.npz',b=b)
    f,ax=plt.subplots(3,1,figsize=(24,20))
    for k in range(3):
        q=(b[:,0]>=k*28800)&(b[:,0]<(k+1)*28800); ax[k].scatter(b[q,0]/3600,b[q,1],s=b[q,3]/3,c=b[q,5],cmap='viridis',vmin=.4,vmax=1.4)
        for r in T:
            if r[0,0]/3600<(k+1)*8 and r[-1,0]/3600>=k*8: ax[k].plot(r[:,0]/3600,r[:,1],lw=.7,c='r')
        ax[k].set_xlim(k*8,k*8+8); ax[k].set_ylim(-2,2); ax[k].grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'/home/user/lab/trk_{date}.png',dpi=50)
    for r in T: print('%6.2f h  %4.0f min  delay %.2f..%.2f  clicks/beam %.0f  ici %.2f  steady %.3f fill %.2f'%(r[0,0]/3600,(r[-1,0]-r[0,0])/60,r[0,1],r[-1,1],np.median(r[:,3]),np.median(r[:,5]),np.median(r[:,6]),len(r)/((r[-1,0]-r[0,0])/30+1)))
