# sh2.sh out cols w ids@u ... : stills on two cores, then one sheet
export VERT=1;o=$1;c=$2;w=$3;shift 3;L=($*);A="";B="";i=0;for x in ${L[@]};do [ $((i%2)) = 0 ] && A="$A,$x" || B="$B,$x";i=$((i+1));done
node film.mjs sh ${A:1} 2>/tmp/e1 & [ -n "$B" ] && node film.mjs sh ${B:1} 2>/tmp/e2 & wait;grep -h -A3 Error /tmp/e1 /tmp/e2|cut -c1-300
python3 - $o $c $w ${L[@]} <<'P'
import sys
from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=sys.argv[4:];h=w*16//9;R=-(-len(L)//c);q=Image.new('RGB',(w*c,h*R))
for k,x in enumerate(L):
    m=Image.open(f'/tmp/s_{x}.ppm').resize((w,h),1);d=ImageDraw.Draw(m);d.text((5,3),x,fill='yellow');d.line((0,h*1370//1920,w,h*1370//1920),fill=(255,220,60));q.paste(m,(k%c*w,k//c*h))
q.save(o)
P
