"""Census of coda bouts on Pacific seabed recorders (public tables of T-2994, T-3086, T-3886). Reads names, places and times only."""
import csv, datetime, collections, sys
import numpy as np
U=str(__import__('pathlib').Path(__file__).resolve().parent.parent)+'/'; rd=lambda n:list(csv.DictReader(open(U+n,newline='',encoding='utf-8-sig')))
SKIP={'amsam_a_01':'no real call by eye','hawaii_k_36':'7 of 7 struck out by eye','hawaii_k_33':'recorder without a vote','saipan_a_07':'5 of 10 struck out by eye'}
clk=lambda f:datetime.datetime.strptime(f,'%Y%m%d_%H%M%S').replace(tzinfo=datetime.timezone.utc).timestamp()
C={}
for r in rd('who-calls-next/calls.csv'): C[r['deployment'],r['file'],f"{float(r['start']):.4f}"]=(float(r['clock']),r['gaps'],r['kind'],'T-3086')
nin=nout=0
for r in rd('who-calls-next/mended-calls.csv'):
    k=(r['deployment'],r['file'],f"{float(r['start']):.4f}")
    if r['what']=='in': C[k]=(float(r['clock']),r['gaps'],r['kind'],'T-3086 mended'); nin+=1
    elif k in C: del C[k]; nout+=1
W={(r['deployment'],r['file'],f"{float(r['start']):.4f}"):r for r in rd('deep-callers/mended/whole.csv')}; dd={'phr_b_13','phr_b_15','phr_b_16','hawaii_k_31','hawaii_k_32','hawaii_k_33','hawaii_k_36'}
for k in [k for k in C if k[0] in dd and k not in W]: del C[k]; nout+=1
for k,r in W.items():
    if k not in C: C[k]=(float(r['clock']),r['gaps'],r['kind'],'T-2994 mended'); nin+=1
have={k[0] for k in C}
for r in rd('postcoda-departures/calls.csv'):
    k=(r['deployment'],r['file'],f"{float(r['start']):.4f}")
    if k not in C: C[k]=(float(r['clock']),r['gaps'],r['kind'],'T-3886')
no=set()
for n in ('who-calls-next/looks.csv','deep-callers/looks.csv','deep-callers/mended/looks.csv','deep-callers/whole-looks.csv'):
    for r in rd(n):
        if r.get('eye')=='not' : no.add(r['call'])
print('mended in',nin,'out',nout,'struck by eye',len(no))
by=collections.defaultdict(list)
for (d,f,s),v in C.items(): by[d].append((v[0],f,s,v[1],v[2],v[3]))
rows=[];E=0;last={}
T=collections.OrderedDict()
for d in sorted(by):
    L=sorted(by[d]); e0=E; nb=0; prev=None
    for c,f,s,g,k,src in L:
        if prev is None or c-prev>6*3600: E+=1
        bout=prev is None or c-prev>=120; prev=c+sum(map(float,g.split()))/1e3
        if bout: nb+=1; rows.append(dict(encounter=E,deployment=d,call=f"{f}@{s}",first=s,last=f"{float(s)+sum(map(float,g.split()))/1e3:.4f}",clicks=len(g.split())+1,kind=k,clock=c,source=src,ok=int(d not in SKIP and f"{f}@{s}" not in no and not d.startswith('dclde_wat'))))
    print(f"{d:16s} calls {len(L):5d} encounters {E-e0:3d} bouts {nb:4d} {SKIP.get(d,'')}")
w=csv.DictWriter(open('openings.csv','w',newline=''),list(rows[0]));w.writeheader();w.writerows(rows)
k=[r for r in rows if r['ok']]; print('usable',len(k),'bouts',len({r['encounter'] for r in k}),'encounters')
w=csv.writer(open('known.csv','w',newline=''));w.writerow('deployment file start gaps'.split());w.writerows((d,f,s,v[1]) for (d,f,s),v in sorted(C.items()))
