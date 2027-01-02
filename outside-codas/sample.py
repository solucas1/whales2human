"""python3 sample.py : the random order of files by stratum -> sample.csv (from the strata of arch2/strata.py)"""
import pandas as pd,numpy as np
p=pd.read_pickle('/home/user/arch2/p2.pkl');p['stratum']=p.st.str.split().str[0];out=[]
# song season (H): the new recorders stay in C1 and C2, all others belong to the rest
h=p.stratum=='H';p.loc[h,'stratum']=np.where(p.dep[h].isin(['phr_b_13','phr_b_15','phr_b_16']),'C1',np.where(p.dep[h].isin(['hawaii_k_31','hawaii_k_32','hawaii_k_33','hawaii_k_36']),'C2','D'))
for s,n in dict(A=280,B=180,C1=200,C2=20,D=20).items():
    q=p[p.stratum==s]
    q=q.sort_values(['dep','utc']).reset_index(drop=True);q=q.iloc[np.random.default_rng(20270102).permutation(len(q))].reset_index(drop=True)
    print(s,len(q));q=q.head(n).copy();q['stratum']=s;q['order']=range(1,len(q)+1);out.append(q)
o=pd.concat(out);o['file']=(o.folder+o.name).str.replace('pifsc/audio/pipan_200/','',regex=False)
o[['stratum','order','dep','file','bytes','utc']].to_csv('/home/user/w/sample.csv',index=False)
n=dict(A=160,B=100,C1=100,C2=20,D=20);print(o[o.order<=o.stratum.map(n)].groupby(['stratum','dep']).size().to_string())
p[['dep','utc','bytes','stratum','folder','name']].sort_values(['dep','utc']).to_pickle('/home/user/w/hours.pkl')
