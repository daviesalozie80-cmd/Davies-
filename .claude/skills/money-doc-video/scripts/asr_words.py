import os
import sherpa_onnx, numpy as np, wave, sys, json
M=os.environ.get('VIDWORK', '/tmp/vidwork/') + 'asr/sherpa-onnx-zipformer-en-2023-06-26/'
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M+'encoder-epoch-99-avg-1.int8.onnx',decoder=M+'decoder-epoch-99-avg-1.int8.onnx',joiner=M+'joiner-epoch-99-avg-1.int8.onnx',tokens=M+'tokens.txt',num_threads=4)
w=wave.open(sys.argv[1]); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
st=float(sys.argv[4]) if len(sys.argv)>4 else 0; end=float(sys.argv[2]); x=x[int(st*sr):int(end*sr)]
# chunk at quiet points ~ every 20s
win=int(.05*sr); e=np.array([np.sqrt((x[i:i+win]**2).mean()) for i in range(0,len(x)-win,win)])
cuts=[0]; 
while cuts[-1]+20/.05 < len(e):
    a=int(cuts[-1]+15/.05); b=int(cuts[-1]+25/.05); cuts.append(a+int(np.argmin(e[a:b])))
cuts.append(len(e))
words=[]
for a,b in zip(cuts,cuts[1:]):
    s=rec.create_stream(); s.accept_waveform(sr,x[a*win:b*win]); rec.decode_stream(s)
    r=s.result; off=a*.05+st
    cur=None
    for tok,ts in zip(r.tokens,r.timestamps):
        if tok.startswith(('▁',' ')) or cur is None:
            if cur: words.append(cur)
            cur=[tok.lstrip('▁ '),round(ts+off,2)]
        else: cur[0]+=tok
    if cur: words.append(cur)
json.dump(words,open(sys.argv[3],'w'))
print(' '.join(f'{w}@{t}' for w,t in words))
