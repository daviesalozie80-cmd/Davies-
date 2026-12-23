import os, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps
W, H = 1280, 720
Y = (245, 183, 0); BGc = (28, 26, 22); INK = (10, 10, 10)
L1, L2 = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('IF AMERICA', 'COLLAPSES?')
OUT = sys.argv[3] if len(sys.argv) > 3 else 'thumb.png'
gj = json.load(open(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'ne/' + 'ne_50m_admin_0_countries.geojson'))
# ---- background + faint world map ----
bg = Image.new('RGB', (W, H), BGc); d = ImageDraw.Draw(bg)
def wproj(lon, lat): return (lon + 170) / 340 * W * 1.05 - 20, (80 - lat) / 140 * H * 1.0 + 10
for ft in gj['features']:
    g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys: d.polygon([wproj(x, y) for x, y in poly[0]], fill=(38, 35, 29))
# ---- photo on the right (1933, LOC, no known restrictions) ----
ph = Image.open(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/' + '06-06_crowd-at-closed-bank-gates-nyc_NYWT-LOC-cph-3c30861.jpg').convert('L')
ph = ph.crop((850, 450, 3677, 2913))
ph = ImageOps.autocontrast(ph, cutoff=1); ph = ImageEnhance.Contrast(ph).enhance(1.25)
pw = 820; ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS)
ph = ph.crop((0, 0, pw, H)).convert('RGB')
ph = Image.fromarray((np.asarray(ph) * np.array([1.0, .97, .9])).astype(np.uint8))
m = np.ones((H, pw), np.float32)
m *= np.clip(np.linspace(-0.25, 1.4, pw), 0, 1)[None, :] ** 1.2   # fade into the background on the left
m = Image.fromarray((m * 255).astype(np.uint8))
bg.paste(ph, (W - pw, 0), m)
# ---- USA neon outline ----
usa = [f for f in gj['features'] if f['properties'].get('ADM0_A3') == 'USA'][0]['geometry']['coordinates']
rings = [p[0] for p in usa if -126 < np.mean([c[0] for c in p[0]]) < -66 and 24 < np.mean([c[1] for c in p[0]]) < 50]
rings = [r for r in rings if len(r) > 25]
k = 9.0; c = math.cos(math.radians(38))
def up(lon, lat): return 120 + (lon + 125) * k * c, 105 + (49.5 - lat) * k * 1.0
pts = [[up(x, y) for x, y in r] for r in rings]
lk = json.load(open(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'ne/' + 'ne_50m_lakes.geojson'))
GL = ('Lake Superior', 'Lake Michigan', 'Lake Huron', 'Lake Erie', 'Lake Ontario')
for f in lk['features']:
    if f['properties'].get('name') in GL:
        g = f['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in ps: pts.append([up(x, y) for x, y in p[0]])
NL = len(pts)
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
for i, p in enumerate(pts): dl.polygon(p, fill=Y + (55,) if i < len(rings) else BGc + (255,))
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
for p in pts: dg.line(p + [p[0]], fill=Y + (255,), width=16, joint='curve')
glow = glow.filter(ImageFilter.GaussianBlur(16))
mid = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dm = ImageDraw.Draw(mid)
for p in pts: dm.line(p + [p[0]], fill=Y + (255,), width=7, joint='curve')
mid = mid.filter(ImageFilter.GaussianBlur(3))
core = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
for p in pts: dc.line(p + [p[0]], fill=(255, 230, 140, 255), width=3, joint='curve')
img = bg.convert('RGBA')
for L in (lay, glow, glow, mid, core): img = Image.alpha_composite(img, L)
# ---- small USA tag ----
d = ImageDraw.Draw(img)
fo = ImageFont.truetype(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'fonts/Oswald-Bold.ttf', 26)
d.rectangle((548, 66, 612, 102), fill=Y); d.text((580, 84), 'USA', font=fo, fill=INK, anchor='mm')
# ---- binoculars logo ----
def binoculars(d, x, y, s):
    for cx in (x + s * .3, x + s * .75):
        d.ellipse((cx - s * .22, y + s * .38, cx + s * .22, y + s * .82), outline=Y, width=max(3, int(s * .1)))
        d.rounded_rectangle((cx - s * .2, y + s * .05, cx + s * .2, y + s * .5), int(s * .08), fill=Y)
    d.rectangle((x + s * .42, y + s * .2, x + s * .63, y + s * .45), fill=Y)
binoculars(d, 34, 26, 64)
# ---- text: white line + black-on-yellow block (Anton) ----
fa = ImageFont.truetype(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'fonts/Anton.ttf', 124)
tx, ty1, ty2 = 44, 445, 585
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
ds.text((tx + 4, ty1 + 6), L1, font=fa, fill=(0, 0, 0, 230), anchor='lm'); sh = sh.filter(ImageFilter.GaussianBlur(8))
img = Image.alpha_composite(img, sh); d = ImageDraw.Draw(img)
d.text((tx, ty1), L1, font=fa, fill=(250, 250, 248), anchor='lm')
bb = d.textbbox((tx + 14, ty2), L2, font=fa, anchor='lm')
d.rectangle((tx, bb[1] - 12, bb[2] + 16, bb[3] + 14), fill=Y)
d.text((tx + 14, ty2), L2, font=fa, fill=INK, anchor='lm')
img = img.convert('RGB')
# light vignette
a = np.asarray(img).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
img = Image.fromarray(np.clip(a * (1 - .35 * r[..., None] ** 2), 0, 255).astype(np.uint8))
img.save(OUT); img.resize((320, 180), Image.LANCZOS).save(OUT.replace('.png', '_small.png'))
print('saved', OUT)
