import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
os.makedirs(S + "/out", exist_ok=True)
only = sys.argv[1:]
def want(n): return not only or any(n.startswith(o) for o in only)

def wheat(x, y, sc=1.0):
    g = f'<g transform="translate({x},{y}) scale({sc})">'
    g += f'<circle cx="0" cy="0" r="62" fill="{K}" stroke="{Y}" stroke-width="5"/>'
    g += f'<path d="M0,42 L0,-40" stroke="{Y}" stroke-width="6" stroke-linecap="round"/>'
    for i in range(4):
        yy = -30 + i * 16
        g += f'<ellipse cx="-11" cy="{yy}" rx="11" ry="6" transform="rotate(-35 -11 {yy})" fill="{Y}"/>'
        g += f'<ellipse cx="11" cy="{yy}" rx="11" ry="6" transform="rotate(35 11 {yy})" fill="{Y}"/>'
    g += f'<path d="M-44,44 L44,-44" stroke="{R}" stroke-width="10" stroke-linecap="round"/></g>'
    return g

# 01 GAME OVER
if want("01"):
    m, P = worldmap(-100, 33, 8.2, hl={"USA": Y}, cx=930)
    page("01-game-over", m + photo("trump", -120, 40, 760) +
         '<div class="t" style="right:50px;bottom:40px;font-size:150px"><span class="blk">GAME</span> <span class="bar">OVER</span></div>')

# 02 THIS ISN'T NORMAL (food)
if want("02"):
    gulf = (47, 27)
    tg = {"USA": (-90, 39), "FRA": (2.5, 47), "CHN": (105, 34)}
    hl = {k: Y for k in ["USA", "FRA", "DEU", "GBR", "ITA", "ESP", "CHN", "IND", "EGY", "NGA", "ETH", "KEN", "BRA", "PAK"]}
    m, P = worldmap(25, 28, 3.55, hl=hl, arcs=[(gulf, v) for v in tg.values()], arc_lift=0.15)
    icons = "".join(wheat(*P(*v)[:1], P(*v)[1] - 95, 0.8) if False else wheat(P(*v)[0], P(*v)[1] - 110, 0.8) for v in tg.values())
    page("02-isnt-normal-food", m + f'<svg width="1280" height="720" style="position:absolute;inset:0">{icons}</svg>' +
         '<div class="t glow" style="left:0;right:0;text-align:center;bottom:36px;font-size:150px">THIS ISN\'T <span class="y">NORMAL</span></div>')

# 03 GLOBAL PYRAMID SCHEME
if want("03"):
    nodes = [(-122, 47), (-40, 72), (-20, 66), (13, 52), (30, 55), (37, 56), (90, 60), (150, 59), (-75, 5),
             (-58, -34), (-46, -23), (18, -33), (77, 13), (100, 14), (151, -33), (-99, 19)]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (8, 9), (9, 10), (10, 11), (12, 13), (13, 14),
             (15, 8), (3, 12), (5, 12), (0, 15), (10, 3), (11, 12), (7, 13)]
    m, P = worldmap(10, 22, 3.6, arcs=[(nodes[a], nodes[b]) for a, b in links], arc_lift=0.2)
    dots = "".join(f'<circle cx="{P(*n)[0]:.0f}" cy="{P(*n)[1]:.0f}" r="20" fill="{Y}" opacity=".45" filter="url(#glow2)"/><circle cx="{P(*n)[0]:.0f}" cy="{P(*n)[1]:.0f}" r="9" fill="{Y}"/>' for n in nodes)
    page("03-pyramid-scheme", m + f'<svg width="1280" height="720" style="position:absolute;inset:0">{DEFS}{dots}</svg>' +
         '<div class="t" style="left:0;right:0;text-align:center;top:205px;font-size:128px"><span class="blk">GLOBAL PYRAMID</span><br><span class="bar" style="margin-top:12px">SCHEME</span></div>')

