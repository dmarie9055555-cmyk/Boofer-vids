cd /home/claude/w16
python3 - <<'E'
import re;s=open('tagged.txt').read();open('script.txt','w').write(re.sub(r'\[[^\]]*\]\s*','',s))
E
python3 ../voice/say.py tagged.txt voice.mp3 && ffmpeg -y -v error -i voice.mp3 -ac 1 -ar 16000 v16.wav && (cd ../asr && python3 long.py ../w16 >/dev/null); python3 chk.py words.json
python3 - <<'E'
import soundfile as sf,numpy as np,json
a,sr=sf.read('/home/claude/w16/v16.wav');n=sr/30;e=[float(np.sqrt((a[int(i*n):int((i+1)*n)]**2).mean())) for i in range(int(len(a)/n))]
m=np.percentile(e,95);json.dump([round(min(1,x/m),3) for x in e],open('/home/claude/w16/env.json','w'))
W=json.load(open('/home/claude/w16/words.json'));print(len(a)/sr,' '.join(f'{t}:{w}' for t,w in W))
E
python3 - <<'P'
import json;W=json.load(open('words.json'));S=open('script.txt').read().split();print('WORDS',len(W),len(S))
if len(W)==len(S):W=[[t,s] for (t,_),s in zip(W,S)];json.dump(W,open('words.json','w'))
print(' '.join(f'{t}:{w}' for t,w in W))
P
