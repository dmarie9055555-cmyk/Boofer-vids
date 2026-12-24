import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=176.4;N=int(SR*D);rs=np.random.RandomState(3)
def raw(p):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
v=raw('voice.mp3');v=np.pad(v,(0,max(0,N-len(v))))[:N]
F=lambda x,lo=None,hi=None,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos'),x)
t_=lambda d:np.arange(int(d*SR))/SR
ns=lambda d:rs.randn(int(d*SR))
amb=np.zeros((N,2));mus=np.zeros((N,2));sfx=np.zeros((N,2));wet=np.zeros((N,2))
def put(b,x,t,g=1,pan=0,rv=0):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];s=np.stack([x*np.sqrt(.5*(1-pan)),x*np.sqrt(.5*(1+pan))],1)*g*1.2;b[i:i+len(x)]+=s
    if rv:wet[i:i+len(x)]+=s*rv
def fade(x,a,b):
    n=len(x);a=min(int(a*SR),n//2);b=min(int(b*SR),n//2);x=x.copy();x[:a]*=np.linspace(0,1,a)**2 if a else 1
    if b:x[-b:]*=np.linspace(1,0,b)**2
    return x
def slow(d,f,lo=.3):
    n=int(d*f)+3;return np.interp(np.arange(int(d*SR))/SR*f,np.arange(n),lo+(1-lo)*rs.rand(n))
def bed(t0,t1,x,g,a=.4,b=.4):
    for p in(-.7,.7):put(amb,fade(x(t1-t0),a,b),t0,g,p)
wind=lambda lo,hi,f=.6:lambda d:F(ns(d),lo,hi)*slow(d,f)
def birds(t0,t1,g=.05,rate=1.3):
    t=t0+rs.rand()
    while t<t1-.6:
        f0=rs.uniform(2600,4600);p=rs.uniform(-.9,.9);k=rs.randint(2,6)
        for j in range(k):
            d=rs.uniform(.05,.12);x=t_(d);f=f0*(1+rs.uniform(-.2,.25)*x/d+.05*np.sin(x*180));put(amb,fade(np.sin(2*np.pi*np.cumsum(f)/SR),.01,.03),t+j*.13,g*rs.uniform(.4,1),p,.5)
        t+=rs.exponential(rate)+.35
def crickets(t0,t1,g):
    d=t1-t0;x=t_(d)
    for f,r,p in((4300,15,-.6),(4750,13.3,.6)):put(amb,fade(np.sin(2*np.pi*f*x)*(np.sin(2*np.pi*r*x)>.2)*(np.sin(2*np.pi*.9*x+p)>-.2),.3,.3)*.5,t0,g,p,.2)
wv=wind(120,650)

G=lambda lo,hi,f=.5:wind(lo,hi,f)
bed(0,12.4,G(90,700),.09,.0,.5);bed(12.3,16.9,G(200,1300),.022);birds(12.3,16.8,.028,1.0);bed(16.7,23.2,G(60,260),.07);bed(23.1,29.9,G(60,240),.04)
bed(29.8,38.4,G(90,600),.06);bed(29.8,42.2,lambda d:F(ns(d),260,1500)*slow(d,5,.55),.035,.2,.3);bed(33.5,38.4,G(60,340),.10);bed(42.2,48.2,G(80,380),.055);bed(48,61.1,G(70,420),.05);bed(63.4,70.4,G(45,200),.10);bed(70.2,83.5,G(110,900),.085);bed(83.4,93.6,G(70,520),.11);bed(93.4,100,G(70,400),.06);bed(94.5,97.6,lambda d:np.sin(2*np.pi*60*t_(d))*.6+np.sin(2*np.pi*120*t_(d))*.4+.2*np.sin(2*np.pi*241*t_(d)),.03)
bed(105.8,111.5,G(100,800),.06);bed(114.8,127,G(70,300),.05);bed(114.8,127,lambda d:F(ns(d),500,1600)*slow(d,3,.5),.012);bed(126.9,135.5,G(90,700),.07);bed(135.3,150,G(45,260),.11);bed(150,158,G(80,420),.05);bed(157.8,167,G(90,700),.075);bed(166.8,176,G(40,190),.13,.4,.3)
# rotor blades
def rotor(t0,t1,g,f=11.5):
    d=t1-t0;x=t_(d)
    for p in(-.7,0,.7):
        ph=(x*(f+p*.6)+p)%1;y=F(ns(d),60,900)*np.exp(-ph*7)+.8*np.sin(2*np.pi*48*x)*np.exp(-ph*5);put(amb,fade(y,.5,.6),t0,g,p,.1)
rotor(99.9,106.1,.30)
# ---- music
hz=lambda m:440*2**((m-69)/12)
def box(m,t,g=.12,p=0):
    x=t_(2.6);f=hz(m);y=sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*c) for k,a,c in((1,1,2.2),(2.01,.35,4),(3.98,.28,7),(5.42,.12,13)));put(mus,fade(y,.002,.2),t,g,p,.9)
