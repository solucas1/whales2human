"""Whole dives. A track holds the direct delay d and, where heard, the echo line d+sep; a window's whale may be seen by either line."""
import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np
GAP=300.
def lines(w):
    """candidate lines of a window's whale: main d and beams of the same top clicks, without beams one or two click intervals away"""
    L=[(w['d'],w['v'],w['n'])]; ic=w['ici']
    for d,v,k in w['twin']:
        if k<max(8,.2*w['n']): continue
        if ic==ic and any(abs(abs(d-w['d'])-m*ic)<.03 for m in (1,2)): continue
        if .03<abs(d-w['d'])<1.0: L.append((d,v,k))
    return sorted(L)
class Track:
    def __init__(s,c,w,L):
        s.obs=[]; s.add(c,w,L[0][0],(L[-1][0]-L[0][0]) if len(L)>1 else np.nan,L[0][1])
    def add(s,c,w,d,sep,v): s.obs.append([c,d,sep,w['n'],w['ici'],w['st'],v])
    def pred(s,c):
        o=np.array(s.obs[-8:]); l=o[-1]; v=0.
        if len(o)>=3 and o[-1,0]-o[0,0]>=60: v=np.clip(np.polyfit(o[:,0]-l[0],o[:,1],1)[0],-.0006,.0006)
        else: v=np.clip(l[6],-.0006,.0006)
        q=[x[2] for x in s.obs[-12:] if x[2]==x[2]]; dt=c-l[0]
        return l[1]+v*min(dt,120),(np.median(q[-4:]) if q else np.nan),.012+.0006*min(dt,150)
def fix(t):
    """points without an echo line that lie on the echo line of their neighbours are moved down to the direct line"""
    return t
def join(T):
    """pieces of one dive: the next begins 0 to 300 s after the end (or overlaps by at most 120 s) and either of its lines
    continues either line of the first within 0.06 s"""
    T=sorted([t for t in T if len(t)>=4],key=lambda t:t[0,0]); ch=True
    while ch:
        ch=False
        for i in range(len(T)):
            for j in range(len(T)):
                if i==j: continue
                a,b=T[i],T[j]; g=b[0,0]-a[-1,0]
                if not -120<=g<=GAP or b[-1,0]<=a[-1,0] or a[0,0]>=b[0,0]: continue
                sa=np.nanmedian(a[-10:,2]) if (a[-10:,2]==a[-10:,2]).any() else np.nan; sb=np.nanmedian(b[:10,2]) if (b[:10,2]==b[:10,2]).any() else np.nan
                m=.05+.0002*max(g,0); x,y=a[-1,1],b[0,1]
                if abs(np.log(np.nanmedian(a[:,4])/np.nanmedian(b[:,4])))>.45: continue
                if abs(x-y)<m: pass
                else: continue
                T[i]=np.vstack([a,b[b[:,0]>a[-1,0]]]); del T[j]; ch=True; break
            if ch: break
    return T
