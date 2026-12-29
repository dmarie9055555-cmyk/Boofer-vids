# sound for the new look: real CC0 recordings, placed on the words, in a big-hall echo; music under the voice
import numpy as np,subprocess,json,glob,sys
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;D=9466/30;N=int(SR*D);R=np.random.RandomState(4);L='/home/claude/dl/'
dec=lambda p,ch=1:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
v=np.pad(dec('/home/claude/long/voice.mp3'),(0,N))[:N];W=json.load(open('/home/claude/long/vg/words2.json'))
def ph(p,a=0):
    q=["".join(c for c in w.lower() if c.isalnum()) for w in p.split()];n=lambda x:''.join(c for c in x.lower() if c.isalnum());return [W[i][0] for i in range(len(W)) if W[i][0]>=a and all(i+j<len(W) and n(W[i+j][1])==q[j] for j in range(len(q)))][0]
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
F=np.zeros((N,2),np.float32);M=np.zeros((N,2),np.float32);A=np.zeros((N,2),np.float32)   # effects, music, room tone
def put(b,x,t,g=1,p=0):
    if not np.isfinite(x).all() or abs(p)>1:
        import inspect;print('BAD',round(t,2),p,np.isfinite(x).all(),(inspect.stack()[1].code_context or [''])[0][:90]);x=np.nan_to_num(x);p=max(-1,min(1,p))
    i=int(max(0,t)*SR);x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2);b[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)
T=lambda d:np.arange(int(d*SR))/SR
from functools import lru_cache
def env(x,a,b):n=len(x);a=int(a*SR);b=int(b*SR);x=x.copy();x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**2;return x
hz=lambda n:440*2**((n-69)/12)
@lru_cache(None)
def pluck(n,d=1.2):t=T(d);h=hz(n);return sum(np.sin(2*np.pi*h*k*t*(1+.0004*k*k))*np.exp(-t*(3+k*1.8))/k for k in range(1,8))*np.minimum(1,t/.003)
@lru_cache(None)
def bow(n,d):
    t=T(d);h=hz(n);x=sum(sum(np.sin(2*np.pi*h*k*t*(1+dt)+.10*np.sin(2*np.pi*(5+dt*90)*t)*k+k*dt*900)/k for k in range(1,9)) for dt in(-.0016,0,.0019));return env(f(x/3,None,1700),.3*min(1,d),.45*min(1,d))
@lru_cache(None)
def bell(n,d=1.2):return sum(g*np.sin(2*np.pi*hz(n)*k*T(d))*np.exp(-T(d)*q) for k,g,q in((1,1,3.4),(2.76,.35,7),(5.4,.15,13)))
sub=lambda a=46,d=1.0:np.sin(2*np.pi*np.cumsum(a+55*np.exp(-T(d)*20))/SR)*np.exp(-T(d)*5)
town,eight,quiet,otis,lib,turns,read,chair,sq,nine,itch,hold,run,but,fell,ten,every,huge,leans,win,and_,sis=[ph(*q) if isinstance(q,tuple) else ph(q) for q in('in this town','eight','so people','mister otis','the librarian','turns','youre just','then your','squeaks','nine','now your','you could hold','you could run','but there',('it just fell',),('ten',19),'every light','something huge','leans','window','and its','little sister')]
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
# ================= long film: effects =================
P0=[ph('little sister')]
def at_(q,dt=0,adv=True):
    t=ph(q,P0[0]-.01)
    if adv:P0[0]=t
    return t+dt
def fx(n,t,g=1,p=0,**k):put(F,s(n,**k),t,g,p)
def steps(t0,t1,dt=.29,n='footstep_concrete_00',g=.3,r=1.,p=0):
    k=0
    while t0<t1:fx(n+str(k%5),t0,g*(.85+.3*R.rand()),p+(-1)**k*.15,rate=r*(.95+.1*R.rand()));t0+=dt;k+=1
MOT=[72,76,79,81,79,76,74,76];MD=[1,1,1,1.5,.5,1,1,1]     # the shoe tune
def shoe(t0,t1,g=.12,bt=.21,tr=0):
    i=0
    while t0<t1:
        put(F,bell(MOT[i%8]+12+tr,.7),t0,g,.25*(-1)**i);put(F,pluck(MOT[i%8]+tr,.4),t0,g*.5,0);t0+=bt*MD[i%8];i+=1
def cue(q):return at_(q)
def cr(t0,t1,g=.05):
    while t0<t1:put(A,s('crickets-%d'%(1+int(R.rand()*4))),t0,g,R.rand()*1.4-.7);t0+=2.2
