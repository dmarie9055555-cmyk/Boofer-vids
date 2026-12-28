import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2298/30;N=int(SR*D);rs=np.random.RandomState(53)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w13/list0.txt')]+[D]
# ---- new sounds for this story: a tango for a staring contest (accordion, plucked bass, strings, wood block)
def acc(m,t,d,g=.05,p=.15,bend=0):   # accordion: two detuned reeds, a little bellows shake
    x=t_(d+.05);f=hz(m)*2**(-bend*np.exp(-x*16)/12);y=0
    for q,dt in((1,.997),(1,1.004),(.35,.5)):ph=2*np.pi*np.cumsum(f*dt*np.ones(len(x)))/SR;y=y+q*sum(np.sin(ph*k)/k**1.05*(1 if k%2 else .7) for k in range(1,12))
    put(mus,fade(F(y,180,4600)*(1-.12*(.5+.5*np.sin(2*np.pi*6*x))),.018,.05),t,g*.55,p,.3)
def block(t,g=.06,f=1150):x=t_(.09);put(mus,np.sin(2*np.pi*f*x)*np.exp(-x*70)+.5*np.sin(2*np.pi*f*1.52*x)*np.exp(-x*90),t,g,-.2,.15)
def tango(t0,t1,b,R,Ch,g=1,full=0):   # b = one beat; bass 1 . . 2& 3 4, chords stab, wood block
    t=t0;i=0
    while t<t1-b*.4:
        r=R[i%len(R)];c=Ch[i%len(Ch)]
        for o,mm,dd in((0,r,.8),(1.5,r+7,.4),(2,r,.7),(3,r+7,.6)):
            if t+o*b<t1-.06:bass(mm,t+o*b,b*dd,.14*g);pluck(mm+12,t+o*b,.045*g,-.1)
        for o in(.5,1,2.5,3.5):
            if t+o*b<t1-.06:[acc(h,t+o*b,b*.22,.020*g,-.25) for h in c]
        for o in(1,2.5,3):
            if t+o*b<t1-.06:block(t+o*b,.035*g)
        if full:
            for o in(0,2):
                if t+o*b<t1-.06:drum(t+o*b,.35*g);snare(t+(o+1)*b,.05*g) if t+(o+1)*b<t1-.06 else 0
        i+=1;t+=4*b
AM=(57,60,64);DM=(57,62,65);E7=(56,62,64);CM=(55,60,64);GG=(55,59,62);FF=(57,60,65)
def snoreG(t,g=.5,wh=1):   # giant snore: a saw in, a whistle out (cycle 1.61 s)
    x=t_(.72);y=F(ns(.72),60,900)*(.5+.5*np.sign(np.sin(2*np.pi*(27-6*x)*x)))+.7*np.sin(2*np.pi*np.cumsum(np.interp(x,[0,.72],[46,64]))/SR)*(.6+.4*np.sin(2*np.pi*24*x));put(sfx,fade(y*np.interp(x,[0,.45,.72],[.3,1,.2]),.08,.12),t,g,0,.4)
    x=t_(.62);f=np.interp(x,[0,.2,.62],[980,860,520]);y=np.sin(2*np.pi*np.cumsum(f*(1+.03*np.sin(2*np.pi*17*x)))/SR)+.5*F(ns(.62),500,1600);put(sfx,fade(y,.06,.25),t+.78,g*.16*wh,.1,.4)
def plink(t,g=.2,m=96):cel(m,t,g*.5);tri(t,g*.3);popp(t,g*.6,900)
def hand(t,g=1):whoosh(t-.02,.40,.5*g,160,1700,.85);stomp(t+.02,.9*g);boom(t,.5*g,40,.8)
def sproing(t,g=.12):boing(t,g);slide(t,300,900,.18,g*.5)
def lid(t,d,g=.2):   # heavy wooden shutter rolling up
    [click(t+i*d/9,g*.5,900+90*i) for i in range(9)];creak(t,d,g*.8,140,420);slide(t,240,760,d,g*.35)
def yelp(t,f=520,g=.16,d=.28,p=0):
    x=t_(d);fr=f*np.interp(x,[0,.05,d],[.8,1.5,.75]);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k for k in range(1,10));put(sfx,fade(F(y,350,3200),.01,.10),t,g,p,.25)
SN=[42.9+i/.62 for i in range(12)]   # same clock as snr() in shots.mjs

