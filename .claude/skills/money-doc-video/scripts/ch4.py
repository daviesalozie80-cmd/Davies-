#!/usr/bin/env python3
"""Chapter 4: The Quiet Thief. Scenes are defined in ORIGINAL voiceover time."""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    doc_card, lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, coin, GREEN, CHAP
from ch2 import dc, card_ch, source_tag, person
from ch3 import PL, mapbg, place, arc

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
V0 = 457.0
LEAD = 3.0
GAPS = [(462.72, 0.6), (470.65, 0.4), (488.45, 0.9), (503.2, 0.5), (519.45, 0.6), (532.65, 0.8), (549.65, 0.6)]
VEND = 556.9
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

GR = '04-02_couple-grocery-shopping_pexels-4121625.mp4'
BOLD, BLACK, DBLACK, MED = 'Inter-Bold.otf', 'Inter-Black.otf', 'InterDisplay-Black.otf', 'Inter-Medium.otf'

def acct(f, a, val='$10,000.00', y=470, col=WHITE):
    """a simple account-balance panel"""
    if a <= 0: return
    d = ImageDraw.Draw(f, 'RGBA')
    d.rounded_rectangle((W / 2 - 430, y - 150, W / 2 + 430, y + 150), 28, fill=(24, 27, 36, int(245 * a)),
                        outline=(80, 86, 100, int(255 * a)), width=3)
    txt(f, 'YOUR ACCOUNT', W / 2 - 370, y - 95, 26, BOLD, GREY, a, anchor='l', tracking=5)
    txt(f, 'BALANCE', W / 2 + 370, y - 95, 26, BOLD, GREY, a, anchor='r', tracking=5)
    txt(f, val, W / 2, y + 25, 130, DBLACK, col, a)

def coin_img(st, size=300):
    coin(Image.new('RGB', (8, 8)), st, 0, 0, 0, size)   # builds cache only
    return st[('coin', size)]

# ================= SCENES =================
@scene(454.0, 457.05)
def card(o, st): return card_ch(o, 454.0, 4, 'THE QUIET THIEF')

@scene(457.05, 461.4)
def number(o, st):
    f = bg_glow().copy()
    txt(f, 'THE GOVERNMENT CAN PROTECT', W / 2, 170, 46, DBLACK, WHITE, r(o, 457.2, 457.6), tracking=2)
    txt(f, 'THE NUMBER IN YOUR ACCOUNT', W / 2, 235, 46, DBLACK, GOLD, r(o, 458.6, 459.0), tracking=2)
    acct(f, r(o, 457.3, 457.8))
    e = r(o, 458.2, 458.5)
    txt(f, '\u2713 INSURED', W / 2, 700, 40, BLACK, GREEN, e, tracking=6)
    txt(f, 'WHAT IT CAN\u2019T PROTECT\u2026', W / 2, 880, 54, DBLACK, RED, r(o, 460.1, 460.5), glow=6)
    return f

@scene(461.4, 462.85)
def buys(o, st):
    fr = vid(st, 'v', GR, 8.0, 2.4)
    f = grade(fr, dark=.45, sat=.8, vig=.8)
    txt(f, 'WHAT THAT NUMBER', W / 2, 430, 90, DBLACK, WHITE, r(o, 461.45, 461.75), glow=6)
    txt(f, 'BUYS.', W / 2, 580, 150, DBLACK, HL, r(o, 462.2, 462.4), glow=10)
    return f

B1 = '04-01_bls-cpi-9.1pct-june2022_title-chart.png'
@scene(462.85, 470.7)
def bls22(o, st):
    f = bg_glow().copy(); t = o - 462.85
    dc(f, B1, (300, 115, 1600, 700), [(18, 65, 140, 92), (232, 13, 426, 45), (822, 13, 1178, 45)], t,
       [(.3, .9), (3.6, 4.7), (5.6, 7.3)], zoom=1.4, focus=lambda t: (650, 300 - 40 * ease(ramp(t, 0, 7))), drift=.012)
    source_tag(f, 'SOURCE: US BUREAU OF LABOR STATISTICS, 18 JULY 2022', r(o, 462.9, 463.3))
    return f

