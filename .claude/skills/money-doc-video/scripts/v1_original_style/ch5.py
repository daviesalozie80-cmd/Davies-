#!/usr/bin/env python3
"""Chapter 5: The Flood. Scenes are defined in ORIGINAL voiceover time."""
import os
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, coin, GREEN, CHAP
from ch2 import dc, card_ch, source_tag
from ch3 import PL, mapbg, place, arc

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
V0 = 556.85
LEAD = 3.0
GAPS = [(562.45, .5), (573.72, .6), (584.88, .5), (602.45, .6), (615.72, .4), (633.7, .5), (647.4, .6), (658.32, .7)]
VEND = 666.95
TAIL = 3.0

def to_new(o): return o - V0 + LEAD + sum(g for a, g in GAPS if o >= a)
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

BOLD, BLACK, DBLACK, MED = 'Inter-Bold.otf', 'Inter-Black.otf', 'InterDisplay-Black.otf', 'Inter-Medium.otf'

def zoomfr(fr, z, cx=.5, cy=.5):
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    return fr.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)

def badge(f, x, y, sym, col, a, size=150, sub=None):
    if a <= 0: return
    d = ImageDraw.Draw(f, 'RGBA'); s = size / 2
    d.ellipse((x - s, y - s, x + s, y + s), fill=(20, 22, 30, int(240 * a)), outline=col + (int(255 * a),), width=6)
    txt(f, sym, x, y + 4, int(size * .55), DBLACK, col, a)
    if sub: txt(f, sub, x, y + s + 40, 28, BLACK, col, a, tracking=4)

def dark_dc(f, name, box, hls, t, hlt, zoom, focus):
    """doc card for dark-theme screenshots: highlight tints the background, text stays bright"""
    src = Image.open(C + name).convert('RGB').crop(box)
    arr = np.asarray(src).astype(np.float32)
    m = np.zeros(arr.shape[:2], np.float32)
    for (x0, y0, x1, y1), (ta, tb) in zip(hls, hlt):
        p = eout(ramp(t, ta, tb))
        if p > 0: m[y0:y1, x0:int(x0 + (x1 - x0) * p)] = 1
    lum = arr.mean(2) / 255
    a = (m * .55 * (1 - lum))[..., None]
    arr = arr * (1 - a) + np.array(HL, np.float32) * a
    sc = Image.fromarray(arr.astype(np.uint8))
    s = zoom; fx, fy = focus
    cw, ch = int(sc.width * s), int(sc.height * s)
    sc = sc.resize((cw, ch), Image.BICUBIC)
    ox, oy = W / 2 - fx * s, H / 2 - fy * s
    e = eout(ramp(t, 0, .6)); oy += (1 - e) * 120
    sh = Image.new('RGBA', (cw + 120, ch + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60, 70, cw + 60, ch + 70), fill=(0, 0, 0, 200)); sh = sh.filter(ImageFilter.GaussianBlur(28))
    put(f, sh, ox - 60, oy - 60, e, 'tl')
    d = ImageDraw.Draw(f, 'RGBA'); d.rectangle((ox - 3, oy - 3, ox + cw + 2, oy + ch + 2), outline=(90, 96, 110, int(255 * e)), width=3)
    f.paste(sc, (int(ox), int(oy)), Image.new('L', (cw, ch), int(255 * e)))

# ================= SCENES =================
@scene(553.85, 556.9)
def card(o, st): return card_ch(o, 553.85, 5, 'THE FLOOD')

@scene(556.9, 560.6)
def reserves(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 556.95, 557.4)
    cx, cy, rr = 560, 540, 260
    p = ease(ramp(o, 557.1, 558.6)) * .568
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(50, 54, 66, int(255 * a)), width=44)
    if p > 0: d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -90, -90 + 360 * p, fill=GOLD + (255,), width=44)
    txt(f, 'US$', cx, cy, 120, DBLACK, WHITE, a)
    txt(f, 'ALMOST', 1360, 380, 40, BOLD, GREY, a, tracking=8)
    txt(f, '57%', 1360, 470, 120, DBLACK, GOLD, r(o, 557.4, 557.8), glow=8)
    txt(f, 'of the money the world\u2019s', 1360, 590, 40, MED, WHITE, r(o, 558.5, 558.9))
    txt(f, 'central banks keep in reserve', 1360, 645, 40, MED, WHITE, r(o, 559.4, 559.8))
    txt(f, 'IS IN US DOLLARS', 1360, 750, 50, DBLACK, HL, r(o, 560.0, 560.3), tracking=3)
    return f

