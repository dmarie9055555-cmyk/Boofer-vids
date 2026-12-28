import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2418/30;N=int(SR*D);rs=np.random.RandomState(47)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w12/list0.txt')]+[D]
# ---- new sounds for this story: a desert band (twangy guitar, banjo, harmonica, whistle, trumpets)
def tw(m,t,d=.9,g=.09,p=-.15,bend=0):   # twangy electric guitar with a slow tremolo
    x=t_(d+.15);f=hz(m)*(1+.004*np.sin(2*np.pi*5.5*x)*np.minimum(1,x*3))*2**(-bend*np.exp(-x*14)/12);ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k+.3*k)*np.exp(-x*(1.6+k*.9))/k**.8*abs(np.sin(k*.55)) for k in range(1,16));y=y*(1-.28*(.5+.5*np.sin(2*np.pi*7*x)));put(mus,fade(F(y,110,5200),.002,.12),t,g*1.1,p,.55)
def banjo(m,t,g=.06,p=.25):pluck(m,t,g,p,.35,.42)
def harm(m,t,d,g=.05,p=.2):   # harmonica
    x=t_(d);f=hz(m)*(1+.007*np.sin(2*np.pi*5.8*x)*np.minimum(1,x*3))*2**(-.35*np.exp(-x*12)/12);ph=2*np.pi*np.cumsum(f)/SR;y=np.tanh(2.2*(np.sin(ph)+.6*np.sin(2*ph)+.35*np.sin(3*ph)+.3*np.sin(4*ph)))+.4*np.tanh(2*np.sin(ph*1.004));put(mus,fade(F(y,420,3600)*(1-.2*(.5+.5*np.sin(2*np.pi*5.8*x))),.03,.10),t,g,p,.45)
def trp(m,t,d,g=.07,p=.1):brass(m,t,d,g,p);brass(m-4,t,d,g*.6,-p)
def jaunt(t0,t1,b,R,Ch,g=1,gal=0):   # boom-chick with rolling banjo; gal = gallop
    t=t0;i=0
    while t<t1-.05:
        k=(i//4)%len(R);r=R[k]
        if i%2==0:bass(r-(5 if i%4==2 else 0),t,b*.85,.13*g)
        else:
            for h in Ch[k]:tw(h,t,.12,.030*g,-.3)
            snare(t,.035*g)
        for j in range(2):banjo(Ch[k][(i*2+j)%3]+12*((i+j)%2),t+j*b/2,.042*g)
        if gal:[knock(t+o*b,.05*g) for o in(0,.5,.75)]
        shaker(t+b/2,.016*g);i+=1;t+=b
def giantow(t,g=.8,d=.75):   # his own voice under the narrator's word: only a huge low vowel
    x=t_(d);fr=np.interp(x,[0,.08,.3,d],[62,88,78,48]);ph=2*np.pi*np.cumsum(fr*(1+.02*np.sin(2*np.pi*19*x)))/SR;y=sum(np.sin(ph*k)/k**.7 for k in range(1,22));y=reso(y,np.float64(520),3)+.6*reso(y,900,4)+.7*F(y,40,220);put(sfx,fade(y,.03,.25),t,g*.5,0,.7)
def yelp(t,f=520,g=.16,d=.28,p=0):   # a short cartoon yelp, no words
    x=t_(d);fr=f*np.interp(x,[0,.05,d],[.8,1.5,.75]);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k for k in range(1,10));put(sfx,fade(F(y,350,3200),.01,.10),t,g,p,.25)
def ouchS(t,g=.6,f=520,p=0):popp(t,g*.7,300);boing(t+.02,g*.28);knock(t,g*.6);bell(t,.05*g,1250);yelp(t+.02,f,g*.22,.26,p)
def land(t,g=1.6):stomp(t,g);boom(t,g*.75,27,1.7);debris(t+.05,16,.7,.13)
def roll(t0,t1,g=.05,f=900):   # skateboard wheels
    d=t1-t0;put(sfx,fade(F(ns(d),f*.5,f*3)*(.6+.4*np.sign(np.sin(2*np.pi*23*t_(d)))),.05,.06),t0,g,0,.1)
