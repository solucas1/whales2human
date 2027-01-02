import pandas as pd,numpy as np
E='/home/user/whales2human/experiments/'
p=pd.read_pickle('/home/user/arch2/p.pkl');mi=pd.read_pickle('/home/user/arch2/mi.pkl')
p=p[(p.utc>1.1e9)&p.dep.notna()].copy()
k=pd.read_csv('/home/user/w/known.csv')
t3=pd.read_csv('/home/user/w/tier3_candidates.tsv',sep='\t');t3b=pd.read_csv('/home/user/w/tier3b_candidates.tsv',sep='\t')
c10=pd.read_csv(E+'pacific-fast-start/calls.csv')
import re
def mp(r):
    a,n=r.rsplit('_',1)
    a={'crosssm':'cross_a','equator':'equator_a','hawaii':'hawaii_k','howland':'howland_a','kauai':'kauai_a','kingman':'kingman_a','laddsm_s':'ladd_s','pagan':'pagan_a','saipan':'saipan_a','tinian':'tinian_a','wake':'wake_s'}.get(a,a)
    return a+'_'+n
c10['deployment']=c10.recorder.map(mp)
marks=pd.concat([k[['deployment','clock']],t3.rename(columns={'utc':'clock'})[['deployment','clock']],t3b.rename(columns={'utc':'clock'})[['deployment','clock']]])
site=lambda d:re.sub(r'_\d+$','',d)
p['site']=p.dep.map(site)
def near(p,marks,gap=21600,col='far'):
    p[col]=True
    marks=marks.assign(site=marks.deployment.map(site))
    for s,q in marks.groupby('site'):
        i=p.site==s
        if not i.any():continue
        t=np.sort(q.clock.values);a=p.loc[i,'utc'].values;b=a+2250  # file covers a..b (sound); duty gaps ignored -> use next start
        nx=p.loc[i,'next'].fillna(p.loc[i,'utc']+2250).values;b=np.maximum(b,np.minimum(nx,a+6*3600))
        j=np.searchsorted(t,a);d1=np.where(j>0,a-t[np.clip(j-1,0,len(t)-1)],1e12);d2=np.where(j<len(t),t[np.clip(j,0,len(t)-1)]-b,1e12)
        p.loc[i,col]=(d1>gap)&(d2>gap)
near(p,marks);near(p,c10[['deployment','utc']].rename(columns={'utc':'clock'}),col='far10')
# echo-line minutes -> file
mi=mi[mi.z>=7];p['A']=False
for d,q in mi.groupby('dep'):
    i=np.where(p.dep==d)[0]
    if not len(i):continue
    a=p.utc.values[i];j=np.searchsorted(a,q.utc.values,side='right')-1;ok=j>=0
    nx=p.next.values[i[j[ok]]];inside=(q.utc.values[ok]<np.where(np.isnan(nx),a[j[ok]]+2250,nx))
    p.iloc[i[j[ok][inside]],p.columns.get_loc('A')]=True
print('A files',p.A.sum(),'lines mapped',len(mi))
p['Bn']=False
for d,q in p.groupby('dep'):
    a=q.A.values;b=np.zeros(len(a),bool)
    for s in range(-3,4):
        b|=np.roll(a,s) if s else a
    p.loc[q.index,'Bn']=b&~a
new=['phr_b_13','phr_b_15','phr_b_16','hawaii_k_31','hawaii_k_32','hawaii_k_33','hawaii_k_36']
mth=p.t.dt.month*100+p.t.dt.day
p['song']=((mth>=1215)|(mth<=415))&~p.site.isin(['equator_a','palmyra_ns','palmyra_wt','kingman_a','howland_a','amsam_a'])
p['out']=p.site.isin(['amsam_a','tinian_a'])
def st(r):
    if r.out:return 'X excluded place'
    if not r.far:return 'K within 6 h of a mark'
    if r.song:return 'H song season'
    if r.A:return 'A echo line'
    if r.Bn:return 'B neighbour'
    if r.dep in new:return 'C1 PHR-B new' if r.site=='phr_b' else 'C2 Kona new'
    return 'D rest'
p['st']=[st(r) for r in p.itertuples()]
print(p.groupby('st').agg(files=('bytes','size'),tb=('bytes',lambda x:round(x.sum()/1e12,1)),far10=('far10','mean')).to_string())
print(p[p.st.str[0].isin(list('AB'))].groupby(['st','site']).size().unstack(0).fillna(0).astype(int).to_string())
print('A lost to marks',(p.A&~p.far).sum(),'A lost to song',(p.A&p.far&p.song).sum(),'A also near 10k call',(p.A&p.far&~p.song&~p.far10).sum())
p.to_pickle('/home/user/arch2/p2.pkl')
