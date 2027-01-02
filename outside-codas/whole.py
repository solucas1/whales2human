"""python3 whole.py FILE : reads one recording whole and decodes it in one go, to see whether pieces that could not be cut out hold sound"""
import sys,io,pandas as pd,soundfile as sf,whale as w,numpy as np
S=pd.read_csv('/home/user/w/sample.csv');r=S[S.file.str.contains(sys.argv[1])].iloc[0];b=w.fetch(r.file,0,int(r.bytes))
try:
    f=sf.SoundFile(io.BytesIO(b));x=f.read(dtype='int16')
    print(len(x)/w.FS,[(k,int(np.abs(x[k*240*w.FS:(k+1)*240*w.FS].astype(int)).max()),len(np.unique(x[k*240*w.FS:(k+1)*240*w.FS:997]))) for k in range(10)])
except Exception as e:print(repr(e))
