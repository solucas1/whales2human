"""python3 back.py OUT.csv : files that reach into the 6 h before the first isolated mark of every sample file with one"""
import sys,glob,json,pandas as pd,whale as w,rests
H=pd.read_pickle('/home/user/w/hours.pkl');O=[]
for f in sorted(glob.glob('/home/user/w/s1/*.json')):
    h=json.load(open(f));m=[x for x in h['marks'] if x['isolated']]
    if not m:continue
    t=min(x['utc'] for x in m);d=H[H.dep==h['deployment']].sort_values('utc');c=w.clock(h['file']);q=d[(d.utc<c)&(d.utc.shift(-1)>t-21600)]
    print(f.rsplit('/')[-1],'first isolated mark',pd.Timestamp(t,unit='s'),'files before',len(q))
    O+=[('back',0,r.dep,r.folder[len(w.PREFIX):]+r.name,r.bytes,r.utc) for r in q.itertuples()]
O=pd.DataFrame(O,columns='stratum order dep file bytes utc'.split()).drop_duplicates('file');O['order']=range(1,len(O)+1);O.to_csv(sys.argv[1],index=False);print(len(O))
