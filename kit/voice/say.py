"""Free narrator: Fenrir (Kokoro, runs locally, no account, no credits). Replaces ElevenLabs.
Usage: python3 say.py script.txt voice.mp3        speak it (a script with no mood tags is auto-tagged first)
       python3 say.py --tag script.txt tagged.txt only add the emotion tags, then read and correct them by hand
A tag in [brackets] sets the emotion until the next one. A blank line = a paragraph pause.
Unknown tags stop the run, so a tag is never read aloud.
How it acts: the tone of the voice always stays Fenrir, but each emotion borrows the melody and timing of another
stock voice (last 128 numbers of the style), so he really changes pitch, pace and energy instead of only speed."""
import sys,re,os,subprocess,numpy as np,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__))
RATE=float(os.environ.get('RATE','1.10'))   # small lift only: a big one is what made the old narrator sound like a robot
#          melody from (weights)              tone from            speed gain gap
MOOD=dict(
 normal  =(dict(),                            {},                  1.20,1.00,.16),
 excited =(dict(am_eric=.45,af_jessica=.30),  {},                  1.27,1.16,.10),
 happy   =(dict(am_eric=.35,af_sky=.25),      {},                  1.22,1.08,.12),
 scared  =(dict(af_sky=.45,af_jessica=.15),   dict(af_nicole=.12), 1.30,0.92,.14),
 panic   =(dict(af_jessica=.45,am_santa=.15), {},                  1.38,1.22,.07),
 whispers=(dict(af_nicole=.50),               dict(af_nicole=.45), 1.22,0.55,.26),
 sad     =(dict(af_nicole=.30,am_onyx=.25),   dict(af_nicole=.12), 1.08,0.78,.30),
 angry   =(dict(am_santa=.35),                {},                  1.22,1.28,.12),
 serious =(dict(bm_lewis=.50),                {},                  1.10,0.95,.26),
 shocked =(dict(af_sky=.30,am_eric=.30),      {},                  1.12,1.05,.32),
 funny   =(dict(bm_fable=.35,am_eric=.20),    {},                  1.20,1.04,.16),
 slow    =(dict(bm_lewis=.25),                {},                  1.00,0.95,.28),
 fast    =(dict(am_eric=.30),                 {},                  1.38,1.05,.06))
PAUSE={'pause':.35,'long pause':.75,'beat':.18}
SENT=r'.+?(?:[.!?…]+["”’\']*(?=\s|$)|$)'
RULES=[('whispers',r'\b(whisper\w*|shh+|quietly|hush)\b'),
 ('panic',r'\b(run|no,? no|help|hurry|get out|please don.t|look out)\b.*!'),
 ('angry',r'\b(how dare|liar|lied|hate|furious|stole)\b'),
 ('sad',r'\b(cried|crying|tears|goodbye|miss(ed)? (him|her|them|you)|never came back|alone|died|gone forever|sorry)\b'),
 ('shocked',r'\b(it was (me|him|her|my)|behind (me|you)|saw why|wasn.t (a|my|the)|all along|the truth|already)\b'),
 ('scared',r'\b(dark\w*|shadow\w*|scream\w*|blood|monster|teeth|eyes|footsteps|shak\w+|scratch\w*|but (tonight|last night|then|one night)|something|somebody|watching)\b'),
 ('funny',r'\b(grandma|pancakes?|toilet|butt|chicken|socks?|ninety.nine)\b'),
 ('serious',r'\b(must|never|have to|rule|can.t|always|nobody|forbidden)\b')]
def autotag(t):
    out=[]
    for para in re.split(r'\n\s*\n',t.strip()):
        o='';last=None
        for s in re.findall(SENT,para.replace('\n',' ')):
            s=s.strip()
            if not s:continue
            m=next((k for k,r in RULES if re.search(r,s,re.I)),'excited' if '!' in s else 'normal')
            o+=('' if m==last else f'[{m}] ')+s+' ';last=m
        out.append(o.strip())
    return '\n\n'.join(out)