@scene(470.7, 479.75)
def safe(o, st):
    f = bg_glow().copy()
    txt(f, 'IF YOU HAD $10,000 IN 2022\u2026', W / 2, 150, 46, DBLACK, WHITE, r(o, 470.8, 471.2), tracking=2)
    acct(f, r(o, 471.2, 471.7), y=400)
    for i, (s, ts) in enumerate([('PERFECTLY SAFE', 473.3), ('FULLY INSURED', 473.75), ('NOTHING HAPPENED TO IT', 475.85),
                                 ('NO BANK FAILED', 477.4), ('NO ONE TOOK A CENT', 478.6)]):
        e = r(o, ts, ts + .25)
        x = 560 if i < 3 else 1180
        y = 660 + (i if i < 3 else i - 3) * 80
        txt(f, '\u2713  ' + s, x, y, 36, BLACK, GREEN, e, anchor='l', tracking=2)
    return f

@scene(479.75, 485.7)
def smaller(o, st):
    fr = vid(st, 'v', GR, 0.4, 6.4)
    f = grade(fr, dark=.62, sat=.6, vig=.85)
    txt(f, 'A YEAR LATER, YOUR', W / 2, 200, 44, BOLD, GREY, r(o, 480.1, 480.5), tracking=6)
    txt(f, '$10,000', W / 2, 330, 150, DBLACK, WHITE, r(o, 481.4, 481.8), glow=8)
    txt(f, 'BOUGHT ROUGHLY WHAT', W / 2, 500, 44, BOLD, GREY, r(o, 482.7, 483.1), tracking=6)
    e = r(o, 483.6, 483.9)
    v = int(10000 - 800 * ease(ramp(o, 483.7, 484.7)))
    txt(f, f'${v:,}', W / 2, 640, 150, DBLACK, HL, e, glow=10)
    txt(f, 'USED TO', W / 2, 800, 44, BOLD, GREY, r(o, 485.1, 485.4), tracking=6)
    return f

@scene(485.7, 488.5)
def shrink(o, st):
    f = bg_glow().copy()
    ci = coin_img(st, 300)
    s = 1 - .35 * ease(ramp(o, 487.6, 488.4))
    cs = ci.resize((int(ci.width * s), int(ci.height * s)), Image.LANCZOS)
    put(f, cs, 700, 440, r(o, 485.75, 486.1))
    txt(f, 'OUR DOLLAR SURVIVED IT.', 700, 760, 66, DBLACK, GREEN, r(o, 486.0, 486.4))
    txt(f, 'IT JUST GOT SMALLER.', 700, 870, 66, DBLACK, RED, r(o, 487.6, 487.9), glow=6)
    R.dollar_tracker(f, 1300, 250, r(o, 485.9, 486.4), 100 - 8.34 * ease(ramp(o, 486.5, 488.0)), 'PRICES  +9.1%  IN ONE YEAR', 'JUNE 2021 \u2192 JUNE 2022', o)
    source_tag(f, 'SOURCE: US BLS, CPI 12-MONTH CHANGE TO JUNE 2022 (9.1%).  $100 \u00f7 1.091 = $91.66', r(o, 486.0, 486.4))
    return f

