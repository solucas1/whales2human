import sys,csv,statistics as S
k=lambda p:list(csv.DictReader(open(p)))
a=[r for r in k(sys.argv[1]) if 1623542400<=float(r['start'])<1623888000]; b={r['start']:r for r in k(sys.argv[2])}
p=[(r,b[r['start']]) for r in a if r['start'] in b]
print(len(a),'published',len(b),'ours',len(p),'same start')
for c in ('last','next','others'):
    d=[abs(float(x[c])-float(y[c])) for x,y in p if x[c]!='nan' and y[c]!='nan']; print(c,len(d),'middle %.4f s, largest %.4f s'%(S.median(d),max(d)))
print('same n',sum(x['n']==y['n'] for x,y in p))
print('only published:',[r['start'] for r in a if r['start'] not in b],'only ours:',[s for s in b if s not in {r['start'] for r in a}])
print('with another whale before (scored rows): published',sum(r['n']!='0' for r in a),'ours',sum(r['n']!='0' for r in b.values()))
