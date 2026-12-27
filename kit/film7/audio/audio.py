import ast,json,numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
src=open('/home/claude/work5/audio.py').read();tree=ast.parse(src);SR=48000;D=3288/30;N=int(SR*D);rs=np.random.RandomState(7)
keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))]
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
exec(compile(ast.Module(keep,[]),'k','exec'),globals())
W=json.load(open('words.json'))
def w(ph,a=0):
    q=ph.lower().split();cl=lambda s:''.join(c for c in s.lower() if c.isalnum())
    for i in range(len(W)):
        if W[i][0]>=a and [cl(x[1]) for x in W[i:i+len(q)]]==[cl(x) for x in q]:return W[i][0]
    raise Exception(ph)
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
# ---- new instruments
def pluck(m,t,g=.12,p=0,d=.9,br=.5):
    f=hz(m);n=int(SR/f);buf=rs.uniform(-1,1,n);L=int(d*SR);y=np.zeros(L);k=.5
    # fast karplus via per-period filtering
    b=F(buf,hi=min(9000,1800+f*6));o=0;dec=.994-.02*(m>70)
    while o<L:
        e=min(n,L-o);y[o:o+e]=b[:e];b=(b*br+np.roll(b,1)*(1-br))*dec;o+=n
    put(mus,fade(y,.001,.12),t,g*1.6,p,.35)
def piano(m,t,g=.1,p=0,d=2.4):
    x=t_(d);f=hz(m);y=sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*x)*np.exp(-x*(1.1+k*.75)) for k,a in((1,1),(2,.55),(3,.3),(4,.2),(5,.1),(6,.06)));put(mus,fade(y+.02*F(ns(d),800,3000)*np.exp(-x*60),.003,.3),t,g,p,.6)
def cel(m,t,g=.07,p=0):
    x=t_(1.6);f=hz(m);y=np.sin(2*np.pi*f*x)*np.exp(-x*3)+.35*np.sin(2*np.pi*f*4*x)*np.exp(-x*9)+.12*np.sin(2*np.pi*f*10*x)*np.exp(-x*24);put(mus,fade(y,.002,.2),t,g,p,.7)
def clar(m,t,d,g=.06,p=.2):
    x=t_(d);f=hz(m)*(1+.003*np.sin(2*np.pi*5.2*x)*np.minimum(1,x*3));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k**1.15 for k in(1,3,5,7,9));put(mus,fade(F(y,hi=2600),.03,.08),t,g,p,.4)
def cello(m,t,d,g=.08,p=-.2):
    x=t_(d);f=hz(m)*(1+.005*np.sin(2*np.pi*5.4*x)*np.minimum(1,x*2));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k for k in range(1,16));y=F(y,90,2200)+.5*F(y,350,700);put(mus,fade(y,.12,.25),t,g,p,.7)
def brass(m,t,d,g=.08,p=0):
    x=t_(d);f=hz(m);ph=2*np.pi*f*x;e=np.minimum(1,x/.06)*(.75+.25*np.exp(-x*3));y=sum(np.sin(ph*k)*np.exp(-k*(.55-.28*e)) for k in range(1,14));put(mus,fade(y*e,.02,.18),t,g,p,.6)
