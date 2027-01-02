import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2436/30;N=int(SR*D);rs=np.random.RandomState(123)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
load('/home/claude/film14/audio/audio.py');load('/home/claude/film16/audio/audio.py');load('/home/claude/film21/audio/audio.py');load('/home/claude/film22/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w23/list0.txt')]+[D]


# ---- new sounds: a hand-clap game for drums, a recorder, a school bell, a goose, thuds of felt
def rec(m,t,d,g=.06,p=.15):
    x=t_(d+.06);f=hz(m)*(1+.004*np.sin(2*np.pi*5.2*x)*np.clip(x*3-.4,0,1))*(1-.03*np.exp(-x*40));ph=2*np.pi*np.cumsum(f)/SR;y=np.sin(ph)+.16*np.sin(2*ph)+.10*np.sin(3*ph)+.05*F(ns(len(x)/SR)[:len(x)],1500,5000);put(mus,fade(y,.025,.06),t,g,p,.3)
def sbell(t,n=7,st=.19,g=.20):   # a swinging bronze bell
    for i in range(n):
        x=t_(1.6);f=659 if i%2 else 622;y=sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*q) for k,a,q in((.5,.5,2.2),(1,1,2.8),(1.19,.5,3.4),(1.5,.45,4),(2.0,.6,4.5),(2.74,.35,6.5),(4.1,.2,10)));put(sfx,fade(y,.002,.3),t+i*st,g*(1 if i%2==0 else .8),-.2,.5)
def goosy(t,g=.3,f=440,d=.30):
    x=t_(d);fr=f*np.interp(x,[0,.06,d*.5,d],[.72,1.15,1.0,.62]);ph=2*np.pi*np.cumsum(fr)/SR;y=np.sign(np.sin(ph))*.6+np.sin(ph*2)*.5+.3*np.sin(ph*3.01);y=F(y,500,1100)*1.3+.7*F(y,1700,2900);put(sfx,fade(y,.012,.06),t,g,.2,.25)
def rattle(t,n=8,g=.1,sp=.5):
    for i in range(n):xyl(76+int(rs.randint(0,16)),t+sp*rs.rand(),g*rs.uniform(.5,1));block(t+sp*rs.rand(),g*.5,900+500*rs.rand())
