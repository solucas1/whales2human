"""Dive table, second tracker (amendment 1): table2.py CLICKDIR DATE... -> dt2_DATE.pkl . No outcome is computed."""
import sys,pickle,calendar,time; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, track, company, whale2, pair
from follow import follow
from events import gaps
from refine import grow,edge,near
def txmap(R,t):
    by={}
    for w in R: by.setdefault(w['c'],[]).append(w)
    out={}
    for row in t:
        for w in by.get(row[0],[]):
            if w['n']==row[3] and (w['ici']==row[4] or row[4]!=row[4]): out[row[0]]=w['tx']; break
    return out
def level(x,T,L): return L[np.searchsorted(T,x).clip(0,len(T)-1)]
def along(x,t,b,w=.006,sh=0.):
    """clicks x that have a bottom click on the dive's line or its echo line"""
    p=np.interp(x,t[:,0],t[:,1])+sh; m=near(x+p,b,w); h=t[:,2]==t[:,2]
    return m|near(x+p+np.interp(x,t[h,0],t[h,2]),b,w) if h.sum()>=4 else m
def ghosts(D,b):
    """a dive whose top clicks mostly lie on the line of a longer dive heard at the same time is the same whale again"""
    D=sorted(D,key=lambda f:-len(f['X'])); out=[]
    for f in D:
        bad=False
        for g in out:
            lo,hi=max(f['start'],g['start']),min(f['end'],g['end']); x=f['X'][(f['X']>=lo)&(f['X']<=hi)]
            if hi-lo<.5*(f['end']-f['start']) or len(x)<20: continue
            s=along(x,g['track'],b).mean()-np.mean([along(x,g['track'],b,sh=o).mean() for o in (-.09,-.07,.07,.09)])
            y=x+np.interp(x,f['track'][:,0],f['track'][:,1]); u=near(y,g['X']+np.interp(g['X'],g['track'][:,0],g['track'][:,1]),.006).mean()
            f.setdefault('ghost',[]).append((s,u))
            if s>.35 or u>.45: bad=True;break
        if not bad: out.append(f)
    return sorted(out,key=lambda f:f['start'])
def lagscore(t,c1,c2,lag,w=.006):
    """pairs of clicks at a lag in (c1,c2), above chance, in standard errors, and per minute"""
    x=t[(t>=c1)&(t<c2)]
    if len(x)<5: return 0.,0.
    n=near(x+lag,t,w).sum(); e=np.mean([near(x+lag+o,t,w).sum() for o in (-.075,-.06,-.045,-.03,.03,.045,.06,.075)]); return (n-e)/np.sqrt(e+1),(n-e)/(c2-c1)*60
def goeson(H,x,end,echo):
    """evidence after `end` that this whale still clicks on one hydrophone. x: its clicks there; echo: lag of its echo there or nan.
    -> echo score after the end, same before it, longest similar train after"""
    T,L,S,_=H; r=dict(after=0.,before=0.,rate=0.,rate0=0.,train=0)
    if echo==echo and echo>.012:
        best_=max(((lagscore(T,end+20,end+140,echo+o),o) for o in np.arange(-.03,.031,.01)),key=lambda z:z[0][0]); b0=max((lagscore(T,end-140,end-20,echo+o) for o in (-.01,0,.01)),key=lambda z:z[0])
        r.update(after=best_[0][0],rate=best_[0][1],before=b0[0],rate0=b0[1])
    k=x[-40:]; lv=np.median(level(k,T,L)); d=np.diff(k); d=d[(d>.3)&(d<2)]; ic=np.median(d) if len(d)>4 else np.nan
    for a in company.trains(T,L,S,end+65,np.array([]),most=8,full=True):
        d=np.median(np.diff(a))
        if abs(np.median(level(a,T,L))-lv)<=4 and (ic!=ic or abs(np.log(d/ic))<.25 or abs(np.log(2*d/ic))<.15): r['train']=max(r['train'],len(a))
    return r
def topecho(T,x):
    D=T[None]-x[-300:,None]; h=np.histogram(D[(D>.012)&(D<.30)],bins=np.arange(.012,.301,.004))[0]
    if not len(h): return np.nan
    e=np.median(h); return .014+.004*h.argmax() if h.max()>=e+6*np.sqrt(e+1) else np.nan
def judge(f):
    """the whale goes on on one hydrophone"""
    return [bool((g['after']>=4 and g['rate']>=.3*max(g['rate0'],1)) or g['train']>=20) for g in f['go']]
