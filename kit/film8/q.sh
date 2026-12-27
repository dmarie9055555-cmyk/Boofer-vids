# q.sh out u : every shot at moment u, 13 columns
export VERT=1;u=$2;A=$(for i in $(seq 0 2 64);do echo -n "$i@$u,";done);B=$(for i in $(seq 1 2 64);do echo -n "$i@$u,";done)
node film.mjs sh ${A%,} & node film.mjs sh ${B%,} & wait
python3 - $1 $u <<'P'
import sys
from PIL import Image,ImageDraw
o,u=sys.argv[1:];w,h=180,320
for p in range(2):
    q=Image.new('RGB',(w*11,h*3))
    for k in range(33):
        i=p*33+k
        if i>64:break
        m=Image.open(f'/tmp/s_{i}@{u}.ppm').resize((w,h));ImageDraw.Draw(m).text((4,2),str(i),fill='yellow');q.paste(m,(k%11*w,k//11*h))
    q.save(f'{o}{p}.png')
P
