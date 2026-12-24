"""Candidate events per day, without saying when the listener stops: A's dive ends while B hunts."""
import sys,pickle,calendar,time,glob; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, track, whale2, company
from follow import follow
def gaps(seg):
    s=seg[np.argsort(seg[:,0])]; e=np.maximum.accumulate(s[:,1]); k=np.flatnonzero(s[1:,0]-e[:-1]>1.); return np.array([(-1e9,s[0,0])]+[(e[i],s[i+1,0]) for i in k]+[(e[-1],1e9)])
def joint(A,B):
    ga,gb=gaps(A[3]),gaps(B[3]); return np.vstack([ga,gb])
def quiet(H,T,b,t0,ic,hyd):
    """does a train with A's interval (within 15%) that is not B's go on alone on this hydrophone between t0+30 and t0+300 for 60 s or more"""
    n=0
    for c in np.arange(t0+60,t0+301,30.):
        k=np.abs(b[:,0]-c).argmin(); own=np.array([])
        if abs(b[k,0]-c)<=60:
            tt=T[0][0]; x=tt[(tt>=c-50)&(tt<c+50)]; o=T[1][0]; y=o[(o>=c-54)&(o<c+54)]; v=np.interp(x,b[:,0],b[:,1]); ox=x[company.near(x+v,y,.012)]
            s=b[k,2]; own=ox if hyd==0 else np.sort(np.concatenate([ox+np.interp(ox,b[:,0],b[:,1])+z for z in ([0.]+([s] if s==s else []))]))
        r=company.trains(H[0],H[1],H[2],c,own); n+=any(z[4]<.3 and abs(np.log(z[2]/ic))<.15 for z in r)
    return n
def events(d,date):
    t0=calendar.timegm(time.strptime(date,'%Y-%m-%d')); H=[track.day(d,u,date,t0) for u in ('303','302')]
    if H[0] is None or H[1] is None: return [],[]
    T=follow(pickle.load(open(f'/home/user/lab/w2_{date}.pkl','rb'))); G=joint(*H); out=[]
    for i,a in enumerate(T):
        for j,b in enumerate(T):
            if i==j or not a[-1,0]+30<b[-1,0]: continue
            ov=a[-1,0]-max(a[0,0],b[0,0])
            if ov<300: continue
            k=a[:,0]>=b[0,0]; dd=np.abs(a[k,1]-np.interp(a[k,0],b[:,0],b[:,1])); sp=b[b[:,2]==b[:,2]]; de=np.abs(a[k,1]-np.interp(a[k,0],b[:,0],b[:,1])-(np.interp(a[k,0],sp[:,0],sp[:,2]) if len(sp)>3 else 9))
            ia,ib=np.nanmedian(a[:,4]),np.nanmedian(b[:,4])
            why=''
            if np.median(dd)<.06: why='same line'
            elif np.median(de)<.03: why='echo line'
            elif ((G[:,0]>=a[-1,0]-30)&(G[:,0]<=a[-1,0]+600)).any(): why='gap'
            elif a[-1,0]-a[0,0]<480: why='short'
            else:
                q=[quiet(H[h],H,b,a[-1,0],ia,h) for h in (0,1)]
                if max(q)>=2: why=f'goes on alone {q}'
            out.append((date,i,j,round(a[-1,0]/3600,3),round(ov/60),round(float(np.median(dd)),2),round(ia,2),round(ib,2),why))
    return T,out
if __name__=='__main__':
    for date in sys.argv[2:]:
        T,o=events(sys.argv[1],date); print(date,'dives',len(T),'pairs',len(o),'good',sum(e[-1]=='' for e in o),flush=True)
        for e in o: print('   ',*e[1:])
