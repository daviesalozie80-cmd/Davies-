import json,math
S="/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad"
Y="#F5B700"
f=[f for f in json.load(open(S+"/mapdata/countries.geojson"))["features"] if f["properties"]["ADM0_A3"]=="GRL"][0]
g=f["geometry"];polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
rings=[p[0] for p in polys if len(p[0])>25]
k=math.cos(math.radians(72))
pts=[(c[0]*k,-c[1]) for r in rings for c in r]
minx=min(p[0] for p in pts);maxx=max(p[0] for p in pts);miny=min(p[1] for p in pts);maxy=max(p[1] for p in pts)
bx,by,bw,bh=190,18,700,600
sc=min(bw/(maxx-minx),bh/(maxy-miny))
d="".join("M"+"L".join(f"{bx+(c[0]*k-minx)*sc:.1f},{by+(-c[1]-miny)*sc:.1f}" for c in r)+"Z" for r in rings)
html=f'''<html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file://{S}/fonts/Anton-Regular.ttf)}}
body{{margin:0;width:1280px;height:720px;overflow:hidden;position:relative;background:#050505;font-family:Anton}}
.photo{{position:absolute;right:-70px;top:-105px;height:980px;filter:grayscale(1) contrast(1.35) brightness(.92);mix-blend-mode:lighten;
 -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%);}}
.t{{position:absolute;left:58px;bottom:52px;color:#fff;font-size:118px;line-height:1;text-transform:uppercase;text-shadow:0 8px 30px #000,0 0 3px #000}}
.bar{{display:inline-block;background:{Y};color:#0B0B0C;padding:6px 22px 0;text-shadow:none;margin-top:10px;box-shadow:0 14px 40px rgba(0,0,0,.8)}}
</style></head><body>
<svg width="1280" height="720" style="position:absolute;inset:0">
<defs><radialGradient id="bg" cx="35%" cy="40%" r="70%"><stop offset="0" stop-color="#1c1a16"/><stop offset="1" stop-color="#050505"/></radialGradient>
<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter></defs>
<rect width="1280" height="720" fill="url(#bg)"/>
<path d="{d}" fill="{Y}" fill-opacity="0.06"/>
<g filter="url(#gl)" opacity="0.95"><path d="{d}" fill="none" stroke="{Y}" stroke-width="12"/></g>
<path d="{d}" fill="none" stroke="#FFE38A" stroke-width="3.5" filter="url(#rough)"/>
</svg>
<img class="photo" src="file://{S}/photo-dl/portrait.jpg">
<svg width="1280" height="720" style="position:absolute;inset:0;pointer-events:none">
<defs><radialGradient id="vg" cx="55%" cy="45%" r="75%"><stop offset=".55" stop-opacity="0"/><stop offset="1" stop-opacity=".75"/></radialGradient>
<filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .09 0"/></filter></defs>
<rect width="1280" height="720" fill="url(#vg)"/><rect width="1280" height="720" filter="url(#noise)"/>
<g transform="translate(40,26) scale(0.3)" fill="{Y}"><rect x="32" y="4" width="40" height="34" rx="7"/><rect x="128" y="4" width="40" height="34" rx="7"/><rect x="22" y="30" width="60" height="96" rx="14"/><rect x="118" y="30" width="60" height="96" rx="14"/><circle cx="52" cy="124" r="46"/><circle cx="148" cy="124" r="46"/><rect x="76" y="46" width="48" height="52" rx="8"/><g fill="none" stroke="#050505" stroke-width="10"><circle cx="52" cy="124" r="28"/><circle cx="148" cy="124" r="28"/></g></g>
</svg>
<div class="t">IT'S NOT<br><span class="bar">ABOUT ICE</span></div>
</body></html>'''
open(S+"/thumb-greenland.html","w").write(html)
