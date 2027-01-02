"""16 random weeks of CQSH, 2025-2026, April and October 2026 out (files missing). Seed 20270102."""
import datetime as D,random
d=D.date(2025,1,6);w=[]
while d+D.timedelta(7)<=D.date(2026,12,28):
    days=[d+D.timedelta(i) for i in range(7)]
    if not any((x.year,x.month) in((2026,4),(2026,10)) for x in days):w.append(d)
    d+=D.timedelta(7)
random.Random(20270102).shuffle(w)
print(len(w));open('weeks.txt','w').write('\n'.join(map(str,w)))
print([str(x) for x in w[:16]])