CF = '05-00_coferdata-usd-56.33pct-reserves-Q3-2026_source-IMF-COFER.png'
@scene(560.6, 562.55)
def cofer(o, st):
    f = bg_glow().copy(); t = o - 560.6
    dark_dc(f, CF, (0, 150, 720, 400), [(14, 130, 122, 180), (356, 130, 470, 180)], t, [(.3, .8), (.9, 1.3)], 2.1, (360, 125))
    source_tag(f, 'SOURCE: IMF COFER DATA, VIA COFERDATA.COM', r(o, 560.65, 561.0))
    txt(f, 'US DOLLAR SHARE OF WORLD RESERVES:  56.8% (Q2 2026)  \u2192  56.3% (Q3 2026)', W / 2, 920, 34, BLACK, HL, r(o, 561.0, 561.4), tracking=2)
    return f

SHIP = '05-01_container-ship-at-sea_pexels-16259036.mp4'
@scene(562.55, 567.6)
def ship(o, st):
    fr = vid(st, 'v', SHIP, 0.5, 5.6)
    f = grade(zoomfr(fr, 1.25 + .15 * ramp(o, 562.55, 567.6), .3, .48), dark=.3, sat=.85, vig=.75)
    for wd, ts, x in [('OIL.', 562.65, 560), ('LOANS.', 563.33, 960), ('IMPORTS.', 564.09, 1380)]:
        txt(f, wd, x, 780, 76, DBLACK, WHITE, r(o, ts, ts + .2), glow=6)
    txt(f, 'WORLD TRADE RUNS ON THE DOLLAR', W / 2, 900, 54, DBLACK, HL, r(o, 565.8, 566.2), glow=6, tracking=2)
    return f

@scene(567.6, 573.75)
def expect(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 567.65, 568.0)
    coin(f, st, W / 2, 560, a, size=240)
    txt(f, 'WHEN AMERICA PANICS\u2026', W / 2, 160, 56, DBLACK, WHITE, r(o, 568.9, 569.3))
    inward = o >= 572.5
    po = ease(ramp(o, 570.7, 571.6)); pi = ease(ramp(o, 572.5, 573.2))
    for k in range(10):
        th = k * 2 * math.pi / 10
        if not inward and po > 0:
            r0, r1, col, al = 200, 200 + 260 * po, GREY, po
        elif inward:
            r0, r1, col, al = 470, 470 - 230 * pi, GOLD, pi
        else: continue
        x0, y0 = W / 2 + r0 * math.cos(th), 560 + r0 * math.sin(th) * .8
        x1, y1 = W / 2 + r1 * math.cos(th), 560 + r1 * math.sin(th) * .8
        d.line((x0, y0, x1, y1), fill=col + (int(255 * al),), width=10)
        hx, hy = math.cos(th), math.sin(th) * .8
        n = math.hypot(hx, hy); hx, hy = hx / n, hy / n
        sg = 1 if not inward else -1
        tipx, tipy = x1, y1
        d.polygon([(tipx + sg * hx * 26, tipy + sg * hy * 26), (tipx - hy * 16, tipy + hx * 16), (tipx + hy * 16, tipy - hx * 16)], fill=col + (int(255 * al),))
    txt(f, 'you\u2019d expect the world to run away from the dollar', W / 2, 960, 40, MED, GREY, r(o, 570.3, 570.7) * (1 - ramp(o, 572.3, 572.5)))
    txt(f, 'IT DOES THE OPPOSITE.', W / 2, 960, 70, DBLACK, GOLD, r(o, 572.5, 572.8), glow=8)
    return f

