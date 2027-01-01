# clear.py in.png out.png HEIGHT bw|colour : cut-out photo kept clear and easy to recognise (light and sharpness only, face not changed)
import sys,numpy as np
from PIL import Image,ImageFilter
a,b,h,mode=sys.argv[1:5];h=int(h)
im=Image.open(a).convert('RGBA');w=round(h*im.width/im.height);al=im.getchannel('A').resize((w,h),Image.BICUBIC)
rgb=im.convert('RGB')
rgb=rgb.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)).filter(ImageFilter.UnsharpMask(6,75,3))
x=np.asarray(rgb).astype(float)/255;L=x@[.299,.587,.114];big=np.asarray(Image.fromarray((L*255).astype('uint8')).filter(ImageFilter.GaussianBlur(h/16))).astype(float)/255
T=np.clip(L**.72,0,1);T=np.clip(T+.30*(L-big),0,1);T=np.clip((T-.06)/.86,0,1)           # open the shadows, keep the shape of the face
o=np.repeat(T[...,None],3,2) if mode=='bw' else np.clip(x*(T/np.maximum(L,.02))[...,None],0,1)
A=np.asarray(al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.6))).astype(float)
Image.fromarray(np.dstack([(o*255),np.clip((A-90)/110,0,1)*255]).astype('uint8'),'RGBA').save(b)
