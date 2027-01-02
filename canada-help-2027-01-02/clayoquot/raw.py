"""Raw-sound check, step 2, with train.py of turn-to-starter (beam of four hydrophones, best train near the whale's own pace), put on this array.
Own direction: five 50 s windows that end 10 s, 70 s ... 250 s before the first click. Control: the same windows, azimuth turned by 45..315 deg, 12+ deg from any followed track.
Plants: clicks of another beginner's first minute scaled to 7.8-3 and 7.8-6 dB, put into a control direction's window."""
import sys,json
sys.path[:0]=['/home/user/up/experiments/turn-to-starter','/home/user/up/experiments/adeon','/home/user/up/experiments/whale-minutes','/home/user/up/experiments/start-stop']
import os;os.chdir('/home/user/up');import train,listen;os.chdir('/home/user/onc')
import numpy as np,glob,box,far
import count as K,cutraw
from multiprocessing import get_context
L=box.L;FS=16000;R=train.RECORDER;T=far.turn
def rot(v,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);return np.array([c*v[0]-s*v[1],s*v[0]+c*v[1],v[2]])
def clicks(b):
    """directions and times of the beginner's first minute, and bearings of everything else from 7 min before"""
    d=[]
    for p in FILES:
        t=K.hear.when(K.Path(p).stem).timestamp()
        if t+300>b['t']-372 and t<b['t']+62:
            q=K.load(p)[2]
            if len(q):q[:,0]+=t-b['t'];d.append(q)
    d,u=L.directions(np.concatenate(d),CAL,box.SNR);k=d[:,8]<far.KHZ;d,u=d[k],u[k];az=T(box.bearing(u,CAL['up']));f=(d[:,0]>=0)&(d[:,0]<60)&(abs(T(az-b['az']))<2)
    v=np.median(u[f],0);v/=np.linalg.norm(v);t=np.sort(d[f,0]);t=t[np.r_[True,np.diff(t)>.12]];i=np.diff(t);i=i[(i>.35)&(i<2)]
    return v,float(np.median(i)),t,az,float(np.median(d[f,1]))
def win(y,end):                                    # 51 s + pad that end at `end` s from the first click
    a=int((end+372-51)*FS);return y[:,a:a+52*FS]
def plant(y,src,t,level):
    P=[src[:,int((x+372)*FS)-32:int((x+372)*FS)+128]*train.TAP for x in t if x<49];e=train.smooth_n((y.astype('f8')**2).sum(0),8);fl=np.median(e[::8])
    own=np.median([train.smooth_n((p.astype('f8')**2).sum(0),8).max() for p in P]);a=np.sqrt(max(10**(level/10)*fl-1.12*fl,1e-20)/own);z=y.copy()
    for x,p in zip([x for x in t if x<49],P):
        k=int((x+1)*FS)-32
        if k>=0 and k+160<=z.shape[1]:z[:,k:k+160]+=(a*p).astype('f4')
    return z
train.TAP=np.r_[np.linspace(0,1,16),np.ones(112),np.linspace(1,0,32)].astype('f4')
def one(j):
    b,o=P[j],P[(j+7)%len(P)];v,pace,t,az,snr=I[j];y=train.band(np.load(f"raw/{b['t']:.1f}.npy"));own=[train.find(win(y,-10-60*m),v,pace) for m in range(5)]
    self_=train.find(win(y,51),v,pace);ctl=[]
    h=np.histogram(az,np.arange(-180,181,3))[0]
    busy=lambda a:h[[int(((a+z+180)%360)//3)%120 for z in range(-12,13,3)]].max()>=40
    for a in range(45,360,45):
        if busy(T(b['az']+a)):continue
        for m in range(5):
            s=train.find(win(y,-10-60*m),rot(v,a),pace);ctl.append((s[0],s[2]))
    vo,po,to,_,_=I[(j+7)%len(P)];pl={}
    for a in range(0,360,30):                      # donor direction is fixed by its sound: usable only if it is free here
        if a==0 and not busy(o['az']) and abs(T(o['az']-b['az']))>12:
            src=train.band(np.load(f"raw/{o['t']:.1f}.npy"))
            for m in range(2):
                w=win(y,-10-60*m);pl.setdefault('none',[]).append(train.find(w,vo,po)[::2])
                for lv in(4.8,1.8):pl.setdefault(str(lv),[]).append(train.find(plant(w,src,to,lv),vo,po)[::2])
        break
    return dict(t=b['t'],n=b['n'],few=b['few'],weak=b['weak'],snr=snr,pace=pace,own=[(s[0],s[2]) for s in own],self=(self_[0],self_[2]),ctl=ctl,pl=pl)
if __name__=='__main__':
    FILES=sorted(p for p in glob.glob('clicks/*.npz') if '.tmp' not in p);box.use(1314);tab=[K.load(p)[2] for p in FILES]
    CAL=box.calibrate([x for x in (d[d[:,8]<4.2] for d in tab) if 15<=len(x)<=80000],1314,echoes=False);listen.ARRAYS[R]=dict(T=CAL['T']);print('up',CAL['up'])
    P=[b for b in cutraw.pick() if os.path.exists(f"raw/{b['t']:.1f}.npy")];I=[clicks(b) for b in P]
    import time;t=time.time()
    if 'try' in sys.argv:print(json.dumps(one(0),default=float)[:1500]);print(time.time()-t);sys.exit()
    with get_context('fork').Pool(6) as p:R_=list(p.imap(one,range(len(P))))
    json.dump(R_,open('raw.json','w'),default=float);print(len(R_),time.time()-t)