a=cue('because she never');fx('foley-wood-touch',a+.2,.2);
b=cue('she always takes');fx('011-reverse-whoosh',b-.5,.4);fx('boom-hit-medium',b+.45,.8);fx('007-whoosh-slow',b+1.1,.6);fx('gasp-3',b+.6,.5,.3)
c=cue('so you grab');fx('002-whoosh-fast',c-.05,.5);steps(c+.1,c+3.5,.17,'footstep_wood_00',.42);steps(c+.18,c+3.5,.15,'footstep_wood_00',.25,1.3)
d_=cue('out the door');fx('doorOpen_2',d_-.05,.7);fx('doorClose_3',d_+.35,.5);steps(d_+.1,d_+1.7,.17,'footstep_concrete_00',.4);shoe(d_+.1,d_+1.6,.05)
e=cue('behind you');fx('bass-rumble-long',e+.3,.6);fx('006-whoosh-slow',e+.5,.4)
g=cue("she's following");[fx('mechanical-switch-heavy',g+.1+k*.13,.3,(-1)**k*.5,rate=.7) for k in range(9)];fx('ground_slam-2',g+.35,.6);fx('ground_slam-3',g+1.1,.8);steps(g,g+1.9,.17,'footstep_concrete_00',.35)
h_=cue('people here call');cr(h_,h_+40,.045);fx('bass-rumble-long',h_,.4);fx('ground_slam-1',h_+1.2,.4)
i_=cue('just an eye');fx('squish-1',i_+.1,.4);fx('shimmer-short-soft',i_+.3,.15);j_=cue('or a hand');fx('creak2',j_+.1,.6,-.5);[fx('impactWood_medium_00%d'%k,j_+.15+k*.08,.4,-.5) for k in range(4)]
k_=cue('or one time an ear');fx('move-spring',k_+.2,.25,.5,rate=.7);fx('creak1',k_+.3,.4,.5,rate=.6)
l_=cue('she comes out');fx('179-gong',l_+.1,.12);fx('owl-1',l_+.5,.3,.5);m_=cue('at sunrise she');fx('rooster-1',m_+.5,.12,.6);fx('bass-rumble-medium',m_+.6,.4);n_=cue('and whoever');fx('faller-1s-soft',n_+.6,.3);fx('gasp-1',n_+.3,.35)
o_=cue('so this whole');[fx('footstep_carpet_00%d'%(k%5),o_+.1+k*.18,.22,(-1)**k*.5) for k in range(12)]
p_=cue("the dogs don't");fx('dog-3',p_+.1,.05);q_=cue('they raise');fx('049-pop',q_,.35);fx('pop-small-in',q_+.13,.3)
r_=cue('the ice cream');fx('fridge-1',r_,.14);[put(F,bell(n,1.2),r_+.3+k*.55,.05,-.3) for k,n in enumerate((76,72,69,64,67))]
s_=cue('at weddings');t_=cue('they all just');fx('bell-3',s_+.1,.12);[fx('cloth%d'%(1+k%4),t_+k*.09,.16,(-1)**k*.5) for k in range(6)]
u_=cue('and tonight your');v_=cue('the kind that');shoe(v_+.15,v_+1.5,.17);w_=cue('every step');shoe(w_,w_+2.6,.13,.17);steps(w_,w_+2.6,.17,'footstep_concrete_00',.38)
x_=cue('and no they');[fx('foley-fabric-slide',x_+k*.35,.3) for k in range(4)];shoe(x_,x_+1.2,.05);y_=cue('your mom');[fx('foley-fabric-touch',y_+.2+k*.22,.4) for k in range(3)];fx('ding-2',y_+.9,.12)
z_=cue('so you wrap');[fx('cloth%d'%(1+k%4),z_+.1+k*.2,.4) for k in range(7)];shoe(z_,z_+1.4,.04);a1=cue('you stuff');[fx('leaves-%d'%(1+k%5),a1+k*.22,.4,(-1)**k*.3) for k in range(5)];shoe(a1,a1+1.3,.06)
b1=cue('you try sitting');fx('squish-3',b1+.3,.4);c1=cue('they sing louder');shoe(c1-.05,c1+1.1,.26,.15,5);fx('trumpet-1',c1,.10)
d1=cue('so you carry');steps(d1,d1+1.3,.2,'footstep_concrete_00',.4)
e1=cue('first you try');fx('props-shop-bell',e1,.35);put(A,s('campfire-1'),e1,.08,-.4);f1=cue('the baker sleeps');fx('snore-1',f1+.3,.3,-.2);fx('snore-2',f1+1.6,.25,-.2);[fx('cloth2',f1+2.3+k*.35,.35,rate=.8) for k in range(3)]
g1=cue('he takes one look');shoe(g1+.3,g1+1.5,.08);h1=cue('and points');fx('whoosh-fast-medium',h1-.02,.5);fx('drum-2',h1+.25,.4)
i1=cue('then you try the bank');steps(i1,i1+1.2,.2,'footstep_concrete_00',.4);j1=cue('there are nine');fx('creak2',j1+.1,.4,rate=.6);fx('impactMetal_heavy_001',j1+1.05,1.0,rate=.55);fx('boom-hit-medium',j1+1.05,.7);fx('mechanical-lock-heavy',j1+1.3,.6)
k1=cue("it's perfect");l1=cue('you finally');fx('breath-1',l1+.45,.6,rate=.8);m1=cue('then one of them');fx('squish-5',m1+.5,.15);n1=cue('and laughs')
def giggle(t,n,b,g,p=0):
    for k in range(n):
        q=T(.12);x=f(sum(np.sin(2*np.pi*np.cumsum(b*(1+.25*np.sin(np.pi*q/.12)-.03*k))*m/SR)/m for m in range(1,10)),300,4200)*np.sin(np.pi*q/.12)**1.5;put(F,x/np.abs(x).max(),t+k*.155,g*(1-.04*k),p)