def style(V,mood):
    F=V['am_fenrir'];p,t=MOOD[mood][:2];v=F*0
    v[...,128:]=F[...,128:]*(1-sum(p.values()))+sum(V[k][...,128:]*w for k,w in p.items())
    v[...,:128]=F[...,:128]*(1-sum(t.values()))+sum(V[k][...,:128]*w for k,w in t.items());return v
def edges(x,sr):
    """Cut the silence around a line but never its first or last sound (the library's own trim swallowed first words)."""
    h=sr//200;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);k=np.where(e>e.max()*.012)[0]
    x=x[max(0,k[0]*h-sr*40//1000):k[-1]*h+sr*70//1000].copy()
    n=int(.22*sr);r=lambda a:np.sqrt((a[np.abs(a)>.01]**2).mean()+1e-9);b=np.clip(.8*r(x)/r(x[:n]),1,1.7)   # lift a weak first word
    x[:2*n]*=np.interp(np.arange(len(x[:2*n])),[0,n,2*n],[b,b,1]);return x
def main(src,out):
    from kokoro_onnx import Kokoro
    k=Kokoro(H+'/kokoro.onnx',H+'/voices.bin');V=np.load(H+'/voices.bin');sr=24000
    txt=open(src,encoding='utf-8').read()
    tags=[t.strip().lower() for t in re.findall(r'\[([^\]]+)\]',txt)]
    bad=[t for t in tags if t not in MOOD and t not in PAUSE]
    if bad:sys.exit(f'Unknown tags {bad}. Use: {", ".join([*MOOD,*PAUSE])}')
    if not any(t in MOOD for t in tags):txt=autotag(txt);print('Auto-tagged:\n'+txt)
    mood='normal';A=[];S={m:style(V,m) for m in MOOD};sil=lambda s:A.append(np.zeros(int(s*sr)));R=np.random.RandomState(len(txt))
    for para in re.split(r'\n\s*\n',txt.strip()):
        for part in re.split(r'(\[[^\]]+\])',para.replace('\n',' ')):
            part=part.strip()
            if not part:continue
            if part[0]=='[':
                t=part[1:-1].strip().lower()
                if t in PAUSE:sil(PAUSE[t])
                else:mood=t
                continue
            _,_,sp,g,gap=MOOD[mood];c='';L=[]
            for s in re.findall(SENT,part):          # very short sentences stay together so they flow
                c+=s
                if len(c.strip())>=22:L.append(c);c=''
            if c.strip():
                if L and len(c.strip())<12:L[-1]+=c
                else:L.append(c)
            for s in L:
                s=s.strip()
                if not re.search(r'\w',s):continue
                x,sr=k.create(s,voice=S[mood],speed=sp*(1+R.uniform(-.025,.025)),lang='en-us',trim=False);x=edges(np.asarray(x,float),sr)
                x=x/(np.sqrt((x[np.abs(x)>.01]**2).mean())+1e-9)*.10*g*(1+R.uniform(-.04,.04))
                n=min(160,len(x)//2);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);A.append(x);sil(gap*R.uniform(.8,1.25))
        sil(.16)
    y=np.concatenate(A)*1.6;sf.write(out+'.wav',np.tanh(y)*.9,sr)
    # warm, close-microphone finish: a little body, softer s sounds, gentle levelling, and a trace of room so it is not sterile
    af=f'asetrate={int(sr*RATE)},aresample=48000,highpass=f=70,equalizer=f=170:t=q:w=1:g=1.8,equalizer=f=3200:t=q:w=1.2:g=1.2,deesser=i=0.25,acompressor=threshold=0.2:ratio=1.8:attack=12:release=160,aecho=1:0.9:11|23|37:0.05|0.035|0.02,loudnorm=I=-16:TP=-1.5:LRA=14'
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.wav','-af',af,'-ar','48000','-b:a','192k',out],check=True);os.remove(out+'.wav')
    print(f'{out}: {len(y)/sr/RATE:.1f}s')
if __name__=='__main__':
    if sys.argv[1]=='--tag':
        t=autotag(re.sub(r'\[[^\]]+\]\s*','',open(sys.argv[2],encoding='utf-8').read()));open(sys.argv[3],'w').write(t+'\n');print(t)
    else:main(*sys.argv[1:3])
