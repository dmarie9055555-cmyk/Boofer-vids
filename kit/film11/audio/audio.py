import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2547/30;N=int(SR*D);rs=np.random.RandomState(31)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/tmp/list.txt')]+[D]
# ---- new sounds for this story
def ringa(t0,t1,g=.10,p=.1):   # twin-bell alarm clock
    x=t_(t1-t0);h=26.;ph=(x*h)%1;k=np.floor(x*h)%2;env=np.exp(-ph*2.2)
    y=(np.sin(2*np.pi*1870*x)+.6*np.sin(2*np.pi*4120*x)+.35*np.sin(2*np.pi*6350*x))*env*(k==0)+(np.sin(2*np.pi*2230*x)+.6*np.sin(2*np.pi*4870*x)+.3*np.sin(2*np.pi*7010*x))*env*(k==1)
    put(sfx,fade(y,.004,.05),t0,g,p,.2)
def snz(t,g=.6):knock(t,g*.6);click(t,g*.5,1800);popp(t+.01,g*.35,240);bell(t,.05*g,1870)
def tt(t0,t1,g=.05,st=.5):   # tick, tock
    t=t0;i=0
    while t<t1-.03:click(t,g,2700 if i%2 else 2050);t+=st;i+=1
def flipS(t,g=.4):[click(t+i*.018,g*.35,1500+i*130) for i in range(6)];knock(t+.12,g);bell(t+.12,.10*g,440)
GVX,_=sf.read('giant.wav')
def giant(t,g=.8,up=1.0,rv=.6):
    from scipy.signal import resample
    x=resample(GVX,int(len(GVX)/up)) if up!=1 else GVX
    y=F(x,45,1500)+.9*F(np.tanh(3*x),40,420);n=len(y);put(sfx,fade(y,.02,.12),t,g,0,rv)
def bleat(t,d=.7,g=.35,f=360):
    x=t_(d);fr=f*np.interp(x/d,[0,.15,1],[.9,1.1,.85])*(1+.05*np.sin(2*np.pi*11*x));ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.6 for k in range(1,16));y=reso(y,850,2.2)+.8*reso(y,1500,3)+.4*reso(y,2700,4);y=y*(.55+.45*np.sin(2*np.pi*11*x));put(sfx,fade(y,.03,.12),t,g,.25,.2)
def toy(t,g=.3):   # squeaky slipper
    for a,b,d,o in((900,1650,.10,0),(1500,850,.13,.11)):x=t_(d);f=a*(b/a)**(x/d);y=np.sin(2*np.pi*np.cumsum(f)/SR);put(sfx,fade(np.tanh(2.2*y),.008,.03),t+o,g,.1,.2)