giggle(n1,6,520,.35);o1=cue('so your sister');giggle(o1+.1,9,390,.32,.2);p1=cue('you laugh too');giggle(p1-.1,8,250,.30,-.2);giggle(p1,8,540,.2,.5);giggle(p1+.05,8,480,.18,-.6)
q1=cue('then the vault door');fx('impactMetal_heavy_003',q1+.15,.9,rate=.45);fx('creak1',q1+.9,.8,rate=.4);r1=cue('and it opens');fx('creak2',r1,.9,rate=.4);fx('mechanical-lock-heavy',r1+.1,.6,rate=.7);fx('bass-sub-drop-long',r1+.4,.7)
s1=cue('fingers');fx('cinematic-slam-massive',s1-.05,.7);fx('scream-1',s1+.25,.12,.2);[fx('impactMetal_medium_00%d'%k,s1+.2+k*.12,.35) for k in range(4)]
t1=cue('you hold on');[fx('foley-fabric-slide',t1+k*.3,.5,rate=.8) for k in range(10)];fx('riser-4s-strong',t1,.35)
u1=cue('but nobody has');slip=cue('and then the street')-1.9
fx('whoosh-slow-hard',slip+.0,.9);fx('gasp-2',slip+.1,.6);fx('impactMetal_heavy_000',slip+1.1,.5,rate=.5);fx('foley-plastic-touch',slip+.55,.6);put(A,s('wind-1'),slip+1.4,.10);put(A,s('wind-2'),slip+4,.08)
v1=cue('all she left');shoe(v1+.2,v1+4.2,.07,.42);w1=cue('across town');
for k in range(3):put(F,bell(45,3.5),w1+k*.62,.35);put(F,bell(57,3),w1+k*.62,.12)
x1=cue('zero');fx('data-countup-short',x1-.4,.1);[fx('impactPlank_medium_001',x1-.05+k*.05,.3) for k in range(4)];fx('mechanical-latch-heavy',x1+.12,.7);y1=cue("that's ten brand");shoe(y1,y1+2.5,.03,.42)
z1=cue('you knock');[fx('158-knock',z1+k*.0,.8) for k in range(1)];fx('boom-hit-soft',z1-.02,.4);a2=cue("he's furious");fx('doorOpen_1',a2-.12,.7);fx('sting-bold-short',a2+.25,.12)
b2=cue('but he does');fx('foley-wood-slide',b2+.1,.6);fx('slide-whistle' if 'slide-whistle' in idx else '091-slide-whistle',b2+.05,.12);c2=cue('sound two');fx('008-swish',c2+.2,.4,rate=.6);fx('impactWood_heavy_001',c2+.6,1.0);[fx('impactWood_medium_00%d'%k,c2+.72+k*.09,.6-.1*k) for k in range(4)];fx('boom-hit-medium',c2+.6,.5)
d2=cue('nobody talks');fx('cricket' if 'cricket' in idx else 'crickets-1',d2+.1,.2);e2=cue('then you follow');cr(e2,e2+34,.05);steps(e2,e2+5,.3,'footstep_concrete_00',.25);fx('ground_slam-4',e2+3.6,.25);f2=cue('past the last house');steps(f2,f2+7,.36,'footstep_grass_00',.3);fx('owl-2',f2+1.4,.25,-.5);put(A,s('wind-3'),f2+2,.09)
g2=cue('and there she is');fx('grass' if 'grass' in idx else 'leaves-2',g2-.1,.3);h2=cue('all of her');fx('bass-808-long',h2,.9);fx('cinematic-drum-massive',h2,.7);fx('shimmer-long-soft',h2+.2,.14);
i2=cue('and your sister waves');shoe(i2+.3,i2+2,.045,.3);j2=cue('so you take');fx('footstep_grass_001',j2+.8,.4);k2=cue('snaps');fx('twig_snap-1',k2-.03,1.2);fx('twig_snap-2',k2,.9);fx('boom-hit-medium',k2,.45)
l2=cue("but the hush doesn't");fx('ground_slam-3',l2+.1,.5);fx('whoosh-medium-hard',l2,.5);m2=cue('the hush covers')
def sob(t,n,g=.2,b=150):
    for k in range(n):
        q=T(.5);x=f(sum(np.sin(2*np.pi*np.cumsum(b*(1.25-.35*q/.5+.03*np.sin(2*np.pi*7*q)))*m/SR)/m**1.2 for m in range(1,9)),120,1500)*np.sin(np.pi*q/.5)**1.2;put(F,x/np.abs(x).max(),t+k*.95,g*(1-.05*k),.0);fx('breath-2',t+k*.95+.52,g*.7,rate=.7)
