"""Raw-sound check, step 1. Keeps 6.2 min before to 62 s after each chosen beginning (4 channels, 16 kHz). Chosen: every 'weak 5' beginning with a listener, and 24 others drawn at random."""
import json,sys
import numpy as np,box,hear,datetime as D
from pathlib import Path
from multiprocessing import get_context
def pick():
    B=[b for r in json.load(open('count2.json')) for b in r['B'] if b['pre']>=380 and b['post']>=300 and b['weak']>=5]
    a=[b for b in B if b['n']];c=[b for b in B if not b['n']];g=np.random.default_rng(7);return a+[c[i] for i in g.permutation(len(c))[:24]]
S={hear.when(k).timestamp():v for w in json.load(open('index.json')).values() for k,v in w.items()};K=np.array(sorted(S))
def job(b):
    o=Path('raw')/f"{b['t']:.1f}.npy"
    if o.exists():return ''
    try:
        t0,t1=b['t']-372,b['t']+62;ks=[k for k in K if k<t1 and k+300>t0];out=np.zeros((4,int((t1-t0)*16000)),'f4')
        for k in ks:
            x=hear.load(S[k]);i=round((k-t0)*16000);a=max(0,-i);e=min(x.shape[1],out.shape[1]-i)
            if e>a:out[:,i+a:i+e]=x[:,a:e]
        np.save(o,out);return ''
    except Exception as e:return str(e)[:80].split('token')[0]
if __name__=='__main__':
    Path('raw').mkdir(exist_ok=True);P=pick();print(len(P),sum(1 for b in P if b['n']))
    with get_context('fork').Pool(6) as p:print([x for x in p.imap_unordered(job,P) if x])