def pad(ms,t0,t1,g=.05,cut=900,a=1.2,b=1.2,vib=.2):
    x=t_(t1-t0)
    for i,m in enumerate(ms):
        for dt,p in((-.07,-.8),(.06,.8),(0,0)):
            f=hz(m+dt)*(1+.002*vib*np.sin(2*np.pi*4.8*x+i));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k**1.35 for k in range(1,9));put(mus,fade(F(y,hi=cut),a,b),t0,g/len(ms)**.5,p,.5)
def sub(m,t0,t1,g=.16,a=.6,b=.6):
    x=t_(t1-t0);put(mus,fade(np.sin(2*np.pi*hz(m)*x)+.3*np.sin(2*np.pi*hz(m)*2.003*x),a,b),t0,g)
def cluster(t0,t1,g,lo=76,a=1.5,b=.05):
    for m in(lo,lo+1,lo+6,lo+7):
        x=t_(t1-t0);put(mus,fade(np.sin(2*np.pi*hz(m)*x*(1)+2.2*np.sin(2*np.pi*5.5*x))*(.6+.4*np.sin(2*np.pi*(7+m%3)*x)),a,b),t0,g,(m%5-2)/2.5,.8)
L=[69,72,76,75,72,69,68,64]
def lull(t0,n,step=.46,g=.09,tr=0,det=0):
    for i in range(n):box(L[i%8]+tr+det*rs.uniform(-1,1)+(12 if i%8==2 else 0),t0+i*step,g*(1 if i%2==0 else .7),(-.4,.4)[i%2])
def heart(t,g=.4):
    for o,k in((0,1),(.2,.7)):x=t_(.22);put(sfx,np.sin(2*np.pi*np.cumsum(38+40*np.exp(-x*26))/SR)*np.exp(-x*17),t+o,g*k)
# ---- effects
def boom(t,g=.7,f=34,d=1.8):x=t_(d);put(sfx,np.sin(2*np.pi*np.cumsum(f+70*np.exp(-x*14))/SR)*np.exp(-x*3)+F(ns(d),hi=160)*np.exp(-x*6)*.5,t,g,0,.4)
def whoosh(t,d=.45,g=.25,lo=300,hi=2600,pk=.6):
    x=t_(d);n=ns(d);e=np.where(x<d*pk,(x/(d*pk))**2.2,((d-x)/(d*(1-pk)))**1.6);put(sfx,(F(n,lo,hi)*e),t-d*pk,g,0,.25)
def riser(t0,t1,g=.12):d=t1-t0;x=t_(d);put(sfx,F(ns(d),400,5000)*(x/d)**3+.5*np.sin(2*np.pi*np.cumsum(200*2**(x/d*1.6))/SR)*(x/d)**3,t0,g,0,.3)
def step(t,g=.1,lo=90,hi=900,p=0):x=t_(.11);put(sfx,F(ns(.11),lo,hi)*np.exp(-x*42)+.7*np.sin(2*np.pi*85*x)*np.exp(-x*45),t,g*rs.uniform(.7,1),p,.12)
def knock(t,g=.75):x=t_(.35);put(sfx,sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*c) for f,a,c in((118,1,22),(212,.7,30),(389,.4,44),(640,.2,60)))+F(ns(.35),300,2500)*np.exp(-x*110)*.7,t,g,0,.5)
def creak(t0,d,g=.1,f0=170,f1=330):
    x=t_(d);r=9+26*np.interp(x,np.linspace(0,d,9),rs.rand(9));ph=np.cumsum(r)/SR;im=np.diff(np.floor(ph),prepend=0)>0;f=np.interp(x,[0,d*.5,d],[f0,f1,f0*1.2]);k=t_(.05);y=np.zeros_like(x);
    for i in np.where(im)[0]:
        q=np.exp(-k*90)*(np.sin(2*np.pi*f[i]*k)+.7*np.sin(2*np.pi*f[i]*2.7*k)+.5*np.sin(2*np.pi*f[i]*5.1*k));q=q[:len(y)-i];y[i:i+len(q)]+=q
    put(sfx,fade(y,.05,.1),t0,g,.2,.5)
