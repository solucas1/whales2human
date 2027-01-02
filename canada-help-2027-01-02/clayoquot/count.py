"""Blind count: beginnings after 15 silent minutes with another whale followed 4 min before and after. Prints counts only, never a bearing change.
Rules fixed before any sound of the pilot was tracked: beginner 20+ clicks within 4 deg in a minute, steady (far.STEADY), middle interval < 1.4 s; <=3 clicks within 6 deg in the 15 min before;
coverage unbroken 15 min before to 5 min after. Listener: track 15+ deg from the beginner with a steady window in every of the 4 minutes before and after."""
import glob,sys
from pathlib import Path
import numpy as np
import box,far,hear
from multiprocessing import get_context
L=box.L;T=far.turn
def load(p):
    with np.load(p) as z:return hear.when(Path(p).stem).timestamp(),float(z['sec']),z['d'].astype(float)
def chunks(fs):
    """runs of files with holes under 2 s"""
    out=[]
    for p in sorted(fs):
        t=hear.when(Path(p).stem).timestamp()
        if out and abs(t-out[-1][-1][0]-300)<2:out[-1].append((t,p))
        else:out.append([(t,p)])
    return out
def windows(t,az,t0,t1,half=2.0,step=15.):
    """steady directions in minutes stepping by 15 s: (middle, bearing, clicks, middle interval)"""
    grid,out=np.arange(-180,180,.5),[]
    for a in np.arange(t0,t1-60+1,step):
        m=slice(*np.searchsorted(t,[a,a+60]));x,tt=az[m],t[m]
        if len(x)<12:continue
        c=(abs(T(x[:,None]-grid))<half).sum(0)
        while c.max()>=12:
            g=grid[c.argmax()];k=abs(T(x-g))<half;q=np.sort(tt[k]);q=q[np.r_[True,np.diff(q)>.12]]
            if far.steady(q)>=far.STEADY:out.append((a+30,g+np.median(T(x[k]-g)),len(q),np.median(np.diff(q)[np.diff(q)<2.5])))
            c[abs(T(grid-g))<2*half]=0
    return out
def link(W,jump=2.,gap=90.):
    tr=[]
    for w in W:
        near=[q for q in tr if 0<w[0]-q[-1][0]<=gap and abs(T(w[1]-q[-1][1]))<jump]
        if near:min(near,key=lambda q:abs(T(w[1]-q[-1][1]))).append(w)
        else:tr.append([w])
    return [np.array(q) for q in tr if len(q)>=5]
def run(a):
    fs,cal=a;t0=fs[0][0];rows=[];end=0
    for t,p in fs:
        s,sec,d=load(p)
        if len(d):d[:,0]+=t-t0;rows.append(d)
        end=t-t0+sec
    if not rows:return []
    d,u=L.directions(np.concatenate(rows),cal,box.SNR);k=d[:,8]<far.KHZ;d,u=d[k],u[k]
    o=np.argsort(d[:,0]);t,az,snr=d[o,0],box.bearing(u[o],cal['up']),d[o,1];az=T(az)
    tr=link(windows(t,az,0,end));B=[]
    for i,q in enumerate(tr):
        s=q[0,0]-30;b=q[0,1]
        m=(t>=s)&(t<s+75)&(abs(T(az-b))<2);first=t[m].min() if m.any() else s
        f=(t>=first)&(t<first+60)&(abs(T(az-b))<2)
        quiet=((t>=first-900)&(t<first)&(abs(T(az-b))<6)).sum()
        seam=first<900 or first+300>end
        if f.sum()<20 or q[0,3]>=1.4:continue
        two=[]
        for j,r in enumerate(tr):
            if j==i:continue
            ok=all(any((r[:,0]>=first+z)&(r[:,0]<first+z+60)) for z in range(-240,240,60))
            if ok:
                x=np.interp(first,r[:,0],np.unwrap(r[:,1],period=360))
                if abs(T(x-b))>=15:two.append(j)
        B.append(dict(t=t0+first,az=float(b),n=int(f.sum()),snr=float(np.median(snr[f])),quiet=int(quiet),seam=bool(seam),listeners=len(two),chunk=t0,own=i,lis=two))
    return [dict(chunk=t0,hours=end/3600,tracks=len(tr),B=B,tr=[(q[0,0],q[-1,0]) for q in tr])]
if __name__=='__main__':
    import json,datetime as D
    fs=sorted(p for p in glob.glob('clicks/*.npz') if '.tmp' not in p);box.use(1314)
    tab=[load(p)[2] for p in fs];tab=[d[d[:,8]<4.2] for d in tab if 30<=len(d)<=80000]
    cal=box.calibrate([d for d in tab if len(d)>=15],1314,echoes=False)
    print(f"{len(fs)} sets, {cal['on_ellipsoid']:.1%} of {cal['clicks']} loud clicks fit the array")
    with get_context('fork').Pool(4) as p:R=[x for r in p.imap(run,[(c,cal) for c in chunks(fs)]) for x in r]
    json.dump(R,open('count.json','w'),default=float);day=lambda t:D.datetime.fromtimestamp(t,D.timezone.utc).strftime('%Y%m%d')
    def runs(c):
        ds=sorted({D.date.fromisoformat(day(b['t'])) for b in c});return sum(1 for i,x in enumerate(ds) if i==0 or (x-ds[i-1]).days>1)
    B=[b for r in R for b in r['B']];print(f"{sum(r['hours'] for r in R):.0f} h read, {sum(r['tracks'] for r in R)} tracks, {len(B)} starts of a track with 20 clicks")
    for n,f in (('not at a seam',lambda b:not b['seam']),('and 15 silent minutes in the tables',lambda b:not b['seam'] and b['quiet']<=3),('and a listener',lambda b:not b['seam'] and b['quiet']<=3 and b['listeners'])):
        c=[b for b in B if f(b)];print(f"{n}: {len(c)} beginnings, {sum(b['listeners'] for b in c)} listener cases, {runs(c)} runs of dates")
        c=[b for b in c if b['snr']>=18];print(f"    of 18 dB or more: {len(c)}, {sum(b['listeners'] for b in c)}, {runs(c)}")
