# sound for the new look: real CC0 recordings, placed on the words, in a big-hall echo; music under the voice
import numpy as np,subprocess,json,glob,sys
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;D=809/30;N=int(SR*D);R=np.random.RandomState(4);L='/home/claude/dl/'
dec=lambda p,ch=1:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
v=np.pad(dec('/home/claude/l2.mp3'),(0,N))[:N];W=json.load(open('/home/claude/vg/words.json'))
def ph(p,a=0):
    q=p.split();n=lambda x:''.join(c for c in x.lower() if c.isalnum());return [W[i][0] for i in range(len(W)) if W[i][0]>=a and all(i+j<len(W) and n(W[i+j][1])==q[j] for j in range(len(q)))][0]
f=lambda x,lo=None,hi=None:sosfilt(butter(2,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
idx={p.split('/')[-1].rsplit('.',1)[0]:p for p in glob.glob(L+'x1/**/*.mp3',recursive=True)+glob.glob(L+'x2/**/*.wav',recursive=True)+glob.glob(L+'x3/**/*.wav',recursive=True)}
C={}
def s(name,rate=1.,dur=None,lo=None,hi=None):
    k=(name,rate,dur,lo,hi)
    if k in C:return C[k]
    x=dec(idx[name]);e=np.abs(x);on=np.argmax(e>e.max()*.06);x=x[max(0,on-int(.004*SR)):]
    if rate!=1:x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    if lo or hi:x=f(x,lo,hi)
    if dur:x=x[:int(dur*SR)].copy();k2=min(len(x),int(.08*SR));x[-k2:]*=np.linspace(1,0,k2)
    r=np.sort(np.abs(x))[-max(1,len(x)//50):].mean();C[k]=x/(r+1e-9)*.5;return C[k]
F=np.zeros((N,2));M=np.zeros((N,2));A=np.zeros((N,2))   # effects, music, room tone
def put(b,x,t,g=1,p=0):
    i=int(max(0,t)*SR);x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)
T=lambda d:np.arange(int(d*SR))/SR
def env(x,a,b):n=len(x);a=int(a*SR);b=int(b*SR);x=x.copy();x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**2;return x
hz=lambda n:440*2**((n-69)/12)
def pluck(n,d=1.2):t=T(d);h=hz(n);return sum(np.sin(2*np.pi*h*k*t*(1+.0004*k*k))*np.exp(-t*(3+k*1.8))/k for k in range(1,8))*np.minimum(1,t/.003)
def bow(n,d):
    t=T(d);h=hz(n);x=sum(sum(np.sin(2*np.pi*h*k*t*(1+dt)+.10*np.sin(2*np.pi*(5+dt*90)*t)*k+k*dt*900)/k for k in range(1,9)) for dt in(-.0016,0,.0019));return env(f(x/3,None,1700),.3*min(1,d),.45*min(1,d))
bell=lambda n,d=1.2:sum(g*np.sin(2*np.pi*hz(n)*k*T(d))*np.exp(-T(d)*q) for k,g,q in((1,1,3.4),(2.76,.35,7),(5.4,.15,13)))
sub=lambda a=46,d=1.0:np.sin(2*np.pi*np.cumsum(a+55*np.exp(-T(d)*20))/SR)*np.exp(-T(d)*5)
town,eight,quiet,otis,lib,turns,read,chair,sq,nine,itch,hold,run,but,fell,ten,every,huge,leans,win,and_,sis=[ph(*q) if isinstance(q,tuple) else ph(q) for q in('in this town','eight','so people','mr otis','the librarian','turns','youre just','then your','squeaks','nine','now your','you could hold','you could run','but there',('it just fell',),('10',19),'every light','something huge','leans','window','and its','little sister')]
# room tone: a hall at night, clock, far pages and chairs
t=T(D);A[:,0]+=f(R.randn(N),90,420)*.006;A[:,1]+=f(R.randn(N),90,420)*.006
for i,q in enumerate(np.arange(.25,every,.5)):put(A,s('clock_tick-3' if i%2 else 'clock_tick-4'),q,.045 if i%2 else .035,.55)
for q,n,p in((1.3,'page_turn-1',-.6),(2.4,'page_turn-3',.7),(4.0,'paper-2',-.4),(6.0,'page_turn-2',.5),(11.3,'page_turn-4',-.7),(1.9,'bookPlace2',.6)):put(A,s(n),q,.09,p)
# 0 the feather and his shaking breath
put(F,s('breath-2',.8),.05,.22);put(F,s('breath-1',1.1),.55,.3,.1);put(F,s('foley-fabric-slide'),.1,.14,-.2)
# crane through the hall, counter clack
put(F,s('005-whoosh-slow',.8,2.0),town-.1,.26,-.3);put(F,s('mechanical-ratchet-heavy',1,.35),eight-.18,.4,-.2);put(F,s('impactPlank_medium_001',.9),eight+.13,.75,-.2);put(F,s('mechanical-latch-heavy'),eight+.13,.5,-.2);put(F,s('creak3',.8),eight+.3,.18,-.2)
for k,p in enumerate((-.6,.5,-.2,.7)):put(F,s('cloth%d'%(k%4+1)),eight+.25+.04*k,.10,p)
# sneaking: socks on wood, one floorboard
for k in range(6):put(F,s('footstep_carpet_00%d'%(k%5),.9),quiet+.05+k*.27,.24,(-1)**k*.3)
put(F,s('creak2',.75),quiet+.95,.16,.4);put(F,s('impactSoft_medium_001',.7),quiet+.4,.1)
# Otis on pillows: soft squashy steps
for k in range(4):q=otis+.08+k*.52;put(F,s('impactSoft_heavy_00%d'%k,.72),q,.62,(-1)**k*.15);put(F,s('cloth%d'%(k%4+1),.8),q+.03,.3,(-1)**k*.15);put(F,s('move-bounce',.8,.3),q+.02,.07)
# the feather page turn
put(F,s('foley-paper-touch'),turns+.05,.2,.2);put(F,s('013-page-turn',.8),turns+.25,.6,.2);put(F,s('shimmer-short-soft'),turns+.5,.08,.2)
put(F,s('page_turn-3'),read+.35,.3,-.2)
# the squeak: a real chair creak, bent up, over wood drag
put(F,s('creak1',1.45),sq-.03,.8,-.1);put(F,s('creak3',1.9),sq+.05,.5,-.1);put(F,s('foley-wood-slide',1.1,.4),sq-.02,.45,-.1)
put(F,s('gasp-1'),sq+.45,.35,.5);put(F,s('002-whoosh-fast'),chair+.95,.35)
for k in range(7):put(F,s('cloth%d'%(k%4+1),1.1),sq+.52+.03*k,.14,R.rand()*1.6-.8)
put(F,s('mechanical-ratchet-heavy',1,.3),nine-.16,.4,-.3);put(F,s('impactPlank_medium_002',.8),nine+.12,.9,-.3);put(F,sub(50,.7),nine+.12,.4)
# itch: tickling shimmer, sniffs; holding it in: strain
put(F,s('shimmer-medium-sparkle',1.2,1.1),itch,.14);put(F,s('breath-2',1.3),itch+.35,.38);put(F,s('breath-2',1.5),itch+.62,.42);put(F,s('breath-1',1.5),itch+.9,.5)
put(F,s('slap-1',1.2),hold+.1,.28);x=T(.72);put(F,env(f(np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(300,720,len(x))*(1+.04*np.sin(2*np.pi*38*x)))/SR)),400,2400),.05,.03)*.3,hold+.12,.10)
put(F,s('001-whoosh-fast'),run-.02,.5)
for k in range(5):put(F,s('footstep_wood_00%d'%k,.95),run+.06+k*.115,.55,(-1)**k*.2)
# the shelf: groaning wood, rattling, trickling dust
put(F,s('creak2',.55),but+.2,.6,-.45);put(F,s('creak1',.5),but+1.0,.7,-.45)
for k in range(12):put(F,s('impactWood_light_00%d'%(k%5),.8+.3*R.rand()),but+.7+k*.105,.10+.02*k,-.5+.2*R.rand())
put(F,s('foley-paper-slide',.6),but+.6,.14,-.4);put(F,s('riser-1s-strong'),fell-.95,.3)
# the fall
put(F,s('010-swish',.7),fell-.1,.5,-.5);q0=fell+.32;put(F,s('cinematic-slam-big'),q0,.75,-.35);put(F,s('impactPlank_medium_000',.6),q0,1.0,-.4);put(F,s('wood_chop-1',.7,.9),q0+.03,.6,-.3);put(F,sub(40,1.0),q0,.7)
for k in range(13):n=['bookPlace1','bookPlace2','bookClose','dropLeather','bookPlace3'][k%5];put(F,s(n,.75+.35*R.rand()),fell+.08+k*.045,.5,-.6+R.rand()*.9)
put(F,s('appear-poof',.7),q0+.02,.4,-.3)
# the sneeze: breath in, blast, echo
put(F,s('gasp-2',1.05),ten-.34,.6);x=T(.55);bl=env(f(R.randn(len(x)),500,7000)*np.exp(-x*7),.003,.2);put(F,bl/np.abs(bl).max(),ten-.02,.5);h=T(.3);vo=f(sum(np.sin(2*np.pi*np.cumsum(np.interp(h,[0,.08,.3],[190,330,150]))*k/SR)/k for k in range(1,14)),500,2600)*np.exp(-h*9);put(F,vo/np.abs(vo).max(),ten-.03,.4)
put(F,s('boom-hit-strong'),ten,.75);put(F,s('034-explosion',1.1,.9,120),ten,.3);put(F,s('impactPlank_medium_002',.8),ten+.14,.5,-.3)
for k in range(9):put(F,s('paper-%d'%(k%5+1),.9+.3*R.rand()),ten+.15+k*.09,.26,R.rand()*1.6-.8)
put(F,s('creak3',.7),ten+.45,.2,.4)
# lights, back to front, then nothing
for k in range(4):q=every+.02+k*.24;put(F,s('switch_00%d'%(k+1),.7),q,.55,(-1)**k*.4);put(F,s('impactMetal_medium_000' if 'impactMetal_medium_000' in idx else 'metalClick',.55),q,.28,(-1)**k*.4)
put(F,s('128-power-down',.8),every+.9,.26);put(F,s('gasp-3',1,.9),every+1.1,.12,.5)
for q in np.arange(every+1.15,and_-.05,.78):put(F,s('heartbeat-1',.85),q,.5)
# the giant: wood and glass complain, wet blink
put(F,s('roar-2',.42,3.2,None,700),huge-.1,.55);put(F,s('bass-rumble-long',.8),huge,.5);put(F,s('creak2',.4),leans,.35,.2);put(F,sub(36,1.5),huge+1.05,.9);put(F,s('cinematic-drum-big',.8),huge+1.05,.4)
put(F,s('squish-1' if 'squish-1' in idx else 'slime-1',.7),huge+1.2,.45);put(F,s('squish-2' if 'squish-2' in idx else 'slime-2',.9),huge+1.97,.4);put(F,s('impactGlass_light_001',.5),huge+1.3,.10,.3)
put(F,s('reverse-whoosh-medium-strong'),and_-.75,.3);put(F,s('sting-bold-long' if 'sting-bold-long' in idx else 'boom-hit-medium',.75,2.0),sis+.35,.22);put(F,sub(34,1.6),sis+.42,.7)
# music: sneaky plucks and low strings, then dread
bt=.40;sn=[45,None,52,None,48,None,51,50,45,None,52,None,53,52,48,None];ml=[None,None,69,None,None,72,None,71,None,None,69,None,76,75,72,None];t0=town;i=0
while t0<sq-.1:
    a,b=sn[i%16],ml[i%16]
    if a:put(M,pluck(a),t0,.30,-.2);put(M,pluck(a-12,.8),t0,.14)
    if b:put(M,pluck(b,.8),t0,.13,.45)
    if i%8==0:put(M,bow(45,bt*8),t0,.07,-.5);put(M,bow([60,59,57,56][(i//8)%4],bt*8),t0,.05,.5)
    if i%4==2:put(M,s('footstep_wood_002',1.8),t0,.05,.3)
    t0+=bt;i+=1
put(M,bow(56,1.3),nine+.1,.11,-.3);put(M,bow(57,1.3),nine+.1,.11,.3)
for k,n in enumerate(range(57,71)):put(M,bow(n,.28),itch+k*.185,.045+.004*k,(-1)**k*.4)
for k in range(9):put(M,bow(45+(k%2),.24),but+.05+k*.22,.12+.008*k)
put(M,bow(33,and_-every+2.6),every+.3,.24);put(M,bow(39,3.4),huge,.13,.4);put(M,bow(45,2.4),win-.5,.09,-.4)
for k,n in enumerate((76,72,69,68,69)):put(M,bell(n,1.6),and_+.1+k*.42,.10,.3)
# hall echo
def hall(d=1.7,q=3.6):n=T(d);return np.stack([env(f(R.randn(len(n)),220,5200)*np.exp(-n*q),.012,.3) for _ in(0,1)],1)*.028
h=hall();rv=lambda b:np.stack([fftconvolve(b[:,c],h[:,c])[:N] for c in(0,1)],1)
F=F+.55*rv(F);M=M+.5*rv(M);A=A+.8*rv(A)
e=np.sqrt(np.maximum(fftconvolve(v**2,np.ones(2400)/2400,'same'),0));k=np.clip(e/.05,0,1);k=np.maximum(k,np.roll(k,-1500));k=fftconvolve(k,np.hanning(3600)/np.hanning(3600).sum(),'same')[:,None]
vv=v[:,None]*np.ones((1,2));vr=.10*rv(vv);g=lambda x:x/np.sqrt((x[np.abs(x).sum(1)>1e-4]**2).mean()+1e-12)
vr_=np.sqrt((v[e>.02]**2).mean())
FX=np.tanh(F*1.0)*vr_*3.0*(1-.52*k);MU=M/np.sqrt((M**2).mean())*vr_*.42*(1-.45*k);X=vv+vr+FX+MU+A*vr_*4*(1-.4*k)
q=slice(int((D-.25)*SR),N);X[q]*=np.linspace(1,0,N-q.start)[:,None]
X/=np.abs(X).max()/.9
import soundfile as sf;sf.write('/home/claude/film6/out/mix.wav',X,SR);sf.write('/home/claude/film6/out/fx.wav',np.clip(FX/ vr_*.1,-1,1),SR)
