"""Rates of the second tracker on saved plants: try2.py DIR K..."""
import sys,pickle,glob,os; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1, table2
def one(f):
    p=pickle.load(open(f,'rb'))
    if p is None: return None
    k,src,i,host,cut,_=p['a']; H=gate1.day(host); s,e=p['s'],p['e']; g=np.arange(s,e+1,5.); line=lambda c:np.interp(c,g,p['ln'])
    G=[gate1.merge(H[0],*p['A']),gate1.merge(H[1],*p['B'])]; W=pickle.load(open(f'/home/user/lab/w2_{host}.pkl','rb')); c1,c2=s-900,e+900
    R0=[w for w in W if c1<=w['c']<c2]; r0=table2.table(None,host,R=R0,H=H,lo=c1,hi=c2)['dives']; r=table2.table(None,host,R=p['R'],H=G,lo=c1,hi=c2)['dives']
    own=[q for q in r if gate1.cover(q,line,s,e)>.1]; b=max(own,key=lambda q:gate1.cover(q,line,s,e),default=None)
    new=[q for q in r if q is not b and gate1.cover(q,line,s,e)<=.1 and min(q['end'],e)-max(q['start'],s)>=300 and not any(abs(q['d']-h['d'])<.05 and min(q['end'],h['end'])-max(q['start'],h['start'])>.4*(q['end']-q['start']) for h in r0)]
    z=dict(k=k,cut=cut,host=host[5:],n=len(p['A'][0])/((e-s)/60),cov=round(gate1.cover(b,line,s,e),2) if b else 0,err=round(b['end']-p['true'],1) if b else None,pieces=len(own),false=len(new),goes=b['goes_on'] if b else None)
    if b: z['go']=b['go']; z['whole']=b['whole']
    z['fd']=[(round(q['start']-s),round(q['end']-s),round(q['d'],2),round(q['sep'],2),round(q['ici'],2),q['n'],round(float(line(np.median(q['X']))),2)) for q in new]; return z
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    d=sys.argv[1]; F=sorted(glob.glob(f'/home/user/lab/{d}/*.pkl'),key=lambda f:int(os.path.basename(f)[:-4]))
    if len(sys.argv)>2: F=[f for f in F if os.path.basename(f)[:-4] in sys.argv[2:]]
    with ProcessPoolExecutor(4) as ex: O=[o for o in ex.map(one,F) if o]
    pickle.dump(O,open(f'/home/user/lab/{d}.res','wb'))
    for o in O: print(o['k'],o['cut'],o['host'],round(o['n']),'cov',o['cov'],'err',o['err'],'pc',o['pieces'],'go',[(round(g['before'],1),round(g['after'],1),round(g['rate']),g['train']) for g in o.get('go',[])],'false',o['fd'])
    U=[o for o in O if not o['cut']]; f=[o for o in U if o['pieces']]; Z=[o for o in O if o['cut'] and o['pieces']]
    print('uncut',len(U),'found',len(f),'good',sum(o['pieces']==1 and abs(o['err'])<=60 for o in f),'no false',sum(o['false']==0 for o in O),'of',len(O),'refused uncut',sum(any(o['goes']) for o in f),'cut found',len(Z),'refused',sum(any(o['goes']) for o in Z))