# 04 WHO'S BUYING EVERYTHING
if want("04"):
    us, cn = (-78, 39), (114, 32)
    tgts = ["NGA", "ETH", "KEN", "AGO", "BRA", "ARG", "PER", "SAU", "IND", "IDN", "ZMB", "GBR", "DEU", "EGY", "PAK"]
    arcs = [(us, centroid(t)) for t in tgts[:8]] + [(cn, centroid(t)) for t in tgts[5:]]
    m, P = worldmap(15, 22, 3.6, hl={"USA": Y, "CHN": Y, **{t: G for t in tgts}}, arcs=arcs, arc_lift=0.28)
    page("04-whos-buying", m +
         '<div class="t glow" style="left:0;right:0;text-align:center;bottom:34px;font-size:118px">WHO\'S BUYING <span class="y">EVERYTHING?</span></div>')

# 05 INDONESIA'S DOWNFALL
if want("05"):
    flag = '''<svg width="1280" height="720" style="position:absolute;inset:0"><defs>
<linearGradient id="fs" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset=".5" stop-color="#000" stop-opacity=".35"/><stop offset=".75" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient></defs>
<rect width="1280" height="720" fill="#0B0B0C"/>
<path d="M0,250 C320,200 640,320 1280,230 L1280,430 C640,520 320,400 0,450Z" fill="#B3121B"/>
<path d="M0,450 C320,400 640,520 1280,430 L1280,640 C640,720 320,600 0,650Z" fill="#D9D9D9"/>
<rect width="1280" height="720" fill="url(#fs)"/><rect y="0" width="1280" height="720" fill="#000" opacity=".25"/></svg>'''
    page("05-indonesia-gamble", flag + photo("prabowo", 300, 175, 640) +
         '<div class="t glow" style="left:0;right:0;text-align:center;top:34px;font-size:118px">INDONESIA\'S <span class="bar">BIG GAMBLE</span></div>')

# 06 THE PRICE OF STUDYING
if want("06"):
    m, P = worldmap(122, 34, 13, hl={"KOR": Y, "CHN": "#8a6a00"}, cx=900)
    page("06-price-of-studying", m +
         '<div class="t" style="left:60px;top:150px;font-size:150px">THE PRICE<br>OF <span class="bar">STUDYING</span></div>' )

# 07 GDP IS STUPID
if want("07"):
    page("07-gdp-is-stupid",
         f'<img src="file://{S}/photo-dl/la.jpg" style="position:absolute;left:-40px;top:-60px;width:1360px;filter:contrast(1.3) saturate(1.25) brightness(.95) sepia(.12)">'
         '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.75) 0,rgba(0,0,0,.1) 45%,rgba(0,0,0,.35) 100%)"></div>'
         '<div class="t" style="left:0;right:0;text-align:center;top:40px;font-size:150px">GDP IS STUPID</div>'
         f'<svg width="1280" height="720" style="position:absolute;inset:0"><path d="M560,205 C700,190 860,192 1010,200" stroke="{Y}" stroke-width="14" stroke-linecap="round" fill="none"/><path d="M590,222 C720,212 850,212 985,218" stroke="{Y}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".8"/></svg>')

# 08 PUTIN SILENT STARE
if want("08"):
    f = country("UKR"); k = math.cos(math.radians(49))
    rings = [p[0] for p in (f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]])]
    pts = [(c[0] * k, -c[1]) for r_ in rings for c in r_]
    mnx, mxx = min(p[0] for p in pts), max(p[0] for p in pts); mny, mxy = min(p[1] for p in pts), max(p[1] for p in pts)
    sc = 1080 / (mxx - mnx)
    d = "".join("M" + "L".join(f"{100 + (c[0] * k - mnx) * sc:.0f},{40 + (-c[1] - mny) * sc:.0f}" for c in r_) + "Z" for r_ in rings)
    bg = f'''<svg width="1280" height="720" style="position:absolute;inset:0">{DEFS}<radialGradient id="bgp" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#2a2620"/><stop offset="1" stop-color="#060606"/></radialGradient>
<rect width="1280" height="720" fill="url(#bgp)"/><g filter="url(#glow)"><path d="{d}" fill="none" stroke="{Y}" stroke-width="14"/></g>
<path d="{d}" fill="none" stroke="#FFE38A" stroke-width="4" filter="url(#rough)"/></svg>'''
    page("08-putin-stare", bg + photo("putin", 330, 70, 900))

