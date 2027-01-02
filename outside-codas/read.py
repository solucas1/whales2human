"""python3 read.py OUT list.csv SECONDS PROCESSES [stratum first last]: reads whole files with the finder of T-2994 (sum mended), one json a file with marks only. Keeps clicks and levels of four-minute pieces with a mark for the cards. Stops handing out files after SECONDS; run again to go on."""
import sys,json,os,time,pathlib
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from multiprocessing import get_context
import whale as w,rests
from mended import right
w._energy=right
def isolated(z,T,g,s):
    """written rule of #5023: no 3 like clicks at the coda's pace .6 to 3 s before or after"""
    t=z['t'];c=np.maximum(z['k'][:,4],z['k'][:,5])-np.maximum(z['k'][:,1],z['k'][:,2]) if len(t) else np.zeros(0);m=np.median(g)/1e3
    for a,b in((T[0]-3,T[0]-.6),(T[-1]+.6,T[-1]+3)):
        i=np.flatnonzero((t>=a)&(t<=b)&(np.abs(z['s']-s)<=9)&(c<=-7))
        if len(i)>=3:
            d=np.diff(t[i])
            if ((np.abs(d-m)<=.25*m)|(np.abs(d-2*m)<=.5*m)).sum()>=2:return False
    return True
def one(a):
    dep,name,size,out=a;out=pathlib.Path(out);f=out/f'{dep}_{w.stamp(name)}.json'
    if f.exists():return 0
    t00=time.time();M=[];hints=0;sec=0;nc=0;bad=[];total=w.length(name);P=rests.pieces(name);J=rests.rests(P);still=w.silent(name)
    for k in range(int(np.ceil(total/240)) if not still else 0):
        b0=k*240.;b1=min(total,b0+240);x=None
        if b1-b0<1:continue
        for _ in range(3):
            try:x,t0=w.sound(name,size,max(0.,b0-4),min(total,b1+9));break
            except Exception as e:err=repr(e)[:120]
        if x is None or len(x)<w.FS:bad.append([k,err if x is None else 'short']);continue
        z=w.clicks(x);sec+=b1-b0;nc+=int((z['s']>=21).sum());c=[]
        for r in w.groups(z):
            T=r['T']
            if not b0<=T[0]+t0<b1:continue
            hints+=w.hint(r);q=w.kind(r)
            if not q or rests.across(J,T[0]+t0,T[-1]+t0):continue
            c.append(dict(start=round(float(T[0])+t0,4),utc=round(rests.when(P,T[0]+t0),3),clicks=len(T),gaps=[round(float(g),1) for g in r['g']],kind=q,level=round(r['s'],1),colour=round(r['colour'],1),isolated=isolated(z,T,r['g'],r['s'])))
        if c:
            p=out/'keep';p.mkdir(exist_ok=True);np.savez_compressed(p/f'{dep}_{w.stamp(name)}_{k:02d}.npz',t0=t0,**z)
        M+=c
    tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(dict(deployment=dep,file=name,seconds=round(sec,1),length=round(total,1),rests=len(J),silent=still,hints=int(hints),clicks21=nc,bad=bad,marks=M,took=round(time.time()-t00,1))));tmp.rename(f);return len(M)
if __name__=='__main__':
    out,src,lim,np_=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);os.makedirs(out,exist_ok=True);S=pd.read_csv(src)
    if len(sys.argv)>5:S=S[(S.stratum==sys.argv[5])&S.order.between(int(sys.argv[6]),int(sys.argv[7]))]
    J=[(r.dep,r.file,int(r.bytes),out) for r in S.itertuples()];J=[j for j in J if not os.path.exists(f'{out}/{j[0]}_{w.stamp(j[1])}.json')];n=len(J);t=time.time();done=0
    w.clicks(np.random.default_rng(0).normal(size=w.FS*2).astype('f4')*1e-3)
    with ProcessPoolExecutor(np_,mp_context=get_context('fork')) as ex:
        it=iter(J);R=set()
        while True:
            while len(R)<np_ and time.time()-t<lim:
                j=next(it,None)
                if j is None:break
                R.add(ex.submit(one,j))
            if not R:break
            D,R=wait(R,return_when=FIRST_COMPLETED)
            for d in D:d.result();done+=1
    print('read',done,'of',n,'left in',round(time.time()-t),'s')
