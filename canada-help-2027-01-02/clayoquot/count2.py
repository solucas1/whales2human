"""Amendment before any outcome: clutter alone breaks "3 clicks or fewer in 15 min" at 7.8 dB. Silence asked three ways, for 2, 5, 15 minutes:
A few clicks (<=3 a minute in every minute), B no weak train (no minute with 5+ steady intervals within 6 deg), C the first rule. Counts only."""
import sys,json
import numpy as np,glob,box,far,datetime as D
import count as K
from multiprocessing import get_context
T=far.turn
def run(a):
    fs,cal=a;t0=fs[0][0];rows=[];end=0
    for t,p in fs:
        s,sec,d=K.load(p)
        if len(d):d[:,0]+=t-t0;rows.append(d)
        end=t-t0+sec
    if not rows:return []
    d,u=box.L.directions(np.concatenate(rows),cal,box.SNR);k=d[:,8]<far.KHZ;d,u=d[k],u[k];o=np.argsort(d[:,0]);t=d[o,0];az=T(box.bearing(u[o],cal['up']));snr=d[o,1]
    tr=K.link(K.windows(t,az,0,end));out=[]
    for i,q in enumerate(tr):
        s=q[0,0]-30;b=q[0,1];f0=(t>=s)&(t<s+75)&(abs(T(az-b))<2)
        if not f0.any():continue
        first=t[f0].min();f=(t>=first)&(t<first+60)&(abs(T(az-b))<2)
        if f.sum()<20 or q[0,3]>=1.4:continue
        sec=t[(t>=first-900)&(t<first)&(abs(T(az-b))<6)]
        mins=[sec[(sec>=first-60*(m+1))&(sec<first-60*m)] for m in range(15)]
        few=[len(x)<=3 for x in mins];weak=[(len(x)<3 or far.steady(x)<5) for x in mins]
        ls=[]
        for j,r in enumerate(tr):
            if j!=i and all(any((r[:,0]>=first+z)&(r[:,0]<first+z+60)) for z in range(-240,240,60)) and abs(T(np.interp(first,r[:,0],np.unwrap(r[:,1],period=360))-b))>=15:ls.append(j)
        out.append(dict(t=t0+first,pre=first,post=end-first,few=int(np.argmin(few+[False])),weak=int(np.argmin(weak+[False])),snr=float(np.median(snr[f])),n=len(ls),az=float(b),dur=float(q[-1,0]-q[0,0])))
    return [dict(hours=end/3600,tr=len(tr),long=sum(q[-1,0]-q[0,0]>=480 for q in tr),B=out)]
if __name__=='__main__':
    fs=sorted(p for p in glob.glob('clicks/*.npz') if '.tmp' not in p);box.use(1314)
    tab=[K.load(p)[2] for p in fs];cal=box.calibrate([x for x in (d[d[:,8]<4.2] for d in tab) if 15<=len(x)<=80000],1314,echoes=False)
    with get_context('fork').Pool(4) as p:R=[x for r in p.imap(run,[(c,cal) for c in K.chunks(fs)]) for x in r]
    json.dump(R,open('count2.json','w'),default=float);B=[b for r in R for b in r['B']]
    print(f"{len(fs)} sets, {sum(r['hours'] for r in R):.0f} h, {sum(r['tr'] for r in R)} tracks, {sum(r['long'] for r in R)} of 8 min or more, {len(B)} starts, {cal['on_ellipsoid']:.1%} fit")
    def runs(c):
        ds=sorted({D.datetime.fromtimestamp(b['t'],D.timezone.utc).date() for b in c});return sum(1 for i,x in enumerate(ds) if i==0 or (x-ds[i-1]).days>1)
    print('silence rule, minutes | beginnings | with listener | listener cases | runs || the same at 14 dB or more')
    for name in('few','weak'):
        for m in(0,1,2,5,10,15):
            s=''
            for lo in(0,14):
                c=[b for b in B if b['pre']>=60*max(m,4) and b['post']>=300 and b[name]>=m and b['snr']>=lo];l=[b for b in c if b['n']];s+=f" {len(c):5d} {len(l):4d} {sum(b['n'] for b in l):4d} {runs(l):3d} |"
            print(f"{name:5s}{m:3d} |{s}")
