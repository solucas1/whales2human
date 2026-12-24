"""How much each click sounds like one whale: log likelihood ratio of spectrum and level against the other clicks of the same minutes."""
import numpy as np
def rob(s): m=np.median(s,0); return m,np.median(np.abs(s-m),0)*1.5
class Voice:
    """own: this whale's click times on one hydrophone H=(t,level,spectra,_)"""
    def __init__(s,H,own):
        s.T,s.L=H[0],H[1].astype(float); s.S=H[2][:,0].astype(float); s.own=np.sort(own); s.k=np.searchsorted(s.T,s.own).clip(0,len(s.T)-1); s.mem={}
    def like(s,c1,c2):
        """clicks between c1 and c2 and their ratio"""
        out=[]
        for q in range(int(c1//120),int((c2-1e-6)//120)+1):
            if q not in s.mem:
                c=q*120+60; i=np.argsort(np.abs(s.own-c))[:120]; k=np.sort(s.k[i]); g=(s.T>=q*120)&(s.T<q*120+120); bgk=(s.T>=c-300)&(s.T<c+300)
                if g.sum()==0 or len(k)<12: s.mem[q]=(s.T[g],np.zeros(g.sum()))
                else:
                    m,d=rob(s.S[k]); d=np.maximum(d,5.); lm,ld=rob(s.L[k]); ld=max(ld,2.); M,D=rob(s.S[bgk]); D=np.maximum(D,5.); LM,LD=rob(s.L[bgk]); LD=max(LD,2.)
                    f=lambda m,d,lm,ld:(-.5*np.minimum(((s.S[g]-m)/d)**2,9)-np.log(d)).mean(1)*5-.5*np.minimum(((s.L[g]-lm)/ld)**2,9)-np.log(ld)
                    s.mem[q]=(s.T[g],f(m,d,lm,ld)-f(M,D,LM,LD))
            out.append(s.mem[q])
        t=np.concatenate([o[0] for o in out]); w=np.concatenate([o[1] for o in out]); k=(t>=c1)&(t<c2); return t[k],w[k]
    def pick(s,c1,c2,cut=0.): t,w=s.like(c1,c2); return t[w>cut]
