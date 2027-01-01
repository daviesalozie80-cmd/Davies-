# ads.py IMG_DIR : soften the beer and league-sponsor adverts in two photos
import sys
from PIL import Image,ImageFilter,ImageDraw
D=sys.argv[1]
def soft(f,boxes,r,el=False):
    p=Image.open(f'{D}/{f}').convert('RGB');m=Image.new('L',p.size,0);d=ImageDraw.Draw(m)
    for b in boxes:(d.ellipse if el else d.rectangle)(b,fill=255)
    Image.composite(p.filter(ImageFilter.GaussianBlur(r)),p,m.filter(ImageFilter.GaussianBlur(5))).save(f'{D}/{f}',quality=95)
soft('final.jpg',[(60,232,90,330),(165,232,206,330),(262,205,328,322),(424,215,482,318),(494,200,702,314),(730,200,780,300),(838,200,936,300),(1262,282,1334,372),(1420,282,1462,372),(1500,265,1600,360),(0,328,232,430)],26)
soft('arena.jpg',[(655,672,1120,790)],30,True)
# Kerimov portrait made wide: the same photo, blurred, fills the sides
p=Image.open(f'{D}/ker.jpg').convert('RGB');h=1240;w=round(p.width*h/p.height);q=p.resize((w,h),Image.LANCZOS)
b=p.resize((1920,2401)).crop((0,500,1920,1580)).filter(ImageFilter.GaussianBlur(60))
m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rectangle((110,-9,w-110,h),fill=255);m=m.filter(ImageFilter.GaussianBlur(45))
b.paste(q,((1920-w)//2,-10),m);b.save(f'{D}/kerw.jpg',quality=95)
