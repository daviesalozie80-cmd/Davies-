import sys, os
sys.argv = ["x", "zzz-none"]   # import stare2 without rebuilding the series
sys.path.insert(0, os.path.dirname(__file__))
import stare2 as s2
from lib import CSS, BINO
O = "/home/user/Davies-/long-lens-logos/thumbnails/video-01"
photo = (f'<img src="file://{O}/source/collapse-original.png" style="position:absolute;inset:0;width:1280px;height:720px;transform:scale(1.03);transform-origin:70% 30%;'
         '-webkit-mask-image:linear-gradient(90deg,transparent 0,transparent 648px,#000 800px)">')
usa = s2.outline_path({"USA"}, (100, 95, 470, 270), s2.US48)
for name, l1, bar in [("A-its-just-a-promise", "IT'S JUST", "A PROMISE"),
                      ("B-your-money-isnt-there", "YOUR MONEY", "ISN'T THERE"),
                      ("C-gone-in-48-hours", "GONE IN", "48 HOURS")]:
    body = s2.bg(s2.glow(usa)) + photo + s2.text(l1, bar, maxw=600)
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{s2.FINISH}{BINO}</body></html>"
    open(f"{O}/source/{name}.html", "w").write(html)
print("ok")
