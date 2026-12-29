import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2418/30;N=int(SR*D);rs=np.random.RandomState(77)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
load('/home/claude/film14/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w16/list0.txt')]+[D]

# ---- new sounds: a small kitchen band whose drums are doors (knocks, latches), pizzicato, marimba, clarinet and a kazoo; a giant who clacks like a folding ruler
def clack(t,g=.3,f=700,p=0):x=t_(.10);put(sfx,sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*c) for k,a,c in((1,1,55),(1.62,.6,70),(2.7,.35,95)))+F(ns(.10),900,5000)*np.exp(-x*120)*.6,t,g,p,.18)
def slam(t,g=1.0):knock(t,g*.9);boom(t,g*.55,55,.7);x=t_(.25);put(sfx,F(ns(.25),150,2600)*np.exp(-x*24),t,g*.6,0,.3);clank(t+.05,g*.05);click(t+.07,g*.3,1700)
def latch(t,g=.25):click(t,g,2100);click(t+.05,g*.8,1500);clack(t+.05,g*.5,420)
def hinge(t,d=.4,g=.08,f0=420,f1=700):creak(t,d,g,f0,f1)
def fold(t,n=8,d=.8,g=.28,f0=380,f1=900):[clack(t+d*(i/n)**.85,g*(.8+.2*(i%2)),f0*(f1/f0)**(i/n),(-1)**i*.35) for i in range(n)]
def pant(t,n=4,g=.05,p=-.2):
    for i in range(n):x=t_(.13);put(sfx,fade(F(ns(.13),700+500*(i%2),3800)*np.sin(np.pi*x/.13),.02,.03),t+i*.17,g,p,.05)
