# rend.sh: render chunks of 110 frames, two at a time; skips chunks that exist
export VERT=1; N=2205; C=110; mkdir -p out
seq 0 $(( (N-1)/C )) | xargs -P 2 -I{} sh -c 'a=$(( {}*'$C' )); b=$(( a+'$C' )); [ $b -gt '$N' ] && b='$N'; f=out/c$(printf %02d {}).mp4; [ -s $f ] || node film.mjs $a $b $f >/dev/null 2>>out/err.txt'