def bell(t,g=.3,f=147):x=t_(5);put(sfx,sum(a*np.sin(2*np.pi*f*k*x)*np.exp(-x*c) for k,a,c in((.5,.6,.6),(1,1,.8),(1.19,.6,1.1),(1.5,.4,1.5),(2,.6,1.4),(2.74,.3,2.4),(4.1,.2,4)))+0,t,g,0,.8)
def click(t,g=.2,f=2400):x=t_(.03);put(sfx,F(ns(.03),f*.6,min(f*2,20000))*np.exp(-x*220),t,g,0,.1)
def flap(t,g=.2):x=t_(.35);put(sfx,F(ns(.35),120,1100)*np.exp(-x*9)*(1+np.sin(2*np.pi*17*x)),t,g,-.2,.1)
def drip(t,g=.1,p=0):
    x=t_(.12);put(sfx,np.sin(2*np.pi*np.cumsum(900+1500*x/.12)/SR)*np.exp(-x*45),t,g,p,1.2)
def scrape(t,d,g=.1):x=t_(d);put(sfx,F(ns(d),1400,5200)*(.4+.6*np.abs(np.sin(2*np.pi*3.1*x)))*np.sin(np.pi*x/d),t,g,rs.uniform(-.5,.5),.5)
def chn(t,n=8,g=.14,sp=.05):
    for i in range(n):
        x=t_(.14);f=rs.uniform(2300,5200);put(sfx,(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.47*x))*np.exp(-x*38),t+i*sp*rs.uniform(.6,1.4),g*rs.uniform(.4,1),rs.uniform(-.5,.5),.35)

# the giant's theme: low, slow, kind.  A minor -> F -> C -> G
def horn(m,t,d,g=.07,p=0):
    x=t_(d);f=hz(m)*(1+.0025*np.sin(2*np.pi*4.6*x)*np.minimum(1,x));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)*np.exp(-k*.42) for k in range(1,11));put(mus,fade(F(y,hi=1500),.09,.35),t,g,p,.7)
def choir(ms,t0,t1,g=.05,a=1,b=1):
    x=t_(t1-t0)
    for i,m in enumerate(ms):
        for dt,p in((-.09,-.7),(.08,.7)):
            f=hz(m+dt)*(1+.004*np.sin(2*np.pi*5.1*x+i+p));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k for k in range(1,14));y=F(y,500,900)+.8*F(y,1000,1300)+.25*F(y,2400,3000);put(mus,fade(y,a,b),t0,g/len(ms)**.5,p,.8)
def drum(t,g=.5,f=52):x=t_(.9);put(mus,np.sin(2*np.pi*np.cumsum(f+60*np.exp(-x*22))/SR)*np.exp(-x*5)+F(ns(.9),hi=900)*np.exp(-x*22)*.35,t,g,0,.35)
def pulse(t0,t1,ms,st=.1667,g=.1,cut=520):
    i=0;t=t0
    while t<t1-.1:
        x=t_(.17);put(mus,fade(F(np.sign(np.sin(2*np.pi*hz(ms[i%len(ms)])*x)),hi=cut),.003,.09),t,g);t+=st;i+=1
TH=[(69,0),(72,.5),(76,1.0),(74,2.0),(72,2.5),(71,3.0),(69,4.0)]
def theme(t0,sp=1,tr=0,g=.075,o=0):
    for i,(m,b) in enumerate(TH):horn(m+tr-12,t0+b*sp,(1.0 if i in(2,6) else .55)*sp+.45,g,.15);
    if o:
        for m,b in TH:box(m+tr+12,t0+b*sp,.05,-.3)