LB = '05-02_lehman-brothers-hq-times-square_DavidShankbone_CC-BY-SA-3.0.jpg'
@scene(573.75, 577.45)
def lehman(o, st):
    im = still(LB).crop((0, 300, 1500, 1500 * 9 // 16 + 300))   # upper building, no shop fronts
    f = grade(kenburns(im, (o - 573.75) / 3.7, 1.0, 1.12, (.55, .6), (.6, .5)), dark=.45, sat=.7, vig=.8)
    txt(f, '2008', 360, 360, 170, DBLACK, WHITE, r(o, 573.85, 574.2), glow=10)
    txt(f, 'THE FINANCIAL CRISIS', 360, 500, 40, BLACK, WHITE, r(o, 575.1, 575.5), tracking=3)
    txt(f, 'BEGAN IN AMERICA', 360, 555, 40, BLACK, RED, r(o, 576.2, 576.5), tracking=3)
    lower_third(f, 'Lehman Brothers headquarters', 'NEW YORK (PHOTOGRAPHED 2007)', o, 574.4)
    credit(f, 'Photo: David Shankbone, CC BY-SA 3.0')
    return f

PL.update({'NY': (430, 520, 'NEW YORK'), 'LON': (1060, 330, 'LONDON'), 'TOK': (1690, 430, 'TOKYO'),
           'CAI': (1240, 520, 'CAIRO'), 'ACC': (1000, 680, 'ACCRA')})
SRC = [(1060, 330), (1240, 520), (1690, 430), (1000, 680), (1500, 720), (1350, 300), (780, 780)]
@scene(577.45, 584.95)
def bonds(o, st):
    f = bg_glow().copy()
    d = mapbg(f, 1)
    for k, (x, y) in enumerate(SRC):
        PL['S%d' % k] = (x, y, '')
        p = ease(ramp(o, 578.0 + k * .25, 579.4 + k * .25))
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(170, 176, 190, int(255 * r(o, 577.6, 578.0))))
        if p > 0: arc(d, 'S%d' % k, 'US', p, col=GOLD, h=110)
    place(f, d, 'US', 1, GOLD, 'US GOVERNMENT BONDS' if o > 580.3 else None, pulse=(o * .9) % 1)
    txt(f, 'INVESTORS ALL OVER THE WORLD', W / 2, 140, 50, DBLACK, WHITE, r(o, 577.8, 578.2))
    txt(f, 'RUSHED IN', W / 2, 215, 50, DBLACK, GOLD, r(o, 579.3, 579.6))
    txt(f, '\u201cTHE SAFEST PLACE ON EARTH\u201d', W / 2, 960, 56, DBLACK, HL, r(o, 583.3, 583.7), glow=6)
    return f

def tank(f, d, x, y, w, h, lvl, col, a, label, lsize=60):
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 18, outline=(120, 126, 140, int(255 * a)), width=4)
    top = y + h / 2 - 8 - (h - 16) * lvl
    if lvl > 0: d.rounded_rectangle((x - w / 2 + 8, top, x + w / 2 - 8, y + h / 2 - 8), 12, fill=col + (int(220 * a),))
    txt(f, label, x, y - h / 2 - 50, lsize, DBLACK, col, a)

@scene(584.95, 592.6)
def flood(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 585.0, 585.4)
    txt(f, 'FRIGHTENED MONEY DOESN\u2019T FLEE THE DOLLAR', W / 2, 140, 46, DBLACK, WHITE, a, tracking=1)
    txt(f, 'IT FLOODS INTO IT.', W / 2, 215, 60, DBLACK, GOLD, r(o, 587.5, 587.8), glow=6)
    up = ease(ramp(o, 587.6, 591.8)); dn = ease(ramp(o, 589.0, 592.3))
    tank(f, d, W / 2, 620, 300, 460, .35 + .6 * up, GOLD, a, '$', 80)
    sides = [('\u20ac', 300, 560), ('\u00a3', 560, 700), ('\u00a5', 1360, 700), ('\u20b5', 1620, 560)]
    for sym, x, y in sides:
        tank(f, d, x, y, 150, 230, .8 - .55 * dn, (150, 156, 170), a, sym, 54)
        if o > 587.6:   # streams flowing toward the dollar
            for k in range(4):
                ph = ((o - 587.6) * .9 + k / 4) % 1
                px = x + (W / 2 - 150 * (1 if x < W / 2 else -1) - x) * ph
                py = y - 60 - math.sin(ph * math.pi) * 70
                d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=GOLD + (int(230 * math.sin(ph * math.pi) * min(1, o - 587.6)),))
    txt(f, 'AND DRAINS OUT OF EVERYWHERE ELSE', W / 2, 980, 44, BLACK, RED, r(o, 590.8, 591.2), tracking=3)
    return f

