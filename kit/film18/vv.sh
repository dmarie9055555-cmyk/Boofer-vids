# vv.sh out fps ids... : contact sheet of chunks
o=$1;f=$2;shift 2;python3 - $o $f $* <<'P'
import sys,subprocess
from PIL import Image
o,f=sys.argv[1:3];R=[]
for i in sys.argv[3:]:
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'out/c{i}.mp4','-vf',f'fps={f},scale=186:-1,tile=10x2','-frames:v','1',f'/tmp/v{i}.png']);R.append(Image.open(f'/tmp/v{i}.png'))
w,h=R[0].size;q=Image.new('RGB',(w,h*len(R)));[q.paste(x,(0,h*k)) for k,x in enumerate(R)];q.save(o)
P
