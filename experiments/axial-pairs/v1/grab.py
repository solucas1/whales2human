"""grab.py LIST OUTDIR : LIST has lines 'unit date hh:mm' ; clicks of each file -> OUTDIR/unit_date.npz per file. Workers 8."""
import sys,os,re,time,collections; sys.path.insert(0,'/home/user/lab/code')
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[v]='1'
import numpy as np, pair
from fast import env,peaks,parse
from look import S
from concurrent.futures import ProcessPoolExecutor
def listing(u,date):
    """{hh:mm: path} of a day, addendum included; a file starts at its named second (kept)."""
    d=f"{S[u]}/{date.replace('-','/')}/"; out={}
    for q in (d+'addendum/',d):
        try: page=pair.get(q,4).decode()
        except Exception as e:
            if '404' in repr(e): continue
            raise
        for x in re.findall(r'href="([^"]*mseed)"',page):
            x=x.replace('%3A',':').removeprefix('./'); m=re.search(r'T(\d\d:\d\d):(\d\d)',x)
            out[m[1]]=q+x.split('/')[-1]
    return out
def cached(u,date):
    import json
    f=f'/home/user/lab/list/{u}_{date}.json'; os.makedirs('/home/user/lab/list',exist_ok=True)
    if os.path.exists(f): return json.load(open(f))
    r=listing(u,date); json.dump(r,open(f,'w')); return r
def one(a):
    path,f=a
    if os.path.exists(f): return path,'have'
    for k in range(3):
        try: x,s=parse(pair.get(path,4)); break
        except Exception as e: err=repr(e)[:100]
    else: return path,'ERR '+err
    if len(x)<20*64000: return path,'short'
    t,l=peaks(env(x)); k=t<len(x)/64000-.01; t,l=t[k],l[k]; sp=pair.spectra(x,t)
    np.savez_compressed(f+'.tmp.npz',t=t,l=l.astype('f4'),sp=sp,start=s.timestamp,sec=len(x)/64000,noise=pair.noise(x)); os.replace(f+'.tmp.npz',f)
    return path,len(t)
if __name__=='__main__':
    jobs=[l.split() for l in open(sys.argv[1])]; out=sys.argv[2]; os.makedirs(out,exist_ok=True)

    want=collections.OrderedDict()
    for u,d,m in jobs: want.setdefault((u,d),[]).append(m)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as th: L=dict(zip(want,th.map(lambda q:cached(*q),want)))
    todo=[]
    for (u,d),ms in want.items():
        for m in (sorted(L[u,d]) if ms==['*'] else ms):
            if m in L[u,d]: todo.append((L[u,d][m],f'{out}/{u}_{d}_{m.replace(":","")}.npz'))
    print('files',len(todo),'of',sum(len(v) for v in want.values()),flush=True); t0=time.time()
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 8) as ex:
        for k,(p,r) in enumerate(ex.map(one,todo,chunksize=1)):
            if isinstance(r,str) and r!='have': print(p,r,flush=True)
            if k%100==99: print(k+1,round(time.time()-t0),'s',flush=True)
    print('DONE',flush=True)
