"""Free narrator: Adam, the deeper voice Diana picked on 2026-12-28 (Kokoro am_adam; not the ElevenLabs Adam, runs locally, no account, no credits). Replaces ElevenLabs.
Usage: python3 say.py script.txt voice.mp3        speak it (a script with no mood tags is auto-tagged first)
       python3 say.py --tag script.txt tagged.txt only add the emotion tags, then read and correct them by hand
A tag in [brackets] sets the emotion until the next one. A blank line = a paragraph pause.
Unknown tags stop the run, so a tag is never read aloud.
2026-12-27 rebuild, after Diana said the narration sounded low quality. The old chain raised his pitch 10%, spoke up to
1.5x, mixed up to half of other voices into him, read every sentence alone, then distorted and echoed the result.
Now: his own pitch and tone, sentences of one mood read together, better pronunciation (misaki), clean finish, and every
line is transcribed and recorded again if a word is wrong. Do not bring back pitch shifting, tanh or echo.
Env: VOICE (default am_adam), PACE (default 1.06), MIX (how much melody a mood borrows, default .35)."""
import sys,re,os,glob,difflib,subprocess,numpy as np,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__))
PACE=float(os.environ.get('PACE','1.06'));VOICE=os.environ.get('VOICE','am_adam');MIX=float(os.environ.get('MIX','.35'))
#          melody borrowed from (weights, times MIX)  speed gain
MOOD=dict(
 normal  =(dict(),                           1.12,1.00),
 excited =(dict(am_eric=.45,af_jessica=.30), 1.18,1.05),
 happy   =(dict(am_eric=.35,af_sky=.25),     1.15,1.02),
 scared  =(dict(af_sky=.45,af_jessica=.15),  1.12,0.95),
 panic   =(dict(af_jessica=.45,am_santa=.15),1.24,1.08),
 whispers=(dict(af_nicole=.50),              1.04,0.82),
 sad     =(dict(af_nicole=.30,am_onyx=.25),  1.02,0.90),
 angry   =(dict(am_santa=.35),               1.12,1.08),
 serious =(dict(bm_lewis=.50),               1.04,1.00),
 shocked =(dict(af_sky=.30,am_eric=.30),     1.06,1.00),
 funny   =(dict(bm_fable=.35,am_eric=.20),   1.12,1.00),
 slow    =(dict(bm_lewis=.25),               0.98,0.96),
 fast    =(dict(am_eric=.30),                1.24,1.00))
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
    """The tone (first 128 numbers) is always his own; a mood only bends the melody (last 128) a little."""
    p={k:w*MIX for k,w in MOOD[mood][0].items()};v=V[VOICE].copy()
    v[...,128:]=v[...,128:]*(1-sum(p.values()))+sum(V[k][...,128:]*w for k,w in p.items());return v
def words(t):return re.sub(r"[^a-z0-9' ]",' ',re.sub(r'\[[^\]]*\]',' ',t).lower().replace('\u2019',"'")).replace('good night','goodnight').split()
def listener():
    """Speech checker from kit/asr. Without it the lines are not checked, and that is said out loud."""
    d=glob.glob(os.path.join(H,'..','asr','sherpa-onnx-nemo-parakeet*/'))
    if not d:print('NOTE: no speech checker found, lines were NOT checked');return None
    import sherpa_onnx
    from scipy.signal import resample_poly
    d=d[0];r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',num_threads=2,model_type='nemo_transducer')
    def hear(x):
        q=r.create_stream();q.accept_waveform(16000,resample_poly(np.pad(x,4800),2,3).astype('float32'));r.decode_stream(q);return words(q.result.text)
    return hear
def wrong(a,b):return 0 if ''.join(a)==''.join(b) else sum(max(i2-i1,j2-j1) for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if t!='equal')
def trim(x,g):
    """Cut the silence around a line, never its first or last sound, and set its level."""
    h=120;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]);k=np.where(e>e.max()*.012)[0]
    x=x[max(0,k[0]*h-960):k[-1]*h+2400].copy();x*=.1*g/(np.sqrt((x[np.abs(x)>.01]**2).mean())+1e-9)
    x[:120]*=np.linspace(0,1,120);x[-480:]*=np.linspace(1,0,480);return x
