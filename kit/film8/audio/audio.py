import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2757/30;N=int(SR*D);rs=np.random.RandomState(11)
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
# ================= ambience
bed(0,T[4],wind(90,600),.05,.0,.2);crickets(T[3],T[4],.02)
birds(T[4],T[10],.018,.8);bed(T[4],T[10],wind(200,1200),.014)
bed(T[10],T[17],wind(80,520),.06,.3,.3);crickets(T[10],T[14],.018)
birds(T[17],T[18],.04,1.4);bed(T[18],T[19],wind(80,600),.05)
crickets(T[19],T[27],.016);bed(T[27],T[33],wind(80,520),.05);bed(T[33],T[41],wind(120,900),.055)
bed(T[41],T[55],wind(50,300),.05,.3,.1);bed(T[55],T[58],wind(60,900),.13,.1,.4)
birds(T[58],T[60],.035,1.2);bed(T[58],T[60],wind(200,1400),.02);crickets(T[60],T[64],.014);bed(T[64],D,wind(60,500),.10,.2,.1)
# ================= hook
taiko(0,1.0);sub(25,0,3.0,.24,.01,.2);brass(37,0,1.0,.14);brass(44,0,1.0,.10);brass(50,0,.9,.08);roar(.03,.9,.24,58);scream(.06,.8,.05,620)
pulse(0,T[2],[37,37,40,37],.15,.11,600);[taiko(t,.5) for t in(.47,.94,1.4,1.75)];creak(.2,.7,.08,120,180);riser(1.0,T[2]+.1,.16);[tick(1.0+i*.13,.05+.008*i) for i in range(8)]
b=T[2]+.02;whoosh(b,.6,.4,120,1800,.6);stomp(b,1.1);boom(b,.9,30,1.8);brass(38,b,.75,.15);brass(45,b,.75,.12);brass(51,b,.75,.09);scream(b+.05,.8,.10,560);cloth(b,.5,.2)
# the short blanket
crickets(T[3],T[4],.02);slide(T[3]+.05,420,900,.28,.12);cloth(T[3]+.05,.3,.14);slide(T[3]+.53,900,420,.28,.12);cloth(T[3]+.53,.3,.14);bsn(38,T[3]+1.0,.16,.09);bsn(37,T[3]+1.24,.26,.09)
# ================= everybody's trick: a tiptoe polka in G
b=.235;t0=T[4]+.02;oompah(t0,T[9]+.05,b,[43,43,48,50],[(59,62),(59,62),(60,64),(60,66)],1.0)
mel=[(74,0,.8),(71,1,.8),(74,2,.8),(71,3,.8),(72,4,.4),(74,4.5,.4),(76,5,.9),(74,6,1.6),(69,8,.8),(72,9,.8),(76,10,.8),(72,11,.8),(74,12,.4),(72,12.5,.4),(71,13,.9),(67,14,1.6),(74,16,.8),(71,17,.8),(74,18,.8),(79,19,.8),(78,20,.4),(76,20.5,.4),(74,21,.9),(72,22,1.6),(71,24,.8),(74,25,.8),(72,26,.8),(66,27,.8),(67,28,1.6),(79,30,.5),(74,31,.5),(71,32,.8),(72,33,.8),(74,34,1.2)]
seq(mel,t0,b,clar,.05,end=T[9]);seq(mel,t0,b,C_(glock),.028,12,end=T[8])
[step(T[4]+.1+i*.19,.08,150,1500,(-1)**i*.4) for i in range(7)]
for i in range(4):popp(T[5]+.42*i+.02,.10,240);step(T[5]+.42*(i+1),.22,60,500)
stomp(T[5]+1.62,.35);boing(T[5]+1.64,.22);cloth(T[5]+1.6,.3,.16)
rip(T[6]+.08,.80,.22);popp(T[6]+.9,.12)
[lick(T[7]+.75+i*.24,.18) for i in range(4)];squeak(T[7]+.35,900,.08,.2);[tick(T[7]+.2+i*.12,.05) for i in range(12)]
seq([(67,0,.9),(71,1,.9),(74,2,.9),(79,3,2.6)],T[8]+.05,.27,brass,.06);cloth(T[8],1.4,.06);cloth(T[9]+.18,.4,.25);slide(T[9]+.2,900,380,.35,.14);seq([(43,0,.9),(42,1,1.4)],T[9]+.35,.2,bsn,.10)
# ================= midnight
for i in range(3):bell(T[10]+.02+i*.86,.30 if i<2 else .2,98)
sub(25,T[10],T[17],.17,.3,.4);pulse(T[10],T[17],[37,37,38,37,37,40,38,37],.215,.10,520);pad([49,52,56],T[10],T[12],.05,700,.4,.3);[stomp(T[10]+.62+i*.82,.35) for i in range(1)];rumble(T[10]+.3,1.0,.3,110)
s=T[11]+.42;stomp(s,1.4);boom(s,1.0,30,2);debris(s,20,.8,.12);scream(s+.05,.8,.05,700);brass(37,s,.6,.12);brass(43,s,.6,.10)
L=T[12]+.12;grind(T[12],.35,.3);lidpop(L,.55);growsnd(L,.3,50,120,.6);creak(L+.1,.6,.14,140,260);chime(L+.35,(73,76,80),.05,.09);roar(L+.3,.7,.12,60)
for i in range(3):lidpop(T[13]+.02+i*.13,.40);popp(T[13]+.02+i*.13,.14,300+80*i)
scream(T[13]+.2,.7,.035,600);scream(T[13]+.3,.6,.03,760)
seq([(49,0,.5),(52,1,.5),(51,2,.5),(55,3,.9)],T[14]+.05,.29,bsn,.10);cluster(T[14],T[15],.010,79,.3,.1);chatter(T[14]+.1,1.0,.05);heart(T[14]+.3,.35);heart(T[14]+.9,.35)
glock(97,T[15]+.12,.08);glock(98,T[15]+.36,.06);riser(T[15],T[16],.14);k=T[16]+.05;stomp(k,.9);whoosh(k,.6,.4,150,2400,.5);cloth(k,.45,.22);scream(k+.03,.55,.09,650);brass(38,k,.5,.12);brass(44,k,.5,.10)
[piano(m,T[17]+.1+i*.42,.075,(-.2,.2)[i%2]) for i,m in enumerate([61,56,52,49])];cello(49,T[17]+.1,1.9,.06);cello(56,T[17]+.8,1.3,.05)
seq([(37,0,.8),(40,1,.8),(39,2,.8),(37,3,1.0)],T[18]+.02,.40,bsn,.10);[stomp(T[18]+.55+i*.70,.5) for i in range(2)];cloth(T[18]+.2,1.3,.12);sub(25,T[18],T[19],.15)
# ================= brother and sister: a small waltz in F (their theme)
TH=[(72,0,1),(77,1,1.5),(76,2.5,.5),(74,3,1),(72,4,2),(70,6,1),(69,7,1.5),(70,8.5,.5),(72,9,3)]
b=.30;seq(TH,T[19]+.05,b,C_(cel),.085,end=T[21]);pad([53,57,60,65],T[19],T[21],.055,1700,.2,.3);[pluck(m,T[19]+.05+i*b,.09,(-.3,.3)[i%2]) for i,m in enumerate([41,60,65,46,62,65,48,64,67][:9])];laugh(T[19]+.1,4,700,.05,.3);laugh(T[19]+.3,3,520,.05,-.3)
g2=[l for l in W if l[1].startswith('grew')][0][0];kk=[l for l in W if l[1]=='kept'][0][0]-.12
for i,a in enumerate((T[21]+.18,kk-.1,kk+.2,kk+.45)):slide(a,360*(1.26**i),560*(1.26**i),.17,.17);popp(a+.14,.22,330*(1.2**i))
nb=[l for l in W if l[1].lower().startswith('not')][0][0]-.12;s2=nb-1.05
slide(T[22]+.1,420,840,.3,.12);cloth(T[22]+.1,.3,.16);slide(s2,840,420,.25,.12);cloth(s2,.3,.16);seq([(43,0,.6),(47,1,.6),(50,2,.6),(47,3,.6),(43,4,.6),(47,5,.6)],T[22]+.05,.33,bsn,.07);bsn(42,nb+.02,.16,.11);bsn(41,nb+.28,.3,.11)
# ================= three tries
b=.20;oompah(T[23]+.02,T[26]-.02,b,[45,45,50,52],[(60,64),(60,64),(62,65),(62,68)],1.0);seq([(76,0,.7),(75,1,.7),(76,2,.7),(72,3,.7),(69,4,1.6),(71,6,.7),(72,7,.7),(74,8,.7),(73,9,.7),(74,10,.7),(71,11,.7),(68,12,1.6),(76,14,.7),(76,15,.7),(77,16,.7),(76,17,.7),(74,18,.7),(72,19,.7),(71,20,1.4)],T[23]+.02,b,clar,.05,end=T[26])
creak(T[23]+.1,.45,.16,240,420);boing(T[23]+.88,.3);[popp(T[24]+.02+i*.36,.12,260) for i in range(2)];slide(T[24]+.72,800,300,.25,.14);stomp(T[24]+.97,.5);cloth(T[24]+.95,.3,.2);[squeak(T[25]+.25+i*.45,620,.05,.3) for i in range(2)]
sh=[l for l in W if l[1].startswith('shut')][0][0]+.0;sq=T[26]
import re
sl=sh;whoosh(sl-.05,.25,.3,200,2500,.9);knock(sl+.12,1.0);stomp(sl+.12,.6);scream(sl+.2,.9,.12,760);chime(sl+.16,(92,89,92,89),.05,.09);[step(sl+.55+i*.30,.2,80,600) for i in range(3)]
# ================= last night
sub(24,T[27],T[30],.22,.2,.4);grind(T[27]+.15,1.0,.40);[click(T[27]+.15+i*.07,.14,900) for i in range(6)];lidpop(T[27]+.85,.4);cluster(T[27]+.3,T[30],.011,78,.6,.3);creak(T[27]+.7,.7,.16,110,190);debris(T[27]+.3,16,1.0,.08);brass(36,T[27]+.8,.9,.09);[heart(T[28]+i*.62,.42) for i in range(4)];groan(T[29],1.0,52,46,.14);chatter(T[29]+.1,.8,.06)
sd=[l for l in W if l[1]=='slid'][0][0]-.1;cloth(sd,.8,.18);chime(sd+.1,(77,81,84,89),.05,.16)
b=.34;seq(TH,T[30]+.55,b,C_(lambda m,t,g:piano(m-12,t,g)),.10,end=T[32]-.2);seq(TH,T[30]+.55,b,C_(cel),.05,end=T[32]-.2);pad([46,53,58,62],T[30]+.4,T[31],.06,1300,.5,.5);pad([41,53,57,60],T[31],T[32]-.1,.06,1300,.4,.2);cello(65,T[31]+.1,1.5,.05);sub(25,T[31]+1.2,T[32],.18,.5,.05);riser(T[32]-.55,T[32]+.1,.14)
k=T[32]+.10;stomp(k,1.3);boom(k,.9,28,1.8);whoosh(k,.8,.45,100,2000,.5);scream(k+.03,.9,.12,880);brass(37,k,1.0,.15);brass(44,k,1.0,.12);brass(49,k,1.0,.10);brass(50,k,1.0,.06);thunder(k,.3)
# ================= chase 160 bpm, D minor
rt=T[33]+.02;st=.1875;i=0;t=rt;pr=[38,38,41,43,46,45,38,36]
while t<T[39]-.05:
    r=pr[int((t-rt)/.75)%8];pulse(t,t+st*1.05,[r,r+12],st/2,.12,900+400*((t-rt)/7));pluck(r+24,t,.09,.3);pluck(r+31,t+st/2,.07,-.3)
    if i%2==0:taiko(t,.5)
    else:snare(t,.10)
    hat(t,.03);hat(t+st/2,.02);i+=1;t+=st
