"""python3 mend_bad.py FOLDER : reads again, decoded in one go, every file of the folder with a piece that could not be cut out"""
import sys,glob,json,os,io,pandas as pd,soundfile as sf,read,whale as w
S=pd.concat([pd.read_csv(f) for f in ['/home/user/w/sample.csv',*glob.glob('/home/user/w/back*.csv')]])
for f in glob.glob(sys.argv[1]+'/*.json'):
    h=json.load(open(f))
    if not h['bad']:continue
    size=int(S[S.file==h['file']].bytes.iloc[0]);x=sf.read(io.BytesIO(w.fetch(h['file'],0,size)),dtype='float32')[0]
    w.sound=lambda n,s,a,b:(x[int(a*w.FS):int(b*w.FS)],a)
    os.rename(f,f+'.first');read.one((h['deployment'],h['file'],size,sys.argv[1]));q=json.load(open(f));print(f,'was',h['bad'],len(h['marks']),'now',q['bad'],len(q['marks']))
