"""Dives around the one case that differs. python3 why.py NEXT_DIVE_FOLDER PACIFIC_BOXES_FOLDER WORK"""
import sys;sys.path[:0]=sys.argv[1:3]
import next_dive as N,numpy as np
s=N.Sound(sys.argv[3]);W=N.follow(N.pieces(s.tracks))
for n,w in enumerate(W):
    for x,b in N.dives(s,w):
        if x[0]<1623803500 and x[-1]>1623797000:
            g=np.diff(x);k=np.argsort(-g)[:3];print(n,'from %.1f to %.1f'%(x[0],x[-1]),'bearing %.0f'%b,'largest holes',[(round(float(x[i]),1),round(g[i])) for i in k])
