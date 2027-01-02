"""python3 known_cards.py : known cards and the recall of plants. Writes ../ctrl.pkl, ../plants_src.npy, ../plants.csv (stage by argument: cards | plants)"""
import sys,pickle,re
import numpy as np,pandas as pd,whale as w
from mended import right
w._energy=right
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
E='/home/user/whales2human/experiments/'
def card(z,T,what,src):
    k=(z['t']>T[0]-3.2)&(z['t']<T[-1]+2.7);i=max(0,int((T[0]-3.2)*w.FB));j=int((T[-1]+2.7)*w.FB);m=[int(np.abs(z['t']-u).argmin()) for u in T]
    return dict(what=what,src=src,T=np.array(T)-T[0],t=z['t'][k]-T[0],s=z['s'][k],w=z['w'][k],L=z['L'][i:j],L0=i/w.FB-T[0],level=float(np.median(z['s'][m])))
def real(a):
    dep,name,size,start,gaps,what=a;x,t0=w.sound(name,size,max(0,start-5),start+sum(gaps)/1e3+5);T=start-t0+np.r_[0,np.cumsum(gaps)]/1e3;return card(w.clicks(x),T,what,f'{dep}/{w.stamp(name)}@{start}')
def dbn(x):
    """noise level (dB) as the finder reads it, every quarter second"""
    y=w._thin(np.concatenate([np.zeros(28,'f4'),x,np.zeros(28,'f4')]),w.THIN,w.Q);w._high(y,w.HIGH);b=w._energy(y,10);b=b[:len(b)//w.BIN*w.BIN].reshape(-1,w.BIN).max(1);h=1028;return 10*np.log10(np.array([np.median(b[max(0,k*h-4*h):k*h+4*h:7]) for k in range(len(b)//h+1)]))
def source(a):
    dep,name,size,start,gaps,level=a;T=start+np.r_[0,np.cumsum(gaps)]/1e3;x,t0=w.sound(name,size,max(0,start-3),T[-1]+3);n=dbn(x)[int((start-t0)*w.FB/1028)];c=[]
    pre,post=int(.002*w.FS),int(.015*w.FS);win=np.ones(pre+post,'f4');r=int(.001*w.FS);win[:r]=np.hanning(2*r)[:r];win[-2*r:]=np.hanning(4*r)[2*r:]
    for t in T:i=int(round((t-t0)*w.FS));c.append((x[i-pre:i+post]*win).astype('f4'))
    return dict(rel=T-T[0],c=c,noise=float(n),level=level,pre=pre)
def put(x,n,p,s,off):
    g=10**((off+n[int(p*w.FB/1028)]-s['noise'])/20)
    for r,c in zip(s['rel'],s['c']):i=int(round((p+r)*w.FS))-s['pre'];x[i:i+len(c)]+=g*c
def plant(a):
    dep,name,size,k,p,s=a;x,t0=w.sound(name,size,k*240.,k*240.+20);x=x.copy();put(x,dbn(x),p,s,0);return card(w.clicks(x),p+s['rel'],'plant',f'{dep}/{w.stamp(name)}@{k*240+p:.2f}')
def host(a):
    st,dep,name,size,k,pos,S,offs=a;x,t0=w.sound(name,size,k*240.,k*240.+240);n=dbn(x);o=[]
    for off in offs:
        y=x.copy()
        for p,s in zip(pos,S):put(y,n,p,s,off)
        q=w.clicks(y);M=[r for r in w.groups(q) if w.kind(r)]
        for p,s in zip(pos,S):
            m=len(s['rel']);b=p+s['rel'][-1]+.03;o.append(dict(stratum=st,dep=dep,off=off,level=s['level']+off,clicks=m,busy=int(((q['t']>p-1.5)&(q['t']<b+1.5)).sum()-m),mark=any(r['T'][0]>p-.04 and r['T'][-1]<b+.01 and abs(len(r['T'])-m)<=1 for r in M)))
    return o
def table():
    a=pd.read_csv(E+'deep-callers/every-call.csv');a=a[a.eye.isin(['call','not'])][['recorder','call','eye']].rename(columns={'recorder':'dep'})
    b=pd.read_csv(E+'who-calls-next/looks.csv').rename(columns={'deployment':'dep'});c=pd.read_csv(E+'deep-callers/samoa/whole-looks.csv').assign(dep='amsam_a_01')[['dep','call','eye']]
    L=pd.concat([a,b,c]).drop_duplicates('call');L=L[L.eye.isin(['call','not'])]
    R=[]
    for f in('deep-callers/whole.csv','who-calls-next/calls.csv','who-calls-next/practice.csv','deep-callers/samoa/whole.csv'):
        q=pd.read_csv(E+f);q['call']=q.file+'@'+q.start.map('{:.4f}'.format);R.append(q[['call','clicks','gaps','level','file','start']])
    return L.merge(pd.concat(R).drop_duplicates('call'),on='call')
if __name__=='__main__':
    H=pd.read_pickle('/home/user/w/hours.pkl');F={(d,w.stamp(n)):(f[len(w.PREFIX):]+n,int(b)) for d,f,n,b in zip(H.dep,H.folder,H.name,H.bytes)}
    L=table();L['site']=L.dep.str.replace(r'_\d+$','',regex=True);print(L.groupby(['site','eye']).size().to_string());g=np.random.default_rng(11);w.clicks(g.normal(size=w.FS*2).astype('f4')*1e-3)
    G=L[(L.eye=='call')&(L.level>=24)&L.clicks.between(5,9)]
    job=lambda r,*e:(r.dep,*F[r.dep,r.file],r.start,[float(v) for v in r.gaps.split()],*e);pool=lambda n:ProcessPoolExecutor(n,mp_context=get_context('fork'))
    if sys.argv[1]=='cards':
        N=L[L.eye=='not'];J=[job(r,'good') for r in G.sample(45,random_state=1).itertuples()]
        for s,n in dict(amsam_a=15,phr_b=15,hawaii_k=10).items():q=N[N.site==s];J+=[job(r,'false_'+s) for r in q.sample(min(n,len(q)),random_state=3).itertuples()]
        q=N[~N.site.isin(['amsam_a','phr_b','hawaii_k'])];J+=[job(r,'false_other') for r in q.sample(min(10,len(q)),random_state=3).itertuples()]
        with pool(3) as ex:O=list(ex.map(real,J))
        good=[c for c in O if c['what']=='good' and max(np.abs(c['t']-u).min() for u in c['T'])<.002][:30];O=[c for c in O if c['what']!='good']+good;pickle.dump(O,open('/home/user/w/ctrl1.pkl','wb'));print(pd.Series([c['what'] for c in O]).value_counts())
    else:
        T=G[G.level>=24].sample(120,random_state=2);S1=pd.read_csv('/home/user/w/slice1.csv');D=pd.concat([S1[S1.stratum==s].sample(n,random_state=4) for s,n in dict(A=14,B=10,C1=12,D=4).items()])
        with pool(4) as ex:
            S=list(ex.map(source,[job(r,r.level) for r in T.itertuples()]));jobs=[]
            o=g.permutation(120)
            for i,r in enumerate(D.itertuples()):jobs.append((r.stratum,r.dep,r.file,int(r.bytes),int(g.integers(0,9)),np.sort(g.uniform(0,1,3)*70+np.array([3,80,160])),[S[q] for q in o[3*i:3*i+3]],(-3.,0.)))
            P=pd.DataFrame([x for v in ex.map(host,jobs) for x in v]);P.to_csv('/home/user/w/plants.csv',index=False)
            pj=[(r.dep,r.file,int(r.bytes),int(g.integers(0,9)),float(g.uniform(4,10)),S[q]) for r,q in zip(D.head(30).itertuples(),g.choice(120,30,replace=False))]
            O=list(ex.map(plant,pj));pickle.dump(O,open('/home/user/w/ctrl2.pkl','wb'))
        print(P.groupby('off').mark.agg(['sum','size','mean']));print(P.groupby(['off','stratum']).mark.agg(['sum','size']))
