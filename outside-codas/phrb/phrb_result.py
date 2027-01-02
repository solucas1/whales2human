"""python3 phrb_result.py : every number of the result text, from the saved marks"""
import json,glob,numpy as np,pandas as pd
from scipy.stats import chi2
N=38915;d=[json.load(open(f)) for f in glob.glob('/home/user/w/p1/*.json')];S=pd.read_csv('/home/user/w/phrb/sample.csv');S=S[S.stratum=='new1'];assert sorted(x['file'] for x in d)==sorted(S.file)
print('new files',len(d),'hours',round(sum(x['seconds'] for x in d)/3600,1),'lost s',sum(x['length']-x['seconds'] for x in d),'marks',sum(len(x['marks']) for x in d),'files with marks',sum(len(x['marks'])>0 for x in d),'isolated',sum(m['isolated'] for x in d for m in x['marks']))
n=len(d)+100
hi=lambda s,p:chi2.ppf(p,2*s+2)/2*N/n
for s in(0,2):print('starts',s,'of',n,'N',round(s*N/n),'95% upper bound',round(hi(s,.95)),'99%',round(hi(s,.99)),'chance of',s,'or fewer at N 150, 100:',*[round(float(chi2.sf(2*v*n/N,2*s+2)),3) for v in(150,100)])
i=sum(any(m['isolated'] for m in x['marks']) for x in d);print('files with an isolated mark',i,'verdict (stage 1):','NOT WORTH IT' if i<=3 else 'see plan')
q=pd.Series([x['clicks21']==0 for x in d]);print('files without a click of 21 dB',round(q.mean(),2));S.groupby(['dep','song']).size().pipe(lambda v:print(v.to_dict()))
z=pd.read_csv('/home/user/w/phrb/known.csv').groupby('enc').isolated.agg(['size','sum']);print('known with 1 or 2 calls',(z['size']<3).sum(),'with an isolated one',((z['size']<3)&(z['sum']>0)).sum())
g=np.random.default_rng(1);t=1356*g.gamma(5.5,1/160,10**6)+5718*g.gamma(1.5,1/100,10**6)+N*g.gamma(.5,1/n,10**6);print('A+B+C1 now: best',round(5*1356/160+5718/100),'5, 50, 95%',np.percentile(t,[5,50,95]).round(),'share over 300',round((t>=300).mean(),3))
P=pd.read_csv('/home/user/w/phrb/plants.csv');print('plants',P.groupby('off').mark.agg(['sum','size']).to_dict('index'),'own level by recorder',P[P.off==0].groupby('dep').mark.agg(['sum','size']).to_dict('index'))
K=pd.read_csv('/home/user/w/phrb/known.csv');e=K.groupby('enc').isolated.sum();print('known encounters',len(e),'with an isolated call',(e>0).sum(),'calls',len(K),'isolated',K.isolated.sum())
