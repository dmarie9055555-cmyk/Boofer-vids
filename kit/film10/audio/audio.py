import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2742/30;N=int(SR*D);rs=np.random.RandomState(23)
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

def whis(m,t,d,g=.05,p=.2):   # a whistle
    x=t_(d+.04);f=hz(m)*(1+.006*np.sin(2*np.pi*5.6*x)*np.minimum(1,x*4))*(1-.05*np.exp(-x*30));y=np.sin(2*np.pi*np.cumsum(f)/SR)+.05*F(ns(d+.04),2500,7000);put(mus,fade(y,.02,.05),t,g,p,.4)
def marim(m,t,g=.09,p=0):
    x=t_(.7);f=hz(m);y=np.sin(2*np.pi*f*x)*np.exp(-x*7)+.4*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*20)+.15*np.sin(2*np.pi*f*9.2*x)*np.exp(-x*45);put(mus,fade(y,.001,.1),t,g*1.3,p,.3)
def bass(m,t,d,g=.13):
    x=t_(d+.05);f=hz(m);y=np.sin(2*np.pi*f*x)+.5*np.sin(4*np.pi*f*x)*np.exp(-x*6)+.2*np.sin(6*np.pi*f*x)*np.exp(-x*10);put(mus,fade(y*np.exp(-x*2),.005,.06),t,g,0,.05)
def shaker(t,g=.03):x=t_(.07);put(mus,F(ns(.07),4500,11000)*np.sin(np.pi*x/.07)**1.5,t,g,.35)
def clap(t,g=.10):
    for o in(0,.011,.023):x=t_(.14);put(mus,F(ns(.14),900,3800)*np.exp(-x*38),t+o,g,.1,.3)
def bark(t,g=.5,f=210):
    x=t_(.24);fr=np.interp(x,[0,.05,.24],[f*.8,f*1.7,f*.7]);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.7 for k in range(1,14));y=F(y,350,900)+.7*F(y,1100,1900)+.35*F(ns(.24),500,3000)*np.exp(-x*18);put(sfx,fade(y*np.exp(-x*7),.008,.08),t,g,-.1,.5)
def zip_(t,f0,f1,d=.22,g=.12):slide(t,f0,f1,d,g)
def bub(t,n=6,g=.12):[popp(t+i*.06*rs.uniform(.6,1.3),g*rs.uniform(.4,1),rs.uniform(260,700)) for i in range(n)]
OW=json.load(open('words_old.json'))
def wt(ph,a=0):
    i=next(i for i,x in enumerate(OW) if x[0]>=a);return w(ph,W[i][0])
def reso(x,f,q=6):
    return F(x,max(40,f*(1-1/q)),f*(1+1/q))
def gurg(t,d=1.1,g=.5,f=78,p=0):   # a stomach: wet, wobbling, falling and rising
    x=t_(d);n=int(d*9)+3;wob=np.interp(x*9,np.arange(n),rs.uniform(.65,1.55,n));fr=f*wob*(1+.25*np.sin(np.pi*x/d));ph=2*np.pi*np.cumsum(fr)/SR
    y=sum(np.sin(ph*k)/k**.8 for k in range(1,12));am=.35+.65*np.clip(np.sin(2*np.pi*np.cumsum(np.interp(x*6,np.arange(n),rs.uniform(9,27,n)[:n]))/SR),0,1)
    y=y*am;y=reso(y,230,2.2)+.8*reso(y,520,3)+.35*reso(y,1100,4)+.25*F(ns(d),200,900)*am;put(sfx,fade(y,.05,.18),t,g,p,.25)
def burpS(t,d=.55,g=.6,f=105,p=0,rv=.3):
    x=t_(d);j=np.interp(x*60,np.arange(int(d*60)+3),rs.uniform(.86,1.14,int(d*60)+3));fr=f*np.interp(x/d,[0,.12,.6,1],[.8,1.25,1.0,.62])*j;ph=2*np.pi*np.cumsum(fr)/SR
    y=sum(np.sin(ph*k)/k**.55 for k in range(1,22));rough=.6+.4*np.sign(np.sin(ph*.5));y=y*rough;m=np.interp(x/d,[0,.3,1],[420,720,380])
    y=reso(y,480,1.8)+.9*reso(y,820,2.4)+.35*reso(y,2300,3)+.22*F(ns(d),300,2600)*rough;put(sfx,fade(y,.02,.12),t,g,p,rv)
