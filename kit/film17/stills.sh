# stills.sh "ids" frac cols name
export OUTD=/home/claude/long/st_$4; rm -rf $OUTD; mkdir -p $OUTD; node --max-old-space-size=5000 long.mjs mid "$1" ${2:-.55} 2>&1 | grep -v "^$" | head -10 | cut -c1-700
ls $OUTD/*.ppm >/dev/null 2>&1 && montage -label '%t' $(ls -v $OUTD/*.ppm) -tile ${3:-4}x -geometry 560x+3+3 -quality 86 /home/claude/long/s_$4.jpg; ls $OUTD | wc -l; rm -f $OUTD/*.ppm
