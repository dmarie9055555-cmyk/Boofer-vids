import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=426/30;N=int(SR*D);R=np.random.RandomState(4)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/home/claude/e.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float);v=np.pad(v,(0,N))[:N]
W=json.load(open('/home/claude/ve/words.json'));wd=lambda w,a=0:[t for t,x in W if x.lower().strip('.,!').startswith(w) and t>=a][0]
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


def ping(n,d=1.4):x=T(d);h=hz(n);return (np.sin(2*np.pi*h*x)+.3*np.sin(2*np.pi*2.01*h*x))*np.exp(-x*4)
def thud(g=1,a=52):x=T(.9);return np.sin(2*np.pi*np.cumsum(a+60*np.exp(-x*22))/SR)*np.exp(-x*6)*g
for i in range(int(D/.5)):
    x=T(.03);put(B,f(R.randn(len(x)),3500 if i%2 else 2600,8000)*np.exp(-x*160),i*.5,.16,.3)
for i,n in enumerate([45,45,48,44,45,45,41,40]):put(M,pluck(n,1.5),1.0+i*1.0,.22);put(M,pluck(n+12,.8),1.5+i*1.0,.10,-.4)
put(M,bow(57,3.2),1.0,.05,.4);put(M,bow(56,3.6),4.0,.06,-.4)
c=wd('squeaks')-.25;x=T(.5);q=np.interp(x,[0,.15,.32,.5],[640,980,760,900])*(1+.05*np.sin(2*np.pi*34*x));put(B,env(f(np.sign(np.sin(2*np.pi*np.cumsum(q)/SR))*.5,500,3200),.02,.1),c,.20,-.4);put(B,ping(64),c+.12,.25)
c=wd('shoe')-.05;x=T(.22);q=np.interp(x,[0,.1,.22],[1500,2500,2100]);put(B,env(f(np.sin(2*np.pi*np.cumsum(q)/SR)+.3*R.randn(len(x)),900,5000),.005,.08),c,.22);put(B,ping(65),c+.1,.28)
for t in(wd('hold')-.2,wd('run')-.1):x=T(.35);put(B,env(f(R.randn(len(x)),900,5000)*np.linspace(0,1,len(x))**2,.1,.1),t-.25,.18)
r0=wd('run')
for i in range(5):put(B,thud(.5,70),r0+i*.12,.25,.5)
t0=wd('but');x=T(2.0);put(B,env(f(R.randn(len(x))*(1+np.sin(2*np.pi*11*x)),60,420),.8,.1),t0,.55)
t1=wd('fell')-.25
for i in range(9):put(B,thud(.8,60+i*6),t1+.05*i+R.rand()*.05,.45,(R.rand()-.5));x=T(.1);put(B,f(R.randn(len(x)),400,3000)*np.exp(-x*40),t1+.05*i,.3,(R.rand()-.5))
x=T(1.2);put(B,env(f(R.randn(len(x)),200,1800),.05,1.0),t1+.1,.25)
t2=11.0;x=T(.5);put(B,env(f(R.randn(len(x)),700,6500)*np.exp(-x*9),.004,.2),t2,.75);put(B,thud(1,48),t2,.8);put(B,ping(69,2),t2+.05,.35);put(M,bow(33,3.2),t2+.6,.5);put(M,bow(39,3.0),t2+.75,.32,.3)
for i in range(3):put(B,thud(1,38),12.0+i*.62,.55)
x=T(.7);put(B,env(f(R.randn(len(x))+np.sin(2*np.pi*70*x),60,700)*np.linspace(.2,1,len(x)),.1,.2),12.0,.4)
ir=R.randn(int(1.3*SR),2)*np.exp(-np.arange(int(1.3*SR))/SR*4.5)[:,None];wet=np.stack([fftconvolve(f((M+B*.5)[:,k],180,5000),ir[:,k])[:N] for k in(0,1)],1);wet*=.10/(np.abs(wet).max()+1e-9)*4*.35
pad=int(.16*SR);from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
e=np.convolve(np.abs(v),np.ones(4800)/4800,'same');act=uf(mf((e>.004).astype(np.float32),2*pad),int(.08*SR));duck=1-.55*act
mix=(M+B+wet)*duck[:,None]+v[:,None]*1.1;mix[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None];mix=np.tanh(mix*1.0)
import soundfile as sf;sf.write('/home/claude/film5/pw/e.wav',mix,SR)
cts=[(3.95,'8'),(wd('shoe')-.02,'9'),(11.07,'10')]
ts=lambda t:f'0:00:{t:05.2f}'
A=["[Script Info]","PlayResX: 1920","PlayResY: 1080","[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding","Style: N,Lilita One,110,&H00FFFFFF,&H0,&H002A1417,&H0,0,0,0,0,100,100,0,0,1,8,0,7,0,0,0,1","[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
ear=r"{\\an7\\pos(64,58)\\p1}m 22 96 b 6 80 0 62 0 42 b 0 14 20 0 42 0 b 66 0 82 16 82 40 b 82 62 62 66 60 84 b 58 104 38 112 22 96{\\p0}".replace('\\\\','\\')
for i,(t,n) in enumerate(cts):
    e_=cts[i+1][0] if i<2 else D
    A.append(f"Dialogue: 0,{ts(t)},{ts(e_)},N,,0,0,0,,{ear}");c_='&H5B7BFF&' if n=='10' else '&HFFFFFF&'
    A.append(f"Dialogue: 1,{ts(t)},{ts(e_)},N,,0,0,0,,{{\\an7\\pos(172,50)\\c{c_}\\t(0,90,\\fscx135\\fscy135)\\t(90,200,\\fscx100\\fscy100)}}{n}{{\\fs62}} / 10")
open('/home/claude/film5/pw/e.ass','w').write('\n'.join(A)+'\n')
