import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2496/30;N=int(SR*D);rs=np.random.RandomState(122)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
load('/home/claude/film14/audio/audio.py');load('/home/claude/film16/audio/audio.py');load('/home/claude/film21/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w22/list0.txt')]+[D]

# ---- new sounds: surf guitar for a sunny road, a car engine, giant sneakers, a tongue in the wind
def engine(t0,t1,f0,f1=None,g=.10):
    d=t1-t0;x=t_(d);f=np.linspace(f0,f1 or f0,len(x))*(1+.015*np.sin(2*np.pi*6*x));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k+k)/k**.9 for k in(1,2,3,4,6))*(1+.35*np.sin(ph/2));y=F(y,40,900)+.5*F(ns(d),90,420);put(amb,fade(y,.03,.05),t0,g*.32)
def road_(t0,t1,g=.05):bed(t0,t1,wind(180,1900,2),g,.05,.05)
def shoe(t,g=.5,p=.3):stomp(t,g*.7);slap(t+.005,g*.35);squeak(t+.03,520,.02,.06)
def strides(t0,t1,st,g=.35):
    t=t0;i=0
    while t<t1-.05:shoe(t,g*(1 if i%2 else .85),.3);t+=st;i+=1
def flapT(t,d,g=.10):
    x=t_(d);put(sfx,F(ns(d),200,1500)*(.5+.5*np.sign(np.sin(2*np.pi*17*x)))*np.exp(-((x/d-.5)*2)**2),t,g,.2,.1)
