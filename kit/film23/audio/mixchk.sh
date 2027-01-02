cd /home/claude/asr && python3 long.py ../w23/mixchk >/dev/null 2>&1; cd ../w23; python3 - <<'P'
import json,re,difflib
M={'25':['twentyfive'],'24':['twentyfour'],'6':['six'],'3':['three'],'10':['ten'],'900':['nine','hundred'],'559':['five','fiftynine']}
n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
a=[n(x) for x in open('script.txt').read().split() if n(x)];b=[];tb=[]
for t,w in json.load(open('mixchk/words.json')):
    w=n(w)
    if w=='night' and b and b[-1]=='good':b[-1]='goodnight';continue
    for q in M.get(w,[w]):b.append(q);tb.append(t)
bad=0
for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,False).get_opcodes():
    if t!='equal':bad+=1;print(t,a[max(0,i-3):j+2],'->',b[max(0,k-3):l+2],'t~',tb[min(k,len(tb)-1)])
print('words',len(a),len(b),'differences',bad)
P
