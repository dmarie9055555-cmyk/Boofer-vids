import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2727/30;N=int(SR*D);rs=np.random.RandomState(11)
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
wt=lambda ph,a=0:w(ph,a)
TH=[(74,0,1),(79,1,1),(83,2,1.5),(81,3.5,.5),(79,4,1),(76,5,1),(74,6,2),(72,8,1),(76,9,1),(79,10,1.5),(78,11.5,.5),(74,12,1),(76,13,1),(79,14,2)]
CH=[43,40,36,38]   # G Em C D, four beats each
# ================= ambience
bed(0,T[3],wind(90,700),.05,.0,.2);birds(T[3],T[8],.022,.7);bed(T[3],T[8],wind(200,1300),.015)
bed(T[8],T[15],wind(80,560),.055,.3,.3);birds(T[15],T[17],.02,.8);crickets(T[17],T[22],.012)
bed(T[22],T[34],wind(80,700),.045,.2,.2);bed(T[35],T[49],wind(90,800),.05,.1,.2);bed(T[49],T[55],wind(120,1000),.055,.2,.2);bed(T[55],T[61],wind(100,900),.05,.2,.2)
birds(T[61],T[63],.03,.5);crickets(T[63],D,.016)
# ================= hook
taiko(0,1.0);sub(28,0,T[3],.24,.01,.3);brass(40,0,1.1,.13);brass(47,0,1.1,.10);brass(53,0,1.0,.08);scream(.04,.9,.06,640);roar(.05,1.0,.2,52);whoosh(.35,.8,.3,200,3000,.6)
pulse(0,T[2],[40,40,43,40],.16,.11,620);[taiko(t,.5) for t in(.48,.96,1.44,1.92,2.4)];riser(1.6,T[2]+.2,.15)
[tick(T[1]+.1+i*.12,.05+.006*i) for i in range(9)];growsnd(T[1]+.35,.10,300,120,.25);growsnd(T[1]+.8,.10,300,110,.25);chime(T[1]+.35,(88,85),.05,.07)
for i,q in enumerate((.05,.17,.29,.41)):shrink(T[2]+q,.13,1100-160*i,260)
k=T[2]+.41;boom(k,.6,36,1.2);c=T[2]+.41+.46;click(c,.35,1500);knock(c,.25);click(c+.36,.2,1700)
# ================= nice to theirs: a sunny strut in C
b=.232;t0=T[3]+.02;i=0;t=t0;R=[48,45,41,43]
while t<T[8]-.1:
    r=R[(i//8)%4];q=i%8
    if q in(0,3,4,6):bass(r+(7 if q==3 else 12 if q==6 else 0),t,b*.8,.12)
    if q%2==1:
        for h in(16,19,24):pluck(r+h,t,.045,.3)
    if q in(2,6):clap(t,.05)
    shaker(t,.02+.012*(q%2));i+=1;t+=b
mel=[(76,0,.8),(79,1,.8),(84,2,1.6),(83,4,.4),(81,4.5,.4),(79,5,.9),(76,6,1.6),(77,8,.8),(81,9,.8),(84,10,.8),(81,11,.8),(79,12,1.8),(76,14.5,.4),(74,15,.8),(72,16,.8),(76,17,.8),(81,18,1.6),(79,20,.4),(77,20.5,.4),(76,21,.8),(74,22,1.6),(74,24,.8),(77,25,.8),(83,26,.8),(79,27,.8),(84,28,2.4),(79,32,.4),(81,32.5,.4),(84,33,.8),(88,34,1.6),(86,36,.8),(84,37,1.4)]
seq(mel,t0,b,whis,.05,end=T[8]-.05);seq(mel,t0,b,C_(marim),.045,-12,end=T[8]-.05)
[step(T[3]+.1+i*.24,.08,150,1500,(-1)**i*.4) for i in range(8)]
dn=wt('donut')-.1;slide(dn-.1,900,380,.28,.12);popp(dn+.18,.26,300);chime(dn+.2,(88,93),.05,.06)
creak(T[5]+.05,.5,.10,240,420);[step(T[5]+.5+i*.22,.14,120,1300,.3) for i in range(6)];bell(T[5]+.15,.06,520)
for i in range(4):knock(T[6]+.40+i*.44,.30);squeak(T[6]+.44+i*.44,620-40*i,.06,.13)
[click(T[7]+.1+i*.12,.09,3200+400*(i%2)) for i in range(15)];cloth(T[7]+.2,.35,.18);slide(T[7]+.2,400,900,.3,.08)
# ================= sunset
bell(T[8]+.02,.34,104);bell(T[9]+.1,.26,104);sub(23,T[8],T[15],.22,.4,.3);choir([35,42,47,50],T[8],T[10]+.1,.07,.4,.4);cluster(T[8]+.3,T[15],.008,76,1,.3);rumble(T[8],1.6,.35,100)
pulse(T[8],T[13],[35,35,38,35,35,41,40,38],.21,.09,500);[stomp(T[9]+.05+i*.5,.8) for i in range(2)];brass(35,T[9],1.0,.13);brass(42,T[9],1.0,.10);brass(48,T[9]+.05,.9,.07);scream(T[9]+.1,.9,.05,700);scream(T[9]+.2,.8,.03,560)
for i in range(16):chatter(T[10]+.1+rs.rand()*1.8,.15,.035)
choir([47,50,54],T[10],T[12],.05,.5,.5);[squeak(T[10]+.2+i*.28,300+60*(i%3),.03,.2) for i in range(7)]
creak(T[11]+.1,.8,.14,80,140);groan(T[11]+.1,1.2,44,52,.13);cello(47,T[11],1.9,.07);cello(53,T[11]+.9,1.1,.06);pad([35,47,50,53],T[12],T[13]+.1,.06,500,.4,.3);groan(T[12]+.1,1.5,38,46,.12)
whoosh(T[13]+1.0,1.6,.16,150,1200,.7);creak(T[13]+.3,1.5,.10,120,260);seq([(59,0,1),(62,1,1),(66,2,1),(65,3,2)],T[13]+.05,.40,cello,.07);riser(T[13]+.6,T[14]+.1,.12);brass(35,T[14],1.1,.12);brass(41,T[14],1.1,.09);brass(47,T[14],1.1,.07);[creak(T[14]+.1+i*.3,.25,.09,160,330) for i in range(3)];boom(T[14],.6,30,1.4)
# ================= we were not nice
b=.21;t=T[15]+.02;i=0
while t<T[17]-.05:
    q=i%8;r=[45,45,48,43][(i//4)%4]
    if q in(0,3,5,6):bass(r,t,b*.7,.15)
    if q in(2,6):snare(t,.09);clap(t,.05)
    if q in(0,4):taiko(t,.35)
    hat(t,.03);i+=1;t+=b
seq([(69,0,.5),(72,1,.4),(69,1.5,.4),(67,2.5,.9),(64,4,.5),(67,5,.4),(69,6,1.5),(72,8,.5),(74,8.7,.5)],T[15]+.02,b,clar,.06,end=T[17]-.1)
m=wt('mud',26);slide(T[16]+.05,420,900,.3,.10);water(m-.05,.5,.40,200,3800);boom(m-.03,.5,60,.6);bub(m+.1,7,.16)
click(T[17]+.75,.25,2400);[cel(x_,T[17]+.15+i_*.3,.05) for i_,x_ in enumerate((74,71,67,62))];cloth(T[17]+.05,.4,.14)
# ================= when we were little: their tune
b=.27;seq(TH,T[18]+.05,b,C_(cel),.085,end=T[20]-.05);seq(TH,T[18]+.05,b,C_(marim),.03,-12,end=T[20]-.05);pad([43,55,59,62],T[18],T[19]-.1,.05,1500,.3,.3);pad([40,52,55,59],T[19]-.2,T[20],.05,1500,.2,.2)
d_=wt('dogs',29);bark(d_+.05,.18,330);bark(d_+.35,.18,360);laugh(T[18]+1.7,4,680,.05,-.3);wings(T[19]+.05,6,.10);laugh(T[19]+.15,3,720,.05,-.3)
poof(T[20]+.18,.22);slide(T[20]+.1,700,300,.35,.08);h_=wt('headphones',32)-.05;popp(h_+.1,.25,240);knock(h_+.1,.15)
t=h_+.15;i=0
while t<T[22]-.1:
    bass([45,45,43,48][i%4],t,.13,.09);hat(t,.02);hat(t+.12,.02)
    if i%2:snare(t,.05)
    i+=1;t+=.24
# ================= he comes to our house
t=T[22];i=0
while t<T[24]:
    hat(t,.014);bass([45,45,43,48][i%4],t,.12,.035);i+=1;t+=.24
sub(23,T[22],T[26]-.15,.26,.4,.1);choir([35,42,47],T[22],T[24],.07,.6,.4);stomp(T[22]+.25,.7);stomp(T[23]+.02,1.2);boom(T[23],.7,28,1.8);brass(35,T[23],1.1,.12);brass(41,T[23],1.1,.09);groan(T[23]+.4,1.1,50,42,.15)
creak(T[24]+.05,1.0,.15,90,160);cello(47,T[24],1.5,.08);cello(53,T[24]+.6,1.0,.07);cluster(T[24]+.2,T[26]-.2,.011,77,.8,.15);[heart(T[24]+.2+i*.62,.4) for i in range(4)]
k=T[25]+.98;chime(k,(83,86,90,95),.06,.05);glowhum(k-.1,.5,.10,196)
# ================= I'm the shadow
popp(T[26]+.12,.35,220);slide(T[26]+.1,240,620,.32,.12);[bass(x_,T[26]+.7+i_*.24,.18,.10) for i_,x_ in enumerate((43,42,41,40))];marim(67,T[26]+1.62,.08);marim(66,T[26]+1.72,.08)
s_=wt('shadow',41)-.1;brass(43,s_,.6,.10);brass(47,s_,.6,.08);brass(50,s_,.6,.08);brass(55,s_,.6,.08);chime(s_,(79,83,86,91),.07,.05);clap(s_,.12);taiko(s_,.5)
# ================= it was great: a big goofy march in G
b=.235;t=T[28]+.02;i=0
while t<T[32]-.05:
    q=i%4;r=[43,43,48,50][(i//4)%4]
    if q%2==0:bsn(r-(5 if q==2 else 0),t,b*.8,.10);taiko(t,.4)
    else:
        for h in(16,19,24):pluck(r+h,t,.05,.2)
        snare(t,.08)
    hat(t,.03);i+=1;t+=b
mm=[(67,0,.9),(71,1,.9),(74,2,.9),(79,3,1.6),(78,5,.4),(76,5.5,.4),(74,6,.9),(71,7,.9),(72,8,.9),(76,9,.9),(79,10,.9),(76,11,.9),(74,12,1.6),(78,14,.9),(79,15,1.6)]
seq(mm,T[28]+.02,b,brass,.085,end=T[32]-.05);seq(mm,T[28]+.02,b,whis,.035,12,end=T[32]-.05)
slide(T[28],260,1200,.6,.14);whoosh(T[28]+.5,.6,.3,200,2600,.7);popp(T[29]+.12,.35,260);boing(T[29]+.14,.2);laugh(T[29]+.5,4,420,.05,-.2);whoosh(T[30]+.5,1.0,.18,150,1500,.5);[squeak(T[31]+.2+i*.3,500,.03,.15) for i in range(2)]
# ================= he looks for me
slide(T[32]+.45,1400,260,.5,.14);boing(T[32]+.98,.16);b=.2;t=T[33]-.3;i=0
while t<T[37]-.05:
    pluck([52,59,55,59,51,59,54,59][i%8],t,.10,(-.2,.2)[i%2])
    if i%4==0:bsn([40,39][(i//4)%2],t,b*.7,.07)
    tick(t,.03);i+=1;t+=b
seq([(71,0,.8),(70,1,.8),(71,2,.8),(76,3,1.6),(75,5,.8),(71,6,1.6),(69,8,.8),(68,9,.8),(69,10,.8),(74,11,1.6),(72,13,.8),(71,14,1.6),(76,16,.7),(75,17,.7)],T[33]-.3,b,clar,.05,end=T[37]-.1)
[step(T[32]+1.0+i*.13,.12,150,1500) for i in range(5)];cloth(T[34]+.02,.3,.2);boing(T[34]+.1,.16);debris(T[35]+.05,14,.4,.14);knock(T[35]+.05,.4);lidpop(T[35]+.03,.22);water(T[36]+.14,.25,.25,300,3000);bub(T[36]+.25,5,.16);click(T[36]+.6,.1,3000)
# ================= getting dark
sub(23,T[37],T[41],.24,.4,.1);choir([35,41,47],T[37],T[38]+.4,.07,.4,.4);bell(T[37]+.05,.24,98);pulse(T[37],T[38],[35,35,36,35],.26,.08,420);chime(T[38]+.1,(90,89,86,83),.045,.12);glowhum(T[38],1.2,.09,330);scream(T[38]+1.0,.45,.07,820);[heart(T[38]+.2+i*.55,.4) for i in range(2)]
b=.42;seq([(74,0,1),(79,1,1),(78,2,1.5),(74,3.5,1)],T[39]+.05,b,C_(lambda m,t,g:piano(m-12,t,g)),.10,end=T[40]-.1);cello(52,T[39]+.1,1.6,.06)
f_=wt('fist',55)-.1;whoosh(f_,.4,.35,100,1500,.9);stomp(f_,1.3);boom(f_,.8,28,1.6);brass(34,f_,.8,.15);brass(40,f_,.8,.12);brass(46,f_,.8,.08);growsnd(f_,.25,80,50,.5);roar(f_+.05,.9,.18,55)
# ================= the run, 170 bpm, E minor
rt=T[41]+.02;st=.176;i=0;t=rt;pr=[40,40,43,45,47,48,47,52]
while t<T[45]-.04:
    r=pr[int((t-rt)/(st*3))%8];pulse(t,t+st*1.05,[r,r+12],st/2,.13,900+700*(t-rt));pluck(r+24,t,.09,.3);taiko(t,.55 if i%2==0 else .28);snare(t+st/2,.05);hat(t,.03);i+=1;t+=st
seq([(64,0,1.8),(67,2,1.8),(71,4,2.7),(76,7,1.8),(78,9,1.8),(79,11,3.5)],rt,st,brass,.10,end=T[45]-.05);riser(T[42],T[44]+.1,.22);[step(T[41]+i*.15,.18,150,1500,(-1)**i*.2) for i in range(12)];[tick(T[41]+.1+i*.3,.08) for i in range(6)];whoosh(T[44]+.1,.9,.4,120,2200,.5);boom(T[44]+.05,.8,28,1.8);choir([40,47,52,55],T[44],T[45]+.3,.09,.1,.5)
# ================= the quiet part
sub(28,T[45],T[50],.12,.3,.4);pad([52,55,59],T[45],T[47],.045,700,.4,.4);l_=wt('lamp',61);knock(l_-.12,.22);click(l_-.1,.12,2600);glowhum(l_,1.0,.05,262)
b=.34;seq(TH[:8],T[47]+.1,b,C_(lambda m,t,g:piano(m,t,g)),.085,end=T[49]-.1);bark(wt('dog',63)+.22,.07,420)
piano(67,T[49]+.35,.05);piano(66,T[49]+1.35,.05);cello(59,T[50],1.6,.07);cello(55,T[50]+.8,.9,.06);piano(74,T[50]+.1,.07);piano(71,T[50]+.55,.07);piano(67,T[50]+1.0,.08)
# ================= I made the dog
rumble(T[51],.8,.5,130);creak(T[51]+.05,.6,.22,110,300);riser(T[51]-.1,T[52]+.05,.24);[snare(T[51]+i*.09,.05+.012*i) for i in range(8)]
k=T[52]+.03;stomp(k,1.0);poof(k,.5);boing(k+.05,.35);popp(k,.6,180);chime(k+.08,(79,83,86,91,95),.08,.05);bark(k+.42,.40,170)
for m_ in(43,55,59,62,67):brass(m_,k,.7,.07)
b=.22;seq([(43,0,.8),(50,1,.8),(43,2,.8),(50,3,.8),(43,4,.8),(47,5,.8)],T[53]+.05,b,bsn,.11);seq([(67,0,.7),(71,1,.7),(70,2,.7),(71,3,1.4),(74,5,1.2)],T[53]+.05,b,clar,.07);[squeak(T[53]+.3+i*.4,260,.05,.2) for i in range(3)]
bk=wt('barked',71);[bark(bk+.18+i*.26,.75,150+10*i) for i in range(3)];groan(T[54]+.3,.7,70,110,.18)
# ================= birds: their tune, one more instrument each time
b=.246;t0=T[55]+.02;TT=TH+[(83,16,1),(86,17,1),(88,18,1.5),(86,19.5,.5),(83,20,1),(81,21,1),(79,22,2),(81,24,1),(83,25,1),(86,26,1),(91,27,2)]
seq(TT,t0,b,C_(cel),.08,end=T[61]);seq(TT,t0,b,whis,.045,end=T[61]);seq([x_ for x_ in TT if x_[1]>=5],t0,b,clar,.05,end=T[61]);seq([x_ for x_ in TT if x_[1]>=10],t0,b,C_(marim),.06,-12,end=T[61]);seq([x_ for x_ in TT if x_[1]>=14],t0,b,brass,.08,-12,end=T[61])
i=0;t=t0
while t<T[60]+.1:
    r=CH[(i//4)%4];q=i%4;pluck(r+12+(0,7,12,7)[q],t,.09,.2)
    if t>T[56]:shaker(t,.03);shaker(t+b/2,.02)
    if t>T[57] and q%2:clap(t,.09)
    if t>T[58]:taiko(t,.4);bass(r,t,b*.8,.12)
    i+=1;t+=b
wings(T[55]+.25,9,.14);poof(T[55]+.2,.25);wings(T[56]+.1,9,.10);laugh(T[56]+.3,4,300,.06,-.2);wings(T[57]+.1,7,.10);laugh(T[57]+.2,4,620,.05,.2)
for i in range(7):wings(T[58]+rs.rand()*2.2,9,.08)
chatter(T[59]+.1,1.4,.05);rumble(T[59]+.3,1.6,.4,140);riser(T[59]+.6,T[60]+.18,.26);groan(T[59]+.4,1.2,60,130,.16)
k=T[60]+.18;stomp(k,1.4);boom(k,1.1,26,2.4);whoosh(k+.2,1.2,.5,200,5000,.3);roar(k,.9,.16,90)
for m_ in(43,50,55,59,62,67,71):brass(m_,k,1.3,.06)
choir([55,59,62,67],k,T[61]+.4,.09,.05,.5);[wings(k+.1+i*.07,10,.12) for i in range(18)];chime(k+.1,(79,83,86,91,95,98),.07,.07)
# ================= home
b=.225;t0=T[61]+.02;seq(TH,t0,b,brass,.075,-12,end=T[63]-.1);seq(TH,t0,b,whis,.045,end=T[63]-.1);seq(TH,t0,b,C_(glock),.05,12,end=T[63]-.1);i=0;t=t0
while t<T[63]-.1:
    r=CH[(i//4)%4];q=i%4;bass(r,t,b*.8,.12);taiko(t,.4)
    if q%2:clap(t,.09);snare(t,.05)
    for h in(16,19,24):pluck(r+h,t+b/2,.045,.25)
    shaker(t,.03);i+=1;t+=b
for i in range(8):popp(T[61]+.27+i*.09,.12,300+40*i)
[laugh(T[61]+.4+i*.3,4,460+80*i,.04,(-1)**i*.5) for i in range(4)];[wings(T[61]+i*.12,8,.07) for i in range(8)]
for i,q in enumerate((.12,.34,.58)):popp(T[62]+q,.26,300+110*i);chime(T[62]+q,(83+3*i,),.08)
[step(T[62]+.8+i*.12,.16,150,1500) for i in range(5)];laugh(T[62]+.8,4,700,.05,.1)
# ================= goodnight
b=.36;t0=T[63]+.1;seq(TH,t0,b,C_(cel),.075,end=T[66]-.05);[pluck(m_,t0+i*b,.05,.2) for i,m_ in enumerate([43,55,59,55,40,55,59,55,36,52,55,52]) if t0+i*b<T[66]-.1];pad([43,55,59,62],T[63],T[65],.045,1100,.5,.5);pad([36,52,55,59],T[65]-.2,T[66],.045,1100,.3,.2);cloth(T[63]+.6,.3,.10);click(T[63]+1.1,.08,1800)
glowhum(T[66]+.05,.9,.05,98);cluster(T[66]+.3,T[67]-.1,.006,79,.5,.05)
k=T[67]+.03;scream(k,1.1,.22,860);stomp(k,.7);boing(k+.1,.25);brass(41,k,.4,.12);brass(47,k,.4,.10);brass(52,k,.4,.08);boom(k+.38,.4,60,.6);cloth(k,.5,.25);creak(k+.38,.4,.14,200,420);chatter(k+.7,.7,.10)
marim(67,T[68]+.12,.10);marim(66,T[68]+.30,.10);marim(65,T[68]+.48,.10);bsn(43,T[68]+.74,.35,.13);popp(T[68]+.76,.10,260)
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]
for b_ in(mus,wr):gt(b_,T[26]-.22,T[26]+.08,.05)
for b_ in(mus,wr,sfx):gt(b_,T[67]-.12,T[67]+.0,.10)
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
