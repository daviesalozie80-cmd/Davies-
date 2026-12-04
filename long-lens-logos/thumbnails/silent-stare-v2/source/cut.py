import sys,os
os.environ["U2NET_HOME"]=os.path.dirname(os.path.abspath(__file__))+"/../u2"
from rembg import remove,new_session
from PIL import Image
sess=new_session("u2net_human_seg")
for spec in sys.argv[1:]:
    src,name,*box=spec.split(":")
    im=Image.open(src).convert("RGB")
    if box: im=im.crop(tuple(int(v) for v in box[0].split(",")))
    out=remove(im,session=sess,alpha_matting=True,alpha_matting_foreground_threshold=240,alpha_matting_background_threshold=10,alpha_matting_erode_size=10)
    out.save(f"cut/{name}.png");print(name,out.size)
