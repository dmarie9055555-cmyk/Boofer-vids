import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2250/30;N=int(SR*D);rs=np.random.RandomState(11)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/tmp/list.txt')]+[D]
# ---- new sounds for this story
def bsn(m,t,d,g=.07,p=-.15):   # bassoon: short, reedy, comic
    x=t_(d+.05);f=hz(m)*(1+.004*np.sin(2*np.pi*5*x)*np.minimum(1,x*3));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)*a for k,a in((1,.5),(2,1),(3,.8),(4,.45),(5,.3),(6,.16),(7,.1)));put(mus,fade(F(y,90,2400)*np.minimum(1,.55+.6*np.exp(-x*6)),.012,.05),t,g,p,.3)
def glock(m,t,g=.06,p=.2):
    x=t_(1.1);f=hz(m);y=np.sin(2*np.pi*f*x)*np.exp(-x*4.5)+.3*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*12);put(mus,fade(y,.001,.2),t,g,p,.5)
def slide(t,f0,f1,d=.35,g=.12,p=0):   # slide whistle
    x=t_(d);f=f0*(f1/f0)**((x/d)**.8);put(sfx,fade(np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*8*x)))/SR)+.12*F(ns(d),1500,6000),.02,.06),t,g,p,.25)
def rip(t,d=.5,g=.16):   # sticky tape
    x=t_(d);put(sfx,fade(F(ns(d),1200,8000)*(.55+.45*np.sign(np.sin(2*np.pi*(70+50*x/d)*x))),.01,.05),t,g,.1,.1)
def cloth(t,d=.35,g=.14,p=0):x=t_(d);put(sfx,fade(F(ns(d),500,4200)*slow(d,14,.2),.05,.15),t,g,p,.15)
def popp(t,g=.4,f=420):x=t_(.12);put(sfx,np.sin(2*np.pi*np.cumsum(f*(1+2.2*x/.12))/SR)*np.exp(-x*26),t,g,0,.25)
def tick(t,g=.1):click(t,g,3000)
def lidpop(t,g=.6):   # a heavy ceramic lid
    x=t_(1.1);y=sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in((210,1,5),(343,.7,6),(527,.5,8),(810,.3,11),(1230,.2,15)));put(sfx,fade(y+.7*F(ns(1.1),120,900)*np.exp(-x*9),.002,.3),t,g,0,.5)
def grind(t,d,g=.35):x=t_(d);put(sfx,fade(F(ns(d),60,700)*(.6+.4*np.sin(2*np.pi*13*x))*slow(d,9,.3),.1,.15),t,g,0,.4)
def lick(t,g=.14):x=t_(.12);put(sfx,fade(F(ns(.12),600,3500)*np.linspace(.2,1,len(x)),.02,.03),t,g,.2,.1)
def chatter(t,d,g=.10):
    a=t
    while a<t+d:click(a,g*rs.uniform(.6,1),1500+rs.rand()*700);a+=.055+rs.rand()*.02
def seq(L,t0,b,f,g,tr=0,end=1e9,**k):
    for m,b0,d in L:
        a=t0+b0*b
        if a<end-.05:f(m+tr,a,min(d*b,end-a),g,**k)
C_=lambda f:lambda m,t,d,g:f(m,t,g)
def oompah(t0,t1,b,roots,hi,g=1):
    i=0;t=t0
    while t<t1-.06:
        r=roots[(i//4)%len(roots)]
        if i%2==0:bsn(r+(7 if i%4==2 else 0),t,b*.42,.075*g)
        else:
            for h in hi[(i//4)%len(hi)]:pluck(h,t,.055*g,.25)
            hat(t,.022*g)
        i+=1;t+=b/2 if False else b

def ph(w,t0=0):
    n=lambda s:re.sub(r'[^a-z]','',s.lower());return [l[0] for l in W if l[0]>=t0-.01 and n(l[1])==n(w)][0]
import re
def ding(t,g=.5):
    for a,f in((0,784),(.42,622)):
        x=t_(1.6);y=sum(k*np.sin(2*np.pi*f*q*x)*np.exp(-x*d) for q,k,d in((1,1,2.6),(2.01,.35,4),(3.9,.18,7)));put(sfx,fade(y,.002,.3),t+a,g,.15,.35)
def bark(t,g=.16):x=t_(.16);put(sfx,fade(F(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,.05,.16],[330,520,260]))/SR))+.6*ns(.16),250,2600)*np.exp(-x*9),.005,.04),t,g,.3,.2)
def snore(t,g=.07,p=0):x=t_(.8);put(sfx,fade(F(ns(.8),90,700)*(.5+.5*np.sign(np.sin(2*np.pi*(26+8*x)*x)))*np.sin(np.pi*x/.8),.1,.2),t,g,p,.15)