def follow(R,least=480.):
    byc={}
    for w in R: byc.setdefault(w['c'],[]).append(w)
    live,done=[],[]
    for c in sorted(byc):
        done+=[t for t in live if c-t.obs[-1][0]>GAP]; live=[t for t in live if c-t.obs[-1][0]<=GAP]
        W=sorted(byc[c],key=lambda w:-w['n']); used=set()
        cand=[]
        for q,t in enumerate(live):
            p,sp,tol=t.pred(c); nsp=sum(o[2]==o[2] and c-o[0]<=240 for o in t.obs[-10:])
            ic0=np.median([o[4] for o in t.obs[-6:] if o[4]==o[4]] or [np.nan])
            for r,w in enumerate(W):
                L=lines(w)
                if ic0==ic0 and w['ici']==w['ici'] and abs(np.log(w['ici']/ic0))>.5 : continue
                own=-.02*len(t.obs)**.5; big=[x for x in L if x[2]>=max(8,.2*w['n'])]
                if len(big)>1:            # two lines: the lower one came straight, the upper one by the surface
                    lo=big[0]; up=min(big[1:],key=lambda x:abs(x[0]-lo[0]-(sp if sp==sp else .3))); sep=up[0]-lo[0]
                    if abs(lo[0]-p)<tol: cand.append((abs(lo[0]-p)/tol+own-.3,q,r,lo[0],sep,lo[1]))
                    elif (sp!=sp or (nsp<3 and len(t.obs)<20)) and abs(up[0]-p)<tol and lo[2]>=.4*up[2] and lo[2]>=12: cand.append((abs(up[0]-p)/tol+own,q,r,lo[0],sep,lo[1]))   # began on the echo
                    if abs(w['d']-p)<tol and w['d']!=lo[0]: cand.append((abs(w['d']-p)/tol+own-.1*(sp!=sp),q,r,w['d'],np.nan,w['v']))
                else:
                    d,v,k=big[0] if big else L[0]
                    if abs(d-p)<tol: cand.append((abs(d-p)/tol+own,q,r,d,np.nan,v))
                    if nsp>=3 and sp>.03 and abs(d-p-sp)<tol*1.5: cand.append((abs(d-p-sp)/tol+own+.1,q,r,p,d-p,v))
        tq=set()
        for e,q,r,d,sep,v in sorted(cand,key=lambda z:z[0]):
            if q in tq or r in used: continue
            tq.add(q); used.add(r); live[q].add(c,W[r],d,sep,v)
        for r,w in enumerate(W):
            if r in used: continue
            L=lines(w); dup=False
            for q in range(len(live)):       # another view of a whale already matched here
                if live[q].obs[-1][0]!=c and len(live[q].obs)<10: continue
                p,sp=live[q].obs[-1][1:3]; ic=live[q].obs[-1][4]
                pp,ss,_=live[q].pred(c); refs=[p,pp]+([p+ss] if ss==ss else [])
                refs+=[x+m*ic for x in list(refs) for m in (-2,-1,1,2) if ic==ic]
                if c-live[q].obs[-1][0]<=120 and min(abs(w['d']-x) for x in refs)<.025: dup=True
            if not dup: live.append(Track(c,w,L))
        k=[]
        for t in live: (k if c-t.obs[-1][0]<=GAP else done).append(t)
        live=k
    T=[fix(np.array(t.obs)) for t in done+live]
    T=join(T)
    T=[t for t in T if t[-1,0]-t[0,0]+60>=least and len(t)>=8 and np.median(t[:,3])>=12 and .004<=np.median(t[:,5])<.1]
    # one whale seen by two lines: overlapping tracks a steady echo apart, sharing most of the shorter one's time
    T.sort(key=lambda t:-len(t)); out=[]
    for t in T:
        bad=False
        for u in out:
            k=(t[:,0]>=u[0,0])&(t[:,0]<=u[-1,0])
            if k.mean()<.5: continue
            d=t[k,1]-np.interp(t[k,0],u[:,0],u[:,1]); s=u[u[:,2]==u[:,2]]
            sp=np.interp(t[k,0],s[:,0],s[:,2]) if len(s)>4 else np.full(k.sum(),np.nan); ic=np.nanmedian(u[:,4])
            if (np.abs(d)<.04).mean()>.5 or np.nanmean(np.abs(d-sp)<.05)>.4 or np.nanmean(np.abs(d+sp)<.05)>.4 or (np.abs(np.abs(d)-ic)<.06).mean()>.5: bad=True
        if not bad: out.append(t)
    return sorted(out,key=lambda t:t[0,0])
def show(date,T,R):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(3,1,figsize=(24,18))
    for k in range(3):
        a=ax[k]; q=[w for w in R if k*28800<=w['c']<(k+1)*28800]; a.plot([w['c']/3600 for w in q],[w['d'] for w in q],'.',c='.6',ms=4)
        for i,t in enumerate(T):
            if t[0,0]<(k+1)*28800 and t[-1,0]>=k*28800:
                c=f'C{i%10}'; a.plot(t[:,0]/3600,t[:,1],'-',c=c,lw=2.5); a.plot(t[:,0]/3600,t[:,1]+t[:,2],'.',c=c,ms=3); a.text(t[0,0]/3600,t[0,1]-.18,str(i),color=c,fontsize=14)
        a.set_xlim(8*k,8*k+8); a.set_ylim(-2,2.2); a.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(f'/home/user/lab/f_{date}.png',dpi=48); plt.close()
if __name__=='__main__':
    for f in sys.argv[1:]:
        date=f[-14:-4]; R=pickle.load(open(f,'rb')); T=follow(R); show(date,T,R)
        P=[(i,j) for i in range(len(T)) for j in range(i) if min(T[i][-1,0],T[j][-1,0])-max(T[i][0,0],T[j][0,0])>=300]
        print(date,'dives',len(T),'overlapping',P); print('  ',[f'{i}:{t[0,0]/3600:.2f}-{t[-1,0]/3600:.2f}' for i,t in enumerate(T)])
