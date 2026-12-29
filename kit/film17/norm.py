import re,json,difflib
P='/home/claude/long/vg/words.json'
n=lambda s:re.sub(r"[^a-z0-9]",'',s.lower())
m={'10':'ten','8':'eight','9':'nine','mr':'mister','30':'thirty','0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','mitts':'mitts'}
S=[w for w in re.sub(r'\[[^\]]*\]','',open('/home/claude/long/script.txt').read()).split()]
a=[n(w) for w in S];W=json.load(open(P));b=[m.get(n(w),n(w)) for _,w in W]
out=[]
for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if t=='equal':out+=[[W[k+q][0],S[i+q]] for q in range(j-i)]
    else:
        t0=W[min(k,len(W)-1)][0];t1=W[l][0] if l<len(W) else t0+.5;print(t0,t,a[i:j],b[k:l]);out+=[[round(t0+(t1-t0)*q/max(1,j-i),2),S[i+q]] for q in range(j-i)]
json.dump(out,open('/home/claude/long/vg/words2.json','w'));print(len(out),out[-1])
