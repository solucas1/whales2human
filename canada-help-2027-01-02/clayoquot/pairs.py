"""Blind: how many pairs of tracks (12+ deg apart, 120+ s together, 5+ windows each) and runs of dates the pilot holds. No drift is printed."""
import glob,numpy as np,box,far,count as K,datetime as D
from multiprocessing import get_context
def run(a):
    fs,cal=a;t0=fs[0][0];rows=[];end=0
    for t,p in fs:
        s,sec,d=K.load(p)
        if len(d):d[:,0]+=t-t0;rows.append(d)
        end=t-t0+sec
    if not rows:return []
    d,u=box.L.directions(np.concatenate(rows),cal,box.SNR);k=d[:,8]<far.KHZ;d,u=d[k],u[k];o=np.argsort(d[:,0]);tr=K.link(K.windows(d[o,0],far.turn(box.bearing(u[o],cal['up'])),0,end,1.5,30.))
    out=[]
    for i,q in enumerate(tr):
        for r in tr[i+1:]:
            lo,hi=max(q[0,0],r[0,0]),min(q[-1,0],r[-1,0])
            if hi-lo>=120 and abs(far.turn(np.interp((lo+hi)/2,q[:,0],q[:,1])-np.interp((lo+hi)/2,r[:,0],r[:,1])))>=12:out.append((t0+lo,hi-lo))
    return out
fs=sorted(p for p in glob.glob('clicks/*.npz') if '.tmp' not in p);box.use(1314);tab=[K.load(p)[2] for p in fs];cal=box.calibrate([x for x in (d[d[:,8]<4.2] for d in tab) if 15<=len(x)<=80000],1314,echoes=False)
with get_context('fork').Pool(6) as p:O=[x for r in p.imap(run,[(c,cal) for c in K.chunks(fs)]) for x in r]
ds=sorted({D.datetime.fromtimestamp(x[0],D.timezone.utc).date() for x in O});print(len(O),'pairs',sum(1 for i,x in enumerate(ds) if i==0 or (x-ds[i-1]).days>1),'runs',len(ds),'dates; together 10 min+:',sum(x[1]>=600 for x in O))
