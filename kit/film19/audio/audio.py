import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2190/30;N=int(SR*D);rs=np.random.RandomState(11)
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

def ph(w,t0=0):
    n=lambda s:re.sub(r'[^a-z]','',s.lower());return [l[0] for l in W if l[0]>=t0-.01 and n(l[1])==n(w)][0]
import re
def ding(t,g=.5):
    for a,f in((0,784),(.42,622)):
        x=t_(1.6);y=sum(k*np.sin(2*np.pi*f*q*x)*np.exp(-x*d) for q,k,d in((1,1,2.6),(2.01,.35,4),(3.9,.18,7)));put(sfx,fade(y,.002,.3),t+a,g,.15,.35)
def bark(t,g=.16):x=t_(.16);put(sfx,fade(F(np.sign(np.sin(2*np.pi*np.cumsum(np.interp(x,[0,.05,.16],[330,520,260]))/SR))+.6*ns(.16),250,2600)*np.exp(-x*9),.005,.04),t,g,.3,.2)
def snore(t,g=.07,p=0):x=t_(.8);put(sfx,fade(F(ns(.8),90,700)*(.5+.5*np.sign(np.sin(2*np.pi*(26+8*x)*x)))*np.sin(np.pi*x/.8),.1,.2),t,g,p,.15)
# ================= ambience
bed(0,T[10],wind(80,600),.05,.0,.2);crickets(T[5],T[7],.022);bed(T[10],T[16],wind(70,500),.04);crickets(T[17],T[24],.016);bed(T[17],T[34],wind(60,400),.022);crickets(T[28],T[33],.022);bed(T[34],T[36],wind(60,260),.03);bed(T[36],T[41],wind(120,1000),.07,.3,.2);bed(T[41],D,wind(70,600),.07,.3,.2)
# ================= hook: covering it
taiko(0,1.0);sub(25,0,T[1],.24,.01,.2);brass(38,0,1.0,.14);brass(45,0,1.0,.10);brass(51,0,.9,.08);roar(.03,.9,.18,55);scream(.06,.6,.045,640);chatter(.2,1.9,.08)
pulse(0,T[2],[38,38,41,38,39,38,43,38],.15,.11,600);[taiko(t,.5) for t in(.6,1.2,1.8,2.3,2.6,2.9)]
cloth(T[1]+.05,.6,.30);[step(T[1]+.05+i*.17,.2,120,1200) for i in range(4)];popp(T[1]+.05,.2,240)
FA=[(62,0,.9),(65,1,.9),(69,2,.9),(74,3,1.8),(72,5,.9),(74,6,.9),(77,7,2.6)];b=.235
seq(FA,T[2],b,brass,.075,end=T[4]);seq(FA,T[2],b,C_(glock),.035,12,end=T[4]);oompah(T[2],T[4]-.05,b,[38,38,43,45],[(62,65),(62,65),(62,67),(64,69)],.9);cloth(T[2]+.05,1.7,.24);whoosh(T[2],1.7,.22,150,1800,-.2)
whoosh(T[3]+.05,.8,.45,140,2000,.2);cloth(T[3]+.6,.5,.34);stomp(T[3]+.85,.7)
TH=[(72,0,1),(77,1,1.5),(76,2.5,.5),(74,3,1),(72,4,2),(70,6,1),(69,7,1.5),(70,8.5,.5),(72,9,3)]
pad([53,57,60,65],T[4],T[5],.08,1500,.15,.25);seq(TH[:5],T[4]+.05,.24,C_(cel),.11,end=T[5]);groan(T[4]+.3,.9,60,48,.12)
# ================= hunts by feet: tiptoe
seq([(50,0,.8),(49,1,.8),(48,2,.8),(47,3,.8),(46,4,.8),(45,5,1.6)],T[5]+.05,.28,bsn,.10);[squeak(T[5]+.3+i*.3,600+60*i,.04,.12) for i in range(4)]
sub(23,T[6],T[10],.24,.1,.3);cluster(T[6]+.05,T[7],.012,77,.2,.1);[heart(T[6]+.1+i*.5,.45) for i in range(4)]
creak(T[7]+.05,.7,.12,90,150);whoosh(T[7],.8,.25,90,500,0);groan(T[7]+.1,.6,48,40,.18)
for i in range(4):x=t_(.22);globals()['put'](sfx,fade(F(ns(.22),500,2600)*np.linspace(.2,1,len(x)),.03,.04),T[8]+.35+i*.36,.20,.1,.2)
[heart(T[8]+.1+i*.42,.45) for i in range(7)];cluster(T[9],T[10],.012,79,.5,.1);seq([(50,0,.5),(49,1,.5),(50,2,.5),(49,3,.5),(50,4,.5)],T[9]+.1,.2,bsn,.06)
riser(T[10]-.1,T[11]+.1,.16);whoosh(T[10],.8,.3,200,1600,0)
y0=T[11]+.12;groan(y0,1.1,46,62,.34);groan(y0+.1,1.0,34,50,.20);seq([(41,0,3),(45,1,3)],y0,.2,bsn,.10);whoosh(y0+.1,1.0,.25,200,900,0)
# ================= the drop
o_=T[12]+.45;creak(o_-.2,.5,.16,140,260);popp(o_,.3,260);slide(o_+.15,1500,900,.75,.13);scream(o_+.2,.6,.05,520)
h=ph('right',19)+.30;slide(T[13]+.02,1300,300,h-T[13]-.05,.16);taiko(T[13],.4)
stomp(h,1.5);boom(h,1.0,30,1.6);lidpop(h+.02,.7);debris(h,22,1.0,.12);[popp(h+.15+i*.11,.16,260+50*(i%4)) for i in range(7)];brass(41,h,.8,.13);brass(48,h,.8,.10)
b=.2;seq([(65,0,.5),(69,1,.5),(72,2,.9)],T[14]+.1,b,clar,.09);boing(T[14]+.15,.13);popp(T[14]+.75,.18,320)
oompah(T[15],T[17]-.05,.2,[41,41,46,48],[(60,65),(60,65),(62,65),(64,67)],1.0);seq([(77,0,.4),(77,.5,.4),(81,1,.8),(77,2,.8),(84,3,1.6)],T[16],.13,clar,.09,end=T[17]);seq([(77,0,.4),(81,1,.8),(84,3,1.6)],T[16],.13,C_(glock),.06,end=T[17]);laugh(T[16]+.15,5,520,.06,.3);laugh(T[16]+.2,5,640,.05,-.3)
[popp(T[15]+.3+i*.3,.12,300) for i in range(3)]
# ================= asleep, a lullaby
LB=[(69,0,1),(69,1,.5),(72,1.5,2.4),(69,4,1),(69,5,.5),(72,5.5,2.4),(69,8,.5),(72,8.5,.5),(77,9,1),(76,10,1.4),(74,11.5,1),(74,12.5,1),(72,13.5,2)]
LB=[(72,0,1.4),(69,1.5,1.4),(65,3,1.4),(67,4.5,.7),(69,5.25,.7),(70,6,2.6),(70,9,1.4),(67,10.5,1.4),(64,12,1.4),(65,13.5,2.8)]
[snore(T[17]+.15+i*1.1,.22) for i in range(2)];pad([53,57,60,65],T[17],T[19],.07,1200,.2,.2);seq(LB,T[17]+.05,.19,C_(cel),.10,end=T[19])
q=T[19]+.05;click(q,.2,1200);bsn(48,q+.05,.2,.09);p_=ph('Its',25.6);x_=T[20]+.15;brass(46,x_,.5,.10);brass(52,x_,.5,.09);popp(x_,.3,500);taiko(x_,.6)
seq([(41,0,2.4),(44,3,2.4),(43,6,2.4)],T[21]+.05,.22,cello,.08);creak(T[21]+.2,.7,.12,120,190);pad([53,56,60],T[21],T[23],.045,800,.4,.3);chime(T[22]+.05,(84,),.03,.07)
seq(LB[:6],T[23]+.05,.2,C_(cel),.13,end=T[24]);pad([53,57,60,65],T[23],T[24],.09,1500,.2,.3);laugh(T[23]+.6,4,300,.09,0)
# ================= little piggy, the rattle
fg=T[24];slide(fg+.1,500,900,.9,.07);[squeak(fg+.2+i*.3,650+50*i,.05,.12) for i in range(4)]
for i in range(4):
    t=T[25]+i*.32+.02;popp(t,.35,380+70*i);glock((77,79,81,84)[i],t,.10);laugh(t+.05,4,520+90*i,.07,(-.5,-.2,.2,.5)[i]);bsn((53,55,57,60)[i],t,.2,.09)