def taiko(t,g=.6):drum(t,g,58);x=t_(.18);put(mus,F(ns(.18),180,1500)*np.exp(-x*32),t,g*.4,0,.4)
def hat(t,g=.03):x=t_(.05);put(mus,F(ns(.05),7000)*np.exp(-x*90),t,g,.3)
def snare(t,g=.12):x=t_(.16);put(mus,F(ns(.16),900,7000)*np.exp(-x*26)+.5*np.sin(2*np.pi*190*x)*np.exp(-x*30),t,g,-.1,.25)
# ---- effect helpers
def poof(t,g=.3):x=t_(.3);put(sfx,F(ns(.3),500,5000)*np.exp(-x*16)+.6*np.sin(2*np.pi*np.cumsum(700*np.exp(-x*9)+140)/SR)*np.exp(-x*14),t,g,0,.3)
def growsnd(t,g=.35,f0=60,f1=150,d=.4):x=t_(d);f=f0*(f1/f0)**(x/d);ph=2*np.pi*np.cumsum(f)/SR;put(sfx,fade(sum(np.sin(ph*k)/k for k in(1,2,3,4))*(1+.3*np.sin(2*np.pi*24*x)),.03,.1),t,g,0,.4)
def shrink(t,g=.2,f0=900,f1=250,d=.25):x=t_(d);f=f0*(f1/f0)**(x/d);put(sfx,fade(np.sin(2*np.pi*np.cumsum(f)/SR),.01,.06),t,g,0,.3);poof(t+.05,g*.9)
def chime(t,ns_=(84,88,91,96),g=.06,st=.06):[cel(m,t+i*st,g,(-1)**i*.4) for i,m in enumerate(ns_)]
def boing(t,g=.25):x=t_(.55);put(sfx,np.sin(2*np.pi*np.cumsum(180+120*np.sin(2*np.pi*7*x)*np.exp(-x*4)+80*x)/SR)*np.exp(-x*6),t,g,0,.2)
def squeak(t,f=1200,g=.08,d=.16):x=t_(d);put(sfx,fade(np.sin(2*np.pi*np.cumsum(f*(1+.35*np.sin(np.pi*x/d)))/SR)+.3*np.sin(4*np.pi*np.cumsum(f*(1+.35*np.sin(np.pi*x/d)))/SR),.02,.05),t,g,.1,.3)
def roar(t,d=1.2,g=.3,f=70):
    x=t_(d);fr=np.interp(x,[0,.2*d,.7*d,d],[f*.8,f*1.35,f*1.15,f*.7])*(1+.05*slow(d,18,-1));ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.55 for k in range(1,22))+.8*F(ns(d),100,900);y=F(y,120,420)+.8*F(y,600,1100);put(sfx,fade(np.tanh(y*.8),.08,.35),t,g,0,.7)
def water(t0,d,g=.3,lo=120,hi=3500):
    for p in(-.6,.6):put(sfx,fade(F(ns(d),lo,hi)*slow(d,9,.55),.15,.4),t0,g,p,.15)
def thunder(t,g=.4,d=2.6):x=t_(d);put(sfx,fade(F(ns(d),30,260)*slow(d,11,.15)*np.exp(-x*1.3)+.3*F(ns(d),300,2500)*np.exp(-x*16),.005,.6),t,g,rs.uniform(-.4,.4),.5)
def rainbed(t0,t1,g=.05,a=.12,b=.12):
    bed(t0,t1,lambda d:F(ns(d),900,7000)*slow(d,3,.8),g,a,b);bed(t0,t1,lambda d:F(ns(d),180,700)*slow(d,2,.7),g*.6,a,b)
    t=t0
    while t<t1-.1:drip(t,g*.6*rs.rand(),rs.uniform(-.8,.8));t+=rs.exponential(.16)
def laugh(t,n=5,f=520,g=.05,p=0):
    for i in range(n):
        x=t_(.13);fr=f*(1.15-.05*i)*(1+.08*np.sin(np.pi*x/.13));ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.8 for k in range(1,9));put(sfx,fade(F(y,500,2600),.02,.05),t+i*.17,g,p,.3)
def crackle(t,n=26,sp=1.0,g=.3):
    for i in range(n):x=t_(.08);put(sfx,F(ns(.08),400,5200)*np.exp(-x*60),t+sp*(i/n)**.8+rs.rand()*.03,g*rs.uniform(.3,1),rs.uniform(-.6,.6),.3)
def snore(t,g=.12):
    x=t_(.62);put(sfx,fade(F(ns(.62),180,900)*(1+np.sign(np.sin(2*np.pi*27*x)))*.7,.12,.15),t,g,0,.15);x=t_(.4);f=1500-500*x/.4;put(sfx,fade(np.sin(2*np.pi*np.cumsum(f)/SR),.08,.2),t+.68,g*.25,.1,.3)
def bellow(t,g=.2):x=t_(.8);ph=2*np.pi*np.cumsum(np.interp(x,[0,.2,.8],[110,150,95]))/SR;y=sum(np.sin(ph*k)/k**.6 for k in range(1,16));put(sfx,fade(F(y,200,1100),.05,.25),t,g,.2,.4)