@scene(488.5, 493.35)
def inflation(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    txt(f, 'INFLATION', W / 2, 470, 210, DBLACK, GOLD, r(o, 488.9, 489.2), glow=14, tracking=8)
    txt(f, 'the most likely way an American crisis', W / 2, 680, 44, MED, WHITE, r(o, 490.2, 490.7))
    txt(f, 'would reach your money', W / 2, 745, 44, MED, WHITE, r(o, 491.9, 492.4))
    return f

@scene(493.35, 503.25)
def leak(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < 499.3:
        txt(f, 'A COUNTRY THAT PRINTS ITS OWN CURRENCY', W / 2, 200, 46, DBLACK, WHITE, r(o, 493.45, 493.9), tracking=2)
        txt(f, 'almost never needs to', W / 2, 330, 40, MED, GREY, r(o, 495.5, 495.9))
        e = r(o, 496.6, 496.9)
        txt(f, 'FREEZE YOUR ACCOUNT', W / 2, 520, 110, DBLACK, WHITE, e, glow=4)
        x = r(o, 497.9, 498.2)
        if x > 0:
            w = font(DBLACK, 110).getlength('FREEZE YOUR ACCOUNT')
            d.line((W / 2 - w / 2 - 20, 525, W / 2 - w / 2 - 20 + (w + 40) * x, 525), fill=RED + (255,), width=14)
        txt(f, 'IT DOESN\u2019T HAVE TO.', W / 2, 760, 64, DBLACK, RED, r(o, 497.95, 498.3), glow=6)
        return f
    # a tank of value, draining slowly through a leak
    a = r(o, 499.3, 499.7)
    x0, y0, x1, y1 = W / 2 - 180, 250, W / 2 + 180, 800
    lvl = 1 - .38 * ease(ramp(o, 499.8, 503.25))
    d.rounded_rectangle((x0, y0, x1, y1), 24, outline=(120, 126, 140, int(255 * a)), width=5)
    top = y1 - 10 - (y1 - y0 - 20) * lvl
    d.rounded_rectangle((x0 + 10, top, x1 - 10, y1 - 10), 16, fill=GOLD + (int(230 * a),))
    txt(f, 'VALUE', W / 2, y1 - 80, 40, BLACK, (40, 30, 0), a, tracking=8)
    for k in range(6):   # drips from a hole at the bottom
        ph = ((o - 499.8) * 1.1 + k / 6) % 1
        if o < 499.8: break
        yy = y1 + 10 + ph * 220
        d.ellipse((W / 2 - 9, yy - 12, W / 2 + 9, yy + 12), fill=GOLD + (int(220 * a * (1 - ph)),))
    txt(f, 'IT LETS THE VALUE', 420, 470, 54, DBLACK, WHITE, r(o, 499.5, 499.9))
    txt(f, 'LEAK OUT SLOWLY', 420, 545, 54, DBLACK, GOLD, r(o, 500.2, 500.6))
    txt(f, 'AND IT', 1500, 470, 54, DBLACK, WHITE, r(o, 501.8, 502.1))
    txt(f, 'HASN\u2019T STOPPED.', 1500, 545, 54, DBLACK, RED, r(o, 502.3, 502.6), glow=6)
    return f

B2 = '04-03_bls-cpi-sept2026-3.7pct_release-14oct2026.png'
@scene(503.25, 509.75)
def bls26(o, st):
    f = bg_glow().copy(); t = o - 503.25
    foc = lambda t: (600, 200 + 200 * ease(ramp(t, 1.4, 3.6)))
    dc(f, B2, (0, 300, 1200, 900), [(14, 192, 378, 218), (290, 278, 494, 302), (14, 512, 702, 536)], t,
       [(.3, 1.2), (4.6, 5.6), (5.6, 6.4)], zoom=1.5, focus=foc, drift=.0)
    source_tag(f, 'SOURCE: US BUREAU OF LABOR STATISTICS, CPI NEWS RELEASE, 14 OCTOBER 2026', r(o, 503.3, 503.7))
    return f

@scene(509.75, 516.3)
def where(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'SO WHERE DOES THE LOST VALUE GO?', W / 2, 200, 56, DBLACK, WHITE, r(o, 509.85, 510.3))
    txt(f, 'TO ANYONE WHO OWES MONEY.', W / 2, 310, 56, DBLACK, GOLD, r(o, 512.2, 512.6), glow=6)
    a = r(o, 513.6, 514.0)
    if a > 0:
        p = ease(ramp(o, 514.6, 515.8))
        w = 1000 * (1 - .35 * p)
        txt(f, 'OLD DEBT', W / 2 - 500, 520, 30, BOLD, GREY, a, anchor='l', tracking=5)
        d.rounded_rectangle((W / 2 - 500, 560, W / 2 - 500 + w, 680), 14, fill=RED + (int(230 * a),))
        if p > 0:
            d.rounded_rectangle((W / 2 - 500 + w, 560, W / 2 + 500, 680), 14, outline=(120, 126, 140, int(200 * p)), width=3)
    txt(f, 'INFLATION MAKES OLD DEBTS SMALLER', W / 2, 800, 40, BLACK, WHITE, r(o, 514.6, 515.0), tracking=3)
    return f

TR = '04-04_us-treasury-building-gallatin_SealyJ_CC-BY-SA-4.0.jpg'
@scene(516.3, 519.5)
def treasury(o, st):
    im = still(TR)
    f = grade(kenburns(im, (o - 516.3) / 3.2, 1.0, 1.12, (.5, .45), (.5, .3)), dark=.4, sat=.85, vig=.75)
    txt(f, 'THE BIGGEST BORROWER IN AMERICA', W / 2, 180, 58, DBLACK, WHITE, r(o, 516.4, 516.8), glow=6)
    txt(f, 'IS THE GOVERNMENT ITSELF', W / 2, 270, 58, DBLACK, HL, r(o, 518.1, 518.4), glow=8)
    lower_third(f, 'U.S. Treasury Department', 'WASHINGTON, D.C.', o, 516.6)
    credit(f, 'Photo: Sealy j, CC BY-SA 4.0')
    return f

def two_sides(f, d, o, a, la, lb, ta, tb, ca=GREEN, cb=RED):
    for nm, x, ts, col in [(la, 480, ta, ca), (lb, 1440, tb, cb)]:
        d.rounded_rectangle((x - 260, 380, x + 260, 760), 24, fill=(24, 27, 36, int(245 * a)), outline=(80, 86, 100, int(255 * a)), width=3)
        for k in range(3): person(d, x - 110 + k * 110, 560, (170, 176, 190), a, 1.6)
        txt(f, nm, x, 700, 34, BLACK, col, r(o, ts, ts + .3), tracking=3)

@scene(519.5, 525.65)
def flow(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 519.55, 520.0)
    txt(f, 'THE MONEY DOESN\u2019T VANISH.', W / 2, 160, 56, DBLACK, WHITE, a)
    txt(f, 'IT MOVES. QUIETLY.', W / 2, 250, 56, DBLACK, GOLD, r(o, 521.4, 521.8), glow=6)
    two_sides(f, d, o, a, 'PEOPLE WHO SAVE', 'PEOPLE WHO OWE', 523.4, 524.6)
    if o > 521.6:
        for k in range(10):
            ph = ((o - 521.6) * .55 + k / 10) % 1
            x = 760 + ph * 400
            y = 570 - math.sin(ph * math.pi) * 90
            e = min(1, (o - 521.6) * 2) * math.sin(ph * math.pi)
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=GOLD + (int(255 * e),))
    return f

ST = '02-07_fed-joint-statement_no-losses-taxpayer_special-assessment.png'
@scene(525.65, 533.7)
def callback(o, st):
    f = bg_glow().copy(); t = o - 525.65
    dc(f, ST, (220, 355, 1190, 700), [(588, 90, 942, 116), (16, 117, 452, 144), (16, 313, 367, 343)], t,
       [(3.1, 3.7), (3.7, 4.4), (7.2, 7.9)], zoom=1.5, focus=lambda t: (485, 175), drift=.01)
    source_tag(f, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023', r(o, 525.7, 526.1))
    txt(f, 'BACK TO CHAPTER 2: THE RESCUE', W / 2, 960, 36, BLACK, GOLD, r(o, 526.0, 526.4) * (1 - ramp(o, 528.2, 528.5)), tracking=5)
    txt(f, 'NOT THE TAXPAYER. SO WHO DID?', W / 2, 960, 60, DBLACK, RED, r(o, 532.0, 532.3), glow=6)
    return f

FD = '04-05_fdic-special-assessment-16.3B_16nov2023.png'
@scene(533.7, 539.75)
def fdic(o, st):
    f = bg_glow().copy()
    if o < 535.0:
        txt(f, 'THE ANSWER:', W / 2, 430, 44, BOLD, GREY, r(o, 533.75, 534.0), tracking=8)
        txt(f, 'THE REST OF THE BANKS.', W / 2, 560, 110, DBLACK, WHITE, r(o, 533.8, 534.1), glow=6)
        return f
    t = o - 535.0
    foc = lambda t: (580, 210 + 330 * ease(ramp(t, 2.0, 2.9)))
    dc(f, FD, (370, 190, 1530, 820), [(18, 215, 202, 242), (16, 83, 452, 132), (464, 590, 590, 620)], t,
       [(.2, .7), (.6, 1.9), (3.0, 3.9)], zoom=1.45, focus=foc, drift=.0)
    source_tag(f, 'SOURCE: FDIC PRESS RELEASE, 16 NOVEMBER 2023', r(o, 535.0, 535.4))
    return f

@scene(539.75, 545.95)
def banks(o, st):
    f = bg_glow().copy()
    txt(f, 'PAID BY MORE THAN 100 BANKS', W / 2, 130, 46, DBLACK, WHITE, r(o, 539.8, 540.2), tracking=2)
    if 'ic' not in st:
        L = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); R.bank_icon(L, 150, 150, (255, 255, 255), 1)
        m = L.resize((60, 60), Image.LANCZOS).getchannel('A')
        st['ic'] = {}
        for nm, c in [('g', (120, 126, 140)), ('y', GOLD), ('n', GREEN)]:
            im = Image.new('RGBA', (60, 60), c + (255,)); im.putalpha(m); st['ic'][nm] = im
    hi = r(o, 541.9, 542.3)
    for i in range(114):
        row, col = divmod(i, 19)
        e = r(o, 540.0 + i * .009, 540.3 + i * .009)
        x, y = 240 + col * 80, 250 + row * 72
        put(f, st['ic']['g'], x, y, e * (1 - hi if row < 2 else 1))
        if row < 2: put(f, st['ic']['y'], x, y, e * hi)
    txt(f, 'ALMOST ALL OF IT: THE BIGGEST ONES', W / 2, 720, 44, DBLACK, GOLD, hi, tracking=2)
    sm = r(o, 544.2, 544.5)
    for k in range(24): put(f, st['ic']['n'], 330 + k * 55, 850, sm * .9)
    txt(f, 'SMALL BANKS PAID NOTHING', W / 2, 960, 44, DBLACK, GREEN, r(o, 545.0, 545.3), tracking=2)
    return f

@scene(545.95, 549.8)
def notfree(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    txt(f, 'EVEN AMERICA\u2019S BIGGEST', W / 2, 360, 80, DBLACK, WHITE, r(o, 546.1, 546.5))
    txt(f, 'BANK RESCUE IN YEARS', W / 2, 470, 80, DBLACK, WHITE, r(o, 547.4, 547.8))
    txt(f, 'WASN\u2019T FREE.', W / 2, 650, 150, DBLACK, RED, r(o, 548.75, 549.0), glow=12)
    return f

@scene(549.8, 553.5)
def moved(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'THE MONEY DIDN\u2019T DISAPPEAR.', W / 2, 190, 60, DBLACK, WHITE, r(o, 549.9, 550.3))
    txt(f, 'IT JUST MOVED.', W / 2, 290, 60, DBLACK, GOLD, r(o, 551.5, 551.9), glow=6)
    ci = coin_img(st, 200)
    p = ease(ramp(o, 551.8, 553.1))
    for k in range(6, 0, -1):   # soft trail
        q = max(0, p - k * .035)
        if p > 0: put(f, ci, 420 + q * 1080, 640 - math.sin(q * math.pi) * 160, .08 * (7 - k) * min(1, p * 5))
    put(f, ci, 420 + p * 1080, 640 - math.sin(p * math.pi) * 160, r(o, 549.9, 550.3))
    txt(f, 'ONE PLACE', 420, 820, 32, BOLD, GREY, r(o, 552.3, 552.6), tracking=5)
    txt(f, 'ANOTHER', 1500, 820, 32, BOLD, GREY, r(o, 552.8, 553.1), tracking=5)
    return f

WORLD = [(1150, 380), (1600, 430), (1240, 640), (760, 760), (1720, 690), (960, 330)]
@scene(553.5, 570)
def escapes(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < VEND:
        e = 1 - ramp(o, VEND - .3, VEND)
        d2 = mapbg(f, e)
        place(f, d2, 'US', e, RED, pulse=(o * .8) % 1)
        for k, (x, y) in enumerate(WORLD):
            PL['W%d' % k] = (x, y, '')
            p = ease(ramp(o, 554.3 + k * .2, 555.4 + k * .2))
            if p > 0 and e > 0:
                arc(d2, 'US', 'W%d' % k, p * e, col=GOLD, h=120)
        txt(f, 'HOW AN AMERICAN CRISIS', W / 2, 140, 56, DBLACK, WHITE, r(o, 554.3, 554.7) * e)
        txt(f, 'ESCAPES AMERICA', W / 2, 225, 70, DBLACK, RED, r(o, 555.7, 556.0) * e, glow=8)
        return f
    a = r(o, VEND, VEND + .4)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, BOLD, GOLD, a, anchor='l', tracking=5)
    ci = coin_img(st, 260); s = .82
    put(f, ci.resize((int(ci.width * s), int(ci.height * s)), Image.LANCZOS), 400, 520, a)
    nxt = r(o, VEND + .7, VEND + 1.2)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        col = GREEN if i < 4 else GREY
        if i == 4: col = tuple(int(GREY[k] + (HL[k] - GREY[k]) * nxt) for k in range(3))
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, BOLD, col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE if i < 4 or (i == 4 and nxt > .5) else (150, 156, 170), a, anchor='l')
    txt(f, 'SURVIVED, BUT SMALLER', 1250, 590, 28, BLACK, GREEN, a, anchor='l', tracking=3)
    txt(f, 'NEXT: THE FLOOD', 1250, 690, 28, BLACK, HL, nxt, anchor='l', tracking=3)
    e = 1 - ramp(o, VEND + TAIL - 0.8, VEND + TAIL - 0.1)
    if e < 1: f = Image.blend(Image.new('RGB', (W, H)), f, e)
    return f

def frame_at(T, states):
    o = to_orig(T)
    if T >= to_new(VEND): o = VEND + (T - to_new(VEND))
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