# 09 YOU timeline
if want("09"):
    strips = ""
    for i, n in enumerate(["lincoln", "jobs", "trump", "musk"]):
        strips += (f'<div style="position:absolute;left:{20 + i * 172}px;top:0;width:168px;height:560px;overflow:hidden;border-right:3px solid #000">'
                   f'<img src="file://{S}/cut/{n}.png" style="position:absolute;left:50%;top:20px;height:640px;transform:translateX(-50%);filter:grayscale(1) sepia(.45) contrast(1.25) brightness(1.05)"></div>')
    nuke = (f'<img src="file://{S}/photo-dl/nuke.jpg" style="position:absolute;left:420px;top:-40px;height:800px;transform:scaleX(-1);filter:grayscale(1) sepia(.55) contrast(1.35) brightness(.62);'
            '-webkit-mask-image:linear-gradient(270deg,transparent 0,#000 40%)">')
    tl = f'''<svg width="1280" height="720" style="position:absolute;inset:0">{DEFS}
<rect x="0" y="622" width="960" height="12" fill="{Y}"/><rect x="0" y="622" width="960" height="12" fill="{Y}" filter="url(#glow2)"/>
<circle cx="190" cy="628" r="18" fill="{Y}" stroke="#000" stroke-width="4"/><circle cx="530" cy="628" r="18" fill="{Y}" stroke="#000" stroke-width="4"/>
<path d="M840,300 C850,400 880,460 905,520" stroke="{Y}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M885,515 L912,545 L922,505Z" fill="{Y}"/>
<g fill="#e8e3d6" transform="translate(905,548) scale(.95)"><circle cx="10" cy="7" r="7"/><rect x="2" y="15" width="16" height="30" rx="5"/><rect x="3" y="43" width="6" height="32" rx="3"/><rect x="11" y="43" width="6" height="32" rx="3"/></g></svg>'''
    page("09-you-timeline", '<div style="position:absolute;inset:0;background:#0a0907"></div>' + nuke + strips +
         '<div style="position:absolute;left:0;top:380px;width:760px;height:200px;background:linear-gradient(180deg,transparent,#0a0907)"></div>' + tl +
         f'<div class="t" style="left:745px;top:60px;font-size:230px;color:{Y}">YOU</div>'
         f'<div class="lab" style="left:100px;top:548px;background:{Y};color:{K};font-size:40px">CIVIL WAR</div>'
         f'<div class="lab" style="left:478px;top:548px;background:{Y};color:{K};font-size:40px">WW2</div>', brand=True)