def surf(t0,t1,b,R,g=1,mel=None,dr=1,ins=None):  # b = one beat. bass in eighths, snare with the double hit, twang on top
    t=t0;i=0;h=b/2
    while t<t1-h*.5:
        r=R[(i//8)%len(R)];bass(r+(0,0,7,0,12,0,7,5)[i%8],t,h*.85,.14*g)
        if dr:
            hat(t,.030*g)
            if i%8 in(0,5):drum(t,.34*g,54)
            if i%8 in(2,6,3):snare(t,(.12 if i%8!=3 else .07)*g)
        if i%4==2:[pluck(r+24+k,t,.045*g,.3,.25) for k in(0,4,7)]
        t+=h;i+=1
    if mel:seq(mel,t0,h,ins or(lambda m,t,d,gg:tw(m,t,max(.25,d*1.3),.085*g)),.05,end=t1-.06)
RIF=[(64,0,1),(64,1,1),(67,2,1),(69,3,2),(67,5,1),(64,6,2),(62,8,1),(62,9,1),(66,10,1),(69,11,2),(66,13,1),(62,14,2)]
RIG=[(71,0,2),(67,2,1),(71,3,1),(74,4,2),(71,6,1),(67,7,1),(69,8,2),(66,10,1),(69,11,1),(72,12,2),(69,14,2)]
SUN=[(67,0,3),(71,3,1),(74,4,3),(71,7,1),(72,8,3),(69,11,1),(67,12,4)]
DRK=[(52,0,1),(53,1,1),(52,2,1),(50,3,1),(52,4,3)]
SL_=lambda g:(lambda m,t,d,_:tw(m,t,max(.4,d*1.3),g));WH=lambda g:(lambda m,t,d,_:whis(m,t,d,g));VI=lambda g:(lambda m,t,d,_:vib(m,t,g))
B=.33;END_=D
def crowd(t0,t1,n=9,g=.05):
    for i in range(n):yelp(t0+rs.rand()*(t1-t0),rs.uniform(320,760),g*rs.uniform(.5,1),.4,rs.uniform(-.8,.8))
# ================= hook
road_(0,T[4],.06);engine(0,T[4],78,92,.10);yelp(.03,560,.10,.6,-.3);whoosh(0,.5,.3);surf(.02,T[2]-.05,B,[40,40],1.1,RIF);strides(T[1]+.05,T[2],.33,.5);flapT(T[1],1.6,.05)
k=T[2];pad([40,47,52],k,T[3],.09,520,.1,.1);[tw(m,k+.08+i*.28,.5,.06) for i,m in enumerate((64,63,64,63))];squeak(k+.25,300,.05,.3);tick(k+.62,.2)
k=T[3];slap(k+.10,.5);cloth(k+.1,.3,.2);yelp(k+.12,640,.12,.6);brass(40,k+.08,.9,.11);brass(46,k+.08,.9,.08);surf(k+.05,T[4]-.03,.26,[40],1.0)
# ================= the guy you imagine
road_(T[4],T[11],.035);engine(T[4],T[7],70,70,.05);birds(T[4],T[6],.02,1.2);seq(SUN,T[4]+.05,.30,WH(.055),.05,end=T[5]-.05);[(pluck(m,T[4]+.05+i*.30,.10,0,.4)) for i,m in enumerate((43,50,55,50,43,50,55,50))];[step(T[4]+.1+i*.22,.05) for i in range(10)]
k=T[5];surf(k+.02,T[6]-.02,.26,[43,45],.8,[(67,0,1),(69,1,1),(71,2,2),(74,4,1),(76,5,1),(79,6,3)]);[(boing(k+.14+i*.52,.07),step(k+.52+i*.52,.16)) for i in range(3)]
z=w('real',9.3)-.05;k=T[6];[step(k+.03+i*.1,.07) for i in range(3)];stomp(z,1.2);boom(z,.8,36,1.3);debris(z+.05,16,1.0,.10);brass(40,z+.02,.7,.13);brass(41,z+.02,.7,.10);strides(z+.37,T[7],.37,.3)
# ================= the town
b=.30;surf(T[7]+.02,T[8]-.03,b,[43],.9,[(55,0,1),(55,1,1),(58,2,1),(55,3,1),(53,4,1),(55,5,2)]);engine(T[7],T[8],64,66,.07);rip(T[7]+.25,.25,.10);rip(T[7]+.8,.2,.07)
k=T[8];engine(k,k+.6,60,40,.08);ding(88,k+.1,.06);ding(84,k+.28,.05);surf(k+.02,T[9]-.03,b,[48],.7)
k=T[9];whoosh(k-.02,.3,.35);[(slap(k+.14+i*.022,.10),block(k+.14+i*.022,.03,700+40*(i%5))) for i in range(20)];[pluck(m,k+.55+i*.15,.12,0,.35) for i,m in enumerate((60,57,55,52,48))];haha(k+.75,4,360,.05,.13)
k=T[10];surf(k+.02,T[11]-.05,.24,[40,41],1.1,DRK);engine(k,T[11],80,80,.07);strides(k+.1,k+1.3,.33,.35);z=w('keeps',15.7);slap(z-.5,.4);yelp(z-.45,620,.10,.7,.2);slide(z-.45,300,900,.5,.07);brass(40,z,.7,.11)
# ================= that day
road_(T[11],T[18],.035);engine(T[11],T[18],66,66,.05)
k=T[11];tw(55,k+.05,.8,.07);tw(54,k+.55,.5,.06);rotor(k+.1,T[12],.05,22);breath(k+.4,.5,.10)
k=T[12];surf(k+.02,T[14]-.1,b,[43,48],.65,SUN);[swi for swi in ()];boing(k+.08,.06)
k=T[14];[pluck(m,k+.05+i*.22,.11,0,.4) for i,m in enumerate((55,54,52,50,48))];slide(k+.6,420,190,.5,.05)
k=T[15];squeak(k+.15,700,.05,.2);squeak(k+.38,760,.05,.2);whoosh(k+.3,.8,.35,300,2400);birds(k+.4,T[16],.03,.8);seq([(67,0,2),(71,2,2),(74,4,4)],k+.35,.17,WH(.06),.05)
k=T[16];seq([(76,0,1),(74,1,1),(76,2,1),(79,3,3)],k+.1,.2,VI(.07),.05,end=T[17]);popp(k+.5,.12,700)
k=T[17];pad([40,46,52],k,T[18],.10,480,.1,.05);[pluck(m,k+.05+i*.2,.13,0,.35) for i,m in enumerate((40,41,40,41))];popp(k+.56,.35,300);slap(k+.56,.25);heart(k+.1,.4)
# ================= faster
road_(T[18],T[21],.09);engine(T[18],T[21],95,170,.14);skid=squeak(T[18]+.05,900,.06,.35);surf(T[18]+.02,T[21]-.03,.235,[40,40,45,43],1.3,RIF);strides(T[19]+.05,T[21],.235,.55);whoosh(T[19],.5,.35);flapT(T[20],.55,.16);laugh(T[20]+.08,4,300,.09,.3)
road_(T[21],T[23],.045);engine(T[21],T[23],84,84,.06);k=T[21];[(squeak(k+.1+i*.19,500+60*(i%2),.06,.15),lick(k+.15+i*.19,.10)) for i in range(5)];surf(k+.02,T[23]-.05,b,[43,48],.7,[(67,0,1),(64,1,1),(67,2,1),(69,3,1),(67,4,2),(62,6,2),(64,8,1),(62,9,1),(60,10,1),(59,11,3)])
k=T[22];z=w('butter',30.3);lick(z-.1,.2);popp(z+.05,.2,360);tuba(43,z+.15,.4,.12);tuba(38,z+.55,.5,.12)
# ================= jumping
road_(T[23],T[28],.06);engine(T[23],T[28],92,120,.07)
k=T[23];tuba(40,k+.1,.25,.11);boing(k+.40,.16);slide(k+.42,220,620,.35,.10);yelp(k+.5,600,.08,.4);stomp(k+1.13,.9)
b=.26;k=T[24];surf(k+.02,T[27]-.03,b,[45,47],1.25,RIG);slide(k+.05,260,760,.45,.11);boing(k+.05,.14);whoosh(k+.45,.5,.5)
k=T[25];slide(k+.02,240,1100,.6,.12);boing(k+.02,.16);whoosh(k+.35,.8,.6,120,1500);yelp(k+.4,660,.08,.7)
k=T[26];[ding(m,k+.05+i*.11,.05) for i,m in enumerate((79,83,86,91,86,83,79,83))];yelp(k+.1,520,.08,.7,.3);haha(k+.15,5,300,.07,.14,-.3)
k=T[27];slide(k,1100,300,.7,.08);crowd(k,k+.5,4,.10);whoosh(k+.1,.6,.5);[trp(m,k+.02+i*.16,.15,.06) for i,m in enumerate((67,71,74,79))]
# ================= the other hand
road_(T[28],T[33],.04)
k=T[28];pad([40,47],k,T[30],.08,520,.3,.3);[pluck(m,k+.05+i*.27,.13,0,.4) for i,m in enumerate((40,43,46,45,40,43))];squeak(k+.6,420,.04,.2)
k=T[29];strides(k+.1,T[30],.37,.25);yelp(k+.15,470,.06,.5,.4);[tw(m,k+.05+i*.4,.6,.06) for i,m in enumerate((52,55,53,50))]
k=T[30];cello(40,k,1.2,.08);cello(41,k+1.2,1.15,.08);[(squeak(k+.2+i*.45,520-40*i,.035,.15,),yelp(k+.25+i*.45,400+70*i,.035,.35,.3)) for i in range(5)];[pluck(m,k+.05+i*.3,.11,0,.4) for i,m in enumerate((52,53,55,56,58,59,61,62))]
k=T[31];[brass(m,k+.02,1.05,.09) for m in(40,47,52,55)];choir([64,67,71,76],k,T[32],.09,.1,.3);drum(k+.02,.6,46);crowd(k,k+1.0,14,.05);boom(k,.4,40,1.2)
k=T[32];[banjo(m,k+.05+i*.15,.06) for i,m in enumerate((55,59,62,67,62,59,55,59,62,67))];drum(k+.8,.2,60);ding(91,w('anybody',44)-.1,.05)
# ================= out of gas
d=T[35]-T[33];engine(T[33],T[35]+1.0,74,26,.14);road_(T[33],T[36],.035)
k=T[33];[(clank(k+.1+i*.31,.10),popp(k+.16+i*.31,.28,200-12*i),snort(k+.18+i*.31,.10)) for i in range(5)];seq([(67,0,1),(66,1,1),(64,2,1),(62,3,1),(60,4,3)],k+.1,.3,SL_(.07),.05)
k=T[34];tick(k+.05,.3);tick(k+.3,.3);tick(k+.55,.3);tuba(43,k+.6,.3,.12);tuba(42,k+.95,.5,.13);ding(72,k+.35,.05)
k=T[35];creak(k,1.0,.09,160,300);cello(40,k,1.0,.10);groan(k+.1,.8,140,90,.05);strides(k+.05,T[37],.37,.4)
k=T[36];surf(k+.02,T[37]-.03,.24,[43],1.0,SUN);flapT(k,.7,.12)
# ================= two hands
k=T[37];[tick(k+.05+i*.2,.25) for i in range(6)];pad([40,45,50],k,T[40],.07,620,.2,.2);[pluck(m,k+.05+i*.2,.12,0,.35) for i,m in enumerate((40,41,42,43,44,45))];ding(79,k+.72,.06)
k=T[38];drum(k+.03,.4,50);tw(52,k+.03,.8,.08);chime(k+.1,(76,79,83),.05,.05)
k=T[39];drum(k+.03,.4,50);tw(57,k+.03,.8,.08);tw(56,k+.9,.7,.07);chime(k+.1,(76,79,83),.05,.05);crowd(k+.3,k+1.6,5,.03)
k=T[40];[(snare(k+.05+i*.12,.03+.006*i)) for i in range(12)];riser(k,T[41]-.02,.12)
# ================= high five
engine(T[41],T[50],30,26,.05);road_(T[41],T[50],.03)
k=T[41];creak(k+.08,.35,.09,300,520);whoosh(k+.4,.35,.35);ding(91,k+.72,.06);[trp(m,k+.75+i*.14,.2,.06) for i,m in enumerate((59,64,67,71))];drum(k+.75,.5,50)
k=T[42];choir([64,67,71],k+.1,T[43],.07,.5,.3);pad([40,52,59],k,T[43],.07,1200,.4,.3);whoosh(k+.15,.6,.2);seq([(64,0,2),(67,2,2),(71,4,3)],k+.1,.2,VI(.08),.05);ding(95,w('High',59.3)+.25,.05)
k=T[43];pad([40,46,51],k,T[45],.08,600,.2,.1);heart(k+.1,.5);heart(k+.7,.5);squeak(k+.5,360,.04,.25)
k=T[44];[pluck(40+i%2,k+.04+i*.12,.09+.004*i,0,.25) for i in range(9)];creak(k+.1,.8,.06,420,620);heart(k+.15,.6);heart(k+.65,.6)
k=T[45];whoosh(k+.05,.3,.3);tuba(45,k+.35,.35,.12);tuba(44,k+.75,.35,.12);tuba(40,k+1.15,.5,.13);crowd(k+.4,k+1.4,5,.035)
k=T[46];[(drum(k+.03+i*.21,.20+.03*i,56),pluck(40+i,k+.03+i*.21,.12,0,.3)) for i in range(9)];riser(k+.5,T[47],.12);whoosh(k+.6,.4,.3)
k=T[47];[trp(m,k+.03,.7,.07) for m in(64,68,71)];trp(76,k+.3,.5,.08);choir([64,68,71,76],k,T[48],.09,.05,.1);chime(k+.05,(83,88,92),.05,.07)
k=T[48];popp(w('let',67.4)+.06,.6,300);whoosh(k+.2,.4,.4)
k=T[49];[brass(m,k+.02,1.1,.07) for m in(45,52,57,61)];crowd(k,k+1.1,18,.06);whoosh(k,.9,.5,150,2000);[land(k+.7+i*.07,.06) for i in range(8)];harm(69,k+.05,1.0,.05)
# ================= the high ten
IM=69.87;k=T[50];riser(k,IM-.05,.20);whoosh(IM-.45,.45,.6,200,2600,.9);choir([64,68,71],k,IM,.08,.5,.02);drum(k+.05,.3,50);drum(k+.35,.35,50);drum(k+.6,.4,50)
slap(IM,1.5);clap(IM,.9);stomp(IM,1.3);boom(IM+.01,1.0,34,1.6);debris(IM+.05,20,1.2,.10);slide(IM+.1,300,1300,.7,.10)
k=T[51];[glock(m,k+.03+i*.10,.06) for i,m in enumerate((88,86,83,81,79,76,74,71))];whoosh(k,.5,.35);whoosh(k+.4,.5,.35);clock(k,T[52],.10);slide(k+.35,1300,420,.55,.08)
z=w('Thursday',72.3)-.02;slide(T[52],900,160,z-T[52],.12);rip(z-.12,.3,.25);stomp(z,1.3);boom(z,.7,38,1.1);clank(z+.02,.4);debris(z+.05,18,1.0,.12);ding(84,z+.55,.06);[clank(z+.3+i*.13,.08) for i in range(3)]
# ================= after
birds(T[53],T[55]+.5,.025,1.2);engine(T[53],T[54],64,64,.05);b=.31;surf(T[53]+.02,T[55]-.05,b,[43,48,43,50],1.05,SUN+[(m,a+16,d) for m,a,d in SUN]);toy(T[53]+.9,.10);honk(T[53]+1.35,.06);strides(T[54]+.05,T[55],.37,.35);crowd(T[54]+.1,T[55]-.3,6,.035)
k=T[55];pad([40,46,52],k+.4,T[57],.10,520,.5,.1);[pluck(m,k+.05+i*.24,.13,0,.35) for i,m in enumerate((43,43,42,41,40,40,41,40))];squeak(k+.5,500,.05,.3);rumble(k+.5,1.5,.25)
k=T[56];brass(40,k+.02,.8,.11);brass(46,k+.02,.8,.09);choir([64,70],k,T[57],.06,.1,.1);ding(95,k+.25,.05)
k=T[57];surf(k+.02,T[58]-.02,.20,[40,41],1.35,RIF);crowd(k,T[58],16,.07);toy(k+.2,.10);honk(k+.5,.07);run(k,T[58],.10,.12)
IM=T[58]+.12;whoosh(IM-.35,.35,.6,200,2600,.9);slap(IM,1.5);clap(IM,.9);stomp(IM,1.3);boom(IM+.01,1.0,34,1.5);slide(IM+.05,300,1500,.5,.10);crowd(IM+.05,IM+.5,8,.06);debris(IM+.05,20,1.2,.10)
k=T[59];breath(k+.05,.5,.08);ding(88,k+.30,.06);laugh(k+.55,3,280,.07,.2);[tw(m,k+.50+i*.13,.3 if i<3 else 1.0,.10) for i,m in enumerate((62,64,67,64))];[pluck(m,k+.89,.10,.2,.8) for m in(40,47,52)];snare(k+.50,.06);drum(k+.89,.45,50);GT=[]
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
