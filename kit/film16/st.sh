o=$1;shift;export VERT=1;L=($*);A="";B="";i=0;for x in ${L[@]};do [ $((i%2)) = 0 ] && A="$A,$x" || B="$B,$x";i=$((i+1));done
node film.mjs sh ${A:1} 2>/tmp/e1 & [ -n "$B" ] && node film.mjs sh ${B:1} 2>/tmp/e2 & wait;grep -h -B1 -A2 Error /tmp/e1 /tmp/e2|cut -c1-300
for((k=0;k<${#L[@]};k+=8));do bash ../film5/sheet.sh $o$((k/8)).png 4 ${L[@]:$k:8};done