T=[float(l.split()[1]) for l in subprocess.run(['node','../film7/film.mjs','list'],capture_output=True,text=True).stdout.strip().split('\n')]+[D]
# ================= ambience
rainbed(0,T[3],.06,.0,.1);bed(0,T[3],wind(70,500),.09,.0,.2)
bed(T[3],T[19],wind(200,1500),.014);birds(T[3],T[10],.02,1.0);birds(T[10],T[14],.03,.7)
rainbed(T[19],T[24],.05,.3,.1);rainbed(T[24],T[25],.018);rainbed(T[25],T[29],.065);rainbed(T[29],T[30],.018);rainbed(T[30],T[33],.045);rainbed(T[33],T[35],.02,.1,.8)
bed(T[34],T[39],wind(200,1200),.022);birds(T[35],T[38],.03,.8);bed(T[39],T[64],wind(60,520),.10,.05,.5);rainbed(T[39],T[64]+.6,.05,.1,.8)
bed(T[64],T[71],wind(200,1100),.02,1.2,.3);birds(T[64]+1.2,T[71],.03,.9);crickets(T[71],D,.02)
# ================= hook
taiko(0,.9);sub(26,0,3.4,.22,.01,.2);brass(38,0,1.1,.13);brass(45,0,1.1,.09);brass(50,.0,1.0,.07);pulse(0,3.4,[38,38,41,38,37,38],.15,.11,600);[taiko(t,.55) for t in(.62,1.24,2.5,3.1)]
for t in(.6,1.35):stomp(t-.02,.5)
roar(.05,1.1,.20,62);[step(.1+i*.17,.2,80,900,(-1)**i*.3) for i in range(8)];scream(.1,.9,.05,640)
b=w('big',1);whoosh(b-.1,.7,.32,80,900,.85);stomp(b-.05,1.1);debris(b,24,1.2,.14);thunder(b+.3,.25)
g1,g2=w('wont'),w('growing');growsnd(g1-.12,.4,50,120);boom(g1+.05,.6);growsnd(g2-.1,.5,60,190,.45);boom(g2+.12,.95,30,2.2);roar(g2+.1,.9,.22,58);riser(3.45,g2,.12);brass(44,g2,.9,.12);brass(50,g2,.9,.10);brass(56,g2,.9,.08);thunder(g2,.4)
# ================= how it works: plucked strings and clarinet, 132 bpm, F major
bt=60/132;t0=T[3];pat=[41,60,65,60,43,62,67,62,45,60,65,60,48,64,67,64];i=0;t=t0+.02
while t<T[11]-.05:
    if t>T[10]-.02 and t<T[11]:pass
    else:
        m=pat[i%16];pluck(m,t,.17 if i%4==0 else .09,(-.3,.3)[i%2]);
        if i%2==1:hat(t,.02)
    i+=1;t+=bt/2
mel=[(72,0,.5),(69,.5,.5),(70,1,.5),(72,1.5,1),(77,3,.7),(76,4,.5),(74,4.5,.5),(72,5,1.2),(70,7,.5),(69,7.5,.5),(67,8,1),(72,9.5,.5),(74,10,.5),(76,10.5,.5),(77,11,1.4),(72,13.5,.4),(74,14,.4),(72,14.5,.4),(69,15,1.2),(70,17,.5),(72,17.5,.5),(74,18,1),(72,19.5,.8)]
for m,b0,d in mel:
    if t0+b0*bt<T[10]-.3:clar(m,t0+b0*bt,d*bt*.95,.045)