seq([(62,0,1.8),(65,2,1.8),(69,4,1.8),(68,6,.9),(69,7,.9),(74,8,3.6),(72,12,.9),(70,13,.9),(69,14,1.8),(65,16,1.8),(64,18,1.8),(62,20,3.6),(69,24,1.8),(70,26,1.8),(74,28,3.6)],rt,st,brass,.085,end=T[39]);seq([(50,0,3.6),(53,4,3.6),(58,8,3.6),(57,12,3.6),(50,16,3.6),(49,20,3.6),(50,24,6)],rt,st,brass,.07,end=T[39])
cloth(T[33]+.35,.3,.2);step(T[33]+.95,.4,60,600);knock(T[34]+.02,.5);[step(T[34]+i*.165,.16,150,1600,(-1)**i*.2) for i in range(14)];[stomp(T[35]+.35+i*.5,.45) for i in range(4)];[step(T[37]+.05+i*.2,.12,150,1500) for i in range(2)];laughless=0
[stomp(T[38]+.3+i*.4,.8) for i in range(3)];scream(T[38]+.1,1.0,.04,900);[squeak(T[38]+.3+i*.4,500,.05,.2) for i in range(3)]
cluster(T[39],T[40],.013,77,.2,.2);sub(24,T[39],T[40],.22,.1);groan(T[39]+.25,.9,60,82,.2);chatter(T[39]+.4,.7,.07);cello(50,T[39],1.1,.08);cello(51,T[39]+.1,1.0,.07)
# ================= his room: a crooked waltz
b=.29;t0=T[40]+.05;i=0;t=t0;rr=[38,38,43,45,38,46,45,38]
while t<T[47]-.1:
    r=rr[(i//3)%8]
    if i%3==0:bsn(r,t,b*.6,.075)
    else:pluck(r+24+(3 if i%3==1 else 7),t,.075,(-.25,.25)[i%2]);tick(t,.03)
    i+=1;t+=b
seq([(74,0,2),(73,2,1),(74,3,2),(69,5,1),(70,6,1),(69,7,1),(67,8,1),(69,9,3),(77,12,2),(76,14,1),(74,15,2),(73,17,1),(74,18,1),(76,19,1),(73,20,1),(74,21,3),(81,24,2),(80,26,1),(81,27,2),(77,29,1),(76,30,2),(74,32,3)],t0,b,clar,.05,end=T[47]);seq([(74,0,2),(73,2,1),(74,3,2),(69,5,1),(70,6,1),(69,7,1),(67,8,1),(69,9,3),(77,12,2),(76,14,1),(74,15,2),(73,17,1),(74,18,1),(76,19,1),(73,20,1),(74,21,3)],t0,b,C_(glock),.035,12)
cloth(T[40]+.1,.4,.14);step(T[40]+.5,.2,90,700);[(whoosh(T[41]+.3+i*1.1,.4,.10,600,4000),cloth(T[41]+.5+i*1.1,.3,.10)) for i in range(3)];[step(T[43]+.1+i*.28,.12,120,1200) for i in range(4)];cloth(T[44],.6,.22);[squeak(T[45]+.15+i*.33,500+70*i,.045,.16,) for i in range(4)]
pl=[l for l in W if l[1].startswith('pillows')][0][0]-.12;stomp(pl,.9);boing(pl+.03,.3);cloth(pl,.4,.25);[squeak(pl+.05+i*.05,700+i*130,.05,.2) for i in range(4)]
# ================= he is afraid
cloth(T[47]+.35,.6,.25);sub(24,T[47]+.5,T[52],.22,.5,.3);cluster(T[47]+1.0,T[52],.010,79,1.2,.3);chatter(T[48]+.02,1.1,.16);[creak(T[48]+.1+i*.3,.2,.07,220,280) for i in range(4)];pad([38,45,50,53],T[47],T[49],.05,600,.6,.4)
[heart(T[49]+.1+i*.85,.45) for i in range(5)];cello(57,T[49]+.1,1.4,.07);cello(56,T[50],1.4,.08);cello(50,T[51],1.5,.08);grind(T[50]+.75,.7,.35);debris(T[50]+.7,14,.8,.06);[drip(T[49]+.4+i*.7,.05) for i in range(3)];pad([49,50,56],T[50],T[52],.05,500,.4,.4)
# ================= the pull
rt=T[52];st=.21;t=rt;i=0
while t<T[54]-.05:pulse(t,t+st,[38,50],st/2,.11,700+900*(t-rt)/2.4);taiko(t,.25+.12*i/3);i+=1;t+=st
riser(T[52]+.5,T[54]+.1,.2);cloth(T[52]+.45,.3,.2);creak(T[53],.6,.18,200,460);cloth(T[53]+.05,.8,.34);scream(T[53]+.1,.5,.05,340)
q=T[54]+.28;popp(q,.9,260);boing(q+.05,.5);chime(q+.1,(86,90,93,98),.07,.06);[squeak(q+.45+i*.28,900+(-1)**i*200,.07,.14) for i in range(4)];seq([(50,0,.5),(54,1,.5),(57,2,.5),(62,3,1.2)],q+.45,.22,bsn,.09)
# ================= something bigger
r0=T[55]+.1;grind(r0-.1,1.0,.6);lidpop(r0+.2,.8);sub(20,T[55],T[57]-.1,.34,.15,.1);brass(26,r0,1.9,.17);brass(33,r0,1.9,.14);brass(38,r0+.1,1.7,.12);brass(39,r0+.1,1.7,.08);choir([38,39,45,50],T[55]+.2,T[57],.08,.3,.3);thunder(r0+.2,.5);rumble(r0,2.4,.45,90);creak(r0,.9,.2,70,120)
g=T[56]+.62;whoosh(g-.35,.5,.5,60,900,.9);stomp(g,1.5);boom(g,1.2,24,2.2);roar(g+.12,.8,.18,150);whoosh(g+.15,.9,.5,150,3000,.3);cloth(g+.1,.7,.3)
cloth(T[57]+.05,.7,.14);drip(T[57]+.75,.10)
# ================= home: their theme, whole band
b=.235;t0=T[58]+.03;TH2=TH+[(72,12,1),(77,13,1.5),(79,14.5,.5),(81,15,1),(82,16,2),(81,18,1),(79,19,1.5),(76,20.5,.5),(77,21,2.4)]
seq(TH2,t0,b,brass,.075,-12,end=T[62]);seq(TH2,t0,b,clar,.05,end=T[62]);seq(TH2,t0,b,C_(glock),.05,12,end=T[62])
i=0;t=t0;rt_=[41,46,48,41,41,46,48,41]
while t<T[62]-.1:
    r=rt_[(i//3)%8]
    if i%3==0:bsn(r,t,b*.7,.08);taiko(t,.35);sub(r-12,t,t+b*2.5,.10,.01,.1)
    else:
        for h in(19,24):pluck(r+h,t,.06,.25)
        hat(t,.03);snare(t,.04)
    i+=1;t+=b
pad([53,57,60,65],T[58],T[62],.06,2200,.2,.3);[step(T[58]+.05+i*.15,.12,150,1600,rs.uniform(-.6,.6)) for i in range(16)];[laugh(T[58]+.2+i*.55,4,480+i*90,.04,(-1)**i*.5) for i in range(4)];cloth(T[58],2.4,.09);whoosh(T[59]+.05,1.2,.25,200,2200,.7);cloth(T[59],1.3,.18);cloth(T[61]+.05,.3,.2);chime(T[61]+.35,(89,93,96),.06)
# ================= except the mayor
seq([(43,0,.8),(47,1,.8),(50,2,.8),(55,3,.8),(54,4,.4),(50,5,.8),(43,6,1.2)],T[62]+.03,.30,bsn,.10);seq([(67,0,.5),(71,2,.5),(74,4,.5)],T[62]+.03,.30,brass,.05)
bg_=[l for l in W if l[1]=='big'][-1][0]-.12;slide(bg_,500,1000,.42,.14);cloth(bg_,.5,.2);popp(bg_+.45,.25,380)
e=T[64];sub(20,e+.05,D-.1,.36,.2,.4);grind(e+.08,.9,.55);lidpop(e+.35,.6);cluster(e+.2,D-.2,.013,76,.8,.3);brass(26,e+.5,1.4,.15);brass(33,e+.5,1.4,.12);brass(39,e+.55,1.3,.09);choir([38,39,45],e+.3,D-.15,.08,.4,.4);thunder(e+.5,.4);scream(e+1.15,.75,.07,480);stomp(e+1.62,1.0)
# ================= mix
x=t_(2.4);ir=np.stack([F(ns(2.4),hi=5200)*np.exp(-x*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.5
def gt(b,t0,t1,k,f=.04):b*=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1])[:,None]
for b_ in(mus,sfx,wr,amb):gt(b_,T[54]-.02,T[54]+.24,.12);gt(b_,T[55]-.16,T[55]-.02,.05)
for b_ in(mus,wr):gt(b_,T[57]-.05,T[58]-.04,.08)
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