def sob(t,g=.10):
    for i in range(3):x=t_(.32);fr=np.interp(x,[0,.1,.32],[95,150,105]);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.8 for k in range(1,12));put(sfx,fade(F(y,90,900),.05,.12),t+i*.42,g,0,.5)
GT=[]

# ================= rooms
bed(0,T[1],wind(70,900),.05);bed(T[1],T[14],wind(180,1200),.018);birds(T[2],T[13],.016,1.3);crickets(T[14],T[16],.022);bed(T[16],T[22],wind(180,1300),.022);birds(T[22],T[23],.02,.6);bed(T[23],T[28],wind(80,900),.075);bed(T[28],T[29],wind(200,900),.05);bed(T[29],T[43],wind(80,800),.055);bed(T[43],T[58],wind(150,900),.02);crickets(T[51],T[55],.010);bed(T[58],D,wind(160,1100),.022);birds(T[58],D,.014,1.4)
# ================= hook
brass(33,0,.55,.16);brass(39,0,.55,.13);brass(45,.02,.5,.09);taiko(0,.9);taiko(.30,.5);sub(24,0,T[1],.26,.01,.1);growsnd(.02,.22,45,70,.5);yelp(.10,430,.10,.35)
k=T[1];whoosh(k+.32,.35,.30,300,2600,.7);slide(k+.02,900,320,.36,.10);k+=.42;poof(k,.5);knock(k,.8);stomp(k,.6);clank(k+.25,.10);[knock(k+.28+i*.16,.10) for i in range(3)]
k=T[2];boing(k+.03,.16);chime(k+.16,(79,83,86,91),.06,.05);tri(k+.2,.06)
[tw(m,T[3]+.02+i*.16,.4,.07) for i,m in enumerate((55,59,62,59,55))];click(T[3]+.2,.06,1800)
k=T[4];ouchS(k+.02,1.1,430);brass(40,k,.6,.13);brass(46,k,.6,.11);taiko(k,.7);splash(k+.25,.22);clank(k+.75,.12)
# ================= pillow town: a desert strut in G, 138 bpm
b=.217;t0=T[5]+.02;jaunt(t0,T[14]-.1,b,[43,43,48,50,43,40,48,50],[(59,62,67),(59,62,67),(60,64,67),(57,62,66),(59,62,67),(59,64,67),(60,64,69),(57,62,66)],1.05)
TN=[(79,0,.9),(83,1,.45),(81,1.5,.45),(79,2,1.4),(74,3.5,.45),(76,4,.9),(79,5,.45),(81,5.5,.45),(83,6,1.7),(84,8,.9),(83,9,.45),(81,9.5,.45),(79,10,.9),(76,11,.9),(78,12,.9),(81,13,.9),(74,14,1.7),(79,16,.9),(83,17,.45),(81,17.5,.45),(79,18,1.4),(83,19.5,.45),(86,20,.9),(83,21,.9),(79,22,1.7),(84,24,.9),(83,25,.45),(81,25.5,.45),(84,26,.9),(81,27,.9),(78,28,.9),(74,29,.9),(79,30,1.7)]
seq(TN,t0,b,whis,.055,end=T[11]-.05);seq([(m-24,a,d) for m,a,d in TN],t0+16*b,b,lambda m,t,d,g:tw(m,t,d,g),.075,end=T[12]-.05)
boing(T[5]+.1,.10);[bell(T[5]+.15+i*.2,.012,2200+200*i) for i in range(4)];k=T[6];[popp(k+.12+i*.25,.10,420) for i in range(4)];brass(41,w('got',6)-.02,.35,.09);brass(42,w('got',6)+.25,.35,.09)
[boing(T[7]+.1+i*.45,.06) for i in range(2)];k=T[8]+.36;poof(k,.55);[boing(k+.02+i*.21,.09/(i+1)) for i in range(3)];[cloth(T[8]+i*.26,.18,.10) for i in range(3)]
k=w('burns',8);x=t_(1.0);put(sfx,fade(F(ns(1.0),3000,9000)*np.exp(-x*2.6),.01,.3),k,.22,.1,.1);tri(k+.02,.03)
k=T[10];ouchS(k+.02,1.0,760,-.1);yelp(k+.35,700,.08,.4);[whoosh(k+.15+i*.12,.1,.05,900,3500) for i in range(5)]
k=T[11];[(knock(k+.05+i*.115,.42),popp(k+.05+i*.115,.12,240+12*(15-i))) for i in range(15)];slide(k,1100,260,1.7,.05)
k=T[12];[tick(k+.25+i*.36,.10) for i in range(6)];[squeak(k+.3+i*.7,500,.02,.2) for i in range(3)]
k=T[13];bark(k+.05,.35,420);yelp(k+.04,900,.12,.45,.1);yelp(k+.42,760,.07,.4,.1);tri(k,.05)
# ================= the bench: harmonica and one guitar
b=.40;t0=T[14]+.02;[tw(m,t0+i*b*.5,.9,.06) for i,m in enumerate((48,55,60,64,45,52,57,60,41))];seq([(76,0,.95),(79,1,.95),(84,2,1.6),(81,4,.95),(79,5,1.6)],t0,b,harm,.05,end=T[16]-.08);pad([48,60,64,67],T[14],T[15]+.1,.05,900,.2,.3);pad([41,57,60,65],T[15],T[16],.05,900,.2,.2);squeak(T[15]+.15,380,.05,.3);pluck(47,T[15]+.75,.10)
# ================= ramps: a gallop, 168 bpm
b=.179;t0=T[16]+.02;jaunt(t0,T[18]+1.05,b,[40,40,45,47],[(59,64,67),(59,64,67),(60,64,69),(59,63,66)],1.2,1);seq([(76,0,.45),(76,.5,.45),(79,1,.9),(83,2,.9),(81,3,.45),(79,3.5,.45),(76,4,1.4),(79,5.5,.45),(81,6,.9),(84,7,.9),(83,8,.45),(83,8.5,.45),(86,9,.9),(88,10,1.4),(84,11.5,.45),(83,12,.9),(79,13,.9),(81,14,.9),(83,15,2)],t0,b,lambda m,t,d,g:tw(m-12,t,d,g,.1,1),.10,end=T[18]+1.0)
roll(T[16],T[16]+.62,.11);knock(T[16]+.62,.3);whoosh(T[16]+.75,.35,.25,400,2600);yelp(T[16]+.62,430,.07,.2)
roll(T[17],T[17]+.58,.13,700);whoosh(T[17]+.75,.5,.35,300,2400);scream(T[17]+.3,.6,.035,560)
roll(T[18]+.1,T[18]+.9,.07,1200);bed(T[18],T[19],wind(200,1600),.05,.05,.05);k=T[19];whoosh(k+.32,.5,.5,200,2000,.8);slide(k,1500,380,T[20]-k,.16);scream(k,.42,.04,600)
k=T[20];poof(k+.02,.9);boom(k,.7,40,.8);boing(k+.1,.18);[poof(k+.15+i*.12,.12) for i in range(4)];chime(k+.15,(79,83,86),.05,.05);[cel(m,k+.3+i*.09,.035) for i,m in enumerate((91,88,91,86,88))]
k=T[21];whoosh(k+.4,.9,.35,250,2200,.35);slide(k+.05,500,2400,1.3,.11);[click(k+.1+i*.13,.05,1900) for i in range(9)];tri(T[22]-.42,.10);cel(98,T[22]-.42,.06);[tw(m,k+.35+i*.27,.6,.06) for i,m in enumerate((64,59,55,52,47))]
# ================= he comes
k=T[22];pad([45,52,57],k,T[23],.05,700,.1,.1);[(boom(k+a,g_,28,.9),clank(k+a+.03,.12)) for a,g_ in((.42,.55),(1.02 if T[23]-k>1.05 else .69,.8))];cello(45,k+.45,.5,.09);cello(46,k+.45,.5,.07)
k=T[23];brass(33,k,.8,.15);brass(39,k,.8,.13);riser(k,k+.75,.20);scream(k+.05,.7,.05,640);[scream(k+.9+i*.2,.4,.03,560+70*i) for i in range(3)];whoosh(k+.72,.6,.5,100,900,.95);land(k+.75,2.2);brass(28,k+.75,.85,.18);brass(34,k+.75,.85,.15);brass(40,k+.75,.85,.12);[step(k+.1+i*.09,.10,150,1500,(-1)**i*.6) for i in range(14)]
def dread(t0,t1,b,g=1):   # heavy limping march: one strong beat, one missing
    t=t0;i=0;R=[33,33,36,32]
    while t<t1-.05:
        r=R[(i//3)%4]
        if i%3==0:cello(r,t,b*1.6,.14*g);cello(r+12,t,b*1.6,.10*g);drum(t,.55*g)
        elif i%3==1:tw(r+24,t,.4,.08*g);tw(r+27,t,.4,.06*g)
        else:tw(r+30,t,.3,.07*g)
        t+=b;i+=1
dread(T[24]+.02,T[27]-.1,.27);land(T[24]+.35,1.3);land(T[24]+1.15,1.2);k=T[25]+.34;land(k,2.1);land(k+.82,1.4);[scream(T[25]+.1+i*.3,.5,.035,580+80*i,(-1)**i*.5) if 0 else scream(T[25]+.1+i*.3,.5,.035,580+80*i) for i in range(3)]
k=w('landed',32)+.02;whoosh(k-.02,.45,.4,100,1200,.95);land(k,2.0);k=w('ow',33)-.06;giantow(k+.03,1.0,.42);rumble(k,.45,.4,130)
sub(26,T[27],T[28],.22,.1,.2);boom(T[27]+.65,.6,30,1.0);cello(45,T[27]+.05,1.2,.08);cello(48,T[27]+.05,1.2,.06);[heart(T[27]+.2+i*.5,.35) for i in range(2)]
pad([45,57,60,64],T[28],T[29]+.1,.06,900,.3,.4);seq([(76,0,1.3),(72,1.4,.6),(74,2,.9),(69,3,2.2)],T[28]+.1,.38,harm,.055)
k=T[29];pluck(48,k+.35,.12);pluck(43,k+.6,.12);squeak(k+.4,620,.05,.2)
# ================= grabbed
k=w('grabbed',39)+.15;riser(T[30],k,.22);whoosh(k-.02,.45,.6,150,1800,.9);stomp(k,1.2);yelp(k+.05,820,.10,.3);brass(33,k,.6,.16);brass(39,k,.6,.14);creak(k,.4,.10,90,170);whoosh(k+.4,.4,.3,200,1200)
pulse(T[31],T[33]-.1,[33,33,36,33,38,36],.17,.13,620);[drum(T[31]+i*.68,.4) for i in range(4)];cello(45,T[31]+.1,1.3,.08);cello(51,T[31]+.1,1.3,.07);bed(T[31],T[33],wind(150,1300),.06,.1,.1);scream(T[31]+.2,.6,.04,520);[tw(m,T[32]+.25+i*.34,.4,.05) for i,m in enumerate((57,60,63,60))]
k=T[33];pluck(45,k+.1,.14);pluck(44,k+.42,.14);bsn(33,k+.75,.4,.11);squeak(k+.1,300,.04,.4)
# ================= the foot
b=.27;[pluck(m,T[34]+.05+i*b,.07,.2) for i,m in enumerate((57,60,64,62,60,63,66,64,63,66,69,68)) if T[34]+.05+i*b<T[37]-.05];[bass(m,T[34]+.05+i*b*2,b*1.4,.11) for i,m in enumerate((45,44,43,42,41,40))];[(heart(T[35]+.05+i*.45,.4)) for i in range(5)];riser(T[36]+.2,T[37],.12)
k=T[37];brass(43,k,.6,.13);brass(49,k,.6,.12);trp(67,k,.5,.07);taiko(k,.7);clank(k+.03,.30);bell(k+.02,.10,880);roll(k+.1,k+.5,.04,1500)
k=T[38]+.36;whoosh(k+.15,.5,.45,250,2400,.6);[tw(m,T[38]+.05+i*.10,.3,.08) for i,m in enumerate((52,55,59,64))];slide(k,1300,360,T[39]+.36-k,.13);scream(T[38]+.5,.8,.04,480)
k=T[39]+.40;poof(k,.8);knock(k,.6);boom(k,.6,38,.7);k=T[40];ouchS(k+.02,.45,300);[cel(m,k+.12+i*.10,.03) for i,m in enumerate((91,88,91))]
b=.179;jaunt(T[41]+.02,T[42]+.36,b,[40,45],[(59,64,67),(60,64,69)],1.1,1);[step(T[41]+.05+i*.13,.12,150,1500) for i in range(6)];k=T[42]+.42;creak(T[42],.4,.13,240,700);popp(k,1.0,260);popp(k+.02,.6,520);tri(k+.02,.09);chime(k+.05,(79,83,86,91,95),.07,.045);boing(k+.05,.15);giantow(k+.05,.35,.5)
# ================= the hug: a slow waltz for guitar, harmonica and strings
b=.36;t0=T[43]+.02;PR_=[(45,(57,60,64)),(41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62)),(48,(55,60,64))]
for i,(r,h) in enumerate(PR_):
    a=t0+i*b*3
    if a<T[46]+.3:pad([r+12,*[m+0 for m in h]],a,min(a+b*3+.2,T[46]+.6),.075,1300,.2,.3);bass(r,a,b*2.5,.11);[tw(h[j%3]+(12 if j==4 else 0),a+j*b*.5,.6,.045,.2) for j in range(1,6) if a+j*b*.5<T[46]+.4]
seq([(76,0,2),(74,2,1),(72,3,2),(69,5,1),(72,6,1),(76,7,1),(79,8,1),(74,9,2.4),(79,12,1),(84,13,2.5)],t0,b,harm,.052,end=T[46]+.6);seq([(64,0,2.6),(60,3,2.6),(64,6,2.6),(62,9,2.6),(67,12,2.5)],t0,b,cello,.07,end=T[46]+.6)
sob(T[43]+.25,.13);sob(T[44]+.4,.09);[drip(T[43]+.5+i*.21,.07,(-1)**i*.5) for i in range(12)];[splash(T[44]+.2+i*.4,.08) for i in range(5)]
k=T[46];cloth(k,.4,.12);chime(k+.1,(84,88,91),.05,.09);k=T[47];[click(k+.05+i*.05,.09,3600) for i in range(9)];pluck(50,k+.35,.10);pluck(49,k+.7,.11);riser(k+.5,T[48],.10)
# ================= ow ow ow
for i,(k,m) in enumerate(((T[48],40),(T[49],42),(T[50],44))):ouchS(k+.05,1.1,[430,520,620][i]);brass(m,k+.04,.45,.15);brass(m+6,k+.04,.45,.12);trp(m+24,k+.04,.35,.06);taiko(k+.04,.8)
k=T[50]+.62;[cel(m,k+i*.09,.03) for i,m in enumerate((88,86))]
k=T[51];[whoosh(k+.12+i*.05,.12,.06,700,3000) for i in range(6)];[tick(k+.45+i*.36,.12) for i in range(3)];squeak(k+.5,420,.03,.3)
# ================= it was you
pad([41,57,60,64],T[52],T[53]+.2,.06,900,.4,.3);[piano(m,T[52]+.15+i*.36,.075) for i,m in enumerate((72,69,64,67,65,64,60))]
pad([48,55,60,64],T[54]-.1,T[55],.075,1300,.4,.2);[tw(m,T[54]+.05+i*.27,.9,.05,.15) for i,m in enumerate((48,55,60,64,67,64,72))];cello(60,T[54]+.1,1.7,.09);cello(64,T[54]+.5,1.3,.08);harm(76,T[54]+.95,.95,.045);ouchS(T[54]+1.05,.18,300)
# ================= everybody: the strut comes back with trumpets
b=.217;t0=T[55]+.02;oom(t0,T[57]+.85,b,[48,43,53,55],[(60,64,67),(59,62,67),(60,65,69),(59,62,67)],1.2);jaunt(t0,T[57]+.85,b,[48,43,53,55],[(60,64,67),(59,62,67),(60,65,69),(59,62,67)],.8)
seq([(72,0,.45),(76,.5,.45),(79,1,.9),(84,2,1.4),(83,3.5,.45),(81,4,.9),(79,5,.45),(81,5.5,.45),(83,6,.9),(86,7,.9),(84,8,.9),(81,9,.45),(79,9.5,.45),(77,10,.9),(81,11,.9),(79,12,1.4)],t0,b,trp,.075,end=T[57]+.80);[step(T[55]+.05+i*.07,.09,150,1500,(-1)**i*.7) for i in range(9)];[cloth(T[55]+.6+i*.07,.2,.08) for i in range(4)]
k=T[56];slide(k,400,1500,.35,.10);popp(k+.22,.7,300);chime(k+.24,(84,88,91,96,100),.08,.05);tri(k+.26,.09)
k=w('ow',70)-.03;[ouchS(k+o,.7,f,p) for o,f,p in((0,430,-.5),(.07,560,.4),(.03,680,-.2),(.12,380,.2),(.05,760,.6))];taiko(k,.7);brass(43,k,.5,.12);brass(49,k,.5,.10)
# ================= home: the whistled strut, slower
b=.26;t0=T[58]+.04;kk=w('toe',72)+.02;jaunt(t0,kk-.12,b,[43,48],[(59,62,67),(60,64,67)],.9);seq(TN[:9],t0,b,whis,.06,end=kk-.1);[stomp(T[58]+a,.35) for a in(.1,.70)]
stomp(kk,2.4);boom(kk,1.7,24,2.4);debris(kk+.05,40,1.1,.20);brass(31,kk,.9,.16);brass(37,kk,.9,.14);rumble(kk+.05,1.0,.5,120)
k=T[60];pluck(55,k+.18,.10);pluck(59,k+.42,.10);[whis(m,k+.75+i*.2,.18,.05) for i,m in enumerate((79,83,86))]
k=w('ow',76)-.05;[tw(m,T[61]+.05+i*.17,.4,.06) for i,m in enumerate((55,59,62)) if T[61]+.05+i*.17<k-.1];ouchS(k+.04,1.3,860);brass(43,k+.02,.6,.14);brass(49,k+.02,.6,.12);trp(73,k+.02,.4,.06);taiko(k,.8)
k=T[62];[boing(k+.1+i*.74,.05) for i in range(2)];b=.24;t0=w('feel',78)+.34;pluck(43,k+.45,.09);pluck(47,k+.75,.09);pluck(50,k+1.05,.09)
[(bass(r,t0+i*b,b,.13),[tw(h,t0+i*b,.3,.05) for h in c]) for i,(r,c) in enumerate(((43,(59,62,67)),(50,(60,62,66)),(43,(59,62,67))))];seq([(79,0,.45),(83,.5,.45),(86,1,.9),(91,2,2.2)],t0,b,whis,.07);tw(43,t0+2*b,1.5,.10);tri(t0+2*b,.08);click(t0+.1,.05,2000)
GT=[(w('say',15)-.05,T[13]-.02,.30),(T[50]+.75,T[52]+.1,.5),(kk-.12,kk-.01,.05)]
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
