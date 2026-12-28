import ast,json,numpy as np,subprocess,soundfile as sf,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=2205/30;N=int(SR*D);rs=np.random.RandomState(61)
def load(p):
    tree=ast.parse(open(p).read());keep=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in('load','wt') or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda))];exec(compile(ast.Module(keep,[]),'k','exec'),globals())
load('/home/claude/work5/audio.py');load('/home/claude/film7/audio/audio.py');load('/home/claude/film10/audio/audio.py');load('/home/claude/film11/audio/audio.py');load('/home/claude/film12/audio/audio.py');load('/home/claude/film13/audio/audio.py')
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
W=json.load(open('words.json'))
V0=raw('voice.mp3');V0=np.pad(V0,(0,max(0,N-len(V0))))[:N]
T=[float(l.split()[1]) for l in open('/home/claude/w14/list0.txt')]+[D]
# ---- new sounds for this story: a vaudeville band (stride piano, muted trumpet, brushes, rimshots) and people who cannot stop laughing
def pno(m,t,g=.09,p=0,d=.7):x=t_(d);f=hz(m);y=sum(a*np.sin(2*np.pi*f*k*(1+.0005*k*k)*(1+dt)*x)*np.exp(-x*(2.2+k*1.0)) for k,a in((1,1),(2,.6),(3,.38),(4,.24),(5,.14),(6,.09)) for dt in(0,.0022));put(mus,fade(y+.05*F(ns(d),900,4000)*np.exp(-x*70),.002,.12),t,g*.62,p,.28)
def pn(m,t,d,g):pno(m,t,g,.15,max(.30,min(1.4,d+.25)))
def wah(m,t,d,g=.06,p=.25):   # muted trumpet, the mute opens and shuts
    x=t_(d+.05);f=hz(m)*(1+.006*np.sin(2*np.pi*5.6*x)*np.minimum(1,x*4));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k**.7 for k in range(1,14));lo=F(y,300,900);hi=F(y,900,3000);w_=np.sin(np.pi*np.clip(x/max(d,.12),0,1))**1.2;put(mus,fade(lo*.8+hi*w_*1.1,.02,.05),t,g*.8,p,.25)
def stride(t0,t1,b,R,Ch,g=1,dr=1):   # low note, chord, low fifth, chord
    t=t0;i=0
    while t<t1-b*.4:
        r=R[(i//4)%len(R)];c=Ch[(i//4)%len(Ch)]
        if i%2==0:m=r-(5 if i%4==2 else 0);pno(m,t,.10*g,-.25,.5);pno(m-12,t,.06*g,-.25,.5);bass(m,t,b*.8,.07*g)
        else:
            for h in c:pno(h,t,.042*g,-.05,.35)
            if dr:snare(t,.030*g)
        if dr:hat(t+b/2,.014*g)
        i+=1;t+=b
def rim(t,g=1):   # ba-dum, tss
    drum(t,.55*g,95);snare(t,.10*g);drum(t+.13,.60*g,80);snare(t+.13,.12*g);x=t_(.9);put(mus,F(ns(.9),3500,12000)*np.exp(-x*5),t+.30,.13*g,.2,.3);drum(t+.30,.5*g,60)
def haha(t,n=5,f=330,g=.09,st=.15,p=0,up=1.0):   # a person laughing: breath plus a short vowel
    for i in range(n):
        x=t_(.13);fr=f*up**i*(1.12-.22*x/.13);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.75 for k in range(1,14));y=F(y,600,1300)*1.3+F(y,250,500)*.6+.25*F(ns(.13),900,3800);put(sfx,fade(y,.018,.05),t+i*st,g*(.8+.2*(i%2)),p,.22)
def hoho(t,n=5,g=.4,st=.24,f=92):   # the giant laughing
    for i in range(n):
        d=st*.80;x=t_(d);fr=f*(1.15-.03*i)*(1.1-.25*x/d);ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.65 for k in range(1,24));y=F(y,380,900)*1.2+F(y,60,260)*.9+F(y,1000,1700)*.3+.15*F(ns(d),300,2000);put(sfx,fade(y,.025,.07),t+i*st,g,(-1)**i*.12,.45)