pad([45,57,60,64],0,4.5,.07,1100,.01,.5);sub(33,0,8.0,.17,.01);theme(.15,.95,0,.09,1);choir([57,64,69],1.6,4.6,.05,1.4,.4);pad([41,53,57,60],4.4,8.1,.07,900,.3,.4);pad([48,55,60,64],8.0,12.4,.075,1400,.2,.5);sub(36,8.0,12.3,.16,.1);[drum(t,.4) for t in(0.05,2.2,4.45,8.05,10.2)];horn(64,8.2,1.4,.06);horn(67,9.4,1.2,.06);horn(72,10.5,1.6,.07)
pad([45,46,57],12.4,16.9,.045,420,.1,.4);[box(m,t,.07) for t,m in((12.6,81),(13.1,80),(13.6,76),(14.4,69),(15.0,68),(15.6,64),(16.1,63))]
pad([45,57,63],16.8,23.0,.055,430);cluster(19.4,21.9,.009,82,1.8,.03);sub(28,17,23,.17);[heart(t,.28) for t in(19.4,20.2,20.9,21.5)]
pad([57,60,64,69],23.1,25.4,.045,1500,.3,.2);[box(m,23.2+i*.3,.06,(-1)**i*.4) for i,m in enumerate([76,79,84,83,79,76])];pulse(25.5,29.8,[45,45,48,45,43,45],.1667,.10);[drum(t,.42) for t in(25.5,26.75,28.2,29.0)]
pulse(29.8,33.3,[45,45,48,45,50,48],.1667,.11);[drum(t,.4) for t in(29.8,30.47,31.13,31.8,32.47)];pad([45,52,57,60],29.8,33.6,.055,1000,.1,.4)
sub(26,33.5,38.4,.22,.2);choir([45,52,57],33.6,38.6,.055,1.2,.5);horn(57,34.4,1.6,.07);horn(56,36.3,1.8,.07)
riser(38.5,40.2,.16);cluster(38.4,40.25,.014,79,1.6,.02);sub(24,40.2,43.4,.26,.02);pad([40,41,52,53],40.25,43.6,.085,650,.02,.6);[drum(t,k) for t,k in((40.22,.9),(40.9,.45),(41.6,.4))];cluster(42.2,43.5,.010,84,.8,.2)
pulse(43.6,48.0,[40,40,41,40,40,43],.2,.09,380);[drum(t,.38) for t in(43.6,44.6,45.6,46.6)];pad([40,47,52],43.6,48.2,.05,500)
[box(m,48.2+i*.36,.055,(-1)**i*.3) for i,m in enumerate([76,72,69,72,68])];pad([45,57,60],48.1,50.0,.04,800);pulse(52.3,56.0,[45,45,46,45,48,46],.15,.12);[drum(t,.42) for t in(52.3,52.9,53.5,54.1,54.7,55.3)];cluster(54.2,57.6,.014,78,3,.03);sub(28,52.3,58.2,.2,.1)
riser(58.2,59.45,.16);pad([44,45,56,57,63],59.4,61.0,.11,1700,.01,.03);drum(59.4,.9)
sub(26,63.6,70.4,.24,1.0);choir([38,45,50],63.7,67.0,.06,1.6,.5);pad([41,53,57,60],67.0,70.5,.075,900,.7,.4);horn(57,67.1,1.3,.06);horn(60,68.4,.9,.06);horn(65,69.3,1.3,.07)
pad([45,57,60,64],70.3,75.1,.08,1500,.3,.4);sub(33,70.3,75,.2,.2);[drum(t,.55) for t in(70.35,71.0,71.7,72.3)];choir([57,64,69,76],70.8,75.1,.065,1.5,.4);horn(69,71.6,1.0,.08);horn(72,72.6,.8,.08);horn(76,73.4,1.7,.09)
[box(m,t,.05) for t,m in((75.2,76),(75.5,75),(75.8,76))];pad([41,53,57,60],76.6,79.7,.065,800);pad([48,55,60,64],79.6,83.4,.07,1000);theme(77.8,.92,0,.055)
pad([45,46,52],83.3,86.0,.055,500,.8,.1);riser(84.6,85.95,.1);sub(24,85.9,93.5,.26,.05);choir([45,46,52,57],86.0,90.6,.08,.9,.5);choir([41,48,53,56],90.4,93.6,.08,.6,.4);pad([45,52,57,60],86.0,93.6,.07,700,.5,.4);horn(57,88.4,1.5,.08);horn(56,90.0,1.5,.08);horn(53,91.7,1.8,.08);[drum(t,k) for t,k in((87.4,.7),(88.6,.5),(90.6,.5),(92.6,.5))]
pulse(94.5,97.4,[33,33,36,33,32,33],.1667,.12,420);pad([45,51,57],93.6,97.5,.06,600);pad([45,57,60,64],97.5,100.0,.07,900,.4,.4);horn(64,97.6,.8,.06);horn(62,98.3,.5,.06);horn(57,98.9,1.1,.07)
pulse(100.0,105.9,[45,45,48,45,46,45],.125,.13,700);[drum(100+i*.5,.46) for i in range(12)];pad([45,46,52,57],100,105.9,.07,900,.1,.3);sub(33,100,105.9,.18,.1);horn(57,100.7,1,.07);horn(58,102.0,1,.07)
pad([48,55,60,64,67],105.9,111.5,.08,1700,.8,.5);theme(106.9,.9,3,.07,1);sub(36,106,111.4,.15,.5)
riser(112.2,114.8,.2);pad([45,57,63],111.4,114.9,.06,600);cluster(112.6,114.8,.010,78,2,.03)
pad([41,53,60,64,69],114.8,120,.085,2200,.03,.5);choir([65,69,72,77],114.9,119.6,.07,.5,.6);sub(29,114.8,120,.2,.1);[box(m,115.0+i*.24,.06,(-1)**i*.5) for i,m in enumerate([77,81,84,89,84,81,77,76,79,84,88,84,79,76,74,77])];drum(114.85,.8);pad([43,55,59,62],119.8,122.7,.075,1700);choir([62,67,71],119.7,122.8,.05);pad([45,46,57],122.6,127.0,.06,500);pulse(124.8,126.9,[33,33,34,33],.2,.10,380);[heart(t,.3) for t in(123,123.9,124.8,125.5,126.2)]
pad([45,57,60,64],127.0,131.9,.055,800);[box(m,t,.05) for t,m in((127.2,76),(128.1,72),(129.0,69))];pad([41,53,57,60,65],131.8,135.4,.09,1700,.3,.3);horn(65,132.0,.8,.08);horn(69,132.7,.7,.08);horn(72,133.3,2.0,.1);choir([60,65,69],132,135.4,.06);drum(132.0,.6)
sub(24,135.3,142.9,.3,.6);choir([33,40,45,52],135.6,142.8,.09,1.2,.6);riser(136.0,140.6,.12);[drum(t,.7) for t in(135.4,136.4,137.2,138.0,138.7,139.4,140.0)];pad([45,52,57,64],137,140.8,.08,1400,1,.2);drum(141.35,1.0);pad([40,41,52],141.3,143.6,.08,600,.03,.9)
cluster(143.4,145.5,.008,81,1.5,.2);cluster(148.3,150.2,.007,82,1.2,.2)
pad([57,64,69],150.2,153.6,.045,1300,.6,.4);[box(m,t,.09) for t,m in((150.4,81),(150.9,84),(151.4,88),(151.9,86),(152.4,84),(152.9,81))]
pad([41,53,57,60],153.5,158.0,.09,1100,.5,.5);theme(154.2,.85,0,.075,1);sub(29,153.6,158,.18,.5)
pad([45,57,60,64],157.8,161.4,.09,1500,.4,.3);pad([41,53,57,60,69],161.3,164,.1,1900,.3,.3);pad([43,55,59,62,67],163.9,166.9,.1,1900,.3,.3);choir([57,64,69,72],158,166.8,.075,1.0,.6);sub(33,157.8,161.3,.2);sub(29,161.3,163.9,.2);sub(31,163.9,166.8,.2);theme(161.5,.95,0,.10,1);[drum(t,.45) for t in(158.0,159.7,161.4,163.0,164.0,165.4)]
sub(22,167.6,172.7,.28,.2);choir([33,34,40],168.0,172.6,.08,1.5,.03);cluster(168.8,172.65,.014,80,3.6,.02);[heart(t,.42) for t in(169.4,170.1,170.8,171.4,171.9,172.3)]
sub(21,173.95,176.0,.34,.02);pad([39,40,45,46],173.98,175.6,.12,1100,.01,.06);cluster(173.98,175.56,.022,83,.02,.02);drum(173.96,1.0);[box(m,t,.05,.2) for t,m in((174.6,69),(175.1,68),(175.6,64),(176.0,63))]