sob(m2+1.6,5,.26);n2=cue('it hurts');sob(n2+.2,2,.2);[fx('drip-%d'%(1+k%4),m2+2+k*.7,.25,(-1)**k*.3) for k in range(9)]
o2=cue('a squeaky chair');fx('creak1',o2,1.0,rate=1.5);p2=cue('thunderstorm');fx('cinematic-thunder-massive',p2-.25,.9);fx('thunder-1',p2+.1,.5);q2=cue('and a sneeze');fx('gasp-2',q2-.02,.5);fx('033-explosion',q2+.45,.8);fx('boom-hit-strong',q2+.45,1.0);fx('whoosh-slow-hard',q2+.4,.7)
r2=cue('she tried living');put(A,s('ocean_wave-1'),r2,.12);[fx('seagull-%d'%k,r2+.2*k+.3,.12,.5) for k in(1,2)];s2=cue('but the ocean');fx('ocean_wave-2',s2,.7);fx('splash-1',s2+.4,.5);t2=cue('the mountains');fx('wind-1',t2,.8);fx('wind-4',t2+.2,.7);fx('wolf_howl-1',t2+.4,.12);u2=cue('so she came');cr(u2,u2+3,.07);fx('ground_slam-1',u2+1,.25)
v2=cue('and then we got');bt=.2
for k in range(9):
    fx('drum-1',v2+k*bt*2,.7);fx('drum-3',v2+bt+k*bt*2,.4)
    if k%2==0:fx('tambourine-1',v2+k*bt*2,.35);fx('clang-1',v2+k*bt*2,.12)
for k,n in enumerate((60,60,64,67,64,60,67,72,67)):
    q=T(.22);put(F,env(f(np.sign(np.sin(2*np.pi*hz(n)*q))+.5*np.sign(np.sin(2*np.pi*hz(n)*1.007*q)),200,2600),.01,.05),v2+k*bt,.10,.2)
w2=cue('and you know why');put(A,s('wind-2'),w2,.07);sob(w2+.2,2,.1);x2=cue("it's a house");[put(A,s('clock_tick-%d'%(3+k%2)),x2+k*.5,.10,.4) for k in range(5)]
y2=cue('and then you touch');fx('foley-plastic-touch',y2+.55,.6);z2=cue('oh');P0[0]+=.3;fx('shimmer-medium-sparkle',z2,.35);fx('037-ding',z2,.35);a3=cue('oh');fx('move-spring',a3,.3);fx('shimmer-medium-bright',a3,.25)
b3=cue('you run all');steps(b3,b3+1.7,.16,'footstep_grass_00',.5);c3=cue("you can't yell");d3=cue('so you draw');fx('foley-paper-slide',d3,.5);e3=cue('two circles');fx('writing-marker-draw',e3+.1,.6);fx('writing-marker-draw',e3+.75,.6);f3=cue('the baker thinks');fx('pop-medium-in',f3+.3,.5);fx('eat-1',f3+.7,.25)
g3=cue('but mister otis');h3=cue('he looks at');i3=cue('and he takes');fx('move-bounce',i3+.2,.35);fx('cloth1',i3+.2,.6);fx('shimmer-short-bright',i3+.5,.3)
j3=cue('and then the whole');steps(j3,j3+3,.09,'footstep_concrete_00',.25);k3=cue('every pillow')
for k in range(24):fx(['impactSoft_medium_00%d'%(k%5),'cloth%d'%(1+k%4),'008-swish'][k%3],k3+k*.23,.42,R.rand()*1.4-.7,rate=.8+.4*R.rand())
l3=cue('every blanket');fx('whoosh-medium-soft',l3,.5);m3=cue('everything they');fx('transform-grow',m3,.25)
n3=cue('they pull the');fx('gate-1',n3+.3,.5);fx('creak2',n3+.3,.6,rate=.5);fx('impactMetal_heavy_002',n3+1.6,.8,rate=.6);o3=cue("but you can't build");fx('metalClick',o3+1.1,.4)
for q,g_ in(('sound four',1),('sound five',.6),('sound six',1),('sound seven',.6),('sound eight',1)):
    t0_=cue(q)+.11;fx('hammer-1',t0_,1.3*g_);fx('clang-2',t0_,.5*g_,rate=.8);fx('boom-hit-medium',t0_,.6*g_)
    if g_<1:sob(t0_+.25,1,.3)
