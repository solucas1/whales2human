import sys,pickle; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, gate1
from voice import Voice
for k in map(int,sys.argv[1:]):
    p=pickle.load(open(f'/home/user/lab/plant/{k}.pkl','rb')); host=p['a'][3]; H=gate1.day(host); r=[]
    for h in (0,1):
        P=p['AB'[h]]; G=gate1.merge(H[h],*P); V=Voice(G,P[0]); t,w=V.like(p['s'],p['e']); own=np.isin(t,P[0])
        r.append([round((w[own]>0).mean(),2),round((w[~own]>0).mean(),2),round((w[own]>1).mean(),2),round((w[~own]>1).mean(),2)])
    print(k,host[5:],'own/others kept at 0, at 1: top',r[0],'bottom',r[1])