def stomp(t,g=1.0):
    x=t_(3.4);put(sfx,np.sin(2*np.pi*np.cumsum(24+58*np.exp(-x*9))/SR)*np.exp(-x*1.7)+F(ns(3.4),hi=220)*np.exp(-x*2.2)*.8,t,g,0,.5);x=t_(2.4);put(sfx,F(ns(2.4),300,2400)*np.exp(-x*3)*(.3+.7*np.random.RandomState(4).rand(len(x))),t+.04,g*.16,0,.4)
def rumble(t0,d,g=.35,hi=120):x=t_(d);put(sfx,fade(F(ns(d),28,hi)*slow(d,7,.4),.25*d,.35*d),t0,g,0,.1)
def stone(t0,d,g=.16):
    x=t_(d);y=F(ns(d),140,900)*(.35+.65*slow(d,22,.0)**2);put(sfx,fade(y,.1*d,.2*d),t0,g,0,.45)
def groan(t0,d,f0,f1,g=.2):
    x=t_(d);f=np.interp(x,[0,d*.45,d],[f0,f1,f0*.85])*(1+.02*np.sin(2*np.pi*5*x));ph=2*np.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)/k**.7 for k in range(1,16));y=F(y,90,240)+.7*F(y,380,620);put(sfx,fade(y,.2*d,.4*d),t0,g,0,.9)