D0=D
def S(n):return T[n]
# ================= ambience
bed(0,T[7],wind(70,500),.06,.0,.2);bed(T[7],T[18],wind(80,600),.05);crickets(T[22],T[25],.014);bed(T[18],T[43],wind(60,400),.024);crickets(T[29],T[34],.016);bed(T[43],T[48],wind(50,240),.035,.2,.3);crickets(T[48],D,.02)
# ================= she is here
taiko(0,1.1);boom(0,.8,30,1.2);brass(38,0,1.3,.14);brass(44,0,1.3,.12);brass(51,0,1.0,.08);scream(.05,.7,.05,620);sub(25,0,T[2],.24,.01,.2);riser(T[1]-.5,T[1]+.05,.14)
grind(T[1]+.05,1.1,.45);creak(T[1]+.05,1.0,.24,80,170);lidpop(T[1]+.05,.6);choir([43,50,55,62],T[1]+.1,T[2]+.2,.09,.3,.3);brass(31,T[1]+.05,1.2,.13)
LB=[(72,0,1.4),(69,1.5,1.4),(65,3,1.4),(67,4.5,.7),(69,5.25,.7),(70,6,2.6),(70,9,1.4),(67,10.5,1.4),(64,12,1.4),(65,13.5,2.8)]
[taiko(T[2]+i*.42,.6) for i in range(3)];seq(LB,T[2]+.05,.2,cello,.11,-12,end=T[4]);seq(LB,T[2]+.05,.2,C_(cel),.05,end=T[4]);pad([41,48,53,56],T[2],T[4],.07,900,.3,.2);[heart(T[3]+.05+i*.4,.45) for i in range(3)]
# ================= wake it
popp(T[4]+.05,.25,420);popp(T[4]+.6,.25,300);seq([(53,0,.6),(56,1,.6),(55,2,.6),(52,3,.6)],T[4]+.05,.26,bsn,.10)
FA=[(62,0,.9),(65,1,.9),(69,2,.9),(74,3,1.8),(72,5,.9),(74,6,.9),(77,7,2.6)]
popp(T[5]+.12,.3,360);seq(FA[:4],T[5]+.05,.17,brass,.09,end=T[6]);seq(FA[:4],T[5]+.05,.17,C_(glock),.05,12,end=T[6]);taiko(T[5]+.02,.8);laugh(T[5]+.3,4,600,.05,.3)
[step(T[6]+.05+i*.12,.22,120,1400) for i in range(5)];oompah(T[6],T[6]+1.0,.17,[38,38,43,45],[(62,65),(62,65),(62,67),(64,69)],.8);popp(T[6]+.66,.25,300)
tb=T[6]+1.14
for m_,g_ in((65,.20),(69,.17),(72,.15),(77,.12)):brass(m_,tb,.75,g_)
taiko(tb,.8);boom(tb,.4,40,.6)
sub(23,T[7],T[8]+.2,.2,.1,.05);snore(T[7]+.05,.14);seq([(41,0,1),(42,1,1),(43,2,1)],T[7]+.1,.3,bsn,.08);popp(T[7]+.60,.45,210);boing(T[7]+.62,.14);cluster(T[7]+.7,T[8],.012,79,.3,.05)
s_=T[8]+.20;roar(s_,1.6,.40,120);scream(s_,1.5,.18,300);scream(s_,1.5,.12,452);brass(44,s_,1.0,.12);brass(50,s_,1.0,.11);boom(s_,.9,34,1.2);taiko(s_,1.1)
def runm(t0,t1,b,g=1):
    k=0;t=t0
    while t<t1-.05:
        pulse(t,min(t1,t+b*2),[38,41,44,41] if (k//4)%2==0 else [37,40,43,40],b/2,.11*g,900)
        if k%2==0:taiko(t,.45*g)
        hat(t,.03);k+=1;t+=b*2
runm(T[9],T[13],.10);seq([(62,0,.8),(65,1,.8),(68,2,.8),(74,3,1.6),(73,5,.8),(70,6,.8),(67,7,.8),(64,8,1.6)],T[9]+.02,.15,brass,.08,end=T[10])
cloth(T[9]+.08,.8,.34);whoosh(T[9]+.05,.7,.4,150,2000,-.3);scream(T[9]+.2,.6,.05,620)
h=T[10]+.42;whoosh(T[10],.4,.4,120,1500,.3);stomp(h,1.5);boom(h,.9,30,1.4);debris(h,20,.9,.12);lidpop(h+.02,.6);[popp(h+.1+i*.07,.16,260+50*(i%4)) for i in range(8)];slide(h+.05,420,1500,.6,.11)
for i in range(3):
    t=T[11]+i*.45
    if t<T[12]-.1:stomp(t,1.2);boom(t,.8,28,1.0);lidpop(t+.06,.12)
scream(T[11]+.05,.8,.06,600);[step(T[11]+.05+i*.09,.13,200,1600) for i in range(10)]
h=T[12]+.38;whoosh(T[12],.4,.5,1200 if False else 90,1400,0);stomp(h,2.0);boom(h,1.3,26,1.6);debris(h,14,.8,.10);brass(38,h,.8,.14);brass(44,h,.8,.12);[lidpop(h+.08+i*.06,.14) for i in range(3)]
cloth(T[13]+.05,.7,.26);creak(T[13]+.1,.5,.10,120,190);groan(T[13]+.1,.7,50,40,.18);seq([(41,0,.8),(45,1,.8),(48,2,.8),(46,3,.8),(43,4,.8),(41,5,.8),(40,6,.8),(41,7,1.6)],T[13]+.05,.3,bsn,.10,end=T[15]);[tick(T[14]+.1+i*.3,.14) for i in range(4)];squeak(T[14]+.6,700,.05,.12)
seq([(69,0,1),(67,1,1),(65,2,2)],T[15]+.05,.24,cello,.10);groan(T[15]+.1,.8,58,50,.14);sub(23,T[15],T[18],.2,.2,.2)
whoosh(T[16],1.1,.45,90,1400,0);[taiko(T[16]+i*.2,.5+.08*i) for i in range(6)];pulse(T[16],T[17],[38,41,44,41],.10,.13,900);scream(T[16]+.05,.8,.06,600)
[heart(T[17]+.05+i*.42,.62) for i in range(4)];cluster(T[17],T[18]-.15,.013,78,.3,.1);riser(T[17]+.8,T[18]-.02,.12)
# ================= the blanket
seq(LB,T[18]+.05,.215,C_(cel),.13,end=T[20]);pad([53,57,60,65],T[18],T[20],.09,1500,.2,.3);cloth(T[18]+.1,1.3,.26);laugh(T[19]+.75,3,330,.06,0)
click(T[20]+.05,.2,1200);bsn(48,T[20]+.08,.2,.09);squeak(T[20]+.16,620,.05,.1);seq([(48,0,.6),(52,1,.6),(55,2,1)],T[21]+.05,.24,bsn,.09);[popp(T[21]+.2+i*.39,.18,180) for i in range(3)]
# ================= all our lives
seq([(50,0,1.6),(49,2,1.6),(48,4,1.6),(47,6,2)],T[22]+.05,.33,cello,.09);[squeak(T[22]+.1+i*.13,700+40*i,.03,.05) for i in range(4)];cloth(T[22]+.7,.4,.18);creak(T[23]+.05,.9,.18,100,180);growsnd(T[23]+.1,.8,50,80,.18);[heart(T[23]+.05+i*.45,.5) for i in range(3)]
seq(LB,T[24]+.05,.215,C_(cel),.12,end=T[26]);seq(LB,T[24]+.05,.215,cello,.05,-12,end=T[26]);pad([53,57,60,65],T[24],T[26],.09,1500,.4,.3);cloth(T[24]+.35,.8,.22);choir([53,60,65,69],T[25],T[26],.06,.5,.4)
# ================= tucking in the town
W3=[(77,0,.9),(81,1,.9),(84,2,.9),(82,3,1.8),(79,5,.9),(76,6,.9),(79,7,.9),(82,8,.9),(81,9,1.8),(77,11,.9),(79,12,.9),(82,13,.9),(86,14,.9),(84,15,1.8),(81,17,.9),(77,18,2)]
seq(W3,T[26]+.02,.215,clar,.07,end=T[30]);seq(W3,T[26]+.02,.215,C_(cel),.08,end=T[30]);t=T[26]+.02;i=0
while t<T[30]-.1:
    r=[41,48,41,46][(i//3)%4]
    if i%3==0:bsn(r,t,.2,.07)
    else:pluck(65,t,.05,.2);pluck(69,t,.05,-.2)
    i+=1;t+=.215
[cloth(T[26]+.12+i*.28,.24,.16) for i in range(4)];cloth(T[27]+.02,.4,.18);snore(T[28]+.05,.12);snore(T[28]+.1,.07,.4)
h=T[29]+.62;x=t_(.16);globals()['put'](sfx,fade(F(ns(.16),900,5000)*np.linspace(.3,1,len(x)),.02,.02),h-.02,.28,0,.2);popp(h+.12,.5,520);squeak(h+.2,900,.06,.12);[glock(84+k_*4,h+.2+k_*.07,.06) for k_ in range(4)]
# ================= the giant
popp(T[30]+.35,.35,240);cloth(T[30]+.3,.4,.16);slide(T[30]+.4,420,760,.6,.07);seq([(53,0,1),(52,1,1),(50,2,1.6)],T[30]+.05,.35,bsn,.08)
seq([(69,0,1.8),(67,2,.9),(65,3,1.8),(64,5,.9),(65,6,2.6),(62,9,3)],T[31]+.02,.24,cello,.11,-12,end=T[32]);pad([50,53,57,62],T[31],T[32],.08,1100,.3,.3);groan(T[31]+1.0,1.0,58,44,.16)
seq(LB,T[32]+.02,.235,C_(cel),.13,end=T[34]);seq(LB,T[32]+.02,.235,cello,.08,-12,end=T[34]);pad([53,57,60,65],T[32],T[34],.09,1500,.3,.4);snore(T[33]+.35,.12)
# ================= bare feet
wn=T[34];whoosh(wn+.05,1.2,.16,300,900,-.3);chatter(wn+.1,1.4,.07);sub(23,T[35],T[37],.2,.2,.2);[squeak(T[35]+.1+i*.15,800+(i%2)*60,.03,.1) for i in range(5)]
cluster(T[36],T[37],.013,78,.5,.1);[heart(T[36]+.05+i*.42,.6) for i in range(5)];taiko(T[36]+.75,.8);brass(44,T[36]+.75,.9,.09)
seq([(57,0,1),(56,1,1),(55,2,1),(54,3,1.4)],T[37]+.1,.32,bsn,.08);[tick(T[37]+.1+i*.25,.1) for i in range(5)]
seq([(65,0,.9),(69,1,.9),(72,2,.9),(77,3,1.6)],T[38]+.02,.19,brass,.05);seq([(77,0,.9),(81,1,.9),(84,2,.9),(89,3,2)],T[38]+.02,.19,C_(glock),.06);whoosh(T[38],.7,.2,200,1500,.3);popp(T[39]+.3,.35,360);seq(LB,T[39]+.05,.2,C_(cel),.13,end=T[41]);pad([53,57,60,65],T[38],T[41],.09,1700,.3,.2);cloth(T[40]+.1,.4,.2);boing(T[40]+.32,.08);laugh(T[40]+.45,4,600,.05,.3)
# ================= the lid goes back
seq(LB,T[41]+.05,.215,cello,.10,-12,end=T[42]);seq(LB,T[41]+.05,.215,C_(cel),.09,end=T[42]);pad([53,57,60,65],T[41],T[42],.09,1500,.2,.3);snore(T[41]+.4,.10)
c=T[42]+.95;grind(T[42]+.05,.9,.45);creak(T[42]+.05,.85,.2,170,80);lidpop(c,1.0);boom(c,1.0,28,1.6);stomp(c,.9)
sub(24,T[43],T[45],.14,.2,.2);[heart(T[43]+.08+i*.55,.4) for i in range(5)];cluster(T[44],T[45],.007,72,.6,.3)
# ================= pop
p0=ph('pop',61);popp(p0+.02,.75,520);glock(96,p0+.06,.12);glock(89,p0+.16,.07);lidpop(p0+.02,.16)
pad([53,57,60,65],T[46],T[48],.09,1900,.4,.2);choir([53,60,65,69],T[46],T[48],.07,.5,.3);seq(LB,T[46]+.05,.2,C_(cel),.12,end=T[47])
for i in range(3):popp(T[47]+.06+i*.22,.4,480+90*i);glock((84,89,93)[i],T[47]+.08+i*.22,.10)
for i in range(3,24):
    t=T[47]+.61+(i-3)*.032;popp(t,.10,500+(i*53)%400);glock(84+(i*5)%17,t,.035,rs.uniform(-.5,.5))
t=T[48]+.02;choir([41,53,60,65,69],t,T[49],.10,.15,.4);[glock(m,t+i*.09,.08) for i,m in enumerate((77,81,84,89,93,96))];seq([(65,0,2),(69,2,2),(72,4,3)],t,.2,cello,.10,end=T[49]);brass(53,t,1.2,.05)
# ================= next world
seq(FA,T[49]+.02,.19,brass,.07,end=T[50]);seq(FA,T[49]+.02,.19,C_(glock),.05,12,end=T[50]);oompah(T[49]+.02,T[50]-.05,.19,[38,38,43,45],[(62,65),(62,65),(62,67),(64,69)],.9)
o=ph('one',68)-.05;tw=ph('two',70)-.05
for t,a in((o,(77,81,84)),(tw,(74,77,82))):chime(t,a,.07,.07);stomp(t,.55);popp(t,.25,300)
seq([(74,0,.9),(77,1,.9),(76,2,.9),(73,3,.9),(74,4,.9),(77,5,.9),(81,6,1.6)],T[50]+.1,.28,C_(cel),.09,end=T[51]);chime(T[50]+.98,(86,),.05,.05);laugh(T[50]+1.15,4,480,.06,.3)
i=0;t=T[51]+.05
while t<D-.45:
    click(t,.13,2200+300*(i%3));step(t,.10,400,2600)
    if i%2==0:bsn([50,50,53,49][(i//2)%4],t,.12,.08)
    i+=1;t+=.175
t=T[52]+.1;i=0
while t<D-.4:
    tick(t,.15 if i%2==0 else .10);pulse(t,t+.25,[38,38],.125,.05+.0025*i,420+22*i)
    if i%4==0:taiko(t,.30)
    i+=1;t+=.25
riser(D-1.3,D-.25,.15);bell(D-.5,.20,98)
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]

V=F(V0,75);e=np.sqrt(np.convolve(V**2,np.ones(2400)/2400,'same'));V=V*np.minimum(1.6,(np.percentile(e,92)/(e+1e-3))**.3);V*=.125/np.sqrt((V[e>np.percentile(e,40)]**2).mean())
LV=json.load(open('lift.json')) if os.path.exists('lift.json') else []
for a,b0,db in LV:g=10**(db/20);V*=np.interp(np.arange(N)/SR,[a-.05,a,b0,b0+.05],[1,g,g,1])
V=np.tanh(V*1.05)/1.05
ev=np.sqrt(np.convolve(V**2,np.ones(4800)/4800,'same'));on=(ev>.02).astype(float);k=int(.30*SR);on=np.convolve(on,np.ones(k),'full')[:N]>0;on=np.roll(on.astype(float),-int(.17*SR));act=np.clip(F(on,hi=6,o=1),0,1)
DU=json.load(open('duck.json')) if os.path.exists('duck.json') else []
bg=.50*(mus*1.1+amb*1.1+wr*.8)*(1-.68*act)[:,None];fx=.60*sfx*(1-.58*act)[:,None]
for a,b0,k_ in DU:
    g=np.interp(np.arange(N)/SR,[a-.12,a,b0,b0+.12],[1,k_,k_,1])[:,None];bg*=g;fx*=g
bed_=bg+fx;pk=np.sqrt(np.convolve((bed_**2).mean(1),np.ones(2400)/2400,'same'));lim=np.minimum(1,(.085+.10*(1-act))/(pk+1e-6))**.75;bed_*=lim[:,None]
mix=bed_+V[:,None];a=int(.004*SR);mix[:a]*=np.linspace(0,1,a)[:,None];z=int(.25*SR);mix[-z:]*=np.linspace(1,0,z)[:,None]**1.2
r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voice',r(V),'bed',r(bed_))
sf.write('mix_raw.wav',np.tanh(mix*.95)/.95,SR,subtype='FLOAT')
subprocess.run('ffmpeg -y -v error -i mix_raw.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11" -ar 48000 mix2.wav && ffmpeg -y -v error -i mix2.wav -ac 1 -ar 16000 mixchk/v16.wav',shell=True,check=True)
