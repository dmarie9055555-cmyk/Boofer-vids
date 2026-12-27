# mv.sh out fps chunks...
o=$1;f=$2;shift 2;i=0;for c in $*;do ffmpeg -y -v error -i out/c$c.mp4 -vf "fps=$f,scale=140:-1,tile=14x2" -frames:v 1 /tmp/mv$i.png;i=$((i+1));done
python3 -c "
import sys
from PIL import Image
R=[Image.open(f'/tmp/mv{i}.png') for i in range($i)];w,h=R[0].size;q=Image.new('RGB',(w,h*$i));[q.paste(x,(0,h*k)) for k,x in enumerate(R)];q.save('$o')"
