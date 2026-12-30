import subprocess,numpy as np
r=subprocess.run(['ffmpeg','-v','error','-i','/home/claude/w21/final.mp4','-vf','crop=iw:ih*0.68:0:0,scale=72:88,format=gray','-f','rawvideo','-'],capture_output=True).stdout
b=np.frombuffer(r,np.uint8).reshape(-1,88,72).astype(float);d=np.abs(np.diff(b,axis=0)).mean((1,2))
import math
S=[math.ceil(float(l.split()[1])*30-1e-6) for l in subprocess.run(['node','/home/claude/film21/film.mjs','list'],capture_output=True,text=True).stdout.strip().split('\n')]
for i in range(1,len(d)-1):
    f=i+1
    if any(abs(f-s)<=1 for s in S):continue
    if d[i]>9 and d[i]>2.2*max(d[i-1],d[i+1]):k=max(j for j,s in enumerate(S) if s<=f);print('frame',f,'t',round(f/30,2),'shot',k,'+%d'%(f-S[k]),d[i].round(1),d[i-1].round(1),d[i+1].round(1))
