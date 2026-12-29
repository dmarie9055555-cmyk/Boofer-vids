# takes shots from a shared queue, 6 at a time
cd /home/claude/film6
while true; do
 L=$(flock /home/claude/long/q.lock bash -c 'head -6 /home/claude/long/q.txt | paste -sd,; sed -i 1,6d /home/claude/long/q.txt'); [ -z "$L" ] && break
 node --max-old-space-size=2600 long_r.mjs shots $L /home/claude/long/v >> /home/claude/long/w$1.log 2>&1 || echo "FAIL $L" >> /home/claude/long/w$1.log
done; echo finished >> /home/claude/long/w$1.log
