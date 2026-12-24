import subprocess,glob,re,os
cov=[None]*5292
for c in range(20):
    for f in range(c*262,min(5292,(c+1)*262) if c<19 else 5292):cov[f]=(f'../film5/out/c{c:02d}.mp4',f-c*262)
order=['132-372','690-804','2447-2503','1905-2110','1440-1575','1307-1348','2253-2297','3173-3344','1348-1349','2658-2718','4287-4404','4448-4608','3400-3449','n1007-1149','n4739-4844','n2297-2390','n2503-2577']
for s in order:
    a,b=map(int,s.strip('n').split('-'));p=f'../film5/fix/{s}.mp4';n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','));assert n==b-a,(s,n)
    for f in range(a,b):cov[f]=(p,f-a)
for c in range(20):
    p=f'../film5/out/c{c:02d}.mp4';n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','));assert n==(262 if c<19 else 5292-19*262),(c,n)
seg=[]
for f,(p,i) in enumerate(cov):
    if seg and seg[-1][0]==p and seg[-1][2]==i:seg[-1][2]=i+1
    else:seg.append([p,i,i+1])
print(len(seg),sum(b-a for _,a,b in seg));I=[];F=''
for k,(p,a,b) in enumerate(seg):I+=['-i',p];F+=f'[{k}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}];'
F+=''.join(f'[v{k}]' for k in range(len(seg)))+f'concat=n={len(seg)}:v=1,settb=1/30,setpts=N,ass=caps.ass:fontsdir=/home/claude/work/fonts,format=yuv420p[v]'
subprocess.run(['ffmpeg','-y','-v','error']+I+['-i','mix2.wav','-filter_complex',F,'-map','[v]','-map',f'{len(seg)}:a','-r','30','-c:v','libx264','-preset','medium','-crf','21','-maxrate','11M','-bufsize','22M','-profile:v','high','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest','final.tmp.mp4'],check=True);os.rename('final.tmp.mp4','final.mp4')