@scene(592.6, 602.5)
def brutal(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'FOR COUNTRIES THAT BORROW AND BUY IN DOLLARS', W / 2, 170, 46, DBLACK, WHITE, r(o, 592.65, 593.1), tracking=1)
    txt(f, 'THAT\u2019S BRUTAL.', W / 2, 300, 110, DBLACK, RED, r(o, 595.3, 595.6), glow=10)
    a = r(o, 596.2, 596.6)
    txt(f, 'THEIR OWN CURRENCIES WEAKEN', W / 2, 450, 40, BLACK, GREY, a, tracking=4)
    for i, (nm, ts) in enumerate([('FUEL', 599.35), ('MEDICINE', 599.9), ('FOOD', 600.6)]):
        e = r(o, ts, ts + .3); x = 560 + i * 400
        if e <= 0: continue
        d.rounded_rectangle((x - 170, 560, x + 170, 800), 22, fill=(24, 27, 36, int(245 * e)), outline=(80, 86, 100, int(255 * e)), width=3)
        txt(f, nm, x, 630, 46, DBLACK, WHITE, e)
        q = ease(ramp(o, ts + .3, ts + 1.2))
        txt(f, '\u2191', x, 730 - 25 * q, 80, DBLACK, RED, e)
    txt(f, 'everything they import gets more expensive', W / 2, 900, 40, MED, WHITE, r(o, 601.1, 601.6))
    return f

@scene(602.5, 609.7)
def y2022(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'WE\u2019VE WATCHED IT HAPPEN', W / 2, 170, 44, BLACK, GREY, r(o, 602.6, 603.0), tracking=6)
    txt(f, '2022', W / 2, 330, 190, DBLACK, WHITE, r(o, 604.2, 604.6), glow=10)
    p = ease(ramp(o, 605.6, 607.4))
    if p > 0:
        pts = [(460 + 1000 * s / 40, 760 - 230 * (s / 40) ** 1.3 + 14 * math.sin(s * 1.7)) for s in range(int(40 * p) + 1)]
        if len(pts) > 1: d.line(pts, fill=GREEN + (255,), width=8)
        txt(f, 'THE DOLLAR SURGED', 460, 820, 34, BLACK, GREEN, r(o, 606.0, 606.3), anchor='l', tracking=3)
    txt(f, 'even the world\u2019s richest countries felt it', W / 2, 960, 40, MED, WHITE, r(o, 607.4, 607.9))
    return f

def badge_doc(f, o, t0, name, box, hls, hlt, zoom, focus, sym, when, src, bx=200):
    t = o - t0
    dc(f, name, box, hls, t, hlt, zoom=zoom, focus=focus, drift=.012)
    a = r(o, t0 + .1, t0 + .4)
    badge(f, bx, 900, sym, HL, a, 170)
    txt(f, when, bx + 130, 900, 40, BLACK, HL, a, anchor='l', tracking=5)
    source_tag(f, src, a)

EU = '05-03_intlbanker-euro-parity-first-time-20-years_15jul2022.png'
@scene(609.7, 615.75)
def euro(o, st):
    f = bg_glow().copy()
    badge_doc(f, o, 609.7, EU, (0, 330, 995, 574), [(436, 208, 558, 236), (26, 103, 970, 152), (398, 153, 594, 199)],
              [(.3, .9), (2.0, 3.6), (4.6, 5.4)], 1.6, lambda t: (497, 130), '\u20ac', 'JULY 2022',
              'SOURCE: INTERNATIONAL BANKER, 15 JULY 2022')
    f2 = f
    txt(f2, '\u20ac1 = $1', W / 2, 200, 90, DBLACK, WHITE, r(o, 612.4, 612.8), glow=6)
    return f2

WS = '05-03_wsj-pound-record-low-vs-dollar_26sep2022.png'
@scene(615.75, 620.65)
def pound(o, st):
    f = bg_glow().copy(); t = o - 615.75
    dc(f, WS, (0, 140, 820, 910), [(18, 8, 288, 34), (18, 38, 728, 92), (18, 92, 132, 142)], t,
       [(.3, .8), (1.9, 3.1), (3.1, 3.6)], zoom=1.05, focus=lambda t: (410, 385), drift=.012)
    a = r(o, 615.85, 616.15)
    badge(f, 300, 540, '\u00a3', HL, a, 190, 'POUND')
    txt(f, 'SEPT 2022', 300, 710, 36, BLACK, HL, a, tracking=5)
    txt(f, 'LOWEST LEVEL EVER', 1620, 540, 40, BLACK, RED, r(o, 618.4, 618.7), tracking=3)
    txt(f, 'AGAINST THE DOLLAR', 1620, 595, 40, BLACK, RED, r(o, 619.5, 619.8), tracking=3)
    source_tag(f, 'SOURCE: THE WALL STREET JOURNAL, 26 SEPTEMBER 2022', a)
    return f

