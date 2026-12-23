#!/usr/bin/env python3
"""Chapter 1: The Run. Scenes are defined in ORIGINAL voiceover time (seconds in the full recording)."""
import os
import sys, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, A, BG, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    doc_card, source_tag, lower_third, bg_glow, ramp, ease, eout, font, bank_icon)

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
GREEN = (80, 200, 120)

# ---- timeline: original audio -> video time ----
V0 = 97.8          # chapter voice starts (original time)
LEAD = 3.0         # chapter card before voice
GAPS = [(178.0, 0.8), (231.0, 1.0)]
VEND = 277.7       # end of "So where was our dollar now?"
TAIL = 2.5

def to_new(o):
    return o - V0 + LEAD + sum(g for a, g in GAPS if o >= a)

TOTAL = to_new(VEND) + TAIL

def to_orig(T):
    o = T - LEAD + V0
    for a, g in GAPS:
        if o >= a:
            if o < a + g: return a
            o -= g
    return o

r = lambda o, a, b: eout(ramp(o, a, b))

SC = []
def scene(a, b):
    def deco(fn): SC.append((a, b, fn)); return fn
    return deco

def vid(st, key, name, start, secs):
    if key not in st: st[key] = Video(C + name, start, int(secs * FPS) + 10)
    return st[key].next()

def credit(f, s):
    txt(f, s, 1860, 50, 20, 'Inter-Medium.otf', GREY, .8, anchor='r')

def bubble(f, text, x, y, op, mine=False):
    if op <= 0: return
    fnt = font('Inter-SemiBold.otf', 34)
    w = int(fnt.getlength(text)) + 56
    L = Image.new('RGBA', (w + 20, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    col = (52, 120, 246) if mine else (44, 48, 58)
    d.rounded_rectangle((10, 10, w + 10, 80), 30, fill=col + (240,))
    d.text((38, 45), text, font=fnt, fill=(255, 255, 255, 255), anchor='lm')
    put(f, L, x + (1 - op) * 80, y, op, 'l', 10)

def framed(f, name, cx, cy, h, op, caption=None, sub=None, bw=False):
    if op <= 0: return
    im = still(name, maxw=1600, bw=bw)
    w = int(im.width * h / im.height)
    p = im.resize((w, h), Image.LANCZOS)
    fr = Image.new('RGBA', (w + 16, h + 16), GOLD + (255,)); fr.paste(p, (8, 8))
    sh = Image.new('RGBA', (w + 120, h + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60, 70, w + 76, h + 86), fill=(0, 0, 0, 180)); sh = sh.filter(ImageFilter.GaussianBlur(24))
    put(f, sh, cx, cy + 10, op)
    put(f, fr, cx, cy - (1 - op) * 40, op)
    if caption: txt(f, caption, cx, cy + h / 2 + 50, 40, 'InterDisplay-Bold.otf', WHITE, op)
    if sub: txt(f, sub, cx, cy + h / 2 + 95, 24, 'Inter-Bold.otf', GOLD, op, tracking=3)

# ================= SCENES =================
@scene(94.8, 97.9)
def card(o, st):
    t = o - 94.8
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(t, .1, .6) * (1 - ramp(t, 2.7, 3.1))
    txt(f, 'CHAPTER 1', W / 2, 420, 40, 'Inter-Bold.otf', GOLD, a, tracking=12)
    p = r(t, .4, 1.2)
    d.line((W / 2 - 300 * p, 475, W / 2 + 300 * p, 475), fill=GOLD + (int(220 * a),), width=3)
    txt(f, 'THE RUN', W / 2, 570, 150, 'InterDisplay-Black.otf', WHITE, r(t, .6, 1.2) * a, glow=8, tracking=10)
    return f

@scene(97.9, 100.9)
def atm(o, st):
    f = grade(vid(st, 'v', '01-01_atm-card-tap_pexels-5700357.mp4', 0.2, 3.2), dark=.2, sat=.8)
    if o < 98.3: f = Image.blend(Image.new('RGB', (W, H)), f, ramp(o, 97.9, 98.3))
    return f

@scene(100.9, 104.6)
def vault(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 100.9, 101.4)
    # vault door
    cx, cy = 1250, 520
    d.ellipse((cx - 230, cy - 230, cx + 230, cy + 230), outline=(150, 156, 170, int(255 * a)), width=14)
    d.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), outline=(110, 116, 130, int(255 * a)), width=6)
    for k in range(6):
        ang = k * math.pi / 3 + o * 0.6
        d.line((cx, cy, cx + 120 * math.cos(ang), cy + 120 * math.sin(ang)), fill=(150, 156, 170, int(255 * a)), width=10)
    txt(f, 'VAULT', cx, cy + 290, 34, 'Inter-Bold.otf', GREY, a, tracking=6)
    # coin with your name moving toward vault
    p = ease(ramp(o, 101.4, 103.0))
    x = 520 + (cx - 300 - 520) * p
    coin(f, st, x, 520, 1.0 * a)
    txt(f, 'YOUR NAME', x, 700, 30, 'Inter-Bold.otf', WHITE, r(o, 102.8, 103.2), tracking=4)
    q = r(o, 103.85, 104.1)
    if q > 0:
        d = ImageDraw.Draw(f, 'RGBA')
        for s in (1, -1):
            d.line((cx - 260 * q, cy - 260 * q * s, cx + 260 * q, cy + 260 * q * s), fill=RED + (240,), width=22)
    return f

