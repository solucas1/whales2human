import pandas as pd,re,numpy as np
pd.set_option('display.width',250);pd.set_option('display.max_rows',500)
E='/home/user/whales2human/experiments/'
f=pd.read_csv('/home/user/w/files.csv.gz');p=f[f.folder.str.contains('pipan_200')].copy()
p['dep']=p.folder.str.extract(r'pipan_([a-z_]+_\d+)_200/')[0]
m=p.name.str.extract(r'_(\d{6})_(\d{6})')
p['t']=pd.to_datetime(m[0]+m[1],format='%y%m%d%H%M%S',errors='coerce')
p['utc']=(p.t-pd.Timestamp(0)).dt.total_seconds()
print('bad time',p.utc.isna().sum(), p[p.t.dt.year<2005].dep.value_counts().to_dict())
p=p.sort_values(['dep','utc']).reset_index(drop=True)
p['next']=p.groupby('dep').utc.shift(-1)
p['span']=(p.next-p.utc)
med=p.bytes.median()
g=p.groupby('dep').agg(files=('bytes','size'),tb=('bytes',lambda x:x.sum()/1e12),span_med=('span','median'),first=('t','min'),last=('t','max'))
g['site']=g.index.str.replace(r'_\d+$','',regex=True)
g['wall_h']=(g['last']-g['first']).dt.total_seconds()/3600
g['sound_h']=g.files*0.625
g['duty']=(g.sound_h/g.wall_h).clip(upper=1).round(2)
k=pd.read_csv('/home/user/w/known.csv')
t3=pd.read_csv('/home/user/w/tier3_candidates.tsv',sep='\t');t3b=pd.read_csv('/home/user/w/tier3b_candidates.tsv',sep='\t')
print('t3 cands',t3.cand_enc_id.nunique(),t3.deployment.nunique(),'t3b',t3b.cand_enc_id.nunique(), t3b.deployment.value_counts().to_dict())
def enc(t,gp=21600):t=np.sort(t);return 1+(np.diff(t)>gp).sum()
g['known_enc']=k.groupby('deployment').clock.apply(enc)
g['t3cand']=t3.groupby('deployment').cand_enc_id.nunique()
ef=pd.read_csv(E+'pacific-fast-start/effort.csv')
# map 10 kHz recorder -> 200 kHz deployment
def mp(r):
    a,n=r.rsplit('_',1)
    a={'crosssm':'cross_a','equator':'equator_a','hawaii':'hawaii_k','howland':'howland_a','kauai':'kauai_a','kingman':'kingman_a','laddsm_s':'ladd_s','pagan':'pagan_a','phr_a':'phr_a','phr_b':'phr_b','saipan':'saipan_a','tinian':'tinian_a','wake':'wake_s','palmyra_ns':'palmyra_ns','palmyra_wt':'palmyra_wt'}.get(a,a)
    return a+'_'+n
ef['dep']=ef.recorder.map(mp);ef=ef.set_index('dep')
rc=pd.read_csv(E+'who-calls-next/recorders.csv');print('map check',(rc.recorder.map(mp)!=rc.deployment).sum(), rc[rc.recorder.map(mp)!=rc.deployment].values.tolist())
g['h10']=ef.hours;g['h10read']=ef.hours_read;g['m10']=ef.minutes;g['calls10']=ef.calls;g['listed10']=ef.listed
mi=pd.read_csv(E+'pacific-fast-start/minutes.csv');mi['dep']=mi.recorder.map(mp)
g['lines']=mi.groupby('dep').size();g['lines7']=mi[mi.z>=7].groupby('dep').size()
er=pd.read_csv(E+'who-calls-next/every-recorder.csv').set_index('deployment')
g['duty_pub']=er.share_of_time_with_sound;g['t3086_str']=er.stretches;g['t3086_enc']=er.encounters
d38=pd.read_csv(E+'postcoda-departures/effort.csv').set_index('deployment');g['t3886_tiles']=d38.tiles_read
print(g.drop(columns=['first','span_med']).to_string())
print('not in 200:',sorted(set(ef.index)-set(g.index)))
print(g[['files','tb','sound_h','known_enc','h10','h10read','lines','lines7','t3086_str','t3886_tiles']].sum())
p.to_pickle('/home/user/arch2/p.pkl');g.to_pickle('/home/user/arch2/g.pkl');mi.to_pickle('/home/user/arch2/mi.pkl')