YN = '05-03_cnbc-yen-weakest-in-32-years_25oct2022.png'
@scene(620.65, 625.35)
def yen(o, st):
    f = bg_glow().copy()
    badge_doc(f, o, 620.65, YN, (0, 280, 1200, 665), [(18, 5, 388, 27), (452, 350, 854, 378)], [(.3, .9), (2.9, 4.0)],
              1.3, lambda t: (600, 205), '\u00a5', 'OCT 2022', 'SOURCE: CNBC, 25 OCTOBER 2022')
    return f

@scene(625.35, 628.35)
def poorer(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    txt(f, 'FOR POORER COUNTRIES', W / 2, 420, 70, DBLACK, WHITE, r(o, 625.45, 625.8))
    txt(f, 'IT WAS FAR WORSE.', W / 2, 560, 110, DBLACK, RED, r(o, 627.2, 627.5), glow=10)
    return f

GH = '05-04_thecable-ghana-cedi-worlds-worst-performing_17oct2022.png'
EG = '05-04_cnbc-egypt-pound-worst-performing-lost-half-2022_4apr2023.png'
@scene(628.35, 633.75)
def ghegy(o, st):
    f = bg_glow().copy()
    if o < 630.45:
        badge_doc(f, o, 628.35, GH, (0, 0, 1335, 222), [(14, 35, 1282, 92), (14, 95, 662, 150), (163, 188, 382, 214)],
                  [(.4, 1.4), (1.4, 1.9), (.2, .6)], 1.2, lambda t: (667, 111), '\u20b5', 'GHANA', 'SOURCE: THECABLE, 17 OCTOBER 2022')
        return f
    badge_doc(f, o, 630.45, EG, (0, 0, 1130, 560), [(8, 268, 372, 292), (508, 522, 852, 552)], [(.2, .6), (1.0, 2.0)],
              1.15, lambda t: (565, 280), 'E\u00a3', 'EGYPT', 'SOURCE: CNBC, 4 APRIL 2023')
    txt(f, 'TWO OF THE WORST-PERFORMING CURRENCIES IN THE WORLD', W / 2, 150, 36, BLACK, RED, r(o, 631.5, 631.9), tracking=2)
    return f

DW = '05-04_dw-kenya-dollar-shortage_17mar2023.png'
@scene(633.75, 637.85)
def kenya(o, st):
    f = bg_glow().copy(); t = o - 633.75
    for nm, x, ts in [('KENYA', 560, 633.85), ('EGYPT', 960, 634.6), ('GHANA', 1360, 635.45)]:
        txt(f, nm, x, 200, 70, DBLACK, WHITE, r(o, ts, ts + .25))
    txt(f, 'ALL RAN SHORT OF DOLLARS', W / 2, 300, 50, DBLACK, RED, r(o, 636.0, 636.35), glow=6, tracking=3)
    dark_dc(f, DW, (0, 0, 1140, 220), [(160, 42, 458, 90), (12, 118, 118, 142)], t, [(2.4, 3.2), (.4, .8)], 1.35, (570, 30))
    source_tag(f, 'SOURCE: DW, 17 MARCH 2023', r(o, 633.8, 634.2))
    return f

AER = '05-05_market-aerial-drone_pexels-13005129.mp4'
@scene(637.85, 641.95)
def family(o, st):
    fr = vid(st, 'v', AER, 1.0, 4.3)
    f = grade(zoomfr(fr, 1.05 + .08 * ramp(o, 637.85, 641.95)), dark=.35, sat=.85, vig=.75)
    txt(f, 'FOR A FAMILY IN CAIRO OR ACCRA', W / 2, 180, 56, DBLACK, WHITE, r(o, 638.3, 638.7), glow=6)
    txt(f, 'THIS ISN\u2019T A LINE ON A CHART', W / 2, 900, 56, DBLACK, HL, r(o, 640.3, 640.7), glow=6)
    return f

STR = '05-05_market-street-shoppers_pexels-13684863.mp4'
VEG = '05-05_street-vegetable-stall_pexels-15191692.mp4'
@scene(641.95, 647.45)
def prices(o, st):
    if o < 645.1:
        fr = vid(st, 'v', STR, 0.2, 3.4)
        f = grade(fr, dark=.4, sat=.85, vig=.75)
        txt(f, 'THE PRICE OF BREAD AND FUEL', W / 2, 820, 60, DBLACK, WHITE, r(o, 642.4, 642.8), glow=6)
        txt(f, '\u2191 CLIMBING EVERY MONTH', W / 2, 920, 54, DBLACK, RED, r(o, 644.0, 644.3), glow=6)
        return f
    fr = vid(st, 'v2', VEG, 1.0, 2.6)
    f = grade(zoomfr(fr, 1.7, .42, .82), dark=.4, sat=.85, vig=.75)
    txt(f, 'WHILE WAGES', W / 2, 380, 70, DBLACK, WHITE, r(o, 645.15, 645.5), glow=6)
    txt(f, 'STAY EXACTLY THE SAME', W / 2, 490, 70, DBLACK, HL, r(o, 646.2, 646.5), glow=8)
    return f

@scene(647.45, 658.4)
def shock(o, st):
    f = bg_glow().copy(); d = mapbg(f, 1)
    a = r(o, 647.5, 647.9)
    txt(f, 'IF AMERICA\u2019S ECONOMY COLLAPSED\u2026', W / 2, 140, 50, DBLACK, WHITE, a)
    place(f, d, 'NY', a, GREEN, 'OUR DOLLAR: SAFE' if o > 650.5 else None)
    if o > 649.8: coin(f, st, 430, 360, r(o, 649.8, 650.2), size=130)
    for k, ts in [('LON', 653.2), ('TOK', 653.75), ('CAI', 654.4), ('ACC', 655.15)]:
        p = ease(ramp(o, ts - .5, ts))
        if p > 0: arc(d, 'NY', k, p, col=RED, h=140 if k != 'ACC' else 60)
        place(f, d, k, r(o, ts - .1, ts + .15), RED, pulse=((o - ts) * .9) % 1 if o > ts else 0)
    txt(f, 'THE SHOCK WOULD LAND HERE', 1300, 230, 34, BLACK, RED, r(o, 652.2, 652.6), tracking=3)
    txt(f, 'sometimes even harder than in America itself', W / 2, 980, 42, MED, WHITE, r(o, 655.7, 656.2))
    return f

@scene(658.4, 680)
def bridge(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < 664.35:
        txt(f, 'EVERYTHING WE\u2019VE SEEN SO FAR', W / 2, 200, 46, BLACK, GREY, r(o, 658.5, 658.9), tracking=6)
        for i, (nm, ts) in enumerate([('THE RUNS', 660.5), ('THE RESCUES', 661.25), ('THE INFLATION', 662.15)]):
            e = r(o, ts, ts + .25)
            txt(f, '\u2713  ' + nm, W / 2, 360 + i * 110, 70, DBLACK, WHITE, e)
        txt(f, 'AMERICA SURVIVED.', W / 2, 800, 90, DBLACK, GREEN, r(o, 662.9, 663.3), glow=8)
        return f
    if o < VEND:
        f = Image.new('RGB', (W, H), (8, 9, 13))
        txt(f, 'BUT THERE WAS ONE TIME', W / 2, 440, 80, DBLACK, WHITE, r(o, 664.4, 664.8))
        txt(f, 'THE PROMISE DIDN\u2019T HOLD.', W / 2, 590, 110, DBLACK, RED, r(o, 665.7, 666.0), glow=10)
        return f
    a = r(o, VEND, VEND + .4)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, BOLD, GOLD, a, anchor='l', tracking=5)
    coin(f, st, 400, 520, a, size=260)
    nxt = r(o, VEND + .7, VEND + 1.2)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        col = GREEN if i < 5 else tuple(int(GREY[k] + (HL[k] - GREY[k]) * nxt) for k in range(3))
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, BOLD, col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE if i < 5 or nxt > .5 else (150, 156, 170), a, anchor='l')
    txt(f, 'SAFE. THE WORLD FELT IT.', 1250, 690, 28, BLACK, GREEN, a, anchor='l', tracking=3)
    txt(f, 'NEXT', 1480, 790, 28, BLACK, HL, nxt, anchor='l', tracking=3)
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
