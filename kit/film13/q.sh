# q.sh out u ids... : stills of shots at moment u (all when no ids), 9 columns, big
export VERT=1;o=$1;u=$2;shift 2;L=${*:-$(seq 0 50)};A="";B="";i=0;for x in $L;do [ $((i%2)) = 0 ]&&A="$A$x@$u,"||B="$B$x@$u,";i=$((i+1));done
node film.mjs sh ${A%,} 2>/tmp/e1 & [ -n "$B" ]&& node film.mjs sh ${B%,} 2>/tmp/e2 & wait;grep -h -A3 Error /tmp/e1 /tmp/e2|cut -c1-300
python3 - $o $u $L <<'P'
import sys,os
from PIL import Image,ImageDraw
o,u,*L=sys.argv[1:];w,h=270,480
for p in range(0,len(L),14):
    q=Image.new('RGB',(w*7,h*2))
    for k,i in enumerate(L[p:p+14]):
        f=f'/tmp/s_{i}@{u}.ppm'
        if not os.path.exists(f):continue
        m=Image.open(f).resize((w,h),Image.LANCZOS);d=ImageDraw.Draw(m);d.text((4,2),str(i),fill='yellow');d.rectangle([30,345,240,370],outline='yellow');q.paste(m,(k%7*w,k//7*h))
    q.save(f'{o}{p//14}.png')
P
