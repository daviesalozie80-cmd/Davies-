# pace2.py: adds breathing room to the owner's voice (video 2) without changing a word. Usage: python pace2.py  (needs usr/v48.wav, usr/words.json)
import json,re,difflib,numpy as np,soundfile as sf
x,sr=sf.read('usr/v48.wav',dtype='float32');W=json.load(open('usr/words.json'))
n=lambda t:re.sub(r"[^a-z' ]",' ',t.lower().replace('ø','o').replace('’',"'")).split()
T=open('/home/user/Davies-/scripts/beyond-row-z/02-man-united-voiceover.txt').read()
P=[q.strip() for q in re.split(r'\n\s*\n',T) if q.strip()]
CH=['Picture the stand','Six months later','By the way','Now let','So here','Now, the people','So what happens if','So how does','There is one more thing']
SP={'Nothing. They':1.0,'That':.45,'Not near the line':1.3,'The training ground':1.9,'Because the agreement':.7,'And here':.9,'Then the tickets':.5,'I want to be careful':.7,'They came':.9,'But in nineteen':.6,'One word in the comments':.8,'Keep your ticket':.8,'Old Trafford.':.9,'This is your ticket':.5,"It's January":.5}
A=[];st=[]
for q in P: st.append((len(A),q));A+=n(q)
B=[w[0].lower() for w in W];mp={}
for o,a,b,c,d in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
    for i in range(a,b): mp[i]=min(c+(i-a if d-c==b-a else 0),len(W)-1)
h=480;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)])
def quiet(t,lo=.7,hi=.1):
    a=max(0,int((t-lo)*100));b=int((t+hi)*100);q=e[a:b]<.006;best=(0,a);c=0
    for i,v in enumerate(q):
        c=c+1 if v else 0
        if c>best[0]:best=(c,a+i-c//2)
    return best[1]/100,best[0]/100
cuts=[]
for i,q in st[1:]:
    g=next((v for k,v in SP.items() if q.startswith(k)),.28)
    if any(q.startswith(c) for c in CH): g=1.15
    c,l=quiet(W[mp[i]][1]);cuts.append((c,g,l,q[:34]))
print('joins',len(cuts),'unsafe',[c for c in cuts if c[2]<.12])
sil=lambda s:np.zeros(int(s*sr),'float32');out=[sil(.2)];pos=0;off=[];tot=.2
fl=int(.004*sr)
for q,g,l,p in cuts:
    c=int(q*sr);s=x[pos:c].copy();s[-fl:]*=np.linspace(1,0,fl);s[:fl]*=np.linspace(0,1,fl);off.append((pos/sr,tot-pos/sr));out+=[s,sil(g)];tot+=(c-pos)/sr+g;pos=c
off.append((pos/sr,tot-pos/sr));out+=[x[pos:],sil(6.5)];y=np.concatenate(out);sf.write('usr/paced.wav',y,sr)
new=lambda t:round(t+[o for s,o in off if s<=t+.02][-1],2)
N=[[w,new(t)] for w,t in W];par=[[new(W[mp[i]][1]),q[:60]] for i,q in st]
json.dump(dict(words=N,paragraphs=par),open('usr/timing.json','w'))
print('total',len(y)/sr,'min',len(y)/sr/60,'last word',N[-1])
