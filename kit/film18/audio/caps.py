import json,re
W=json.load(open('words.json'));SC=open('script.txt').read().split();assert len(SC)==len(W);W=[[t,s] for (t,_),s in zip(W,SC)]
FX={}
W=[[t,FX.get(w,w)] for t,w in W];KEY=set("does. morning! dad. out. you. chickens. carl. dennis. alive. trombone buddy, nothing. goodnight. voice. ran! empty! arm! moth. light. world. asleep. sorry. around. story. smiled! back. closed. fifty-nine. clock. yet! up. ten. hundreds! lamp himself. town. terrible. complained. whispered...".split())
ends=[W[i+1][0] if i+1<len(W) else 92.7 for i in range(len(W))]
from functools import lru_cache
P=[];cur=[]
for i,(t,w) in enumerate(W):
    if cur and t-cur[-1][0]>.95:P.append(cur);cur=[]
    cur.append((t,w,ends[i]))
    if w[-1] in '.,!?…':P.append(cur);cur=[]
C=[];WEAK={'a','the','my','our','her','of','in','on','at','to','was','she','i','and','from','with'}
for p in P:
    @lru_cache(None)
    def f(i):
        if i==len(p):return (0,())
        best=(1e9,())
        for j in range(i+1,min(len(p),i+4)+1):
            L=len(' '.join(w for _,w,_ in p[i:j]).rstrip('.,'))
            if L>17 and j>i+1:break
            c=1+(abs(L-11)/6)**2+(1.2 if j<len(p) and p[j-1][1].lower() in WEAK else 0)+(1.5 if L<4 else 0)
            r=f(j)
            if c+r[0]<best[0]:best=(c+r[0],((i,j),)+r[1])
        return best
    C+=[p[i:j] for i,j in f(0)[1]]
for k in range(len(C)-1):
    if [w for _,w,_ in C[k]]==['he','says','it'] and C[k+1][0][1]=='to':C[k]=list(C[k])+[C[k+1][0]];C[k+1]=list(C[k+1])[1:]
ts=lambda t:f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Lilita One,108,&H0037D9FF,&H0037D9FF,&H00140C1A,&H90000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
out=H
for k,c in enumerate(C):
    a=c[0][0]-.07 if k else 0;e=min(c[-1][2],c[-1][0]+.5+.02*len(c[-1][1]))
    if k+1<len(C):e=min(e,C[k+1][0][0]-.09)
    key=any(w.lower() in KEY for _,w,_ in c)
    txt=' '.join(w for _,w,_ in c).upper().rstrip('.,').replace('...','')
    y=1430
    s=118 if key else 100
    if len(txt)>13:s=min(s,104)
    out+=f"Dialogue: 0,{ts(max(0,a))},{ts(e)},C,,0,0,0,,{{\\pos(540,{y})\\fscx{int(s*.8)}\\fscy{int(s*.8)}\\t(0,70,\\fscx{int(s*1.07)}\\fscy{int(s*1.07)})\\t(70,140,\\fscx{s}\\fscy{s})}}{txt}\n"
open('caps.ass','w').write(out);print(len(C),[(' '.join(w for _,w,_ in c)) for c in C])
