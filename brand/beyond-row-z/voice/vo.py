import re,sys,time,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
import onnxruntime as rt
SR=24000
# spoken form for names the model may misread (written script is unchanged)
SAY=[('BlueCo 22','Blue Co twenty two'),('22 Holdco','twenty two Hold Co'),('Atlético','Atletico'),('Row Z','Row Zed')]
PH=[('ˈatəltɪkˌəʊ','ɐtlˈɛtɪkˌəʊ'),('jˈuːfə','juːˈeɪfə'),('atlˈɛtɪkˌəʊ','ɐtlˈɛtɪkˌəʊ'),('atlˈeɪtɪkˌəʊ','ɐtlˈɛtɪkˌəʊ'),('ˈeɪbɹɐmˌuːvɪtʃ','ɐbɹˈamɐvˌɪtʃ')]
def say(t):
    for a,b in SAY: t=t.replace(a,b)
    return t
def chunks(par):
    """groups of sentences, at least 9 words, so short punch lines keep natural melody"""
    s=re.findall(r'[^.?!]+[.?!]+["”]?',par); out=[];cur=''
    for x in s:
        cur=(cur+' '+x.strip()).strip()
        if len(cur.split())>=9: out.append(cur);cur=''
    if cur:
        if out and len(cur.split())<5: out[-1]+=' '+cur
        else: out.append(cur)
    return out
def trim(a,th=.006,pad=.03):
    i=np.where(np.abs(a)>th)[0]
    return a[max(0,i[0]-int(pad*SR)):i[-1]+int(2*pad*SR)] if len(i) else a
def pick(k,v):
    if isinstance(v,str): return k.get_voice_style(v)
    return sum(k.get_voice_style(n)*w for n,w in v.items()).astype(np.float32)
def engine(threads=1):
    o=rt.SessionOptions();o.intra_op_num_threads=threads
    return Kokoro.from_session(rt.InferenceSession('kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),'voices-v1.0.bin')
def render(k,text,voice,base=1.0,lang='en-gb'):
    st=pick(k,voice);sil=lambda s:np.zeros(int(s*SR),np.float32);out=[];marks=[];n=0
    def add(a):
        nonlocal n; out.append(a);n+=len(a)
    for par in [p.strip() for p in text.split('\n\n') if p.strip()]:
        if re.match(r'(Chapter \d|Cold open)',par): add(sil(1.6 if n else .15));continue
        cs=chunks(par)
        for c in cs:
            w=len(c.split());sp=base*(.94 if w<12 else 1.0 if w<24 else 1.03)
            if '?' in c: sp*=.98
            ph=k.tokenizer.phonemize(say(c),lang)
            for x,y in PH: ph=ph.replace(x,y)
            a,_=k.create(ph,voice=st,speed=sp,is_phonemes=True)
            a=trim(a);marks.append([round(n/SR,2),round((n+len(a))/SR,2),c]);add(a)
            add(sil(.42 if c.rstrip()[-1]=='?' else .28))
        add(sil(.38))
    return np.concatenate(out),marks