def coin(f, st, x, y, op, size=300):
    key = ('coin', size)
    if key not in st:
        L = Image.new('RGBA', (size + 120, size + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        c = (size + 120) / 2
        d.ellipse((60, 60, 60 + size, 60 + size), outline=GOLD + (255,), width=max(4, size // 30))
        d.text((c, c + 4), '$1', font=font('InterDisplay-Black.otf', int(size * 0.44)), fill=GOLD + (255,), anchor='mm')
        g = L.filter(ImageFilter.GaussianBlur(18)); st[key] = Image.alpha_composite(g, L)
    put(f, st[key], x, y, op)

@scene(104.6, 112.5)
def lending(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 104.6, 105.1)
    txt(f, 'WHAT THE BANK DOES WITH $100 YOU DEPOSIT', W / 2, 140, 32, 'Inter-Bold.otf', GREY, a, tracking=4)
    # left: deposit stack
    bx, by, bw_, bh = 260, 300, 220, 500
    p = r(o, 107.2, 108.6)    # rest flows out
    cash_h = bh * 0.1
    d.rectangle((bx, by + bh - cash_h, bx + bw_, by + bh), fill=GREEN + (int(255 * a),))
    d.rectangle((bx, by + (bh - cash_h) * p, bx + bw_, by + bh - cash_h), fill=GOLD + (int(235 * a * (1 - p * .85)),))
    d.rectangle((bx, by, bx + bw_, by + bh), outline=(255, 255, 255, int(90 * a)), width=2)
    txt(f, 'CASH KEPT READY', bx + bw_ / 2, by + bh + 45, 28, 'Inter-Bold.otf', GREEN, r(o, 105.6, 106.1), tracking=2)
    txt(f, 'a small part', bx + bw_ / 2, by + bh + 85, 26, 'Inter-Medium.otf', GREY, r(o, 105.6, 106.1))
    # outflows
    targets = [('HOME BUYERS', 260, 109.8), ('BUSINESSES', 520, 110.6), ('INVESTED', 780, 111.5)]
    for name, y, ts in targets:
        e = r(o, ts - .5, ts)
        if e <= 0: continue
        x0, x1 = bx + bw_ + 20, 1250
        d.line((x0, by + 200, x0 + (x1 - x0) * e, y), fill=GOLD + (200,), width=5)
        d.rounded_rectangle((1270, y - 60, 1700, y + 60), 18, fill=(30, 34, 44, int(240 * e)), outline=GOLD + (int(255 * e),), width=3)
        txt(f, name, 1485, y, 44, 'InterDisplay-Bold.otf', WHITE, e)
    txt(f, 'sent out to work', 870, 330, 32, 'Inter-Medium.otf', GOLD, r(o, 108.0, 108.6))
    return f

@scene(112.5, 120.5)
def app(o, st):
    t = o - 112.5
    fr = vid(st, 'v', '01-02_phone-banking-app-card_pexels-7821646.mp4', 0, 8)
    fr = kenburns(fr, t / 8, 1.0, 1.25, (.5, .5), (.52, .48))
    f = grade(fr, dark=.4, sat=.7, vig=.7)
    a = r(o, 113.6, 114.1)
    txt(f, '$1,000.00', W / 2 + 330, 360, 120, 'InterDisplay-Bold.otf', WHITE, a * (1 - ramp(o, 115.6, 115.9)), glow=8)
    txt(f, 'YOUR BALANCE', W / 2 + 330, 450, 28, 'Inter-Bold.otf', GREY, a * (1 - ramp(o, 115.6, 115.9)), tracking=4)
    b = r(o, 116.2, 116.6)
    txt(f, 'A PROMISE', W / 2 + 330, 380, 130, 'InterDisplay-Black.otf', HL, b, glow=12, tracking=6)
    txt(f, 'to hand your dollar back whenever you ask', W / 2 + 330, 480, 32, 'Inter-Medium.otf', WHITE, r(o, 117.6, 118.2))
    return f

@scene(120.5, 125.3)
def everyone(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 120.5, 121.0)
    allask = r(o, 123.4, 123.9)
    for i in range(40):
        col, row = i % 10, i // 10
        x, y = 360 + col * 130, 260 + row * 140
        asking = i == 7 and o > 121.6 and o < 123.4
        c = RED if allask > 0.5 else (GOLD if asking else (120, 126, 140))
        d.ellipse((x - 22, y - 60, x + 22, y - 16), fill=c + (int(255 * a),))
        d.rounded_rectangle((x - 36, y - 8, x + 36, y + 50), 18, fill=c + (int(255 * a),))
        if asking: bubble(f, '$', x + 20, y - 80, 1.0)
    # vault cash bar
    level = 1 - ease(ramp(o, 123.9, 125.0)) * 0.95
    d.rectangle((1700, 260, 1780, 820), outline=(255, 255, 255, int(120 * a)), width=2)
    d.rectangle((1700, 820 - 560 * .1 * level / 1, 1780, 820), fill=GREEN + (int(255 * a),))
    txt(f, 'CASH', 1740, 860, 26, 'Inter-Bold.otf', GREEN, a, tracking=3)
    txt(f, 'EVERYONE ASKS AT THE SAME TIME', W / 2 - 70, 900, 44, 'InterDisplay-Bold.otf', RED, allask)
    return f

@scene(125.3, 128.9)
def march(o, st):
    f = Image.new('RGB', (W, H), (6, 7, 10))
    a = r(o, 125.6, 125.9)
    s = 1.12 - 0.12 * ease(ramp(o, 125.6, 126.4))
    txt(f, 'MARCH', W / 2, 430, int(120 * s), 'InterDisplay-Black.otf', WHITE, a, tracking=20)
    txt(f, '2023', W / 2, 600, int(220 * s), 'InterDisplay-Black.otf', RED, r(o, 126.0, 126.4), glow=14, tracking=10)
    return f

@scene(128.9, 132.4)
def svbhq(o, st):
    im = still('00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg')
    f = grade(kenburns(im, (o - 128.9) / 3.5, 1.05, 1.2, (.5, .5), (.5, .58)), dark=.3, sat=.8)
    lower_third(f, 'Silicon Valley Bank', 'SANTA CLARA, CALIFORNIA', o, 129.1)
    a = r(o, 131.0, 131.4)
    txt(f, '#16', 1500, 330, 170, 'InterDisplay-Black.otf', HL, a, glow=12)
    txt(f, 'LARGEST BANK IN AMERICA', 1500, 450, 30, 'Inter-Bold.otf', WHITE, a, tracking=4)
    credit(f, 'Photo: Minh Nguyen, CC BY-SA 4.0')
    return f

@scene(132.4, 138.0)
def tech(o, st):
    f = grade(vid(st, 'v', '01-03_tech-startup-office_pexels-6804661.mp4', 1, 6), dark=.35, sat=.8)
    labels = [('STARTUPS', 135.2), ('INVESTORS', 135.8), ('TECH COMPANIES', 136.6)]
    for i, (s, ts) in enumerate(labels):
        e = r(o, ts, ts + .35)
        x = 330 + i * 600
        if e > 0:
            d = ImageDraw.Draw(f, 'RGBA')
            w = font('InterDisplay-Bold.otf', 50).getlength(s) + 70
            d.rounded_rectangle((x - w / 2, 455 - 50 * e, x + w / 2, 545 - 50 * e), 16, fill=(10, 12, 18, int(210 * e)), outline=GOLD + (int(255 * e),), width=3)
            txt(f, s, x, 500 - 50 * e, 50, 'InterDisplay-Bold.otf', WHITE, e)
    txt(f, 'THE BANK OF THE TECH WORLD', W / 2, 240, 40, 'Inter-Black.otf', GOLD, r(o, 133.0, 133.5), tracking=6)
    return f

@scene(138.0, 146.4)
def boom(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 138.0, 138.5)
    txt(f, 'SVB\u2019S SIZE, 2019 \u2192 2021', 560, 200, 34, 'Inter-Bold.otf', GREY, a, tracking=4)
    base = 800
    for i, (yr, v, ts) in enumerate([('2019', 1, 138.4), ('2020', 1.8, 139.2), ('2021', 3, 140.0)]):
        e = r(o, ts, ts + .9)
        x = 280 + i * 200
        h = 140 * v * e
        d.rectangle((x, base - h, x + 140, base), fill=GOLD + (230,))
        txt(f, yr, x + 70, base + 40, 30, 'Inter-Bold.otf', WHITE, a)
    txt(f, 'TRIPLED', 560, 300, 90, 'InterDisplay-Black.otf', HL, r(o, 140.6, 141.0), glow=8)
    # bonds
    b = r(o, 143.6, 144.1)
    if b > 0:
        cx, cy = 1380, 520
        d.rounded_rectangle((cx - 300, cy - 190, cx + 300, cy + 190), 24, fill=(22, 26, 36, int(250 * b)), outline=GREEN + (int(255 * b),), width=4)
        txt(f, 'US GOVERNMENT', cx, cy - 60, 56, 'InterDisplay-Bold.otf', WHITE, r(o, 144.8, 145.2))
        txt(f, 'BONDS', cx, cy + 20, 90, 'InterDisplay-Black.otf', WHITE, r(o, 145.6, 146.0))
        txt(f, '\u2713 \u201cCOMPLETELY SAFE\u201d', cx, cy + 120, 34, 'Inter-Bold.otf', GREEN, b, tracking=3)
    source_tag(f, 'SOURCE: FEDERAL RESERVE REVIEW OF SVB, APRIL 2023 (\u201cTRIPLED IN SIZE\u201d BETWEEN 2019 AND 2021)', a)
    return f

@scene(146.4, 152.5)
def seesaw(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 146.4, 146.9)
    txt(f, 'THE TRAP', W / 2, 180, 60, 'InterDisplay-Black.otf', RED, a, tracking=10)
    tilt = ease(ramp(o, 149.6, 151.8))
    ang = -0.28 * tilt
    cx, cy, L = W / 2, 620, 560
    x0, y0 = cx - L * math.cos(ang), cy - L * math.sin(ang)
    x1, y1 = cx + L * math.cos(ang), cy + L * math.sin(ang)
    d.polygon([(cx, cy + 10), (cx - 60, cy + 120), (cx + 60, cy + 120)], fill=(120, 126, 140, int(255 * a)))
    d.line((x0, y0, x1, y1), fill=(220, 220, 220, int(255 * a)), width=14)
    # left: rates, right: bond value
    txt(f, 'INTEREST RATES', x0 + 60, y0 - 120, 46, 'InterDisplay-Bold.otf', WHITE, r(o, 149.2, 149.6))
    txt(f, '\u25b2', x0 + 60, y0 - 50, 70, 'InterDisplay-Black.otf', RED, r(o, 150.0, 150.4))
    txt(f, 'OLD BONDS\u2019 VALUE', x1 - 60, y1 - 120, 46, 'InterDisplay-Bold.otf', WHITE, r(o, 150.8, 151.2))
    txt(f, '\u25bc', x1 - 60, y1 - 50, 70, 'InterDisplay-Black.otf', RED, r(o, 151.6, 152.0))
    return f

@scene(152.5, 159.2)
def fed(o, st):
    t = o - 152.5
    im = still('01-04_federal-reserve-eccles-building_public-domain.jpg')
    f = grade(kenburns(im, t / 6.7, 1.0, 1.25, (.45, .55), (.4, .45)), dark=.55, sat=.7, vig=.7)
    lower_third(f, 'Federal Reserve', 'WASHINGTON, DC', o, 154.3)
    # step chart of the fed rate in 2022
    d = ImageDraw.Draw(f, 'RGBA')
    X0, X1, Y0, Y1 = 1000, 1780, 230, 640
    steps = [(0, .125), (2.5, .375), (4, .875), (5.5, 1.625), (6.8, 2.375), (8.7, 3.125), (10.1, 3.875), (11.5, 4.375), (12, 4.375)]
    X = lambda m: X0 + m / 12 * (X1 - X0)
    Y = lambda v: Y1 - v / 5 * (Y1 - Y0)
    a = r(o, 155.3, 155.8)
    d.rectangle((X0 - 40, Y0 - 90, X1 + 40, Y1 + 70), fill=(8, 10, 14, int(200 * a)))
    txt(f, 'FED INTEREST RATE, 2022', (X0 + X1) / 2, Y0 - 50, 28, 'Inter-Bold.otf', GREY, a, tracking=3)
    p = ease(ramp(o, 155.6, 158.0)) * 12
    pts = []
    for (m, v), (m2, _) in zip(steps, steps[1:]):
        if m > p: break
        pts += [(X(m), Y(v)), (X(min(m2, p)), Y(v))]
    if len(pts) > 1:
        d.line(pts, fill=GOLD + (255,), width=6)
    txt(f, '0%', X0 - 10, Y1 + 35, 26, 'Inter-Bold.otf', WHITE, a)
    txt(f, '4.5%', X1 - 10, Y(4.375) - 45, 44, 'InterDisplay-Bold.otf', HL, r(o, 157.6, 158.0), glow=6)
    txt(f, 'FASTEST SINCE THE 1980s', (X0 + X1) / 2, Y1 + 35, 32, 'Inter-Black.otf', RED, r(o, 157.9, 158.3), tracking=3)
    credit(f, 'Photo: Federal Reserve (public domain)')
    return f

@scene(159.2, 163.0)
def losses(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 159.2, 159.6)
    txt(f, 'SVB\u2019S \u201cSAFE\u201d BONDS', W / 2, 260, 40, 'Inter-Bold.otf', GREY, a, tracking=6)
    full = 900
    v = 1 - 0.3 * ease(ramp(o, 160.4, 162.4))
    d.rectangle((W / 2 - full / 2, 420, W / 2 - full / 2 + full * v, 560), fill=GOLD + (int(240 * a),))
    d.rectangle((W / 2 - full / 2 + full * v, 420, W / 2 + full / 2, 560), fill=RED + (int(120 * a * ramp(o, 160.4, 160.8)),))
    d.rectangle((W / 2 - full / 2, 420, W / 2 + full / 2, 560), outline=(255, 255, 255, int(100 * a)), width=2)
    txt(f, 'QUIETLY LOST BILLIONS', W / 2, 680, 70, 'InterDisplay-Black.otf', RED, r(o, 161.6, 162.0), glow=8)
    return f

SVBP = '01-05_svb-mid-quarter-update-8mar2023.png'
ABP = '01-05_americanbanker-1.8B-loss-headline.png'
@scene(163.0, 173.0)
def loss18(o, st):
    f = bg_glow().copy()
    if o < 167.4:
        t = o - 163.0
        doc_card(f, SVBP, (180, 770, 1100, 990), [(28, 118, 156, 150)], t, lambda t: (460, 110), lambda t: 1.45 + .03 * t, [(1.2, 1.9)])
        source_tag(f, 'SOURCE: SVB FINANCIAL GROUP, INVESTOR RELATIONS SITE', r(o, 163.3, 163.7))
        return f
    t = o - 167.4
    doc_card(f, ABP, (210, 400, 1240, 1000), [(16, 118, 318, 182), (400, 548, 945, 590)], t,
             lambda t: (515, 150 + 300 * ease(ramp(t, 2.6, 3.4))), lambda t: 1.3 + .03 * t, [(1.6, 2.4), (3.4, 4.2)])
    v = r(o, 169.2, 170.6)
    txt(f, f'\u2212${1.8 * v:.1f} BILLION', 1650, 960, 64, 'InterDisplay-Black.otf', RED, r(o, 169.0, 169.3), glow=8, anchor='r')
    source_tag(f, 'SOURCE: AMERICAN BANKER, 9 MARCH 2023', r(o, 167.6, 168.0))
    return f

@scene(173.0, 178.2)
def trouble(o, st):
    f = Image.new('RGB', (W, H), (6, 7, 10))
    txt(f, 'To its customers, it meant one thing:', W / 2, 400, 44, 'Inter-Medium.otf', GREY, r(o, 173.3, 173.8) * (1 - ramp(o, 176.3, 176.6)))
    txt(f, 'THE BANK IS IN TROUBLE.', W / 2, H / 2, 110, 'InterDisplay-Black.otf', RED, r(o, 176.6, 176.9), glow=12)
    return f

@scene(178.2, 194.6)
def becker(o, st):
    f = bg_glow().copy()
    a = r(o, 178.4, 179.0)
    framed(f, '01-06_greg-becker-2015_US-Dept-of-Labor_public-domain.jpg', 520, 470, 640, a,
           'Greg Becker', 'CEO, SILICON VALLEY BANK')
    txt(f, 'Photo: 2015, US Department of Labor (public domain)', 520, 1000, 20, 'Inter-Medium.otf', GREY, a * .9)
    d = ImageDraw.Draw(f, 'RGBA')
    # call card
    c = r(o, 181.5, 182.0)
    if c > 0:
        d.rounded_rectangle((1000, 200, 1720, 340), 24, fill=(30, 34, 44, int(240 * c)))
        txt(f, '\u260e  CALL WITH BIGGEST CUSTOMERS', 1360, 250, 34, 'Inter-Bold.otf', GREEN, c, tracking=2)
        txt(f, 'THURSDAY, 9 MARCH 2023', 1360, 300, 26, 'Inter-Medium.otf', GREY, c, tracking=3)
    txt(f, '\u201cStay calm.\u201d', 1360, 480, 100, 'InterDisplay-Bold.otf', WHITE, r(o, 185.8, 186.2) * (1 - ramp(o, 192.5, 193.0)), glow=6)
    txt(f, 'The bank had plenty of cash.', 1360, 600, 44, 'Inter-Medium.otf', GOLD, r(o, 188.3, 188.7) * (1 - ramp(o, 192.5, 193.0)))
    txt(f, 'And then he said one sentence\u2026', 1360, 540, 48, 'Inter-Medium.otf', WHITE, r(o, 193.0, 193.5))
    return f

QUOTE = ['\u201cIf', 'everybody', 'is', 'telling', 'each', 'other', 'that', 'SVB', 'is', 'in', 'trouble,', 'that', 'will', 'be', 'a', 'challenge.\u201d']
QT = [194.68, 195.0, 195.64, 195.84, 196.16, 196.32, 196.6, 196.88, 197.32, 197.52, 197.72, 198.28, 198.56, 198.76, 198.96, 199.16]
@scene(194.6, 199.95)
def quote(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    fnt = font('InterDisplay-Bold.otf', 76)
    lines = [QUOTE[:7], QUOTE[7:11], QUOTE[11:]]
    y = 330; k = 0
    for line in lines:
        widths = [fnt.getlength(w + ' ') for w in line]
        x = W / 2 - sum(widths) / 2
        for w, ww in zip(line, widths):
            hot = w in ('trouble,', 'challenge.\u201d')
            txt(f, w, x, y, 76, 'InterDisplay-Bold.otf', (RED if hot else WHITE), r(o, QT[k] - .05, QT[k] + .2), anchor='l')
            x += ww; k += 1
        y += 120
    txt(f, '\u2014 GREG BECKER, SVB CEO, TO CLIENTS ON 9 MARCH 2023 (AS REPORTED)', W / 2, 760, 26, 'Inter-Bold.otf', GOLD, r(o, 195.0, 195.5), tracking=3)
    return f

@scene(199.95, 201.5)
def everybodywas(o, st):
    f = Image.new('RGB', (W, H), (0, 0, 0))
    txt(f, 'Everybody was.', W / 2, H / 2, 120, 'InterDisplay-Black.otf', WHITE, r(o, 200.0, 200.3))
    return f

MSGS = [('Pull your money out of SVB. Today.', 202.4), ('Is SVB safe??', 203.6), ('Move everything NOW', 204.6), ('Wiring out as we speak', 205.4), ('Everyone is leaving', 206.2)]
@scene(201.5, 211.6)
def chats(o, st):
    if o < 207.6:
        fr = vid(st, 'v', '01-07b_blank-phone-screen-dark_pexels-6611954.mp4', 2, 6.2)
        f = grade(fr, dark=.35, sat=.6, vig=.7)
        for i, (m, ts) in enumerate(MSGS):
            bubble(f, m, 1050, 200 + i * 110, r(o, ts, ts + .3), mine=(i % 2 == 1))
        txt(f, 'GROUP CHAT', 1060, 120, 28, 'Inter-Bold.otf', GREY, r(o, 201.8, 202.2), anchor='l', tracking=4)
        return f
    fr = vid(st, 'w', '01-07a_stressed-phone-call_pexels-7597583.mp4', 5, 4.2)
    return grade(fr, dark=.3, sat=.6, vig=.7)

@scene(211.6, 216.4)
def uninsured(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 211.6, 212.0)
    n = int(100 * ease(ramp(o, 212.2, 213.4)))
    for i in range(100):
        col, row = i % 20, i // 20
        x, y = 360 + col * 62, 330 + row * 62
        red = i < 94 and i < n
        d.rounded_rectangle((x, y, x + 50, y + 50), 8, fill=(RED if red else (GREEN if i >= 94 else (60, 66, 80))) + (int(255 * a),))
    txt(f, f'{min(n, 94)}%', W / 2, 220, 110, 'InterDisplay-Black.otf', RED, a, glow=8)
    txt(f, 'OF SVB\u2019S DEPOSITS WERE ABOVE THE INSURANCE LIMIT', W / 2, 720, 38, 'Inter-Bold.otf', WHITE, r(o, 213.6, 214.0), tracking=2)
    source_tag(f, 'SOURCE: FEDERAL RESERVE REVIEW OF SVB, APRIL 2023 (YEAR-END 2022)', a)
    return f

P35 = '01-08x_fed-report-p35_94pct-uninsured-035.png'
@scene(216.4, 224.3)
def payroll(o, st):
    f = bg_glow().copy()
    if o < 219.2:
        t = o - 216.4
        doc_card(f, P35, (180, 150, 1520, 520), [(150, 227, 1000, 259)], t, lambda t: (670, 240), lambda t: 1.25 + .03 * t, [(.4, 1.3)])
        source_tag(f, 'SOURCE: REVIEW OF THE FEDERAL RESERVE\u2019S SUPERVISION AND REGULATION OF SVB, P. 35', r(o, 216.6, 217))
        return f
    d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 219.2, 219.6)
    base, top = 860, 220
    lim_y = base - 60
    # small saver
    d.rectangle((420, base - 40, 600, base), fill=GREEN + (int(255 * a),))
    txt(f, 'A SAVER', 510, base + 40, 30, 'Inter-Bold.otf', WHITE, a, tracking=3)
    txt(f, '$8,000', 510, base - 80, 40, 'InterDisplay-Bold.otf', GREEN, a)
    # company
    p = ease(ramp(o, 219.6, 221.0))
    hgt = (base - top) * p
    d.rectangle((1100, base - min(hgt, 60), 1400, base), fill=GREEN + (255,))
    if hgt > 60: d.rectangle((1100, base - hgt, 1400, lim_y), fill=RED + (230,))
    txt(f, 'A STARTUP', 1250, base + 40, 30, 'Inter-Bold.otf', WHITE, a, tracking=3)
    txt(f, '$10,000,000', 1250, base - hgt - 95, 44, 'InterDisplay-Bold.otf', WHITE, r(o, 220.4, 220.8))
    txt(f, 'to pay its staff', 1250, base - hgt - 45, 28, 'Inter-Medium.otf', GREY, r(o, 221.0, 221.4))
    d.line((300, lim_y, 1600, lim_y), fill=HL + (int(230 * a),), width=4)
    txt(f, '$250,000 INSURED LIMIT', 1430, lim_y - 30, 26, 'Inter-Bold.otf', HL, a, anchor='l')
    txt(f, 'NOT GUARANTEED', 1250, 480, 54, 'InterDisplay-Black.otf', WHITE, r(o, 223.0, 223.4), glow=6)
    return f

@scene(224.3, 231.2)
def fortytwo(o, st):
    f = bg_glow().copy()
    a = r(o, 224.4, 224.8)
    txt(f, 'THURSDAY, 9 MARCH 2023', W / 2, 260, 34, 'Inter-Bold.otf', GREY, a, tracking=6)
    v = 42 * ease(ramp(o, 227.6, 229.4))
    txt(f, f'${v:.0f},000,000,000', W / 2, 480, 150, 'InterDisplay-Black.otf', RED, r(o, 227.6, 227.9), glow=10)
    txt(f, 'customers tried to pull out', W / 2, 610, 40, 'Inter-Medium.otf', WHITE, r(o, 226.2, 226.6))
    txt(f, 'IN ONE DAY.', W / 2, 760, 96, 'InterDisplay-Black.otf', WHITE, r(o, 229.9, 230.2), glow=6)
    source_tag(f, 'SOURCE: CALIFORNIA DFPI ORDER, 10 MARCH 2023 (FED REVIEW: \u201cOVER $40 BILLION\u201d)', a)
    return f

@scene(231.2, 239.5)
def thenNow(o, st):
    if o < 234.9:
        im = still('01-08_american-union-bank-run-1931_NARA_public-domain.jpg', bw=True)
        f = grade(kenburns(im, (o - 231.2) / 3.7, 1.0, 1.12, (.5, .5), (.45, .55)), bw=True, grain=9, vig=.7, warm=.05)
        txt(f, '1931', 1720, 140, 110, 'InterDisplay-Black.otf', WHITE, r(o, 231.4, 231.8), glow=4)
        txt(f, 'A queue outside a building', 1720, 230, 34, 'Inter-Medium.otf', WHITE, r(o, 233.0, 233.4), anchor='r')
        credit(f, 'American Union Bank, New York. National Archives (public domain)') if False else txt(f, 'American Union Bank, New York \u00b7 National Archives (public domain)', 1860, 1040, 20, 'Inter-Medium.otf', (200, 200, 200), .8, anchor='r')
        return f
    fr = vid(st, 'v', '01-07b_blank-phone-screen-dark_pexels-6611954.mp4', 10, 4.8)
    f = grade(fr, dark=.4, sat=.6, vig=.7)
    txt(f, '2023', 1720, 140, 110, 'InterDisplay-Black.otf', RED, r(o, 235.0, 235.3), glow=6)
    txt(f, 'On phones', 1720, 230, 34, 'Inter-Medium.otf', WHITE, r(o, 235.6, 236.0), anchor='r')
    a = r(o, 237.1, 237.4)
    txt(f, 'WEEKS', 760, 820, 90, 'InterDisplay-Black.otf', GREY, a)
    txt(f, '\u2192', 960, 820, 90, 'InterDisplay-Black.otf', WHITE, r(o, 238.3, 238.6))
    txt(f, 'HOURS', 1170, 820, 90, 'InterDisplay-Black.otf', RED, r(o, 238.6, 238.9), glow=8)
    return f

FD = '01-09_fdic-svb-closed-10mar2023_title.png'
@scene(239.5, 249.0)
def closed(o, st):
    if o < 243.9:
        f = bg_glow().copy(); t = o - 239.5
        doc_card(f, FD, (580, 400, 1730, 990), [(578, 443, 741, 478)], t, lambda t: (560, 220 + 230 * ease(ramp(t, 1.6, 2.4))), lambda t: 1.25 + .03 * t, [(2.6, 3.3)])
        source_tag(f, 'SOURCE: FDIC PRESS RELEASE, 10 MARCH 2023', r(o, 239.7, 240.1))
        return f
    im = still('00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg')
    f = grade(kenburns(im, (o - 243.9) / 5.1, 1.1, 1.25, (.5, .58), (.5, .62)), dark=.45, sat=.35, vig=.7)
    # stamp
    s = r(o, 243.95, 244.2)
    if s > 0:
        L = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle((10, 10, 890, 290), 20, outline=RED + (255,), width=16)
        d.text((450, 150), 'CLOSED', font=font('InterDisplay-Black.otf', 190), fill=RED + (255,), anchor='mm')
        L = L.rotate(8, expand=True, resample=Image.BICUBIC)
        sc = 1.6 - 0.6 * s
        L = L.resize((int(L.width * sc), int(L.height * sc)), Image.BICUBIC)
        put(f, L, W / 2, 420, s)
    txt(f, 'BIGGEST US BANK FAILURE SINCE 2008', W / 2, 800, 52, 'InterDisplay-Black.otf', WHITE, r(o, 244.8, 245.2), glow=4)
    credit(f, 'Photo: Minh Nguyen, CC BY-SA 4.0')
    return f

BARR = '01-10_fed-report-p1_barr-letter-textbook-001.png'
@scene(249.0, 257.2)
def barr(o, st):
    f = bg_glow().copy(); t = o - 249.0
    a = r(o, 249.2, 249.8)
    framed(f, '01-10_michael-barr-official-portrait-2022_public-domain.jpg', 400, 470, 560, a, 'Michael Barr', 'FED VICE CHAIR FOR SUPERVISION')
    # letter on the right: crop and draw as a card
    src = R.card_src(BARR, (150, 60, 1620, 900)).copy()
    p = eout(ramp(o, 254.5, 255.6))
    if p > 0:
        hl = Image.new('RGB', src.size, (255, 255, 255)); hd = ImageDraw.Draw(hl)
        hd.rectangle((710, 716, 710 + (1177 - 710) * p, 761), fill=HL)
        import numpy as np
        src = Image.fromarray((np.asarray(src).astype(np.uint16) * np.asarray(hl) // 255).astype(np.uint8))
    e = r(o, 250.0, 250.7)
    s = 0.6 + 0.02 * t / 8
    cw, ch = int(src.width * s), int(src.height * s)
    sc = src.resize((cw, ch), Image.BICUBIC)
    ox, oy = 730 + (1 - e) * 200, 200
    m = Image.new('L', (cw, ch), int(255 * e)); f.paste(sc, (int(ox), int(oy)), m)
    source_tag(f, 'SOURCE: MICHAEL S. BARR, COVER LETTER TO THE FED\u2019S SVB REVIEW, 28 APRIL 2023', a)
    return f

CN = '01-11_cnbc-becker-sold-3.6M-feb27_key-line.png'
@scene(257.2, 269.4)
def shares(o, st):
    f = bg_glow().copy()
    if o < 263.4:
        t = o - 257.2
        doc_card(f, CN, (400, 540, 1200, 840), [(18, 106, 785, 146), (18, 144, 752, 184)], t, lambda t: (400, 150), lambda t: 1.6 + .03 * t, [(5.3, 6.0), (6.0, 6.3)])
        txt(f, 'People were furious.', W / 2, 160, 50, 'InterDisplay-Bold.otf', RED, r(o, 258.8, 259.3))
        source_tag(f, 'SOURCE: CNBC, 14 MARCH 2023 (DATA: SMART INSIDER)', r(o, 257.4, 257.8))
        return f
    d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 263.4, 263.8)
    y = 560
    d.line((200, y, 1720, y), fill=(255, 255, 255, int(110 * a)), width=4)
    events = [(350, 'JANUARY', 'Trading plan filed', 268.4, GREY), (800, 'FEB 27', 'Becker sells $3.6M', 263.6, RED),
              (1250, 'MAR 8', '$1.8B loss announced', 264.6, WHITE), (1600, 'MAR 10', 'Bank closed', 265.4, WHITE)]
    for x, lab, sub, ts, col in events:
        e = r(o, ts, ts + .4)
        if e <= 0: continue
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=col + (int(255 * e),))
        txt(f, lab, x, y - 70, 48, 'InterDisplay-Bold.otf', col, e)
        txt(f, sub, x, y + 70, 30, 'Inter-Medium.otf', WHITE, e)
    b = r(o, 265.6, 266.0)
    if b > 0:
        d.line((800, y + 130, 1250, y + 130), fill=HL + (int(255 * b),), width=4)
        txt(f, '9 DAYS', 1025, y + 180, 56, 'InterDisplay-Black.otf', HL, b, glow=6)
    return f

@scene(269.4, 275.7)
def trapped(o, st):
    im = still('00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg')
    f = grade(kenburns(im, (o - 269.4) / 6.3, 1.25, 1.45, (.5, .62), (.5, .66)), dark=.6, sat=.2, vig=.75)
    txt(f, 'THE BANK WAS GONE.', W / 2, 300, 80, 'InterDisplay-Black.otf', WHITE, r(o, 269.6, 270.0))
    d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 271.2, 271.6)
    for i in range(7):  # bars of a cage
        x = 640 + i * 107
        d.rectangle((x, 450, x + 16, 820), fill=(200, 200, 210, int(255 * r(o, 274.4 + i * .05, 274.7 + i * .05))))
    for i in range(12):
        x = 690 + (i % 6) * 105; y = 560 + (i // 6) * 140
        d.ellipse((x - 40, y - 40, x + 40, y + 40), outline=GOLD + (int(255 * a),), width=6)
        d.text((x, y + 2), '$', font=font('InterDisplay-Black.otf', 44), fill=GOLD + (int(255 * a),), anchor='mm')
    txt(f, 'BILLIONS ABOVE THE INSURANCE LIMIT: TRAPPED', W / 2, 900, 40, 'Inter-Black.otf', RED, r(o, 274.5, 274.9), tracking=2)
    credit(f, 'Photo: Minh Nguyen, CC BY-SA 4.0')
    return f

CHAP = ['The Run', 'The Rescue', 'The Contagion', 'The Quiet Thief', 'The Flood', 'The Last Time America Broke']
@scene(275.7, 300)
def tracker(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 275.8, 276.2)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, 'Inter-Bold.otf', GOLD, a, anchor='l', tracking=5)
    coin(f, st, 400, 520, a, size=260)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        cur = i == 0
        col = RED if cur else GREY
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, 'Inter-Bold.otf', col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE if cur else (150, 156, 170), a, anchor='l')
    s = r(o, 277.0, 277.5)
    txt(f, 'TRAPPED INSIDE A FAILED BANK', 1150, 290, 30, 'Inter-Black.otf', RED, s, anchor='l', tracking=2)
    if s > 0:
        d = ImageDraw.Draw(f, 'RGBA'); d.line((708, 290, 748, 290), fill=RED + (255,), width=6)
    e = 1 - ramp(o, VEND + TAIL - 0.8, VEND + TAIL - 0.1)
    if e < 1: f = Image.blend(Image.new('RGB', (W, H)), f, e)
    return f

def frame_at(T, states):
    o = to_orig(T)
    for i, (a, b, fn) in enumerate(SC):
        if a <= o < b:
            return fn(o, states.setdefault(i, {}))
    return Image.new('RGB', (W, H))

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for o in [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]:
            frame_at(to_new(o), {}).save(f'{out}_{o:06.2f}.jpg', quality=85)
        sys.exit()
    n = int(round(TOTAL * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    states = {}
    for i in range(n):
        p.stdin.write(frame_at(i / FPS, states).tobytes())
        if i % 600 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()
    print('TOTAL', TOTAL)
