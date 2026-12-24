import json,re,difflib,numpy as np,soundfile as sf
x,sr=sf.read('usr/v48.wav',dtype='float32');W=json.load(open('usr/words.json'))
n=lambda t:re.sub(r"[^a-z' ]",' ',t.lower().replace('é','e')).split()
T=open('/home/user/Davies-/scripts/beyond-row-z/01-chelsea-debt-narration.txt').read().replace('BlueCo 22','BlueCo twenty two').replace('22 Holdco','twenty two Holdco')
A=[];st=[];ch=False
for p in T.strip().split('\n\n'):
    if re.match(r'(Cold open|Chapter \d)',p): ch=True;continue
    st.append((len(A),ch,p));ch=False;A+=n(p)
B=[w[0].lower() for w in W];mp={}
for o,a,b,c,d in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
    for i in range(a,b): mp[i]=min(c+(i-a if o=='equal' else 0),len(W)-1)
h=480;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)])
def quiet(t,lo=.75,hi=.12):
    """middle of the longest silence just before a word"""
    a=max(0,int((t-lo)*100));b=int((t+hi)*100);q=e[a:b]<.004;best=(0,a);c=0
    for i,v in enumerate(q):
        c=c+1 if v else 0
        if c>best[0]:best=(c,a+i-c//2)
    return best[1]/100,best[0]/100
cuts=[]
for i,c,p in st[1:]:
    t=W[mp[i]][1];q,l=quiet(t);cuts.append((q,2.6 if c else .52,l,p[:40]))
bad=[c for c in cuts if c[2]<.12];print('paragraph joins',len(cuts),'unsafe',bad)
# ending: replace cut-off "beyond Row Z" with the clean one from the opening
iz=[k for k,w in enumerate(B) if w=='beyond'];a0,z0=W[iz[0]][1],W[iz[-1]][1];print('beyond at',[W[k][1] for k in iz])
sil=lambda s:np.zeros(int(s*sr),'float32');out=[sil(.25)];pos=0;off=[];tot=.25
def join(a,b,ms=8):
    k=int(ms*sr/1000);f=np.linspace(0,1,k,dtype='float32');return np.concatenate([a[:-k],a[-k:]*(1-f)+b[:k]*f,b[k:]])
def low(t,r=.06):
    c=np.arange(int((t-r)*200),int((t+r)*200));g=[np.sqrt((x[int(j*240):int(j*240)+480]**2).mean()) for j in c];return c[int(np.argmin(g))]*240+240
i1,i2=low(z0),low(a0);endq=int((26.0+1.62)*sr)
seg_end=x[i2:endq].copy();k=int(.05*sr);seg_end[-k:]*=np.linspace(1,0,k)
lv=lambda s:np.sqrt((s**2).mean());seg_end*=lv(x[i1-sr:i1])/lv(x[i2-sr:i2])
body=join(x[:i1],seg_end)
for q,g,l,p in cuts:
    c=int(q*sr);off.append((round(pos/sr,3),round(tot-pos/sr,3)));out+=[body[pos:c],sil(g)];tot+=(c-pos)/sr+g;pos=c
off.append((round(pos/sr,3),round(tot-pos/sr,3)));out+=[body[pos:],sil(1.0)]
y=np.concatenate(out);sf.write('usr/paced.wav',y,sr);print('total',len(y)/sr/60,'min =',int(len(y)/sr//60),round(len(y)/sr%60))
def new(t): return round(t+[o for s,o in off if s<=t][-1],2)
s=[w for w in W if w[0]=='SEVENTY'][0][1];print('seventy at',new(s),'£',new(s)/60*259.52,'end £',len(y)/sr/60*259.52)
json.dump(dict(words=[[w,new(t)] for w,t in W],chapters=[new(W[mp[i]][1]) for i,c,p in st if c]),open('usr/timing.json','w'))
print('chapters',[new(W[mp[i]][1]) for i,c,p in st if c])
sf.write('usr/tail.wav',y[-int(5*sr):],sr)
