# fix.sh id... : re-render whole shots into fix/<id>.mp4
export VERT=1; mkdir -p fix
node film.mjs list > /tmp/list23.txt
for i in $*; do python3 - $i <<'P'
import sys,math
i=int(sys.argv[1]);L=[l.split() for l in open('/tmp/list23.txt')];f=lambda t:math.ceil(float(t)*30-1e-6)
# frames f with T=f/30 >= shot start (starts rounded to .01, checked by the renderer list)
print(i,f(L[i][1]),f(L[i+1][1]) if i+1<len(L) else 2436)
P
done | xargs -P 2 -L1 sh -c 'node film.mjs $1 $2 fix/s$0_$1_$2.mp4 > /dev/null'
