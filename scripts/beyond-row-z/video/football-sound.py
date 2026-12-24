"""Beyond Row Z football sound. Real recorded instruments (VSCO 2 Community Edition, CC0) as a terrace band, plus a
crowd, claps, ball and whistle made here. usage: football-sound.py VSCO_FOLDER out.wav
Feelings: tunnel (worry) > hit (shock) > march (chase) > clock (pressure) > piano (tender) > crowd (pride) > Row Z kick."""
import sys,os,re,wave,numpy as np
from math import gcd
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.io import wavfile
SR=48000;V,OUT=sys.argv[1],sys.argv[2];T=32.4;N=int(T*SR);R=np.random.default_rng(12)
f_=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
lp=lambda x,f:f_(x,f,'low');hp=lambda x,f:f_(x,f,'high');bp=lambda x,a,b:f_(x,[a,b],'band')
C={}
def load(p):
    if p not in C:
        r,x=wavfile.read(os.path.join(V,p));x=x.astype(float);x=x if x.ndim==2 else np.stack([x,x],1);x=x[:,:2];x/=np.abs(x).max()+1e-9
        if r!=SR:k=gcd(r,SR);x=resample_poly(x,SR//k,r//k,axis=0)
        i=np.argmax(np.abs(x).max(1)>.02);C[p]=x[max(0,i-240):]
    return C[p]
NM={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
mid=lambda s:NM[s[:-1]]+12*int(s[-1])
def inst(folder,pat):
    m={}
    for n in sorted(os.listdir(os.path.join(V,folder))):
        q=re.search(r'_([A-G]#?\d)_',n)
        if q and re.search(pat,n):m.setdefault(mid(q[1]),folder+'/'+n)
    return m
CEL=inst('Strings/Cello Section/susvib','v1');CSP=inst('Strings/Cello Section/spic','v2_RR1');VLN=inst('Strings/Violin Section/susVib','v1');TRM=inst('Strings/Violin Section/Trem','v1')
CB=inst('Strings/Solo Contrabass/SusVib','v3');HRN=inst('Brass/F Horn/sus','v2');HLD=inst('Brass/F Horn/sus','v3');TBN=inst('Brass/Tenor Trombone/sus','v3');TBA=inst('Brass/Tuba/sus','v2');TPT=inst('Brass/Trumpet/sus','v3');PNO=inst('Keys/Upright Nr1','_mf_|_pp_')
dry=np.zeros((N,2));wet=np.zeros((N,2))
def put(x,t,g=1,pan=0,send=.3):
    k=int(t*SR)
    if k<0:x=x[-k:];k=0
    m=min(len(x),N-k)
    if m<=0:return
    y=x[:m]*g*np.array([1-max(0,pan),1+min(0,pan)]);dry[k:k+m]+=y;wet[k:k+m]+=y*send
def env(n,a,r):
    e=np.ones(n);A=min(n,int(a*SR));B=min(n,int(r*SR));e[:A]*=np.linspace(0,1,A);e[n-B:]*=np.linspace(1,0,B)**1.4;return e[:,None]
def note(bank,s,t,d,g=.2,a=.05,r=.4,pan=0,send=.35,cut=None):
    m=mid(s) if isinstance(s,str) else s;b=min(bank,key=lambda k:abs(k-m));x=load(bank[b]);k=2**((m-b)/12)
    n=int(min(len(x)/k-2,(d+r)*SR));i=np.arange(n)*k;j=i.astype(int);fr=(i-j)[:,None];y=x[j]*(1-fr)+x[np.minimum(j+1,len(x)-1)]*fr
    y=y*env(n,a,r);y=lp(y,cut) if cut else y;put(y,t,g,pan,send)
def hit(p,t,g=1,pan=0,send=.35,d=None):
    x=load(p);x=x if d is None else x[:int(d*SR)]*env(min(len(x),int(d*SR)),0.001,.25);put(x,t,g,pan,send)
D='VSCO 1 Percussion/drums/';BIG=D+'bass/bdrum_fff_1.wav';MUT=D+'bass/bdrum_muted_mf_1.wav';MF=D+'bass/bdrum_muted_fff_1.wav'
SN=[D+'snare/drum3_marching/'+n for n in('snare3_p_1.wav','snare3_p_2.wav','snare3_p_3.wav','snare3_p_4.wav')];SF=D+'snare/drum3_marching/snare3_f_1.wav';CL=D+'snare/drum3_marching/snare3_click_1.wav'
TEN=[D+f'tenor/tenor_lower/tenor_ff_{i}.wav' for i in(1,2,3)];CY='VSCO 1 Percussion/varMetal/Cymbals/susp/'
def slam(t,g=1):hit(BIG,t,.85*g,send=.5);hit(TEN[0],t,.35*g,-.2,.5)
# ---- the crowd: many separate voices, not plain noise
def crowd(d,n,f0=(110,260),vow='oh',glide=0,rough=.02,lo=250,hi=3200,seed=1):
    q=np.random.default_rng(seed);m=int(d*SR);t=np.arange(m)/SR;o=np.zeros((m,2));F={'oh':((480,90),(850,110),(2500,220)),'ah':((740,120),(1180,140),(2650,240)),'eh':((560,110),(1750,170),(2600,240))}
    for i in range(n):
        b=np.exp(q.uniform(np.log(f0[0]),np.log(f0[1])));w=np.cumsum(q.normal(0,1,m//400+2));w=np.interp(np.arange(m)/400,np.arange(len(w)),w/ (np.abs(w).max()+1))
        f=b*(1+.05*w+.012*np.sin(2*np.pi*q.uniform(4,6.5)*t+q.uniform(0,6)))*2**(glide*np.clip(t/d,0,1)*q.uniform(.6,1.2)/12);ph=np.cumsum(f)/SR+q.random()
        s=2*(ph%1)-1+q.normal(0,.35,m);v=F[vow if q.random()<.75 else 'eh'];k=q.uniform(.92,1.12);y=sum(bp(s,(c-bw)*k,(c+bw)*k)*a for(c,bw),a in zip(v,(1,.75,.35)))
        e=np.interp(np.arange(m)/4000,np.arange(m//4000+2),q.uniform(.35,1,m//4000+2));y*=e;pn=q.uniform(.15,.85);o[:,0]+=y*np.sqrt(1-pn);o[:,1]+=y*np.sqrt(pn)
    air=bp(q.normal(0,1,(m,2)),500,2600);o=o/(o.std()+1e-9)+air/air.std()*.32;o=bp(o,lo,hi);return o/np.abs(o).max()
def claps(t,g=1,n=46,spread=.011):
    m=int(.16*SR);tt=np.arange(m)/SR
    for i in range(n):
        c=R.uniform(850,2300);y=bp(R.normal(0,1,m),c*.75,c*1.3)*np.exp(-tt*R.uniform(55,120));p=R.uniform(-.8,.8);put(np.stack([y,y],1),t+R.normal(0,spread),g*.16*R.uniform(.4,1),p,.55)
def whistle(t,d,g):
    m=int(d*SR);tt=np.arange(m)/SR;tr=.5+.5*np.sign(np.sin(2*np.pi*38*tt));tr=lp(tr,160);y=sum(np.sin(2*np.pi*np.cumsum(f*(1+.012*tr))/SR)*a for f,a in((2850,1),(3060,.7),(5700,.12)))
    y=(y+bp(R.normal(0,1,m),2400,4200)*.5)*(.55+.45*tr)*np.minimum(1,tt/.012)*np.minimum(1,(d-tt)/.03);put(np.stack([y,y],1),t,g,.15,.5)
def kick(t,g):
    m=int(.3*SR);tt=np.arange(m)/SR;y=np.sin(2*np.pi*np.cumsum(62+130*np.exp(-tt*45))/SR)*np.exp(-tt*17)+bp(R.normal(0,1,m),700,3000)*np.exp(-tt*140)*.8;put(np.stack([y,y],1),t,g,0,.35)
def fly(t,d,g):   # the ball leaving: air that rises, thins out and moves away
    m=int(d*SR);tt=np.arange(m)/m;n=R.normal(0,1,m);y=sum(bp(n,f,f*1.5)*np.interp(tt,(0,c-.25,c,c+.3,1.5),(0,0,1,0,0)) for f,c in((500,.1),(800,.35),(1300,.6),(1900,.85)));y*=np.interp(tt,(0,.12,1),(0,1,.05));put(np.stack([y*(1-tt*.8),y*(.4+.6*tt)],1),t,g,0,.7)
def swish(t,g=.12,d=.35):m=int(d*SR);u=np.arange(m)/m;y=bp(R.normal(0,1,m),300,1800)*np.sin(np.pi*u)**2;put(np.stack([y*(1-u*.5),y*(.5+u*.5)],1),t,g,0,.3)
def stampit(t,g=1):hit(MF,t,.6*g,send=.2);hit(D+'snare/drum3_marching/snare3_rimshot_f_1.wav',t,.16*g,.1,.25)
# 1. TUNNEL, 0 to 9.3: worry. The ground is far above us; the drum is a heartbeat
tun=crowd(9.6,36,seed=3);tun=lp(tun,420);put(tun/np.abs(tun).max()*env(len(tun),.4,.5),0,.12,0,.6)
note(CB,'D1',0,9.0,.26,.25,.5);note(CEL,'D1',0,4.4,.12,.4,.6);note(CEL,'D1',4.2,5,.14,.5,.4)
for t in(.12,.44,2.35,2.67,3.6,3.92,4.85,5.17):hit(MUT,t,.5,send=.25)
slam(1.12,1);note(TBA,'D1',1.12,1.1,.2,.02,.7);note(TBN,'D1',1.12,1.0,.12,.02,.7)
swish(3.35)
for t,n in((4.65,'D3'),(5.1,'F3'),(5.5,'A3')):note(PNO,n,t,1.6,.22,.002,.9,send=.6)
note(TRM,'A3',5.7,1.25,.10,.8,.12);note(TRM,'D4',6.0,.95,.09,.7,.12);hit(CY+'susp_hit_softmall_roll2_cresc.wav',5.75,.10,0,.4,1.15)
slam(6.95,.9)
for b,n in((TBA,'D1'),(TBN,'A1'),(TBN,'D2'),(HRN,'F2')):note(b,n,6.95,1.9,.15,.02,.5)
hit(MUT,8.41,.55);hit(MUT,8.66,.7)
# 2. MARCH, 9.5 to 14.3: chase. Marching snare and short cellos, the band walks to the ground
stampit(10.42,1.1);slam(10.42,.5)
b=60/126
for i in range(int(4.75/(b/2))):
    t=9.55+i*b/2;q=i%8;hit(SN[i%4],t,(.26 if q in(0,3,6) else .11),.2,.25)
    if q in(0,3,6):note(CSP,['D2','D2','F2','C2'][(i//8)%4],t,.25,.24,.002,.12,-.2,.25)
    if q in(0,4):hit(MUT,t,.38)
swish(11.3);note(HRN,'D2',11.75,.75,.13,.1,.2);note(HRN,'F2',12.35,.55,.15,.05,.2);note(HRN,'A2',12.9,1.2,.17,.05,.35);note(TBN,'D2',12.9,1.2,.13,.05,.35);slam(12.93,.6)
# 3. CLOCK, 14.3 to 19: pressure. Clicks get closer, notes climb, then stop dead
swish(14.25);t=14.45;k=0
while t<17.4:
    hit(CL,t,.22+.05*(k%2),.35*(-1)**k,.2);note(CSP,int(mid('D2')+[0,0,3,3,5,5,7,7,8,8,10,10,12,12,12,12,12,12,12,12,12,12,12,12,12][min(k,24)]),t,.2,.13+.004*k,.002,.1,-.15,.25);t+=.34-.2*min(1,(t-14.45)/2.9);k+=1
note(TRM,'D4',14.6,2.75,.11,2.2,.08);note(CB,'D1',14.4,3.0,.24,.4,.1)
for i in range(14):x=int(.25*SR);u=np.arange(x)/SR;f=R.uniform(3300,4300);y=(np.sin(2*np.pi*f*u)+.6*np.sin(2*np.pi*f*1.51*u))*np.exp(-u*26);put(np.stack([y,y],1),14.8+i*.19,.022,R.uniform(-.7,.7),.4)
slam(17.46,1);note(TBA,'D1',17.46,1.1,.2,.02,.6);note(TBN,'D2',17.46,.9,.12,.02,.6);hit(MUT,18.46,.4)
# 4. PIANO, 19.4 to 24.4: tender. Everything drops away
for t,n,g in((19.75,'A3',.2),(20.3,'D4',.22),(20.78,'F#4',.24),(21.62,'E4',.2),(22.0,'A3',.2)):note(PNO,n,t,2.2,g,.002,1.2,send=.7)
note(CEL,'D2',19.6,2.6,.15,.7,.7);note(VLN,'F#3',20.2,2.2,.08,.8,.7);stampit(22.02,.6)
note(CEL,'B1',22.5,1.9,.16,.4,.3);note(CEL,'F#2',22.5,1.9,.11,.4,.3)
for t,g in((22.87,.55),(23.17,.62),(23.47,.7)):hit(TEN[1],t,g*.55,send=.4);hit(MUT,t,g*.8)
rise_=crowd(1.7,60,(120,300),'oh',5,seed=5);put(rise_*np.linspace(0,1,len(rise_))[:,None]**2.2,23.0,.30,0,.5)
# 5. THE FANS, 24.62: pride. The whole ground opens up, bright chord, football clap
roar=crowd(5.6,150,(130,420),'ah',1,seed=9);e=np.interp(np.arange(len(roar))/SR,(0,.12,.9,1.08,1.55,1.85,3.9,5.6),(0,.4,.4,1,.9,.26,.24,0));put(roar*e[:,None],24.6,.62,0,.45)
slam(24.62,1.1);hit(CY+'susp_hit_softmall_ff.wav',24.62,.3,0,.5)
def chord(t,d,g,bs,ns):
    note(CB,bs,t,d,.24*g,.03,.4);note(TBA,bs,t,d,.15*g,.03,.4)
    for i,n in enumerate(ns):note(HLD,n,t,d,.13*g,.05,.45,-.3+.2*i,.5);note(TBN,n,t,d,.07*g,.05,.4,.2,.5);note(VLN,mid(n)+12,t,d,.09*g,.08,.5,.3-.2*i,.5)
chord(24.62,1.5,1,'D1',('A1','D2','F#2'));chord(26.2,.95,.55,'G1',('B1','D2','G2'));chord(27.2,.9,.55,'A1',('A1','E2','A2'));chord(28.3,1.3,.6,'D1',('A1','D2','F#2'))
for n,t,d in(('A3',24.62,.7),('D4',25.35,.8),('B3',26.2,.9),('C#4',27.2,.45),('E4',27.7,.45)):note(TPT,n,t,d,.085,.03,.25,.15,.6)
for t in(25.1,25.55,26.0,26.17,26.34,26.9,27.35,27.8,27.97,28.14):claps(t,.9 if t<26.2 else .55);hit(MF,t,.3,send=.4)
# 6. ROW Z, 28.12: our own sound. A boot, the ball flies up and away, the crowd goes "ohh"
kick(28.2,.95);fly(28.25,1.25,.5);oh=crowd(1.9,90,(150,330),'oh',-4,seed=14);put(oh*np.interp(np.arange(len(oh))/SR,(0,.25,.8,1.9),(0,1,.6,0))[:,None],28.75,.34,0,.6)
# 7. CHAPTER: kick-off whistle
whistle(29.95,.42,.10);hit(MF,30.35,.55,send=.5);hit(MF,30.6,.6,send=.5);note(CEL,'D2',30.35,1.7,.14,.2,.8);note(PNO,'D3',30.35,1.6,.2,.002,1,send=.6)
# stadium space: wide, dark, 2.4 s
m=int(2.4*SR);tt=np.arange(m)/SR;ir=np.stack([lp(R.normal(0,1,m),3800),lp(R.normal(0,1,m),3800)],1)*np.exp(-tt*2.9)[:,None];ir[:int(.028*SR)]=0
for d,a in((.045,12),(.083,9),(.131,7)):ir[int(d*SR)]+=a
ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);mix=hp(dry+w*.55,32)
mix-=.35*bp(mix,900,3000)*(1-np.interp(np.arange(N)/SR,(24.3,24.7,26,26.4),(0,1,1,0)))[:,None]  # room for the voice
q=[(round(a,1),round(20*np.log10(np.sqrt((mix[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)) for a,b in((0,3.4),(3.4,6.9),(6.9,9.4),(9.5,14.3),(14.4,17.4),(17.5,19),(19.5,22.6),(22.6,24.6),(24.6,26),(26,28.1),(28.2,29.7),(30,32))];print('levels',q,'peak',round(np.abs(mix).max(),2))
mix=np.tanh(mix/np.abs(mix).max()*1.6)/np.tanh(1.6)*.9
with wave.open(OUT,'wb') as h:h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((mix*32767).astype('<i2').tobytes())
