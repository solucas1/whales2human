import sys,os,re,io,time,urllib.request,pickle
sys.path.insert(0,'/home/user/lab/code')
import pair, numpy as np
from concurrent.futures import ProcessPoolExecutor
S={'103':'RS01SBPS/PC01A/HYDBBA103','102':'RS01SLBS/LJ01A/HYDBBA102','303':'RS03AXPS/PC03A/HYDBBA303','302':'RS03AXBS/LJ03A/HYDBBA302'}
pair.ROOT='https://rawdata.oceanobservatories.org/files/'
def find(u,date,minute):
    d=f"{S[u]}/{date.replace('-','/')}/"
    try: page=pair.get(d,3).decode()
    except Exception as e: return None
    n=[x.replace('%3A',':').removeprefix('./') for x in re.findall(r'href="([^"]*mseed)"',page)]
    n=[x for x in n if f'T{minute}:' in x]
    return d+n[-1] if n else None
def one(a):
    u,date,minute=a
    p=find(u,date,minute)
    if not p: return a,None
    x,late,n,_=pair.read(p)
    if len(x)<60*64000: return a,None
    t,l,an,ping=pair.hear(x)
    sp=pair.spectra(x,t); t=t.astype(float); l=l.astype(float)
    tr=[(round(float(s)),len(q),round(float(np.median(np.diff(t[q]))),2),round(pair.steady(t[q])*100,1),round(float(np.median(l[q])),1),pair.whale(t[q],sp[q])) for s,q in pair.chains(t,l,price=8.0,most=10)]
    return a,(len(x)/64000,late,len(t),ping,tr)
if __name__=='__main__':
    jobs=[(u,d,m) for d in sys.argv[2].split(',') for m in sys.argv[3].split(',') for u in sys.argv[1].split(',')]
    with ProcessPoolExecutor(4) as ex:
        for a,r in ex.map(one,jobs):
            if r is None: print(*a,'none'); continue
            w=[z for z in r[4] if z[5] and z[0]>=25]
            print(*a,f'{r[0]:.0f}s late {r[1]:.2f} clicks {r[2]} ping',r[3] and round(float(r[3][0]),4),'WHALES',w[:5],'other',[z[:4] for z in r[4] if not z[5]][:2],flush=True)
