# engrave.py in.png out.png HEIGHT [period] : turns a cut-out photo into a black and white engraving (transparent background)
import sys,numpy as np
from PIL import Image,ImageFilter,ImageOps
a,b,h=sys.argv[1:4];h=int(h)*2;per=float(sys.argv[4]) if len(sys.argv)>4 else 15
im=Image.open(a).convert('RGBA');im=im.resize((round(h*im.width/im.height),h),Image.LANCZOS);al=im.getchannel('A')
L=im.convert('L');A=np.asarray(al)/255.;l=np.asarray(L).astype(float)
bl=lambda x,r:np.asarray(Image.fromarray(x.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
m=A>.5;lo,hi=np.percentile(l[m],[2,98]);l=((l-lo)/(hi-lo)).clip(0,1)*255
base=bl(l,h/14);l=l+.55*(128-base)*.8+1.1*(l-bl(l,h/120))+1.2*(l-bl(l,h/420))   # even light, strong detail
t=((l/255-.5)*1.45+.5).clip(0,1);t=t**.9
s=bl(l,h/70)/255;y,x=np.mgrid[0:t.shape[0],0:t.shape[1]].astype(float)
w1=.5+.5*np.sin(2*np.pi*(y+.28*x+s*per*4.2)/per);w2=.5+.5*np.sin(2*np.pi*(y-.75*x-s*per*3)/(per*1.05))
soft=lambda v,k=7:(v*k+.5).clip(0,1)
ink=np.minimum(soft(t*1.18-w1*.92),soft(t*2.3-w2*.9+.02));ink=np.maximum(ink,soft(t-.86,9))*soft(t-.09,9)
g=(ink*255).astype('uint8');A=np.asarray(al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5)))
A=(np.clip((A.astype(float)-110)/70,0,1)*255).astype('uint8')
Image.merge('RGBA',[Image.fromarray(q) for q in(g,g,g,A)]).resize((im.width//2,im.height//2),Image.LANCZOS).save(b)
