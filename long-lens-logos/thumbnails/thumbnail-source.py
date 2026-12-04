import json,math
S="/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad"
Y="#F5B700";G="#22C55E";K="#0B0B0C";Wt="#FFFFFF"
C=json.load(open(S+"/mapdata/countries.geojson"))["features"]
W,H=1280,720
def proj(lon0,lat0,s):
    m=lambda lat: math.degrees(math.log(math.tan(math.pi/4+math.radians(max(min(lat,82),-82))/2)))
    y0=m(lat0)
    return lambda lon,lat:((lon-lon0)*s+W/2,(y0-m(lat))*s+H/2)
def path(feat,P):
    g=feat["geometry"];polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    out=[]
    for poly in polys:
        for ring in poly:
            out.append("M"+"L".join("%.1f,%.1f"%P(*c[:2]) for c in ring)+"Z")
    return "".join(out)
def centroid(iso):
    f=[f for f in C if f["properties"]["ADM0_A3"]==iso][0]
    g=f["geometry"];polys=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    ring=max((p[0] for p in polys),key=len);xs=[c[0] for c in ring];ys=[c[1] for c in ring]
    return sum(xs)/len(xs),sum(ys)/len(ys)
def mapsvg(lon0,lat0,s,hl={},outline={},arcs=[],dim=False):
    P=proj(lon0,lat0,s);base="";hi="";ol=""
    for f in C:
        iso=f["properties"]["ADM0_A3"];d=path(f,P)
        base+=f'<path d="{d}"/>'
        if iso in hl: hi+=f'<path d="{d}" fill="{hl[iso]}"/>'
        if iso in outline: ol+=f'<path d="{d}" fill="none" stroke="{outline[iso]}" stroke-width="4"/>'
    a=""
    for (x1,y1),(x2,y2) in [(P(*p),P(*q)) for p,q in arcs]:
        mx,my=(x1+x2)/2,(y1+y2)/2;dd=math.hypot(x2-x1,y2-y1)
        a+=f'<path d="M{x1:.0f},{y1:.0f} Q{mx:.0f},{my-dd*0.3:.0f} {x2:.0f},{y2:.0f}"/>'
    return f'''<svg width="{W}" height="{H}" style="position:absolute;inset:0">
<defs><radialGradient id="oc" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1a1c20"/><stop offset="1" stop-color="#050506"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="aglow"><feGaussianBlur stdDeviation="5"/></filter></defs>
<rect width="{W}" height="{H}" fill="url(#oc)"/>
<g fill="{'#2a2a2a' if dim else '#4a4a4a'}" stroke="#6b6b6b" stroke-width="0.8">{base}</g>
<g filter="url(#glow)" opacity="0.9">{hi}</g><g stroke="#fff" stroke-opacity="0.8" stroke-width="2">{hi}</g>{ol}
<g fill="none" stroke="{Y}" stroke-width="10" opacity="0.6" filter="url(#aglow)">{a}</g>
<g fill="none" stroke="{Y}" stroke-width="4">{a}</g>
<rect width="{W}" height="{H}" fill="none" stroke="#000" stroke-width="120" opacity="0.35" filter="url(#glow)"/>
</svg>'''
CSS=f'''@font-face{{font-family:Anton;src:url(file://{S}/fonts/Anton-Regular.ttf)}}
body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#000;font-family:Anton}}
.t{{position:absolute;color:#fff;text-transform:uppercase;line-height:.95;text-shadow:0 6px 30px rgba(0,0,0,.9),0 0 4px #000}}
.bar{{display:inline-block;background:{Y};color:#0B0B0C;padding:4px 22px 0;text-shadow:none;box-shadow:0 12px 40px rgba(0,0,0,.7)}}
.blk{{display:inline-block;background:#0B0B0C;color:#fff;padding:4px 22px 0;text-shadow:none}}
.bino{{position:absolute;left:34px;top:30px;width:64px;opacity:.95}}'''
BINO=f'''<svg class="bino" viewBox="0 0 200 172"><g fill="{Y}"><rect x="32" y="4" width="40" height="34" rx="7"/><rect x="128" y="4" width="40" height="34" rx="7"/><rect x="22" y="30" width="60" height="96" rx="14"/><rect x="118" y="30" width="60" height="96" rx="14"/><circle cx="52" cy="124" r="46"/><circle cx="148" cy="124" r="46"/><rect x="76" y="46" width="48" height="52" rx="8"/></g><g fill="none" stroke="#0B0B0C" stroke-width="6"><circle cx="52" cy="124" r="30"/><circle cx="148" cy="124" r="30"/></g></svg>'''
def page(name,body):
    open(f"{S}/thumb-{name}.html","w").write(f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>")
# 1 Spotlight
page("1-spotlight", mapsvg(126,37,24,hl={"JPN":Y})+BINO+
 '<div class="t" style="left:60px;top:250px;font-size:150px">JAPAN\'S<br><span class="bar">TIME BOMB</span></div>')
# 2 Versus
page("2-versus", mapsvg(31,-20,40,hl={"BWA":G},outline={"ZWE":"#ffffff"},dim=True)+BINO+
 '<div class="t" style="right:60px;bottom:60px;font-size:200px"><span class="bar">WHY?</span></div>'+
 f'<div class="t" style="left:190px;top:420px;font-size:52px"><span style="color:{G}">▲</span> RICH</div><div class="t" style="left:470px;top:250px;font-size:52px"><span style="color:#ff4d4d">▼</span> BROKE</div>')
# 3 Flow
cn=centroid("CHN");targets=["KEN","ZMB","AGO","NGA","ETH","PAK","LKA","ARG","DJI"]
page("3-flow", mapsvg(55,18,4.2,hl={"CHN":Y,**{t:G for t in targets}},arcs=[(cn,centroid(t)) for t in targets])+BINO+
 '<div class="t" style="left:0;right:0;text-align:center;bottom:40px;font-size:150px">FOLLOW THE <span style="color:'+Y+'">MONEY</span></div>')
# 4 Power face template
sil=f'''<svg width="560" height="720" style="position:absolute;left:0;top:0"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9a9a9a"/><stop offset="1" stop-color="#2a2a2a"/></linearGradient></defs>
<ellipse cx="280" cy="250" rx="135" ry="165" fill="url(#sg)"/><path d="M30,720 C40,520 140,450 280,440 C420,450 520,520 530,720Z" fill="url(#sg)"/>
<text x="280" y="270" text-anchor="middle" font-family="Inter" font-weight="800" font-size="26" fill="#111">B&amp;W LEADER</text><text x="280" y="305" text-anchor="middle" font-family="Inter" font-weight="800" font-size="26" fill="#111">PHOTO HERE</text></svg>'''
page("4-powerface", mapsvg(-122,44,9,hl={"USA":Y})+'<div style="position:absolute;inset:0;background:linear-gradient(90deg,#000 0,#000 22%,transparent 40%)"></div>'+sil+
 '<div class="t" style="right:50px;bottom:45px;font-size:130px"><span class="blk">NO WAY</span> <span class="bar">OUT</span></div>')