def slap(t,g=.5):x=t_(.13);put(sfx,F(ns(.13),350,5200)*np.exp(-x*38)+.6*np.sin(2*np.pi*150*x)*np.exp(-x*30),t,g,.1,.15)
def splash(t,g=.25):x=t_(.5);put(sfx,fade(F(ns(.5),700,6500)*np.exp(-x*7)*slow(.5,22,.3),.01,.1),t,g,rs.uniform(-.5,.5),.2)
def vib(m,t,g=.08,p=.15):x=t_(1.6);f=hz(m);y=(np.sin(2*np.pi*f*x)+.18*np.sin(2*np.pi*f*4*x)*np.exp(-x*6))*np.exp(-x*2.6)*(1+.25*np.sin(2*np.pi*5.5*x));put(mus,fade(y,.002,.3),t,g*1.3,p,.45)
def comp(t0,t1,b,R,Ch,g=1,f=marim,sw=0):   # bass on 1, chord on the off-beat
    t=t0;i=0
    while t<t1-.05:
        k=(i//4)%len(R)
        if i%2==0:bass(R[k]+(7 if i%4==2 else 0),t,b*.85,.12*g)
        else:
            for h in Ch[k]:f(h,t,.045*g,.2)
        shaker(t,.018*g);hat(t+b/2+sw,.012*g);i+=1;t+=b
GT=[]

# ================= rooms
bed(0,T[4],wind(90,900),.035);bed(T[4],T[7],wind(150,1300),.018);birds(T[5],T[7],.02,.9);bed(T[8],T[10],wind(150,1300),.018);bed(T[10],T[11],wind(70,600),.06);bed(T[11],T[13],wind(150,1000),.012);birds(T[13],T[15],.02,.7);bed(T[18],T[24],wind(80,900),.05);bed(T[25],T[26],wind(120,1200),.04);bed(T[27],T[30],wind(100,1100),.05);crickets(T[30],T[33],.02);bed(T[36],T[43],wind(60,500),.06);bed(T[47],T[48],wind(150,1300),.03);birds(T[49],T[51],.02,.8);birds(T[51],D,.035,1.1);bed(T[51],D,wind(200,900),.02)
# ================= hook
ringa(0,.42,.10);tt(0,T[1],.10,.25);sub(26,0,T[1],.26,.01,.1);brass(38,0,1.1,.13);brass(44,0,1.1,.11);brass(50,.02,1.0,.07);taiko(0,.9);[taiko(t,.45) for t in(.38,.75,.94)];scream(.05,.7,.045,640);growsnd(.1,.25,45,70,.9)
sn=w('snooze',1)+.12;ringa(T[1],sn,.13,.3);whoosh(sn-.2,.22,.25,500,3000,.7);snz(sn,.9);snore(T[1]+.05,.10);boing(sn+.05,.12)
k=T[2]+.55;stomp(T[2]+.02,.8);stomp(k,1.8);boom(k,1.1,28,1.6);debris(k+.03,14,.6,.12);brass(33,k-.05,.8,.14);brass(39,k-.05,.8,.12);brass(45,k,.7,.08);scream(T[2]+.12,.8,.05,690);whoosh(T[2]+.1,.5,.3,120,1500,.8)
k=T[3];growsnd(k+.05,.32,40,85,.8);creak(k+.1,.5,.12,90,170);sub(23,k,T[4],.24,.05,.1);riser(k,T[4],.10);cello(47,k,.9,.09);cello(53,k+.1,.8,.08)
tt(T[4],T[6],.10,.25);cello(43,T[4],1.0,.07);cello(50,T[4],1.0,.05);[cel(m,T[4]+.1+i*.25,.05) for i,m in enumerate((74,75,74,70))]
k=T[5]+.52;flipS(k,.8);boom(k+.06,.6,38,1.0);brass(41,k+.08,.6,.10);brass(47,k+.08,.6,.09);squeak(k+.25,650,.05,.25)
# ================= how people wake up: tick-tock mallets in C, 140 bpm
b=.214;t0=T[6]+.02;comp(t0,T[10]-.42,b,[36,41,43,36],[(64,67,72),(65,69,72),(65,67,71),(64,67,72)],1.1)
tune=[(79,0,.9),(76,1,.45),(77,1.5,.45),(79,2,.9),(84,3,.9),(81,4,.9),(77,5,.45),(79,5.5,.45),(81,6,1.6),(83,8,.9),(79,9,.45),(81,9.5,.45),(83,10,.9),(86,11,.9),(84,12,1.4),(79,14,.45),(77,14.5,.45),(76,15,.9),(79,16,.9),(76,17,.45),(77,17.5,.45),(79,18,.9),(84,19,.9),(86,20,.9),(84,21,.45),(81,21.5,.45),(77,22,1.6),(83,24,.9),(86,25,.9),(83,26,.9),(79,27,.9),(84,28,2)]
seq(tune,t0,b,clar,.055,end=T[10]-.45);seq(tune,t0,b,C_(xyl),.045,end=T[10]-.45);tt(t0,T[10]-.45,.05,b)
[splash(T[6]+.05+i*.33,.2) for i in range(5)];[boing(T[6]+.25+i*.5,.07) for i in range(3)];slide(T[6]+.4,500,900,.25,.04)
k=w('throws',10)+.05;ringa(T[7],k,.09,0);snore(T[7]+.05,.14);boing(k,.35);creak(k-.02,.2,.15,200,500);whoosh(k+.02,.6,.45,250,2600,.3);scream(k+.08,.95,.07,520);slide(k+.1,1500,500,.95,.09);taiko(k,.5)
ringa(T[8],T[9],.10,0);[knock(T[8]+.03+i*.105,.14) for i in range(19)];bleat(T[8]+.5,.5,.25);[scream(T[8]+.15+i*.9,.6,.035,820+60*i) for i in range(2)];whoosh(T[8],2.0,.16,500,3000,.5)
k=w('cannon',15)+.12;snore(T[9]+.15,.14);snore(T[9]+1.0,.12);x=t_(k-T[9]-.4);put(sfx,F(ns(k-T[9]-.4),3000,9000)*np.linspace(.3,1,len(x)),T[9]+.4,.045,.4,.1);boom(k,1.6,34,1.6);stomp(k,1.5);debris(k+.05,18,.6,.12);slide(k+.03,500,2300,.45,.18);laugh(k+.05,6,700,.08,-.3)
# ================= Gus
sub(22,T[10],T[11],.26,.1,.3);cluster(T[10],T[11],.010,74,.6,.2);cello(41,T[10]+.05,1.2,.10);cello(47,T[10]+.05,1.2,.08);cello(40,T[10]+1.3,1.1,.10);tt(T[10],w('zero',17),.12,.25);k=w('zero',17)+.02;flipS(k,1.0);boom(k+.08,1.0,28,1.8);brass(32,k+.08,.9,.14);brass(38,k+.08,.9,.12);growsnd(T[10]+.4,.22,38,60,1.4);scream(k+.2,.4,.05,600);rumble(T[10]+.3,1.8,.3,110)
pad([50,57,62,65],T[11],T[13],.09,800,.4,.4);[piano(m,T[11]+.1+i*.52,.09) for i,m in enumerate((69,65,62,64,65,62,57,58))];x=t_(2.0);put(sfx,fade(F(ns(2.0),2500,7000),.5,.8),T[11]+.05,.018,0,.2);creak(T[11]+.9,.3,.05,200,300)
k=w('bunny',21)-.02;toy(k+.55,.12);cel(81,k,.06);cel(82,k+.3,.06)
# ================= five more minutes: a sleepy lounge waltz in F
b=.36;t0=T[13]+.02;i=0;t=t0
while t<T[16]-.1:
    k=(i//3)%4;R=[41,46,43,48][k];H=[(64,69,72),(65,69,74),(65,70,74),(64,70,76)][k]
    if i%3==0:bass(R,t,b*1.6,.11)
    else:[vib(h,t,.026,.25) for h in H]
    shaker(t,.012);i+=1;t+=b
seq([(81,0,1.5),(79,2,.9),(77,3,2),(74,5,.9),(76,6,1.6),(74,8,.9),(72,9,1.5),(76,11,.9),(77,12,2)],t0,b,C_(vib),.075,end=T[16]-.15);seq([(69,0,2.5),(67,3,2.5),(65,6,2.5),(64,9,2.5),(65,12,2)],t0,b,clar,.04,end=T[16]-.15)
boing(T[14]+.1,.08);[cloth(T[15]+.1+i*.45,.35,.07) for i in range(3)];chime(T[15]+.2,(84,88,91),.05,.08)
# ================= two
k=w('rang',28)-.1;tt(T[16],k,.10,.25);snore(T[16]+.02,.16);ringa(k,w('pressed',29)+.38,.13,.2);taiko(k,.4)
k=w('pressed',29)+.38;whoosh(k-.18,.2,.22,500,3000,.7);snz(k,1.0);boing(k+.04,.14)
k=T[18]+.40;flipS(k,1.0);stomp(k+.10,2.0);boom(k+.10,1.4,26,2.0);debris(k+.15,24,.8,.16);brass(33,k+.08,.8,.16);brass(39,k+.08,.8,.14);brass(45,k+.08,.7,.09)
k=T[19];creak(k+.02,.25,.12,300,600);whoosh(k,.8,.25,300,1600,.4);cello(43,k+.05,1.4,.10);cello(49,k+.4,1.1,.08);cluster(k+.2,T[20],.008,76,.6,.1);[heart(k+.3+i*.5,.45) for i in range(2)]
k=T[20];choir([50,57,62],k,T[21]+.6,.10,.4,.5);sub(26,k,T[23],.24,.3,.3);brass(38,k+.05,1.4,.10);brass(45,k+.05,1.4,.08);bell(k+.1,.12,147)
cello(38,T[21]+.05,1.7,.10);cello(44,T[21]+.4,1.4,.09);creak(T[21]+.9,.5,.12,80,150);tt(T[21],T[22],.05,.5)
giant(T[22]+.02,1.5,1.0,.6);rumble(T[22],1.3,.5,130);growsnd(T[22]+.02,.25,36,50,1.2);[bell(T[22]+.1+i*.16,.025,1700+200*(i%3)) for i in range(7)];boom(T[22]+.04,.7,30,1.4)
k=T[23];[pluck(m,k+.05+i*.2,.10,-.2) for i,m in enumerate((55,58,54,57,53,56,52))];bsn(43,k+.1,.4,.09);bsn(42,k+.9,.6,.09);[scrape(k+.2+i*.4,.14,.03) for i in range(3)]
# ================= the plan: sneaky, 152 bpm in G minor
b=.197;t0=T[24]+.02;t=t0;i=0;R=[43,43,48,50]
while t<T[27]-.12:
    r=R[(i//8)%4];q=i%8
    if q in(0,3,6):bass(r,t,b*.8,.13)
    if q in(2,4,7):[pluck(h,t,.06,.25) for h in(r+15,r+19)]
    snare(t,.035 if q%4==2 else .012);shaker(t,.018);i+=1;t+=b
seq([(74,0,.8),(79,1,.4),(78,1.5,.4),(79,2,.8),(82,3,.8),(81,4,.8),(79,5,.4),(78,5.5,.4),(75,6,1.4),(72,8,.8),(75,9,.4),(74,9.5,.4),(75,10,.8),(79,11,.8),(78,12,1.5),(74,14,.8),(79,16,.8),(82,17,.8),(81,18,.8),(78,19,.8),(79,20,.8),(74,21,.8),(79,22,1.5)],t0,b,bsn,.10,end=T[27]-.15)
k=T[24];ringa(k,k+.85,.06);creak(k+.5,.2,.08,300,500);clank(k+.96,.45);stomp(k+.97,.7);k=T[25];scrape(k,.6,.14);[step(k+i*.13,.14,150,1500) for i in range(5)];stomp(k+.62,.9);clank(k+.63,.25);tri(k+.7,.06)
k=T[26]+.45;whoosh(k,.2,.2);slap(k+.5,.5);slap(k+.68,.3);[slap(T[26]+1.15+i*.24,.16) for i in range(3)]
k=T[27];wx=t_(1.4);put(sfx,fade(F(ns(1.4),1800,6000),.2,.4),k,.035,0,.2);cel(79,k+.4,.06);cel(78,k+.75,.06);cel(72,k+1.1,.06);sub(25,k+.4,T[29],.18,.4,.1);[click(k+.45+i*.07,.05,3500) for i in range(5)]
k=T[28];pluck(48,k+.12,.14);pluck(47,k+.4,.14);squeak(k+.12,420,.08,.22);tt(k,T[29],.10,.25);knock(k+.12,.3)
k=T[29]+.10;flipS(k,1.0);stomp(k+.20,2.3);boom(k+.20,1.6,24,2.2);debris(k+.25,26,.7,.18);brass(32,k+.18,.7,.17);brass(38,k+.18,.7,.15);brass(44,k+.18,.6,.10);scream(k+.22,.4,.05,650)
# ================= the all-nighter: a brass band in Bb, 144 bpm
b=.208;t0=T[30]+.02;oom(t0,T[35]-.05,b,[46,51,53,46],[(62,65,70),(63,67,70),(60,65,69),(62,65,70)],1.25)
BB=[(70,0,.45),(70,.5,.45),(74,1,.9),(77,2,.9),(82,3,.9),(79,4,.9),(75,5,.45),(77,5.5,.45),(79,6,1.6),(77,8,.45),(77,8.5,.45),(81,9,.9),(84,10,.9),(81,11,.9),(82,12,.9),(77,13,.9),(74,14,1.4),(82,16,.45),(81,16.5,.45),(82,17,.9),(86,18,.9),(82,19,.9),(79,20,.9),(82,21,.45),(81,21.5,.45),(79,22,1.5),(77,24,.9),(81,25,.9),(84,26,.9),(87,27,.9),(86,28,.9),(82,29,.9),(82,31,.9),(82,32,2)]
seq(BB,t0,b,brass,.085,end=T[35]-.05);seq(BB,t0,b,C_(glock),.05,12,end=T[35]-.05);[taiko(t0+i*b*2,.35) for i in range(int((T[35]-t0)/(2*b)))]
snore(T[30]+.75,.12);[cloth(T[30]+.1+i*.25,.2,.07) for i in range(5)];k=T[31];[brass(m,k+.02+j*b*2,.3,.09,(-1)**j*.6) for j in range(3) for m in(70,74,77)];[clash for clash in [hat(k+i*b,.09) for i in range(6)]]
k=w('fish',51)+.02
for i,h in enumerate((-.35,0,.32,.62)):whoosh(k+h-.22,.22,.16,600,3200,.8);slap(k+h,.75);splash(k+h,.12)
laugh(T[32]+.1,6,720,.05,-.4);[laugh(T[33]+.02+i*.18,4,430+80*i,.05,(-1)**i*.5) for i in range(4)];[clap(T[33]+.05+i*.104,.10) for i in range(6)];ringa(T[34],T[35],.075,.3);[clap(T[34]+.1+i*.208,.05) for i in range(7)]
# ================= the goat
k=w('did',55)+.02;ringa(T[35],k,.10,0);slide(T[35]+.02,900,300,k-T[35]-.05,.12);snz(k,1.1);bleat(k+.16,.75,.55);pluck(46,k+.02,.14);pluck(45,k+.3,.14)
k=T[36]+.08;flipS(k,1.1);bell(k+.1,.35,110);boom(k+.1,1.1,26,2.4);sub(22,k,T[37]+.3,.26,.05,.2);brass(34,k+.1,.8,.13);brass(35,k+.1,.8,.12)
# ================= zero
k=T[37];[(click(k+i*.14,.30,900),knock(k+i*.14,.28)) for i in range(8)];slide(k+.02,300,70,1.0,.16);cluster(k,T[40],.012,73,.8,.1);[step(k+.1+i*.11,.08,150,1500,(-1)**i*.6) for i in range(9)]
sub(21,T[38],T[40],.30,.2,.2);k=T[38];rumble(k,1.35,.5,120);creak(k+.1,1.1,.16,70,140);cello(33,k,1.3,.14);cello(39,k,1.3,.12);cello(45,k+.5,.9,.08);[taiko(k+i*.45,.6) for i in range(3)]
k=T[39];pulse(k,T[40],[33,33,36,39,38,41],.165,.14,700);riser(k+.2,T[40]+.05,.26);whoosh(k+.3,1.3,.45,100,1400,.9);brass(33,k+.8,.9,.12);brass(39,k+.8,.9,.11);scream(k+.05,.6,.05,620);[heart(k+.1+i*.3,.4) for i in range(5)]
k=T[40];whoosh(k,.3,.25,150,900,.3);[heart(k+.1+i*.36,.65) for i in range(4)];sub(20,k,T[41],.2,.1,.2)
giant(T[41]+.02,1.3,1.12,.6);rumble(T[41],1.1,.4,130);boom(T[41]+.04,.6,30,1.3)
k=T[42];pad([55,62,67,71],k+.3,T[43]+.35,.08,1200,.8,.2);[cel(m,k+.5+i*.28,.05) for i,m in enumerate((79,83,86,90))];tt(k+.2,T[43],.05,.5)
# ================= mom
k=w('up',66)-.02;boom(T[43]+.05,.5,34,.8);whoosh(k-.3,.4,.4,300,4000,.8);chime(k,(79,83,86,91,95),.09,.03);tri(k,.12);bell(k,.12,784)
b=.24;t0=T[44]+.02;comp(t0,T[47]-.1,b,[43,38,43,38],[(59,62,67),(60,62,66),(59,62,67),(60,62,66)],1.0,pluck);seq([(67,0,.4),(71,1,.4),(74,2,.9),(74,3.5,.4),(76,4,.4),(74,5,.4),(72,6,.9),(69,8,.4),(72,9,.4),(74,10,.9),(78,11.5,.4),(79,12,1.0)],t0,b,bsn,.11,-12,end=T[47]-.1);boing(T[44]+.05,.22);knock(T[44]+.15,.3)
ringa(T[45],T[46],.03,.5);k=w("you're",69)+.10;[slap(k+.05,.12)];pluck(43,w('34' if 0 else 'thirtyfour',69)+.55,.16);bsn(31,w('thirtyfour',69)+.55,.35,.14)
# ================= warm
b=.36;t0=T[47]+.02;prog=[(48,(64,67,72)),(45,(64,69,72)),(41,(65,69,72)),(43,(65,71,74)),(48,(64,67,76)),(41,(65,69,77))]
for i,(r,h) in enumerate(prog):
    a=t0+i*b*3
    if a<T[51]-.3:pad([r+12,*h],a,min(a+b*3+.15,T[51]),.075,1500,.15,.3);bass(r,a,b*2.6,.12);[pluck(h[j%3],a+j*b*.5,.06,.25) for j in range(6) if a+j*b*.5<T[51]-.05]
seq([(79,0,2),(76,2,1),(81,3,2),(79,5,1),(77,6,1),(81,7,1),(84,8,1),(83,9,2.4),(79,12,1),(84,13,1),(88,14,1),(86,15,1),(84,16,2)],t0,b,clar,.06,end=T[51]-.1);seq([(79,0,2),(81,3,2),(77,6,1),(84,8,1),(83,9,2.4),(84,13,1),(88,14,1),(84,16,2)],t0,b,C_(cel),.05,end=T[51]-.1)
snore(T[47]+.2,.10);k=T[48];creak(k+.1,.4,.06,300,420);bellow(k+.25,.05)
[popp(T[49]+.10+j*.15,.22,300+40*(j%5)) for j in range(12)];[boing(T[49]+.36+j*.3,.03) for j in range(6)];popp(T[50]+.1,.25,420);tri(T[50]+1.1,.05)
# ================= the walk to work: whistled, 118 bpm
b=.254;t0=T[51]+.02;kb=w('bunny',82)-.10;comp(t0,kb-.25,b,[41,46,48,41],[(65,69,72),(65,70,74),(64,70,72),(65,69,72)],.95,pluck);seq([(84,0,.9),(81,1,.45),(82,1.5,.45),(84,2,.9),(89,3,1.4),(86,4.5,.45),(82,5,.9),(86,6,1.4),(84,8,.9),(82,9,.45),(79,9.5,.45),(76,10,.9),(82,11,.9),(81,12,1.6),(84,14,.9),(81,15,.45),(82,15.5,.45),(84,16,.9),(82,17,.9)],t0,b,whis,.05,end=kb-.3)
[step(T[51]+.1+i*.29,.12,150,1400) for i in range(7)];crunch(T[51]+.5,.16,5);[munch(T[51]+.7+i*.2,.10) for i in range(5)];[step(T[52]+.05+i*.29,.10,150,1400) for i in range(6)]
k=T[53]+.62;creak(k,.4,.08,180,120);cello(53,k+.05,1.0,.06)
sub(26,kb-.2,D,.16,.3,.4);toy(kb+.05,.55);[cel(m,kb+.05+i*.10,.07) for i,m in enumerate((77,83,78,84))];toy(kb+.95,.40);toy(kb+1.35,.28);cello(41,kb+.1,2.0,.08);cello(47,kb+.1,2.0,.07);[tt(kb+1.0,D-.2,.10,.25)];ringa(D-.42,D-.02,.05)
GT=[(w('rang',28)-.35,w('rang',28)-.1,.3),(T[36]-.12,T[36]+.06,.1),(kb-.26,kb-.02,.12),(T[42]-.05,T[42]+.35,.4)]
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
