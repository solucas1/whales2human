"""python3 judged.py KEY WORDS1 WORDS2 OUT : gates and the verdict on every sample mark"""
import pandas as pd,sys,json,glob,os
K=pd.read_csv(sys.argv[1]).set_index('card')
for i,f in enumerate(sys.argv[2:4]):K[f'j{i+1}']=pd.Series({int(l.split()[0]):l.split()[1]=='call' for l in open(f) if l.strip()})
assert K[['j1','j2']].notna().all().all();K['both']=K.j1.astype(bool)&K.j2.astype(bool);print(len(K),'cards, agree',round((K.j1==K.j2).mean(),2));print(K.groupby('what')[['j1','j2','both']].sum().assign(n=K.groupby('what').size()).to_string())
F=K[K.what.str.startswith('false')];print('all known-false taken by both',F.both.sum(),'of',len(F))
I={}
for d in('s1','b1'):
    for f in glob.glob(f'/home/user/w/{d}/*.json'):
        for m in json.load(open(f))['marks']:I[f"{os.path.basename(f)[:-5]}@{m['start']}"]=m
S=K[K.what.isin(['s1','b1'])].copy();S['isolated']=[I[s]['isolated'] for s in S.src];S['utc']=[I[s]['utc'] for s in S.src];S['gaps']=[I[s]['gaps'] for s in S.src];print(S.drop(columns='utc').sort_values('src').to_string());S.to_csv(sys.argv[4],index=False)
