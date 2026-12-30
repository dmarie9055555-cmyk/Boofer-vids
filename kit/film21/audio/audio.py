import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2856/30;N=int(SR*D);rs=np.random.RandomState(91)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
load('/home/claude/film14/audio/audio.py');load('/home/claude/film16/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w21/list0.txt')]+[D]

# ---- new sounds: a tune that climbs like stairs (pizzicato, marimba, clarinet), socks on carpet, bulbs that hum, a hand with a mind of its own
def lampoff(t,g=.4):click(t-.05,g*.6,1500);click(t,g,900);clack(t+.01,g*.5,420)
def bulbs(t,d,g=.03):glowhum(t,d,g,118)
def breath(t,d=.9,g=.16):x=t_(d);put(wet,F(ns(d),500,3600)*np.sin(np.pi*x/d)**1.5,t,g,0,0)
def run(t0,t1,st,g=.12):
    t=t0;i=0
    while t<t1-.03:step(t,g*(1 if i%2 else .8),90,900,(-1)**i*.25);t+=st;i+=1
def climb(t0,t1,b,R,Ch,g=1,dr=1):   # bass walks UP the chord, short chords off the beat
    t=t0;i=0
    while t<t1-b*.4:
        c=Ch[(i//8)%len(Ch)];r=R[(i//8)%len(R)];k=(0,3,7,10,12,10,7,3)[i%8];pz(r+k,t,.15*g)
        if i%2:[marim(h,t,.040*g) for h in c]
        if dr:dk(t,.05*g,260 if i%4 else 190);hat(t+b/2,.016*g)
        i+=1;t+=b
def race(t0,t1,b,R,g=1):
    t=t0;i=0
    while t<t1-b*.4:
        r=R[(i//8)%len(R)];bass(r,t,b*.8,.13*g);pluck(r+24+(0,3,7,12,15,12,7,3)[i%8],t,.085*g,.2,.3);hat(t+b/2,.028*g)
        if i%4==0:drum(t,.30*g,56)
        if i%4==2:snare(t,.10*g)
        if i%2:xyl(r+36+(0,3,7,12,15,12,7,3)[i%8],t,.040*g)
        i+=1;t+=b
def bowlS(t,g=.12,p=0):[put(sfx,np.sin(2*np.pi*f*t_(.7))*np.exp(-t_(.7)*k),t,g*a,p,.3) for f,k,a in((1480,7,1),(2270,10,.5),(3900,16,.25))];drip(t+.05,.10,p)
def ding(m,t,g=.06):glock(m,t,g)
CM=(60,63,67);FM=(60,65,68);G7=(59,65,67);AB=(60,63,68);CJ=(60,64,67);FJ=(60,65,69);GJ=(59,62,67);AMn=(60,64,69)
TUN=[(72,0,1),(74,1,1),(75,2,1),(79,3,2),(77,5,1),(75,6,2),(74,8,1),(75,9,1),(77,10,1),(80,11,2),(79,13,1),(77,14,2)]
TUJ=[(72,0,1),(74,1,1),(76,2,1),(79,3,2),(77,5,1),(76,6,2),(74,8,1),(76,9,1),(77,10,1),(81,11,2),(79,13,1),(84,14,2)]
CL=lambda g:(lambda m,t,d,_:clar(m,t,d,g));MA=lambda g:(lambda m,t,d,_:marim(m,t,g));VI=lambda g:(lambda m,t,d,_:vib(m,t,g));WH=lambda g:(lambda m,t,d,_:whis(m,t,d,g))
END_=D
# ================= rooms
bed(0,T[4],wind(90,520),.035);bed(T[5],T[7],wind(90,520),.035);birds(T[7],T[8],.02,1.2);birds(T[17],T[19],.018,1.2);bed(T[20],T[52],wind(90,520),.030);birds(T[27],T[29],.02,1.6);bed(T[52],T[61],wind(80,480),.028);bed(T[67]+.9,T[73],wind(90,520),.035);bed(T[74],D,wind(80,480),.035)
# ================= hook
stomp(0,.8);yelp(.05,540,.09,.6,-.3);pad([36,43,48,51],0,T[2],.09,700,.05,.3);brass(36,0,1.1,.11);brass(42,0,1.1,.08);climb(.02,T[2]-.05,.18,[48,46],[CM,AB],1.1);bulbs(0,T[2],.03)
k=T[1];stomp(k+.02,.6);run(k,T[2],.16,.10);cloth(k+.5,.4,.14);stomp(k+.75,.4)
k=T[2];breath(k,.8,.2);bell(k+.03,.10,110);bsn(36,k+.05,.7,.10);bsn(35,k+.55,.4,.09);popp(k+.35,.2,420)
k=T[3];piano(60,k+.05,.10);piano(56,k+.42,.09);piano(55,k+.80,.09);creak(k+.1,.3,.05,300,420);yelp(k+.75,430,.05,.35,.2);clack(k+.2,.12,900)
# ================= the rule
b=.24;climb(T[4]+.02,w('light',4.9)+.03,b,[48],[CM],.9);z=w('light',4.9)+.12;lampoff(z,.9);boom(z+.02,.35,44,.8);bulbs(z+.2,1.0,.02)
k=T[5];heart(k,.5);[tick(k+a,.2) for a in(.05,.18,.31)];race(w('run',6.6)-.14,T[6]-.02,.13,[45],1.1);run(w('run',6.6)-.14,T[6],.13,.2);yelp(w('run',6.6)-.05,470,.09,.4)
k=T[6];pad([33,39,45],k,T[7],.10,480,.1,.2);[click(k+a,.25,1700) for a in(.06,.12,.62,.72)];bulbs(k+.1,1.2,.05);growsnd(k+.3,.14,40,60,.8);choir([51,57],k,T[7],.05,.1,.2)
# ================= the town: everybody races
b=.155;race(T[7]+.01,T[9]-.05,b,[48,44,41,43],1.1);seq([(m,a/2,d/2) for m,a,d in TUN],T[7]+.02,b*2,CL(.055),.05,end=T[9]-.1);run(T[7],T[9],.11,.14);[yelp(T[7]+.1+i*.42,420+70*(i%4),.05,.3,(-1)**i*.5) for i in range(5)];[slap(T[8]+.4+i*.5,.16) for i in range(3)]
z=w('jump',11.5)+.05;tip=[(m,i) for i,m in enumerate((60,63,67,72))];[pluck(m,T[9]+.05+i*.19,.12,0,.4) for m,i in tip];[ding(m+12,T[9]+.05+i*.19,.03) for m,i in tip];slide(z,300,900,.28,.09);whoosh(z+.25,.4,.25);stomp(z+.55,.7);[haha(z+.65+i*.1,3,420+60*i,.03,.12,(-1)**i*.5) for i in range(4)];chime(z+.55,(72,76,79,84),.05,.05)
k=T[10];clap(k+.22,.35);slap(k+.22,.5);bsn(41,k+.28,.3,.10);groan(k+.25,.4,95,70,.12)
b=.27;climb(T[11]+.02,T[12]-.02,b,[48],[CJ],.9,0);seq([(76,0,1),(79,1,1),(77,2,1),(74,3,1),(72,4,1)],T[11]+.02,b,VI(.07),.06);bowlS(T[11]+1.02,.08)
k=T[12];pad([32,38,44],k,T[13],.09,480,.1,.15);[pluck(m,k+.05+i*.2,.13,0,.4) for i,m in enumerate((44,45,44,45,44,45))];drip(k+.2,.12);drip(k+.55,.12);growsnd(k+.3,.10,60,90,.7);creak(k+.4,.5,.05,200,300)
k=T[13];[bowlS(k+.03+i*.085,.035+.002*i,(-1)**i*.5) for i in range(8)];tuba(41,k+.75,.4,.11);tuba(36,k+1.10,.45,.12);drip(k+1.3,.12)
b=.22;stride(T[14]+.02,T[15]-.05,b,[48,43],[CJ,GJ],.8);boing(T[14]+.85,.08);ding(88,T[14]+.95,.05);ding(91,T[14]+1.03,.05)
k=T[15];pad([33,39,45,51],k,T[16],.10,560,.08,.1);growsnd(k+.05,.20,40,64,.9);brass(33,k+.55,.6,.11);brass(39,k+.55,.6,.09);yelp(k+.65,520,.05,.3)
k=T[16];harm(67,k+.03,.45,.05);harm(63,k+.48,.45,.05);[tw(m,k+.03,1.0,.05) for m in(48,55,60)];sob(k+.4,.06)
# ================= at lunch
k=T[17];[pluck(m,k+.04+i*.13,.11,0,.4) for i,m in enumerate((60,62,64,65,67,69,71,72))];boing(k+1.0,.05)
for i in range(3):z=T[18]+i*.62;clank(z+.30,.05);step(z+.45,.2);grunt=yelp(z+.42,190,.05,.2);pz(48+2*i,z+.05,.16);pz(55+2*i,z+.35,.14);marim(72+2*i,z+.05,.07)
munch(T[18]+.5,.10);munch(T[18]+1.1,.10)
k=T[19];slide(k+.02,620,200,.9,.05);cloth(k+.05,.3,.14);breath(k+.7,.6,.10);breath(k+1.4,.6,.10);[pz(m,k+.1+i*.30,.13) for i,m in enumerate((60,59,57,55,53,52,50))];honk(k+1.55,.05)
# ================= the light goes out
z=w('went',27.8)+.18;k=T[20];creak(k+.05,.7,.07,170,240);tt(k,z,.05,.16);lampoff(z,1.0);boom(z+.01,.7,38,1.2);bulbs(z+.1,.9,.03)
b=.135;race(T[21]+.01,T[24]-.02,b,[45,45,41,44],1.25);run(T[21],T[24],.105,.17);[yelp(T[21]+.05+i*.16,400+90*i,.07,.4,(-1)**i*.5) for i in range(3)];whoosh(T[22]+.5,.4,.30);yelp(T[22]+.3,640,.05,.35,.4);whoosh(T[23]+.5,.4,.30);yelp(T[23]+.35,300,.06,.35,.4);munch(T[23]+.2,.10)
k=T[24];slide(k,500,160,.25,.06);[(tuba(m,k+.25+i*.28,.2,.11),block(k+.25+i*.28,.05,900),block(k+.39+i*.28,.04,1200)) for i,m in enumerate((48,43,48,43))];[step(k+.2+i*.14,.05,300,2000) for i in range(8)]
k=T[25];pad([33,39,45],k,T[26],.10,480,.2,.1);[pluck(m,k+.05+i*.21,.12,0,.35) for i,m in enumerate((45,46,45,46,45,46,45))];growsnd(k+.1,.12,50,70,1.2);heart(k+.5,.4);heart(k+1.0,.5);yelp(k+1.35,560,.05,.3)
# ================= my sister
k=T[26];run(k,k+.42,.12,.16);squeak(k+.42,900,.10,.2);cello(48,k+.5,.7,.09);cello(55,k+.5,.7,.06)
b=.16;race(T[27]+.01,T[28]-.03,b,[48,53],1.1);seq([(m,a/2,d/2) for m,a,d in TUJ],T[27]+.02,b*2,lambda m,t,d,g:trp(m,t,d,.06),.05,end=T[28]-.05);[haha(T[27]+.1+i*.2,3,350+50*(i%4),.03,.12,(-1)**i*.6) for i in range(7)];rip(T[27]+.66,.2,.08)
k=T[28];[trp(m,k+.02+a,d,.06) for m,a,d in((67,0,.12),(67,.16,.12),(72,.32,.8))];[brass(m-12,k+.34,.8,.05) for m in(60,64,67)];chime(k+.4,(84,88,91),.05,.08);tuba(43,k+1.1,.15,.09);tuba(41,k+1.32,.2,.09)
k=T[29];slide(k+.05,260,620,.35,.09);cloth(k+.1,.3,.16);yelp(k+.2,560,.07,.3)
k=T[30];whoosh(k+.15,.8,.5,200,1800,.4);slide(k,400,1200,.4,.06);slide(k+.38,1200,300,.36,.05);yelp(k+.05,500,.08,.6);stomp(k+.72,.8);cloth(k+.74,.3,.15)
k=T[31];vib(72,k+.02,.08);vib(75,k+.32,.08);vib(79,k+.62,.07);pad([44,51,56],k,T[32],.07,800,.2,.2);cloth(k+.75,.35,.2);whoosh(k+1.1,.5,.4,90,900,.5);boom(k+1.05,.5,40,1.0)
# ================= the coat
k=T[32];heart(k+.05,.5);heart(k+.5,.5)
k=T[33];pad([31,38,43,50],k,T[37],.11,640,.4,.3);bsn(31,k+.05,.9,.12);brass(31,k+.1,1.2,.10);brass(37,k+.1,1.2,.08);choir([55,62,67],k,T[36],.05,.4,.4);stomp(k+.08,.5)
k=T[34];[marim(60+(0,2,3,7,8,12,14,15,19)[i%9],k+.05+i*.10,.05) for i in range(18)];[haha(k+.3+i*.3,2,300+50*(i%4),.015,.13,(-1)**i*.6) for i in range(5)];cloth(k+.2,1.0,.06)
k=T[35];[squeak(k+.1+i*.2,700+130*(i%3),.03,.1) for i in range(5)];drip(k+.5,.1);drip(k+.75,.1)
k=T[36];vib(75,k+.05,.08);vib(74,k+.4,.07);vib(72,k+.75,.07);cello(48,k,1.1,.08);cloth(k+.45,.15,.14);cloth(k+.85,.15,.14);sob(k+.6,.05)
# ================= back down
k=T[37];piano(60,k+.03,.10);piano(63,k+.33,.09)
k=T[38];[cel(m,k+.03+i*.17,.055) for i,m in enumerate((76,79,84,79,76,79,84))];pad([48,55,64],k,k+1.0,.06,1400,.15,.2)
k=T[39];cello(43,k,1.2,.10);[drum(k+.12+i*.30,.22+.05*i,60) for i in range(4)];snare(k+1.2,.08);cloth(k+.15,.2,.14)
for i in range(4):z=T[40]+.23+i*.26;stomp(z,.28);boing(z,.05);tuba(48-i*2,z-.05,.14,.12)
k=T[41];b=.17;race(k+.02,T[44]-.02,b,[45,44],1.0);[trp(m,k+.05+a,.14,.06) for m,a in((69,0),(72,.17),(76,.34))];clank(k+.1,.08)
k=T[42];whoosh(k+.3,.6,.5,90,1200,.5);growsnd(k+.05,.22,50,90,.6);brass(33,k+.05,.6,.12);yelp(k+.25,620,.07,.4)
k=T[43];creak(k+.05,.5,.10,300,500);squeak(k+.3,700,.08,.25);z=k+.64;popp(z,.5,360);whoosh(z+.05,.3,.3);clank(z+.02,.12);slide(z,300,800,.25,.06)
k=T[44];clank(k+.12,.16);clank(k+.40,.12);bsn(48,k+.2,.18,.09);bsn(52,k+.42,.18,.09);bsn(55,k+.64,.3,.09)
b=.21;k=T[45];climb(k+.02,T[46]-.05,b,[45,44],[AMn,G7],1.3)
for i in range(6):
    z=k+.32+i*.42
    if z<T[46]-.1:stomp(z,.25);whoosh(z-.05,.25,.22,300,2000);yelp(z-.1,420+40*i,.05,.18,(-1)**i*.3);pz(57+i*2,z,.12)
# ================= the foot
z=w('foot',59.7)+.02;k=T[46];pad([33,39,44],k,T[47],.09,520,.3,.2);[pluck(m,k+.05+i*.2,.12,0,.35) for i,m in enumerate((45,46,48))];stomp(z,1.1);boom(z,.9,36,1.3);creak(z+.02,.6,.12,150,300)
k=T[47];block(k+.08,.08,900);block(k+.32,.08,1200);bsn(57,k+.15,.3,.07)
k=T[48];b=.23;tuba(33,k+.02,.3,.11);tuba(40,k+.48,.3,.10);whoosh(k+.55,.4,.3);whoosh(k+1.5,.4,.3);[pz(m,k+.02+i*b,.13) for i,m in enumerate((57,60,64,60,57,60,64,65))];run(k,k+1.8,.14,.08)
k=T[49];slide(k+.12,300,700,.2,.08);[clar(m,k+.1+i*.24,.2,.06) for i,m in enumerate((64,65,67,69))];ding(81,k+.35,.05)
k=T[50];bsn(45,k+.1,.3,.09);bsn(44,k+.5,.4,.09);creak(k+.2,.5,.05,220,340)
b=.27;k=T[51];[(bass(m,k+.02+i*b,.24,.13),hat(k+.02+i*b+b/2,.02)) for i,m in enumerate((45,47,48,50,52))]
k=T[52];tick(k+.08,.3);tick(k+.36,.3);tick(k+.64,.3);[drum(k+.05+i*.28,.25,58) for i in range(4)];snare(k+.98,.06)
k=T[53];creak(k+.2,.7,.09,220,420);[pluck(m,k+.05+i*.28,.12,0,.35) for i,m in enumerate((45,46,45,46))]
k=T[54];whis(76,k+.05,.25,.035);whis(74,k+.33,.3,.03);cloth(k+.2,.3,.05)
k=T[55];[pluck(m,k+.05+i*.25,.14,0,.35) for i,m in enumerate((46,45,44,43))];squeak(k+.35,480,.08,.2);squeak(k+.72,440,.08,.2)
k=T[56];tuba(41,k+.42,.3,.13);tuba(35,k+.72,.5,.14);slide(k+.95,420,150,.35,.05)
# ================= his own hand
k=T[57];riser(k,k+.72,.14);creak(k+.1,.5,.06,300,600);slap(k+.74,.8);cloth(k+.76,.25,.25);yelp(k+.80,300,.12,.4);brass(33,k+.76,.5,.13);brass(40,k+.76,.5,.10)
b=.145;race(T[58]+.01,T[61]-.05,b,[48,44,41,43],1.35);seq([(m,a/2,d/2) for m,a,d in TUN],T[58]+.02,b*2,lambda m,t,d,g:trp(m,t,d,.055),.05,end=T[61]-.1)
[(crunch(T[58]+.1+i*.35,.22),yelp(T[58]+.2+i*.35,280,.06,.2)) for i in range(3)]
k=T[59];whoosh(k+.25,.7,.6,90,1200,.6);slide(k,200,900,.4,.08);stomp(k+.42,.9);roar(k+.45,.5,.14,120)
k=T[60];[(cloth(k+i*.143,.12,.2,(-1)**i*.4),clack(k+i*.143,.10,600)) for i in range(10)];[yelp(k+.05+i*.1,430+60*(i%5),.05,.4,(-1)**i*.5) for i in range(7)];[stomp(k+.85+i*.1,.3) for i in range(6)]
for i in range(9):bowlS(T[61]-.36+i*.07+.54,.09,(i%3-1)*.5);ding((72,74,76,79,81,84,86,88,91)[i],T[61]-.36+i*.07+.54,.05)
k=T[62];stomp(k+.24,1.0);boing(k+.26,.12);ding(88,k+.42,.05)
k=T[63];whoosh(k+.3,.5,.3);land(k+.42,.35);[trp(m,k+.45+i*.08,.3,.05) for i,m in enumerate((67,72,76))];[haha(k+.4+i*.12,3,360+60*i,.03,.12,(-1)**i*.6) for i in range(4)]
k=T[64];pad([48,55,60,64],k,T[66]-.1,.07,1500,.4,.4);seq([(76,0,1),(74,1,1),(72,2,2),(74,4,1),(76,5,1),(79,6,3),(77,9,1),(76,10,2)],k+.05,.30,VI(.07),.06,end=T[66]-.1);cello(48,k,1.4,.07);cello(53,T[65],1.7,.07);cloth(T[65]+1.0,.3,.08)
# ================= after
b=.25;climb(T[66]+.02,T[67]-.03,b,[48],[CJ],1.0);seq([(m,a/2,d/2) for m,a,d in TUJ],T[66]+.02,b*2,WH(.05),.05,end=T[67]-.05);munch(T[66]+.4,.08);munch(T[66]+.9,.08);[step(T[66]+.1+i*.25,.10) for i in range(7)]
z=w('off',86.5)+.02;climb(T[67]+.02,z-.05,b,[48],[CJ],.8,0);lampoff(z,.9);boom(z+.02,.3,44,.8)
k=T[68];clank(k+.10,.05);step(k+.2,.15);z=w('footsteps',87.8);[stomp(z+.1+i*.24,.20+.07*i) for i in range(4)];pad([33,39],k+.3,T[69],.08,420,.3,.1);bulbs(k+.6,.8,.02)
b=.125;race(T[69]+.01,T[73]-.03,b,[45,46,47,48],1.35);per=np.pi/9;[stomp(T[69]+.05+i*per,.6) for i in range(int((T[73]-T[69])/per)-1)];yelp(T[69]+.1,560,.08,.5);clank(T[69]+.2,.06);clank(T[69]+.5,.06)
k=T[71];yelp(k+.03,250,.12,.45);roar(k+.05,.5,.12,130);whoosh(T[72]+.5,.8,.6,90,1200,.5);cloth(T[72]+.3,.6,.2)
k=T[73];stomp(k+.02,.5);b=.25;climb(k+.05,k+1.3,b,[48],[CJ],.9,0);seq([(79,0,1),(77,1,1),(76,2,1),(74,3,1),(72,4,1)],k+.05,b,CL(.055),.05);breath(k+.8,.6,.12);squeak(k+.9,500,.05,.2)
k=T[74];block(k+.32,.08,1000);heart(k+.5,.4);[pluck(m,k+.55+i*.18,.12,0,.35) for i,m in enumerate((45,46))]
[(tuba(m,k+.95+i*.24,.18,.12),block(k+.95+i*.24,.05,900),block(k+1.07+i*.24,.04,1200)) for i,m in enumerate((48,43,48))];ding(84,k+1.70,.05);tuba(36,k+1.70,.22,.13);GT=[]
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
