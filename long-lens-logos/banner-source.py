import json,math
S="/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad"
W,H=2560,1440; k=10.3; lon0=20; lat0=18
def P(lon,lat): return ((lon-lon0)*k+W/2,(lat0-lat)*k+H/2)
gj=json.load(open(S+"/mapdata/land.geojson"))
d=[]
for f in gj["features"]:
    g=f["geometry"]; polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        for ring in poly:
            pts=[P(*c[:2]) for c in ring]
            d.append("M"+"L".join(f"{x:.1f},{y:.1f}" for x,y in pts)+"Z")
land="".join(d)
grat=""
for lon in range(-180,181,15):
    x,_=P(lon,0); grat+=f'<line x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{H}"/>'
for lat in range(-75,90,15):
    _,y=P(0,lat); grat+=f'<line x1="0" y1="{y:.0f}" x2="{W}" y2="{y:.0f}"/>'
hubs={"NY":(-74,40.7),"LON":(-0.1,51.5),"FRA":(8.7,50.1),"DXB":(55.3,25.2),"BOM":(72.8,19),"SIN":(103.8,1.35),"SHA":(121.5,31.2),"TYO":(139.7,35.7),"LOS":(3.4,6.5),"SAO":(-46.6,-23.5),"JNB":(28,-26.2),"RUH":(46.7,24.7)}
routes=[("NY","LON"),("LON","DXB"),("DXB","SHA"),("SHA","TYO"),("NY","SAO"),("LON","LOS"),("LOS","JNB"),("DXB","BOM"),("BOM","SIN"),("SIN","SHA"),("FRA","SHA"),("SAO","LOS"),("JNB","DXB"),("NY","FRA")]
arcs=""
for a,b in routes:
    x1,y1=P(*hubs[a]); x2,y2=P(*hubs[b]); mx,my=(x1+x2)/2,(y1+y2)/2; dist=math.hypot(x2-x1,y2-y1)
    arcs+=f'<path d="M{x1:.0f},{y1:.0f} Q{mx:.0f},{my-dist*0.25:.0f} {x2:.0f},{y2:.0f}"/>'
dots="".join(f'<circle cx="{P(*v)[0]:.0f}" cy="{P(*v)[1]:.0f}" r="9"/>' for v in hubs.values())
glow="".join(f'<circle cx="{P(*v)[0]:.0f}" cy="{P(*v)[1]:.0f}" r="26"/>' for v in hubs.values())
def L(x,y,w,h,t): return f"M{x},{y} h{t} v{h-t} h{w-t} v{t} h{-w} Z"
logo="""<svg viewBox="0 0 200 172" class="mark"><g fill="#111">
<rect x="32" y="4" width="40" height="34" rx="7"/><rect x="128" y="4" width="40" height="34" rx="7"/>
<rect x="22" y="30" width="60" height="96" rx="14"/><rect x="118" y="30" width="60" height="96" rx="14"/>
<circle cx="52" cy="124" r="46"/><circle cx="148" cy="124" r="46"/>
<rect x="76" y="46" width="48" height="52" rx="8"/><rect x="88" y="20" width="24" height="34" rx="11"/></g>
<g fill="none" stroke="#F5B700" stroke-width="5"><circle cx="52" cy="124" r="30"/><circle cx="148" cy="124" r="30"/></g>
<g stroke="#F5B700" stroke-width="3" stroke-linecap="round"><line x1="94" y1="28" x2="106" y2="28"/><line x1="94" y1="37" x2="106" y2="37"/><line x1="94" y1="46" x2="106" y2="46"/></g></svg>"""
html=f'''<html><head><style>
body{{margin:0;width:{W}px;height:{H}px;background:#0A0A0A;overflow:hidden;font-family:"Inter Display","Inter";}}
.bg{{position:absolute;inset:0}}
.lock{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:22px}}
.bar{{background:#F5B700;display:flex;align-items:center;gap:34px;padding:22px 44px 22px 56px;box-shadow:0 20px 60px rgba(0,0,0,.6)}}
.name{{font-weight:900;font-size:150px;letter-spacing:6px;color:#111;line-height:1}}
.mark{{height:128px}}
.tag{{background:#111;color:#F2EEE6;font-weight:700;font-size:40px;letter-spacing:10px;padding:16px 36px;border:2px solid #F5B700}}
.tag b{{color:#F5B700}}
</style></head><body>
<svg class="bg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset="0.35" stop-color="#0A0A0A" stop-opacity="0"/><stop offset="1" stop-color="#0A0A0A" stop-opacity="0.95"/></radialGradient>
<radialGradient id="land" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="#2A2722"/><stop offset="1" stop-color="#1A1916"/></radialGradient>
<filter id="blur"><feGaussianBlur stdDeviation="10"/></filter></defs>
<g stroke="#F5B700" stroke-opacity="0.07" stroke-width="1.5">{grat}</g>
<path d="{land}" fill="url(#land)" stroke="#F5B700" stroke-opacity="0.35" stroke-width="1.6"/>
<g fill="none" stroke="#F5B700" stroke-opacity="0.55" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round">{arcs}</g>
<g fill="#F5B700" opacity="0.35" filter="url(#blur)">{glow}</g>
<g fill="#F5B700">{dots}</g>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
</svg>
<div class="lock"><div class="bar"><span class="name">LONG LENS</span>{logo}</div></div>
</body></html>'''
open(S+"/banner.html","w").write(html)
