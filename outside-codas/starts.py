"""python3 starts.py : starts of the sample files and the estimate"""
import pandas as pd,numpy as np,glob,json,whale as w
K=pd.concat([pd.read_csv('/home/user/w/a_judged.csv'),pd.read_csv('/home/user/w/b_judged.csv')]);K['fid']=K.src.str.split('@').str[0];K['dep']=K.fid.str.replace(r'_\d{8}_\d{6}$','',regex=True)
S=pd.read_csv('/home/user/w/sample.csv');k={f'{r.dep}_{w.stamp(r.file)}':r.stratum for r in S[S.order<=S.stratum.map(dict(A=160,B=100,C1=100,C2=20,D=20))].itertuples()}
Nh=dict(A=1356,B=5718,C1=38915,C2=30415,D=177325);n=dict(A=160,B=100,C1=100,C2=20,D=20);g=np.random.default_rng(1)
def est(V,name,drop=()):
    s=dict.fromkeys(Nh,0);L=[]
    for f,q in V[(V.what=='s1')&~V.fid.isin(drop)].groupby('fid'):
        t=q.utc.min();e=V[(V.dep==q.dep.iloc[0])&(V.utc<t-1)&(V.utc>t-21600)];ok=len(e)==0;s[k[f]]+=ok;L.append((k[f],f,'start' if ok else f'no, {round((t-e.utc.max())/60)} min after a verified one'))
    for lab,u in(('N_H (A+B+C1)',('A','B','C1')),('with C2, D',tuple(Nh))):
        d=sum(Nh[h]*g.gamma(s[h]+.5,1/n[h],100000) for h in u);print(name,lab,s,'estimate',round(sum(Nh[h]*s[h]/n[h] for h in u)),'5, 50, 95%',np.percentile(d,[5,50,95]).round())
    return L
V=K[K.both&K.isolated]
for r in est(V,'planned'):print(r)
est(V,'without kauai (clicks without sound under 8 kHz)',('kauai_a_01_20091210_150115',))
for r in est(K[K.both],'not isolated too'):print(r)
est(K[K.isolated],'every isolated mark, judges ignored')
V=V.copy();V.to_csv('/home/user/w/verified.csv',index=False)
