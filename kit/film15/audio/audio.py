import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2145/30;N=int(SR*D);rs=np.random.RandomState(11)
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
bed(0,T[3],wind(90,600),.05,.0,.2);birds(T[3],T[8],.028,1.1);bed(T[3],T[8],wind(200,1300),.016)
crickets(T[8],T[13],.022);bed(T[13],T[17],wind(120,900),.030);birds(T[13],T[17],.016,.7);bed(T[17],T[26],wind(60,340),.022)
bed(T[26],T[32],wind(60,520),.075,.3,.2);bed(T[32],T[37],wind(120,1000),.085,.3,.3);crickets(T[37],T[38],.02);bed(T[38],T[39],wind(60,300),.03);bed(T[39],D,wind(70,600),.085,.2,.2)
# ================= hook
taiko(0,1.0);sub(25,0,3.1,.24,.01,.2);brass(37,0,1.0,.14);brass(44,0,1.0,.10);brass(50,0,.9,.08);roar(.03,.9,.22,55);scream(.06,.7,.045,640)
pulse(0,T[2]+.6,[37,37,40,37,38,37,41,37],.15,.11,600);[taiko(t,.5) for t in(.47,.94,1.4)];creak(.2,.7,.08,120,180);[squeak(.35+i*.3,700+60*i,.05,.12) for i in range(4)]
b=T[1];whoosh(b,.6,.35,120,1800,.6);stomp(b,1.0);boom(b,.7,32,1.4);scream(b+.05,.8,.08,600);brass(38,b,.7,.12);brass(45,b,.7,.09)
riser(T[2]-.2,T[2]+.62,.18);g=T[2]+.62;stomp(g,1.5);boom(g,1.1,26,2.2);whoosh(g-.3,.5,.4,60,900,.9);brass(31,g,1.3,.16);brass(38,g,1.3,.13);brass(39,g,1.3,.09);whoosh(g+.15,1.0,.5,150,3000,.3);scream(g+.1,1.1,.09,420);choir([38,39,45],g,T[3],.06,.2,.3)
# ================= the footprint: tiptoe
seq([(43,0,.8),(46,1,.8),(45,2,.8),(42,3,1.4)],T[3]+.02,.235,bsn,.09);step(T[3]+.05,.2,90,900);step(T[3]+.3,.2,90,900);creak(T[3],.35,.10,240,380)
r0=T[4]+.02;boom(r0,.8,30,2.2);sub(26,r0,T[5]+.6,.2,.05,.3);brass(38,r0,1.4,.10);brass(44,r0,1.4,.08);cluster(r0,T[5],.010,78,.4,.3);whoosh(r0,1.3,.18,200,1400,.6)
seq([(43,0,.6),(46,2,.6),(50,4,.6),(49,6,.6),(43,8,.6),(42,10,1.4)],T[5]+.05,.21,bsn,.09);seq([(74,1,.5),(77,3,.5),(75,5,.5),(73,7,.5),(74,9,.5)],T[5]+.05,.21,C_(glock),.05);[tick(T[5]+.35+i*.35,.10) for i in range(5)];whoosh(T[5]+1.0,1.5,.12,200,1500,.7)
# ================= the party: a fast silly polka in C
b=.20;t0=T[6]+.02;oompah(t0,T[12]-.05,b,[48,48,53,55],[(64,67),(64,67),(65,69),(65,71)],1.05)
mel=[(79,0,.4),(81,.5,.4),(79,1,.8),(76,2,.8),(72,3,.8),(77,4,.4),(79,4.5,.4),(77,5,.8),(74,6,1.6),(76,8,.8),(76,9,.4),(77,9.5,.4),(79,10,.8),(84,11,.8),(83,12,.8),(81,13,.8),(79,14,1.7),(79,16,.4),(81,16.5,.4),(79,17,.8),(76,18,.8),(72,19,.8),(81,20,.8),(79,21,.8),(77,22,1.6),(76,24,.8),(79,25,.8),(74,26,.8),(77,27,.8),(72,28,1.8),(84,31,.4),(83,31.5,.4),(81,32,.8),(77,33,.8),(79,34,.8),(76,35,.8),(74,36,.8),(71,37,.8),(72,38,1.8)]
seq(mel,t0,b,clar,.055,end=T[12]);seq(mel,t0,b,C_(glock),.03,12,end=T[12]);seq([(m-12,a,d) for m,a,d in mel],t0,b,brass,.045,end=T[8])
[laugh(T[6]+.1+i*.5,4,460+i*110,.045,(-1)**i*.5) for i in range(4)];[step(T[6]+.05+i*.2,.12,150,1600,rs.uniform(-.6,.6)) for i in range(11)];cloth(T[7]+.1,.8,.14);bark(T[7]+.35);bark(T[7]+.6);[popp(T[7]+.2+i*.3,.12,300+60*i) for i in range(3)]
[snore(T[8]+.2+i*.95,.10,(-.3,.3)[i%2]) for i in range(2)];cloth(T[8]+.1,.4,.10);[squeak(T[8]+.4+i*.3,600+80*i,.035,.1) for i in range(5)]
snore(T[9]+.05,.12);creak(T[9]+.2,.35,.07,200,260)
seq([(67,0,.5),(66,1,.5),(65,2,1.0)],T[10]+.12,.2,brass,.07);snore(T[10]+.1,.10,-.3);taiko(T[10]+.75,.25)
sh_=ph('shoes',17)-.12;grind(T[11]+.1,.5,.20);knock(sh_-.45,.5);[squeak(sh_-.1+i*.13,820+(-1)**i*160,.05,.12) for i in range(4)];popp(sh_+.02,.2,260)
# nobody looked up
sub(23,T[12],T[13],.26,.1,.15);cluster(T[12]+.05,T[13],.014,76,.2,.1);choir([38,39,44],T[12]+.2,T[13],.06,.3,.1);heart(T[12]+.1,.5);heart(T[12]+.62,.5);groan(T[12]+.25,.7,50,44,.16)
# ================= the hole and the doorbell
b=T[13];boom(b,.5,34,1.5);brass(37,b,1.0,.08);cello(49,b+.1,1.5,.07);cello(52,b+.5,1.2,.05);debris(b+.1,14,1.4,.08);[drip(b+.5+i*.55,.07) for i in range(3)]
seq([(55,0,.8),(54,1,.8),(52,2,.8)],T[14]+.05,.30,bsn,.08);db=ph('doorbell',22)-.02;ding(db+.05,.30);click(db,.25,1500)
ding(T[15]+.12,.22);bark(T[15]+.78,.12);bsn(43,T[15]+.62,.16,.09);bsn(42,T[15]+.84,.24,.09)
# ================= up the hill, the list
st=.17;t=T[16]+.02;i=0
while t<T[17]-.05:
    r=[43,43,46,48,50,48,46,42][(i//2)%8];pulse(t,t+st,[r,r+12],st/2,.10,900);hat(t,.03)
    if i%2==0:taiko(t,.35)
    step(t,.18,120,1500,(-1)**i*.2);i+=1;t+=st
seq([(67,0,1.8),(70,2,1.8),(74,4,1.8),(73,6,1.8),(74,8,2)],T[16]+.02,st,brass,.07,end=T[17])
q=T[17]+.12;cloth(q,.6,.30);creak(q,.4,.10,180,320);boing(q+.35,.14);cloth(T[17]+1.0,.45,.2);chime(T[17]+1.15,(86,89,93),.05,.07)
b=.19;t=T[17]+.5;i=0;rr=[50,57,62,58,49,57,61,57]
while t<T[20]-.05:pluck(rr[i%8]+(12 if (i//8)%2 else 0),t,.075,(-.25,.25)[i%2]);i+=1;t+=b
pad([50,57,62],T[18],T[20],.05,900,.4,.2);seq([(74,0,2.6),(77,3,2.6),(76,6,2.6),(73,9,2.6)],T[18]+.02,b*1.02,clar,.05,end=T[20]);cloth(T[18],1.2,.07);[tick(T[19]+.1+i*.2,.10) for i in range(8)];riser(T[20]-.6,T[20]+.05,.10)
h=T[20]+.06;boom(h,.5,36,1.3);bell(h,.22,146);cluster(h,T[21],.010,81,.1,.2)
# ================= what he was really doing
[stomp(T[21]+.05+i*.45,.55) for i in range(4)];sub(26,T[21],T[22],.18,.2,.4);pad([50,53,57],T[21],T[22],.06,700,.3,.3);cello(57,T[21]+.1,1.4,.08);cello(53,T[21]+.1,1.4,.06);groan(T[21]+.4,.7,70,58,.10)
TH=[(72,0,1),(77,1,1.5),(76,2.5,.5),(74,3,1),(72,4,2),(70,6,1),(69,7,1.5),(70,8.5,.5),(72,9,3)]
b=.245;seq(TH,T[22]+.05,b,C_(cel),.10,end=T[23]-.05);pad([53,57,60,65],T[22],T[23],.06,1500,.2,.3);[pluck(m,T[22]+.05+i*b,.07,(-.3,.3)[i%2]) for i,m in enumerate([41,60,65,46,62,65])];cloth(T[22]+.15,.8,.14)
cluster(T[23],T[24],.013,77,.15,.2);sub(23,T[23],T[24],.24,.1);groan(T[23]+.1,1.3,46,54,.22);[heart(T[23]+.1+i*.6,.45) for i in range(3)];squeak(T[23]+.5,640,.05,.2);squeak(T[23]+1.0,700,.05,.2)
# the empty name
b=.24;t=T[24]+.05;i=0
while t<ph('mine',39)-.4:pluck([50,53,57,53,49,53,56,53][i%8],t,.08,(-.2,.2)[i%2]);tick(t,.05);i+=1;t+=b
cello(50,T[24]+.2,2.0,.06);m=ph('mine',39)-.08;stomp(m,1.0);boom(m,.8,29,1.6);brass(38,m,.9,.12);brass(44,m,.9,.10);brass(45,m,.9,.07);cloth(m,.35,.18)
# ================= that night
c=ph('came',41)-.35;[click(T[26]+.08+i*.07,.14,900) for i in range(7)];grind(T[26]+.05,1.1,.38);lidpop(c,.7);boom(c,1.0,27,2);creak(c,.6,.18,100,190);debris(c,18,.9,.10);brass(33,c,1.2,.14);brass(40,c,1.2,.11);brass(41,c,1.2,.09);scream(c+.1,.8,.07,720)
sub(22,T[27],T[29],.28,.05,.4);choir([38,39,45,50],T[27],T[28]+.2,.09,.15,.3);growsnd(T[27]+.05,.5,40,90,.5);roar(T[27]+.3,1.0,.13,50);taiko(T[27],.9);taiko(T[27]+.48,.6);taiko(T[27]+.96,.6)
whoosh(T[28],.8,.35,80,1100,.6);stomp(T[28]+.7,.8);brass(38,T[28]+.72,.9,.11);brass(44,T[28]+.72,.9,.09);scream(T[28]+.75,.7,.05,430)
pad([49,50,56],T[29],T[30],.05,500,.4,.3);[heart(T[29]+.1+i*.62,.5) for i in range(5)];glock(97,T[29]+.4,.05);glock(98,T[29]+1.0,.05)
cloth(T[31]+.08,.5,.30);seq([(50,0,.5),(49,1,.5),(50,2,.5),(46,3,.7)],T[31]+.45,.2,bsn,.07);chatter(T[31]+.6,.7,.05)
# ================= it is shivering: their theme, slow
b=.30;seq(TH,T[32]+.1,b,C_(lambda m,t,g:piano(m-12,t,g)),.12,end=T[34]);pad([46,53,58,62],T[32]+.1,T[33]+.2,.06,1300,.4,.4);pad([41,53,57,60],T[33],T[34]+.3,.07,1300,.4,.4);chatter(T[33]+.05,1.35,.18);chatter(T[34]+.02,1.0,.16);chatter(T[34]+1.9,1.1,.10);groan(T[33]+.2,1.1,56,50,.14);sub(26,T[33],T[35],.14,.3,.5)
b=.34;seq(TH,T[34]+.15,b,cello,.09,-12,end=T[35]+.2);seq(TH,T[34]+.15,b,C_(cel),.06,end=T[35]);pad([38,50,57,62],T[34],T[34]+1.6,.07,1100,.4,.4);pad([41,53,57,60],T[34]+1.5,T[35]+.2,.07,1100,.4,.4);drip(T[34]+1.4,.12);drip(T[34]+2.5,.12)
# ================= the choice
b=.25;t=T[35]+.02;i=0
while t<T[37]-.05:pluck([41,53,57,60,46,53,58,62][i%8],t,.09,(-.25,.25)[i%2]);i+=1;t+=b/1.0
pad([53,57,60],T[35],T[36],.06,1500,.3,.2);cloth(T[35]+.1,1.0,.10);cloth(T[36]+.05,.7,.28);seq([(77,0,1),(76,1,.5),(77,1.5,1.5)],T[36]+.05,.28,C_(cel),.09);pad([46,53,58,62],T[36],T[37],.07,1800,.15,.2)
sub(24,T[37],T[38],.22,.1,.2);pulse(T[37],T[38],[37,37,38,37],.13,.10,600);cluster(T[37]+.2,T[38],.010,79,.4,.2);[squeak(T[37]+.1+i*.2,600+40*i,.04,.1) for i in range(7)]
[heart(T[38]+.05+i*.36,.4) for i in range(2)];cloth(T[38],.4,.14)
cello(53,T[39],1.5,.10);cello(49,T[39]+.05,1.5,.08);pad([49,53,56],T[39],T[40],.06,700,.2,.2);[stomp(T[39]+.2+i*.7,.7) for i in range(2)];scream(T[39]+.15,1.2,.05,380)
riser(T[40],T[41]+.02,.24);whoosh(T[40]+.1,1.3,.4,60,1200,.7);t=T[40];i=0
while t<T[41]-.05:taiko(t,.35+.06*i);pulse(t,t+.19,[38,50],.095,.12,800+90*i);i+=1;t+=.19
k=T[41]+.02;boom(k,.7,30,1.4);brass(38,k,.6,.11);brass(45,k,.6,.09)
t=T[41]+.1;i=0
while t<D-.35:
    tick(t,.16 if i%2==0 else .10);pulse(t,t+.25,[38,38],.125,.055+.0025*i,420+22*i)
    if i%4==0:taiko(t,.30)
    i+=1;t+=.25
o=ph('one',65)-.05;tw=ph('two',66.6)-.05
for t,a in((o,(77,81,84)),(tw,(74,77,82))):chime(t,a,.07,.07);stomp(t,.55);popp(t,.25,300)
cloth(T[42]+.45,.4,.22);cloth(T[43]+.45,.4,.24);chatter(T[42]+.1,1.2,.05);chatter(T[44]+.2,2.4,.07);heart(T[44]+.2,.45);heart(T[44]+.95,.45);heart(T[44]+1.6,.5);heart(T[44]+2.2,.55)
sub(24,T[44],D-.1,.24,.6,.3);cluster(T[44]+.3,D-.15,.012,78,1.0,.3);choir([38,45,50],T[44]+1.2,D-.12,.07,.8,.3);riser(T[44]+1.4,D-.2,.16);bell(D-.55,.22,98)
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]
for b_ in(mus,wr):gt(b_,T[12]-.02,T[12]+.5,.35);gt(b_,ph('Hide',46)-.12,ph('Hide',46)+.5,.12);gt(b_,ph('mine',39)-.35,ph('mine',39)-.14,.1)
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