def debris(t,n=20,sp=1.2,g=.12):
    for i in range(n):x=t_(.09);put(sfx,F(ns(.09),500,3500)*np.exp(-x*60),t+rs.rand()**1.5*sp,g*rs.uniform(.3,1),rs.uniform(-.8,.8),.2)
def scream(t,d=1.45,g=.10,f=520):
    x=t_(d);fr=np.interp(x,[0,.12,d*.7,d],[f*.7,f*1.25,f*1.15,f*.8])*(1+.03*np.sin(2*np.pi*7*x));ph=2*np.pi*np.cumsum(fr)/SR;y=sum(np.sin(ph*k)/k**.6 for k in range(1,14));y=F(y,800,1300)+.6*F(y,2300,3200);put(sfx,fade(y,.03,.3),t,g,0,1.3)
def glowhum(t0,d,g=.05,f=220):x=t_(d);put(sfx,fade(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.5*x+np.sin(x*3))+.3*np.sin(2*np.pi*f*2.01*x),.3*d,.4*d),t0,g,0,.7)
def wings(t,n=9,g=.07):
    for i in range(n):x=t_(.1);put(sfx,F(ns(.1),500,3200)*np.sin(np.pi*x/.1)**2,t+i*.11+rs.rand()*.03,g*rs.uniform(.5,1),-.5+i*.1,.2)