def shake_(t0,t1,g):
    a=t0;k=0
    while a<t1:
        for j in range(5):click(a+rs.rand()*.05,g*rs.uniform(.5,1),1800+rs.rand()*2600)
        glock(89+(k%2)*3,a,g*.22);a+=PI_/17;k+=1
PI_=np.pi;shake_(T[26]+.02,T[28]-.05,.20);oompah(T[26],T[28]-.08,.185,[48,48,53,55],[(64,67),(64,67),(65,69),(65,71)],1.1);seq([(79,0,.4),(81,.5,.4),(79,1,.8),(76,2,.8),(72,3,.8),(77,4,.4),(79,4.5,.4),(77,5,.8),(74,6,1.6),(76,8,.8),(79,9,.8),(84,10,1.4),(83,12,.8),(84,13,1.5)],T[26],.185,clar,.085,end=T[28]-.05);laugh(T[26]+.15,6,240,.10,.2)
scream(T[27]+.1,.6,.05,560);[boing(T[27]+.2+i*.48,.10) for i in range(2)];knock(T[27]+.45,.3)
# ================= quiet
cloth(T[28]+.1,.8,.24);seq(LB,T[28]+.05,.215,C_(cel),.12,end=T[30]);pad([53,57,60,65],T[28],T[30],.06,1200,.3,.3);[tick(T[29]+.05+i*.225,.13) for i in range(6)];[step(T[29]+.05+i*.225,.06,300,1800) for i in range(6)];snore(T[29]+.2,.14)
for f_,g in((clar,.085),(brass,.05)):seq([(m-(0 if f_ is clar else 12),a,d) for m,a,d in LB],T[30]+.02,.215,f_,g,end=T[31]+.1)
oompah(T[30],T[31],.30,[41,46],[(60,65),(62,65)],.55);cloth(T[31]+.1,.4,.06);x=t_(.4);globals()['put'](sfx,fade(F(ns(.4),700,3500)*np.linspace(.2,1,len(x)),.05,.03),T[31]+.12,.18,0,.15);[squeak(T[31]+.8+i*.12,900+40*i,.03,.05) for i in range(5)]
sub(23,T[32],T[36],.2,.3,.1);cello(49,T[32]+.1,1.3,.09);cello(50,T[32]+.1,1.3,.07);[heart(T[32]+.1+i*.55,.5) for i in range(5)];creak(T[33]+.05,.45,.14,120,220);cluster(T[33]+.3,T[34],.010,78,.3,.1)
# ================= the stars, the lid
for i in range(34):
    t=T[34]+.15+i*.055+rs.rand()*.03
    if t<T[36]-.05:glock(100-(i*5)%17,t,.035,rs.uniform(-.5,.5));click(t,.05,3500)
