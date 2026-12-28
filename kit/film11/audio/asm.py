import subprocess,glob,re,os
os.chdir('/home/claude/film11');N=2547;n_=lambda p:int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','))
cov=[None]*N
for c in range(24):
    a,b=c*110,min(N,c*110+110);p=f'out/c{c:02d}.mp4';assert n_(p)==b-a,p
    for f in range(a,b):cov[f]=(p,f-a)
for p in sorted(glob.glob('fix/s*.mp4'),key=os.path.getmtime):
    if 'tmp' in p:continue
    a,b=map(int,re.search(r'_(\d+)_(\d+)',p).groups());assert n_(p)==b-a,p
    for f in range(a,b):cov[f]=(p,f-a)
seg=[]
for p,i in cov:
    if seg and seg[-1][0]==p and seg[-1][2]==i:seg[-1][2]=i+1
    else:seg.append([p,i,i+1])
I=[];F=''
for k,(p,a,b) in enumerate(seg):I+=['-i',p];F+=f'[{k}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}];'
look='vibrance=intensity=0.10,eq=gamma=0.90:saturation=1.05:contrast=1.02,'
F+=''.join(f'[v{k}]' for k in range(len(seg)))+f'concat=n={len(seg)}:v=1,settb=1/30,setpts=N,{look}ass=../w11/caps.ass:fontsdir=/home/claude/work/fonts,format=yuv420p[v]'
subprocess.run(['ffmpeg','-y','-v','error']+I+['-i','../w11/mix2.wav','-filter_complex',F,'-map','[v]','-map',f'{len(seg)}:a','-r','30','-c:v','libx264','-preset','medium','-crf','21','-maxrate','5M','-bufsize','10M','-profile:v','high','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','../w11/final.mp4'],check=True);print(len(seg),n_('../w11/final.mp4'),os.path.getsize('../w11/final.mp4')/1e6)