# 10 IRAN pipelines
if want("10"):
    routes = [((44.4, 35.5), (35.8, 36.9), G), ((49.7, 25.9), (38.1, 24.1), Y), ((53.7, 23.8), (56.33, 25.12), "#FFFFFF")]
    m, P = worldmap(48, 29, 30, dark={"IRN": "#0e0e0e"}, outline={"IRN": "#ffffff"}, land="#5b5b5b", border="#8a8a8a")
    rl = ""
    for a, b, c in routes:
        (x1, y1), (x2, y2) = P(*a), P(*b)
        rl += f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{c}" stroke-width="9" stroke-linecap="round" marker-end="url(#ah)"/>'
    hx, hy = P(56.4, 26.6)
    rl += f'<g stroke="{R}" stroke-width="22" stroke-linecap="round"><path d="M{hx-38},{hy-38} L{hx+38},{hy+38}"/><path d="M{hx+38},{hy-38} L{hx-38},{hy+38}"/></g>'
    ix, iy = P(*centroid("IRN"))
    page("10-iran", m + f'<svg width="1280" height="720" style="position:absolute;inset:0">{DEFS}{rl}</svg>' +
         f'<div class="t" style="left:{ix-120:.0f}px;top:{iy-170:.0f}px;font-size:110px"><span class="bar">IRAN</span></div>')

# 11 WHY? US vs Latin America
if want("11"):
    latam = ["MEX", "GTM", "HND", "SLV", "NIC", "CRI", "PAN", "COL", "VEN", "ECU", "PER", "BOL", "BRA", "PRY", "URY", "ARG", "CHL", "GUY", "SUR", "CUB", "DOM", "HTI"]
    left, _ = worldmap(-98, 40, 9.5, hl={"USA": G}, cx=320)
    right, _ = worldmap(-70, -8, 4.6, outline={k: "#ffffff" for k in latam}, dark={k: "#6b4a2b" for k in latam}, cx=320)
    page("11-why-us-latam",
         f'<div style="position:absolute;left:0;top:0;width:640px;height:720px;overflow:hidden">{left}</div>'
         f'<div style="position:absolute;left:640px;top:0;width:640px;height:720px;overflow:hidden">{right}</div>'
         f'<div style="position:absolute;left:634px;top:0;width:12px;height:720px;background:{Y};box-shadow:0 0 30px {Y}"></div>'
         '<div class="t" style="left:0;right:0;text-align:center;bottom:70px;font-size:150px"><span class="bar">WHY?</span></div>')

US = (-112, 38, 8.6)
# 12 MIDTERMS EXPLAINED
if want("12"):
    m, P = worldmap(-96, 38, 8.8, states={k: "#2b2b2b" for k in [f["properties"]["postal"] for f in STATES]}, state_stroke=Y, cx=930)
    page("12-midterms", '<div style="position:absolute;inset:0;background:#0b0b0c"></div>' + m +
         f'<div style="position:absolute;left:0;top:0;width:470px;height:720px;background:{Y}"></div>' + photo("trump", -70, 0, 640, rim=False) +
         '<div class="t" style="left:40px;bottom:36px;font-size:104px;line-height:1.02"><span class="blk">MIDTERMS</span><br><span class="bar">EXPLAINED</span></div>')

# 13 A BLUE TSUNAMI?
if want("13"):
    m, P = worldmap(-96, 38, 8.8, states={s["properties"]["postal"]: BLUE for s in STATES}, cx=930)
    page("13-blue-tsunami", m + f'<div style="position:absolute;left:0;top:0;width:470px;height:720px;background:{Y}"></div>' +
         photo("trump", -70, 0, 640, rim=False) +
         f'<div class="t" style="left:40px;bottom:36px;font-size:104px;line-height:1.02">A <span class="blk" style="background:{BLUE}">BLUE</span><br><span class="blk">TSUNAMI?</span></div>')

# 14 WHAT CAN THEY DO? (AOC)
if want("14"):
    card = f'''<div style="position:absolute;left:760px;top:110px;width:440px;height:460px;background:#fff;transform:rotate(3deg);box-shadow:0 30px 60px rgba(0,0,0,.7);padding:40px 46px;box-sizing:border-box;font-family:Anton;color:{K}">
<div style="font-size:64px;margin-bottom:24px">TO DO</div>
{''.join(f'<div style="font-size:52px;margin:18px 0;display:flex;align-items:center;gap:22px"><span style="width:46px;height:46px;border:6px solid {K};display:inline-block"></span>{w}</div>' for w in ["BLOCK", "INVESTIGATE", "IMPEACH"])}
<div style="position:absolute;right:-18px;top:-18px;width:70px;height:70px;background:{Y};border-radius:50%"></div></div>'''
    m, P = worldmap(-98, 39, 8, states={}, cx=1000, land="#303030")
    page("14-what-can-they-do", m + card + photo("aoc", -40, 40, 820) +
         '<div class="t" style="left:50px;top:420px;font-size:120px;line-height:1.02">WHAT CAN<br><span class="bar">THEY DO?</span></div>')

# 15 HAITI NEXT? (Bukele)
if want("15"):
    sv, ht = centroid("SLV"), (-72.6, 19.0)
    m, P = worldmap(-80, 15.5, 30, hl={"SLV": Y, "HTI": G}, arcs=[(sv, ht)], arc_lift=0.35, land="#4a4a4a", cx=760)
    hx, hy = P(*ht)
    page("15-haiti-next", m + photo("bukele", -40, 30, 1450) +
         f'<div class="lab" style="left:{hx-40:.0f}px;top:{hy-110:.0f}px;font-size:56px">HAITI</div>'
         '<div class="t" style="left:600px;top:470px;font-size:130px"><span class="bar">HAITI NEXT?</span></div>')

# 16 TIME FOR THE POPULAR VOTE?
if want("16"):
    npv = ["CA", "CO", "CT", "DE", "HI", "IL", "ME", "MD", "MA", "MN", "NJ", "NM", "NY", "OR", "RI", "VT", "WA", "DC"]
    swing = ["AZ", "GA", "MI", "NV", "NC", "PA", "WI"]
    st = {**{s: G for s in npv}, **{s: Y for s in swing}}
    m, P = worldmap(-96, 38, 8.8, states=st, cx=930)
    page("16-popular-vote", m + photo("trump", -70, 0, 640) +
         '<div class="t" style="left:40px;bottom:36px;font-size:96px;line-height:1.02">TIME FOR THE<br><span class="bar">POPULAR VOTE?</span></div>')

# 17 WHY NOW? (New Zealand)
if want("17"):
    page("17-why-now",
         f'<img src="file://{S}/photo-dl/nz.jpg" style="position:absolute;left:0;top:-80px;width:1280px;filter:contrast(1.12) saturate(1.05) brightness(1.02)">'
         '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),rgba(0,0,0,0) 50%,rgba(0,0,0,.4))"></div>'
         '<div class="t" style="left:0;right:0;text-align:center;top:120px;font-size:190px"><span class="blk" style="color:#F5B700;padding:14px 60px 4px">WHY NOW?</span></div>')

# 18 GREENLAND (brighter colour version)
if want("18"):
    f = country("GRL"); k = math.cos(math.radians(72))
    rings = [p[0] for p in f["geometry"]["coordinates"] if len(p[0]) > 25]
    pts = [(c[0] * k, -c[1]) for r_ in rings for c in r_]
    mnx, mxx = min(p[0] for p in pts), max(p[0] for p in pts); mny, mxy = min(p[1] for p in pts), max(p[1] for p in pts)
    sc = min(680 / (mxx - mnx), 600 / (mxy - mny))
    d = "".join("M" + "L".join(f"{150 + (c[0] * k - mnx) * sc:.0f},{20 + (-c[1] - mny) * sc:.0f}" for c in r_) + "Z" for r_ in rings)
    bg = f'''<svg width="1280" height="720" style="position:absolute;inset:0">{DEFS}<radialGradient id="bgg" cx="35%" cy="40%" r="75%"><stop offset="0" stop-color="#1f2a33"/><stop offset="1" stop-color="#05070a"/></radialGradient>
<rect width="1280" height="720" fill="url(#bgg)"/><path d="{d}" fill="{Y}" fill-opacity=".08"/><g filter="url(#glow)"><path d="{d}" fill="none" stroke="{Y}" stroke-width="14"/></g>
<path d="{d}" fill="none" stroke="#FFE38A" stroke-width="4" filter="url(#rough)"/></svg>'''
    page("18-greenland", bg + photo("trump", 640, -40, 860) +
         '<div class="t" style="left:58px;bottom:52px;font-size:122px">IT\'S NOT<br><span class="bar" style="margin-top:10px">ABOUT ICE</span></div>')
print("built")