def felt(t,g=.5):x=t_(.22);put(sfx,F(ns(.22),60,600)*np.exp(-x*22),t,g,0,.15)
def game(t0,t1,b,R,g=1,mel=None,tr=0,ins=None,cl=1):   # clap clap-clap, knee, clap ... with a plucked bass and off-beat chords
    t=t0;i=0;h=b/2
    while t<t1-h*.5:
        r=R[(i//8)%len(R)]
        if i%8 in(0,3,4):bass(r+(0 if i%8!=4 else 7),t,h*.9,.15*g)
        if cl:
            if i%8 in(0,4):drum(t,.26*g,62)
            if i%8 in(2,6):clap(t,.13*g)
            if i%8 in(5,7):clap(t,.07*g)
            if i%8 in(1,3):felt(t,.10*g)
        if i%4==2:[pluck(r+24+k,t,.05*g,.3,.22) for k in(0,4,7)]
        if i%2:shaker(t,.02*g)
        t+=h;i+=1
    if mel:seq(mel,t0,h,ins or(lambda m,t,d,gg:rec(m,t,max(.10,d*.85),.055*g)),.05,tr=tr,end=t1-.05)
TAG=[(79,0,1),(76,1,1),(81,2,1),(79,3,1),(76,4,2),(72,6,1),(74,7,1),(76,8,1),(74,9,1),(72,10,1),(69,11,1),(67,12,3)]   # our own playground tune
TAH=[(72,0,1),(74,1,1),(76,2,2),(79,4,1),(81,5,1),(79,6,2),(76,8,1),(79,9,1),(84,10,2),(83,12,1),(81,13,1),(79,14,2)]
SNK=[(52,0,1),(55,1,1),(54,2,1),(51,3,1),(52,4,3)]
def sneak(t0,t1,st=.2,ms=(40,43,42,39),g=.12):
    t=t0;i=0
    while t<t1-.05:pluck(ms[i%len(ms)],t,g,0,.35);t+=st;i+=1
def crowdk(t0,t1,n=9,g=.05):
    for i in range(n):yelp(t0+rs.rand()*(t1-t0),rs.uniform(520,980),g*rs.uniform(.5,1),.3,rs.uniform(-.8,.8))
X=lambda i:T[i]
def yardbed(a,b,g=.03):bed(T[a],T[b],wind(200,1400),g*.6,.1,.1);birds(T[a],T[b],g*.6,1.0)
B=.34
# ================= hook
yardbed(0,6);sbell(.0,5,.17,.13);crowdk(0,1.3,6,.06);whoosh(0,.6,.35,120,900);game(.02,X(2)-.04,.30,[40,40],1.1,SNK+[(a+24,b+8,c) for a,b,c in SNK]);yelp(.05,620,.10,.6,-.3)
k=X(1);crowdk(k,k+.6,7,.06);run(k,k+.6,.09,.10);[(clap(k+.62+i*.03,.10),popp(k+.64+i*.04,.10,600+40*i)) for i in range(7)]
k=X(2);pad([40,46,51],k,X(3),.10,520,.1,.05);sneak(k+.05,X(3),.24);heart(k+.2,.4);heart(k+.75,.4)
k=X(3);rumble(k,.9,.35);whoosh(k,.45,.4,120,1100);brass(40,k+.25,.6,.11);brass(46,k+.25,.6,.08);[tick(k+.15+i*.155,.35) for i in range(5)];hoho(k+.35,3,.25)
k=X(4);tw(64,k+.05,.5,.08);tw(63,k+.5,.7,.08);squeak(k+.15,700,.05,.2);sneak(k+.05,X(5),.3,(45,44))
k=X(5);whoosh(k,.35,.45);yelp(k+.05,760,.13,.7);brass(40,k+.02,.85,.13);brass(41,k+.02,.85,.10);drum(k+.02,.6,46);roll(k,X(6),.03)
# ================= the school
yardbed(6,13,.035);sbell(X(6)+.02,9,.21,.17);game(X(6)+.45,X(7)-.04,B,[48,53],.7)
game(X(7)+.02,X(8)-.02,B,[48,45,53,43],.95,TAG);[step(X(7)+.1+i*.3,.07) for i in range(7)]
k=X(8);knock(k+.03,.3);kaz(67,k+.15,.35,.05);creak(k+.25,.25,.05)
k=X(9);tuba(43,k+.05,.25,.12);tuba(48,k+.35,.3,.12);z=w('goose',13)-.05;goosy(z,.30);goosy(z+.34,.34,470,.36)
k=X(10);game(k+.02,X(11)-.04,.32,[48,53],1.0,TAH);[(slap(k+.05+i*.45,.16)) for i in range(4)];[step(k+.1+i*.28,.06) for i in range(6)]
k=X(11);[box(m,k+.06+i*.17,.10,.1) for i,m in enumerate((79,76,72,74,76,79,84,83,79,76,72))];pad([60,64,67],k,X(12),.05,1500,.2,.2);popp(k+.5,.1,900);laugh(k+.9,4,720,.05,.2)
k=X(12);slide(k+.12,260,900,.35,.12);popp(k+.38,.4,520);tw(60,k+.5,.6,.08);tw(59,k+.82,.4,.08)
bed(X(13),X(16),wind(160,700),.02);k=X(13);sneak(k+.03,X(15),.22,(52,55,54,51),.10);clock(k,X(15),.07);pad([52,58],k,X(15),.06,700,.1,.1)
k=X(14);whoosh(k,.25,.3);ding(91,k+.12,.06);[squeak(k+.38+i*.13,2300,.012,.06) for i in range(4)]
k=X(15);game(k+.02,X(16)-.05,B,[53,48],.7,[(72,0,2),(76,2,1),(74,3,1),(72,4,2),(69,6,2)]);[cloth(k+.15+i*.26,.15,.07) for i in range(5)]
# ================= today
yardbed(16,20);k=X(16);z=w('bell',22.3);[popp(k+.02+i*.24,.08,500) for i in range(3)];sbell(z,6,.17,.16);crowdk(z+.1,z+.8,8,.06);drum(z,.5,50);run(z+.1,X(17),.09,.08)
k=X(17);choir([72,76,79],k,X(18)-.15,.06,.3,.2);glock(84,k+.35,.05);glock(88,k+.5,.05);whis(79,k+.55,.5,.05)
k=X(18);whoosh(k-.02,.28,.6);slap(k+.24,.8);clap(k+.24,.2);tuba(41,k+.30,.3,.12);tuba(40,k+.7,.7,.14);[pluck(m,k+.55+i*.16,.10,0,.3) for i,m in enumerate((64,63,62,61,60,59))]
k=X(19);rumble(k,.95,.45);pad([38,44,50],k,X(20),.12,500,.05,.05);brass(38,k+.45,.5,.12);yelp(k+.5,700,.10,.45);heart(k+.1,.5);heart(k+.5,.6)
b=.27;k=X(20);game(k+.02,X(21)-.02,b,[45,45,50],1.1,[(76,0,1),(77,1,1),(76,2,1),(74,3,1),(72,4,2),(71,6,1),(72,7,1),(74,8,2),(71,10,1),(69,11,2)],ins=lambda m,t,d,g:xyl(m,t,.09));rattle(k+.1,10,.05,1.6)
k=X(21);z=k+.12;rattle(z,16,.14,.55);[block(z+.25+i*.06,.10,800+90*(i%4)) for i in range(8)];slide(z+.5,500,200,.25,.06)
k=X(22);game(k+.02,X(23),b,[43,48],1.0);goosy(k+.2,.15,400,.2);[cloth(k+.1+i*.2,.15,.10) for i in range(5)];yelp(k+.5,480,.06,.3)
k=X(23);tick(k+.1,.3);tick(k+.4,.3);z=w('no',31.9)-.04;goosy(z-.02,.55,360,.55);slap(z+.03,.9);whoosh(z,.3,.4);yelp(z+.12,800,.10,.5,-.4);boing(z+.1,.14)
k=X(24);z=w('picked',33.1)-.05;whoosh(z-.4,.45,.6,100,900);felt(z,.9);stomp(z,.7);slide(z+.02,240,1100,.6,.12);riser(z,X(25),.10);brass(40,z,.7,.12);crowdk(z,z+.6,6,.05);yelp(z+.05,760,.12,.7)
# ================= up there
bed(X(25),X(34),wind(250,1500),.045,.1,.3)
k=X(25);pad([48,55,60],k,X(27),.07,1200,.2,.2);creak(k+.1,.35,.05,160,240);hoho(k+.1,2,.15)
k=X(26);[pluck(m,k+.05+i*.2,.10,.2,.6) for i,m in enumerate((60,64,67,72,67,64))];crowdk(k+.1,k+1.1,5,.02)
k=X(27);d_=X(28)-k;[(popp(k+.05+i*(d_-.12)/24,.13,420+32*i),pluck(60+i%12,k+.05+i*(d_-.12)/24,.05,0,.12)) for i in range(24)]
k=X(28);popp(k+.08,.35,900);glock(84,k+.1,.08);glock(91,k+.22,.08);glock(96,k+.36,.07)
k=X(29);rip(k,.16,.12)
k=X(30);click(k+.02,.5);whoosh(k-.05,.2,.3);ding(96,k+.04,.05);game(k+.15,X(31)-.05,B,[48,53,43],.75,TAG)
k=X(31);game(k+.02,X(32),b,[45,46],1.0,cl=1);[whis(m,k+.1+i*.16,.15,.05,.4) for i,m in enumerate((79,81,79,76,79,74))]
k=X(32);[brass(m,k+.02+j*.45,.35,.09) for j,m in enumerate((45,46,47,48))];[drum(k+.03+i*.225,.35,54) for i in range(8)];yelp(k+.5,640,.05,.4)
# ================= somebody down there
k=X(33);pad([40,46,52],k,X(36),.10,540,.3,.3);sneak(k+.05,X(35),.24,(40,41,43,41));z=w("wasn't",43.7)-.05;ding(90,z,.07);tw(58,z,1.0,.09);popp(z+.02,.25,300);whoosh(z-.25,.6,.3)
k=X(34);heart(k+.2,.5);heart(k+.75,.5);squeak(k+.5,420,.04,.35);cello(40,k,1.2,.08)
k=X(35);sneak(k+.05,X(36),.2,(45,46,48,46),.12);tuba(45,k+.3,.2,.08);tuba(46,k+.8,.2,.08)
k=X(36);cello(41,k,.95,.09);cello(42,k+.95,.9,.10);riser(k+.2,X(37),.16);[pluck(m,k+.05+i*.17,.12,0,.35) for i,m in enumerate((40,42,43,45,46,48,49,51,52,54))]
k=X(37);z=w('giant',49.9)-.05;[brass(m,z,1.0,.10) for m in(40,46,52)];drum(z,.7,44);boom(z,.6,38,1.3);[squeak(z+.1+i*.14,600+80*(i%2),.06,.12) for i in range(6)]
# ================= caught
k=X(38);[trp(m,k+.03+i*.10,.16,.07) for i,m in enumerate((60,64,67,70,72))];boing(k+.1,.18);whoosh(k,.35,.4);crowdk(k+.2,k+.8,9,.06)
k=X(39);tuba(46,k+.1,.3,.13);tuba(45,k+.5,.3,.13);tuba(40,k+.9,.4,.14);crowdk(k,k+1.1,8,.045);[drip(k+.2+i*.27,.12) for i in range(4)]
k=X(40);yelp(k+.02,720,.06,.5);[(drum(k+.03+i*.2,.28+.03*i,54),clap(k+.13+i*.2,.06)) for i in range(7)];riser(k+.4,X(41),.10)
k=X(41);creak(k+.05,.85,.13,240,720);slide(k+.1,260,760,.75,.09);[snare(k+.05+i*.1,.03+.007*i) for i in range(9)]
k=X(42);z=w('came',56.5)-.02;creak(k,z-k,.16,500,1100);popp(z,.9,360);popp(z+.03,.5,800);boom(z,.5,46,.9);boing(z+.05,.25);slide(z+.05,1200,300,.55,.11);land(z+.42,.5);felt(z+.46,.6);harm(81,z+.1,.6,.05)
k=X(43);tuba(43,k+.15,.35,.12);tuba(42,k+.55,.5,.12);squeak(k+.3,500,.05,.2);squeak(k+.62,460,.05,.2);rumble(k+.75,.7,.4);heart(k+.8,.5);heart(k+1.15,.6)
k=X(44);riser(k,X(45),.14);choir([64,67,71],k+.1,X(45),.07,.4,.1);yelp(k+.15,600,.07,.5,-.2);[drum(k+.03+i*.2,.25+.04*i,56) for i in range(6)];whoosh(k+.1,.5,.25)
k=X(45);whoosh(k+.05,.95,.7,160,2400,.5);choir([64,68,71,76],k+.1,X(46),.09,.3,.02);yelp(k+.15,820,.10,.8);chime(k+.3,(88,92,95),.08,.05)
k=X(46);z=k+.06;slap(z,1.2);clap(z,.5);stomp(z,.6);[trp(m,z+.02,.8,.06) for m in(67,72,76)];trp(79,z+.3,.5,.07);chime(z,(84,88,91,96),.05,.07);crowdk(z+.1,z+.8,8,.06)
# ================= one left over
k=X(47);sbell(k+.02,7,.20,.20);rumble(k+.3,1.0,.2);pad([45,52],k,X(48),.06,700,.2,.1)
yardbed(48,58);k=X(48);game(k+.02,X(49)-.04,.30,[48,53],1.15,TAH);crowdk(k,k+1.1,12,.06);[clap(k+.15+i*.15,.06) for i in range(7)]
k=X(49);z=w('except',65.3)-.1;[pluck(m,k+.06+i*.16,.10,0,.3) for i,m in enumerate((57,60,57,55))];tuba(45,z+.05,.4,.12);tuba(44,z+.5,.6,.13);bed(z,X(50),wind(300,900),.05);cricket1(z+.35,.06)
k=X(50);sneak(k+.05,X(51),.28,(40,43),.14);[creak(k+.12+i*.06,.12,.03,300,420) for i in range(4)];pad([40,47],k,X(52),.08,560,.2,.1)
k=X(51);[stomp(k+.05+i*.27,.35) for i in range(4)];[run(k+.05+i*.27,k+.15+i*.27,.03,.08) for i in range(4)];chatter(k+.2,.8,.06);cello(40,k,1.05,.09)
k=X(52);[(brass(m,k+.10,.7,.09)) for m in(40,47,52)];drum(k+.10,.7,46);[whoosh(k+.05+i*.03,.18,.12) for i in range(5)]
k=X(53);choir([60,64,67],k,X(54),.06,.4,.3);z=w('him',70)-.08;glock(79,k+.1,.05);glock(84,z,.08);squeak(z+.02,520,.05,.25)
k=X(54);pad([48,55,60,64],k,X(56),.09,1400,.3,.3);seq([(67,0,2),(72,2,2),(76,4,3),(74,7,1),(72,8,3)],k+.05,.19,lambda m,t,d,g:vib(m,t,.09),.05);seq([(67,0,2),(72,2,2),(76,4,3),(74,7,1),(72,8,3)],k+.05,.19,lambda m,t,d,g:rec(m,t,d,.03),.05);[drip(k+.6+i*.4,.12) for i in range(3)]
k=X(55);game(k+.02,X(56)-.04,.30,[48,53],1.0,TAG);[slide(k+.1+i*.25,900,500,.22,.05,-.3) for i in range(5)];crowdk(k,k+1.4,12,.055)
# ================= the team
k=X(56);[(drum(k+.03+i*.3,.5,50),clap(k+.18+i*.3,.16)) for i in range(5)];[brass(m,k+.03,1.2,.08) for m in(48,55,60,64)];[trp(m,k+.05+i*.15,.14,.06) for i,m in enumerate((67,67,72,76,72,76,79))];[felt(k+.08+i*.62,.6) for i in range(3)]
k=X(57);game(k+.02,X(58)-.1,.38,[43,43,48],.9,[(67,0,1),(67,1,1),(70,2,2),(67,4,1),(65,5,1),(63,6,2),(62,8,1),(63,9,1),(67,10,3)],ins=lambda m,t,d,g:trp(m,t,max(.1,d*.8),.045));[popp(k+.1+i*.63,.14,300) for i in range(4)];crowdk(k+.2,k+2,6,.03);whoosh(k+.9,.4,.2);slap(k+1.31,.35);rotor(k+1.35,X(58),.04,16)
k=X(58);rumble(k+.1,1.0,.35);whoosh(k+.15,.7,.35,90,700);pad([40,47,52],k,k+1.9,.10,620,.2,.3);sneak(k+.1,k+1.0,.2,(40,43,45,46));ding(95,k+1.12,.08);glock(88,k+1.12,.05);z=k+1.55;[tw(m,z+i*.13,.3 if i<3 else 1.2,.10) for i,m in enumerate((62,64,67,72))];[pluck(m,z+.39,.11,.2,1.0) for m in(48,55,60,64)];goosy(z+.95,.28);crowdk(k+1.9,k+2.6,7,.09);whoosh(k+1.95,.5,.3,120,900);clap(z+.39,.2);drum(z+.39,.5,50);GT=[]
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
