#!/usr/bin/env python3
"""Style-upgrade sample for video 2. usage: sample.py out.mp4 [--preview t1,t2]"""
import sys, os, math, json, subprocess, functools, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import (W, H, FPS, A, BG, GOLD, HL, RED, WHITE, GREY, font, clamp, ease, eout, ramp, text_layer, put, txt,
                    vignette, grade, Video, still, kenburns, card_src)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GOLD = (245, 183, 0)      # The Long Lens brand yellow
HL = (255, 206, 46)
INK = (10, 10, 10)        # brand black
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
MONOR = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
NAVY = (13, 12, 10)
LINE = (78, 70, 52)
PANEL = (24, 22, 18)
PANEL2 = (19, 18, 15)
@functools.lru_cache(None)
def mfont(p, s): return ImageFont.truetype(p, s)
def mtxt(f, s, x, y, size, col=GOLD, op=1.0, anchor='lm', path=MONO):
    if op <= 0: return
    d = ImageDraw.Draw(f, 'RGBA'); d.text((x, y), s, font=mfont(path, size), fill=col + (int(255 * op),), anchor=anchor)
def r(t, a, b): return eout(ramp(t, a, b))

# ---------------- camera over one continuous canvas ----------------
CAM = [  # t, cx, cy, zoom
    (4.4, 960, 560, 0.92), (6.9, 960, 540, 1.0), (7.5, 600, 560, 1.5),
    (8.7, 3000, 430, 1.0), (12.0, 3000, 450, 1.04),
    (12.9, 3000, 1250, 1.18), (16.6, 3000, 1250, 1.24),
    (17.6, 4900, 960, 1.0), (20.6, 4900, 960, 1.06),
    (21.4, 4900, 1890, 1.0), (24.6, 4900, 1890, 1.04),
    (25.6, 6600, 960, .8), (32.6, 12150, 960, .8), (33.5, 9400, 960, .34), (34.8, 9400, 960, .33)]
def cam(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            p = (t - t0) / (t1 - t0)
            # long timeline track: linear in the middle; everything else: smooth glide
            p = p if (t0 == 25.6) else ease(p)
            if t0 == 25.6: p = ease(p) * .25 + p * .75
            return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, math.exp(math.log(z0) + (math.log(z1) - math.log(z0)) * p)
    return CAM[-1][1:]
def w2s(c, x, y): cx, cy, z = c; return (x - cx) * z + W / 2, (y - cy) * z + H / 2

@functools.lru_cache(None)
def blueprint():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * .45) / H) ** 2)
    arr = np.array(NAVY, np.float32) + np.clip(1 - rr * 1.5, 0, 1)[..., None] * np.array([16, 14, 9], np.float32)
    return arr
def canvas_bg(c):
    """dark blueprint grid that moves with the camera"""
    arr = blueprint().copy()
    cx, cy, z = c
    for step, add in ((120, 6), (600, 11)):
        s = step * z
        if s < 14: continue
        ox = (W / 2 - cx * z) % s; oy = (H / 2 - cy * z) % s
        xs = np.arange(ox, W, s).astype(int); ys = np.arange(oy, H, s).astype(int)
        arr[:, xs] += add; arr[ys, :] += add
    return Image.fromarray(np.clip(arr * vignette(.5), 0, 255).astype(np.uint8))

