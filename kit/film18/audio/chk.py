import json,re,sys,difflib
n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
a=[n(x) for x in open('/home/claude/w18/script.txt').read().split() if n(x)];b=[n(x[1]) for x in json.load(open(sys.argv[1]))]
for t,i,j,k,l in difflib.SequenceMatcher(None,a,b,False).get_opcodes():
    if t!='equal':print(t,a[max(0,i-2):j+2],'->',b[max(0,k-2):l+2])
print(len(a),len(b))