def main(src,out):
    from kokoro_onnx import Kokoro
    from misaki import en
    k=Kokoro(H+'/kokoro.onnx',H+'/voices.bin');V=np.load(H+'/voices.bin');sr=24000
    g2p=en.G2P(trf=False,british=False,fallback=lambda t:(k.tokenizer.phonemize(t.text,'en-us'),2));hear=listener()
    txt=open(src,encoding='utf-8').read()
    tags=[t.strip().lower() for t in re.findall(r'\[([^\]]+)\]',txt)]
    bad=[t for t in tags if t not in MOOD and t not in PAUSE]
    if bad:sys.exit(f'Unknown tags {bad}. Use: {", ".join([*MOOD,*PAUSE])}')
    if not any(t in MOOD for t in tags):txt=autotag(txt);print('Auto-tagged:\n'+txt)
    S={m:style(V,m) for m in MOOD};S0=V[VOICE];A=[];sil=lambda s:A.append(np.zeros(int(s*sr)));mood='normal';again=0;left=[]
    def raw(s,st,sp):return np.asarray(k.create(g2p(s)[0],voice=st,speed=sp,is_phonemes=True,trim=False)[0],float)
    def line(s):
        nonlocal again
        _,sp,g=MOOD[mood];sp*=PACE;join=lambda f,v:np.concatenate([np.concatenate([trim(raw(p,v,f),g),np.zeros(2400)]) for p in re.findall(SENT,s) if re.search(r'\w',p)])
        best=None
        for i,make in enumerate([lambda:trim(raw(s,S[mood],sp),g),lambda:trim(raw(s,S[mood],sp*.94),g),lambda:trim(raw(s,S0,sp*.94),g),lambda:join(sp*.94,S[mood]),lambda:join(sp*.88,S0)]):
            x=make()
            if hear is None:return x
            n=wrong(words(s),hear(x))
            if best is None or n<best[0]:best=(n,x)
            if n==0:break
            again+=1
        if best[0]:left.append(s)
        return best[1]
    for para in re.split(r'\n\s*\n',txt.strip()):
        for part in re.split(r'(\[[^\]]+\])',para.replace('\n',' ')):
            part=part.strip()
            if not part:continue
            if part[0]=='[':
                t=part[1:-1].strip().lower()
                if t in PAUSE:sil(PAUSE[t])
                else:mood=t
                continue
            L=[]
            for s in re.findall(SENT,part):          # sentences of one mood are read together, so they flow like speech
                s=s.strip()
                if not re.search(r'\w',s):continue
                if L and len(L[-1])+len(s)<170:L[-1]+=' '+s
                else:L.append(s)
            for s in L:A.append(line(s));sil(.08)
        sil(.2)
    y=np.concatenate(A);y*=.9/np.abs(y).max();sf.write(out+'.wav',y,sr,subtype='FLOAT')
    # gentle levelling only; the two-step loudnorm keeps one steady gain for the whole reading
    af='aresample=48000,highpass=f=60,acompressor=threshold=0.18:ratio=2:attack=15:release=180'
    r=subprocess.run(['ffmpeg','-hide_banner','-i',out+'.wav','-af',af+',ebur128','-f','null','-'],capture_output=True,text=True).stderr
    gain=-16-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.wav','-af',f'{af},volume={gain:.2f}dB,alimiter=limit=0.84:level=false','-ar','48000','-b:a','256k',out],check=True);os.remove(out+'.wav')
    print(f'{out}: {len(y)/sr:.1f}s, {len(words(txt))/(len(y)/sr):.2f} words a second, {again} lines recorded again')
    if left:print('STILL WRONG, reword these lines:\n  '+'\n  '.join(left))
if __name__=='__main__':
    if sys.argv[1]=='--tag':
        t=autotag(re.sub(r'\[[^\]]+\]\s*','',open(sys.argv[2],encoding='utf-8').read()));open(sys.argv[3],'w').write(t+'\n');print(t)
    else:main(*sys.argv[1:3])