p3=cue('and up on the hill');sob(p3+.2,4,.24);q3=cue('two sounds left');r3=cue('so the whole');[fx('footstep_grass_00%d'%(k%5),r3+k*.11,.22,R.rand()*1.6-.8) for k in range(36)];fx('creak1',r3+.6,.35,rate=.6);fx('creak3',r3+1.9,.3,rate=.6)
s3=cue('mister otis trips');fx('091-slide-whistle',s3+.05,.12);fx('impactSoft_heavy_001',s3+.55,1.2);fx('ground_slam-5',s3+.55,.7);fx('dropLeather',s3+.6,.7);t3=cue('sound nine');fx('drum-5',t3+.05,.5);fx('gasp-1',t3+.15,.4)
u3=cue('and the hush stands');fx('bass-rumble-long',u3,1.0);fx('creak2',u3+.3,.5,rate=.35);fx('ground_slam-2',u3+1.6,.8);fx('ground_slam-4',u3+2.4,.8);v3=cue('and her hand');fx('faller-2s-strong',v3-.2,.35);fx('whoosh-slow-hard',v3+.6,.9);fx('boom-hit-strong',v3+1.4,.7)
w3=cue("but you don't run");[fx('heartbeat-1',w3-.1+k*.8,.7) for k in range(9)];put(A,s('wind-2'),w3,.09);x3=cue('you take off');fx('foley-plastic-slide',x3+.35,.5);y3=cue('she leans');fx('creak1',y3+.2,.25,rate=.4);fx('006-whoosh-slow',y3+.1,.35);z3=cue('and she touches');fx('tone-ding-low',z3+.62,.35);fx('shimmer-long-soft',z3+.65,.25)
a4=cue('and then she bows');fx('007-whoosh-slow',a4+.2,.35);b4=cue('so everybody lifts');fx('crowd-1',b4,.25);fx('whoosh-medium-medium',b4+.2,.5);c4=cue('one side');fx('impactSoft_heavy_002',c4+.3,1.0);d4=cue('now the other');fx('impactSoft_heavy_003',d4+.35,1.0);e4=cue('it gets stuck');[fx('foley-fabric-slide',e4+.1+k*.3,.6,rate=.7) for k in range(3)];fx('088-boing',e4+.5,.25);f4=cue('so your sister climbs');shoe(f4+.1,f4+2.1,.07,.21);fx('049-pop',f4+1.55,.9);fx('impactSoft_heavy_000',f4+1.6,.9)
g4=cue('and the hush goes');fx('reverse-whoosh-long-soft',g4-.6,.3);h4=cue("it's quiet");i4=cue('and she smiles');put(A,s('bird-1'),h4+1.6,.05,.5)
j4=cue('the sun comes');[put(A,s('bird-%d'%(1+k%5)),j4+k*.9,.13,R.rand()*1.4-.7) for k in range(9)];k4=cue('instead she opens');fx('crowd-1',k4+.6,.4);steps(k4+.7,k4+2.7,.1,'footstep_grass_00',.35)
l4=cue('your sister runs');steps(l4,l4+1.5,.15,'footstep_grass_00',.4);shoe(l4,l4+2.4,.09,.18);m4=cue('you both fall');fx('impactSoft_heavy_004',m4+.05,1.1);giggle(m4+.4,7,390,.25,.2);n4=cue('and her shoes');shoe(n4,n4+1.3,.17,.17);o4=cue('and nobody');[fx('mechanical-ratchet-light',o4+k*.07,.3) for k in range(17)]
p4=cue('the baker claps');[fx('clap-%d'%(1+k%3),p4+.05+k*.24,.6) for k in range(5)];fx('applause-1',p4,.22);q4=cue('the baybees');[giggle(q4+k*.05,6,480+k*40,.15,(k-1.5)*.4) for k in range(4)];r4=cue('the dogs bark');[fx('dog-%d'%(1+k%5),r4+k*.21,.45,(k%3-1)*.5) for k in range(9)]
s4=cue('and the hush dances');[fx('ground_slam-%d'%(1+k%5),s4+k*.5,.55) for k in range(5)];fx('celebration-popper',s4+.1,.4);fx('crowd-1',s4+.2,.35);t4=cue('badly');fx('car_crash-1',t4+.33,.8);fx('explosionCrunch_002',t4+.33,.8);fx('cinematic-slam-massive',t4+.33,.8);[fx('impactMining_00%d'%k,t4+.6+k*.14,.5-.07*k) for k in range(5)];u4=cue("we don't have");[fx('paper-%d'%(1+k%5),u4+k*.2,.2,(-1)**k*.5) for k in range(8)];fx('impactTin_medium_001',u4+1.0,.4)
v4=cue('the board is');x4=cue('nine million');[fx('data-tick',v4+k*.09,.12) for k in range(int((x4-v4)/.09))];fx('mechanical-latch-heavy',x4+.05,.7);fx('037-ding',x4+.12,.3)
y4=cue('so tonight');fx('page_turn-2',y4+.6,.4);put(A,s('crowd-1'),y4,.06);put(A,s('crowd-1'),y4+3,.05);z4=cue('and a little bit');fx('shimmer-short-soft',z4+.5,.12);a5=cue('your nose itches');fx('breath-2',a5+.35,.5,rate=1.3);fx('breath-2',a5+.7,.5,rate=1.5);b5=cue('sneeze')
fx('gasp-2',b5-.45,.6);x=T(.55);bl=env(f(R.randn(len(x)),500,7000)*np.exp(-x*7),.003,.2);put(F,bl/np.abs(bl).max(),b5+.03,.6);hh=T(.3);vo=f(sum(np.sin(2*np.pi*np.cumsum(np.interp(hh,[0,.08,.3],[190,330,150]))*k/SR)/k for k in range(1,14)),500,2600)*np.exp(-hh*9);put(F,vo/np.abs(vo).max(),b5+.03,.5);fx('boom-hit-strong',b5+.05,.7);[fx('paper-%d'%(1+k%5),b5+.2+k*.1,.25,R.rand()*1.6-.8) for k in range(8)]
c5=cue('every head');[fx('cloth%d'%(1+k%4),c5+.03*k,.2,R.rand()*1.6-.8) for k in range(7)];d5=cue('something huge');fx('bass-rumble-medium',d5+.1,.5);[fx('heartbeat-1',c5+k*.78,.5) for k in range(6)];e5=cue('bless you');fx('shimmer-medium-soft',e5+.6,.2)
# a deep, gentle voice under the narrator's last two words: the same line, two octaves of body lower
sg=v[int((e5-.05)*SR):int((e5+1.0)*SR)].copy();lo=np.interp(np.arange(0,len(sg)-1,.82),np.arange(len(sg)),sg)
# ================= music =================
def drum(t,g=.5):q=T(.35);put(M,np.sin(2*np.pi*np.cumsum(48+90*np.exp(-q*32))/SR)*np.exp(-q*11),t,g)
def hat(t,g=.1):q=T(.06);put(M,f(R.randn(len(q)),6000)*np.exp(-q*70),t,g,.3)
def snare(t,g=.2):q=T(.18);put(M,f(R.randn(len(q)),900,7000)*np.exp(-q*24),t,g,-.1)
@lru_cache(None)
def brass(n,d):q=T(d);h=hz(n);x=sum(np.sin(2*np.pi*h*k*q*(1+dt))/k**1.15 for dt in(-.002,.002) for k in range(1,12));return env(f(x/3,None,2400),.03,.08*1)
def chords(t0,t1,seq,bar,g=.09,lowg=.12,hi=0):
    i=0
    while t0<t1-.05:
        c=seq[i%len(seq)];d=min(bar,t1-t0)+.25;put(M,bow(c[0]-12,round(d,2)),t0,lowg);[put(M,bow(n+hi,round(d,2)),t0,g,(k-1)*.45) for k,n in enumerate(c)];t0+=bar;i+=1
