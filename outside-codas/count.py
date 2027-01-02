import glob,json,collections,pandas as pd,sys
S=pd.read_csv('/home/user/w/sample.csv');import whale as w
k={f'{r.dep}_{w.stamp(r.file)}':r.stratum for r in S.itertuples()};n=collections.Counter();m=collections.Counter();mi=collections.Counter();lost=0;sl=0;R=[]
for f in glob.glob(sys.argv[1]+'/*.json'):
    h=json.load(open(f));b=f.rsplit('/',1)[1][:-5];s=k.get(b,'-');n[s]+=1;i=sum(x['isolated'] for x in h['marks']);m[s]+=len(h['marks'])>0;mi[s]+=i>0;lost+=h['length']-h['seconds'];sl+=h['silent']
    if h['bad']:print('bad',b,h['bad'])
    if h['marks']:R.append((s,b,len(h['marks']),i,h['clicks21'],h['hints']))
print('files',dict(n),'with marks',dict(m),'with isolated',dict(mi),'silent',sl,'lost s',round(lost));print(pd.DataFrame(R,columns='stratum file marks isolated clicks21 hints'.split()).sort_values(['stratum','file']).to_string() if R else '')
