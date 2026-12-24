import sys,json,re,difflib,numpy as np,soundfile as sf,sherpa_onnx,glob
M=glob.glob('asr/*/')[0]
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M+'encoder-epoch-99-avg-1.int8.onnx',decoder=M+'decoder-epoch-99-avg-1.int8.onnx',joiner=M+'joiner-epoch-99-avg-1.int8.onnx',tokens=M+'tokens.txt',num_threads=1)
n=lambda t:re.sub(r"[^a-z' ]",' ',t.lower().replace('22','twenty two').replace('é','e')).split()
for i in sys.argv[1:]:
    a,sr=sf.read(f'full/p{i}.wav',dtype='float32');m=json.load(open(f'full/p{i}.json'));bad=0;tot=0
    for s,e,t in m:
        st=rec.create_stream();st.accept_waveform(sr,np.concatenate([np.zeros(sr//4,'float32'),a[int(s*sr):int(e*sr)],np.zeros(sr//4,'float32')]));rec.decode_stream(st)
        A,B=n(t),n(st.result.text);tot+=len(A)
        for o in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
            if o[0]!='equal': bad+=o[2]-o[1]; print(f"p{i} {s:6.1f}s  {' '.join(A[o[1]:o[2]])!r} heard {' '.join(B[o[3]:o[4]])!r}")
    print(f'== p{i} words {tot} differ {bad}')
