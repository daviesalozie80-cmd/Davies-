import os
import numpy as np, wave, subprocess, sys
sys.argv=['x']; import ch6 as ch1
SR=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ch1.V0),'-i','vo_full.wav','-t',str(ch1.VEND-ch1.V0),'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.int16).astype(np.float32)
def seg(a,b):
    s=x[int((a-ch1.V0)*SR):int((b-ch1.V0)*SR)].copy(); s[:240]*=np.linspace(0,1,240); s[-240:]*=np.linspace(1,0,240); return s
pts=[ch1.V0]+[g for g,_ in ch1.GAPS]+[ch1.VEND]
parts=[np.zeros(int((ch1.LEAD-0.05)*SR),np.float32)]
for i,(a,b) in enumerate(zip(pts,pts[1:])):
    parts.append(seg(a,b))
    if i<len(ch1.GAPS): parts.append(np.zeros(int(ch1.GAPS[i][1]*SR),np.float32))
y=np.concatenate(parts); n=int(ch1.TOTAL*SR); y=np.concatenate([y,np.zeros(max(0,n-len(y)),np.float32)])[:n]
i0=int(ch1.to_new(ch1.FQ)*SR); i1=int(ch1.to_new(748.3)*SR); y[i0-240:i1]=0
act=np.abs(y)>0; nr=np.sqrt((y[act]**2).mean())
fx=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ch1.C+'06-08_FDR-voice-epidemic-of-bank-failures.wav','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.int16).astype(np.float32)
fr=np.sqrt((fx[np.abs(fx)>0]**2).mean()); fx*=nr/fr*0.95
k=int(ch1.FDR_AT*SR); y[k:k+len(fx)]+=fx[:n-k]
print('narr rms',nr,'fdr rms',fr)
with wave.open('ch6_vo.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.clip(y,-32768,32767).astype('<i2').tobytes())
# sfx
T=ch1.TOTAL; t=np.arange(n)/SR; rng=np.random.default_rng(3)
def env(a,b,fa,fb): return np.clip((t-a)/fa,0,1)*np.clip((b-t)/fb,0,1)
dr=np.zeros(n)
for f,amp in [(55,1),(82.41,.6),(110,.5),(130.8,.25),(164.8,.2)]:
    for dt in (-.15,.15): dr+=amp*np.sin(2*np.pi*(f+dt)*t+rng.uniform(0,6))
dr*=0.6+0.4*np.sin(2*np.pi*t/9)**2; dr/=np.abs(dr).max()
N=ch1.to_new
mask=env(0.5,T,1,2.5)*(1-0.65*env(ch1.FQ_T0,ch1.FQ_T0+6.05,.4,.4))
mask*=1+0.3*env(N(709.4),N(724.0),1.5,1)+0.3*env(N(730.62),N(739.55),1,1)
L=0.12*dr*mask
def boom(at,g):
    m=t>=at; xx=t[m]-at; f=70*np.exp(-xx*2)+38
    yv=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-xx*1.6)+rng.normal(0,1,len(xx))*np.exp(-xx*30)*.3
    o=np.zeros(n); o[m]=yv*g; return o
def whoosh(at,dur=.7,g=.18):
    o=np.zeros(n); i0=max(0,int((at-dur*.7)*SR)); k=int(dur*SR); w=rng.normal(0,1,k); yv=np.zeros(k); a=0
    for i in range(k):
        c=0.02+0.25*np.sin(np.pi*i/k); a+=c*(w[i]-a); yv[i]=a
    yv*=np.sin(np.pi*np.arange(k)/k)**2; o[i0:i0+k]=yv/np.abs(yv).max()*g; return o
for o_ in (666.95,671.1,675.75,680.3,686.45,693.75,699.65,709.4,715.55,724.0,730.62,734.45,739.55,741.6,748.3,754.6,763.1,768.12,777.0): L+=whoosh(N(o_))
for o_,g in ((0.2-ch1.LEAD+ch1.V0,.45),(668.0,.4),(670.45,.55),(674.75,.5),(677.6,.4),(698.2,.4),(704.9,.45),(712.5,.45),(721.2,.35),(729.4,.4),(731.0,.45),(739.75,.55),(762.6,.4),(774.0,.45)): L+=boom(N(o_),g)
L*=np.clip((T-t)/1.5,0,1); L=np.clip(L,-1,1)
with wave.open('ch6_sfx.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.stack([L,L],1)*32767).astype('<i2').tobytes())
print(T)