# ================= rooms
bed(0,T[8],wind(120,1000),.030);birds(T[8],T[14],.018,1.3);bed(T[8],T[14],wind(180,1200),.016);bed(T[14],T[18],wind(140,900),.026);crickets(T[16]-.0,T[17],.02);crickets(T[19],T[21],.028);bed(T[21],T[28],wind(130,900),.026);crickets(T[24],T[36],.022);crickets(T[38],T[45],.016);bed(T[28],T[45],wind(90,700),.024);birds(T[45],D,.018,1.3);bed(T[45],D,wind(160,1100),.018)
# ================= hook: a tense tango stab
brass(33,0,.5,.16);brass(39,0,.5,.13);acc(69,0,.5,.07);acc(75,0,.5,.06);taiko(0,.9);[block(.0+i*.17,.05+.01*i) for i in range(8)];[heart(.1+i*.34,.4) for i in range(4)];[squeak(.15+i*.3,1500,.03,.12) for i in range(3)];sub(24,0,T[1],.24,.01,.1)
plink(1.16,.24,84)
k=T[1]+.30;hand(k,1.1);yelp(k+.05,430,.13,.4);brass(28,k,.6,.17);brass(34,k,.6,.14);clank(k+.4,.12)
# ================= every night
b=.30;t0=T[2]+.04
k=T[2];stomp(k+.18,1.2);stomp(k+.24,.8);debris(k+.2,14,.8,.12);riser(k+.1,k+1.2,.12);boom(k+1.25,.9,30,1.4)
tango(t0,T[6]-.05,b,[33,29,28],[AM,FF,E7],1.0)
seq([(69,0,1.4),(71,1.5,.45),(72,2,.9),(76,3,.9),(75,4,1.4),(76,5.5,.45),(72,6,.9),(69,7,.9),(68,8,1.4),(71,9.5,.45),(74,10,.9),(71,11,.9)],t0,b,acc,.06,end=T[6]-.08)
k=T[3];whoosh(k+.05,.4,.35,200,1400,.9);[step(k+.85+i*.06,.10,150,1500,(-1)**i*.6) for i in range(9)];yelp(k+.8,640,.06,.25)
k=T[4];pad([33,45,51],k,T[5],.07,500,.1,.1);boom(k,.7,28,1.2);growsnd(k+.1,.22,42,66,1.0);k=T[5];[tick(k+.05+i*.24,.08) for i in range(4)];[squeak(k+.2+i*.35,1700,.02,.1) for i in range(2)]
k=T[6];flap(k+.05,.14);flap(k+.25,.14);flap(k+.45,.12);[knock(k+.72+i*.483/2,.30) for i in range(4)];[pluck(m,k+.05+i*.30,.08,.2) for i,m in enumerate((57,60,63,64,68))]
k=T[7]+.24;whoosh(k-.05,.35,.4,200,1600,.9);stomp(k,.8);brass(33,k,.55,.15);brass(39,k,.55,.13);acc(75,k,.5,.06);popp(k+.02,.3,300)
# ================= practice: a quick cheeky tango
b=.215;t0=T[8]+.02;tango(t0,T[14]-.12,b,[45,45,40,45,41,43,40,45,38,40],[AM,AM,E7,AM,FF,GG,E7,AM,DM,E7],1.05,1)
MEL=[(76,0,.9),(76,1,.45),(77,1.5,.45),(76,2,.9),(72,3,.9),(74,4,.9),(74,5,.45),(76,5.5,.45),(74,6,.9),(69,7,.9),(71,8,1.4),(72,9.5,.45),(74,10,.9),(68,11,.9),(69,12,1.8),(76,14,.45),(79,14.5,.45),(81,15,.9),(81,16,.9),(79,17,.45),(77,17.5,.45),(76,18,.9),(77,19,.9),(79,20,.9),(77,21,.45),(76,21.5,.45),(74,22,.9),(71,23,.9),(72,24,.9),(71,25,.45),(69,25.5,.45),(68,26,.9),(71,27,.9),(69,28,1.8),(72,30,.45),(76,30.5,.45),(81,31,.9),(77,32,1.4),(76,33.5,.45),(74,34,.9),(69,35,.9),(68,36,.9),(71,37,.9),(76,38,1.6)]
seq(MEL,t0,b,acc,.062,end=T[14]-.12);seq([(m-12,a,d) for m,a,d in MEL if a>=16],t0,b,cello,.05,end=T[14]-.12)
[squeak(T[8]+.2+i*.3,1100+150*i,.025,.12) for i in range(3)]
k=T[9]+1.12;knock(k,.7);clank(k+.01,.30);[cloth(k+.1+i*.1,.2,.09) for i in range(3)];[cel(m,k+.1+i*.09,.03) for i,m in enumerate((88,91,86))];[step(T[9]+.1+i*.28,.10) for i in range(4)];[click(T[9]+.05+i*.1,.05,1500) for i in range(2)]
k=T[10];bleat(k+.25,.4,.07,780);poof(k+1.02,.35);yelp(k+1.04,760,.10,.25);boing(k+1.05,.10)
for a in(.55,1.25):k=T[11]+a;click(k,.5,2600);whoosh(k-.02,.12,.22,1500,7000,.2);tri(k+.02,.05)
k=T[12]+.92;brass(33,k,.6,.11);brass(40,k,.6,.09);whoosh(k-.12,.25,.3,400,3000,.7);glowhum(k+.05,.8,.05,220);tri(k+.08,.06)
k=w('sorry',21)-.35;bellow(T[13]+.35,.10);bellow(k+.45,.07);bell(k+.1,.05,1600);bell(k+.3,.035,1600);sproing(k,.05)
# ================= grandma's nights
b=.27;t0=T[14]+.04;tango(t0,T[16]-.1,b,[33,28,33],[AM,E7,AM],1.15,1);seq([(81,0,1.4),(80,1.5,.45),(81,2,.9),(76,3,.9),(77,4,1.4),(76,5.5,.45),(74,6,.9),(71,7,.9),(72,8,.9),(76,9,.9),(81,10,1.6)],t0,b,acc,.065,end=T[16]-.1)
for a in(.62,1.2):whoosh(T[14]+a-.15,.3,.22,300,2600,.6);chime(T[14]+a,(88,93),.05,.04)
[click(T[15]+.02+i*.16,.14,2200) for i in range(5)];[clap(T[15]+.2+i*.135,.07) for i in range(8)]
k=T[16];a=w('landed',25)+.10;x=t_(a-k);put(sfx,fade(F(np.sign(np.sin(2*np.pi*np.cumsum(210+30*np.sin(2*np.pi*2.6*x))/SR)),300,2600)*(.6+.4*np.sin(2*np.pi*3*x)),.05,.03),k,.07,.3,.1);tick(a,.2);[heart(k+.1+i*.4,.35) for i in range(4)];cello(45,k+.05,1.0,.07);cello(46,k+.05,1.0,.06)
k=w('nose',25)+.12;plink(k,.34,86);brass(28,k+.06,.42,.12)
k=T[17];[creak(k+.1+i*.7,.5,.07,300,520) for i in range(3)];pad([33,45,52,60],k,T[18],.06,700,.2,.3);seq([(76,0,1.9),(72,2,.9),(74,3,.9),(71,4,1.9),(69,6,2.2)],k+.1,.30,acc,.05);[clank(k+.4+i*.8,.03) for i in range(3)]
# ================= the guard
k=T[18];[whoosh(k+.12+i*.04,.12,.05,700,3000) for i in range(5)];pluck(45,k+.3,.12);pluck(44,k+.6,.12);squeak(k+.7,420,.03,.3)
b=.26;t0=T[19]+.03;[bsn(m,t0+i*b,b*.7,.09) for i,m in enumerate((45,52,45,51,45,50,44,40,45,52,45,51,45)) if t0+i*b<T[21]-.1];[pluck(m,t0+(i+.5)*b,.05,.3) for i,m in enumerate((60,64,60,63,60,62,59,56,60,64,60,63)) if t0+(i+.5)*b<T[21]-.1];[squeak(T[19]+.2+i*.5,900,.02,.15) for i in range(2)];[step(T[20]+.1+i*.175,.07,120,900,-.6+.1*i) for i in range(12)];[clank(T[20]+.3+i*.6,.04) for i in range(3)]
# ================= the contest
k=T[21];stomp(k+.05,.9);b=.24;t0=k+.04;tango(t0,T[25]-.05,b,[33,29,28],[AM,FF,E7],1.1);seq([(69,0,1.4),(72,1.5,.45),(76,2,.9),(81,3,.9),(80,4,1.4),(77,5.5,.45),(76,6,.9),(72,7,.9),(71,8,1.4),(74,9.5,.45),(76,10,.9)],t0,b,acc,.062,end=T[25]-.05)
whoosh(k+.4,.3,.15,300,2000);[tick(T[22]+i*.16,.10) for i in range(12)];whoosh(T[23]-.05,.2,.18,500,3000);whoosh(T[24]-.05,.2,.18,500,3000);cloth(T[23]+.1,.3,.08);flap(T[24]+.05,.12);[squeak(T[24]+.25+i*.12,2600+200*i,.03,.07) for i in range(3)]
k=T[25];a=w('right',38)+.05;[flap(k+.1+i*.22,.04) for i in range(6)];seq([(88,0,.5),(91,.5,.5),(93,1,.5),(91,1.5,.5),(88,2,.5),(86,2.5,.5),(88,3,.9)],k+.05,.36,lambda m,t,d,g:cel(m,t,g),.045,end=a);pad([57,64,69],k,a,.05,1200,.2,.1);plink(a,.22,93)
k=T[26];[tick(k+.1+i*.25,.10) for i in range(4)];pluck(45,k+.2,.10);pluck(52,k+.7,.10)
k=T[27];b=.19;tango(k+.02,T[28]-.06,b,[45,40],[AM,E7],1.2,1);seq([(81,0,.9),(83,1,.45),(84,1.5,.45),(88,2,.9),(84,3,.9),(83,4,.9),(80,5,.9),(81,6,1.4)],k+.02,b,acc,.07);[clap(k+.05+rs.uniform(0,1.35),.06) for i in range(26)];[popp(k+.05+i*.2,.12,500) for i in range(4)];[yelp(k+.1+i*.27,560+60*i,.05,.3,(-1)**i*.5) for i in range(5)]
# ================= three in the morning
[cel(m,T[28]+.05+i*.30,.05) for i,m in enumerate((81,76,72,76))];pad([45,57,60,64],T[28],T[30],.045,700,.3,.3);bell(T[28]+.05,.09,392);bell(T[28]+.45,.08,392);bell(T[28]+.85,.07,392)
for i,t_n in enumerate(SN):
    if t_n<T[36]-.5:snoreG(t_n,(.20 if t_n<T[31]-.4 else .55 if t_n<T[33] else .25),1)
