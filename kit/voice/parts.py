"""Cuts one long horizontal film into vertical TikTok parts.
Usage: python3 parts.py film_nocaptions.mp4 words.json outdir --title "NEVER FALL ASLEEP" [--parts 7] [--hooks hooks.txt] [--focus focus.txt]
film_nocaptions = the finished film WITH its final sound but WITHOUT burned-in captions (1920x1080).
hooks.txt: one line per part, six words at most, shown at the top. focus.txt: lines "seconds x" with x from 0 (left) to 1 (right): where the middle of the
square picture sits from that time on (change it only on a cut). Default 0.5.
Every part is longer than 61 seconds, cut in the longest pause near its place, never inside a word. Writes part1.mp4 ... and parts.json."""
import sys,json,subprocess,os,re,argparse
A=argparse.ArgumentParser();A.add_argument('film');A.add_argument('words');A.add_argument('out');A.add_argument('--title',required=True);A.add_argument('--parts',type=int,default=7);A.add_argument('--hooks');A.add_argument('--focus');A.add_argument('--fonts',default='/home/claude/work/fonts');a=A.parse_args()
os.makedirs(a.out,exist_ok=True)
pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height:format=duration','-of','json',a.film],capture_output=True,text=True,check=True).stdout)
v=next(s for s in pr['streams'] if s['codec_type']=='video');D=float(pr['format']['duration']);W,H=v['width'],v['height']
assert W>H,'the film must be horizontal'
w=json.load(open(a.words));n=min(a.parts,int(D//66))
if n<2:sys.exit(f'Only {D:.0f} s long: too short to cut into parts of more than 61 s')
# each gap between words: (length, cut time); a gap after . ! ? counts more
G=[]
for (t0,x),(t1,_) in zip(w,w[1:]):
    d=t1-t0-min(.5,.07*len(x)+.05);G.append((d+(.5 if x[-1:] in '.!?' else 0),t1-min(.12,max(0,d)/2)))
cuts=[0.]
for k in range(1,n):
    left=n-k;c=k*D/n;ok=[g for g in G if cuts[-1]+62<=g[1]<=D-62*left and abs(g[1]-c)<14] or [g for g in G if cuts[-1]+62<=g[1]<=D-62*left]
    if not ok:sys.exit('No clean place to cut; use fewer parts')
    cuts.append(max(ok,key=lambda g:g[0]-abs(g[1]-c)*.03)[1])
cuts.append(D);hooks=[l.strip() for l in open(a.hooks)] if a.hooks else []
F=[(0,.5)]+([tuple(map(float,l.split())) for l in open(a.focus) if l.strip()] if a.focus else [])
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
HD="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: C,Lilita One,104,&H0000D9FF,&H0,&H00101010,&H80000000,0,0,0,0,100,100,1,0,1,8,3,5,60,60,0,1
Style: P,Lilita One,74,&H00101010,&H0,&H0000D9FF,&H0,0,0,0,0,100,100,2,0,3,16,0,5,60,60,0,1
Style: T,Lilita One,84,&H00FFFFFF,&H0,&H00101010,&H80000000,0,0,0,0,100,100,1,0,1,7,3,5,70,70,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
J=[];fast='FAST' in os.environ
for k in range(n):
    s,e=cuts[k],cuts[k+1];L=e-s;ev=[]
    def add(t0,t1,st,x,y,txt,tag=''):ev.append(f'Dialogue: 0,{ts(t0)},{ts(t1)},{st},,0,0,0,,{{\\pos({x},{y}){tag}}}{txt}')
    add(0,L,'P',540,210,f'PART {k+1} OF {n}');add(0,L,'T',540,330,(hooks[k] if k<len(hooks) and hooks[k] else a.title).upper())
    ww=[(t-s,x) for t,x in w if s-.05<=t<e-.05];i=0
    while i<len(ww):
        g=[ww[i]];i+=1
        while i<len(ww) and len(g)<3 and len(' '.join(x for _,x in g+[ww[i]]))<=16 and g[-1][1][-1:] not in '.,!?' and ww[i][0]-g[-1][0]<.7:g.append(ww[i]);i+=1
        end=min(ww[i][0] if i<len(ww) else L,g[-1][0]+1.0);end=min(end,L)
        txt=re.sub(r'[.,](?=\s|$)','',' '.join(x for _,x in g)).upper();q=min(100,int(1600/max(1,len(txt))))
        add(max(0,g[0][0]),end,'C',540,1560,txt,f'\\fscx{q}\\fscy{q}')
    if k<n-1:add(max(0,L-2.6),L,'P',540,1720,f'PART {k+2} IN 1 HOUR')
    p=f'{a.out}/part{k+1}';open(p+'.ass','w').write(HD+'\n'.join(ev)+'\n')
    cx=f'{F[0][1]}'
    for t,x in F[1:]:cx=f'if(gte(t,{t-s:.3f}),{x},{cx})'
    fc=(f"[0:v]split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=14,eq=brightness=-0.16,scale=1080:1920[bg];"
        f"[b]crop={H}:{H}:x='({W}-{H})*({cx})':y=0,scale=1080:1080[fg];[bg][fg]overlay=0:430,ass={p}.ass:fontsdir={a.fonts},fps=30,format=yuv420p[v];"
        f"[0:a]afade=t=in:d=0.03,afade=t=out:st={L-.12:.2f}:d=0.12,loudnorm=I=-14:TP=-1.5:LRA=9[au]")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{s:.3f}','-t',f'{L:.3f}','-i',a.film,'-filter_complex',fc,'-map','[v]','-map','[au]','-ar','48000','-c:v','libx264','-preset','ultrafast' if fast else 'medium','-crf','21','-maxrate','6M','-bufsize','12M','-c:a','aac','-b:a','160k','-movflags','+faststart',p+'.mp4'],check=True)
    J.append(dict(part=k+1,start=round(s,2),end=round(e,2),seconds=round(L,1),mb=round(os.path.getsize(p+'.mp4')/1e6,1),first=' '.join(x for _,x in ww[:6]),last=' '.join(x for _,x in ww[-6:])));print(J[-1],flush=True)
json.dump(J,open(a.out+'/parts.json','w'),indent=1)
