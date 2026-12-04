"""Long Lens 'Silent Stare' v2 - all review fixes applied.
Fixes: lifted background (visible in dark mode), thicker filled outlines, labels for less-known shapes,
faces where possible, curiosity text <=3 words in the bar, layout variety (face left/right)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import S, Y, K, R, BLUE, COUNTRIES, CSS, BINO, _polys
from stare import outline_path
OUT = S + "/out-stare2"; os.makedirs(OUT, exist_ok=True)
only = sys.argv[1:]

# lighter finish: soft vignette only, grain
FINISH = '''<svg width="1280" height="720" style="position:absolute;inset:0;pointer-events:none"><defs>
<radialGradient id="vg" cx="50%" cy="48%" r="80%"><stop offset=".65" stop-opacity="0"/><stop offset="1" stop-opacity=".35"/></radialGradient>
<filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .07 0"/></filter></defs>
<rect width="1280" height="720" fill="url(#vg)"/><rect width="1280" height="720" filter="url(#noise)"/></svg>'''

# faint world map texture for depth
def world_texture():
    from lib import projector, fpath
    P = projector(10, 20, 3.9)
    return '<g fill="#3a342c" opacity=".55">' + "".join(f'<path d="{fpath(f, P)}"/>' for f in COUNTRIES) + '</g>'
TEX = world_texture()

def glow(d, col=Y, line="#FFE9A8", fill_op=0.18):
    return (f'<path d="{d}" fill="{col}" fill-opacity="{fill_op}"/>'
            f'<g filter="url(#gl)" opacity="1"><path d="{d}" fill="none" stroke="{col}" stroke-width="20"/></g>'
            f'<path d="{d}" fill="none" stroke="{line}" stroke-width="5.5" filter="url(#rough)"/>')

def bg(inner, texture=True):
    return f'''<svg width="1280" height="720" style="position:absolute;inset:0"><defs>
<radialGradient id="bgr" cx="40%" cy="40%" r="80%"><stop offset="0" stop-color="#4a4134"/><stop offset=".55" stop-color="#2a251f"/><stop offset="1" stop-color="#1b1814"/></radialGradient>
<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="11"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter></defs>
<rect width="1280" height="720" fill="url(#bgr)"/>{TEX if texture else ""}{inner}</svg>'''

def overlay(inner):
    """Second svg layer (no background) for glows drawn above photos."""
    return f'''<svg width="1280" height="720" style="position:absolute;inset:0"><defs>
<filter id="gl2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="11"/></filter>
<filter id="rough2"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter></defs>{inner.replace("url(#gl)", "url(#gl2)").replace("url(#rough)", "url(#rough2)")}</svg>'''

def person(name, x, y, h, flip=False, raw=False):
    g = "grayscale(1) contrast(1.4) brightness(1.08)"
    tf = "transform:scaleX(-1);" if flip else ""
    if raw:
        return (f'<img src="file://{S}/photo-dl/{name}.jpg" style="position:absolute;left:{x}px;top:{y}px;height:{h}px;filter:{g};{tf}'
                f'mix-blend-mode:lighten;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 30%)">')
    return (f'<img src="file://{S}/cut/{name}.png" style="position:absolute;left:{x}px;top:{y}px;height:{h}px;{tf}'
            f'filter:{g} drop-shadow(0 0 2px rgba(255,233,168,.7)) drop-shadow(0 0 30px rgba(245,183,0,.35)) drop-shadow(0 20px 40px rgba(0,0,0,.8))">')

def text(line1, barword, side="left", maxw=640, color_bar=Y, bar_text=K):
    n = max(len(line1), len(barword)) or 1
    fs = min(128, int(maxw / (0.47 * n)))
    pos = "left:58px" if side == "left" else "right:58px;text-align:right"
    l1 = f'{line1}<br>' if line1 else ''
    return (f'<div class="t" style="{pos};bottom:52px;font-size:{fs}px">{l1}'
            f'<span class="bar" style="margin-top:10px;background:{color_bar};color:{bar_text}">{barword}</span></div>')

def label(txt, x, y, size=40):
    return f'<div class="lab" style="left:{x}px;top:{y}px;font-size:{size}px;color:{Y};border:3px solid {Y}">{txt}</div>'

def save(name, body):
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}{FINISH}{BINO}</body></html>"
    open(f"{OUT}/{name}.html", "w").write(html)
def add(name, body):
    if not only or any(name.startswith(o) for o in only): save(name, body)

US48 = (-126, 24, -66, 50)
USA_L = outline_path({"USA"}, (80, 50, 660, 380), US48)
USA_R = outline_path({"USA"}, (560, 50, 660, 380), US48)

# 01 face right, text left
add("01-he-just-lost", bg(glow(USA_L)) + person("trump", 650, -40, 860) + text("HE JUST", "LOST"))
# 02 food
wheat = '<path d="M0,110 L0,-80"/>' + "".join(
    f'<ellipse cx="-16" cy="{-60 + i * 28}" rx="17" ry="9" transform="rotate(-35 -16 {-60 + i * 28})"/><ellipse cx="16" cy="{-60 + i * 28}" rx="17" ry="9" transform="rotate(35 16 {-60 + i * 28})"/>' for i in range(5))
wh = (f'<g transform="translate(940,330) scale(2.7)"><circle r="120" fill="{Y}" fill-opacity=".14"/><g filter="url(#gl)" stroke="{Y}" stroke-width="9" fill="none">{wheat}</g>'
      f'<g stroke="#FFE9A8" stroke-width="3.2" fill="none">{wheat}</g><path d="M-100,100 L100,-100" stroke="{R}" stroke-width="13" stroke-linecap="round"/></g>')
add("02-isnt-normal", bg(wh) + text("THIS ISN'T", "NORMAL"))
# 03 pyramid: Ponzi (the man who gave the scheme its name) right, pyramid above text
pyr = "M420,40 L640,400 L200,400Z M298,200 L542,200 M335,120 L505,120 M248,300 L592,300"
nodes = "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="{Y}"/>' for x, y in [(420, 40), (335, 120), (505, 120), (298, 200), (542, 200), (248, 300), (592, 300), (200, 400), (640, 400)])
add("03-pyramid-scheme", bg(glow(pyr, fill_op=.12) + nodes) + person("ponzi", 690, -30, 1000) + text("GLOBAL PYRAMID", "SCHEME", maxw=660))
# 04 Xi, face left, China right, text right
add("04-whos-buying", bg(glow(outline_path({"CHN"}, (560, 40, 640, 420), (70, 15, 140, 55))) + "") + label("CHINA", 860, 30) +
    person("xi", -40, 90, 700) + text("WHO'S BUYING", "EVERYTHING?", side="right", maxw=640))
# 05 Indonesia
add("05-indonesia-gamble", bg(glow(outline_path({"IDN"}, (40, 50, 1200, 320), minpts=30))) + label("INDONESIA", 140, 36) +
    person("prabowo", 660, 170, 600) + text("INDONESIA'S", "BIG GAMBLE", maxw=600))
# 06 South Korea: the 2023 proposal to allow up to 69-hour work weeks (verified, see PLAYBOOK)
add("06-69-hours", bg(glow(outline_path({"KOR"}, (420, 40, 300, 400), minpts=20))) + label("SOUTH KOREA", 440, 30, 34) +
    person("yoon", 760, 60, 700) + text("69 HOURS", "A WEEK?"))
# 07 GDP
la = (f'<img src="file://{S}/photo-dl/la.jpg" style="position:absolute;left:260px;top:30px;width:1120px;filter:grayscale(1) contrast(1.4) brightness(.95);'
      '-webkit-mask-image:radial-gradient(ellipse 62% 75% at 60% 60%,#000 45%,transparent 100%)">')
add("07-gdp-is-stupid", bg("") + la + overlay(glow(outline_path({"USA"}, (500, 40, 720, 290), US48), fill_op=.08)) + text("GDP IS", "STUPID"))
# 08 Putin
add("08-his-next-move", bg(glow(outline_path({"UKR"}, (50, 50, 780, 420)))) + label("UKRAINE", 140, 30) + person("putin", 700, 40, 860) + text("HIS", "NEXT MOVE"))
# 09 It's you
nuke = (f'<img src="file://{S}/photo-dl/nuke.jpg" style="position:absolute;left:380px;top:-40px;height:800px;transform:scaleX(-1);filter:grayscale(1) contrast(1.4) brightness(.85)">'
        '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#2a251f 0,#2a251f 40%,rgba(42,37,31,.6) 62%,rgba(42,37,31,.15) 82%,rgba(27,24,20,.35) 100%)"></div>')
tl = overlay(f'<g filter="url(#gl)"><rect x="0" y="600" width="1280" height="12" fill="{Y}"/></g><rect x="0" y="602" width="1280" height="8" fill="#FFE9A8"/>' +
             "".join(f'<circle cx="{x}" cy="606" r="15" fill="{Y}" stroke="#000" stroke-width="4"/>' for x in (760, 960)) +
             f'<circle cx="1160" cy="606" r="24" fill="{R}" stroke="#000" stroke-width="4"/>')
add("09-its-you", bg("") + nuke + tl + '<div class="lab" style="left:712px;top:538px;font-size:32px">1929</div><div class="lab" style="left:912px;top:538px;font-size:32px">2008</div>'
    '<div class="lab" style="left:1128px;top:520px;font-size:42px;background:#FF3B30">?</div>' + text("THIS TIME", "IT'S YOU"))
# 10 Iran: face left, outline right, text right
iran = glow(outline_path({"IRN"}, (640, 30, 560, 400)))
add("10-iran-last-card", bg(iran) + label("IRAN", 1090, 36) +
    person("khamenei", 20, 110, 640) + text("IRAN'S", "LAST CARD", side="right"))
# 11 US vs LatAm
latam = {"MEX", "GTM", "HND", "SLV", "NIC", "CRI", "PAN", "COL", "VEN", "ECU", "PER", "BOL", "BRA", "PRY", "URY", "ARG", "CHL", "GUY", "SUR"}
add("11-why", bg(glow(outline_path({"USA"}, (520, 40, 460, 250), US48), col="#22C55E", line="#B9F5CF") +
               glow(outline_path(latam, (880, 110, 370, 590), (-120, -60, -30, 33)), col="#9a9a9a", line="#e0e0e0", fill_op=.1)) +
    label("USA", 690, 120) + label("LATIN AMERICA", 1000, 330, 28) + text("SAME START.", "WHY?"))
# 12 Midterms: face left, map right, text right
add("12-didnt-see-it", bg(glow(USA_R)) + person("trump12", -60, 20, 760) + '<div style="position:absolute;left:0;bottom:0;width:520px;height:380px;background:radial-gradient(ellipse at 0% 100%,#15120f 0,#15120f 30%,rgba(21,18,15,0) 70%)"></div>' + text("HE DIDN'T", "SEE IT COMING", side="right", maxw=620))
# 13 Blue tsunami
add("13-blue-tsunami", bg(glow(USA_L, col=BLUE, line="#BFD0FF", fill_op=.25)) + person("trump", 700, 10, 760) +
    text("A BLUE", "TSUNAMI?", color_bar=BLUE, bar_text="#fff"))
# 14 AOC
add("14-what-can-they-do", bg(glow(USA_L)) + person("aoc2", 700, 40, 720) + text("WHAT CAN", "THEY DO?"))
# 15 Haiti
add("15-haiti-next", bg(glow(outline_path({"HTI"}, (60, 50, 620, 400), minpts=20))) + label("HAITI", 300, 30) + person("bukele5", 520, -40, 880) + text("HAITI", "NEXT?"))
# 16 Popular vote: face left
add("16-system-broken", bg(glow(USA_R)) + person("trump", -120, 30, 760, flip=True) + text("THE SYSTEM IS", "BROKEN?", side="right"))
# 17 New Zealand
nz = f'<img src="file://{S}/photo-dl/nz.jpg" style="position:absolute;left:0;top:0;width:1280px;filter:grayscale(1) contrast(1.3) brightness(.7)">'
add("17-why-here", bg("") + nz + overlay(glow(outline_path({"NZL"}, (780, 40, 420, 600), (165, -48, 179, -34), minpts=20), fill_op=.15)) + text("WHY THE RICH", "CHOSE HERE"))
# 18 Greenland
add("18-greenland", bg(glow(outline_path({"GRL"}, (150, 20, 700, 600), minpts=25))) + person("portrait", 640, -105, 980, raw=True) + text("IT'S NOT", "ABOUT ICE"))
print("built")