squeak(T[3]+.35,1500);squeak(T[3]+.7,1700,.06);whoosh(T[4],.3,.08);squeak(w('muffin',7)-.1,1300,.09);squeak(w('muffin',7)+.15,1700,.09)
bn=w('burn',8)+.05;x=t_(.6);put(sfx,F(ns(.6),2500,9000)*np.exp(-x*5),bn,.10,0,.2);squeak(bn,700,.16,.35);chn(bn+.35,8,.12,.05);[whoosh(bn+.35+i*.28,.2,.06,800,4000) for i in range(3)]
[step(T[6]+.1+i*.36,.10,150,1500) for i in range(4)];squeak(T[6]+.6,900,.07)
f=w('fall',11)-.05;creak(f-.35,.4,.12,300,420);whoosh(f+.25,.6,.2,200,2500,.8);squeak(f+.1,950,.10,.45);boing(f+.62,.4);boom(f+.6,.4,60,.7);knock(f+.75,.35);boing(f+1.0,.15)
[step(T[8]+.12+i*.85,.35,40,300) for i in range(3)];[step(T[8]+.3+i*.42,.08,150,1500) for i in range(4)];laugh(T[9]+.05,5,560,.07,-.4);laugh(T[9]+.12,5,760,.06,.4);laugh(T[9]+.2,4,430,.06,0)
# the bull
[(taiko(T[10]+i*.19,.4),step(T[10]+.06+i*.14,.35,50,500)) for i in range(8)];bellow(T[10]+.1,.22);bellow(T[10]+1.0,.16);brass(41,T[10],.6,.12);brass(42,T[10]+.75,.7,.12);squeak(T[10]+.3,800,.10,.5)
c=T[11]+.62;whoosh(c,.5,.25,100,1500,.95);boom(c,1.0,46,1.2);boing(c+.03,.45);chime(c+.35,(89,85,89,85,89),.05,.13);[pluck(m,c+.55+i*bt/2,.11) for i,m in enumerate([53,57,60,65])]
s1,s2=w('shrinks',18)+.02,w('back down',18);shrink(s1,.26,700,300,.28);shrink(s2,.28,1100,420,.28);chime(s2+.2,(77,81,84,89),.07);[pluck(m,T[12]+i*bt/2,.10,(-.3,.3)[i%2]) for i,m in enumerate([41,60,65,60,45,60,65,69])]
pad([53,57,60,65],T[13],T[14]+.1,.05,1600,.2,.3);clar(72,T[13]+.1,.4,.05);clar(77,T[13]+.55,.7,.05);[squeak(T[13]+.4+i*.3,1400+i*150,.05) for i in range(2)]
# ================= his own: celesta theme
TH=[(65,0),(69,.5),(72,1),(74,2),(72,2.5),(69,3),(67,3.5),(65,4.5)]
def th(t,sp,f,tr=0,g=.07,n=8):
    for m,b0 in TH[:n]:f(m+tr,t+b0*sp,g)
