"""Gulf encounters of T-4386 cut into the blocks of #5023 with the strides and call offsets of its frozen roster,
then its frozen score rules on random sets of 43. Every encounter's row comes from score.py unedited.

python3 no_transfer.py CHECKOUT N [even]     CHECKOUT: root of a checkout of #5023 (head 6865ec971), N: random sets a line (4000 in the comment),
                                             even: every block every 600 s and the call in the middle, in place of the roster's layout
BEFORE and LONG: s of sound before the call and in all, from experiments/gulf-fast-start/after.py"""
import csv,sys,collections,pathlib,importlib.util,tempfile,json
from multiprocessing import Pool
import numpy as np
from scipy.stats import t as T
R_=pathlib.Path(sys.argv[1]); H=R_/"experiments/group-turns"; C=R_/"experiments/cross-ocean-postcoda-sinking"; sp=importlib.util.spec_from_file_location("sc",C/"score.py"); sc=importlib.util.module_from_spec(sp); sp.loader.exec_module(sc)
BEFORE=4080.; LONG=8400.; EVEN="even" in sys.argv
G=[]
for d in("known","new"):
    E=list(csv.DictReader(open(H/f"{d}/encounters.csv"))); X={}
    for n in("pieces","turned"):
        X[n]=collections.defaultdict(list)
        for r in csv.DictReader(open(H/f"{d}/{n}.csv")): X[n][r["encounter"]].append([float(r[k]) for k in("at","ms","way","score")])
    for r in E: G.append(dict(id=f"{d}{r['encounter']}",set=d,dep=r["deployment"],date=str(int(float(r["clock"])//86400)),kind=r["kind"],holes=[int(h)*5-BEFORE for h in r["holes"].split()],pieces=np.array(X["pieces"][r["encounter"]]).reshape(-1,4),turned=np.array(X["turned"][r["encounter"]]).reshape(-1,4)))
def rows(cfg):
    S,u=cfg; sc.BOOT_DRAWS=10
    with tempfile.TemporaryDirectory() as td:
        td=pathlib.Path(td); W={n:open(td/f"{n}.csv","w") for n in("encounters","blocks","pieces","turned")}
        W["encounters"].write("encounter,u_call_s,ocean,deployment,date_utc,kind,isolated\n"); W["blocks"].write("encounter,k,whole\n")
        for n in("pieces","turned"): W[n].write("encounter,k,at,ms,way,score\n")
        for g in G:
            W["encounters"].write(f"{g['id']},{u},x,{g['dep']},{g['date']},{g['kind']},1\n")
            for k in range(-8,7):
                a=S*k-u; b=a+300
                ok=a>=-BEFORE and b<=LONG-BEFORE and sum(a-5<h<b for h in g["holes"])<=3
                W["blocks"].write(f"{g['id']},{k},{int(ok)}\n")
                for n in("pieces","turned"):
                    q=g[n]; q=q[(q[:,0]>=a+30)&(q[:,0]<=b-30)]
                    for x in q: W[n].write(f"{g['id']},{k},{x[0]-a},{x[1]},{x[2]},{x[3]}\n")
        for f in W.values(): f.close()
        R=sc.score_folder(td,C/"weights_5min.csv")
    return {r["encounter"]:(r["d_net"],np.nan if r["d_resid"] is None else r["d_resid"],r["d_steep"],r["d_turned"]) for r in R["per_encounter"]}
def main():
    ro=[(600. if EVEN else float(r["stride_s"]),150. if EVEN else float(r["u_call_s"]),r["deployment"],r["date_utc"]) for r in csv.DictReader(open(C/"encounters_roster.csv")) if r["isolated"]=="1"]
    cf=sorted({(s,u) for s,u,_,_ in ro})
    with __import__("multiprocessing").get_context("fork").Pool(4) as p: M=dict(zip(cf,p.map(rows,cf)))
    ids=[g["id"] for g in G]; A=np.full((len(ro),len(ids),4),np.nan)
    for i,(s,u,_,_) in enumerate(ro):
        for j,n in enumerate(ids):
            if n in M[(s,u)]: A[i,j]=M[(s,u)][n]
    print(len(ro),"roster encounters,",len(cf),"block layouts; eligible share",np.isfinite(A[:,:,0]).mean().round(3),"with a forecast",np.isfinite(A[:,:,1]).mean().round(3)); print("means net,resid,steep,turned",np.nanmean(A,(0,1)).round(4))
    for name,sel in(("known",slice(0,87)),("new",slice(87,None))): print(name,np.nanmean(A[:,sel],(0,1)).round(4),"sd",np.nanstd(A[:,sel],(0,1)).round(3))
    dep=np.array([x[2] for x in ro]); date=np.array([x[3] for x in ro]); rng=np.random.default_rng(5023); N=int(sys.argv[2])
    base=np.nanmean(A,(0,1)); print("world, runs 'held','failed','mixed' | why failed: p>.05, upper<.1 only | mean above .04 among failed")
    def one(x):   # the rule of score.py for one set
        n=x[:,0]; q=lambda v:(v.mean(),v.std(ddof=1)/np.sqrt(len(v)),len(v)); res=[]
        for c in range(4):
            v=x[:,c]; v=v[np.isfinite(v)]; m,s,k=q(v); res.append((m,1-T.cdf(m/s,k-1),v))
        bt=lambda v:np.percentile(v[rng.integers(0,len(v),(1000,len(v)))].mean(1),[2.5,97.5])
        (mn,pn,vn),(mr,pr,vr),(ms,ps,_),(mt,pt,_)=res; cn=bt(vn); cr=bt(vr)
        lodo=all(n[dep!=d].mean()>0 for d in set(dep)); dt=np.mean([n[date==d].mean() for d in set(date)])>0
        if mn>=.04 and pn<=.025 and cn[0]>0 and mr>=.04 and pr<=.025 and cr[0]>0 and ms>0 and ps<=.025 and mt<.5*mn and pt>.05 and lodo and dt: return 0,pn,cn[1],mn
        return (1 if cn[1]<.1 or pn>.05 else 2),pn,cn[1],mn
    for src,pool in(("all Gulf",np.arange(len(ids))),("new only",np.arange(87,len(ids)))):
        b=np.nanmean(A[:,pool],(0,1))
        for w,f in(("full Gulf effect",0.),("half",.5),("none",1.)):
            o=[]
            for _ in range(N):
                x=np.empty((len(ro),4))
                for i in range(len(ro)):
                    while True:
                        j=rng.choice(pool)
                        if np.isfinite(A[i,j,0]): break
                    x[i]=A[i,j]-f*np.r_[b[:3],0]
                o.append(one(x))
            o=np.array(o); L=o[:,0]; F=o[L==1]
            print(f"{src:9s} {w:17s} held {np.mean(L==0):.3f} failed {np.mean(L==1):.3f} mixed {np.mean(L==2):.3f} | failed with p>.05 {np.mean((L==1)&(o[:,1]>.05)):.3f}, failed though upper limit >=.1 {np.mean((L==1)&(o[:,2]>=.1)):.3f}, upper limit >= {b[0]:.3f} {np.mean((L==1)&(o[:,2]>=b[0])):.3f}",flush=True)
main()
