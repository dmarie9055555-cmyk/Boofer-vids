cd /home/claude/film6/out; printf "file a.mp4\nfile b1.mp4\nfile b2.mp4\n" > l.txt
ffmpeg -v error -y -i mix.wav -af "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140,volume=5dB,alimiter=limit=0.84:level=false" m2.wav; I=$(ffmpeg -i m2.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(-14-($I))"); echo lufs $I gain $G
ffmpeg -v error -y -f concat -i l.txt -i m2.wav -af "volume=${G}dB,alimiter=limit=0.84:level=false" -c:v libx264 -preset medium -b:v 15M -maxrate 24M -bufsize 30M -pix_fmt yuv420p -c:a aac -b:a 224k -shortest -movflags +faststart final.mp4
ffmpeg -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; ls -la final.mp4
mkdir -p chk; ffmpeg -v error -y -i final.mp4 -ac 1 -ar 16000 chk/v16.wav; cd /home/claude/asr; python3 long.py /home/claude/film6/out/chk | tail -3
