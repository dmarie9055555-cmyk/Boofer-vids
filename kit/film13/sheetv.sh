# sheetv.sh file fps out cols
ffmpeg -y -v error -i $1 -vf "fps=$2,scale=200:-1,tile=$4" -frames:v 1 $3