chime(w('birthday',22)-.42,(84,88,91,96,100),.08,.07);th(T[14]+.1,.5,cel,12,.07);pad([53,57,60,65],T[14],T[16],.045,1500,.4,.3);pad([50,57,62,65],T[16],T[17],.045,1500,.3,.3);pad([46,53,58,62],T[17],T[18],.045,1500,.2,.1);th(T[16],.42,cel,12,.07);[pluck(m,T[14]+i*.5,.10) for i,m in enumerate([41,53,45,53,46,53,48,55,50,57,48,55])]
squeak(w('strawberry',23),1700,.09);squeak(w('strawberry',23)+.22,2000,.08);[scrape(T[16]+.2+i*.3,.2,.05) for i in range(3)];chime(T[16]+1.1,(89,93,96),.05)
bk=w('broke',28);[boing(T[18]+.1,.2)];boom(bk,1.0,50,1.2);crackle(bk,16,.4,.3);creak(bk-.2,.3,.16,200,320);debris(bk,14,.6,.12);squeak(bk+.12,900,.12,.5);brass(41,bk,.5,.10)
rumble(T[19]+.1,1.4,.45,140);growsnd(T[19]+.2,.35,40,90,.9);stomp(T[19]+1.05,.8);brass(38,T[19]+.2,1.6,.10);brass(45,T[19]+.6,1.2,.09);brass(50,T[19]+1.05,.8,.09);sub(26,T[19]+.2,T[20],.2);thunder(T[19]+1.3,.25)
# ================= the maths: low strings
[scrape(T[20]+.05+i*.2,.12,.10) for i in range(4)];click(T[20]+.95,.3,1800);pulse(T[20],T[22],[38,38,38,37,38,41],.25,.09,480);pad([50,53,57],T[20],T[21],.05,700,.2,.3)
tb=w('that big',33);riser(T[21]+.4,tb,.10);sub(24,T[21]+.4,T[22],.25,.6);boom(tb,.85,30,2);brass(37,tb-.05,.9,.12);brass(44,tb-.05,.9,.10);cluster(tb-.4,T[22],.010,79,.4,.1);groan(tb-.2,1.0,42,50,.12)
for m,b0,d in((62,0,1.0),(65,1.0,.8),(64,1.8,.7),(57,2.5,1.3),(62,3.9,.9)):cello(m,T[22]+b0,d,.075)
pad([50,53,57,62],T[22],T[24],.045,900,.3,.5);[piano(m,T[22]+i*.9,.06) for i,m in enumerate([50,57,46,53,45])]
[step(w('crossed',35)+i*.2,.09,300,2500,-.3) for i in range(5)];bs=w('drove',36)+.22;whoosh(bs,1.6,.32,60,700,.6);x=t_(1.8);put(sfx,fade(np.sign(np.sin(2*np.pi*46*x))*.3*F(ns(1.8),60,400)+F(ns(1.8),60,300),.6,.6),bs-.9,.30,0,.1);water(bs-.15,.6,.5,400,5000);[drip(bs+.3+i*.16,.12) for i in range(6)];x=t_(.35)
put(sfx,fade(np.sign(np.sin(2*np.pi*370*x))+np.sign(np.sin(2*np.pi*466*x)),.02,.05),bs-.8,.03,-.4,.3)
creak(T[24]+.3,.6,.05,150,210);[click(T[24]+.05+i*.5,.07,1600) for i in range(5)];knock(w('shoes',38)-.05,.25);piano(50,T[24]+.1,.06);piano(53,T[24]+.9,.05);piano(49,w('shoes',38),.07);sub(26,T[24],T[25],.12)
# ================= begging
thunder(T[25]-.02,.35);cello(62,T[25],.75,.09);cello(65,T[25]+.7,.7,.09);cello(61,T[26]+.1,.8,.09);pad([38,50,53,57],T[25],T[27],.07,800,.1,.4);sub(26,T[27],T[29],.2,.4);choir([50,53,57],T[27],T[28]+.6,.05,.6,.6);brass(38,T[27]+.1,1.4,.06);groan(T[27]+.7,2.2,40,44,.08);thunder(w('every single',43)+.25,.35);pad([49,50,57],T[28],T[29],.05,500,.4,.2);[water(T[28]+.1,1.5,.05,900,5000)];heart(T[28]+.4,.3);heart(T[28]+1.2,.3)
# ================= leaving
x=t_(.35);put(sfx,F(ns(.35),2500,8000)*np.linspace(.4,1,len(x))*(1+np.sign(np.sin(2*np.pi*60*x))),T[29]+.5,.07,0,.1);[piano(m,T[29]+i*.62,.075,(-.2,.2)[i%2]) for i,m in enumerate([50,57,62,65,48,55,60,64,46,53,58,62])]
for m,b0,d in((69,0,1.2),(67,1.2,.6),(65,1.8,1.2),(64,3.0,1.4)):cello(m,T[29]+.2+b0,d,.07)
[step(T[30]+.1+i*.42,.10,200,1800) for i in range(8)];[stomp(T[30]+.35+i*.95,.32) for i in range(4)];pad([46,53,58,62],T[30],T[32],.05,900,.5,.5)
sw=w('something weird',52)+.1;chime(sw,(86,85,86),.05,.12);pad([50,57,62],T[32],T[33],.04,1200);[stomp(T[32]+.4+i*.9,.25) for i in range(2)]
tt=T[33];sc=[86,84,81,79,77]
for i,a in enumerate([.12,.55,.98,1.42,1.86]):shrink(tt+a,.22,520+i*110,230+i*60);cel(sc[i],tt+a,.10);cel(sc[i]-12,tt+a,.07);[pluck(41+[0,5,4,3,2][i]+k,tt+a,.12) for k in(0,12)];step(tt+a,.12,200,1800)
q=w('trees',56);shrink(q-.1,.28,1000,380);chime(q,(77,81,84),.07);q=w('me',58);shrink(q-.08,.28,1300,480);chime(q,(81,84,89),.07);q=w('fit',58);shrink(q-.28,.26,1600,700);chime(q-.05,(84,89,93,96),.07)
pad([53,57,60,65],T[34],T[38],.055,1800,.3,.2);th(T[35],.42,cel,12,.07);[pluck(m,T[34]+i*bt/2,.10,(-.3,.3)[i%2]) for i,m in enumerate([41,60,65,60,46,62,65,62,48,64,67,64,41,60,65,60,45,60,65,69])]
brass(65,T[37]+.02,.4,.06);brass(69,T[37]+.42,.4,.06);brass(72,T[37]+.82,.7,.07);[boing(T[37]+.02+i*.52,.10) for i in range(3)];squeak(T[37]+.3,1500,.08)
# ================= he looks back: the bottom falls out
lb=T[38];sub(24,lb+.65,T[39],.22,.1);cluster(lb+.6,T[39],.012,80,.5,.05);heart(lb+.8,.4);heart(lb+1.25,.4)
brass(37,T[39],1.8,.12);brass(44,T[39]+.1,1.7,.10);brass(49,T[39]+.2,1.6,.09);sub(25,T[39],T[43],.24,.1);riser(T[39],T[40],.10);[growsnd(T[39]+.1+i*.17,.18,50+i*6,110+i*12,.4) for i in range(9)];[boom(T[39]+.2+i*.34,.4,34,1) for i in range(5)];rumble(T[39],3.4,.35)
for k,(a,m) in enumerate(((T[40],39),(T[41],40),(T[42],42))):taiko(a+.05,.9);brass(m,a+.02,.42,.13);brass(m+7,a+.02,.42,.10);growsnd(a+.02,.5,50+k*8,150+k*20,.34);roar(a+.05,.4,.18,64+k*9)
taiko(T[43]+.05,1.0);brass(43,T[43],1.3,.12);brass(49,T[43],1.3,.10);brass(55,T[43],1.3,.08);[step(T[43]+i*.09,.18,80,900,rs.uniform(-.7,.7)) for i in range(16)];[scream(T[43]+.1+i*.33,.8,.035,480+i*90) for i in range(3)];stomp(T[43]+.42,.9);thunder(T[43]+.9,.4)
# realisation
[heart(T[44]+i*.72,.45) for i in range(4)];cello(57,T[44]+.1,1.3,.08);cello(56,T[45]+.1,1.1,.08);pad([45,52,57,60],T[44],T[46],.05,700,.3,.4);thunder(w('them',69.6),.5);cello(62,T[46],.9,.09);cello(65,T[46]+.9,.9,.09);cello(69,T[47]-.05,1.0,.09);pad([50,57,62,65],T[46],T[47]+.8,.06,1100,.3,.2);riser(T[47]-.3,T[48],.2);taiko(T[47]+.45,.8);squeak(T[46]+1.0,700,.07,.25)
# ================= the run: 150 bpm
rt=T[48];st=.2;i=0;t=rt;prog=[38,38,41,43,46,45]
while t<T[53]-.05:
    k=int((t-rt)/.8)%6;r=prog[k];pulse(t,t+st*1.05,[r,r+12],st/2,.12,900+300*((t-rt)/5));pluck(r+24,t,.10,.3);pluck(r+31,t+st/2,.08,-.3)
    if i%2==0:taiko(t,.55)
    else:snare(t,.10)
    hat(t,.03);hat(t+st/2,.02);i+=1;t+=st
