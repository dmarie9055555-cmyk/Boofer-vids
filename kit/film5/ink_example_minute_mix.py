import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=1641/30;N=int(SR*D);R=np.random.RandomState(4)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/l.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float);v=np.pad(v,(0,N))[:N]
W=json.load(open('/home/claude/vf/words.json'));wd=lambda w,a=0:[t for t,x in W if x.lower().strip('.,!').startswith(w) and t>=a][0]
f=lambda x,lo=None,hi=None:sosfilt(butter(2,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
B=np.zeros((N,2));M=np.zeros((N,2))
def put(b,x,t,g=1,p=0):
    i=int(t*SR);x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)
T=lambda d:np.arange(int(d*SR))/SR
def env(x,a,b):
    n=len(x);a=int(a*SR);b=int(b*SR);x=x.copy();x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**2;return x
hz=lambda n:440*2**((n-69)/12)
def pluck(n,d=1.6):t=T(d);h=hz(n);return sum(np.sin(2*np.pi*h*k*t*(1+.0004*k*k))*np.exp(-t*(2.4+k*1.7))/k for k in range(1,7))*np.minimum(1,t/.003)
def bow(n,d):t=T(d);h=hz(n);x=sum(np.sin(2*np.pi*h*k*t+.12*np.sin(2*np.pi*5*t)*k)/k for k in range(1,9));return env(f(x,None,1500),.35*min(1,d),.5*min(1,d))



def ph(p,a=0):
    q=p.split();n=lambda x:''.join(c for c in x.lower() if c.isalnum())
    return [W[i][0] for i in range(len(W)) if W[i][0]>=a and all(i+j<len(W) and n(W[i+j][1])==q[j] for j in range(len(q)))][0]
def ping(n,d=1.4):x=T(d);h=hz(n);return (np.sin(2*np.pi*h*x)+.3*np.sin(2*np.pi*2.01*h*x))*np.exp(-x*4)
def thud(a=52,d=.9):x=T(d);return np.sin(2*np.pi*np.cumsum(a+60*np.exp(-x*22))/SR)*np.exp(-x*6)
def nz(d,lo,hi,q):x=T(d);return f(R.randn(len(x)),lo,hi)*np.exp(-x*q)
def woosh(d=.4,hi=5000):x=T(d);return env(f(R.randn(len(x)),700,hi)*np.sin(np.pi*x/d)**2,.05,.1)
def bellm(n,d=.9):x=T(d);h=hz(n);return sum(g*np.sin(2*np.pi*h*k*x)*np.exp(-x*q) for k,g,q in((1,1,4),(2.76,.4,8),(5.4,.2,14)))
t10=ph('10',20);dark=ph('every light');eye=ph('something huge');nev=ph('she never');alw=ph('she always');sisr=ph('and your little');grab=ph('you grab');street=ph('into the');slap=ph('your sneakers');kick=ph('so you kick');b1=ph('one block');home=ph('almost home');sing=ph('start to')-.0;roof=ph('and every');end_=ph('you have until')
# sneaky tune: plucks on tiptoe, up to the sneeze
bt=.42;sn=[45,None,52,None,48,None,51,50, 45,None,52,None,53,52,48,None];mel=[None,None,69,None,None,72,None,71,None,None,69,None,None,68,None,None]
i=0;t=1.0
while t<ph('but there')-.1:
    a,b=sn[i%16],mel[i%16]
    if a:put(M,pluck(a,.9),t,.30)
    if b:put(M,pluck(b,.7),t,.15,.4)
    if i%4==2:put(B,nz(.04,4000,9000,90),t,.12,-.4)
    if i%8==0 and i:put(M,pluck(45-12,1.2),t,.16)
    t+=bt;i+=1
for q in np.arange(ph('and the babies'),ph('tonight')-.3,.42):put(M,bellm(np.random.RandomState(int(q*10)).choice([81,84,88,86]),.8),q,.05,.3)
put(M,bow(57,4),1.0,.03,.4)
put(B,thud(44,1.2),ph('in the vault')+.72,.8);put(B,nz(.5,150,1800,8),ph('in the vault')+.72,.35)
c=ph('squeaks')-.1;x=T(.5);q=np.interp(x,[0,.15,.32,.5],[640,980,760,900])*(1+.05*np.sin(2*np.pi*34*x));put(B,env(f(np.sign(np.sin(2*np.pi*np.cumsum(q)/SR))*.5,500,3200),.02,.1),c,.22,-.3);put(B,ping(64),c+.12,.22)
c=ph('shoe');x=T(.22);q=np.interp(x,[0,.1,.22],[1500,2500,2100]);put(B,env(f(np.sin(2*np.pi*np.cumsum(q)/SR)+.3*R.randn(len(x)),900,5000),.005,.08),c,.24);put(B,ping(65),c+.1,.26)
for p in('you could hold','you could run'):put(B,woosh(),ph(p),.25)
for k in range(5):put(B,thud(70,.4),ph('you could run')+.25+k*.12,.2,.5)
t0=ph('but there');x=T(2.2);put(B,env(f(R.randn(len(x))*(1+np.sin(2*np.pi*11*x)),60,420),.8,.1),t0,.55)
t1=ph('fell')-.25
for k in range(9):put(B,thud(60+k*6),t1+.05*k,.42,R.rand()-.5);put(B,nz(.1,400,3000,40),t1+.05*k,.3,R.rand()-.5)
x=T(.5);put(B,env(f(R.randn(len(x)),700,6500)*np.exp(-x*9),.004,.2),t10-.08,.8);put(B,thud(48),t10-.08,.8);put(B,ping(69,2),t10,.32)
for k,d in((0,.25),(1,.33),(2,.47)):put(B,nz(.08,1500,7000,60),dark+d-.1,.4,k-1)
x=T(1.6);q=np.interp(x,[0,1.6],[220,55]);put(B,env(np.sin(2*np.pi*np.cumsum(q)/SR),.01,.6),dark+.35,.35)
for t in np.arange(dark+.9,grab-.2,.95):put(B,thud(46,.35),t,.42);put(B,thud(42,.35),t+.22,.30)
put(M,bow(33,nev-dark+1.2),dark+.4,.34);put(M,bow(34,3.2),eye,.24,.4);x=T(1.4);put(B,env(f(R.randn(len(x)),50,380)*np.linspace(.3,1,len(x)),.4,.3),eye,.45);put(B,thud(38,1.4),eye+.55,.8)
put(M,bow(45,4.6),nev,.10,-.4);put(M,bow(51,4.4),nev+.2,.08,.4);put(B,woosh(.8,2500),alw-.45,.6);put(B,thud(40,1.1),alw+.05,.85);put(B,woosh(.7,3500),alw+.6,.45)
for k,n in enumerate([69,72,76,72]):put(M,bellm(n,1.4),sisr+k*.55,.08,.2)
# chase
t=grab;k=0;ch=[45,45,48,45,50,45,48,51]
while t<kick-.02:
    put(B,thud(58,.3),t,.62)
    if k%2:put(B,nz(.12,1200,6000,30),t,.24)
    put(B,nz(.03,5000,10000,120),t+.105,.12);put(M,pluck(ch[k%8]-12,.5),t,.32);put(M,pluck(ch[k%8],.3),t+.105,.16);put(M,bow(57+(k//4)%3,.24),t,.05);t+=.21;k+=1
for t in np.arange(slap,kick,.18):put(B,nz(.09,300,3500,45),t,.42)
put(B,woosh(),kick+.2,.35);put(B,woosh(),kick+.55,.3);put(B,thud(90,.2),kick+1.0,.3)
for k in range(9):put(M,pluck([57,60,64,60,56,59,64,59,57][k],.6),b1+k*.27,.16)
# the singing shoes: our own little tune, slightly wrong
s0=sing-.02;tn=[76,79,81,79,76,72,74,76,79,83,81,79,84]
for k,n in enumerate(tn):
    x=T(.24);h=hz(n);sq=np.sign(np.sin(2*np.pi*h*x))*.4+np.sign(np.sin(2*np.pi*h*1.008*x))*.3;put(B,env(f(sq,600,5200),.004,.08),s0+k*.17,(.34 if k*.17+s0<roof-.3 else .05 if k*.17+s0<roof+.35 else .16),.2)
x=T(.9);put(B,env(f(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,.9],[1600,500]))/SR),400,3000),.01,.3),roof+.45,.18)
for k in range(12):put(B,nz(.1,900,6000,50),roof+.13+k*.19,.30,(-.6,.6)[k%2])
put(M,bow(33,end_-roof+4),roof,.42);put(M,bow(39,end_-roof+3.6),roof+.5,.26,.4);put(M,bow(45,4),end_,.16,-.4)
for t in(roof+.9,roof+1.8,end_+.05,end_+.95,ph('teach')-.1,ph('teach')+.8):put(B,thud(34,1.4),t,.8)
x=T(1.5);put(B,env(f(R.randn(len(x))+1.5*np.sin(2*np.pi*48*x),40,500)*np.linspace(.1,1,len(x))**2,.2,.1),D-1.7,.7)
ir=R.randn(int(1.3*SR),2)*np.exp(-np.arange(int(1.3*SR))/SR*4.5)[:,None];wet=np.stack([fftconvolve(f((M+B*.5)[:,k],180,5000),ir[:,k])[:N] for k in(0,1)],1);wet*=.10/(np.abs(wet).max()+1e-9)*4*.35
pad=int(.16*SR);from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same');act=uf(mf((e>.004).astype(np.float32),2*pad),int(.08*SR));duck=1-.62*act
i0,i1=int((roof-.08)*SR),int((roof+.32)*SR);w_=np.interp(np.arange(i1-i0),[0,2400,i1-i0-4800,i1-i0],[0,1,1,0]);v=v.copy();v[i0:i1]*=1+1.3*w_;duck[i0:i1]*=1-.8*w_
mix=(M+B+wet)*duck[:,None]*.95+v[:,None]*1.15;mix[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None];mix=np.tanh(mix)
import soundfile as sf;sf.write('pw/f.wav',mix,SR)
cts=[(ph('10'),'0'),(ph('thats it')+0.0,''),(ph('somebody')+.35,'8'),(ph('shoe')-.02,'9'),(t10-.05,'10'),(nev,'')]
ts=lambda t:f'0:00:{t:05.2f}'
A=["[Script Info]","PlayResX: 1920","PlayResY: 1080","[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding","Style: N,Lilita One,110,&H00FFFFFF,&H0,&H002A1417,&H0,0,0,0,0,100,100,0,0,1,8,0,7,0,0,0,1","[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
BS=chr(92)
for i,(t,n) in enumerate(cts):
    if not n:continue
    e_=cts[i+1][0];X=440
    A.append(f"Dialogue: 0,{ts(t)},{ts(e_)},N,,0,0,0,,{{{BS}an7{BS}pos({X},58){BS}p1}}m 22 96 b 6 80 0 62 0 42 b 0 14 20 0 42 0 b 66 0 82 16 82 40 b 82 62 62 66 60 84 b 58 104 38 112 22 96{{{BS}p0}}")
    A.append(f"Dialogue: 1,{ts(t)},{ts(e_)},N,,0,0,0,,{{{BS}an7{BS}pos({X+108},50){BS}c{'&H5B7BFF&' if n=='10' else '&HFFFFFF&'}{BS}t(0,90,{BS}fscx135{BS}fscy135){BS}t(90,200,{BS}fscx100{BS}fscy100)}}{n}{{{BS}fs62}} / 10")
open('pw/f.ass','w').write('\n'.join(A)+'\n')