def table(d,date,R=None,H=None,lo=0.,hi=86400.):
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); H=H or [track.day(d,u,date,t0) for u in ('303','302')]
    if H[0] is None or H[1] is None: return dict(date=date,t0=t0,dives=[],pairs=np.zeros((0,0),bool),gaps=np.array([[-1e9,1e9]]))
    R=R if R is not None else pickle.load(open(f'/home/user/lab/w2_{date}.pkl','rb')); T=follow(R); a,b=H[0][0],H[1][0]
    G=np.vstack([gaps(h[3]) for h in H]); M=[txmap(R,t) for t in T]; D=[]
    for i,t in enumerate(T):
        ic=np.nanmedian(t[:,4]); sp=np.nanmedian(t[:,2]) if (t[:,2]==t[:,2]).any() else np.nan
        def taken(c):
            out=[]; di=np.interp(c,t[:,0],t[:,1])
            for j,u in enumerate(T):
                if j==i or c not in M[j]: continue
                z=np.interp(c,u[:,0],u[:,1])-di; s2=np.nanmedian(u[:,2]) if (u[:,2]==u[:,2]).any() else np.nan
                if abs(z)<.03 or min(abs(abs(z)-ic),abs(abs(z)-2*ic))<.04 or abs(z-sp)<.05 or abs(z+s2)<.05: continue
                out.append(M[j][c])
            return np.unique(np.concatenate(out)) if out else np.array([])
        q,tx=grow(t,a,b,taken,lo,hi); X=[M[i].get(c,tx.get(c)) for c in q[:,0]]; X=[x for x in X if x is not None]
        X=np.unique(np.concatenate(X)) if X else np.array([])
        if len(X)<10: continue
        en,_=edge(q,a,b,taken,1); st,_=edge(q,a,b,taken,-1)
        more=a[(a>X[-1])&(a<=en)]; X=np.union1d(X[(X>=st)&(X<=en)],more[along(more,q,b)]) if en>st else X
        if len(X)<10: continue
        x=X[-10:]; dl=np.interp(x,q[:,0],q[:,1]); has=q[:,2]==q[:,2]
        D.append(dict(start=float(X[0]),end=float(min(x[-1],x[-1]+dl[-1])),d=float(np.median(q[:,1])),sep=float(np.median(q[has,2])) if has.sum()>=4 else np.nan,
            maxsep=float(q[has,2].max()) if has.any() else np.nan,ici=float(ic),n=float(np.median(q[:,3])),track=q,X=X))
    D=ghosts(D,b)
    for f in D:
        X,q=f['X'],f['track']; has=q[:,2]==q[:,2]; en=X[-1]; dl=np.interp(X,q[:,0],q[:,1])
        f['go']=[goeson(H[0],X,en,topecho(a,X)),goeson(H[1],X+dl,en+dl[-1],float(np.median(q[has,2][-6:])) if has.sum()>=4 else np.nan)]
        f['goes_on']=judge(f); f['gapstart']=bool(((G[:,1]>f['start']-60)&(G[:,0]<f['start'])).any()); f['gapend']=bool(((G[:,0]<f['end']+600)&(G[:,1]>f['end'])).any()); nz=[]
        for h in H:
            z=[s[2] for tt in (f['end']-120,f['end']+60) for s in h[3] if s[0]<=tt<s[1]]; nz.append(z[1]-z[0] if len(z)==2 else 0)
        f['noise']=max(nz); f['whole']=not(f['gapstart'] or f['gapend'] or any(f['goes_on']) or f['noise']>=3)
    return dict(date=date,t0=t0,dives=D,pairs=pairs(D),gaps=G)
def pairs(D):
    n=len(D); P=np.zeros((n,n),bool)
    for i in range(n):
        for j in range(i):
            a,b=D[i],D[j]
            if abs(a['d']-b['d'])<.06 or any(q['sep']==q['sep'] and abs(p['d']-q['d']-q['sep'])<.03 for p,q in ((a,b),(b,a))): continue
            lo,hi=max(a['start'],b['start']),min(a['end'],b['end'])
            if hi>lo:
                x,y=a['X'],b['X']; bad=tot=0
                for c in np.arange(lo,hi,60.):
                    p,q=x[(x>=c)&(x<c+60)],y[(y>=c)&(y<c+60)]
                    if min(len(p),len(q))>=12: tot+=1; bad+=whale2.samewhale(p,q)[0]>=.35
                if tot and bad/tot>.25: continue
            P[i,j]=P[j,i]=True
    return P
if __name__=='__main__':
    from table import ncall
    for date in sys.argv[2:]:
        r=table(sys.argv[1],date); pickle.dump(r,open(f'/home/user/lab/dt2_{date}.pkl','wb')); D=r['dives']
        print(date,'dives',len(D),'whole',sum(f['whole'] for f in D),'goes on',sum(any(f['goes_on']) for f in D),'gap',sum(f['gapstart'] or f['gapend'] for f in D),'caller ends',ncall(r),flush=True)