# opening flight
bell(.05,.22,294);whoosh(1.4,2.2,.24,120,1500,.55);wings(.6,12,.06);rumble(2.6,1.9,.2);groan(2.9,2.4,42,52,.10)
stone(5.4,1.4,.16);groan(5.5,1.5,46,62,.12);whoosh(7.05,.9,.28,80,700,.85);stomp(7.38,1.0);debris(7.45,40,2.2,.16);rumble(7.4,3.6,.4);whoosh(8.05,.5,.14);rumble(9,3,.18);wings(10.5,10,.05)
whoosh(12.4,.7,.14);click(13.55,.35,900);boom(13.55,.4,50,.8);whoosh(14.22,.3,.12);step(15.9,.12)
step(16.9,.14);step(17.35,.14);knock(17.95,.6);scream(18.0,1.3,.12,430);boom(18.0,.5);whoosh(19.3,.4,.12);[step(19.9+i*.36,.24,60,500,(-1)**i*.5) for i in range(5)];x=t_(.35);put(sfx,F(ns(.35),900,7000)*np.exp(-x*12),21.88,.35,0,.6);boom(21.88,.8,30,2);flap(22.32,.25);step(22.36,.18,150,1200)
rumble(24.25,2.5,.42,150);creak(24.4,2.2,.10,140,260);[(knock(25+i*.13,.28)) for i in range(7)];chn(25.0,14,.10,.12);[creak(26.9+i*.507,.25,.09,210,330) for i in range(4)];[step(26.95+i*.507,.2,60,300) for i in range(4)]
whoosh(29.8,.35,.2);knock(29.86,.6);creak(29.85,.4,.1);[step(30.0+i*.19,.2,80,700,(-1)**i*.3) for i in range(9)];whoosh(33.55,.8,.18,90,900);boom(33.6,.6,30,2.4);groan(35.2,2.6,38,34,.12)
rumble(38.4,1.9,.5,160);debris(38.9,30,1.4,.14);stone(39.75,.9,.45);stomp(40.2,.85);whoosh(40.3,.6,.3,150,2200);x=t_(.5);put(sfx,F(ns(.5),300,1800)*np.exp(-x*11)*np.sin(2*np.pi*70*x),40.32,.35,0,.4);[put(sfx,fade(F(ns(1.7),700,2600)*slow(1.7,9,.2),.1,.8),40.45,.10,p,.6) for p in(-.6,.6)];[step(40.6+i*.07,.13,80,700,rs.uniform(-.8,.8)) for i in range(24)];stone(41.35,.35,.14);stone(41.95,.3,.12)
[(step(43.7+i*.42,.22,60,420,-.3),step(43.72+i*.42,.18,60,420,.4)) for i in range(3)];x=t_(.35);put(sfx,F(np.sign(np.sin(2*np.pi*640*x)),500,2500),43.62,.05,0,.4);[step(45.0+i*.1,.12,80,700,rs.uniform(-.8,.8)) for i in range(26)];[(knock(t,.3),click(t+.03,.25,900)) for t in(46.9,47.15,47.4,47.75,48.0)]
click(49.5,.3,1400);knock(49.98,.4);click(50.35,.3,1800);whoosh(50.7,.7,.12,300,2500);[drip(51.2+i*.24,.09*(.8**i)) for i in range(5)];glowhum(48.2,9.5,.028,196)
[step(52.4+i*.2,.16,90,800) for i in range(5)];whoosh(53.55,.25,.18);step(53.7,.2);scrape(56.1,.6,.18);debris(56.2,14,.8,.14);whoosh(56.85,1.1,.26,200,2600,.7);scream(56.9,1.3,.07,760);boom(57.75,.35,46,1.2)
whoosh(59.35,.5,.3,300,5000,.9);scream(59.42,1.62,.17,560);boom(59.42,1.0,34,2.0);[whoosh(59.7+i*.33,.4,.12,400,4000) for i in range(4)]
wings(61.9,8,.03)
rumble(63.7,6.5,.42,110);debris(64.2,30,4,.07);stone(64.0,1.3,.24);groan(65.2,2.4,40,48,.16);glowhum(67,3.2,.03,110);stone(66.4,.7,.12)
rumble(70.3,2.9,.5,140);whoosh(71.4,1.9,.34,80,900,.7);stone(70.6,1.6,.22);groan(70.8,2.0,48,60,.10);debris(71.0,30,2,.10);whoosh(72.7,.7,.25);stomp(72.95,.6);debris(73.0,26,1.2,.15);whoosh(74.0,1.6,.2,150,1400);wings(74.2,7,.05)
step(75.3,.1);stone(76.6,.6,.10);[stone(t,.35,.07) for t in(77.8,78.8,79.8,80.6)];stone(83.6,1.3,.26);groan(83.7,1.4,50,44,.10);whoosh(84.6,.9,.2,100,900)
whoosh(86.0,1.4,.2,80,700);boom(87.35,1.0,28,3);groan(87.6,2.6,34,30,.16);whoosh(88.7,.9,.2,90,900);whoosh(90.6,.9,.18,90,900);groan(91.4,2,30,33,.12);debris(91.5,12,2,.05)
stone(93.6,.4,.08);whoosh(94.55,.5,.2);[(boom(94.7+i*.5,.42,52,.4),click(94.72+i*.5,.3,700)) for i in range(6)];glowhum(94.5,3.1,.06,98);[whoosh(94.9+i*.5,.35,.08,900,6000) for i in range(5)];stone(98.2,.9,.12);groan(98.0,1.8,46,38,.12)
whoosh(100.0,1.4,.3,120,1600,.5);whoosh(101.1,.9,.2,200,2600);x=t_(.12)
for t in(103.02,):put(sfx,F(np.sign(np.sin(2*np.pi*900*t_(.18))),500,3500),t,.04,0,.3)
click(103.0,.3,2200);whoosh(105.85,.4,.14);stone(106.3,1.3,.34);groan(106.2,1.3,52,64,.10);glowhum(106.4,2.6,.05,330);[box(m,107.0+i*.09,.06) for i,m in enumerate([84,88,91,96])];[step(110.0+i*.24,.12,150,1200) for i in range(5)]
glowhum(111.9,3.0,.09,147);stone(112.3,2.2,.24);whoosh(114.65,1.9,.42,200,5000,.93);boom(114.8,.9,36,2.4);glowhum(114.8,8.0,.045,175);[drip(t,.07,p) for t,p in((115.9,.6),(117.6,-.5),(119.3,.4),(121.2,-.6),(123.6,.5))];[put(sfx,fade(F(ns(1.2),500,1500)*slow(1.2,8,.2),.2,.6),t,.04,p,.6) for t,p in((117.9,-.5),(118.6,.5),(119.3,0))]
boom(124.9,.7,30,2);[step(124.95+i*.34,.24,60,420) for i in range(5)];click(124.92,.5,500)
stone(129.7,1.2,.16);groan(130.0,1.6,44,54,.09);whoosh(131.9,.9,.2,100,1000)
rumble(135.4,5.4,.75,130);stone(136.2,4.3,.55);debris(135.8,70,5,.16);groan(136.4,3.6,36,58,.18);[boom(t,.55,30,1.6) for t in(135.5,136.9,138.3)];stomp(140.2,.7)
stomp(141.35,1.1);x=t_(1.6);put(sfx,F(ns(1.6),200,3800)*np.exp(-x*3.2)*(.3+.7*slow(1.6,60,0)),141.35,.42,0,.5);debris(141.4,60,1.7,.2);glowhum(141.5,3,.05,82)
for t in(145.75,146.2,146.65):
    x=t_(2.6);put(sfx,np.sin(2*np.pi*np.cumsum(38+70*np.exp(-x*20))/SR)*np.exp(-x*2.6)*1.0+sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*c) for f,a,c in((82,.8,6),(131,.5,8),(197,.35,11),(302,.2,15)))+F(ns(2.6),150,1600)*np.exp(-x*26)*.7,t,.85,0,1.1);debris(t+.05,14,.7,.12)
