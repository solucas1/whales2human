import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1
from voice import Voice
from company import near
from concurrent.futures import ProcessPoolExecutor
def run(date):
    r=pickle.load(open(f'/home/user/lab/dt_{date}.pkl','rb')); D=r['dives']; H=gate1.day(date); out=[]
    ow=[(f['X'],f['X']+np.interp(f['X'],f['track'][:,0],f['track'][:,1])) for f in D]
    for i,f in enumerate(D):
        for h in (0,1):
            x=ow[i][h]; half=np.arange(len(x))//40%2==0   # learn from alternate blocks of 40 clicks, score the others
            t,w=Voice(H[h],x[half]).like(f['start'],f['end']); own=near(t,x[~half],.004); any_=near(t,x,.004); s=(w[own]>0).mean()
            for j,g in enumerate(D):
                lo,hi=max(f['start'],g['start']),min(f['end'],g['end'])
                if r['pairs'][i,j] and hi-lo>300:
                    q=near(t,ow[j][h],.004)&~any_&(t>lo)&(t<hi)
                    if q.sum()>50: out.append((h,s,(w[q]>0).mean(),(w[~any_]>0).mean()))
    return date,out
if __name__=='__main__':
    for d,o in ProcessPoolExecutor(4).map(run,['2022-02-13','2022-03-29','2022-07-13','2022-09-09']):
        for h in (0,1):
            q=np.array([z[1:] for z in o if z[0]==h]); print(d,'top' if h==0 else 'bottom',len(q),'pairs | own kept, other whale kept, all other clicks kept (medians):',np.round(np.median(q,0),2) if len(q) else '')
