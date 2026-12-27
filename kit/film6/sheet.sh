# sheet.sh "0,1,2" frac cols -> sheet.jpg
rm -f out/*.ppm; node --max-old-space-size=6000 film.mjs mid "$1" ${2:-.55} 2>&1 | grep -v "^$" | head -${ERR:-12} | cut -c1-600
n=$(ls out/i*.ppm 2>/dev/null | wc -l); [ $n -gt 0 ] && montage $(ls -v out/i*.ppm) -tile ${3:-2}x -geometry ${4:-900}x+4+4 -quality 88 sheet.jpg && echo $n frames