def snort(t,g=.3):x=t_(.34);y=F(np.sign(np.sin(2*np.pi*np.cumsum(58+34*x/.34)/SR))*(.6+.4*rs.rand(len(x))),250,2600)+.5*F(ns(.34),400,3000)*(.5+.5*np.sign(np.sin(2*np.pi*44*x)));put(sfx,fade(y,.03,.10),t,g,0,.2)
def cricket1(t,g=.05):
    for i in range(3):x=t_(.05);put(sfx,fade(np.sin(2*np.pi*4300*x)*(.5+.5*np.sin(2*np.pi*60*x)),.01,.02),t+i*.07,g,.5,.3)
def clomp(t,g=.5):x=t_(.22);put(sfx,sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in((96,1,20),(410,.35,28),(933,.2,34),(1510,.1,40)))+F(ns(.22),200,2200)*np.exp(-x*50)*.4,t,g,0,.2)
def balloon(t,d=.3,f=700,g=.06,p=0):x=t_(d);fr=f*(1+.5*np.sin(np.pi*x/d)+.05*np.sin(2*np.pi*31*x));y=np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR));put(sfx,fade(F(y,500,3500),.03,.06),t,g,p,.2)
def honk(t,g=.2):x=t_(.22);ph=2*np.pi*np.cumsum(330-60*x/.22)/SR;put(sfx,fade(F(np.sign(np.sin(ph)),350,2400),.01,.05),t,g,-.1,.15)
def ropeS(t,d=.5,g=.14):creak(t,d,g,130,260);x=t_(d);put(sfx,fade(F(ns(d),700,2600)*(.4+.6*np.abs(np.sin(2*np.pi*13*x))),.05,.1),t,g*.5,.2,.1)
CJ=(60,64,67);A7=(61,64,67);D7=(60,62,66);G7=(59,62,65);CMN=(60,63,67);FMN=(60,65,68);AB=(60,63,68);G7m=(59,65,67);F_=(60,65,69);E7=(59,62,68);AMN=(60,64,69)
# ================= rooms
bed(0,T[4],wind(150,1100),.022);birds(T[4],T[11],.018,1.2);bed(T[4],T[11],wind(180,1200),.012);bed(T[2],T[4],wind(300,1500),.035);crickets(T[11],T[17],.014);birds(T[17],T[21],.010,.8);bed(T[22],T[23],wind(300,1500),.04);birds(T[23],T[29],.016,1.2);bed(T[29],T[33],wind(200,1200),.028);bed(T[33],T[39],wind(280,1500),.045);bed(T[39],T[47],wind(90,700),.022);birds(T[48],T[53],.018,1.2);crickets(T[53],T[54],.025);birds(T[54],D,.026,1.6);bed(T[56],D,wind(200,1300),.035)
# ================= hook: minor, a laugh that is not happy
b=.24;stride(0,T[4]-.04,b,[48,44,43,48],[CMN,AB,G7m,CMN],1.0);haha(.02,7,300,.10,.17,-.2,1.05);yelp(.35,500,.05,.35,.3);hoho(.12,6,.26,.26,88);riser(1.0,T[1],.08);balloon(.2,.4,520,.03,-.3)
seq([(72,0,.4),(75,.5,.4),(79,1,.9),(78,2,.4),(79,2.5,1.4),(80,4,.9),(79,5,.4),(75,5.5,1.2),(74,7,.9),(77,8,.4),(80,8.5,.9),(79,9.5,1.0)],0,b,wah,.055,end=T[2]-.05)
k=T[1];stomp(k+.05,.9);boom(k+.05,.7,30,1.2);brass(36,k,.7,.13);brass(42,k,.7,.10);hoho(k+.75,3,.20,.25,80)
k=T[2];[ropeS(k+.10+i*.22,.20,.10) for i in range(3)];[squeak(k+.2+i*.2,1500+150*i,.03,.1) for i in range(3)];balloon(k+.85,.3,800,.05,.2)
k=T[3];hoho(k+.02,6,.30,.22,98);[haha(k+.1+i*.3,3,360+70*i,.035,.13,(-1)**i*.6) for i in range(4)];[balloon(k+.15+i*.35,.2,650+120*i,.025,(-1)**i*.5) for i in range(3)]
# ================= nobody laughs: cheerful rag, everybody miserable
b=.205;t0=T[4]+.02;stride(t0,T[9]-.03,b,[48,45,50,43],[CJ,A7,D7,G7],1.1)
MEL=[(76,0,.45),(75,.5,.45),(76,1,.45),(79,1.5,.9),(76,2.5,.45),(72,3,.9),(73,4,.45),(76,4.5,.45),(79,5,.9),(76,6,.45),(73,6.5,.9),(74,8,.45),(78,8.5,.45),(81,9,.9),(78,10,.45),(74,10.5,.9),(77,12,.45),(74,12.5,.45),(71,13,.9),(74,14,.45),(67,14.5,1.2)]
seq(MEL,t0,b,pn,.085,end=T[9]-.05);seq([(m,a+16,d) for m,a,d in MEL],t0,b,pn,.085,end=T[9]-.05)
[clomp(T[5]+a,.55) for a in(.18,.62,1.04)];[clank(T[5]+a+.01,.07) for a in(.18,.62,1.04)];[clomp(T[6]+.05+i*.14,.26) for i in range(4)];bark(T[6]+.42,.12,320)
k=T[7];clank(k+.02,.32);honk(k+.38,.09);honk(k+.62,.06);[xyl(m,k+.8+i*.12,.04) for i,m in enumerate((76,75,74))]
k=w('fall',10)+.05;slide(k,1250,320,w('cake',10)-k+.05,.12);bleat(k-.2,.35,.05,900);k=w('cake',10);splash(k,.30);popp(k,.5,220);cloth(k,.3,.12);[squeak(k+.12+i*.12,900+120*i,.03,.09) for i in range(3)]
k=T[9];popp(k,.6,300);slide(k+.05,260,1900,.62,.16);haha(k+.02,4,420,.10,.12,0,1.12);whoosh(k+.1,.5,.4,400,5000,.5);clomp(k+.03,.3)
# ================= the comedian
b=.215;t0=T[10]+.02;stride(t0,T[13]+.35,b,[48,41,43,48],[CJ,F_,G7,CJ],1.0);seq([(79,0,.45),(81,.5,.45),(79,1,.45),(76,1.5,.9),(72,3,.9),(77,4,.45),(79,4.5,.45),(77,5,.45),(74,5.5,.9),(71,7,.9),(74,8,.45),(76,8.5,.45),(77,9,.9),(79,10.5,.9),(72,12,1.5)],t0,b,wah,.055,end=T[11]-.05)
ringa(T[10]+.02,T[10]+.40,.07);haha(T[10]+.42,5,470,.06,.16,.2,1.02)
k=T[11];[pno(m,k+.05+i*.43,.10,0,.6) for i,m in enumerate((60,59,58,57))];whoosh(k+.62,.35,.2,400,2400,.8);slap(k+.98,.55);splash(k+.98,.18);rim(k+1.14,.85);cricket1(k+1.55,.05)
k=T[12];[pno(m,k+.02+i*.11,.07) for i,m in enumerate((67,69,71,72,74,76,77))];haha(k+.05,4,470,.05,.15,.3)
k=T[13];slide(k+.40,1500,200,.26,.14);stomp(k+.66,.9);clomp(k+.66,.6);rim(k+.80,1.0)
# ---- the only one who ever laughed: the same tune, slow and sweet
b=.30;t0=T[14]+.02;[[pno(m,t0+i*4*b+j*b*.5,.055,-.15,1.0) for j,m in enumerate(c)] for i,c in enumerate(((48,55,60,64,67,64,60,55),(45,52,57,60,64,60,57,52),(41,48,53,57,60,57,53,48),(43,50,55,59,62,59,55,50))) if t0+i*4*b<T[17]-.6];seq([(76,0,1.4),(79,1.5,.45),(76,2,1.4),(72,3.5,.45),(74,4,1.4),(76,5.5,.45),(72,6,1.9),(77,8,1.4),(81,9.5,.45),(79,10,1.4),(76,11.5,.45),(74,12,1.4),(79,13.5,.45),(84,14,1.6)],t0,b,clar,.05,end=T[17]-.05)
snore(T[14]+.2,.05);cricket1(T[14]+.75,.05);haha(T[15]+.15,6,430,.085,.18);haha(T[15]+1.4,6,450,.075,.17);snore(T[15]+.9,.03)
k=T[16];[bell(k+.05+i*.36,.07,f) for i,f in enumerate((784,659,784,1046))];haha(k+.3,5,440,.06,.17,.2);balloon(k+.7,.3,900,.03,.3)
# ================= breakfast
b=.24;t0=T[17]+.02;stride(t0,T[19]-.02,b,[48,45,50,43],[CJ,A7,D7,G7],.85,0);seq([(72,0,.45),(76,.5,.45),(79,1,.9),(77,2,.45),(76,2.5,.45),(74,3,.9),(76,4,.45),(73,4.5,.45),(69,5,.9),(74,6.5,.45),(78,7,.45),(74,7.5,.45),(71,8,.9),(74,9,.45),(67,9.5,1.2)],t0,b,pn,.07,end=T[19]-.05);clank(T[17]+.3,.04);tick(T[17]+.6,.08);munch(T[17]+.9,.10)
k=T[19];growsnd(k+.02,.13,180,520,.58);[squeak(k+.1+i*.12,700+130*i,.035,.09) for i in range(4)];x=t_(.4);put(sfx,fade(F(ns(.4),700,5000)*np.exp(-x*6),.01,.1),k+.62,.35,.1,.1);popp(k+.62,.5,350);haha(k+.68,3,450,.10,.14)
k=T[20];haha(k,6,440,.12,.145,0,1.05);[clank(k+.05+i*.24,.10) for i in range(4)];riser(k+.1,T[21]+.34,.16);[knock(k+i*.24,.12) for i in range(4)]
k=T[21]+.34;boom(k,1.1,38,1.4);stomp(k,1.1);crackle(k,30,.7,.45);debris(k+.05,24,1.0,.18);slide(k+.05,320,1500,.9,.10);haha(k+.15,5,520,.08,.16,0,1.05);brass(43,k,.6,.12);brass(50,k,.6,.10);brass(55,k,.6,.09)
k=T[22];whoosh(k+.05,.35,.4,200,1600,.8);stomp(k+.30,.7);brass(36,k+.30,.75,.15);brass(42,k+.30,.75,.12);brass(39,k+.30,.75,.10);hoho(k+.42,3,.26,.23,92);yelp(k+.33,560,.05,.3)
# ================= he has to get up there
k=T[23];pad([36,48,55,63],k,T[24],.06,700,.1,.1);[pno(m,k+.05+i*.24,.08,-.1,.8) for i,m in enumerate((48,55,60,63))];hoho(k+.3,4,.05,.22,96)
k=T[24];pno(41,k+.05,.12,-.2,1.0);pno(53,k+.05,.08,-.2,1.0);[cloth(k+.15+i*.16,.12,.07,(-1)**i*.4) for i in range(6)];cricket1(k+.75,.05)
b=.19;t0=T[25]+.02;stride(t0,T[28]-.06,b,[48,45,50,43],[CJ,A7,D7,G7],1.15);seq([(84,0,.45),(83,.5,.45),(84,1,.45),(88,1.5,.45),(84,2,.45),(79,2.5,.9),(81,4,.45),(79,4.5,.45),(76,5,.45),(73,5.5,.45),(76,6,.9),(78,8,.45),(81,8.5,.45),(86,9,.9),(84,10,.45),(81,10.5,.45),(78,11,.9),(83,12,.45),(81,12.5,.45),(79,13,.45),(77,13.5,.45),(74,14,.45),(71,14.5,.45),(67,15,.6)],t0,b,pn,.085,end=T[28]-.06)
[squeak(T[25]+.1+i*.13,(1300,900)[i%2],.045,.09,) for i in range(6)];k=T[26]+.40;whoosh(k-.35,.35,.2,400,2400,.8);slap(k,.6);splash(k,.25);k=T[27];chime(k+.02,(84,88,91),.05,.05);bleat(k+.55,.45,.08,300);[clomp(k+.05+i*.12,.10) for i in range(4)]
k=T[28];cricket1(k+.10,.09);cricket1(k+.50,.09);drip(k+.72,.10)
# ================= her laugh
k=T[29];pad([45,52,57,60,64],k,T[32],.05,900,.3,.2);[pno(m,k+.1+i*.30,.06,-.1,1.2) for i,m in enumerate((57,60,64,69,67,64,60,57,64))]
haha(k+.85,4,430,.018,.17,.4);haha(T[30]+.05,6,430,.085,.165);k=w('pig',38);haha(T[31]+.05,4,440,.06,.17);snort(k-.02,.42);snort(k+.36,.26)
k=T[32];growsnd(k+.05,.12,120,420,.46);[squeak(k+.1+i*.1,500+100*i,.03,.08) for i in range(4)];haha(k+.54,5,215,.16,.13,0,1.03);popp(k+.52,.4,300);tri(k+.53,.06)
b=.15;t0=T[33];stride(t0,T[34]-.02,b,[48,50,52,53],[CJ,D7,E7,F_],1.2);[pno(m,t0+i*.055,.075,.1,.4) for i,m in enumerate((60,62,64,65,67,69,71,72,74,76,77,79,81,83,84,86))];popp(t0,.5,300);whoosh(t0+.05,.9,.5,300,4500,.6);slide(t0+.02,250,1700,.9,.09);haha(t0+.1,5,225,.10,.15,0,1.06)
# ================= face to face
k=T[34];pad([36,43,48,51],k,T[36],.08,600,.1,.1);boom(k+.4,.7,30,1.3);brass(36,k+.35,.8,.11);brass(43,k+.35,.8,.09);growsnd(k+.5,.18,48,70,.7)
k=T[35]+.26;whoosh(k-.2,.3,.5,200,1700,.9);stomp(k,1.0);brass(35,k,.6,.14);brass(41,k,.6,.12);yelp(k+.05,300,.10,.35);boing(k+.15,.10)
k=T[36];[pno(m,k+.05+i*.28,.09,0,.5) for i,m in enumerate((60,64,67,72))];cricket1(k+.85,.03)
k=T[37]+.22;hoho(k,6,.46,.19,100);riser(k,T[38],.16);whoosh(k+.1,.9,.45,150,2200,.8);[pno(m,k+i*.07,.06,.1,.4) for i,m in enumerate((60,62,64,66,68,70,72,74,76,78,80,82,84))];rumble(k,.9,.25,130)
k=T[38];[pno(m,k+.05+i*.26,.09,0,.5) for i,m in enumerate((62,66,69,74))];tick(k+.9,.06)
k=T[39];hoho(k,3,.50,.16,108);whoosh(k,.5,.6,200,5000,.4);brass(43,k,.45,.14);brass(49,k,.45,.12);brass(55,k,.45,.10);taiko(k,.9)
k=T[40];pad([48,55,62,66,71],k,T[44],.045,2200,.3,.2);[glock(m,k+.1+i*.31,.028) for i,m in enumerate((91,95,86,90,93,98,90,86,95,91))];[put(sfx,fade(F(ns(.42),500,2400)*np.sin(np.pi*t_(.42)/.42),.08,.12),k+.08+i*.52,.10,.1,.2) for i in range(2)]
k=T[41];cello(43,k,1.3,.06);[heart(k+.15+i*.42,.35) for i in range(3)];k=T[42];[heart(k+.1+i*.42,.35) for i in range(3)];cello(44,k,1.3,.06);[squeak(k+.25+i*.18,1500,.02,.1) for i in range(4)]
k=T[43];[tick(k+.1+i*.40,.07) for i in range(5)];x=t_(1.75);put(mus,fade(F(ns(1.75),1500,6000)*(.4+.6*np.abs(np.sin(2*np.pi*13*x)))*np.linspace(.15,1,len(x)),.1,.03),k+.15,.035,0,.3)
# the stick: one dry knock, then nothing at all, one cricket
k=T[44];knock(k+.16,.35);cricket1(T[45]+.12,.10);cricket1(T[45]+.48,.10)
k=T[46];slide(k+.12,520,150,.62,.10);[balloon(k+.15+i*.18,.16,420-60*i,.03) for i in range(4)];creak(k+.2,.6,.10,120,80)
k=T[47]+.22;brass(43,k,.35,.15);brass(37,k+.02,.8,.14);slide(k,1700,140,.95,.18);whoosh(k,.95,.55,150,3500,.8);hoho(k+.05,1,.35,.5,150);[yelp(k+.12+i*.06,500+90*i,.035,.5,(-1)**i*.5) for i in range(4)]
# ================= home: the whole band
k=T[48]+.16;boom(k,1.4,26,1.9);stomp(k,1.5);debris(k,26,1.2,.18);boing(k+.1,.16);rumble(k,.9,.4,120)
b=.20;t0=T[48]+.45;stride(t0,T[53]-.08,b,[48,45,50,43,48,41,43,48],[CJ,A7,D7,G7,CJ,F_,G7,CJ],1.25);BM=MEL[:15]+[(m,a,d) for m,a,d in[(74,12,.45),(77,12.5,.45),(79,13,.45),(83,13.5,.9),(79,15,.9),(84,16,.9),(83,17,.45),(84,17.5,.9),(79,18.5,.45),(76,19,.9),(77,20,.45),(81,20.5,.45),(84,21,.9),(81,22,.45),(77,22.5,.9),(79,24,.45),(83,24.5,.45),(86,25,.9),(83,26,.45),(79,26.5,.9),(84,28,1.8)]]
seq(BM,t0,b,pn,.09,end=T[53]-.1);seq(BM,t0,b,wah,.05,end=T[53]-.1)
[boing(k+.3+i*.12,.05) for i in range(4)];[haha(T[48]+.75+i*.1,2,400+60*i,.03,.13,(-1)**i*.5) for i in range(3)];tri(T[49]+.25,.06);haha(T[49]+.6,3,430,.04,.15)
[knock(T[50]+.12+i*.21,.28) for i in range(6)];[ropeS(T[50]+.2+i*.35,.3,.12) for i in range(3)];[ropeS(T[51]+.05+i*.6,.45,.18) for i in range(2)];bark(T[51]+.9,.10,320);[clap(T[52]+.1+rs.uniform(0,1.4),.05) for i in range(16)];growsnd(T[52]+.5,.20,50,42,.8)
# ================= the giant thinks
k=T[53];pad([45,52,57,60],k,T[54],.045,600,.3,.3);[pluck(m,k+.1+i*.34,.09) for i,m in enumerate((45,44,43,42,41))];[popp(k+.3+i*.38,.14,300+60*i) for i in range(3)];growsnd(k+.6,.16,55,48,.8)
k=T[54];[pno(m,k+.05+i*.18,.055,0,.7) for i,m in enumerate((67,72,76,79))];tick(k+.45,.08)
k=T[55];[tick(k+.05+i*.2,.06) for i in range(3)];kk=w('joke',66)-.12;growsnd(kk,.30,60,190,.65);riser(kk,T[56],.16);[balloon(kk+.05+i*.14,.13,500+90*i,.045) for i in range(4)];rumble(kk,.7,.25,120)
k=T[56];hoho(k,13,.62,.205,100);[ropeS(k+.05+i*.14,.2,.26) for i in range(3)];boom(k+.30,.8,36,.8);boom(k+.55,1.2,28,1.6);stomp(k+.55,1.2);grind(k+.5,1.0,.40);debris(k+.55,30,1.6,.2);crackle(k+.5,24,.9,.4)
b=.165;t0=T[56]+.55;stride(t0,D-.40,b,[48,45,50,43],[CJ,A7,D7,G7],1.3);seq([(84,0,.45),(83,.5,.45),(84,1,.45),(88,1.5,.9),(84,2.5,.45),(79,3,.9),(81,4,.45),(85,4.5,.45),(88,5,.9),(85,6,.45),(81,6.5,.9),(86,8,.45),(90,8.5,.45),(93,9,.9),(90,10,.45),(86,10.5,.9),(83,12,.45),(86,12.5,.45),(89,13,.45),(91,13.5,.45)],t0,b,pn,.10,end=D-.42);whoosh(T[57]+.3,1.6,.4,200,2200,.6)
z=D-.42;[pno(m,z,.13,0,.6) for m in(36,48,60,64,67,72,84)];rim(z-.30,.9);brass(48,z,.35,.12);brass(55,z,.35,.10);brass(64,z,.35,.09)
GT=[(w('stick',53)+.45,T[46]+.05,.12)]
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