for a in(.1,.36,.62):t=T[35]+a;lidpop(t,.10);sub(28,t,t+.4,.12)
c=T[36]+.12;knock(c-.1,.4);grind(c,1.2,.5);creak(c,1.1,.26,80,170);lidpop(c,.9);boom(c,1.0,25,2);brass(31,c,1.6,.15);brass(38,c,1.6,.12);brass(43,c,1.6,.10);choir([43,50,55,62],c+.1,T[38],.09,.4,.2);riser(T[36]-.3,c,.18);whoosh(c+.1,1.3,.4,100,1800,0)
growsnd(T[37]+.05,.6,40,90,.4);roar(T[37]+.4,.8,.10,46);[taiko(T[37]+i*.4,.8) for i in range(3)];[taiko(T[38]+i*.4,.6) for i in range(4)];bell(T[38]+.35,.16,196);creak(T[38]+.2,.8,.06,500,620);choir([38,45,53],T[38],T[39],.07,.2,.2);brass(38,T[38],1.2,.09);brass(45,T[38],1.2,.08)
seq(LB,T[39]+.05,.215,cello,.11,-12,end=T[41]);seq(LB,T[39]+.05,.215,C_(cel),.05,end=T[41]);pad([41,48,53,57],T[39],T[41],.08,1000,.3,.3);groan(T[40]+.2,1.0,46,40,.16);sub(24,T[40],T[41],.2,.2)
# ================= the choice
pad([53,57,60,65],T[41],T[42],.09,1800,.15,.1);seq([(77,0,1),(81,1,1),(84,2,2.5)],T[41]+.05,.26,C_(cel),.11);laugh(T[41]+.5,4,330,.08,-.3)
s_=T[42];roar(s_+.02,.85,.42,120);scream(s_,.85,.20,300);scream(s_,.85,.14,452);brass(44,s_,.8,.10);boom(s_,.7,34,1);
for n_ in range(4):
    t=T[43]+(n_+.28)*.62
    if t<T[44]-.1:stomp(t,1.7);boom(t,1.1,27,1.0);debris(t,8,.5,.08);[lidpop(t+.08+i*.05,.12) for i in range(2)]