def tag(t,g=.04):[tri(t+i*.07,g*(.6+.4*rs.rand())) for i in range(2)]
def paws(t,n,st,g=.10):[clack(t+i*st,g*rs.uniform(.6,1),rs.uniform(900,1300),rs.uniform(-.3,.3)) for i in range(n)]
def nail(t,g=.3):clank(t,g*.28);clack(t,g,520)
def dk(t,g=.10,f=300):x=t_(.09);put(mus,np.sin(2*np.pi*f*x)*np.exp(-x*48)+.5*np.sin(2*np.pi*f*1.7*x)*np.exp(-x*70)+.2*F(ns(.09),500,2500)*np.exp(-x*90),t,g,-.1,.15)
def pz(m,t,g=.1,p=-.15):pluck(m,t,g,p,.45,.45)
def groove(t0,t1,b,R,Ch,g=1,dr=1):   # pizzicato on the beat, marimba off it, a door for a drum
    t=t0;i=0
    while t<t1-b*.4:
        r=R[(i//4)%len(R)];c=Ch[(i//4)%len(Ch)];pz(r+(7 if i%4==2 else 0),t,.13*g);bass(r-12 if r>45 else r,t,b*.7,.06*g)
        for h in c:marim(h,t+b/2,.040*g,.2)
        if dr:
            dk(t,.11*g,(210,330)[i%2]);dk(t+b*.75,.05*g,480);hat(t+b/2,.014*g)
            if i%4==3:dk(t+b*.5,.09*g,390)
        i+=1;t+=b
AM=(57,60,64);E7_=(56,59,62);DM=(57,62,65);FJ=(57,60,65);G_=(55,59,62);C__=(55,60,64)
# ================= rooms
birds(T[1],T[3],.016,1.1);bed(T[1],T[3],wind(200,1200),.010);birds(T[4],T[5],.016,1.1);birds(T[6],T[8],.014,1.2);bed(T[10],T[14],wind(60,240),.030);tt(T[10],T[12]-.2,.045,.42);crickets(T[14],T[16],.016);bed(T[14],T[15],wind(150,900),.03);bed(T[16],T[23],wind(60,240),.026);bed(T[23],T[24],wind(160,900),.022);birds(T[24],T[25],.014,1);birds(T[26],T[27],.012,1);tt(T[28],T[30],.05,.42);bed(T[28],T[30],wind(60,240),.028);bed(T[30],T[34],wind(70,420),.05);crickets(T[37],T[40],.010);crickets(T[43],T[44],.012);crickets(T[55],D,.030);bed(T[55],D,wind(120,700),.018)
# ================= hook
k=0;hinge(.0,.5,.10,300,520);fold(.05,9,1.0,.26,340,820);yelp(.12,430,.10,.45,.3);brass(33,.02,1.3,.12);brass(39,.02,1.3,.09);pant(.5,5,.04)
t0=T[1];b=.24;groove(t0,T[4]-.04,b,[45,44,41,40],[AM,E7_,FJ,E7_],1.0);seq([(69,0,.4),(72,.5,.4),(76,1,.9),(75,2,.4),(76,2.5,1.4),(77,4,.9),(76,5,.4),(72,5.5,.9),(71,7,.9),(68,8,.4),(71,8.5,.4),(74,9,.9),(76,10,1.4),(75,11.5,.4),(76,12,1.2)],t0,b,clar,.055,end=T[4]-.05)
fold(t0+.02,5,.38,.26,420,640);stomp(t0+.42,1.2);boom(t0+.42,.8,30,1.2);[yelp(t0+.2+i*.17,440+90*i,.05,.35,(-1)**i*.5) for i in range(3)]
k=T[2];latch(k+.06,.3);hinge(k+.1,.3,.10,500,900);fold(k+.3,4,.25,.16,700,1000);growsnd(k+.35,.10,60,90,.4)
k=T[3];hinge(k,.25,.12,260,420);growsnd(k+.05,.30,46,80,.9);[clack(k+.1+i*.1,.16,600+40*(i%3)) for i in range(8)];lick(k+.6,.10);brass(33,k,.9,.12);brass(39,k,.9,.09)
# ================= the dog: a bouncy tune in C
b=.21;t0=T[4]+.02;MEL=[(72,0,.45),(76,.5,.45),(79,1,.9),(76,2,.45),(79,2.5,.9),(81,3.5,.45),(79,4,.45),(76,4.5,.45),(74,5,.9),(77,6,.45),(76,6.5,.45),(74,7,.9),(71,8,.45),(74,8.5,.45),(79,9,.9),(77,10,.45),(74,10.5,.9),(72,12,.45),(76,12.5,.45),(79,13,.45),(84,13.5,.9),(79,15,.8)]
groove(t0,T[6]-.03,b,[48,45,50,43],[C__,AM,DM,G_],1.05);seq(MEL,t0,b,kaz,.040,end=T[6]-.05);seq(MEL,t0,b,xyl,.055,end=T[6]-.05)
paws(T[4]+.15,6,.09,.12);latch(T[4]+1.0,.34);hinge(T[4]+1.08,.35,.10,480,860);tag(T[4]+1.3);pant(T[4]+1.45,3,.05)
k=T[5];[hinge(k+.05+i*.22,.2,.05,400+90*i,650+90*i) for i in range(4)];pant(k+.2,8,.05);tag(k+.7,.03);cricket1(k+1.2,.04)
b=.165;t0=T[6]+.02;groove(t0,T[10]-.10,b,[48,45,50,43],[C__,AM,DM,G_],1.25);seq(MEL,t0,b,clar,.055,end=T[7]-.02);seq([(m,a,d) for m,a,d in MEL],T[7]+.02,b,xyl,.06,end=T[10]-.35)
paws(T[6]+.05,18,.085,.13);[step(T[6]+.1+i*.17,.14) for i in range(9)];[latch(T[6]+.2+i*.45,.18) for i in range(3)];tag(T[6]+.6,.03);bark(T[6]+1.1,.14,300)
for q,ph,a in((7,'slam',10.9),(8,'slam',11.9),(9,'slam',13)):
    z=w(ph,a)+(.10,.08,.06)[q-7];slam(z,1.05);growsnd(T[q]+.05,.16,55,80,max(.2,z-T[q]-.1));[clack(T[q]+.05+i*.11,.14,560+60*i) for i in range(4)];hinge(max(T[q],z-.3),.28,.09,380,620)
k=w('slam',13)+.06;clank(k+.1,.10);snoreL=0;creak(k+.45,.25,.06,500,800)
# ================= last night: a sleepy music box, then nothing
seq([(76,0,1),(72,1,1),(69,2,1),(71,3,1),(72,4,1),(64,5,1.5)],T[10]+.05,.27,lambda m,t,d,g:cel(m,t,g),.055,end=T[11]);snore(T[10]+.25,.14);snore(T[10]+1.15,.10);paws(T[10]+.6,6,.17,.06)
k=T[11];pad([45,52,56],k,T[12]+.3,.05,500,.4,.2);latch(k+.78,.26);hinge(k+.82,.5,.09,300,560);glowhum(k+.9,.9,.03,220);tag(k+.3,.02)
k=T[12];pad([33,40,46],k,T[14],.10,500,.1,.2);fold(k+.1,10,1.05,.30,300,760);creak(k+.15,.9,.12,90,200);growsnd(k+.3,.26,40,66,.9);riser(k,T[13],.10)
k=T[13];fold(k,9,.5,.34,420,1100);stomp(k+.1,.8);brass(33,k,.95,.14);brass(39,k,.95,.11);brass(45,k,.95,.09);yelp(k+.38,430,.10,.45,.3)
k=T[14];pad([33,45,52,57,60],k,T[15],.10,900,.15,.2);bell(k+.05,.14,110);bell(k+.75,.10,110);boom(k,.8,28,1.8);cello(45,k,1.2,.08);choir([57,60,64],k,T[15],.05,.2,.2)
k=T[15];[ (fold(k+a,5,.16,.34,900,480),clack(k+a+.17,.4,300),knock(k+a+.17,.35)) for a in(.12,.50,.88)];[pz(m,k+a,.16) for a,m in((.12,57),(.50,53),(.88,50))];xyl(81,k+1.22,.07);xyl(76,k+1.32,.06);popp(k+1.18,.25,500);hinge(k+1.4,.25,.05,600,900)
k=T[16];whoosh(k,.3,.45,200,1800,.8);clack(k+.12,.4,420);stomp(k+.14,.7);bark(k+.25,.30,330);bark(k+.55,.24,360);brass(38,k+.12,.8,.14);brass(44,k+.12,.8,.11);taiko(k+.12,.8);riser(k+.4,T[17]+.2,.10)
k=T[17];fold(k+.05,12,1.1,.30,900,360);[step(k+.3+i*.15,.16) for i in range(6)];bark(k+.7,.12,380);creak(k+.1,.9,.08,200,110);whoosh(k+.2,.9,.25,200,1600,.4)
k=T[18];z=w('door',25.8)+.42;hinge(k+.1,z-k-.12,.10,560,300);latch(z,.42);bell(z+.10,.05,1318);bell(z+.22,.05,1046);[pz(m,k+.1+i*.25,.10) for i,m in enumerate((64,63,64,69))]
cricket1(T[19]+.35,.09);cricket1(T[19]+.75,.07)
# ================= gone
k=T[20];latch(k+.02,.25);hinge(k+.05,.3,.07,320,560);glowhum(k,2.0,.022,110);[piano(m,k+.2+i*.42,.075) for i,m in enumerate((64,60,57,59))]
k=T[21];drip(k+.45,.12);[squeak(k+.1+i*.15,2600+100*(i%2),.012,.13) for i in range(5)]
k=T[22];[piano(m,k+i*.36,.085) for i,m in enumerate((60,57,53,52,57))];cello(45,k,1.8,.09);cello(52,k+.1,1.7,.06);sob(k+.9,.07)
k=T[23];cello(41,k,1.7,.09);cello(48,k,1.7,.06);[piano(m,k+.1+i*.34,.075) for i,m in enumerate((65,64,60,57,56))];cloth(k+.5,.3,.12)
b=.20;t0=T[24]+.02;groove(t0,T[28]-.10,b,[45,41,43,40],[AM,FJ,G_,E7_],1.1);seq([(69,0,.45),(69,.5,.45),(76,1,.9),(74,2,.45),(72,2.5,.45),(71,3,.9),(69,4,.45),(72,4.5,.45),(77,5,.9),(76,6,.45),(72,6.5,.45),(69,7,.9),(71,8,.45),(74,8.5,.45),(79,9,.9),(77,10,.45),(74,10.5,.45),(71,11,.9),(68,12,.45),(71,12.5,.45),(76,13,.9),(74,14,.45),(71,14.5,.45),(68,15,.9),(69,16,.45),(76,17,.45),(81,18,.9)],t0,b,bsn,.075,end=T[28]-.12)
z=T[24]+.06
while z<T[27]+1.2:nail(z,.30);z+=2*np.pi/13
[(popp(T[27]+a+.05,.35,700),squeak(T[27]+a+.06,1500,.09,.12),squeak(T[27]+a+.2,1250,.09,.12)) for a in(.08,.50,.92)]
k=T[28];pad([45,52,57],k,T[30]-.2,.035,500,.5,.4);[cel(m,k+.2+i*.45,.05) for i,m in enumerate((72,76,79,76))];tag(k+.9,.03);sob(k+1.5,.05)
k=w('moved',41);latch(T[29]+.12,.22);[clack(T[29]+.12+i*.08,.12,1200) for i in range(4)];[clack(k+i*.07,.26,1100+90*(i%2)) for i in range(9)];riser(T[29]+.3,T[30],.13);heart(T[29]+.5,.4);heart(T[29]+1.0,.45)
# ================= the giant's house
k=T[30];pad([33,40,45,52],k,T[32],.09,700,.2,.3);choir([57,60,63],k,T[32],.05,.4,.3);[bell(k+.1+i*.9,.07,98) for i in range(3)];[knock(k+.4+i*.33,.14) for i in range(6)];whoosh(T[31],1.2,.35,150,1500,.6)
k=T[32];pz(60,k+.05,.14);pz(64,k+.17,.14);pz(67,k+.29,.14);pant(k+.42,4,.06);tag(k+.35,.05);squeak(k+.10,900,.05,.2)
k=T[33];z=w('doors',46.6);paws(k+.05,5,.07,.14);latch(z-.04,.40);hinge(z,.4,.10,420,900);chime(z+.02,(72,76,79,84,88),.08,.05);pad([48,55,60,64],z,T[34]+.3,.10,2600,.08,.3);bark(z+.42,.24,320);riser(k+.2,z,.10)
# ================= everything opens
k=w('popped',47.8)+.02;slam(k,.8);popp(k,.6,300);chime(k,(79,84,88,91),.08,.04);whoosh(k,.6,.4,300,5000,.3)
b=.19;t0=T[34]+.6;HY=[(72,0,.9),(79,1,.9),(76,2,.45),(79,2.5,.45),(84,3,.9),(81,4,.9),(77,5,.45),(81,5.5,.45),(84,6,.9),(83,7,.9),(79,8,.9),(74,9,.45),(79,9.5,.45),(83,10,.9),(86,11,.9),(84,12,.45),(83,12.5,.45),(84,13,.45),(88,13.5,.9),(84,15,.9)]
groove(t0,T[42]+.35,b,[48,41,43,48],[C__,FJ,G_,C__],1.35);seq(HY,t0,b,trp,.055,end=T[42]+.1);seq([(m,a+16,d) for m,a,d in HY],t0,b,trp,.055,end=T[42]+.1);seq([(m,a+32,d) for m,a,d in HY],t0,b,trp,.055,end=T[42]+.1);seq([(m,a+48,d) for m,a,d in HY],t0,b,trp,.055,end=T[42]+.1);[snare(t0+i*b*2+b,.09) for i in range(int((T[42]-t0)/b/2))]
k=T[35];slam(k+.03,.6);debris(k+.05,10,.4,.16);[clack(k+.06+i*.05,.2,500+60*i) for i in range(6)]
k=T[36];popp(k+.02,.5,250);hinge(k+.02,.2,.07,500,900);bub(k+.05,9,.16);splash(k+.2,.15)
k=T[37];[(latch(k+.02+i*.10,.24),nail(k+.03+i*.10,.24),popp(k+.02+i*.10,.25,300+60*i)) for i in range(7)];debris(k+.2,20,.8,.14)
k=T[38];[haha(k+.1+i*.24,3,380+70*(i%4),.045,.13,(-1)**i*.5) for i in range(8)];[step(k+i*.07,.10,p=(-1)**i*.4) for i in range(26)]
k=T[39];hinge(k,.2,.06,400,700);[cloth(k+.15+i*.12,.15,.08,(-1)**i*.5) for i in range(7)];[step(k+.3+i*.2,.14) for i in range(4)];boing(k+1.0,.07);tri(k+1.05,.05)
k=T[40];[(popp(k+.05+i*.27,.42,260+50*i),slide(k+.08+i*.27,400+60*i,900+60*i,.22,.045),stomp(k+.60+i*.27,.30)) for i in range(6)];[haha(k+.7+i*.3,3,420+40*i,.04,.13,(-1)**i*.5) for i in range(4)]
k=w('biscuit',57.8)-.18;bark(k-.15,.30,300);whoosh(k,.4,.35,300,2400,.7);stomp(k+.42,.5);tag(k+.42,.06);pant(k+.6,5,.06);chime(k+.42,(84,88,91),.06,.06)
# ================= oh no
k=T[42]+.35;slide(k,900,220,.5,.07);pad([44,50,53],k,T[44],.08,600,.1,.1);pant(T[42]+.05,3,.05);growsnd(T[42]+.6,.14,44,60,.5)
k=T[43];[(pz(40+i,k+.10+i*.08,.12),clack(k+.12+i*.08,.12,900+60*i)) for i in range(7)];riser(k,T[44],.18);growsnd(k+.2,.24,40,70,.75)
b=.165;t0=T[44]
for i in range(int((T[49]-.1-t0)/b)):
    t=t0+i*b;R=(33,33,36,32)[(i//8)%4];taiko(t,.50 if i%4==0 else .22);dk(t,.10,(180,300,180,420)[i%4]);bass(R+12,t,b*.8,.11);hat(t+b/2,.02)
    if i%8 in(0,3,6):brass(R+12,t,.22,.12);brass(R+18,t,.22,.10);brass(R+24,t,.22,.07)
k=T[44];[(slam(k+.05+i*.09,.35),fold(k+.08+i*.09,6,.4,.20,400+40*i,1000)) for i in range(7)];stomp(k+.7,1.2);boom(k+.7,1.0,28,1.6);[yelp(k+.2+i*.22,420+70*(i%4),.06,.4,(-1)**i*.5) for i in range(7)];roar(k+.5,1.3,.20,60)
k=T[45];fold(k,8,.35,.34,420,900);whoosh(k,.35,.45,200,1800,.8);clank(k+.05,.12);yelp(k+.25,560,.08,.4,-.4);yelp(k+.45,470,.08,.4,.4)
k=T[46];fold(k,7,.35,.30,500,800);stomp(k+.42,1.6);boom(k+.42,1.2,26,1.7);debris(k+.45,16,.7,.14);yelp(k+.5,610,.08,.4)
k=w('right',65.7)-.05;riser(T[47],k,.18);slam(k,1.1);roar(k+.05,1.4,.34,58);fold(k,10,.35,.30,360,900);yelp(k+.2,400,.10,.6,.3);boom(k,1.1,28,1.5)
k=T[48];[clack(k+.05+i*.12,.16,520+50*(i%3)) for i in range(8)];growsnd(k+.1,.16,50,64,.8)
# the dog thinks. everything stops
k=T[49]+.12;squeak(k+.35,800,.07,.22);tag(k+.40,.05);[tick(k+.05+i*.30,.07) for i in range(4)]
k=T[50];pad([48,55,60,64,67],k,w('closed',71.5),.08,2200,.5,.05);choir([60,64,67,72],k,w('closed',71.5),.06,.5,.05);cello(48,k,1.6,.07);[heart(k+.1+i*.48,.5) for i in range(4)];paws(k+.1,10,.16,.12);riser(k+.6,w('closed',71.5)+.1,.14);[snare(k+.9+i*.10,.03+.012*i) for i in range(14)]
k=w('closed',71.5)+.16;slam(k,1.7);boom(k,1.5,30,2.0);stomp(k,1.4);clank(k+.05,.12);yelp(k-.05,240,.12,.25)
k=T[52];[(slam(k+.17+i*.075,.55),fold(k+.02+i*.075,4,.14,.26,1000,480)) for i in range(7)];taiko(k+.75,.8)
# ================= he can close them now
b=.205;t0=T[53]+.02;groove(t0,T[55]+.75,b,[48,45,50,43],[C__,AM,DM,G_],1.2);seq(MEL,t0,b,clar,.06,end=T[55]+.7);seq(MEL,t0,b,xyl,.055,end=T[55]+.7);seq(MEL,t0,b,kaz,.030,end=T[55]+.7);brass(48,t0,.4,.10);brass(55,t0,.4,.08);chime(t0,(84,88,91,96),.06,.05);pant(T[53]+.1,4,.06);bark(T[53]+.35,.22,310)
slam(T[54]+.40,.45);slam(T[54]+1.22,.45);paws(T[54]+.55,5,.09,.10);tag(T[54]+.7,.04)
[step(T[55]+.1+i*.25,.16) for i in range(4)];k=w('door',76.5)+.22;hinge(k-.28,.27,.10,420,700);slam(k,1.0);GT=[(k-.02,D-.02,.55)]
cricket1(k+.45,.08);cricket1(T[56]+.9,.08);cricket1(T[56]+1.25,.06)
k=T[56]+1.55;latch(k,.34);hinge(k+.04,.65,.16,260,480);growsnd(k+.55,.30,42,60,.8);[clack(k+.6+i*.07,.20,560+50*(i%3)) for i in range(4)];pz(45,k+.55,.22);pz(44,k+.80,.22);brass(33,k+1.0,.45,.14);brass(39,k+1.0,.45,.11)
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
