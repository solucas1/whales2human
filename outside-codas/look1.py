"""python3 look1.py STAMP SECOND OUT : waveform and spectrogram 2 s before to 2.5 s after a mark"""
import sys,pandas as pd,numpy as np,whale as w,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
S=pd.read_csv('/home/user/w/sample.csv');r=S[S.file.str.contains(sys.argv[1])].iloc[0];a=float(sys.argv[2]);x,t0=w.sound(r.file,int(r.bytes),a-2,a+2.5);f,ax=plt.subplots(3,1,figsize=(15,9));t=np.arange(len(x))/w.FS+t0-a
ax[0].plot(t,x,lw=.3);ax[1].specgram(x+1e-9,2048,w.FS,noverlap=1024);ax[1].set_ylim(0,50000);ax[2].specgram(x+1e-9,4096,w.FS,noverlap=2048);ax[2].set_ylim(0,8000);f.savefig(sys.argv[3],dpi=60)
