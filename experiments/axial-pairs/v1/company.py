"""Minutes in which another whale than the followed one is heard, on either hydrophone alone. Window 90 s every 30 s."""
import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, pair, track, whale2, calendar, time
from follow import follow
def near(t,ref,w): 
    if not len(ref): return np.zeros(len(t),bool)
    j=np.searchsorted(ref,t).clip(1,len(ref)-1) if len(ref)>1 else np.zeros(len(t),int)
    return np.minimum(np.abs(ref[j]-t),np.abs(ref[j-1]-t))<w
def trains(t,l,sp,c,own,most=3,full=False):
    k=(t>=c-45)&(t<c+45); x,lv,s=t[k],l[k].astype(float),sp[k]
    if len(x)<15: return []
    if len(x)>700: o=np.sort(np.argsort(lv)[-700:]); x,lv,s=x[o],lv[o],s[o]
    out=[]
    for sc,q in pair.chains(x,lv,price=25.,most=most+2):
        a=x[q]
        if len(q)<20 or not .002<pair.steady(a)<.08 or not pair.whale(a,s[q],True): continue
        sh=whale2.samewhale(own,a,R=2.6)[0] if len(own)>=8 else 0
        out.append(a if full else (c,len(q),float(np.median(np.diff(a))),float(np.median(lv[q])),sh,a[0],a[-1]))
    return out
def run(d,date):
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); A,B=(track.day(d,u,date,t0) for u in ('303','302'))
    R=[w for w in pickle.load(open(f'/home/user/lab/w2_{date}.pkl','rb'))]; T=follow(R); a,b=A[0],B[0]; res=[]
    for i,t in enumerate(T):
        if len(t)<20 or t[-1,0]-t[0,0]<900: continue
        for c in np.arange(t[0,0],t[-1,0]+1,30.):
            k=np.abs(t[:,0]-c).argmin(); 
            if abs(t[k,0]-c)>60: res.append((i,c,-1,-1,[],[])); continue
            d0=t[k,1]; s=t[k,2]
            # own clicks: pairs matched along the direct line or the echo line, +-40 ms for the drift inside 90 s
            x=a[(a>=c-50)&(a<c+50)]; y=b[(b>=c-54)&(b<c+54)]
            v=np.interp(x,t[:,0],t[:,1]); m=near(x+v,y,.012); ox=x[m]
            lines=[0.]+([s] if s==s else []); oy=np.concatenate([ox+np.interp(ox,t[:,0],t[:,1])+z for z in lines]); oy.sort()
            r1=trains(A[0],A[1],A[2],c,ox); r2=trains(B[0],B[1],B[2],c,oy)
            res.append((i,c,len(ox),0,r1,r2))
    pickle.dump((T,res),open(f'/home/user/lab/co_{date}.pkl','wb')); return T,res
if __name__=='__main__':
    for date in sys.argv[2:]:
        T,res=run(sys.argv[1],date); print(date)
        for i in sorted({r[0] for r in res}):
            q=[r for r in res if r[0]==i]; f=lambda r,k:any(z[4]<.3 for z in r[k])
            s=''.join('T' if f(r,4) and f(r,5) else 't' if f(r,4) else 'b' if f(r,5) else '.' if r[2]>=0 else ' ' for r in q); print(f'  {i:2d} {q[0][1]/3600:.2f}h {s}')
