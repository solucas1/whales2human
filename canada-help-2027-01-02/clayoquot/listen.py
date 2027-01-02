"""All four hydrophones, every set within 90 min of a seek.py hit, no one-hydrophone screen (it empties crowded files). Clicks -> clicks/STAMP.npz. Resumes."""
import csv,glob,json,sys,time
from datetime import timedelta
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import box,hear
L=box.L
def hits():
    h=[]
    for p in glob.glob('seek/*.csv'):
        for r in csv.DictReader(open(p)):
            if hear.has_whale(r):h.append(hear.when(hear.STAMP.search(r['file'])[1]))
    return h
def job(a):
    k,names,how=a;o=Path('clicks')/(k+'.npz')
    if o.exists():return 0
    try:
        x=hear.load(names);d,nf=L.detect(x,**how);d=L.usable(d)
        t=o.with_suffix('.tmp.npz');np.savez(t,d=d.astype('f4'),noise=(10*np.log10(nf+1e-20)).astype('f4'),sec=x.shape[1]/L.FS);t.rename(o);return 1
    except Exception as e:
        open('errors.txt','a').write(f"{k} {str(e)[:200]}\n");return -1
if __name__=='__main__':
    Path('clicks').mkdir(exist_ok=True);S={k:v for w in json.load(open('index.json')).values() for k,v in w.items()}
    how=dict(box.use(1314),thr=hear.THR);h=hits();near=timedelta(minutes=90)
    todo=[(k,v,how) for k,v in sorted(S.items()) if any(abs(hear.when(k)-t)<=near for t in h) and not (Path('clicks')/(k+'.npz')).exists()]
    print(len(h),'hits',len(todo),'sets to read',flush=True)
    if 'plan' in sys.argv:sys.exit()
    t=time.time()
    with get_context('fork').Pool(6) as p:
        for i,r in enumerate(p.imap_unordered(job,todo)):
            if i%50==49:print(i+1,round(time.time()-t),'s',flush=True)
    print('done',round(time.time()-t))