def pizz(t0,t1,bt,bass,mel,g=.28,gm=.13):
    i=0
    while t0<t1-.05:
        a_,b_=bass[i%len(bass)],mel[i%len(mel)]
        if a_:put(M,pluck(a_),t0,g,-.2);put(M,pluck(a_-12,.8),t0,g*.45)
        if b_:put(M,pluck(b_,.8),t0,gm,.45)
        t0+=bt;i+=1
def tune(t0,bt,notes,durs,ins,g,p=.1,tr=0):
    for n,d in zip(notes,durs):
        if n:put(M,ins(n+tr,round(max(.25,d*bt*1.15),2)),t0,g,p)
        t0+=d*bt
    return t0
SN=[45,None,52,None,48,None,51,50,45,None,52,None,53,52,48,None];SM=[None,None,69,None,None,72,None,71,None,None,69,None,76,75,72,None]
pizz(town,sq-.1,.40,SN,SM,.30)
put(M,bow(56,1.3),nine+.1,.11,-.3);put(M,bow(57,1.3),nine+.1,.11,.3)
for k,n in enumerate(range(57,71)):put(M,bow(n,.28),itch+k*.185,.045+.004*k,(-1)**k*.4)
for k in range(9):put(M,bow(45+(k%2),.24),but+.05+k*.22,.12+.008*k)
put(M,bow(33,4.5),every+.3,.24);put(M,bow(39,3.4),huge,.13,.4)
chords(a,c-.1,[(45,48,51)],2.4,.07,.14)
def chase(t0,t1,root=45,g=.16):
    k=0
    while t0<t1:put(M,bow(root+[0,0,3,0,7,0,6,5][k%8],.16),t0,g,-.2);put(M,bow(root+12+[0,0,3,0,7,0,6,5][k%8],.16),t0,g*.5,.4);(k%4==0) and drum(t0,.5);(k%4==2) and snare(t0,.14);t0+=.155;k+=1
