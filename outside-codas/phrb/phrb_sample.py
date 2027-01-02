"""python3 phrb_sample.py : the random order of the new files of phr_b_13/15/16 -> phrb/sample.csv"""
import pandas as pd,numpy as np
D=['phr_b_13','phr_b_15','phr_b_16'];p=pd.read_pickle('/home/user/w/hours.pkl');p=p[p.dep.isin(D)&p.stratum.isin(['C1','H'])].copy();p['file']=(p.folder+p.name if 0 else p['folder']+p['name']).str.replace('pifsc/audio/pipan_200/','',regex=False);assert len(p)==38915 and p.file.is_unique
S=pd.read_csv('/home/user/w/sample.csv');S=S[S.stratum=='C1'].sort_values('order');assert len(S)==200 and S.file.isin(p.file).all()
q=p[~p.file.isin(S.file)].sort_values(['dep','utc']).reset_index(drop=True);assert len(q)==38715
q=q.iloc[np.random.default_rng(20270103).permutation(len(q))[:1400]];o=pd.concat([S[S.order>100],q])[['dep','file','bytes','utc']];o.insert(0,'order',range(1,1501));o.insert(0,'stratum',['new1']*1000+['new2']*500);o=o.merge(p[['file','stratum']].rename(columns={'stratum':'old'}),on='file');o['song']=o.pop('old')=='H'
o.to_csv('/home/user/w/phrb/sample.csv',index=False);print(len(o),o.file.nunique());print(o.groupby(['stratum','dep']).song.agg(['size','sum']))