for m,b0,d in((62,0,.75),(65,.8,.75),(67,1.6,.75),(69,2.4,.4),(70,2.8,.4),(72,3.2,.75),(74,4.0,1.1)):brass(m,rt+b0,d,.10);brass(m-12,rt+b0,d,.08)
[step(rt+i*.16,.14,150,1500) for i in range(30)];[growsnd(a,.34,60+j*5,130+j*12,.35) for j,a in enumerate((T[48]+.35,T[48]+.95,T[49]+.15,T[49]+.6,T[50]+.2,T[51]+.15))];[stomp(T[49]+.1+i*.4,.3+.09*i) for i in range(9)]
q=T[52];growsnd(q+.12,.6,40,170,.55);boom(q+.4,1.1,28,2.4);roar(q+.3,1.2,.40,52);thunder(q+.3,.5);stomp(q+.35,1.1)
# the dam: everything stops
sub(22,T[53]+.4,T[56]+.7,.26,.5);cluster(T[53]+.6,T[54],.010,77,1.0,.05);[drip(T[53]+.5+i*.27,.12,(-1)**i*.5) for i in range(5)]
boom(T[54]+.02,1.2,24,3);brass(26,T[54],1.9,.16);brass(33,T[54],1.9,.13);brass(38,T[54],1.8,.10);brass(39,T[54],1.8,.06);thunder(T[54],.7);choir([38,39,45],T[54],T[56],.07,.4,.6);water(T[55],2.3,.12,80,900);rumble(T[55],2.2,.3,90)
cr=w('cracked',85);x=t_(.5);put(sfx,F(ns(.5),200,6000)*np.exp(-x*15),cr-.02,.75,0,.7);boom(cr,.9,40,2);crackle(cr+.05,40,1.0,.45);stone(cr+.1,1.0,.4);water(cr+.3,.9,.25,600,6000);rumble(cr+.1,1.1,.5,160)
bu=w('burst',86.4)-.04;riser(T[57]-.35,bu,.22);stomp(bu,1.3);x=t_(1.6);put(sfx,F(ns(1.6),100,4500)*np.exp(-x*2.6),bu,.6,0,.5);debris(bu,70,1.6,.25);water(bu,T[64]-bu,.26,90,2800);rumble(bu,1.6,.7,140)
hi=w('hit',87)+.12;[stomp(hi-.75+i*.25,.7) for i in range(3)];whoosh(hi,.7,.4,80,1600,.95);stomp(hi,1.6);boom(hi,1.3,26,3);x=t_(1.4);put(sfx,F(ns(1.4),150,5000)*np.exp(-x*3.4),hi,.6,0,.6);roar(hi-.1,1.5,.5,50);debris(hi,50,1.4,.2);chn(hi,10,.1,.04)
# holding: big slow brass theme in D major
for m,b0,d in((62,0,.9),(66,.9,.45),(69,1.35,1.3),(71,2.7,.5),(69,3.2,.5),(66,3.7,1.0)):
    for o,g in((0,.12),(-12,.10),(-5,.05)):brass(m+o,T[59]+b0,d,g)
