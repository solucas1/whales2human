"""Fast click finder: band 3-8 kHz, envelope at 8 kHz rate. Same constants as pair.py (LOUD, 5 ms peaks, 2 s floor)."""
import sys,io,re,time; sys.path.insert(0,'/home/user/lab/code')
import numpy as np, pair
from scipy import fft as sf, ndimage, signal
FS=64000; OUT=8000
def env(x,lo=3000.,hi=8000.,edge=300.):
    n=len(x)//8*8; x=x[:n]; X=sf.rfft(x)
    # median spectrum for evening out, from 40 pieces
    seg=x[:len(x)//2048*2048].reshape(-1,2048)[::8]; P=np.median(np.abs(sf.rfft((seg-seg.mean(1,keepdims=True))*np.hanning(2048).astype('f4'),axis=1))**2,0)
    at=np.fft.rfftfreq(2048,1/FS); a,b=int((lo-edge)*n/FS),int((hi+edge)*n/FS); f=np.arange(a,b)*FS/n
    w=np.clip((f-lo+edge)/edge,0,1)*np.clip((hi+edge-f)/edge,0,1)/np.sqrt(np.interp(f,at,ndimage.median_filter(P,5))+1e-12)
    Y=np.zeros(n//8,'c8'); Y[:b-a]=X[a:b]*w
    return np.abs(sf.ifft(Y)).astype('f4')
def peaks(e,least=pair.LOUD,most=3000):
    e=ndimage.uniform_filter1d(e,3); b=2*OUT
    fl=np.median(e[:len(e)//b*b:2].reshape(-1,b//2),1); fl=ndimage.median_filter(fl,5,mode='nearest')
    e=e/np.maximum(np.interp(np.arange(len(e)),np.arange(len(fl))*b+b/2,fl),1e-9).astype('f4')
    i=np.flatnonzero((e>=least)&(e==ndimage.maximum_filter1d(e,81)))
    if len(i)>most: i=np.sort(i[np.argsort(e[i])[-most:]])
    j=np.clip(i,1,len(e)-2); y0,y1,y2=e[j-1],e[j],e[j+1]; q=y0-2*y1+y2; d=np.where(q<0,.5*(y0-y2)/np.where(q<0,q,1),0)
    d=np.clip(d,-.6,.6); return (j+d)/OUT,20*np.log10(e[i])
def parse(raw):
    import obspy
    p=obspy.read(io.BytesIO(raw)); x=np.concatenate([q.data for q in p]).astype('f4'); return x-np.median(x[::7]),p[0].stats.starttime
if __name__=='__main__':
    from look import find
    p=find('302','2022-05-03','17:00'); T=time.time; t0=T(); raw=pair.get(p); t1=T(); x,s=parse(raw); t2=T(); e=env(x); t3=T(); t,l=peaks(e); t4=T(); sp=pair.spectra(x,t); t5=T()
    a=pair.analytic(x,*pair.BAND); i,l0=pair.peaks(a,pair.LOUD,3000); t6=T()
    print('get %.1f parse %.1f env %.1f peaks %.1f spectra %.1f OLD %.1f'%(t1-t0,t2-t1,t3-t2,t4-t3,t5-t4,t6-t5)); o=i/64000
    k=np.searchsorted(t,o).clip(1,len(t)-1); d=np.minimum(abs(t[k]-o),abs(t[k-1]-o)); print(len(o),len(t),'old found by new within .3ms',(d<.0003).mean())