def fart(t,d=.62,g=.5):
    x=t_(d);fr=np.interp(x/d,[0,.2,.55,.8,1],[150,190,130,175,95])*(1+.05*np.sin(2*np.pi*13*x));ph=2*np.pi*np.cumsum(fr)/SR;y=np.sign(np.sin(ph))*.6+np.sin(ph*2)*.4;fl=np.clip(np.sin(ph*.5)+.4,0,1);y=y*fl;y=F(y,140,1500)+.15*F(ns(d),500,2500)*fl;put(sfx,fade(y*np.interp(x/d,[0,.1,.75,1],[.6,1,.8,.3]),.01,.05),t,g,.15,.2)
def crunch(t,g=.25,n=5):
    for i in range(n):x=t_(.05);put(sfx,F(ns(.05),700,6500)*np.exp(-x*70),t+i*.022*rs.uniform(.5,1.6),g*rs.uniform(.4,1),rs.uniform(-.2,.2),.1)
def munch(t,g=.16):x=t_(.10);put(sfx,fade(F(ns(.10),250,1900)*np.exp(-x*22),.004,.03),t,g,0,.1)
def clank(t,g=.5):
    x=t_(1.3);y=sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in((163,1,7),(391,.8,6),(702,.7,7),(1130,.5,9),(1870,.35,12),(2640,.2,16)));put(sfx,fade(y+.8*F(ns(1.3),150,2500)*np.exp(-x*22),.001,.3),t,g,0,.5)
def xyl(m,t,g=.08,p=.1):x=t_(.4);f=hz(m);y=np.sin(2*np.pi*f*x)*np.exp(-x*14)+.5*np.sin(2*np.pi*f*3.0*x)*np.exp(-x*30);put(mus,fade(y,.001,.05),t,g*1.4,p,.25)
def kaz(m,t,d,g=.05,p=-.2):x=t_(d+.04);f=hz(m)*(1+.012*np.sin(2*np.pi*6*x));ph=2*np.pi*np.cumsum(f)/SR;y=np.tanh(3*np.sin(ph)+1.2*np.sin(2*ph));put(mus,fade(F(y,500,3800),.02,.04),t,g,p,.2)
def tuba(m,t,d,g=.13):x=t_(d+.05);f=hz(m);ph=2*np.pi*f*x;y=np.sin(ph)+.6*np.sin(2*ph)+.3*np.sin(3*ph)+.12*np.sin(4*ph);put(mus,fade(F(y,hi=900)*np.exp(-x*1.5),.015,.06),t,g,0,.12)
def tri(t,g=.05):x=t_(1.2);put(mus,sum(np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,k in((4200,4),(6750,6),(8900,9))),t,g,.4,.5)
def clock(t0,t1,g=.09):
    t=t0;i=0
    while t<t1:click(t,g,2600 if i%2 else 2000);t+=.5;i+=1
