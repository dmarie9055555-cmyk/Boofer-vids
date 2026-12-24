import sherpa_onnx,soundfile as sf,glob,json,sys,numpy as np
d=glob.glob('sherpa-onnx-nemo-parakeet*/')[0];D=sys.argv[1]
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',num_threads=2,model_type='nemo_transducer')
a,sr=sf.read(D+'/v16.wav',dtype='float32');e=np.array([np.abs(a[i:i+800]).mean() for i in range(0,len(a)-800,800)])
W=[];s=0
while s<len(a):
    t=min(len(a),s+sr*60)
    if t<len(a):
        lo=(s+sr*40)//800;t=(lo+int(np.argmin(np.convolve(e[lo:t//800],np.ones(5)/5,'same'))))*800
    q=r.create_stream();q.accept_waveform(sr,a[s:t]);r.decode_stream(q);R=q.result;new=1
    for k,ts in zip(R.tokens,R.timestamps):
        if k[0] in ' ▁' or new: W.append([round(s/sr+ts,2),k.strip(' ▁')]);new=0
        else: W[-1][1]+=k
    s=t
json.dump(W,open(D+'/words.json','w'))
o='';last=-9
for t,w in W:
    if t-last>9:o+=f'\n[{t}] ';last=t
    o+=w+' '
print(len(W),o)
