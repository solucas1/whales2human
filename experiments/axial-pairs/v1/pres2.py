import sys,glob,os,csv; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, track, whale2
from concurrent.futures import ProcessPoolExecutor
def f(p):
    try: a,b=np.load(p),np.load(p.replace('/303_','/302_'))
    except Exception: return None
    T=[]
    for z in (a,b): t=z['t']; T.append(t[track.unping(t,float(z['sec']),(0.7577,1.2231))]+float(z['start'])-float(a['start']))
    n=[]
    if min(map(len,T))>=12:
        for c in np.arange(30,280,60.):
            x=T[0][(T[0]>=c-30)&(T[0]<c+30)]; y=T[1][(T[1]>=c-33)&(T[1]<c+33)]
            if min(len(x),len(y))<12 or len(x)>1500: n.append(0); continue
            n.append(sum(w['st']<.1 for w in whale2.window(x,y,c)))
    return os.path.basename(p)[4:-4],len(n),sum(v>0 for v in n),sum(v>1 for v in n)
if __name__=='__main__':
    P=sorted(glob.glob(f'/home/user/lab/{sys.argv[1]}/303_*.npz')); P=[p for p in P if 'tmp' not in p]
    with ProcessPoolExecutor(4) as ex: R=[r for r in ex.map(f,P,chunksize=8) if r]
    csv.writer(open(f'/home/user/lab/pres2_{sys.argv[1]}.csv','w')).writerows(R)
    d1={r[0][:10] for r in R if r[2]>=2}; d2={r[0][:10] for r in R if r[3]>=1}; d3={r[0][:10] for r in R if r[3]>=2}
    print(sys.argv[1],'slots',len(R),'days',len({r[0][:10] for r in R}),'slots whale',sum(r[2]>=2 for r in R),'two 1+ min',sum(r[3]>=1 for r in R),'two 2+ min',sum(r[3]>=2 for r in R),'| days whale',len(d1),'two',len(d2),'two 2+',len(d3)); print(sorted(d3))
