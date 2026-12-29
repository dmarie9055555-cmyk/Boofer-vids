import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2790/30;N=int(SR*D);rs=np.random.RandomState(91)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
load('/home/claude/film14/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w18/list0.txt')]+[D]

# ---- new sounds: a lullaby band (celesta, clarinet, harp plucks, brushes), a trombone that ruins it, lamp chains, soft wings
def tromb(m,t,d,g=.10,p=.1,gl=0,b=1.0):   # brassy, slides into the note, a little wobble at the end
    x=t_(d+.10);f=hz(m)*2**((gl*np.exp(-x*14)+.18*np.sin(2*np.pi*5.4*x)*np.clip((x-.18)*4,0,1))/12);ph=2*np.pi*np.cumsum(f)/SR;br=np.clip(x*16,0,1)*(.65+.35*np.exp(-x*3))
    y=sum(np.sin(ph*k)/k**(1.45-.5*b*br)*(1 if k<3 else br) for k in range(1,13));e=np.clip(x*28,0,1)*np.clip((d-x)*14+1,0,1);put(mus,np.tanh(y*.9)*e,t,g,p,.28)
def lampoff(t,g=.4):click(t-.05,g*.6,1500);click(t,g,900);tri(t+.01,g*.10)
def lampon(t,g=.4):click(t,g,1900);tri(t+.02,g*.16);glowhum(t,.6,.02*g/.4,330)
def flut(t,n=6,g=.10,st=.075):[whoosh(t+i*st,.09,g*(.6+.4*(i%2)),120,1100,.5) for i in range(n)]
def breath(t,d=.9,g=.16):x=t_(d);put(wet,F(ns(d),500,3600)*np.sin(np.pi*x/d)**1.5,t,g,0,0);put(sfx,F(ns(d),900,5200)*np.sin(np.pi*x/d)**1.5,t,g*.5,0,.4)
def cluck(t,g=.08,p=0):slide(t,620,900,.05,g,p);slide(t+.07,840,560,.07,g*.8,p)
def lulb(t0,t1,b,R,Ch,g=1,hi=1):   # waltz: harp bass, two soft chords
    t=t0;i=0
    while t<t1-b*.6:
        r=R[(i//3)%len(R)];c=Ch[(i//3)%len(Ch)]
        if i%3==0:pluck(r,t,.13*g,-.2,1.4,.4);bass(r,t,b*1.6,.05*g)
        else:[pluck(h,t,.050*g,.2,.8,.5) for h in c]
        i+=1;t+=b
def tip(t0,t1,b,R,Ch,g=1):   # sneaking: pizzicato, brushes
    t=t0;i=0
    while t<t1-b*.4:
        r=R[(i//4)%len(R)];c=Ch[(i//4)%len(Ch)];pluck(r+(7 if i%4==2 else 0),t,.14*g,-.15,.4,.45)
        if i%2:[pluck(h,t,.045*g,.2,.3,.5) for h in c]
        hat(t+b/2,.016*g);i+=1;t+=b
def march(t0,t1,b,R,Ch,g=1):
    t=t0;i=0
    while t<t1-b*.4:
        r=R[(i//4)%len(R)];c=Ch[(i//4)%len(Ch)];tuba(r-12 if i%2==0 else r-5,t,b*.7,.12*g);[clar(h,t+b/2,b*.35,.028*g) for h in c]
        if i%2:snare(t,.09*g)
        else:drum(t,.26*g,58)
        hat(t+b/2,.03*g);i+=1;t+=b
AM=(57,60,64);DM=(57,62,65);E7=(56,59,62);FJ=(57,60,65);CJ=(55,60,64);G7=(55,59,65)
LUL=[(76,0,2),(72,2,1),(74,3,2),(71,5,1),(72,6,2),(69,8,1),(68,9,3),(76,12,2),(77,14,1),(76,15,2),(74,17,1),(72,18,1),(71,19,1),(74,20,1),(69,21,3)]
DAD=[(55,0,.45),(60,.5,.45),(60,1,.9),(64,2,.45),(62,2.5,.45),(60,3,.9),(67,4,1.4),(64,5.5,.45),(65,6,.45),(62,6.5,.45),(60,7,1)]
# ================= rooms
crickets(0,T[3],.010);birds(T[3],T[4],.018,1.2);crickets(T[4],T[12],.016);bed(T[10],T[12],wind(150,700),.012);crickets(T[12],T[15],.018);birds(T[15],T[19],.018,1.3);birds(T[20],T[21],.016,1.2);crickets(T[21],T[30],.012);tt(T[24],T[26],.035,.48);bed(T[30],T[36],wind(120,900),.030);bed(T[36],T[46],wind(80,520),.045);bed(T[47],T[58],wind(80,520),.040);birds(T[55],T[58],.014,1.2);birds(T[58],T[61],.020,1.4);crickets(T[61],D,.022);bed(T[62],D,wind(90,600),.030)
# ================= hook: his lullaby, wrong
stomp(.0,.7);pad([33,40,45,51],0,T[3],.09,700,.05,.3);brass(33,.0,1.2,.10);brass(39,.0,1.2,.08);yelp(.05,430,.09,.5,-.4);growsnd(.25,.12,44,70,.9);seq([(76,0,1),(72,1,1),(71,2,1),(68,3,1),(69,4,2)],.5,.40,lambda m,t,d,g:cel(m,t,g),.06,end=T[1]);flut(.6,5,.06)
k=T[1];breath(k,.75,.20);bell(k+.05,.10,110);choir([57,60,63],k,T[2]+.3,.05,.05,.3)
k=T[2];snore(k+.1,.10);creak(k+.1,.8,.07,200,320);riser(k+.3,T[3],.12);[pluck(m,k+.1+i*.28,.10) for i,m in enumerate((57,60,63,68))]
k=T[3];piano(45,k,.12);piano(52,k,.08);piano(60,k+.05,.07);cloth(k+.05,.3,.10);yelp(k+.4,520,.05,.3,-.4)
k=T[4];cello(41,k,1.2,.08);piano(65,k+.1,.07);piano(64,k+.5,.07);piano(60,k+.9,.07)
k=T[5];bell(k,.12,98);pad([33,40,46],k,T[6]+.1,.08,500,.05,.2);growsnd(k+.2,.16,40,56,.7);flut(k+.3,4,.06)
# ================= the rule: a sweet waltz
b=.27;t0=T[6]+.02;lulb(t0,T[8]-.05,b,[45,43,41,40],[AM,CJ,FJ,E7],1.0);seq(LUL,t0,b,lambda m,t,d,g:cel(m,t,g),.065,end=T[8]-.1);seq(LUL,t0,b,clar,.035,end=T[8]-.1)
z=w('goes',10)-.02;[lampoff(z+a,.45) for a in(0,.18,.26,.40,.50)]
k=T[8];pad([33,40,45,51],k,T[9],.09,600,.2,.2);[pluck(m,k+i*.22,.13,-.2,.4) for i,m in enumerate((45,46,45,51,45,46,45,52))];growsnd(k+.2,.18,42,64,.8);stomp(k+.35,.7);stomp(k+.95,.8);yelp(k+1.40,560,.09,.4,.3);brass(33,k+1.30,.5,.10);brass(39,k+1.30,.5,.08)
b=.235;t0=T[9]+.02;tip(t0,T[12]-.05,b,[48,45,41,43],[CJ,AM,FJ,G7],1.1);seq([(72,0,.45),(76,.5,.45),(79,1,.9),(77,2,.45),(76,2.5,.45),(72,3,.9),(74,4,.45),(77,4.5,.45),(81,5,.9),(79,6,.45),(77,6.5,.45),(74,7,.9),(72,8,.45),(76,8.5,.45),(79,9,.45),(84,9.5,.9),(83,11,.45),(79,11.5,.45),(76,12,.45),(74,12.5,.45),(72,13,.9),(67,14,.45),(71,14.5,.45),(72,15,.9)],t0,b,clar,.05,end=T[12]-.1)
[haha(T[9]+.2+i*.4,2,330+60*i,.03,.13,(-1)**i*.5) for i in range(3)];[lampoff(T[9]+.5+i*.22,.28) for i in range(5)]
[lampoff(T[10]+(i+1)/9,.16) for i in range(9)];[cluck(T[10]+.05+i*.13,.05,(-1)**i*.6) for i in range(8)];[cluck(T[11]+.05+i*.10,.055,rs.uniform(-.8,.8)) for i in range(11)]
k=T[12];[pluck(m,k+.05+i*.30,.14,0,.4) for i,m in enumerate((45,46,45,46))];growsnd(k+.1,.10,90,120,1.0);crackle(k+.1,14,1.1,.12)
for q,z,m in((13,w('Goodnight',18.3)+.44,45),(14,w('Goodnight',19.2)+.46,43)):bsn(m,T[q],.5,.09);bsn(m-1,T[q]+.5,.35,.09);lampoff(z,.4);creak(T[q]+.05,.3,.05,300,500)
# ================= dad
b=.234;t0=T[15]+.02;march(t0,T[16]+.55,b,[48,43,48,43],[CJ,G7,CJ,G7],1.1);seq([(m+12,a,d) for m,a,d in DAD],t0,b,trp,.05,end=T[16]+.5);seq([(m+12,a+8,d) for m,a,d in DAD],t0,b,trp,.05,end=T[16]+.5);[step(T[15]+.1+i*.23,.13) for i in range(11)];slap(T[15]+.95,.18)
k=T[16]+.62;[tick(T[16]+a,.12) for a in(.1,.35,.6)];ringa(k,T[17]-.02,.10,-.1);popp(k+.14,.3,300);cloth(k+.15,.25,.16)
b=.215;t0=T[17]+.02;march(t0,T[18]-.02,b,[48,43,48,41],[CJ,G7,CJ,FJ],1.0);[tromb(m,t0+a*b,d*b,.115,.15,-2 if i%3==0 else 0) for i,(m,a,d) in enumerate(DAD+[(67,8,.9),(65,9,.45),(60,9.6,1.6)]) if t0+a*b<T[18]-.1]
k=T[18];tromb(60,k,.75,.12,.1,-5);tromb(64,k,.75,.08,.2,-5);tromb(67,k,.75,.08,0,-5);crash_=F(ns(1.0),3000)*np.exp(-t_(1.0)*5);put(sfx,crash_,k,.10,0,.3);[cluck(k+.3+i*.12,.07,(-1)**i*.6) for i in range(4)]
k=T[19];snore(k+.05,.12);[tromb(m,k+a,.32,.045,.1,-3,.4) for m,a in((48,.55),(47,1.0))];seq(LUL[:4],k,.27,lambda m,t,d,g:cel(m,t,g),.045,end=T[20]-.05)
b=.215;t0=T[20]+.02;march(t0,T[21]-.05,b,[48,43],[CJ,G7],1.0);[tromb(m,t0+a*b,d*b,.10,.15,-3 if i%2 else 0) for i,(m,a,d) in enumerate(DAD) if t0+a*b<T[21]-.1];[haha(T[20]+.1+i*.22,4,420+60*(i%4),.045,.12,(-1)**i*.5) for i in range(7)]
# ================= that night
b=.34;t0=T[21]+.02;lulb(t0,w('went',33)-.05,b,[48,45,41],[CJ,AM,FJ],.9);seq([(72,0,1),(76,1,1),(79,2,1),(77,3,1),(76,4,1),(72,5,1)],t0,b,lambda m,t,d,g:cel(m,t,g),.055,end=w('went',33));[step(T[21]+.1+i*.26,.09) for i in range(3)]
lampoff(w('went',33)+.02,.55)
k=T[23];piano(65,k+.05,.10);piano(60,k+.45,.085);piano(57,k+.85,.08);cello(41,k,1.3,.09)
k=T[24];cel(76,k+.1,.05);cel(72,k+.6,.045);cel(71,k+1.1,.04);cel(69,k+1.6,.035);snore(k+1.35,.09)
k=T[25];pad([33,40,45],k,T[27],.10,420,.4,.2);[stomp(k+.15+i*.42,.45+.1*i) for i in range(4)];tick(k+.1,.12);riser(k+.6,T[26],.08)
k=T[26];breath(k,.8,.22);bell(k+.02,.13,104);cel(68,k+.1,.05);cel(63,k+.35,.05);choir([56,59,62],k,T[27]+.2,.06,.05,.3)
k=T[27];heart(k+.1,.5);heart(k+.62,.55);cello(40,k,1.3,.08);cello(46,k,1.3,.06)
# ================= he takes dad
b=.17;t0=T[28]
for i in range(int((T[32]-.08-t0)/b)):
    t=t0+i*b;R=(33,33,36,32)[(i//8)%4];taiko(t,.46 if i%4==0 else .20);bass(R+12,t,b*.8,.11);hat(t+b/2,.02);pluck(R+24+(0,3,7,3)[i%4],t,.09,.2,.3)
    if i%8 in(0,3,6):brass(R+12,t,.22,.10);brass(R+19,t,.22,.08)
[step(T[28]+i*.12,.20) for i in range(5)];yelp(T[28]+.1,430,.07,.3,-.3);cloth(T[29]+.02,.3,.14);stomp(T[29]+.02,.4)
per=np.pi/3.4;[stomp(T[30]+.02+i*per+.35,1.1) for i in range(2)];[stomp(T[31]+.1+i*per,.9) for i in range(2)];yelp(T[30]+.3,460,.07,.4,.3);snore(T[31]+.1,.11);tromb(47,T[31]+.55,.35,.05,.3,-2,.4)
k=T[32];whoosh(k+.05,.7,.55,90,900,.6);flut(k+.6,9,.12,.11);boom(k+.3,1.0,30,1.6);brass(33,k+.2,1.2,.14);brass(40,k+.2,1.2,.11);brass(45,k+.2,1.2,.11);brass(51,k+.2,1.2,.08);choir([57,60,64],k+.2,T[33],.07,.1,.2)
k=T[33];b=.22;tip(k+.02,T[34]-.05,b,[45,41],[AM,FJ],1.0);flut(k,24,.05,.075)
for i in range(4):
    z=k+(i+.30)/2.3
    if z<T[34]:clank(z,.10);bell(z,.05,880);boing(z+.03,.06)
k=T[34];riser(k,T[36]-.1,.10);flut(k,14,.10,.09);[step(k+i*.16,.15) for i in range(8)];pad([45,52,57,60],k,T[36],.08,1200,.3,.2);b=.17;[(taiko(k+i*b,.34 if i%4==0 else .15),pluck(57+(0,3,7,12)[i%4],k+i*b,.09)) for i in range(13)];[clank(T[35]+.1+i*.19,.04) for i in range(5)]
# ================= the lamp: hundreds asleep
k=T[36];bell(k,.14,110);choir([57,60,64,69],k,T[38],.09,.5,.4);pad([45,52,57],k,T[38],.07,900,.4,.4);seq(LUL,k+.2,.36,lambda m,t,d,g:cel(m,t,g),.055,end=T[38]-.2);[snore(T[37]+.1+i*.65,.10) for i in range(3)];[creak(T[36]+.5+i*.7,.4,.03,300,420) for i in range(4)]
k=T[38];[(cloth(k+i*.13,.12,.12,(-1)**i*.3),creak(k+i*.13,.1,.03,300,500)) for i in range(8)];piano(57,k+1.05,.10);piano(60,k+1.4,.09);cello(41,k+1.0,1.6,.10);sob(k+1.3,.07)
k=T[39];piano(64,k+.1,.09);piano(56,k+.5,.08);snore(k+.2,.10)
k=T[40];pad([33,40,46],k,T[41],.10,500,.2,.2);creak(k+.5,.7,.16,110,240);grind(k+.55,.6,.12);riser(k+.3,k+1.2,.10);bell(k+1.2,.14,98);brass(33,k+1.2,.5,.12);brass(39,k+1.2,.5,.10);heart(k+.2,.4)
b=.25;k=T[41];[(snare(k+.05+i*b,.07),pluck(m,k+.05+i*b,.13,0,.4)) for i,m in enumerate((48,48,52,52,55,55,60))];trp(67,k+.85,.2,.06);trp(72,k+1.08,.7,.06);[step(k+.1+i*.25,.13) for i in range(3)]
k=T[42];seq([(72,0,1),(76,1,1),(79,2,2)],k+.05,.30,lambda m,t,d,g:cel(m,t,g),.06,end=T[43]);pad([48,55,60],k,T[43],.05,900,.2,.2)
k=T[43];pad([48,55,60,64,67],k,T[44]-.02,.09,2400,.35,.05);chime(k+.3,(84,88,91,96),.06,.05);creak(k+.2,.5,.04,300,520)
k=T[44];breath(k+.28,.9,.24);pad([32,39,44,50],k,T[45]+.4,.11,520,.03,.3);bell(k,.16,92);brass(32,k,.6,.12);brass(38,k,.6,.10);[pluck(m,k+.3+i*.2,.12,0,.4) for i,m in enumerate((56,55,54,53))]
k=T[45];slide(k,700,180,1.0,.06);cel(69,k+.1,.06);cel(68,k+.5,.05);cel(63,k+.9,.045);whoosh(k+.1,.9,.25,200,1500,.5);[cloth(k+.1+i*.16,.14,.08,(-1)**i*.5) for i in range(6)]
k=T[46];[tick(k+a,.32) for a in(.02,.52)];[click(k+a,.15,1200) for a in(.02,.52)];z=k+1.12;click(z,.5,900);ringa(z+.05,T[47]+.05,.09,0);tuba(36,z,.3,.12)
# ================= six o'clock
k=T[47];snare_=[snare(k+.05+i*.085,.02+.0045*i) for i in range(int((T[49]-k-.12)/.085))];[squeak(k+.6+i*.13,900+50*i,.03,.1) for i in range(4)];bass(43,k,2.4,.09);riser(k+.9,T[49]-.05,.14)
k=T[48];[(rip(k+a,.35,.30),popp(k+a,.45,300),stomp(k+a,.4)) for a in(.30,.85)];slide(k+1.1,300,900,.4,.05)
k=T[49];boom(k,1.4,34,1.8);stomp(k,1.3);put(sfx,crash_,k,.20,0,.4);[tromb(m,k,1.15,g,p,-7) for m,g,p in((48,.13,-.2),(55,.10,.2),(60,.12,0),(64,.09,.1))];roar(k+.15,.7,.14,120);flut(k,8,.12,.08)
b=.205;t0=T[50]+.02;march(t0,T[55]-.05,b,[48,43,41,43],[CJ,G7,FJ,G7],1.35)
for rep in range(4):[tromb(m,t0+(a+rep*8)*b,d*b,.115,.1,-2 if i%3==0 else 0) for i,(m,a,d) in enumerate(DAD) if t0+(a+rep*8)*b<T[55]-.12]
for rep in range(1,4):[trp(m+12,t0+(a+rep*8)*b,d*b,.05) for i,(m,a,d) in enumerate(DAD) if t0+(a+rep*8)*b<T[55]-.12]
snore(T[50]+.4,.10);popp(T[51]+.32,.35,520);[popp(T[52]+.02+i*.055,.28,380+60*i) for i in range(6)];[popp(T[53]+rs.rand()*.5,.16,rs.uniform(300,900)) for i in range(18)];[haha(T[53]+.1+i*.15,3,360+60*(i%5),.035,.12,(-1)**i*.6) for i in range(8)];stomp(T[54],.8);roar(T[54]+.05,.5,.12,130);yelp(T[54]+.1,620,.06,.35,.4)
k=T[55];pad([48,55,60,64,67,72],k,T[58],.13,3000,1.0,.4);choir([60,64,67,72],k+.2,T[58],.09,.8,.4);[cel(m,k+.3+i*.14,.05) for i,m in enumerate((72,76,79,84,88,91))];cello(48,k,3.0,.09);trp(67,k+.75,.4,.05);trp(72,k+1.15,.9,.055);tri(k+1.2,.06)
k=T[56];boing(k+.1,.05);[cel(m,k+.1+i*.18,.055) for i,m in enumerate((84,83,84,88,91))];flut(k+.4,8,.05,.1)
k=T[57];flut(k,16,.13,.075);whoosh(k+.05,.9,.40,200,2600,.3);trp(76,k+.05,.4,.055);trp(79,k+.45,.8,.055);chime(k+.2,(84,88,91,96),.06,.09)
# ================= after
b=.225;t0=T[58]+.02;march(t0,T[61]-.05,b,[48,43,48,41,43,48],[CJ,G7,CJ,FJ,G7,CJ],1.2);[tromb(m+(1 if i in(3,8) else 0),t0+(a+r*8)*b,d*b,.11,.1,(-3,0,2)[i%3]) for r in(0,1,2) for i,(m,a,d) in enumerate(DAD) if t0+(a+r*8)*b<T[61]-.15]
yelp(T[59]+.15,300,.04,.4,-.3);sob(T[60]+.6,.06)
b=.36;t0=T[61]+.02;lulb(t0,T[62],b,[48,45],[CJ,AM],1.0);seq([(72,0,1),(76,1,1),(79,2,1),(76,3,1),(72,4,2)],t0,b,lambda m,t,d,g:cel(m,t,g),.06,end=T[62]);z=w('go',86.4);[lampoff(z+a,.42) for a in(0,.10,.18,.25,.32)]
k=T[62];pad([33,40,45],k,T[64],.09,420,.8,.2);bell(k+.1,.10,98);seq([(76,0,1),(72,1,1),(71,2,1),(68,3,1),(69,4,2)],k+.4,.52,lambda m,t,d,g:cel(m,t,g),.045,end=T[64]);cricket1(k+.8,.04)
k=T[63];heart(k+.4,.4);heart(k+.95,.5);creak(k+.4,.5,.06,150,260);riser(k+.6,T[64]+.2,.10)
k=T[64];z=w('morning',90.9)-.02;breath(k,.55,.20);[lampon(z+i*.07,.5) for i in range(5)];[lampon(z+.25+i*.04,.2) for i in range(8)];boom(z,1.2,32,1.6);stomp(z,.9);[brass(m,z,1.0,g) for m,g in((33,.14),(39,.12),(45,.12),(51,.09))];[yelp(z+.22+i*.09,430+80*i,.06,.5,(-1)**i*.5) for i in range(4)];flut(z+.5,8,.08,.1);GT=[]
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
