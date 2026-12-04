"""Shared building blocks for Long Lens thumbnails (1280x720)."""
import json, math
S = "/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad"
Y = "#F5B700"; G = "#22C55E"; K = "#0B0B0C"; R = "#FF3B30"; BLUE = "#2F6BFF"
W, H = 1280, 720
COUNTRIES = json.load(open(S + "/mapdata/countries.geojson"))["features"]
STATES = json.load(open(S + "/mapdata/states.geojson"))["features"]

def _polys(feat):
    g = feat["geometry"]
    return g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]

def merc(lat):
    lat = max(min(lat, 82), -82)
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))

def projector(lon0, lat0, s, cx=W / 2, cy=H / 2):
    y0 = merc(lat0)
    return lambda lon, lat: ((lon - lon0) * s + cx, (y0 - merc(lat)) * s + cy)

def fpath(feat, P, minpts=0):
    out = []
    for poly in _polys(feat):
        ring = poly[0]
        if len(ring) < minpts:
            continue
        out.append("M" + "L".join("%.1f,%.1f" % P(*c[:2]) for c in ring) + "Z")
    return "".join(out)

def country(iso):
    return [f for f in COUNTRIES if f["properties"]["ADM0_A3"] == iso][0]

def centroid(iso):
    ring = max((p[0] for p in _polys(country(iso))), key=len)
    return sum(c[0] for c in ring) / len(ring), sum(c[1] for c in ring) / len(ring)

DEFS = f'''<defs>
<radialGradient id="oc" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#1c1e22"/><stop offset="1" stop-color="#050506"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="glow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter>
<marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10Z" fill="context-stroke"/></marker>
</defs>'''

def worldmap(lon0, lat0, s, hl=None, outline=None, dark=None, arcs=None, land="#474747", border="#6a6a6a",
             states=None, state_stroke="#0B0B0C", cx=W / 2, cy=H / 2, arc_lift=0.3, arc_color=Y, extra=""):
    """hl: {iso: color} glowing fills; outline: {iso: color}; dark: {iso: color} flat fills;
    states: {postal: color} for US states; arcs: [((lon,lat),(lon,lat))]."""
    P = projector(lon0, lat0, s, cx, cy)
    hl = hl or {}; outline = outline or {}; dark = dark or {}
    base = []; hi = []; ol = []; dk = []
    for f in COUNTRIES:
        iso = f["properties"]["ADM0_A3"]; d = fpath(f, P)
        if iso in dark:
            dk.append(f'<path d="{d}" fill="{dark[iso]}"/>')
        else:
            base.append(f'<path d="{d}"/>')
        if iso in hl: hi.append(f'<path d="{d}" fill="{hl[iso]}"/>')
        if iso in outline: ol.append(f'<path d="{d}" fill="none" stroke="{outline[iso]}" stroke-width="4"/>')
    st = ""
    if states is not None:
        sp = []
        for f in STATES:
            pc = f["properties"]["postal"]; col = states.get(pc, "#5a5a5a")
            sp.append(f'<path d="{fpath(f, P)}" fill="{col}"/>')
        st = f'<g stroke="{state_stroke}" stroke-width="2">{"".join(sp)}</g>'
    a = []
    for p, q in (arcs or []):
        (x1, y1), (x2, y2) = P(*p), P(*q)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2; dd = math.hypot(x2 - x1, y2 - y1)
        a.append(f'<path d="M{x1:.0f},{y1:.0f} Q{mx:.0f},{my - dd * arc_lift:.0f} {x2:.0f},{y2:.0f}"/>')
    hi_s = "".join(hi)
    return f'''<svg width="{W}" height="{H}" style="position:absolute;inset:0">{DEFS}
<rect width="{W}" height="{H}" fill="url(#oc)"/>
<g fill="{land}" stroke="{border}" stroke-width="0.9">{"".join(base)}</g>{"".join(dk)}
<g filter="url(#glow)" opacity="0.95">{hi_s}</g><g stroke="#fff" stroke-opacity="0.85" stroke-width="2">{hi_s}</g>{"".join(ol)}{st}
<g fill="none" stroke="{arc_color}" stroke-width="12" opacity="0.55" filter="url(#glow2)">{"".join(a)}</g>
<g fill="none" stroke="{arc_color}" stroke-width="4.5" stroke-linecap="round">{"".join(a)}</g>{extra}
</svg>''', P

def photo(src, x, y, h, rim=True, grade="contrast(1.12) saturate(0.9) brightness(1.06)", flip=False, extra_css=""):
    """Cut-out PNG person with gold rim light."""
    sh = "drop-shadow(0 0 2px rgba(255,214,90,.9)) drop-shadow(0 0 26px rgba(245,183,0,.55))" if rim else ""
    tf = "transform:scaleX(-1);" if flip else ""
    return f'<img src="file://{S}/cut/{src}.png" style="position:absolute;left:{x}px;top:{y}px;height:{h}px;filter:{grade} {sh};{tf}{extra_css}">'

BINO = f'''<svg style="position:absolute;left:38px;top:26px;width:62px" viewBox="0 0 200 172"><g fill="{Y}"><rect x="32" y="4" width="40" height="34" rx="7"/><rect x="128" y="4" width="40" height="34" rx="7"/><rect x="22" y="30" width="60" height="96" rx="14"/><rect x="118" y="30" width="60" height="96" rx="14"/><circle cx="52" cy="124" r="46"/><circle cx="148" cy="124" r="46"/><rect x="76" y="46" width="48" height="52" rx="8"/></g><g fill="none" stroke="#0B0B0C" stroke-width="10"><circle cx="52" cy="124" r="28"/><circle cx="148" cy="124" r="28"/></g></svg>'''

FINISH = '''<svg width="1280" height="720" style="position:absolute;inset:0;pointer-events:none"><defs>
<radialGradient id="vg" cx="50%" cy="48%" r="75%"><stop offset=".6" stop-opacity="0"/><stop offset="1" stop-opacity=".6"/></radialGradient>
<filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .06 0"/></filter></defs>
<rect width="1280" height="720" fill="url(#vg)"/><rect width="1280" height="720" filter="url(#noise)"/></svg>'''

CSS = f'''@font-face{{font-family:Anton;src:url(file://{S}/fonts/Anton-Regular.ttf)}}
body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#050505;font-family:Anton}}
.t{{position:absolute;color:#fff;text-transform:uppercase;line-height:1;text-shadow:0 8px 34px rgba(0,0,0,.95),0 0 4px #000;white-space:nowrap}}
.glow{{text-shadow:0 0 22px rgba(255,255,255,.55),0 8px 34px rgba(0,0,0,.95)}}
.bar{{display:inline-block;background:{Y};color:{K};padding:8px 24px 2px;text-shadow:none;box-shadow:0 14px 44px rgba(0,0,0,.75)}}
.blk{{display:inline-block;background:{K};color:#fff;padding:8px 24px 2px;text-shadow:none;box-shadow:0 14px 44px rgba(0,0,0,.6)}}
.y{{color:{Y}}}
.lab{{position:absolute;font-family:Anton;background:{K};color:#fff;padding:6px 14px 2px;font-size:34px;text-transform:uppercase}}'''

def page(name, body, brand=True):
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{FINISH}{BINO if brand else ''}</body></html>"
    open(f"{S}/out/{name}.html", "w").write(html)
