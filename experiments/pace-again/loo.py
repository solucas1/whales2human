"""T-4480 from rows.csv with code of our own: the mean, and each encounter left out. python3 -I loo.py ROWS.csv"""
import csv,sys,collections,numpy as np
R=[r for r in csv.DictReader(open(sys.argv[1]))]
def get(place,cut=.06):
    d=collections.defaultdict(list)
    for r in R:
        if r['place']==place and r['change']: d[int(r['encounter']),r['call'],r['deployment']].append(np.clip(float(r['change']),-cut,cut))
    return {k:np.mean(v) for k,v in d.items()}
rng=np.random.default_rng(1)
def boot(d,skip=None):
    E=sorted({k[0] for k in d if k[0]!=skip}); s=np.array([sum(v for k,v in d.items() if k[0]==e) for e in E]); n=np.array([sum(k[0]==e for k in d) for e in E]); q=rng.integers(0,len(E),(10000,len(E))); b=s[q].sum(1)/n[q].sum(1); return s.sum()/n.sum(),*np.percentile(b,[2.5,97.5]),len(d) if skip is None else n.sum(),len(E)
f=lambda x:f"{100*(np.exp(x[0])-1):+.2f}% ({100*(np.exp(x[1])-1):+.2f} to {100*(np.exp(x[2])-1):+.2f}), {x[3]} calls, {x[4]} encounters"
for p in ('call','none','fewer'): print(p,f(boot(get(p))))
a=get('call'); L=[(boot(a,e),e) for e in sorted({k[0] for k in a})]
for w,x in (('lowest',min(L,key=lambda v:v[0][0])),('highest',max(L,key=lambda v:v[0][0])),('highest upper end',max(L,key=lambda v:v[0][2]))): print(w,'without encounter',x[1],f(x[0]))
print('upper end below .009 (1.5%) in',sum(x[0][2]<.009 for x in L),'of',len(L),'; below .017 (3%) in',sum(x[0][2]<.017 for x in L))
# the same calls and listeners only: those followed at both
b=get('none'); k=set(a)&set(b); d={i:a[i]-b[i] for i in k}; print('calls with a number at both, call less place',f(boot(d)))
for cut in (.03,.06,.1,.3): print('cut',cut,f(boot(get('call',cut))))
u=boot(a)[2]
for size,reads in ((1.5,.0107),(3,.0196)): print(f"a slowing by {size}% of all planted whales reads {100*reads:.2f} (rehearse.txt, before false rows are taken off); it stays above the upper end {100*u:.2f} until {1-u/reads:.0%} of the rows are false")
v=[float(r['change']) for r in R if r['place']=='call' and r['change']]; print(f"after the calls {sum(x<-.06 for x in v)} rows became faster by more than 6% and {sum(x>.06 for x in v)} slower")
w=collections.defaultdict(list)
for r in R:
    if r['place']=='call' and r['change'] and abs(float(r['change']))<=.06: w[int(r['encounter']),r['call'],r['deployment']].append(float(r['change']))
z=boot({k:np.mean(x) for k,x in w.items()}); print('without changes beyond 6%',f(z),f'; upper end {100*z[2]:.2f} against a reading of 1.18 for a slowing of all by 1.5% (silent.txt): until {1-z[2]/.0118:.0%} of the rows are false')
z3=z[2]; print(f"the same for 3%, reading 2.19: until {1-z3/.0219:.0%}")
