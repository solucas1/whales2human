import json,numpy as np,datetime as D
R=json.load(open('raw.json'));g=lambda x:x[0] if x[1]<=5 else 0
for lim in(8,12,16,20):
    L=[r for r in R if r['n']];c=[r for r in L if not any(g(x)>=lim for x in r['own'])];ctl=[]
    for r in R:                                         # a control direction silent through all five windows
        for i in range(0,len(r['ctl']),5):ctl.append(not any(g(x)>=lim for x in r['ctl'][i:i+5]))
    ds=sorted({D.datetime.fromtimestamp(r['t'],D.timezone.utc).date() for r in c})
    print(lim,'silent in the sound',len(c),'of',len(L),'cases',sum(r['n'] for r in c),'dates',len(ds),'| other directions of the same sound silent %.2f'%np.mean(ctl),'->',round(len(c)/len(L)/np.mean(ctl),2))
