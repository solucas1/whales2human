"""python3 phrb_cards.py cards|plants : hidden cards of two batches (judges are new each time) and the recall of plants in the noise of phr_b_13/15/16 -> p_ctrl1.pkl, p_ctrl2.pkl, phrb/plants.csv"""
import sys,pickle,numpy as np,pandas as pd
from known_cards import *
W0='/home/user/w/';H=pd.read_pickle(W0+'hours.pkl');F={(d,w.stamp(n)):(f[len(w.PREFIX):]+n,int(b)) for d,f,n,b in zip(H.dep,H.folder,H.name,H.bytes)}
L=table();L['site']=L.dep.str.replace(r'_\d+$','',regex=True);g=np.random.default_rng(20270104);w.clicks(g.normal(size=w.FS*2).astype('f4')*1e-3);DD=['phr_b_13','phr_b_15','phr_b_16']
G=L[(L.eye=='call')&(L.level>=24)&L.clicks.between(5,9)&L.site.eq('phr_b')]
job=lambda r,*e:(r.dep,*F[r.dep,r.file],r.start,[float(v) for v in r.gaps.split()],*e);pool=lambda n:ProcessPoolExecutor(n,mp_context=get_context('fork'))
Q=G.sample(200,random_state=5)          # first 126 go into plants, the last 60 are good cards
if sys.argv[1]=='cards':
    N=L[L.eye=='not'].sample(frac=1,random_state=6);P=N[N.site=='phr_b'];O=N[N.site!='phr_b'];J=[job(r,'good') for r in Q.tail(60).itertuples()]
    a=P.head(50);b=pd.concat([P.tail(len(P)-50),O[O.site=='amsam_a'].head(15),O[O.site=='hawaii_k'].head(20),O[~O.site.isin(['amsam_a','hawaii_k'])].head(10)]);b=pd.concat([b,O[~O.call.isin(b.call)].head(50-len(b))])
    nm=lambda r:'false_'+(r.dep if r.site=='phr_b' else r.site)
    with pool(4) as ex:g0=list(ex.map(real,J));fa=list(ex.map(real,[job(r,nm(r)) for r in a.itertuples()]));fb=list(ex.map(real,[job(r,nm(r)) for r in b.itertuples()]))
    g0=[c for c in g0 if max(np.abs(c['t']-u).min() for u in c['T'])<.002];print('good',len(g0));pl=pickle.load(open(W0+'p_plants.pkl','rb'))
    for k,f in((1,fa),(2,fb)):C=g0[15*(k-1):15*k]+pl[15*(k-1):15*k]+f;pickle.dump(C,open(W0+f'p_ctrl{k}.pkl','wb'));print(k,pd.Series([c['what'] for c in C]).value_counts().to_dict())
else:
    S1=pd.read_csv(W0+'phrb/sample.csv');D=pd.concat([S1[(S1.stratum=='new1')&(S1.dep==d)].sample(24,random_state=4) for d in DD]);D1=D.groupby('dep').head(14);D2=D[~D.file.isin(D1.file)]
    with pool(4) as ex:
        S=list(ex.map(source,[job(r,r.level) for r in Q.head(126).itertuples()]));o=g.permutation(126)
        jobs=[(r.dep,r.dep,r.file,int(r.bytes),int(g.integers(0,9)),np.sort(g.uniform(0,1,3)*70+np.array([3,80,160])),[S[q] for q in o[3*i:3*i+3]],(-3.,0.)) for i,r in enumerate(D1.itertuples())]
        P=pd.DataFrame([x for v in ex.map(host,jobs) for x in v]);P['song']=np.repeat(D1.song.to_numpy(),6);P.to_csv(W0+'phrb/plants.csv',index=False)
        pj=[(r.dep,r.file,int(r.bytes),int(g.integers(0,9)),float(g.uniform(4,10)),S[q]) for r,q in zip(D2.sample(30,random_state=1).itertuples(),g.choice(126,30,replace=False))]
        pickle.dump(list(ex.map(plant,pj)),open(W0+'p_plants.pkl','wb'))
    for c in(['off'],['off','dep'],['off','song']):print(P.groupby(c).mark.agg(['sum','size','mean']).round(2))
