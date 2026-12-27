"""Free tagged narrator (Kokoro, runs locally, no account, no credits). Replaces ElevenLabs.
Usage: python3 say.py script.txt voice.mp3      (needs setup.sh to have fetched the model)
A tag in [brackets] sets the mood until the next mood tag. A blank line = a paragraph pause.
Moods: normal excited scared whispers sad angry serious slow fast    Pauses: [pause] [long pause]
Unknown tags stop the run, so a tag is never read aloud."""
import sys,re,os,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
H=os.path.dirname(os.path.abspath(__file__))
#        speed  gain  gap  pitch(semitones)
# The "In this town" narrator: a clean stock voice, played faster so the pitch rises with it.
# The model reads whole passages, so its own melody carries the feeling. Moods only nudge pace and loudness: this engine cannot truly act, so WRITE the feeling (short lines, ... ! ?).
RATE=float(os.environ.get('RATE','1.3'));VOICE=os.environ.get('VOICE','am_michael')
#        speed gain gap
MOOD=dict(normal=(1.0,1,.10,0),excited=(1.06,1.06,.06,0),scared=(1.03,.97,.12,0),whispers=(.93,.72,.2,0),
 sad=(.92,.93,.2,0),angry=(1.03,1.06,.08,0),serious=(.96,1,.16,0),slow=(.9,1,.18,0),fast=(1.1,1,.05,0))
def pitch(x,sr,s):
    k=2**(s/12);p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'asetrate={int(sr*k*RATE)},aresample={sr},atempo={1/k:.5f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    return np.frombuffer(p,np.float32).astype(float)
def chunks(p):
    """Whole passages up to about 260 characters, split only at sentence ends."""
    o=[];c=''
    for s in re.findall(r'.+?(?:[.!?…]+["”’\']*(?=\s|$)|$)',p):
        if c and len(c)+len(s)>260:o.append(c);c=''
        c+=s
    return o+[c] if c.strip() else o
def main(src,out):
    k=Kokoro(H+'/kokoro.onnx',H+'/voices.bin');v=k.get_voice_style(VOICE)
    mood='normal';A=[];sr=24000;sil=lambda s:A.append(np.zeros(int(s*sr)))
    for para in re.split(r'\n\s*\n',open(src,encoding='utf-8').read().strip()):
        for part in re.split(r'(\[[^\]]+\])',para.replace('\n',' ')):
            part=part.strip()
            if not part:continue
            if part[0]=='[':
                t=part[1:-1].strip().lower()
                if t in('pause','long pause'):sil(.3 if t=='pause' else .7)
                elif t in MOOD:mood=t
                else:sys.exit(f'Unknown tag [{t}]. Use: {", ".join(MOOD)}, pause, long pause')
                continue
            sp,g,gap,st=MOOD[mood]
            for s in chunks(part):
                s=s.strip()
                if not re.search(r'\w',s):continue
                x,sr=k.create(s,voice=v,speed=sp*.93,lang='en-us');x=np.asarray(x,float)
                x=pitch(x,sr,st);x=x/(np.sqrt((x[np.abs(x)>.01]**2).mean())+1e-9)*.11*g
                n=min(120,len(x)//2);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);A.append(x);sil(gap)
        sil(.15)
    y=np.concatenate(A);sf.write(out+'.wav',np.tanh(y*1.1)*.9,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-b:a','192k',out],check=True);os.remove(out+'.wav')
    print(f'{out}: {len(y)/sr:.1f}s')
main(*sys.argv[1:3])