def oom(t0,t1,b,R,Ch,g=1,sn=1):
    t=t0;i=0
    while t<t1-.05:
        k=(i//4)%len(R);r=R[k]
        if i%2==0:tuba(r-(5 if i%4==2 else 0),t,b*.8,.12*g)
        else:
            for h in Ch[k]:pluck(h,t,.05*g,.25)
            if sn:snare(t,.045*g)
        shaker(t+b/2,.018*g);i+=1;t+=b
GT=[]
# ================= rooms
bed(0,T[1],wind(200,1400),.012);bed(T[1],T[3],wind(80,700),.05);birds(T[3],T[7],.02,.7);bed(T[7],T[10],wind(80,650),.04)
bed(T[10],T[27],wind(200,1200),.008);birds(T[14],T[18],.010,1.0);bed(T[27],T[28],wind(80,700),.04);bed(T[32],T[38],wind(60,260),.05,.1,.1);bed(T[38],T[40],wind(80,700),.04);bed(T[40],T[43],wind(60,260),.05);bed(T[45],T[46],wind(90,900),.05);bed(T[49],T[51],wind(120,1100),.09);birds(T[55],T[56],.025,.5)
# ================= hook
gurg(0,1.35,.85,74);gurg(.55,.8,.3,110,.3);sub(28,0,T[1],.22,.01,.1);brass(39,0,1.1,.12);brass(45,0,1.1,.10);brass(51,.02,1.0,.07);taiko(0,.9);[taiko(t,.4) for t in(.45,.9,1.12,1.28)];riser(.5,T[1]+.05,.16);[squeak(.1+i*.33,520,.03,.2) for i in range(4)]
k=T[1]+.05;gurg(k,1.15,1.0,38);roar(k,1.15,.35,46);boom(k,.8,30,1.6);brass(34,k,1.0,.15);brass(40,k,1.0,.12);brass(46,k,1.0,.08);scream(k+.15,.8,.05,680);scream(k+.25,.7,.04,540)
k=T[2];creak(k+.02,.35,.16,120,260);whoosh(k+.15,.3,.3,200,1800,.5);bell(k+.32,.10,880);brass(41,k+.36,.6,.12);brass(47,k+.36,.6,.09);brass(53,k+.38,.55,.06);stomp(k+.36,.7);growsnd(k+.42,.12,60,90,.5)
# ================= everybody eats: a wobbly lunch waltz in F, tuba and kazoo
b=.218;t0=T[3]+.02
oom(t0,T[7]-.1,b*2/2,[41,46,48,41],[(65,69,72),(62,65,70),(64,67,70),(65,69,72)])
seq([(72,0,.9),(74,1,.45),(72,1.5,.45),(69,2,.9),(65,3,.9),(70,4,.9),(72,5,.45),(70,5.5,.45),(67,6,1.8),(72,8,.9),(76,9,.45),(74,9.5,.45),(72,10,.9),(70,11,.9),(69,12,.9),(72,13,.9),(77,14,1.8),(77,16,.9),(76,17,.45),(74,17.5,.45),(72,18,.9),(69,19,.9),(70,20,.9),(74,21,.9),(72,22,1.8),(67,24,.9),(69,25,.9),(70,26,.9),(76,27,.9),(77,28,2.5),(72,32,.9),(77,33,1.5)],t0,b,kaz,.045,end=T[7]-.1)
seq([(77,0,.4),(81,2,.4),(84,3,.4),(82,4,.4),(86,6,.4),(79,8,.4),(82,10,.4),(81,12,.4),(84,14,.4),(77,16,.4),(81,18,.4),(82,20,.4),(84,22,.4),(79,24,.4),(82,26,.4),(81,28,.4),(84,30,.4),(89,32,.4)],t0,b,C_(xyl),.05,end=T[7]-.1)
[munch(T[3]+.1+i*.19,.16) for i in range(9)];[step(T[3]+.1+i*.27,.08,150,1500,(-1)**i*.4) for i in range(7)]
growsnd(T[4]+.02,.10,90,130,1.6);bub(T[4]+.4,8,.12);[lick(T[4]+.3+i*.33,.14) for i in range(4)];popp(T[4]+.1,.18,500)
[crunch(T[5]+.12+i*.35,.20,6) for i in range(5)];squeak(T[5]+.5,900,.05,.4);bell(T[5]+.05,.05,1400)
snore(T[6]+.1,.16);snore(T[6]+1.35,.16);[lick(T[6]+.5+i*.30,.10) for i in range(6)];slide(T[6]+.2,300,700,1.6,.03)
# ================= the threat
for i in range(3):stomp(T[7]+.46+i*.71-.25,.95);boom(T[7]+.21+i*.71,.35,34,.7)
sub(23,T[7],T[10]-.1,.24,.1,.4);pulse(T[7],T[8],[35,35,38,41],.21,.11,600);gurg(T[7]+.05,.6,.22,100);brass(35,T[7],1.4,.10);brass(41,T[7],1.4,.08)
slide(T[8]+.02,1300,320,.50,.16);scream(T[8]+.02,.5,.08,760);popp(T[8]+.54,.3,200);creak(T[8]+.55,.2,.18,240,500);clank(T[8]+.76,.7);boom(T[8]+.76,.6,40,1.0);brass(34,T[8]+.76,.6,.12)
for i in range(3):stomp(T[9]+.3+i*.92-.1,.4)
cluster(T[9]+.1,T[10]-.15,.010,75,.5,.2);cello(46,T[9]+.1,1.8,.07);cello(52,T[9]+.9,1.0,.06);[knock(T[9]+.55+i*.17,.10) for i in range(3)];[creak(T[9]+.2+i*.9,.35,.07,180,300) for i in range(2)]
# ================= school: plucked and a bit sneaky, D minor
marim(62,T[10]+.02,.10);marim(57,T[10]+.24,.10);b=.24;t=T[11];i=0
while t<T[17]-.1:
    r=[50,50,46,45][(i//8)%4];q=i%8
    if q%2==0:pluck(r,t,.12,-.2)
    else:pluck(r+12+(3,7,10,7)[q//2],t,.07,.2)
    if q in(2,6):click(t,.05,1800)
    shaker(t,.016);i+=1;t+=b
seq([(74,0,.9),(77,1,.45),(76,1.5,.45),(74,2,.9),(69,3,1.4),(70,5,.45),(74,5.5,.45),(73,6,1.6),(74,8,.9),(77,9,.45),(81,9.5,.45),(79,10,.9),(76,11,1.4),(74,13,.45),(73,13.5,.45),(74,14,1.8),(69,17,.9),(70,18,.9),(74,19,1.6)],T[11],b,clar,.05,end=T[17]-.1)
bell(T[11]+.0,.12,660);[cloth(T[11]+.05+i*.04,.16,.08,rs.uniform(-.6,.6)) for i in range(7)];stomp(T[11]+.38,.5);[click(T[11]+.36+i*.02,.12,1200+rs.rand()*900) for i in range(7)]
x=t_(.35);put(sfx,fade(F(ns(.35),3000,9000),.06,.15),T[12]+.1,.05,0,.2)
[popp(T[13]+.1+i*.028,.10,rs.uniform(250,700)) for i in range(22)];debris(T[13]+.35,16,.5,.12)
[munch(T[14]+.1+i*.17,.18) for i in range(6)];cello(50,T[14]+.05,.9,.06);cloth(T[14]+.2,.3,.12)
creak(T[15]+.3,.5,.08,300,480);tri(T[15]+1.05,.05);glock(86,T[15]+1.05,.05)
for d_ in(0,.64):snare(T[16]+.08+d_,.13);stomp(T[16]+.08+d_,.5);brass(38,T[16]+.08+d_,.25,.09);brass(44,T[16]+.08+d_,.25,.07)
# ================= silence, then the stomach
clock(T[17],T[18]+.6,.10);[x_ for x_ in [cloth(T[17]+.3+i*.55,.4,.05) for i in range(3)]];[click(T[17]+.1+i*.11+rs.rand()*.05,.018,4200) for i in range(15)];cluster(T[17]+.9,T[18]+.75,.005,79,.8,.05)
g1=wt('stomach',27)+.40;gurg(g1,1.25,1.05,72);gurg(g1+.35,.8,.45,118,.35);sub(26,g1,g1+1.2,.22,.05,.2);[knock(g1+.05+i*.065,.10*rs.uniform(.5,1)) for i in range(16)]
[whoosh(T[19]+.03+i*.035,.12,.12,400,3000,.5) for i in range(5)];brass(40,T[19]+.12,.4,.08);brass(46,T[19]+.12,.4,.07);[heart(T[19]+.4+i*.5,.35) for i in range(2)]
slide(T[20]+.15,180,520,.7,.08);rumble(T[20]+.1,1.0,.22,100);bell(T[20]+.75,.05,880);cello(38,T[20],1.0,.08)
g2=wt('answered',32)+.33;gurg(g2,1.25,1.1,36);roar(g2,1.2,.35,44);boom(g2,.9,28,1.8);sub(21,g2,g2+1.2,.28,.02,.3);brass(33,g2,1.1,.14);brass(39,g2,1.1,.11);wings(g2+.3,10,.12)
# ================= eating everything: xylophone panic, 184 bpm
st=.163;t=T[22]+.02;i=0
while t<T[26]-.04:
    r=[52,52,55,57][(i//8)%4];xyl(r+24+(0,3,7,10,12,10,7,3)[i%8],t,.075,(-.3,.3)[i%2]);pluck(r-12+(0,12)[i%2],t,.08)
    if i%2:snare(t,.05)
    if i%4==0:taiko(t,.35)
    i+=1;t+=st
[cloth(T[22]+i*.13,.13,.13,(-1)**i*.4) for i in range(7)];[knock(T[22]+.1+i*.2,.12) for i in range(4)]
[crunch(T[23]+.12+i*.13,.22) for i in range(5)];[crunch(T[24]+.05+i*.055,.17,2) for i in range(13)];[cloth(T[25]+.1+i*.14,.13,.16) for i in range(5)];[munch(T[25]+.6+i*.11,.18) for i in range(4)];popp(T[25]+1.02,.2,300)
g3=wt('again',38)-.05;gurg(g3,1.5,1.25,66);gurg(g3+.2,1.2,.55,120,.4);gurg(g3+.1,1.3,.5,48,-.4);sub(24,g3,g3+1.5,.28,.03,.3);[knock(g3+i*.07,.16*rs.uniform(.5,1)) for i in range(20)];cello(47,T[26],.9,.07);scream(g3+.2,.8,.035,740)
k=wt('soccer',39)-.08;whoosh(k-.5,.5,.4,150,1200,.9);stomp(k,1.7);boom(k,1.1,27,1.8);debris(k+.03,20,.5,.16);brass(33,k,.9,.13);brass(39,k,.9,.10);scream(k+.05,.9,.07,700)
squeak(T[28]+.36,300,.12,.35);squeak(T[28]+.62,420,.07,.22);knock(T[28]+.36,.4);sub(23,T[28],T[30],.20,.2,.1);[heart(T[28]+.6+i*.62,.5) for i in range(5)];cluster(T[28]+.5,T[30]-.05,.008,77,1.0,.05);clock(T[29]+.1,T[30]-.2,.05)
k=T[30];brass(42,k+.05,.5,.12);brass(48,k+.05,.5,.10);snare(k+.05,.14);creak(wt('it was',45),.3,.16,120,260);growsnd(wt('it was',45)+.1,.16,55,90,.6)
k=T[31];debris(k+.05,26,.6,.22);whoosh(k,.5,.45,150,2400,.9);[taiko(k+i*.12,.5) for i in range(6)];slide(k+.45,420,1500,.4,.14);scream(k+.45,.45,.10,800);brass(40,k,.7,.12);brass(46,k,.7,.10)
# ================= in the lunchbox: elevator music, muffled bossa in A
slide(T[32],1400,300,.30,.14);clank(T[32]+.32,.55);popp(T[32]+.33,.3,150);b=.25;t0=T[32]+.62;t=t0;i=0
while t<T[36]+.2:
    r=[45,45,50,40][(i//8)%4];q=i%8
    if q in(0,3,4,7):bass(r+(7 if q in(3,7) else 0),t,b*.9,.10)
    if q in(1,3,6):
        for h in(16,19,23):pluck(r+h,t,.035,.3)
    shaker(t,.022);click(t,.03 if q in(0,3,6) else 0,1500);i+=1;t+=b
seq([(76,0,1.4),(73,1.5,.9),(71,3,.9),(69,4,2.2),(68,7,.9),(69,8,.9),(71,9,1.4),(73,11,2.4),(74,14,.9),(73,15,.9),(71,16,2.0)],t0,b,whis,.035,end=T[36]-.1)
squeak(T[33]+.55,700,.04,.12);[creak(T[34]+.05,.4,.05,200,300)];choir([64,68,71],T[35]+.05,T[36]-.1,.06,.3,.4);tri(T[35]+.35,.06)
for i in range(3):x=t_(1.2);put(sfx,fade(F(np.sign(np.sin(2*np.pi*(170+20*i)*x*(1+.02*np.sin(2*np.pi*3*x)))),300,2500)*slow(1.2,5,.2),.2,.3),T[35]+.1+i*.25,.018,(-.5,0,.5)[i],.1)
k=wt('ate',52);[munch(k+i*.10,.24) for i in range(10)];[lick(k+.05+i*.2,.10) for i in range(5)]
k=wt('burped',53)+.08;gurg(k-.45,.4,.25,90);burpS(k,.75,1.1,96);popp(k,.3,200);[squeak(k+.5+i*.12,500,.03,.1) for i in range(3)]
# ================= he stops
stomp(T[38]+.06,.9);k=T[38]+.42;creak(k,.4,.22,260,120);brass(43,k,.25,.09);brass(42,k+.28,.25,.09);brass(41,k+.56,.5,.09);squeak(k+.05,300,.10,.4)
k=wt('step',56);stomp(k,1.4);boom(k,.7,32,1.2);pluck(52,T[39]+.1,.1);pluck(51,T[39]+.4,.1);creak(T[39]+.2,.5,.10,140,240)
k=T[40]+.07;chime(k,(79,83,86,91),.08,.05);popp(k,.25,500);b=.21;seq([(43,0,.8),(50,1,.8),(43,2,.8),(50,3,.8),(43,4,.8),(50,5,.8),(43,6,.8),(47,7,.8),(48,8,.8),(50,9,.8),(43,10,.8)],T[40]+.1,b,tuba,.10,end=T[43]-.05)
gurg(T[41]+.12,.8,.6,84,.2);growsnd(T[41]+.45,.18,50,80,.5);k=wt('burp',59)+.02;burpS(k,.6,1.0,120,.2);slide(k+.1,900,250,.35,.14);popp(k+.42,.25,180)
b=.29;choir([55,59,62],T[43]+.02,T[44],.08,.2,.2);seq([(67,0,.9),(71,1,.9),(74,2,.9),(79,3,1.6)],T[43]+.05,b,C_(glock),.06);k=T[44]+.02;brass(43,k,.6,.10);brass(50,k,.6,.09);brass(55,k,.6,.08);brass(59,k,.6,.07);taiko(k,.6);chime(k+.1,(83,86,91),.06)
# ================= everybody burp: a proud march in G, 146 bpm
b=.205;t0=T[45]+.02;oom(t0,T[49]-.05,b,[43,48,50,43],[(59,62,67),(60,64,67),(57,60,66),(59,62,67)],1.1)
MM=[(67,0,.9),(67,1,.45),(69,1.5,.45),(71,2,.9),(74,3,.9),(72,4,.9),(76,5,.45),(74,5.5,.45),(72,6,1.6),(74,8,.9),(78,9,.45),(76,9.5,.45),(74,10,.9),(72,11,.9),(71,12,.9),(74,13,.9),(79,14,1.8),(79,16,.9),(78,17,.45),(76,17.5,.45),(74,18,.9),(71,19,.9),(72,20,.9),(76,21,.9),(78,22,.9),(79,23,2)]
seq(MM,t0,b,brass,.09,end=T[49]-.05);seq(MM,t0,b,kaz,.03,12,end=T[49]-.05)
k=wt('burped',64)-.05;[burpS(k+rs.rand()*.2,rs.uniform(.28,.5),.35,rs.uniform(120,230),rs.uniform(-.7,.7)) for i in range(9)]
k=wt('burped',66)-.05;burpS(k,.55,.95,88);popp(k,.3,300);slide(k,500,1500,.25,.10);clank(k+.55,.18)
k=wt('burped',66.9)-.02;burpS(k,.6,.8,132);slide(k+.05,300,1600,.35,.12);snore(T[48]+1.25,.12)
# ================= not enough
k=T[49];roar(k,.8,.25,50);whoosh(k,.8,.35,200,2600,.5);sub(22,k,T[52]+2.0,.24,.1,.1);pulse(k,T[51],[34,34,37,40,39],.18,.12,650);[stomp(k+.1+i*.45,.8) for i in range(5)];brass(34,T[50],1.3,.13);brass(40,T[50],1.3,.10);brass(46,T[50]+.3,1.0,.08);scream(T[50]+.1,1.1,.05,690);rumble(T[50],1.4,.4,120);creak(T[50]+.5,.8,.16,90,170)
rumble(T[51],1.4,.35,110);[step(T[51]+.3+i*.0,.2,150,1500) for i in range(1)];[bell(T[51]+.15+i*.33,.03,1200+i*90) for i in range(4)];cello(43,T[51]+.1,1.2,.09);snare(T[51]+.55,.06)
k=T[52];B_=wt('years',73)+.60
gurg(k+.2,1.7,.55,58);gurg(k+.8,1.2,.55,44,.2);growsnd(k+.6,.25,40,150,B_-k-.6);[snare(B_-.8+i*.066,.03+.012*i) for i in range(12)];riser(k+.8,B_,.30);creak(k+1.1,.7,.12,200,600)
burpS(B_,1.75,2.0,62,0,.6);burpS(B_+.02,1.6,1.1,93,.4,.5);burpS(B_+.04,1.5,.9,47,-.4,.5);boom(B_,1.2,26,2.6);rumble(B_,1.7,.6,140);debris(B_+.35,34,1.2,.25);whoosh(B_+.1,1.3,.55,150,3800,.35);crash_=None
[brass(m_,B_,1.2,.07) for m_ in(31,38,43,50)]
# ================= gone
k=T[54];whoosh(k,.5,.5,300,4000,.3);slide(k+.05,1700,520,1.15,.16);scream(k+.02,.8,.05,300);tri(k+1.32,.14);chime(k+1.30,(91,95,98,103),.08,.03)
b=.205;t0=T[55]+.02;oom(t0,T[56]-.05,b,[43,48,50,43],[(59,62,67),(60,64,67),(57,60,66),(59,62,67)],1.2);seq([m for m in MM if m[1]<11],t0,b,brass,.10,end=T[56]-.05);seq(MM,t0,b,C_(glock),.05,12,end=T[56]-.05);seq(MM,t0,b,whis,.04,12,end=T[56]-.05)
[laugh(T[55]+.1+i*.35,4,420+90*i,.05,(-1)**i*.5) for i in range(5)];creak(T[55]+.02,.3,.12,250,500);[clap(T[55]+.2+i*.205,.08) for i in range(8)]
# the burping choir: the same march, sung with burps
b=.42;t=T[56]-.1+.12;i=0;notes=[43,47,50,55,54]
while t<T[57]-.1:
    f_=hz(notes[i%5]);burpS(t,.26,.55,f_,-.3,.2);burpS(t+.01,.24,.35,f_*1.5,.4,.2);tuba(notes[i%5]-12,t,.3,.12);pluck(notes[i%5]+24,t+.21,.07);i+=1;t+=b
# ================= quiet again
clock(T[57]+.1,T[58]+.3,.10);[click(T[57]+.1+i*.11+rs.rand()*.05,.016,4200) for i in range(18)]
k=wt('farted',82)+.40;fart(k,.62,2.0);squeak(k+.68,480,.06,.14);popp(k+.86,.10,260)
cluster(T[59]+.6,T[60]-.05,.005,80,.6,.05);slide(T[59]+.75,170,430,.7,.06);rumble(T[59]+.75,.9,.14,90);bell(T[59]+1.45,.05,880);creak(T[59]+.6,.25,.05,300,420)
# ================= he is in love
k=T[60]+.02;popp(k+.12,.35,240);boing(k+.14,.22);chime(k+.1,(79,83,86,91,95,98),.07,.045);[pluck(m_,k+.1+i*.05,.09,-.4+i*.1) for i,m_ in enumerate((55,59,62,66,67,71,74,79))];pad([55,59,62,66],k+.05,D,.10,1500,.1,.5)
seq([(78,0,.9),(79,1,1.4),(83,2.5,2.5)],k+.25,.27,lambda m,t,d,g:cello(m-12,t,d,g),.12);[heart(k+.35+i*.5,.35) for i in range(3)];bell(k+.6,.05,880)
GT=[(g1-.12,g1+1.2,.25),(g2-.2,g2,.2),(T[60]-.2,T[60],.05)]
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
