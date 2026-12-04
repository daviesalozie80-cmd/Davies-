"""Long Lens house style: 'Silent Stare'. B&W person right, glowing yellow outline, white line + yellow bar bottom-left."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import S, Y, K, R, BLUE, COUNTRIES, CSS, BINO, FINISH, _polys
OUT = S + "/out-stare"; os.makedirs(OUT, exist_ok=True)
only = sys.argv[1:]

def outline_path(isos, box, bbox=None, minpts=12):
    """Fit outlines of countries into box=(x,y,w,h). bbox=(lonmin,latmin,lonmax,latmax) filters polygons."""
    rings = []
    for f in COUNTRIES:
        if f["properties"]["ADM0_A3"] not in isos: continue
        for p in _polys(f):
            r = p[0]
            if len(r) < minpts: continue
            if bbox:
                cx = sum(c[0] for c in r) / len(r); cy = sum(c[1] for c in r) / len(r)
                if not (bbox[0] <= cx <= bbox[2] and bbox[1] <= cy <= bbox[3]): continue
            rings.append(r)
    lat = sum(c[1] for r in rings for c in r) / sum(len(r) for r in rings)
    k = math.cos(math.radians(lat))
    xs = [c[0] * k for r in rings for c in r]; ys = [-c[1] for r in rings for c in r]
    x, y, w, h = box
    sc = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    ox = x + (w - (max(xs) - min(xs)) * sc) / 2; oy = y + (h - (max(ys) - min(ys)) * sc) / 2
    return "".join("M" + "L".join(f"{ox + (c[0] * k - min(xs)) * sc:.1f},{oy + (-c[1] - min(ys)) * sc:.1f}" for c in r) + "Z" for r in rings)

def glow(d, col=Y, line="#FFE38A", fill_op=0.07):
    return (f'<path d="{d}" fill="{col}" fill-opacity="{fill_op}"/>'
            f'<g filter="url(#gl)" opacity=".95"><path d="{d}" fill="none" stroke="{col}" stroke-width="13"/></g>'
            f'<path d="{d}" fill="none" stroke="{line}" stroke-width="3.6" filter="url(#rough)"/>')

def bg(inner, tint="#1d1a15"):
    return f'''<svg width="1280" height="720" style="position:absolute;inset:0"><defs>
<radialGradient id="bgr" cx="35%" cy="40%" r="75%"><stop offset="0" stop-color="{tint}"/><stop offset="1" stop-color="#050505"/></radialGradient>
<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter></defs>
<rect width="1280" height="720" fill="url(#bgr)"/>{inner}</svg>'''

def person(name, x, y, h, raw=False):
    """B&W person. raw=True uses the original photo with a lighten blend (dark backgrounds)."""
    g = "grayscale(1) contrast(1.35) brightness(.95)"
    if raw:
        return (f'<img src="file://{S}/photo-dl/{name}.jpg" style="position:absolute;left:{x}px;top:{y}px;height:{h}px;filter:{g};'
                f'mix-blend-mode:lighten;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%)">')
    return (f'<img src="file://{S}/cut/{name}.png" style="position:absolute;left:{x}px;top:{y}px;height:{h}px;'
            f'filter:{g} drop-shadow(0 0 40px rgba(0,0,0,.9));-webkit-mask-image:linear-gradient(0deg,transparent 0,#000 18%)">')

def text(line1, barword, maxw=640, color_bar=Y, bar_text=K):
    n = max(len(line1), len(barword)) or 1
    fs = min(122, int(maxw / (0.47 * n)))
    l1 = f'{line1}<br>' if line1 else ''
    return (f'<div class="t" style="left:58px;bottom:52px;font-size:{fs}px">{l1}'
            f'<span class="bar" style="margin-top:10px;background:{color_bar};color:{bar_text}">{barword}</span></div>')

def save(name, body):
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{FINISH}{BINO}</body></html>"
    open(f"{OUT}/{name}.html", "w").write(html)

US48 = (-126, 24, -66, 50)
T = []  # (name, body)
def add(name, body):
    if not only or any(name.startswith(o) for o in only): save(name, body)

# 01 GAME OVER
add("01-game-over", bg(glow(outline_path({"USA"}, (90, 60, 640, 360), US48))) + person("trump", 650, -40, 860) + text("GAME", "OVER"))
# 02 THIS ISN'T NORMAL (food shortage)
wheat = '<g transform="translate(400,250) scale(2.3)" fill="none" stroke-linecap="round">'
wheat_shape = '<path d="M0,110 L0,-80"/>' + "".join(f'<ellipse cx="-16" cy="{-60 + i * 28}" rx="17" ry="9" transform="rotate(-35 -16 {-60 + i * 28})"/><ellipse cx="16" cy="{-60 + i * 28}" rx="17" ry="9" transform="rotate(35 16 {-60 + i * 28})"/>' for i in range(5))
wh = (f'<g transform="translate(930,340) scale(2.5)"><g filter="url(#gl)" stroke="{Y}" stroke-width="7" fill="none">{wheat_shape}</g>'
      f'<g stroke="#FFE38A" stroke-width="2.4" fill="none">{wheat_shape}</g>'
      f'<path d="M-95,95 L95,-95" stroke="{R}" stroke-width="10" stroke-linecap="round"/></g>')
add("02-isnt-normal-food", bg(wh) + text("THIS ISN'T", "NORMAL"))
# 03 GLOBAL PYRAMID SCHEME
pyr = "M900,90 L1180,600 L620,600Z M733,395 L1067,395 M800,272 L1000,272 M670,510 L1130,510"
nodes = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{Y}"/>' for x, y in [(900, 90), (800, 272), (1000, 272), (733, 395), (1067, 395), (670, 510), (1130, 510), (620, 600), (1180, 600)])
add("03-pyramid-scheme", bg('<g transform="translate(130,10)">' + glow(pyr, fill_op=0.05) + nodes + '</g>') + text("GLOBAL PYRAMID", "SCHEME"))
# 04 WHO'S BUYING EVERYTHING
add("04-whos-buying", bg(glow(outline_path({"CHN"}, (660, 70, 560, 470), (70, 15, 140, 55)))) + text("WHO'S BUYING", "EVERYTHING?", maxw=600))
# 05 INDONESIA'S BIG GAMBLE
add("05-indonesia-gamble", bg(glow(outline_path({"IDN"}, (40, 40, 1200, 330), minpts=30))) + person("prabowo", 640, 150, 600) + text("INDONESIA'S", "BIG GAMBLE", maxw=600))
# 06 THE PRICE OF STUDYING
add("06-price-of-studying", bg(glow(outline_path({"KOR"}, (700, 40, 460, 580), minpts=20))) + text("THE PRICE OF", "STUDYING", maxw=600))
# 07 GDP IS STUPID
la = (f'<img src="file://{S}/photo-dl/la.jpg" style="position:absolute;left:300px;top:40px;width:1100px;filter:grayscale(1) contrast(1.4) brightness(.75);'
      '-webkit-mask-image:radial-gradient(ellipse 60% 70% at 60% 60%,#000 40%,transparent 100%)">')
add("07-gdp-is-stupid", bg("") + la + bg(glow(outline_path({"USA"}, (480, 50, 760, 300), US48), fill_op=0)).replace('<rect width="1280" height="720" fill="url(#bgr)"/>', '') + text("GDP IS", "STUPID"))
# 08 PUTIN
add("08-putin-stare", bg(glow(outline_path({"UKR"}, (60, 60, 760, 420)))) + person("putin", 700, 40, 860) + text("HIS", "NEXT MOVE"))
# 09 THIS TIME IT'S YOU
nuke = (f'<img src="file://{S}/photo-dl/nuke.jpg" style="position:absolute;left:380px;top:-40px;height:800px;transform:scaleX(-1);filter:grayscale(1) contrast(1.4) brightness(.6)">'
        '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#050505 0,#050505 38%,rgba(5,5,5,.2) 70%,rgba(5,5,5,.5) 100%)"></div>')
tl = bg(f'<g filter="url(#gl)"><rect x="0" y="600" width="1280" height="10" fill="{Y}"/></g><rect x="0" y="602" width="1280" height="6" fill="#FFE38A"/>' +
        "".join(f'<circle cx="{x}" cy="605" r="14" fill="{Y}" stroke="#000" stroke-width="4"/>' for x in (760, 960)) +
        f'<circle cx="1160" cy="605" r="22" fill="{R}" stroke="#000" stroke-width="4"/>').replace('<rect width="1280" height="720" fill="url(#bgr)"/>', '')
add("09-its-you", bg("") + nuke + tl + '<div class="lab" style="left:712px;top:540px;font-size:30px">1929</div><div class="lab" style="left:912px;top:540px;font-size:30px">2008</div><div class="lab" style="left:1130px;top:528px;font-size:38px;background:#FF3B30">?</div>' + text("THIS TIME", "IT'S YOU"))
# 10 IRAN
iran = glow(outline_path({"IRN"}, (620, 50, 600, 520)))
add("10-iran", bg(iran + f'<g stroke="{R}" stroke-width="16" stroke-linecap="round"><path d="M866,470 L906,510"/><path d="M906,470 L866,510"/></g>') + text("IRAN'S", "LAST CARD"))
# 11 WHY? US vs Latin America
latam = {"MEX", "GTM", "HND", "SLV", "NIC", "CRI", "PAN", "COL", "VEN", "ECU", "PER", "BOL", "BRA", "PRY", "URY", "ARG", "CHL", "GUY", "SUR"}
add("11-why-us-latam", bg(glow(outline_path({"USA"}, (560, 40, 420, 230), US48)) + glow(outline_path(latam, (880, 120, 360, 580), (-120, -60, -30, 33)), col="#8a8a8a", line="#d0d0d0", fill_op=0.04)) + text("SAME START.", "WHY?"))
# 12 MIDTERMS
add("12-midterms", bg(glow(outline_path({"USA"}, (90, 60, 640, 360), US48))) + person("trump", 650, -40, 860) + text("MIDTERMS", "EXPLAINED"))
# 13 BLUE TSUNAMI
add("13-blue-tsunami", bg(glow(outline_path({"USA"}, (90, 60, 640, 360), US48), col=BLUE, line="#9DB8FF", fill_op=0.1)) + person("trump", 650, -40, 860) + text("A BLUE", "TSUNAMI?", color_bar=BLUE, bar_text="#fff"))
# 14 AOC
add("14-what-can-they-do", bg(glow(outline_path({"USA"}, (90, 60, 640, 360), US48))) + person("aoc", 700, 40, 760) + text("WHAT CAN", "THEY DO?"))
# 15 HAITI NEXT?
add("15-haiti-next", bg(glow(outline_path({"HTI"}, (80, 50, 600, 420), minpts=20))) + person("bukele", 720, 20, 1500) + text("HAITI", "NEXT?"))
# 16 POPULAR VOTE
add("16-popular-vote", bg(glow(outline_path({"USA"}, (90, 60, 640, 360), US48))) + person("trump", 650, -40, 860) + text("TIME FOR THE", "POPULAR VOTE?", maxw=600))
# 17 WHY THE RICH CHOSE HERE (New Zealand)
nz = (f'<img src="file://{S}/photo-dl/nz.jpg" style="position:absolute;left:0;top:0;width:1280px;filter:grayscale(1) contrast(1.3) brightness(.45)">')
add("17-why-here", bg("") + nz + bg(glow(outline_path({"NZL"}, (760, 40, 440, 600), (165, -48, 179, -34), minpts=20))).replace('<rect width="1280" height="720" fill="url(#bgr)"/>', '') + text("WHY THE RICH", "CHOSE HERE"))
# 18 GREENLAND (reference design)
add("18-greenland", bg(glow(outline_path({"GRL"}, (150, 20, 700, 600), minpts=25))) + person("portrait", 640, -105, 980, raw=True) + text("IT'S NOT", "ABOUT ICE"))
print("built")