[taiko(T[59]+i*.45,.7 if i%2==0 else .4) for i in range(8)];pad([38,50,57,62,66],T[59],T[62],.09,1700,.2,.4);sub(26,T[59],T[62],.22,.1);choir([57,62,66,69],T[59]+.1,T[62]+.2,.07,.5,.5)
groan(T[59]+.05,.8,56,64,.22);x=t_(1.0);stone(T[60]+.0,.95,.55);scrape(T[60],.8,.2);debris(T[60],30,.9,.2);groan(T[61]+.2,1.2,60,52,.2);thunder(T[61]+.7,.4)
# small again
for i,a in enumerate([.3,.65,1.0,1.35,1.65]):shrink(T[62]+a,.26,500+i*90,200+i*50,.24);cel([74,78,81,83,86,90,93,98][i],T[62]+a,.10,(-1)**i*.4)
pad([50,57,62,66],T[62],T[63]+.9,.07,1900,.3,.3);[pluck(m,T[62]+i*.23,.10,(-.3,.3)[i%2]) for i,m in enumerate([38,57,62,66,43,59,62,67,45,61,64,69,38,57,62,66])];shrink(T[63]+.3,.24,1500,700);shrink(T[63]+.5,.22,1200,500);laugh(T[63]+.45,3,600,.04,.3);[laugh(T[62]+1.3+i*.2,4,450+i*110,.03,(-1)**i*.5) for i in range(4)]
# sunrise
sr=w('sunrise',95.5)-.35;pad([38,50,57,62],T[64],sr+.2,.06,700,.3,.4);water(T[64],sr-T[64]+.5,.10,90,1500);pad([43,55,59,62,67],sr,T[65]+.9,.09,2400,.25,.5);pad([50,57,62,66,69],T[65]+.6,T[66]+1.4,.075,2200,.6,.4);chime(sr,(86,90,93,98,102),.06,.09);brass(67,sr+.05,.9,.06);brass(74,sr+.55,1.2,.06);[piano(m,sr+i*.4,.08,(-.2,.2)[i%2]) for i,m in enumerate([43,59,62,67,38,57,62,66])]
dr=w('drop',97)+.12;drip(dr,.3);drip(dr+.62,.45);groan(T[65]+.2,1.2,52,46,.09);groan(T[66]+.2,1.1,46,56,.12)
dp=w('disappeared',99.6);poof(dp-.02,.6);shrink(dp-.05,.4,400,1500,.35);boom(dp,.5,40,1.2)
[piano(m,T[67]+.1+i*.5,.075) for i,m in enumerate([57,53,50])];cello(57,T[67]+.1,1.2,.05)
wg=w('wiggled',102)-.15;[scrape(wg+i*.18,.1,.09) for i in range(4)];[drip(wg+.08+i*.2,.12) for i in range(4)];squeak(wg+.7,1100,.05);[cel(m,wg+.1+i*.18,.06) for i,m in enumerate([77,81,84])]
th(T[69],.44,piano,0,.10);th(T[69],.44,cel,12,.06);pad([53,57,60,65],T[69],T[70]+.3,.07,1900,.3,.4);pad([46,53,58,62],T[70],T[71]+.2,.06,1700,.4,.4)
snore(T[70]+.05,.16);snore(w('snoring',105)+.55,.10)
# her shoes
for m,b0 in((53,0),(60,.4),(65,.8),(69,1.2),(58,1.7),(65,2.1),(70,2.5),(65,2.9)):piano(m,T[71]+.05+b0*.9,.085)
pad([53,60,65,69],T[71],D-.4,.055,1500,.4,.6);b1,b2=w('took',107)-.05+.42,w('shoes',107)-.05+.42
for a in(b1,b2):knock(a,.42);step(a+.02,.4,60,500);step(a+.2,.12,60,500)
creak(T[71]+.25,.4,.05,180,260);cel(77,T[72]+.1,.08);cel(81,T[72]+.35,.08);cel(84,T[72]+.6,.09);piano(41,T[72]+.1,.09,0,1.4);snore(T[72]+.15,.13)
# ================= mix
x=t_(2.6);ir=np.stack([F(ns(2.6),hi=5200)*np.exp(-x*2.6) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gate(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]
for b_ in(mus,sfx,wr):gate(b_,T[53]+.02,T[53]+.45,.25)
for b_ in(mus,amb):gate(b_,cr-.32,cr-.04,.08)
for b_ in(mus,):gate(b_,T[67]-.28,T[67]+.05,.15)
V=F(V0,75);e=np.sqrt(np.convolve(V**2,np.ones(2400)/2400,'same'));V=V*np.minimum(1.6,(np.percentile(e,92)/(e+1e-3))**.3);V*=.125/np.sqrt((V[e>np.percentile(e,40)]**2).mean())
LV=json.load(open('lift.json')) if __import__('os').path.exists('lift.json') else []
for a,b0,db in LV:V*=np.interp(np.arange(N)/SR,[a-.05,a,b0,b0+.05],[1,10**(db/20)]+[10**(db/20),1])
V=np.tanh(V*1.05)/1.05
ev=np.sqrt(np.convolve(V**2,np.ones(4800)/4800,'same'));on=(ev>.02).astype(float);k=int(.30*SR);on=np.convolve(on,np.ones(k),'full')[:N]>0;on=np.roll(on.astype(float),-int(.17*SR));act=np.clip(F(on,hi=6,o=1),0,1)
DU=json.load(open('duck.json')) if __import__('os').path.exists('duck.json') else []
bg=.50*(mus*1.1+amb*1.1+wr*.8)*(1-.68*act)[:,None];fx=.60*sfx*(1-.58*act)[:,None]
for a,b0,k_ in DU:
    g=np.interp(np.arange(N)/SR,[a-.12,a,b0,b0+.12],[1,k_,k_,1])[:,None];bg*=g;fx*=g
# keep loud effects from swamping: soft limiter on the bed
bed_=bg+fx;pk=np.sqrt(np.convolve((bed_**2).mean(1),np.ones(2400)/2400,'same'));lim=np.minimum(1,(.085+.10*(1-act))/(pk+1e-6))**.75;bed_*=lim[:,None]
mix=bed_+V[:,None];a=int(.004*SR);mix[:a]*=np.linspace(0,1,a)[:,None];z=int(.35*SR);mix[-z:]*=np.linspace(1,0,z)[:,None]**1.2
r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voice',r(V),'bed',r(bed_))
sf.write('mix_raw.wav',np.tanh(mix*.95)/.95,SR,subtype='FLOAT')
subprocess.run('ffmpeg -y -v error -i mix_raw.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11" -ar 48000 mix2.wav && ffmpeg -y -v error -i mix2.wav -ac 1 -ar 16000 mixchk/v16.wav',shell=True,check=True)
