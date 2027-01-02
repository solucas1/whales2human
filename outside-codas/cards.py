"""python3 cards.py OUT seed source... : blind cards in sheets of 12. source: a ctrl pkl or a folder of read.py (all marks, at most the first 10 of a file). No key is written: `cards.py --key OUT seed source...` makes it again after the judging."""
import sys,os,json,glob,pickle
import numpy as np,pandas as pd,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import whale as w
from known_cards import card
from concurrent.futures import ProcessPoolExecutor
def load(src):
    if src.endswith('.pkl'):return pickle.load(open(src,'rb'))
    o=[]
    for f in sorted(glob.glob(src+'/*.json')):
        h=json.load(open(f));n=os.path.basename(f)[:-5]
        for m in h['marks'][:10]:
            z=dict(np.load(f"{src}/keep/{n}_{int(m['start']//240):02d}.npz"));T=m['start']-float(z['t0'])+np.r_[0,np.cumsum(m['gaps'])]/1e3;o.append(card(z,T,os.path.basename(src.rstrip('/')),f"{n}@{m['start']}"))
    return o
def draw(ax,c,n):
    T,t,s=c['T'],c['t'],c['s'];q=c['L']/4.;ax.fill_between(np.arange(len(q))/w.FB+c['L0'],0,q,lw=0,step='mid',color='#9fb0cc')
    W=c['w'].astype('f4');P=w._pulses(W);me=[int(np.abs(t-u).argmin()) for u in T];o=np.array([j for j in range(len(t)) if j not in me and s[j]>c['level']-16],int)
    if len(o):
        like=np.array([np.median([w.like(W,P,m,j)[0] for m in me[:5]]) for j in o]);ax.scatter(t[o],s[o],c=np.where(like>=.6,'#d62728',np.where(like>=.45,'#ff9f40','#555555')),s=np.where(like>=.45,22,9),lw=0,zorder=3)
    ax.scatter(t[me],s[me],c='#1f4fd8',s=30,lw=0,zorder=4);top=max(40,c['level']+12);ax.plot(T,np.full(len(T),top-3),'v',c='#1f4fd8',ms=6,zorder=4);ax.set_xlim(-3,T[-1]+2.5);ax.set_ylim(6,top);ax.set_title(f'card {n}',fontsize=11,loc='left',pad=2);ax.tick_params(labelsize=7,length=2);ax.grid(alpha=.25,lw=.4)
def sheet(a):
    out,k,C=a;f,ax=plt.subplots(6,2,figsize=(20,15),dpi=75)
    for x in ax.ravel()[len(C):]:x.set_visible(False)
    for x,(n,c) in zip(ax.ravel(),C):draw(x,c,n)
    f.tight_layout(pad=.4);f.savefig(f'{out}/sheet{k:02d}.png');plt.close(f)
if __name__=='__main__':
    key=sys.argv[1]=='--key';a=sys.argv[2:] if key else sys.argv[1:];out,seed,src=a[0],int(a[1]),a[2:];C=[c for s in src for c in load(s)];g=np.random.default_rng(seed);C=[C[i] for i in g.permutation(len(C))]
    if key:pd.DataFrame([dict(card=i+1,what=c['what'],src=c['src'],clicks=len(c['T']),level=round(c['level'],1)) for i,c in enumerate(C)]).to_csv(out.rstrip('/')+'_key.csv',index=False);sys.exit()
    os.makedirs(out,exist_ok=True)
    with ProcessPoolExecutor(3) as ex:list(ex.map(sheet,[(out,i//12+1,[(j+1,C[j]) for j in range(i,min(i+12,len(C)))]) for i in range(0,len(C),12)]))
    print(len(C),'cards')
