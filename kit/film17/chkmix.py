import re,json,difflib,numpy as np,soundfile as sf,sys
n=lambda s:re.sub(r"[^a-z0-9]",'',s.lower())
m={'10':'ten','8':'eight','9':'nine','mr':'mister','30':'thirty','0':'zero','1':'one','2':'two','3':'three','4':'four','5':'five','6':'six','7':'seven','babies':'baybees','doughnuts':'donuts'}
a=[n(w) for w in re.sub(r'\[[^\]]*\]','',open('script.txt').read()).split()];W=json.load(open('mt/words.json'));b=[m.get(n(w),n(w)) for _,w in W]
print(len(a),len(b))
for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if t!='equal':print(W[min(k,len(W)-1)][0] if W else '',t,a[i:j],b[k:l])
x,sr=sf.read('out/mix.wav');x=x.mean(1)
print('loudness per 5s:',' '.join('%.0f'%(20*np.log10(np.sqrt((x[i:i+5*sr]**2).mean())+1e-9)) for i in range(0,len(x),5*sr)))