chase(c,e-.05);chords(e,g-.05,[(38,44,50)],3,.08,.2);chase(g,h_-.1,46)
chords(h_,o_-.1,[(45,52,60),(41,48,57),(38,45,53),(40,47,56)],2.6,.06,.13)
for k,n in enumerate((69,None,72,71,None,68,69,None,64,None,72,71,68,69)):
    if n:put(M,bell(n,1.8),h_+.3+k*.9,.07,.3)
pizz(o_,u_-.1,.30,[48,None,55,None,53,None,50,55]*2,[64,67,None,72,None,69,67,None,65,69,None,74,71,None,67,None],.28,.16)
chords(u_,v_,[(48,55,64)],2,.05,.08);chase(w_,x_-.05,48,.10);pizz(x_,d1,.25,[48,None,55,None,50,None,55,None],[None,72,None,76,None,74,None,71],.26,.13);chase(d1,e1-.1,45,.1)
pizz(e1,h1,.36,[45,None,52,None,48,None,51,None],[None,69,None,72,None,71,None,68],.26,.12);chase(i1,j1-.6,45,.1);chords(k1,n1-.2,[(48,55,64),(53,57,65)],2.2,.06,.08)
for k,n in enumerate((79,76,72,76)):put(M,bell(n,1.6),k1+.2+k*.7,.06)
chords(q1-.0,s1-.05,[(38,44,51)],4,.10,.25);chase(s1,slip,41,.17)
chords(slip+1.2,w1-.2,[(45,48,52),(41,45,48),(38,45,50),(40,44,52)],3.2,.05,.09);chords(w1,z1-.4,[(45,52,57),(41,48,57),(43,50,59)],2.4,.07,.12)
pizz(z1+.1,c2,.33,[45,None,52,None,48,None,51,50],[None,69,None,72,None,71,None,None],.28,.12)
chords(e2,g2-.05,[(38,45,53),(37,44,52),(36,43,51),(34,41,50)],2.9,.06,.15);chords(h2,h2+3.4,[(33,45,52,57,60)],3.4,.12,.3)
for k,n in enumerate((69,72,76,75)):put(M,brass(n-24,.9),h2+k*.42,.16)
pizz(cue('and sitting') if False else i2-3.9,k2-1.4,.4,[48,None,52,None,50,None,55,None],[None,67,None,72,None,71,None,None],.18,.10)
chords(l2,l2+2.2,[(37,43,49)],2.2,.08,.2)
SAD=[(45,52,60),(41,48,57),(48,55,64),(43,50,59)];chords(m2,o2-.2,SAD,2.5,.07,.12);tune(m2+.6,.55,[72,71,69,64,None,69,71,72,76,74,72,71],[1,1,2,2,1,1,1,1,2,1,1,3],bow,.085,.2)
chords(r2,s2-.05,[(48,55,64)],2,.06,.09);chase(s2,t2+1.3,45,.09);chords(u2,v2-.05,[(48,55,64),(53,60,69)],1.8,.06,.09)
chords(w2,z2-.4,SAD,2.5,.07,.12);tune(w2+.6,.6,[72,71,69,64,None,69,71,72,76,74,72,71,69,67,69],[1,1,2,2,1,1,1,1,2,1,1,2,1,1,4],bow,.085,.2)
def band(t0,t1,bpm,seq,g=1.,mel=True,dr=True,tr=0,br=False):
    bt=60/bpm;i=0;t=t0
    while t<t1-.05:
        c=seq[(i//4)%len(seq)]
        put(M,pluck(c[0]-12+tr if i%2==0 else c[1]-12+tr,.6),t,.34*g,-.15)
        for h in(0,.5):put(M,pluck(c[(i*2+int(h*2))%3]+12+tr,.4),t+h*bt,.13*g,.35)
        if i%4==0:[put(M,bow(n+tr,round(bt*4+.1,2)),t,.045*g,(k-1)*.5) for k,n in enumerate(c)]
        if dr:
            drum(t,.42*g) if i%2==0 else snare(t,.17*g);hat(t+bt/2,.09*g);hat(t,.05*g)
        t+=bt;i+=1
    if mel:
        t=t0;k=0
        while t<t1-.2:
            n=MOT[k%8]+(0 if (k//8)%2==0 else [0,0,3,2,0,-4,-2,-4][k%8])
            put(M,bell(n+tr,.9),t,.12*g,.25)
            if br:put(M,brass(n-12+tr,round(MD[k%8]*bt*.95,2)),t,.075*g,-.2)
            t+=MD[k%8]*bt;k+=1
MAJ=[(48,55,64),(45,52,60),(41,48,57),(43,50,59)]
band(a3,n3-.05,132,MAJ,.75);band(n3,o3-.05,132,MAJ[2:],.6,False)
for q in np.arange(o3+.2,p3,.5):put(M,s('clock_tick-3'),q,.12)
chords(p3,q3-.05,SAD,2.5,.07,.12);chords(q3,s3-.3,[(43,50,59),(45,52,60),(47,53,62),(48,55,64)],2.2,.07,.12)
for k,q in enumerate(np.arange(q3,s3-.3,.55)):drum(q,.3);hat(q+.27,.05)
chords(u3,w3-.1,[(36,43,48,54),(35,42,47,53)],2.6,.11,.3);[put(M,brass(n,1.2),u3+k*.7,.13) for k,n in enumerate((36,39,42,43,47,48))]
chords(w3,z3+.6,[(57,64,72),(53,60,69),(55,62,71)],3.6,.045,.03);tune(x3+.4,.62,MOT,MD,lambda n,d:bell(n,1.6),.10,.2)
chords(z3+.62,b4-.05,[(48,55,64,72),(53,60,69,72)],2.3,.075,.12);tune(a4,.42,MOT,MD,lambda n,d:bow(n,d),.07)
band(b4,g4-.25,126,[MAJ[2],MAJ[3],MAJ[0],MAJ[3]],.8,True,True)
put(M,bow(72,3.0),g4,.05);put(M,bow(79,3.0),g4+.3,.04,.4)      # one held note, then nothing at all
tune(i4+.05,.36,MOT,MD,lambda n,d:bell(n,1.6),.11,.2);chords(i4,j4,[(48,55,64)],2.2,.05,.07)
band(j4,l4-.05,120,MAJ,.8,True,False);band(l4,s4-.05,132,MAJ,1.0);band(s4,t4+.3,132,MAJ,1.35,True,True,0,True)
pizz(v4,a5-.1,.36,[48,None,55,None,53,None,50,55],[None,72,None,76,None,74,None,71],.24,.12)
for k,n in enumerate(range(60,70)):put(M,bow(n,.3),a5+k*.17,.05+.004*k,(-1)**k*.4)
put(M,bow(36,4),c5,.18);put(M,bow(42,3),d5,.10,.4)
tune(e5+.62,.30,[72,76,79,84],[1,1,1,4],lambda n,d:bell(n,2.2),.17,.2);[put(M,bow(n,2.6),e5+.62,.08,(k-1)*.4) for k,n in enumerate((48,55,64,72))]
# hall echo
def hall(d=1.7,q=3.6):n=T(d);return np.stack([env(f(R.randn(len(n)),220,5200)*np.exp(-n*q),.012,.3) for _ in(0,1)],1)*.028
h=hall().astype(np.float32);v=v.astype(np.float32);rv=lambda b:np.stack([fftconvolve(b[:,c],h[:,c])[:N] for c in(0,1)],1)
F=F+.55*rv(F);M=M+.5*rv(M);A=A+.8*rv(A)
e=np.sqrt(np.maximum(fftconvolve(v**2,np.ones(2400)/2400,'same'),0));k=np.clip(e/.05,0,1);k=np.maximum(k,np.roll(k,-1500));k=fftconvolve(k,np.hanning(3600)/np.hanning(3600).sum(),'same')[:,None]
vv=v[:,None]*np.ones((1,2));vr=.10*rv(vv);g=lambda x:x/np.sqrt((x[np.abs(x).sum(1)>1e-4]**2).mean()+1e-12)
vr_=np.sqrt((v[e>.02]**2).mean())
FX=np.tanh(F*1.0)*vr_*3.0*(1-.50*k);MU=M/np.sqrt((M**2).mean())*vr_*.42*(1-.45*k);X=vv+vr+FX+MU+A*vr_*4*(1-.4*k)
q=slice(int((D-.25)*SR),N);X[q]*=np.linspace(1,0,N-q.start)[:,None]

print('finite',[bool(np.isfinite(q).all()) for q in(F,M,A,vv,vr,FX,MU,X)]);X=np.nan_to_num(X);X/=np.abs(X).max()/.9
import soundfile as sf;sf.write('/home/claude/long/out/mix.wav',X,SR);0
