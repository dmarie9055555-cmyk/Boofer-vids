"""Measures a finished video against the viral targets in skill/SKILL.md. python3 measure.py final.mp4 [script.txt]"""
import sys,subprocess,re,numpy as np
f=sys.argv[1];W,H=96,96
def run(a):return subprocess.run(a,capture_output=True)
pr=run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height:format=duration','-of','csv=p=0',f]).stdout.decode().split();w,h=map(int,pr[0].split(',')[:2]);D=float(pr[-1]);V=h>w
raw=run(['ffmpeg','-v','error','-i',f,'-vf',f'fps=15,scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-']).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255;top=a[:,:int(H*.66)]
g=top.mean(3);d=np.abs(np.diff(g,axis=0)).mean((1,2));hist=np.stack([np.concatenate([np.histogram(x[...,c],16,(0,1))[0] for c in range(3)]) for x in top])/top[0,...,0].size
hd=np.abs(np.diff(hist,axis=0)).sum(1)/6;med=np.array([np.median(d[max(0,i-7):i+8]) for i in range(len(d))])
cut=[];[cut.append(i) for i in range(len(d)) if d[i]>.045 and d[i]>2.6*med[i]+.01 and hd[i]>.09 and (not cut or i-cut[-1]>5)]
t=[0]+[(i+1)/15 for i in cut]+[D];L=np.diff(t);mx,mn=top.max(3),top.min(3);sat=float(((mx-mn)/(mx+1e-3)).mean());bri=float(g.mean());mv=float((np.delete(d,cut)>.0035).mean())
I=re.findall(r'I:\s+(-?[\d.]+) LUFS',run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-']).stderr.decode());I=float(I[-1]) if I else 0
# real animation test at the full frame rate: slideshows, held stills and low-fps animation fail here
raw=run(['ffmpeg','-v','error','-i',f,'-vf','crop=iw:ih*0.66:0:0,scale=64:64,format=gray','-f','rawvideo','-']).stdout;b=np.frombuffer(raw,np.uint8).reshape(-1,64,64).astype(np.float32)
q=np.abs(np.diff(b,axis=0)).mean((1,2));fps=len(b)/D;alive=q>.05;run_=mxr=0
for x in alive:run_=0 if x else run_+1;mxr=max(mxr,run_)
# own motion: track points, take away the camera's pan, zoom and turn, and see how many points still move by themselves.
# A still picture with a camera move over it scores near 0. Real animation scores far higher.
import cv2
sw,sh=(360,640) if V else (640,360);rawc=run(['ffmpeg','-v','error','-i',f,'-vf',f'fps=10,scale={sw}:{sh},format=gray','-f','rawvideo','-']).stdout
c_=np.frombuffer(rawc,np.uint8).reshape(-1,sh,sw);own=[]
for i in range(0,len(c_)-3,max(1,len(c_)//240)):
    A,Bb=c_[i][:int(sh*.7)],c_[i+3][:int(sh*.7)]
    P=cv2.goodFeaturesToTrack(A,220,.01,9)
    if P is None or len(P)<25:continue
    Q,st,_=cv2.calcOpticalFlowPyrLK(A,Bb,P,None,winSize=(21,21),maxLevel=3);k=st[:,0]==1;P,Q=P[k][:,0],Q[k][:,0]
    if len(P)<25:continue
    M,_=cv2.estimateAffinePartial2D(P,Q,ransacReprojThreshold=.8)
    if M is None:continue
    e=np.linalg.norm(P@M[:,:2].T+M[:,2]-Q,axis=1);own.append(float((e>1.2).mean()*100))
own=np.array(own or [0]);stiff=float((own<8).mean()*100)
R=[('frames per sec',fps,(29,61)),('frames alive %',alive.mean()*100,(93,100)),('longest freeze s',mxr/fps,(0,.5)),('own motion %',float(np.median(own)),(20,100)),('stiff moments %',stiff,(0,25)),('length s',D,(56,180) if V else (300,900)),('shots',len(L),None),('median shot s',float(np.median(L)),(1.4,2.6)),('longest shot s',float(L.max()),(0,6)),('moving %',mv*100,(80,100)),('saturation',sat,(.40,.75)),('brightness',bri,(.25,.60)),('loudness LUFS',I,(-16.5,-13.5))]
if len(sys.argv)>2:
    n=len(re.sub(r'\[[^\]]*\]','',open(sys.argv[2],encoding='utf-8').read()).split());R.append(('words a second',n/D,(2.9,4.7)))
for k,v,r in R:print(f'{k:16}{v:8.2f}  '+('' if r is None else 'ok' if r[0]<=v<=r[1] else f'LOOK: target {r[0]} to {r[1]}'))
print('LOG: '+', '.join(f'{k} {v:.2f}' for k,v,_ in R))