# ---------------- reusable pieces ----------------
@functools.lru_cache(None)
def soft_shadow(w, h):
    s = Image.new('RGBA', (w + 160, h + 160), (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((80, 95, w + 80, h + 95), fill=(0, 0, 0, 190))
    return s.filter(ImageFilter.GaussianBlur(30))
def place_img(f, img, c, x, y, ww, op=1.0, pop=1.0):
    """paste img centred at world x,y with world width ww"""
    if op <= 0: return None
    z = c[2] * ww / img.width * (0.92 + 0.08 * pop)
    w, h = max(2, int(img.width * z)), max(2, int(img.height * z))
    sx, sy = w2s(c, x, y)
    if sx + w / 2 < -50 or sx - w / 2 > W + 50 or sy + h / 2 < -50 or sy - h / 2 > H + 50: return None
    sh = soft_shadow(200, 120).resize((int(w * 1.6), int(h * 1.6 + 60)))
    put(f, sh, sx, sy + 12 * z, op * .9)
    im = img.resize((w, h), Image.BILINEAR)
    m = Image.new('L', (w, h), int(255 * op))
    f.paste(im, (int(sx - w / 2), int(sy - h / 2)), m)
    return (sx - w / 2, sy - h / 2, w, h)
def brackets(f, box, op=1.0, col=GOLD, L=26):
    if not box or op <= 0: return
    x, y, w, h = box; d = ImageDraw.Draw(f, 'RGBA'); a = col + (int(255 * op),); g = 10
    for (px, py, dx, dy) in ((x - g, y - g, 1, 1), (x + w + g, y - g, -1, 1), (x - g, y + h + g, 1, -1), (x + w + g, y + h + g, -1, -1)):
        d.line((px, py, px + dx * L, py), fill=a, width=3); d.line((px, py, px, py + dy * L), fill=a, width=3)
def pill(f, s, x, y, size=24, col=WHITE, bg=PANEL, op=1.0, accent=GOLD, anchor='l'):
    if op <= 0: return
    fo = mfont(MONO, size); tw = fo.getlength(s); h = size * 1.7
    x0 = x if anchor == 'l' else x - tw / 2 - 18
    d = ImageDraw.Draw(f, 'RGBA')
    d.rectangle((x0, y - h / 2, x0 + tw + 36, y + h / 2), fill=bg + (int(235 * op),), outline=LINE + (int(255 * op),))
    d.rectangle((x0, y - h / 2, x0 + 5, y + h / 2), fill=accent + (int(255 * op),))
    d.text((x0 + 20, y), s, font=fo, fill=col + (int(255 * op),), anchor='lm')
def yblock(f, s, x, y, size=40, op=1.0, anchor='c', fname='InterDisplay-Black.otf'):
    if op <= 0: return
    fo = font(fname, size); tw = fo.getlength(s); h = size * 1.45
    x0 = x - tw / 2 - size * .45 if anchor == 'c' else x
    d = ImageDraw.Draw(f, 'RGBA')
    d.rectangle((x0, y - h / 2, x0 + tw + size * .9, y + h / 2), fill=GOLD + (int(255 * op),))
    d.text((x0 + size * .45, y + size * .04), s, font=fo, fill=INK + (int(255 * op),), anchor='lm')
def source_tag(f, s, op=1.0): mtxt(f, s, 60, 1030, 20, GREY, op, path=MONOR)
def credit(f, s, op=1.0): mtxt(f, s, W - 50, 48, 20, GREY, op, 'rm', MONOR)
def magnifier(f, cx, cy, rad=120, k=1.9, op=1.0):
    if op <= 0: return
    rs = int(rad / k)
    box = (int(cx - rs), int(cy - rs), int(cx + rs), int(cy + rs))
    zoom = f.crop(box).resize((2 * rad, 2 * rad), Image.BICUBIC)
    m = Image.new('L', (2 * rad, 2 * rad), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * rad - 1, 2 * rad - 1), fill=int(255 * op))
    sh = Image.new('RGBA', (2 * rad + 80, 2 * rad + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((40, 52, 2 * rad + 40, 2 * rad + 52), fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    put(f, sh, cx, cy, op)
    f.paste(zoom, (int(cx - rad), int(cy - rad)), m)
    d = ImageDraw.Draw(f, 'RGBA')
    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=GOLD + (int(255 * op),), width=7)
    a = math.radians(45); hx, hy = cx + rad * math.cos(a), cy + rad * math.sin(a)
    d.line((hx + 4, hy + 4, hx + 95, hy + 95), fill=(30, 30, 34, int(255 * op)), width=22)
    d.line((hx + 4, hy + 4, hx + 95, hy + 95), fill=GOLD + (int(255 * op),), width=6)
def highlight(img, rects_p):
    """multiply-yellow highlighter on an RGB image. rects_p: [(rect, progress)]"""
    hl = Image.new('RGB', img.size, (255, 255, 255)); d = ImageDraw.Draw(hl)
    for (x0, y0, x1, y1), p in rects_p:
        if p > 0: d.rectangle((x0, y0, x0 + (x1 - x0) * p, y1), fill=HL)
    return Image.fromarray((np.asarray(img).astype(np.uint16) * np.asarray(hl) // 255).astype(np.uint8))
def grain(f, amt=7):
    a = np.asarray(f).astype(np.int16) + np.random.normal(0, amt, (H // 2, W // 2, 1)).astype(np.int16).repeat(2, 0).repeat(2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def cine(img, dark=.15):
    """teal shadows / warm highlights + soft black edges (cinematic look)"""
    a = np.asarray(img).astype(np.float32) / 255
    l = (a[..., :1] * .3 + a[..., 1:2] * .59 + a[..., 2:3] * .11)
    a = l + (a - l) * .8
    a = a + (1 - l) * np.array([.0, -.005, -.02]) + l * np.array([.05, .03, -.045])
    a = np.clip(a, 0, 1) ** 1.12 * (1 - dark)
    return Image.fromarray(np.clip(a * 255 * vignette(.75), 0, 255).astype(np.uint8))

# ---------------- the gold thread ----------------
THREAD = [  # world point, time the head reaches it
    ((560, 560), 7.45), ((1500, 300), 7.9), ((2350, 430), 8.6),
    ((3000, 680), 12.15), ((3000, 1060), 12.8),
    ((3700, 1250), 16.75), ((4300, 960), 17.5),
    ((4300, 1300), 20.75), ((4430, 1720), 21.3),
    ((5600, 2080), 24.75), ((6300, 960), 25.5), ((12150, 960), 32.6)]
def thread(f, c, t):
    pts = [];
    for (p0, t0), (p1, t1) in zip(THREAD, THREAD[1:]):
        if t <= t0: break
        q = clamp((t - t0) / (t1 - t0))
        if not pts: pts.append(w2s(c, *p0))
        pts.append(w2s(c, p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q))
    if len(pts) < 2: return
    d = ImageDraw.Draw(f, 'RGBA')
    d.line(pts, fill=GOLD + (60,), width=11, joint='curve')
    d.line(pts, fill=GOLD + (255,), width=4, joint='curve')
    hx, hy = pts[-1]
    d.ellipse((hx - 9, hy - 9, hx + 9, hy + 9), fill=HL + (255,)); d.ellipse((hx - 20, hy - 20, hx + 20, hy + 20), outline=HL + (90,), width=3)

# ---------------- canvas elements ----------------
def route_map(f, c, t):
    a = 1 - ramp(t, 8.2, 8.8)
    if a <= 0: return
    d = ImageDraw.Draw(f, 'RGBA')
    hx, hy = w2s(c, 960, 360); z = c[2]
    yblock(f, 'PART ONE  ·  THE ROUTE', hx, hy, int(34 * z), r(t, 4.5, 5.0) * a)
    xs = [560, 960, 1360]; names = ['THE RUN', 'THE RESCUE', 'THE CONTAGION']
    p = ease(ramp(t, 4.7, 6.0))
    x0, y0 = w2s(c, 420, 560); x1, _ = w2s(c, 1500, 560)
    d.line((x0, y0, x0 + (x1 - x0) * p, y0), fill=LINE + (int(255 * a),), width=max(2, int(4 * z)))
    for i, (x, nm) in enumerate(zip(xs, names)):
        on = ramp(p, (x - 420) / 1080 - .02, (x - 420) / 1080 + .05)
        sx, sy = w2s(c, x, 560); R = 38 * z * (.6 + .4 * eout(on))
        act = i == 0 and t > 6.4
        dim = .35 if (i > 0 and t > 6.4) else 1
        if act:
            pr = R + 14 * z + 18 * z * ((t - 6.4) % 1.0)
            d.ellipse((sx - pr, sy - pr, sx + pr, sy + pr), outline=HL + (int(160 * a * (1 - (t - 6.4) % 1.0)),), width=3)
        d.ellipse((sx - R, sy - R, sx + R, sy + R), fill=(GOLD if act else PANEL) + (int(255 * a * on),),
                  outline=(GOLD + (int(255 * a * on * dim),)), width=max(2, int(4 * z)))
        mtxt(f, str(i + 1), sx, sy, int(34 * z), (INK if act else GOLD), a * on * dim, 'mm')
        txt(f, nm, sx, sy + 92 * z, int(44 * z), 'InterDisplay-Black.otf', WHITE, a * on * dim)

FLAP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$'
ROWS = [('DATE', '9 MARCH 2023', 8.9), ('BANK', 'SILICON VALLEY BANK', 9.45), ('DEPOSITS LOST', 'OVER $40 BILLION', 10.0), ('TIME TAKEN', 'ONE DAY', 10.6)]
def flipboard(t):
    cw, chh, n = 46, 66, 19
    bw, bh = 290 + n * (cw + 6) + 40, 120 + len(ROWS) * (chh + 22)
    B = Image.new('RGB', (bw, bh), PANEL); d = ImageDraw.Draw(B)
    d.rectangle((0, 0, bw - 1, bh - 1), outline=LINE, width=2)
    d.text((30, 50), 'DEPARTURES FROM THE BANK', font=mfont(MONO, 26), fill=GOLD, anchor='lm')
    d.text((bw - 30, 50), 'SOURCE: FEDERAL RESERVE', font=mfont(MONOR, 18), fill=GREY, anchor='rm')
    fo = mfont(MONO, 44)
    for k, (lab, val, t0) in enumerate(ROWS):
        y = 100 + k * (chh + 22)
        d.text((30, y + chh / 2), lab, font=mfont(MONOR, 22), fill=GREY, anchor='lm')
        for i in range(n):
            x = 290 + i * (cw + 6)
            ch = val[i] if i < len(val) else ' '
            settle = t0 + .3 + i * .045
            if t < t0 - .1 + i * .02: show = ' '
            elif t < settle:
                hsh = int(hashlib.md5(f'{k}{i}{int(t * 15)}'.encode()).hexdigest()[:4], 16)
                show = FLAP[hsh % len(FLAP)] if ch != ' ' or t < settle - .15 else ' '
            else: show = ch
            d.rounded_rectangle((x, y, x + cw, y + chh), 5, fill=(8, 8, 7))
            col = HL if (k == 2 and t >= settle) else WHITE
            if show != ' ': d.text((x + cw / 2, y + chh / 2 + 2), show, font=fo, fill=col, anchor='mm')
            d.line((x, y + chh / 2, x + cw, y + chh / 2), fill=(0, 0, 0), width=2)
    return B

P18 = '01-08x_fed-report-p18_40B-outflow-018.png'; P18BOX = (200, 820, 1520, 1150); P18HL = (44, 24, 1100, 66)
P35 = '01-08x_fed-report-p35_94pct-uninsured-035.png'; P35BOX = (220, 290, 1450, 420); P35HL = (100, 84, 952, 122)
HQ = '00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg'

@functools.lru_cache(None)
def hq_frame(k):
    im = still(HQ).crop((0, 120, 2000, 1453))
    s = 1.0 + .06 * k / 20
    w, h = im.size; cw, ch = int(w / s), int(h / s)
    im = im.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)).resize((1000, 666), Image.BILINEAR)
    im = cine(im.resize((1920, 1279)), .05).resize((1000, 666)) if False else im
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 999, 665), 26, fill=255)
    out = Image.new('RGB', im.size, NAVY); out.paste(im, (0, 0), m); return out

def stamp_box(t):
    B = Image.new('RGB', (760, 420), PANEL); d = ImageDraw.Draw(B)
    d.rectangle((0, 0, 759, 419), outline=LINE, width=2); d.rectangle((0, 0, 14, 419), fill=RED)
    v = round(94 * ease(ramp(t, 21.6, 22.8)))
    d.text((60, 165), f'{v}%', font=font('InterDisplay-Black.otf', 210), fill=WHITE, anchor='lm')
    d.text((62, 310), "OF SVB'S DEPOSITS", font=mfont(MONO, 34), fill=GOLD, anchor='lm')
    d.text((62, 355), 'WERE NOT INSURED (END OF 2022)', font=mfont(MONOR, 24), fill=GREY, anchor='lm')
    return B

DOCS = [  # day (8..19), file, crop, label, above?
    (8, '01-05_svb-mid-quarter-update-8mar2023.png', (190, 800, 900, 930), '8 MAR  ·  SVB REVEALS A $1.8B LOSS', True),
    (10, '01-09_fdic-svb-closed-10mar2023_title.png', (580, 390, 1730, 640), '10 MAR  ·  REGULATORS CLOSE SVB', False),
    (12, '02-05_fed-joint-statement-12mar2023_title-all-their-money.png', (220, 380, 1000, 470), '12 MAR  ·  ALL DEPOSITORS COVERED', True),
    (13, '03-01_hsbc-acquires-svb-uk-for-1-pound_13mar2023.png', (450, 345, 1350, 670), '13 MAR  ·  SVB UK SOLD FOR £1', False),
    (19, '03-05_finma-approves-ubs-cs-merger_19mar2023.png', (355, 330, 1050, 480), '19 MAR  ·  UBS TAKES OVER CREDIT SUISSE', True)]
TL0, DAYW, TLY = 6600, 500, 960
def dayx(dn): return TL0 + (dn - 8 + .5) * DAYW

def timeline(f, c, t):
    if t < 24.4: return
    d = ImageDraw.Draw(f, 'RGBA'); z = c[2]
    a = r(t, 24.6, 25.4)
    x0, y0 = w2s(c, TL0, TLY); x1, _ = w2s(c, TL0 + 12 * DAYW, TLY)
    hh = 70 * z
    d.rectangle((x0, y0 - hh / 2, x1, y0 + hh / 2), fill=PANEL + (int(240 * a),), outline=LINE + (int(255 * a),), width=2)
    prog = clamp((c[0] - TL0) / (12 * DAYW))
    d.rectangle((x0, y0 - hh / 2, x0 + (x1 - x0) * prog, y0 + hh / 2), fill=GOLD + (int(70 * a),))
    for k in range(12 * 5 + 1):
        tx, _ = w2s(c, TL0 + k * DAYW / 5, TLY)
        big = k % 5 == 0
        d.line((tx, y0 - hh / 2, tx, y0 - hh / 2 + (hh * .45 if big else hh * .2)), fill=LINE + (int(255 * a),), width=2)
    for dn in range(8, 20):
        sx, sy = w2s(c, dayx(dn), TLY)
        mtxt(f, f'{dn}', sx, sy + 10 * z, max(10, int(26 * z)), WHITE, a * .8, 'mm')
    for dn, fn, box, lab, up in DOCS:
        wx = dayx(dn)
        appear = 24.6 + max(0, (wx - 6300) / (12150 - 6600) * 7.0) - .6
        e = r(t, appear, appear + .5)
        if e <= 0: continue
        wy = TLY - 330 if up else TLY + 330
        img = card_src(fn, box)
        drop = (1 - e) * (-120 if up else 120)
        sx, sy = w2s(c, wx, TLY + (-hh / 2 / z if up else hh / 2 / z))
        ex, ey = w2s(c, wx, wy + drop)
        d.line((sx, sy, ex, ey), fill=GOLD + (int(200 * e),), width=2)
        d.ellipse((sx - 7, sy - 7, sx + 7, sy + 7), fill=GOLD + (int(255 * e),))
        box2 = place_img(f, img, c, wx, wy + drop, 640, e, e)
        brackets(f, box2, e * .9)
        if box2:
            lx = box2[0] + box2[2] / 2; ly = box2[1] - 34 * z if up else box2[1] + box2[3] + 34 * z
            pill(f, lab, lx, ly, max(12, int(30 * z)), WHITE, op=e, anchor='c')
def tl_hud(f, t, c):
    d = ImageDraw.Draw(f, 'RGBA'); a = r(t, 24.6, 25.4)
    if t < 24.4: return
    day = int(clamp((c[0] - TL0) / DAYW, 0, 11.99)) + 8
    oc = a * (1 - ramp(t, 32.7, 33.1))
    if oc > 0:
        d.rectangle((W / 2 - 190, 60, W / 2 + 190, 150), fill=PANEL + (int(235 * oc),), outline=LINE + (int(255 * oc),))
        mtxt(f, 'MARCH 2023', W / 2, 84, 22, GREY, oc, 'mm', MONOR)
        mtxt(f, f'DAY {day - 7:02d}  ·  {day} MAR', W / 2, 122, 34, HL, oc, 'mm')
    ob = ramp(t, 33.4, 33.9)
    if ob > 0:
        yblock(f, '12 DAYS. THREE BANKS. THREE COUNTRIES.', W / 2, 140, 52, ob)

# ---------------- world map ----------------
LON0, LON1, LAT0, LAT1 = -165.0, 55.0, 0.0, 78.0
MW = 7200; MH = int(MW * (LAT1 - LAT0) / (LON1 - LON0) / math.cos(math.radians(42)))
def proj(lon, lat): return (lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH
@functools.lru_cache(None)
def world_img():
    im = Image.new('RGB', (MW, MH), NAVY); d = ImageDraw.Draw(im)
    for lon in range(-180, 181, 10):
        x, _ = proj(lon, 0); d.line((x, 0, x, MH), fill=(24, 22, 18), width=2)
    for lat in range(0, 91, 10):
        _, y = proj(0, lat); d.line((0, y, MW, y), fill=(24, 22, 18), width=2)
    gj = json.load(open(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'ne/' + 'ne_50m_admin_0_countries.geojson'))
    for ft in gj['features']:
        g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            for k, ring in enumerate(poly):
                pts = [proj(x, y) for x, y in ring]
                if k == 0: d.polygon(pts, fill=(36, 34, 29), outline=(74, 68, 54))
    return im
PLACES = {'sc': (-121.95, 37.35), 'ldn': (-0.128, 51.507), 'zur': (8.54, 47.37)}
MCAM = [(34.0, 3350, 1500, .40), (36.0, 3450, 1480, .43), (37.4, 4600, 1300, .6), (39.4, 5520, 1270, 1.2), (41.5, 5560, 1280, 1.3)]
def mcam(t):
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(MCAM, MCAM[1:]):
        if t0 <= t <= t1:
            p = ease((t - t0) / (t1 - t0)); return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, z0 * (z1 / z0) ** p
    return MCAM[-1][1:] if t > MCAM[-1][0] else MCAM[0][1:]
def arc_pts(c, a, b, q, lift=.25):
    (x0, y0), (x1, y1) = proj(*PLACES[a]), proj(*PLACES[b])
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - math.hypot(x1 - x0, y1 - y0) * lift
    out = []
    for i in range(int(140 * q) + 1):
        s = i / 140
        x = (1 - s) ** 2 * x0 + 2 * (1 - s) * s * mx + s * s * x1; y = (1 - s) ** 2 * y0 + 2 * (1 - s) * s * my + s * s * y1
        out.append(w2s(c, x, y))
    return out
def map_scene(t):
    c = mcam(t); cx, cy, z = c
    big = world_img()
    bw, bh = W / z, H / z
    f = big.crop((int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2))).resize((W, H), Image.BILINEAR)
    f = Image.fromarray(np.clip(np.asarray(f) * vignette(.6), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(f, 'RGBA')
    def dot(k, on):
        sx, sy = w2s(c, *proj(*PLACES[k])); R = 9
        if on <= 0: return sx, sy
        d.ellipse((sx - R, sy - R, sx + R, sy + R), fill=HL + (int(255 * on),))
        pr = 14 + 26 * ((t * 1.2) % 1)
        d.ellipse((sx - pr, sy - pr, sx + pr, sy + pr), outline=HL + (int(150 * on * (1 - (t * 1.2) % 1)),), width=3)
        return sx, sy
    for k, (a, b, t0, t1) in enumerate((('sc', 'ldn', 35.0, 36.6), ('ldn', 'zur', 38.9, 39.8))):
        q = ease(ramp(t, t0, t1))
        if q > 0:
            p = arc_pts(c, a, b, q, .22 if k == 0 else .5)
            for j in range(0, len(p) - 1, 2):
                d.line((p[j], p[j + 1]), fill=GOLD + (255,), width=4)
            hx, hy = p[-1]; d.ellipse((hx - 7, hy - 7, hx + 7, hy + 7), fill=HL + (255,))
    x, y = dot('sc', r(t, 34.3, 34.7)); pill(f, 'SANTA CLARA  ·  10 MAR  ·  SVB CLOSED', x + 26, y + 46, 22, op=r(t, 34.4, 34.9))
    x, y = dot('ldn', r(t, 36.5, 36.8)); pill(f, 'LONDON  ·  13 MAR  ·  SVB UK SOLD FOR £1', x - 300, y - 60, 22, op=r(t, 36.6, 37.1) * (1 - ramp(t, 38.0, 38.4)))
    pill(f, 'LONDON  ·  13 MAR', x - 330, y - 50, 22, op=ramp(t, 38.2, 38.6))
    x, y = dot('zur', r(t, 39.7, 40.0)); pill(f, 'ZURICH  ·  19 MAR  ·  UBS TAKES OVER CREDIT SUISSE', x + 26, y + 56, 22, op=r(t, 39.8, 40.3))
    yblock(f, 'THE PANIC CROSSED THE ATLANTIC', W / 2, 110, 52, r(t, 34.2, 34.8) * (1 - ramp(t, 37.2, 37.6)))
    source_tag(f, 'SOURCES: FDIC 10 MAR 2023 · HSBC 13 MAR 2023 · FINMA 19 MAR 2023   |   MAP: NATURAL EARTH (PUBLIC DOMAIN)', r(t, 34.3, 34.8))
    return f

# ---------------- dollar tracker ----------------
def tracker(f, t, x=1290, y=640):
    a = r(t, 42.2, 42.8)
    if a <= 0: return
    ww, hh = 560, 330
    P = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle((0, 0, ww - 1, hh - 1), fill=PANEL2 + (240,), outline=LINE + (255,), width=2)
    d.rectangle((0, 0, ww - 1, 52), fill=GOLD + (255,))
    d.text((22, 27), 'DOLLAR TRACKER', font=mfont(MONO, 24), fill=INK, anchor='lm')
    d.ellipse((ww - 40, 19, ww - 24, 35), fill=RED if int(t * 2) % 2 else (120, 40, 30))
    v = 100 - 8.34 * ease(ramp(t, 43.3, 45.3))
    col = WHITE if v > 99.9 else RED
    d.text((22, 118), f'${v:.2f}', font=font('InterDisplay-Black.otf', 104), fill=col, anchor='lm')
    d.text((ww - 22, 100), 'YOUR $100', font=mfont(MONOR, 20), fill=GREY, anchor='rm')
    d.text((ww - 22, 130), 'BUYS NOW', font=mfont(MONOR, 20), fill=GREY, anchor='rm')
    bx0, bx1, by = 22, ww - 22, 205
    d.rectangle((bx0, by, bx1, by + 20), fill=(40, 37, 30))
    d.rectangle((bx0, by, bx0 + (bx1 - bx0) * v / 100, by + 20), fill=GOLD)
    if v < 99.9: d.rectangle((bx0 + (bx1 - bx0) * v / 100, by, bx1, by + 20), fill=RED)
    d.text((22, 262), 'PRICES  +9.1%  IN ONE YEAR', font=mfont(MONO, 24), fill=WHITE, anchor='lm')
    d.text((22, 298), 'JUNE 2021 → JUNE 2022', font=mfont(MONOR, 20), fill=GREY, anchor='lm')
    if a < 1: P.putalpha(P.getchannel('A').point(lambda q: int(q * a)))
    f.paste(P, (int(x), int(y + (1 - a) * 60)), P)
    brackets(f, (x, y + (1 - a) * 60, ww, hh), a)

# ---------------- timeline of the whole sample ----------------
COLD = [('01-01_atm-card-tap_pexels-5700357.mp4', 0.3, 0.0, 1.1), ('01-02_phone-banking-app-card_pexels-7821646.mp4', 2.0, 1.1, 2.2),
        ('01-07b_blank-phone-screen-dark_pexels-6611954.mp4', 1.0, 2.2, 3.3)]
END = 51.3
def frame_at(t, st):
    if t < 3.3:
        for fn, ss, a, b in COLD:
            if a <= t < b:
                v = st.get(fn)
                if v is None: v = st[fn] = Video(A + fn, ss, int((b - a) * FPS) + 3)
                f = v.next()
                z = 1.0 + .06 * (t - a) / (b - a) + .05 * (1 - eout(ramp(t, a, a + .25)))
                f = f.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
                f = cine(f, .2)
                fl = 1 - ramp(t, a, a + .1)
                if a > 0 and fl > 0: f = Image.blend(f, Image.new('RGB', (W, H), (255, 250, 240)), fl * .8)
                return grain(f, 9)
    if t < 4.4:
        k = int((t - 3.3) / 1.1 * 20)
        im = still(HQ)
        f = cine(kenburns(im, (t - 3.3) / 1.1, 1.08, 1.16, (.5, .55), (.5, .6)), .25)
        fl = 1 - ramp(t, 3.3, 3.4)
        if fl > 0: f = Image.blend(f, Image.new('RGB', (W, H), (255, 250, 240)), fl * .8)
        pill(f, 'SVB HEADQUARTERS  ·  SANTA CLARA, CALIFORNIA  ·  13 MAR 2023', 80, 960, 24, op=r(t, 3.45, 3.7))
        credit(f, 'PHOTO: MINH NGUYEN, CC BY-SA 4.0', r(t, 3.4, 3.6))
        return grain(f, 9)
    if t < 34.8:
        c = cam(t)
        f = canvas_bg(c)
        route_map(f, c, t)
        thread(f, c, t)
        # flip board
        if 7.6 < t < 13.5:
            B = flipboard(t)
            box = place_img(f, B, c, 3000, 430, 1300, r(t, 7.9, 8.5))
            brackets(f, box, r(t, 8.3, 8.8))
        # Fed document + magnifier
        if 11.6 < t < 18.0:
            img = highlight(card_src(P18, P18BOX), [(P18HL, eout(ramp(t, 14.0, 15.1)))])
            e = r(t, 11.9, 12.6)
            box = place_img(f, img, c, 3000, 1250, 1320, e, e)
            brackets(f, box, e)
            if box:
                mx = box[0] + box[2] * (0.08 + 0.62 * ease(ramp(t, 13.3, 15.3)))
                my = box[1] + box[3] * (P18HL[1] + P18HL[3]) / 2 / P18BOX[3 - 0] * 0 + box[1] * 0 + (box[3] * ((P18HL[1] + P18HL[3]) / 2) / (P18BOX[3] - P18BOX[1]))
                magnifier(f, mx, my, 125, 1.9, r(t, 13.1, 13.4) * (1 - ramp(t, 15.8, 16.2)))
            source_tag(f, 'SOURCE: REVIEW OF THE FEDERAL RESERVE\u2019S SUPERVISION AND REGULATION OF SVB, APRIL 2023, P. 4', r(t, 12.7, 13.1) * (1 - ramp(t, 16.4, 16.7)))
        # framed photo with date + place caption
        if 16.0 < t < 22.0:
            k = int(clamp((t - 17.0) / 4.0) * 20)
            e = r(t, 16.9, 17.6)
            box = place_img(f, hq_frame(k), c, 4900, 900, 1000, e, e)
            if box:
                x, y, w, h = box; z = c[2]
                mtxt(f, 'SVB HEADQUARTERS  ·  SANTA CLARA, CALIFORNIA', x + 6 * z, y + h + 40 * z, max(12, int(28 * z)), WHITE, e)
                mtxt(f, 'PHOTOGRAPHED 13 MARCH 2023, THREE DAYS AFTER IT FAILED', x + 6 * z, y + h + 80 * z, max(10, int(22 * z)), GOLD, e, path=MONOR)
            credit(f, 'PHOTO: MINH NGUYEN, CC BY-SA 4.0', e * (1 - ramp(t, 20.6, 21.0)))
        # stat stamp + document inset
        if 20.0 < t < 25.5:
            e = r(t, 21.2, 21.7)
            box = place_img(f, stamp_box(t), c, 4900, 1720, 760, e, e)
            doc = highlight(card_src(P35, P35BOX), [(P35HL, eout(ramp(t, 22.6, 23.6)))])
            e2 = r(t, 21.8, 22.3)
            box2 = place_img(f, doc, c, 4900, 2090, 1150, e2, e2)
            brackets(f, box2, e2)
            source_tag(f, 'SOURCE: FEDERAL RESERVE REVIEW OF SVB, APRIL 2023, P. 35', e2 * (1 - ramp(t, 24.5, 24.9)))
        timeline(f, c, t)
        # camera-move motion blur
        c2 = cam(t + 1 / FPS); vx = (c2[0] - c[0]) * c[2]; vy = (c2[1] - c[1]) * c[2]
        sp = math.hypot(vx, vy)
        if sp > 25 and not (25.6 < t < 32.6) and t < 34.8:
            a0 = np.asarray(f).astype(np.float32); acc = a0.copy(); n = 8
            k = min(1.0, (sp - 25) / 60) * .45
            for i in range(1, n + 1):
                dx, dy = int(vx * (i / n - .5) * k), int(vy * (i / n - .5) * k)
                acc += np.roll(np.roll(a0, dx, 1), dy, 0)
            f = Image.fromarray((acc / (n + 1)).astype(np.uint8))
        tl_hud(f, t, c)
        if t < 4.7: f = Image.blend(Image.new('RGB', (W, H), (255, 250, 240)), f, ramp(t, 4.4, 4.7))
        return grain(f, 5)
    t = t - 0.8
    if t < 41.5:
        f = map_scene(t)
        if t < 34.3: f = Image.blend(Image.new('RGB', (W, H), (255, 250, 240)), f, ramp(t, 34.0, 34.3))
        return grain(f, 5)
    # Dollar tracker over real footage
    v = st.get('groc')
    if v is None: v = st['groc'] = Video(A + '04-02_couple-grocery-shopping_pexels-4121625.mp4', 1.0, int(9.5 * FPS))
    f = cine(v.next(), .3)
    f = Image.fromarray((np.asarray(f) * (1 - .25 * ramp(t, 42.0, 42.6))).astype(np.uint8))
    if t < 41.8: f = Image.blend(Image.new('RGB', (W, H), (255, 250, 240)), f, ramp(t, 41.5, 41.8))
    yblock(f, 'NEW: THE DOLLAR TRACKER', 120, 130, 36, r(t, 41.9, 42.4) * (1 - ramp(t, 47.6, 48.0)), 'l')
    tracker(f, t)
    source_tag(f, 'SOURCE: US BUREAU OF LABOR STATISTICS, CPI 12-MONTH CHANGE TO JUNE 2022 (9.1%).  $100 ÷ 1.091 = $91.66', r(t, 43.0, 43.5))
    f = Image.fromarray((np.asarray(f) * (1 - .95 * ramp(t, 48.3, 48.9))).astype(np.uint8))
    e = eout(ramp(t, 48.6, 49.1)); out = 1 - ramp(t, 50.0, END - .8)
    if e > 0:
        d = ImageDraw.Draw(f, 'RGBA'); R = 150 * (.7 + .3 * e); cx, cy = W / 2, 470
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD + (int(255 * e * out),))
        d.text((cx, cy + 6), 'LL', font=font('InterDisplay-Black.otf', int(150 * (.7 + .3 * e))), fill=INK + (int(255 * e * out),), anchor='mm')
        yblock(f, 'THE LONG LENS', W / 2, 720, 64, eout(ramp(t, 48.9, 49.3)) * out)
        mtxt(f, 'GLOBAL ECONOMICS, SEEN THROUGH A LONGER LENS.', W / 2, 810, 26, WHITE, eout(ramp(t, 49.2, 49.6)) * out, 'mm', MONOR)
    return grain(f, 7)

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]:
            frame_at(t, {}).save(f'{out}_{t:05.2f}.jpg', quality=85)
        sys.exit()
    n = int(END * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    st = {}
    for i in range(n):
        p.stdin.write(frame_at(i / FPS, st).tobytes())
        if i % 150 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()