glowhum(148.6,5.2,.06,131);whoosh(150.35,1.0,.12,300,2200)
stone(154.0,.8,.10);groan(154.4,3.0,58,43,.17);[drip(155.0+i*.33,.12,(-1)**i*.4) for i in range(9)];whoosh(157.9,1.1,.14,90,800);whoosh(161.4,.9,.18,300,3000);[boom(161.9+i*.93,.36,30,1.5) for i in range(5)];glowhum(161.4,2.4,.03,392)
stone(167.0,2.6,.55);creak(167.2,2.0,.22,58,112);rumble(167.1,2.2,.6);whoosh(168.2,1.4,.22,200,3000,.6);groan(169.1,2.0,44,36,.10)
whoosh(172.72,.4,.3,200,2000,.95);boom(172.75,.7,26,1.4);[click(173.02+i*.05,.16,1700) for i in range(3)];boom(173.96,1.2,24,2.4);x=t_(1.55);put(sfx,fade(F(ns(1.55),900,4200)*(.4+.6*np.abs(np.sin(2*np.pi*13*x))),.02,.02),173.98,.10,0,.6);[creak(173.98,1.5,.12,60,190)]
# reverb
x=t_(2.6);ir=np.stack([F(ns(2.6),hi=5200)*np.exp(-x*2.6) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wr=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.55
# hard silences for effect
def gate(b,t0,t1,k,f=.03):
    g=np.interp(np.arange(N)/SR,[t0-f,t0,t1,t1+f],[1,k,k,1]);b*=g[:,None]
for b in(amb,mus,sfx):gate(b,61.02,63.5,.06,.04)
gate(wr,61.3,63.5,.10,.3)
for b in(amb,mus):gate(b,145.45,145.72,.25,.05)
for b in(amb,mus,sfx):gate(b,172.62,173.93,.13,.03)
for b in(amb,sfx):gate(b,175.55,176.4,.0,.02)
# voice: gentle clean-up, then duck everything under it
V=F(v,75);e=np.sqrt(np.convolve(V**2,np.ones(2400)/2400,'same'));V=V*np.minimum(1,(np.percentile(e,95)/(e+1e-4))**.25*1.0+0)*1.0;V*=.115/np.sqrt((V[e>np.percentile(e,40)]**2).mean())
lv=np.interp(np.arange(N)/SR,[0,12.3,12.5,16.9,17.1,46.2,46.4,48.0,48.2,142.8,143.0,157.9,158.1,168.7,168.9,176],[1,1,1.35,1.35,1,1,1.3,1.3,1,1,1.35,1.35,1,1,1.75,1.75]);V=V*lv;V=np.tanh(V*1.05)/1.05
act=np.minimum(1,np.sqrt(np.convolve(V**2,np.ones(7200)/7200,'same'))/.05);act=F(act,hi=5,o=1)
sfx*=(1-.58*act)[:,None];bg=.40*(mus*1.15+amb*1.1+wr*.85)*(1-.55*act)[:,None]
mix=bg+sfx*.6+V[:,None]
r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voice',r(V),'bg',r(bg),'sfx',r(sfx*.55))
a=int(.006*SR);mix[:a]*=np.linspace(0,1,a)[:,None];mix[-a:]*=np.linspace(1,0,a)[:,None]
import soundfile as sf;sf.write('mix_raw.wav',np.tanh(mix*.95)/.95,SR,subtype='FLOAT');sf.write('bed.wav',bg+sfx*.6,SR,subtype='FLOAT')