k=T[30];pluck(57,k+.15,.10);pluck(56,k+.5,.10)
k=T[31];brass(33,k,.55,.14);brass(39,k,.55,.12);boom(k,.8,30,1.0);acc(75,k,.45,.05)
[tuba(m,T[32]+.1+i*.40,.3,.09) for i,m in enumerate((33,40,33,39,33))]
# ================= the climb
b=.17;t0=T[33]+.02;[pluck(m,t0+i*b,.075,.2) for i,m in enumerate((57,60,63,64,60,63,66,67,63,66,69,70,66,69)) if t0+i*b<T[34]+.9];[step(t0+.05+i*.2,.08,200,1600) for i in range(6)];creak(T[33]+.3,.5,.07,220,360);riser(T[34]+.1,T[34]+1.1,.10)
a=w('eye',50)-.12;put(sfx,fade(F(ns(.35),300,2200)*slow(.35,20,.3),.02,.2),a,.25,.1,.1);popp(a,.35,380);[drip(T[35]+.15+i*.38,.11,(-1)**i*.3) for i in range(3)];pad([45,51,57],T[35],T[36],.05,700,.1,.1)
b=.20;t0=T[36]+.02;tango(t0,T[37]-.08,b,[45,41,40],[AM,FF,E7],1.0);seq([(76,0,.45),(77,.5,.45),(76,1,.45),(72,1.5,.45),(74,2,.9),(69,3,.9),(71,4,.9),(72,5,.45),(74,5.5,.45),(68,6,1.4)],t0,b,clar,.06);[put(sfx,fade(F(ns(.22),500,3000)*slow(.22,16,.3),.03,.08),T[36]+.1+i*.35,.14,(-1)**i*.3,.1) for i in range(5)]
k=T[37];snoreG(k+.05,.42);[heart(k+.1+i*.4,.3) for i in range(3)];cello(45,k,1.4,.07);cello(51,k,1.4,.06)
k=w('cheater',56)-.02;pulse(T[38],k,[33,33,36,33],.12,.12,620);brass(40,k,.55,.14);brass(46,k,.55,.12);taiko(k,.9);growsnd(k+.35,.4,60,90,.6);drum(k,.6)
# ================= caught
k=T[39]+.26;hand(k,1.1);yelp(k+.04,520,.12,.35);brass(28,k,.5,.16);brass(34,k,.5,.14)
k=T[40];pulse(k,T[41]-.05,[28,28,31,28,34,33],.14,.13,560);whoosh(k,.9,.3,120,900,.8);growsnd(k+.1,.30,44,70,1.2);riser(k+.3,T[41],.14)
k=w('opened',60)-.55;lid(k,.58,.36);rumble(k,.6,.35,130);pad([28,40,46],T[41],T[42],.07,500,.1,.1);brass(28,k+.55,.5,.12);brass(34,k+.55,.5,.10)
k=T[42];[xyl(m,k+.10+i*.16,.05) for i,m in enumerate((88,87,88,84))];squeak(k+.36,1900,.05,.12);squeak(k+.68,2200,.05,.12);squeak(k+.98,1900,.04,.12);tri(k+.05,.06)
k=w('blinked',62)+.06;plink(k,.55,98);plink(k+.19,.30,93)
# ================= he lost: the whole band
k=w('you',64)-.05;brass(45,k,.7,.16);brass(52,k,.7,.14);brass(57,k,.7,.12);taiko(k,1.0);stomp(k,.8);[yelp(k+.02+i*.03,380+70*i,.05,.4,(-1)**i*.6) for i in range(6)];riser(T[44],k,.12)
b=.20;t0=T[45]+.02;C_ch=[(57,61,64),(57,62,66),(56,62,64),(57,61,64)];tango(t0,T[47]-.05,b,[45,38,40,45],C_ch,1.25,1);seq([(76,0,.45),(76,.5,.45),(81,1,.9),(85,2,1.4),(83,3.5,.45),(81,4,.9),(78,5,.45),(81,5.5,.45),(86,6,.9),(85,7,.45),(83,7.5,.45),(80,8,.9),(83,9,.9),(88,10,.9),(80,11,.45),(83,11.5,.45),(81,12,1.6)],t0,b,acc,.07,end=T[47]-.03);seq([(69,1,2.8),(74,4,2.8),(71,8,2.8)],t0,b,cello,.07,end=T[47])
[splash(T[45]+.1+i*.17,.10) for i in range(6)];giantow(T[45]+.1,.35,.6);k=T[46];stomp(k+.4,.7);clank(k+.4,.25);[step(k+.15+i*.07,.09,150,1500,(-1)**i*.6) for i in range(14)];[clap(k+.2+rs.uniform(0,1.1),.05) for i in range(16)]
# ================= grandma
b=.40;t0=T[47]+.03;[bsn(m,t0+i*b,b*.6,.08) for i,m in enumerate((45,40,45,44)) if t0+i*b<T[48]-.1];[step(T[47]+.08+i*.17,.12,200,1500) for i in range(9)]
k=T[48];cello(45,k,2.0,.07);cello(52,k+.02,2.0,.05);[block(k+.1+i*.25,.045+.006*i) for i in range(8)];[tick(k+.1+i*.5,.07) for i in range(4)];acc(76,k+.4,1.4,.03)
k=T[49];[pluck(m,k+.1+i*.5,.09) for i,m in enumerate((45,44,43,42))];[heart(k+.2+i*.5,.35) for i in range(4)]
k=T[50];a=k+.42;lid(a,.46,.42);plink(a+.52,.45,98);popp(a+.50,.4,500);k2=k+.86;[yelp(k2+.02+i*.04,420+80*i,.035,.35,(-1)**i*.6) for i in range(5)];whoosh(k2-.05,.3,.14,500,2600)
for q in(1.55,1.78):plink(k+q+.05,.16,93)
b=.25;t0=k+1.95;[bass(r,t0+o*b,b*.8,.15) for r,o in((45,0),(40,1),(33,2))];[[acc(h,t0+o*b,b*(.4 if o<2 else 1.3),.032,-.2) for h in c] for o,c in((0,(57,60,64)),(1,(56,62,64)),(2,(57,60,64)))];acc(76,t0,b*.8,.07);acc(80,t0+b,b*.8,.07);acc(81,t0+2*b,.75,.08);tri(t0+2*b,.09);drum(t0+2*b,.7);block(t0+2*b,.08)
GT=[(w('It',43.9)-.08,T[30]+1.0,.45),(T[42]+1.15,w('blinked',62)+.05,.05),(w('blinked',62)+.5,T[44]-.02,.25),(w('eyes',72)+.35,T[50]+.40,.08)]
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]
for b_ in(mus,wr):[gt(b_,a,b,k) for a,b,k in GT]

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
