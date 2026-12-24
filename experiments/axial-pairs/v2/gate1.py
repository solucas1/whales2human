"""Gate 1: 40 real dives copied click by click into two group days at a free delay. Prints the four rates."""
import sys,os,pickle,calendar,time; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, track, whale2, table
from company import near
from concurrent.futures import ProcessPoolExecutor
SRC=['2022-05-03','2022-07-06','2022-10-14','2022-10-01','2022-09-09','2022-09-15','2022-07-13','2022-12-25','2022-06-12','2022-03-29','2022-02-13']
HOST=['2022-02-13','2022-03-29']
def day(date):
    f=f'/home/user/lab/daycache/{date}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); return [track.day('/home/user/lab/dev',u,date,t0) for u in ('303','302')]
def pick(t,ref,w):
    j=np.searchsorted(t,ref).clip(1,len(t)-1); j=np.where(np.abs(t[j-1]-ref)<np.abs(t[j]-ref),j-1,j); return np.unique(j[np.abs(t[j]-ref)<=w])
def wins(a,b,c1,c2):
    R=[]
    for c in np.arange(30.+30*np.ceil((c1-30)/30),c2,30.):
        x=a[(a>=c-30)&(a<c+30)]; y=b[(b>=c-33)&(b<c+33)]
        if 12<=len(x)<=1500 and len(y)>=12: R+=whale2.window(x,y,c)
    return R
def merge(H,t,l,sp):
    keep=~near(t,H[0],.003); T=np.r_[H[0],t[keep]]; o=np.argsort(T,kind='stable')
    return (T[o],np.r_[H[1],l[keep]][o],np.vstack([H[2],sp[keep]])[o],H[3])
def cover(q,line,s,e):
    """share of the planted span that this dive covers on the planted line"""
    t=q['track']; k=(t[:,0]>=s)&(t[:,0]<=e)&(np.abs(t[:,1]-line(t[:,0]))<.03); return k.sum()*30/(e-s) if k.any() else 0
def plant(a):
    k,src,i,host,cut,seed=a; rng=np.random.default_rng(seed); f=pickle.load(open(f'/home/user/lab/dt_{src}.pkl','rb'))['dives'][i]
    S=day(src); X=f['X']; t=f['track']; d=np.interp(X,t[:,0],t[:,1]); has=t[:,2]==t[:,2]
    ia=pick(S[0][0],X,.0005); ib=pick(S[1][0],X+d,.012)
    if has.sum()>=4: ib=np.union1d(ib,pick(S[1][0],X+d+np.interp(X,t[has,0],t[has,2]),.012))
    H=day(host); r=pickle.load(open(f'/home/user/lab/dt_{host}.pkl','rb')); L=X[-1]-X[0]
    lo=min(q['start'] for q in r['dives']); hi=max(q['end'] for q in r['dives'])
    for _ in range(4000):
        s=rng.uniform(lo,hi-300); off=s-X[0]; e=s+L
        if ((r['gaps'][:,1]>s-120)&(r['gaps'][:,0]<e+700)).any(): continue
        dd=rng.uniform(-1.4,1.5)-np.median(d); line=lambda c,off=off,dd=dd: np.interp(c-off,t[:,0],t[:,1])+dd
        if np.abs(line(np.linspace(s,e,50))).max()>1.75: continue
        bad=False
        for q in r['dives']:
            w=q['track']; g=(w[:,0]>s-300)&(w[:,0]<e+600)
            if g.any():
                z=line(w[g,0]); m=np.abs(w[g,1]-z).min()
                if q['sep']==q['sep']: m=min(m,np.abs(w[g,1]+q['sep']-z).min())
                if m<.15: bad=True;break
        if not bad: break
    else: return None
    A=[S[0][0][ia]+off,S[0][1][ia],S[0][2][ia]]; B=[S[1][0][ib]+off+dd,S[1][1][ib],S[1][2][ib]]; true=float(min(X[-1]+off,X[-1]+off+d[-1]+dd))
    if cut:
        P=A if cut==1 else B; g=P[0]<true-300; P[:]=[p[g] for p in P]
    G=[merge(H[0],*A),merge(H[1],*B)]; return H,G,A,B,line,s,e,L,true,f
def one(a):
    k,src,i,host,cut,seed=a; z=plant(a)
    if z is None: return k,src,i,host,cut,None
    H,G,A,B,line,s,e,L,true,f=z; c1,c2=s-900,e+900
    res=[]
    for h in (H,G):
        R=wins(h[0][0],h[1][0],c1,c2); res.append(table.table(None,host,R=R,H=h)['dives'])
    own=[q for q in res[1] if cover(q,line,s,e)>.1]; best=max(own,key=lambda q:cover(q,line,s,e),default=None)
    new=[q for q in res[1] if q is not best and cover(q,line,s,e)<=.1 and min(q['end'],e)-max(q['start'],s)>=300 and not any(abs(q['d']-h['d'])<.05 and min(q['end'],h['end'])-max(q['start'],h['start'])>.4*(q['end']-q['start']) for h in res[0])]
    return k,src,i,host,cut,dict(L=L/60,n=f['n'],s=s,true=true,cov=cover(best,line,s,e) if best else 0,err=best['end']-true if best else None,pieces=len(own),false=len(new),whole=best['whole'] if best else None,goes=best['goes_on'] if best else None,falsed=[round(q['d'],2) for q in new])
if __name__=='__main__':
    rng=np.random.default_rng(1); C=[]
    for s in SRC:
        for i,f in enumerate(pickle.load(open(f'/home/user/lab/dt_{s}.pkl','rb'))['dives']):
            if f['whole'] and f['end']-f['start']>=720: C.append((s,i))
    print('sources',len(C)); C=[C[k] for k in rng.permutation(len(C))[:40]]
    J=[(k,*c,HOST[k%2],0,100+k) for k,c in enumerate(C)]+[(40+k,*c,HOST[k%2],1+k//2%2,100+k) for k,c in enumerate(C[:20])]
    O=[]
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(one,J): O.append(o); print(*o[:5],{k:(round(v,2) if isinstance(v,float) else v) for k,v in o[5].items()} if o[5] else 'no room',flush=True)
    pickle.dump(O,open('/home/user/lab/gate1.pkl','wb'))
    U=[o[5] for o in O if o[4]==0 and o[5]]; Z=[o[5] for o in O if o[4] and o[5]]
    good=[u['err'] is not None and abs(u['err'])<=60 and u['pieces']==1 for u in U]
    print('uncut',len(U),'one dive, end within 60 s',np.mean(good),'| end within 60 s',np.mean([u['err'] is not None and abs(u['err'])<=60 for u in U]),'| no false second',np.mean([u['false']==0 for u in U]),'| uncut refused by own-train',np.mean([any(u['goes'] or [0]) for u in U]),'| cut refused',sum(any(u['goes'] or [0]) for u in Z),'of',len(Z))
