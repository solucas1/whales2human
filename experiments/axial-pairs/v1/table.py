"""Dive table of a day: table.py CLICKDIR DATE... -> dt_DATE.pkl : dives, flags, admissible pairs, gaps. No outcome is computed."""
import sys,pickle,calendar,time; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, track, company, whale2
from follow import follow
from events import gaps
def clicks(R,t):
    """top clicks matched in the windows of a dive"""
    by={}
    for w in R: by.setdefault(w['c'],[]).append(w)
    out=[]
    for row in t:
        c,n,ici=row[0],row[3],row[4]
        for w in by.get(c,[]):
            if w['n']==n and (w['ici']==ici or ici!=ici): out.append(w['tx']); break
    return np.unique(np.concatenate(out)) if out else np.array([])
def own_goes_on(H,last,t_end):
    for a in company.trains(H[0],H[1],H[2],t_end+15,np.array([]),most=8,full=True):
        if company.near(last,a,.008).sum()>=5 and a[-1]>t_end+30: return True
    return False
def table(d,date,R=None,H=None):
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); H=H or [track.day(d,u,date,t0) for u in ('303','302')]
    if H[0] is None or H[1] is None: return dict(date=date,t0=t0,dives=[],pairs=np.zeros((0,0),bool),gaps=np.array([[-1e9,1e9]]))
    R=R if R is not None else pickle.load(open(f'/home/user/lab/w2_{date}.pkl','rb')); T=follow(R)
    G=np.vstack([gaps(h[3]) for h in H]); D=[]
    for t in T:
        X=clicks(R,t)
        if len(X)<10: continue
        x=X[-10:]; dl=np.interp(x,t[:,0],t[:,1]); end=float(min(x[-1],x[-1]+dl[-1])); st=float(X[0]); has=t[:,2]==t[:,2]
        f=dict(start=st,end=end,d=float(np.median(t[:,1])),sep=float(np.median(t[has,2])) if has.sum()>=4 else np.nan,
               maxsep=float(t[has,2].max()) if has.any() else np.nan,ici=float(np.nanmedian(t[:,4])),n=float(np.median(t[:,3])))
        f['gapstart']=bool(((G[:,1]>st-60)&(G[:,0]<st)).any()); f['gapend']=bool(((G[:,0]<end+600)&(G[:,1]>end)).any())
        go=[own_goes_on(H[0],x,x[-1]),own_goes_on(H[1],x+dl,x[-1]+dl[-1])]; f['goes_on']=go
        nz=[]
        for h in H:
            q=[s[2] for tt in (end-120,end+60) for s in h[3] if s[0]<=tt<s[1]]; nz.append(q[1]-q[0] if len(q)==2 else 0)
        f['noise']=max(nz); f['whole']=not(f['gapstart'] or f['gapend'] or any(go) or f['noise']>=3); f['track']=t; f['X']=X; D.append(f)
    n=len(D); P=np.zeros((n,n),bool)
    for i in range(n):
        for j in range(i):
            a,b=D[i],D[j]
            if abs(a['d']-b['d'])<.06: continue
            if any(q['sep']==q['sep'] and abs(p['d']-q['d']-q['sep'])<.03 for p,q in ((a,b),(b,a))): continue
            lo,hi=max(a['start'],b['start']),min(a['end'],b['end'])
            if hi>lo:
                x,y=a['X'],b['X']; bad=tot=0
                for c in np.arange(lo,hi,60.):
                    p,q=x[(x>=c)&(x<c+60)],y[(y>=c)&(y<c+60)]
                    if min(len(p),len(q))>=12: tot+=1; bad+=whale2.samewhale(p,q)[0]>=.35
                if tot and bad/tot>.25: continue
            P[i,j]=P[j,i]=True
    return dict(date=date,t0=t0,dives=D,pairs=P,gaps=G)
def ncall(r):
    D=r['dives']; n=len(D)
    return sum(D[i]['whole'] and any(r['pairs'][i,j] and D[j]['start']<D[i]['end']-300 and D[j]['end']>D[i]['end']+15 for j in range(n)) for i in range(n))
if __name__=='__main__':
    for date in sys.argv[2:]:
        r=table(sys.argv[1],date); pickle.dump(r,open(f'/home/user/lab/dt_{date}.pkl','wb')); D=r['dives']
        print(date,'dives',len(D),'whole',sum(f['whole'] for f in D),'goes on',sum(any(f['goes_on']) for f in D),'gap',sum(f['gapstart'] or f['gapend'] for f in D),'noise',sum(f['noise']>=3 for f in D),'caller ends',ncall(r),flush=True)