pulse(T[43],T[44],[38,41,44,41],.095,.13,900);scream(T[43]+.1,.6,.05,620);[brass(m,T[43]+i*.62,.5,.09) for i,m in enumerate((38,39,41,43)) if T[43]+i*.62<T[44]-.3]
seq([(50,0,.7),(53,1,.7),(57,2,.7),(56,3,.7),(53,4,.7),(50,5,.7),(49,6,1)],T[44]+.05,.235,bsn,.11);tick(T[44]+.2,.12);cloth(T[44]+.05,.7,.16);snore(T[44]+.5,.10);squeak(T[44]+1.0,520,.05,.2)
for i in range(4):lidpop(T[45]+.08+i*.22,.45);popp(T[45]+.10+i*.22,.25,240+60*i)
scream(T[45]+.3,.9,.06,560);riser(T[45],T[46],.12);grind(T[46],.6,.40);lidpop(T[46]+.05,.7);brass(38,T[46]+.1,.8,.12);brass(44,T[46]+.1,.8,.10);scream(T[46]+.2,.6,.06,700)
riser(T[47],T[48]+.02,.24);whoosh(T[47]+.05,1.2,.4,60,1200,0);t=T[47];i=0
while t<T[48]-.05:taiko(t,.35+.06*i);pulse(t,t+.19,[38,50],.095,.12,800+90*i);i+=1;t+=.19
k=T[48]+.02;boom(k,.7,30,1.4);brass(38,k,.6,.11);brass(45,k,.6,.09)
t=T[48]+.1;i=0
while t<D-.35:
    tick(t,.16 if i%2==0 else .10);pulse(t,t+.25,[38,38],.125,.055+.0025*i,420+22*i)
    if i%4==0:taiko(t,.30)
    i+=1;t+=.25
o=ph('one',67)-.05;tw=ph('two',69)-.05
for t,a in((o,(77,81,84)),(tw,(74,77,82))):chime(t,a,.07,.07);stomp(t,.55);popp(t,.25,300)
seq([(77,0,.5),(77,.5,.5),(84,1,1.4)],ph('baby',68)+.32,.13,brass,.05);cloth(T[50]+.3,.4,.24);snore(T[51]+.2,.08)
heart(T[51]+.2,.45);heart(T[51]+.95,.45);heart(T[51]+1.5,.5)
sub(24,T[51],D-.1,.24,.6,.3);cluster(T[51]+.3,D-.15,.012,78,1.0,.3);riser(T[51]+.8,D-.2,.16);bell(D-.55,.22,98)
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]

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
