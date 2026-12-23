#!/usr/bin/env python3
"""Chapter 2: The Rescue. Scenes are defined in ORIGINAL voiceover time (seconds in the full recording)."""
import os
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, BG, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    doc_card, source_tag, lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, framed, coin, GREEN, CHAP

def source_tag(f, text, op=1.0):
    if op <= 0: return
    w = font('Inter-Medium.otf', 22).getlength(text)
    ImageDraw.Draw(f, 'RGBA').rounded_rectangle((44, 30, 76 + w, 70), 8, fill=(8, 10, 14, int(215 * op)))
    R.source_tag(f, text, op)

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'

V0 = 277.7
LEAD = 3.0
GAPS = [(370.7, 0.6), (377.45, 0.8)]
VEND = 383.7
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

def dc(f, name, box, hls, t, hlt, zoom=None, focus=None, drift=.025):
    """doc card with sensible defaults: fit crop to ~1500x820, centred, slow push-in"""
    w, h = box[2] - box[0], box[3] - box[1]
    z0 = zoom or min(1500 / w, 820 / h)
    fc = focus or (lambda t: (w / 2, h / 2))
    doc_card(f, name, box, hls, t, fc, lambda t: z0 * (1 + drift * t), hlt)

def card_ch(o, t0, num, title):
    t = o - t0
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(t, .1, .6) * (1 - ramp(t, 2.7, 3.05))
    txt(f, f'CHAPTER {num}', W / 2, 420, 40, 'Inter-Bold.otf', GOLD, a, tracking=12)
    p = r(t, .4, 1.2)
    d.line((W / 2 - 300 * p, 475, W / 2 + 300 * p, 475), fill=GOLD + (int(220 * a),), width=3)
    txt(f, title, W / 2, 570, 150, 'InterDisplay-Black.otf', WHITE, r(t, .6, 1.2) * a, glow=8, tracking=10)
    return f

# ================= SCENES =================
@scene(274.7, 277.75)
def card(o, st):
    return card_ch(o, 274.7, 2, 'THE RESCUE')

SVBHQ = '00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg'
@scene(277.75, 283.9)
def friday(o, st):
    im = still(SVBHQ)
    f = grade(kenburns(im, (o - 277.75) / 6.2, 1.05, 1.22, (.5, .55), (.46, .6)), dark=.35, sat=.75)
    if o < 278.1: f = Image.blend(Image.new('RGB', (W, H)), f, ramp(o, 277.75, 278.1))
    txt(f, 'FRIDAY', 1560, 300, 110, 'InterDisplay-Black.otf', WHITE, r(o, 277.9, 278.3), glow=6)
    txt(f, '10 MARCH 2023', 1560, 390, 34, 'Inter-Bold.otf', GOLD, r(o, 278.2, 278.6), tracking=5)
    lower_third(f, 'SVB headquarters', 'SANTA CLARA, CALIFORNIA', o, 280.6)
    txt(f, 'Looking for answers.', 1560, 470, 40, 'Inter-Medium.otf', WHITE, r(o, 283.1, 283.5))
    credit(f, 'Photo (13 March 2023): Minh Nguyen, CC BY-SA 4.0')
    return f

RH = '02-01_reuters-headline-ceos-race-payroll-10mar2023.png'
RN = '02-01_reuters-dean-nelson-paragraph.png'
@scene(283.9, 289.2)
def reuters(o, st):
    f = bg_glow().copy()
    if o < 286.2:
        t = o - 283.9
        dc(f, RH, (80, 300, 1240, 530), [(385, 86, 1118, 150), (18, 196, 262, 224)], t, [(.9, 1.7), (1.7, 2.1)])
        source_tag(f, 'SOURCE: REUTERS, VIA INVESTING.COM, 10 MARCH 2023', r(o, 284.0, 284.4))
        return f
    t = o - 286.2
    dc(f, RN, (170, 540, 1160, 780), [(14, 8, 400, 44), (14, 76, 428, 112)], t, [(.3, 1.1), (1.6, 2.4)])
    source_tag(f, 'SOURCE: REUTERS, VIA INVESTING.COM, 10 MARCH 2023', 1)
    txt(f, 'A SMALL TECH COMPANY', W / 2, 930, 34, 'Inter-Bold.otf', GOLD, r(o, 287.7, 288.1), tracking=5)
    return f

@scene(289.2, 294.6)
def payday(o, st):
    fr = vid(st, 'v', '02-02_worried-businessman-laptop_pexels-8425703.mp4', 0.5, 5.6)
    f = grade(kenburns(fr, (o - 289.2) / 5.4, 1.0, 1.08, (.5, .45), (.5, .42)), dark=.45, sat=.6, vig=.75)
    a = r(o, 289.6, 290.0) * (1 - ramp(o, 292.4, 292.7))
    txt(f, 'THE ECONOMY', 480, 430, 70, 'InterDisplay-Black.otf', GREY, a)
    s = r(o, 291.3, 291.6)
    if s > 0 and a > 0:
        d = ImageDraw.Draw(f, 'RGBA'); w = font('InterDisplay-Black.otf', 70).getlength('THE ECONOMY')
        d.line((480 - w / 2 - 10, 432, 480 - w / 2 - 10 + (w + 20) * s, 432), fill=RED + (int(255 * a),), width=10)
    txt(f, 'PAYDAY', 480, 580, 130, 'InterDisplay-Black.otf', HL, r(o, 291.85, 292.15) * (1 - ramp(o, 292.4, 292.7)), glow=10)
    txt(f, 'THE QUESTION', 480, 470, 70, 'InterDisplay-Black.otf', WHITE, r(o, 293.1, 293.4))
    txt(f, 'EVERYWHERE', 480, 570, 90, 'InterDisplay-Black.otf', HL, r(o, 293.8, 294.1), glow=8)
    return f

CH = '02-03_cnbc-companies-scramble-payroll-headline-10mar2023.png'
CG = '02-03_cnbc-gilbert-how-do-you-make-payroll_10mar2023.png'
@scene(294.6, 302.6)
def gilbert(o, st):
    f = bg_glow().copy()
    if o < 297.9:
        t = o - 294.6
        dc(f, CH, (265, 430, 1450, 730), [(15, 46, 1172, 114), (15, 198, 378, 224)], t, [(.5, 1.5), (1.6, 2.1)])
        source_tag(f, 'SOURCE: CNBC, ARI LEVY, 10 MARCH 2023', r(o, 294.7, 295.1))
        txt(f, 'RYAN GILBERT \u00b7 FOUNDER, LAUNCHPAD CAPITAL', W / 2, 1000, 28, 'Inter-Bold.otf', GOLD, r(o, 295.8, 296.2), tracking=4)
        return f
    t = o - 297.9
    dc(f, CG, (400, 480, 1200, 660), [(300, 60, 742, 100), (18, 98, 90, 136), (90, 98, 262, 136)], t,
       [(.3, 2.0), (3.6, 4.2), (4.2, 4.6)], drift=.02)
    source_tag(f, 'SOURCE: CNBC, ARI LEVY, 10 MARCH 2023', 1)
    return f

RK = '02-04_techcrunch-roku-headline-11mar2023.png'
RP = '02-04_techcrunch-roku-487M-26pct-at-svb.png'
@scene(302.6, 312.2)
def roku(o, st):
    f = bg_glow().copy()
    if o < 305.4:
        t = o - 302.6
        txt(f, 'IT WASN\u2019T ONLY SMALL COMPANIES', W / 2, 140, 44, 'InterDisplay-Bold.otf', WHITE, r(o, 302.7, 303.1), tracking=3)
        dc(f, RK, (900, 520, 1720, 940), [], t, [], zoom=1.6, focus=lambda t: (410, 220))
        source_tag(f, 'SOURCE: TECHCRUNCH, SARAH PEREZ, 11 MARCH 2023 (FROM ROKU\u2019S SEC FILING)', r(o, 302.8, 303.2))
        return f
    t = o - 305.4
    foc = lambda t: (430, 150 + 150 * ease(ramp(t, 3.4, 4.2)))
    dc(f, RP, (320, 240, 1180, 740), [(10, 98, 805, 134), (10, 263, 835, 299), (10, 298, 545, 334)], t,
       [(1.0, 2.5), (4.3, 5.4), (5.4, 6.4)], zoom=1.3, focus=foc, drift=.01)
    source_tag(f, 'SOURCE: TECHCRUNCH, SARAH PEREZ, 11 MARCH 2023 (FROM ROKU\u2019S SEC FILING)', 1)
    a = r(o, 307.2, 307.6) * (1 - ramp(o, 308.9, 309.2))
    txt(f, '\u2248 1/4 OF ALL ITS CASH', W / 2, 270, 50, 'InterDisplay-Black.otf', RED, a, glow=6)
    txt(f, 'HOW MUCH WOULD IT GET BACK?', W / 2, 1010, 46, 'InterDisplay-Black.otf', RED, r(o, 310.3, 310.7), glow=6)
    return f

def deposit_bar(f, o, a, prot, x=760, wbar=400, base=880, top=200, lim=740):
    """prot: 0 = only below-limit protected, 1 = whole bar protected"""
    d = ImageDraw.Draw(f, 'RGBA')
    d.rectangle((x, lim, x + wbar, base), fill=GREEN + (int(255 * a),))
    c = tuple(int(RED[i] + (GREEN[i] - RED[i]) * prot) for i in range(3))
    d.rectangle((x, top, x + wbar, lim), fill=c + (int(220 * a),))
    d.rectangle((x, top, x + wbar, base), outline=(255, 255, 255, int(110 * a)), width=2)
    d.line((x - 220, lim, x + wbar + 220, lim), fill=HL + (int(240 * a),), width=5)
    return d

@scene(312.2, 322.8)
def rules(o, st):
    f = bg_glow().copy()
    a = r(o, 312.3, 312.8)
    txt(f, 'THE RULES', W / 2, 120, 50, 'Inter-Black.otf', GOLD, a, tracking=10)
    txt(f, 'ONE COMPANY\u2019S DEPOSIT', 960, 170, 28, 'Inter-Bold.otf', GREY, r(o, 314.6, 315.0), tracking=4)
    b = r(o, 314.8, 315.3)
    deposit_bar(f, o, b, 0)
    txt(f, '$250,000', 540, 710, 46, 'InterDisplay-Black.otf', HL, r(o, 316.7, 317.1) * b, anchor='r')
    txt(f, 'COVERED', 1400, 810, 50, 'InterDisplay-Black.otf', GREEN, r(o, 316.0, 316.4), anchor='l')
    txt(f, 'NOT GONE\u2026', 1400, 430, 50, 'InterDisplay-Black.otf', WHITE, r(o, 320.2, 320.6), anchor='l')
    txt(f, 'NOT GUARANTEED', 1400, 510, 50, 'InterDisplay-Black.otf', RED, r(o, 321.4, 321.8), anchor='l', glow=6)
    txt(f, 'ANYTHING ABOVE', 540, 470, 36, 'Inter-Bold.otf', WHITE, r(o, 318.9, 319.3), anchor='r', tracking=3)
    return f

def person(d, x, y, col, a, s=1.0):
    d.ellipse((x - 16 * s, y - 46 * s, x + 16 * s, y - 14 * s), fill=col + (int(255 * a),))
    d.rounded_rectangle((x - 26 * s, y - 8 * s, x + 26 * s, y + 38 * s), int(12 * s), fill=col + (int(255 * a),))

@scene(322.8, 335.7)
def queue(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 322.9, 323.4)
    # failed bank box on the right
    d.rounded_rectangle((1500, 300, 1820, 700), 20, fill=(28, 30, 38, int(250 * a)), outline=RED + (int(255 * a),), width=4)
    txt(f, 'FAILED', 1660, 440, 44, 'InterDisplay-Black.otf', RED, a)
    txt(f, 'BANK', 1660, 500, 44, 'InterDisplay-Black.otf', RED, a)
    txt(f, 'leftover assets', 1660, 580, 26, 'Inter-Medium.otf', GREY, r(o, 329.8, 330.3))
    txt(f, '???', 1660, 630, 40, 'InterDisplay-Black.otf', HL, r(o, 330.6, 331.0))
    n = int(1 + 13 * ease(ramp(o, 323.4, 326.4)))
    for i in range(14):
        e = r(o, 323.4 + i * .2, 323.8 + i * .2)
        if e <= 0: continue
        x = 1400 - i * 95
        person(d, x, 520, GOLD if i == 0 else (130, 136, 150), e)
    txt(f, 'EVERYONE THE BANK OWED MONEY TO', 720, 660, 32, 'Inter-Bold.otf', WHITE, r(o, 324.9, 325.3), tracking=3)
    # waiting: months
    m = r(o, 327.0, 327.4)
    if m > 0:
        k = int(1 + 11 * ramp(o, 327.6, 330.0))
        txt(f, f'WAIT\u2026 {k} MONTH{"S" if k > 1 else ""}', 720, 300, 64, 'InterDisplay-Black.otf', HL, m * (1 - ramp(o, 331.2, 331.5)))
    # thousands
    th = r(o, 331.4, 332.0)
    if th > 0:
        rng = np.random.default_rng(1)
        for j in range(240):
            x = 80 + (j % 40) * 34; y = 760 + (j // 40) * 46
            if x > 1420: continue
            person(d, x, y, (100, 106, 120), th * (0.4 + 0.6 * rng.random()), s=.45)
        txt(f, 'THOUSANDS OF COMPANIES \u2014 AND THEIR WORKERS', 760, 300, 46, 'InterDisplay-Black.otf', WHITE, r(o, 333.6, 334.0))
    return f

@scene(335.7, 344.6)
def sunday(o, st):
    im = still('01-04_federal-reserve-eccles-building_public-domain.jpg')
    f = grade(kenburns(im, (o - 335.7) / 8.9, 1.05, 1.25, (.5, .5), (.5, .42)), dark=.65, sat=.5, vig=.75)
    txt(f, 'SUNDAY EVENING', W / 2, 250, 90, 'InterDisplay-Black.otf', WHITE, r(o, 336.3, 336.7), glow=6)
    txt(f, '12 MARCH 2023', W / 2, 340, 40, 'Inter-Bold.otf', GOLD, r(o, 337.5, 337.9), tracking=8)
    names = [('US TREASURY', 339.0), ('FEDERAL RESERVE', 339.85), ('FDIC', 341.0)]
    d = ImageDraw.Draw(f, 'RGBA')
    for i, (nm, ts) in enumerate(names):
        e = r(o, ts, ts + .35)
        if e <= 0: continue
        x = 420 + i * 540
        fnt = font('InterDisplay-Bold.otf', 48); w = fnt.getlength(nm) + 80
        d.rounded_rectangle((x - w / 2, 520 - 50 + (1 - e) * 30, x + w / 2, 520 + 50 + (1 - e) * 30), 16,
                            fill=(10, 12, 18, int(220 * e)), outline=GOLD + (int(255 * e),), width=3)
        txt(f, nm, x, 520 + (1 - e) * 30, 48, 'InterDisplay-Bold.otf', WHITE, e)
    j = r(o, 343.4, 343.8)
    if j > 0:
        d.line((420, 600, 1500, 600), fill=GOLD + (int(255 * j),), width=4)
        txt(f, 'ONE JOINT ANNOUNCEMENT', W / 2, 700, 64, 'InterDisplay-Black.otf', HL, j, glow=8)
    credit(f, 'Photo: Federal Reserve (public domain)')
    return f

JS = '02-05_fed-joint-statement-12mar2023_title-all-their-money.png'
@scene(344.6, 350.1)
def statement(o, st):
    f = bg_glow().copy(); t = o - 344.6
    foc = lambda t: (470, 200 + 330 * ease(ramp(t, .6, 1.6)))
    dc(f, JS, (220, 380, 1190, 1020), [(806, 583, 945, 614), (14, 611, 560, 642)], t, [(1.7, 2.6), (2.6, 4.8)],
       zoom=1.4, focus=foc, drift=.01)
    source_tag(f, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023', r(o, 344.7, 345.1))
    return f

@scene(350.1, 355.9)
def allmoney(o, st):
    f = bg_glow().copy()
    a = r(o, 350.1, 350.5)
    prot = ease(ramp(o, 350.3, 351.3))
    deposit_bar(f, o, a, prot)
    txt(f, 'ALL OF THEIR MONEY', W / 2, 120, 70, 'InterDisplay-Black.otf', GREEN, r(o, 350.2, 350.6), glow=8)
    s = r(o, 351.4, 351.8)
    txt(f, 'NOT JUST THE FIRST $250,000', 540, 710, 34, 'InterDisplay-Black.otf', HL, s, anchor='r')
    x = r(o, 353.7, 354.0)
    if x > 0:
        d = ImageDraw.Draw(f, 'RGBA'); w = font('InterDisplay-Black.otf', 34).getlength('NOT JUST THE FIRST $250,000')
        d.line((540 - w, 712, 540 - w + w * x, 712), fill=RED + (255,), width=6)
    txt(f, 'EVERY', 1400, 430, 64, 'InterDisplay-Black.otf', WHITE, r(o, 354.4, 354.7), anchor='l')
    txt(f, 'SINGLE', 1400, 510, 64, 'InterDisplay-Black.otf', WHITE, r(o, 354.75, 355.05), anchor='l')
    txt(f, 'DOLLAR.', 1400, 600, 80, 'InterDisplay-Black.otf', GREEN, r(o, 355.25, 355.55), anchor='l', glow=8)
    return f

BT = '02-06_whitehouse-biden-remarks-title-13mar2023.png'
BR = '02-06_whitehouse-biden-rest-assured-no-losses-taxpayers.png'
BP = '02-06_biden-official-portrait_public-domain.jpg'
@scene(355.9, 364.8)
def biden(o, st):
    f = bg_glow().copy()
    a = r(o, 356.0, 356.6)
    framed(f, BP, 420, 470, 600, a, 'President Joe Biden', '13 MARCH 2023, THE WHITE HOUSE')
    txt(f, 'Official portrait: The White House (public domain)', 420, 1010, 20, 'Inter-Medium.otf', GREY, a * .9)
    # transcript card on the right (title first, then the paragraph)
    if o < 358.7:
        name, box, hls, hlt = BT, (470, 340, 1430, 680), [(410, 6, 550, 34)], [(.6, 1.2)]
        t = o - 356.3
    else:
        name, box = BR, (550, 500, 1350, 960)
        hls = [(540, 6, 694, 40), (14, 42, 780, 76), (14, 428, 428, 460)]
        hlt = [(1.0, 1.6), (1.6, 3.4), (4.4, 5.6)]
        t = o - 358.7
    src = R.card_src(name, box).copy()
    hl = Image.new('RGB', src.size, (255, 255, 255)); hd = ImageDraw.Draw(hl)
    for (x0, y0, x1, y1), (ta, tb) in zip(hls, hlt):
        p = eout(ramp(t, ta, tb))
        if p > 0: hd.rectangle((x0, y0, x0 + (x1 - x0) * p, y1), fill=HL)
    src = Image.fromarray((np.asarray(src).astype(np.uint16) * np.asarray(hl) // 255).astype(np.uint8))
    s = min(1020 / src.width, 760 / src.height)
    sc = src.resize((int(src.width * s), int(src.height * s)), Image.BICUBIC)
    e = r(t, 0, .6)
    ox, oy = 1330 - sc.width / 2 + (1 - e) * 120, 520 - sc.height / 2
    sh = Image.new('RGBA', (sc.width + 120, sc.height + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60, 70, sc.width + 60, sc.height + 70), fill=(0, 0, 0, 170)); sh = sh.filter(ImageFilter.GaussianBlur(28))
    put(f, sh, ox - 60, oy - 60, e, 'tl')
    f.paste(sc, (int(ox), int(oy)), Image.new('L', sc.size, int(255 * e)))
    source_tag(f, 'SOURCE: REMARKS BY PRESIDENT BIDEN, WHITE HOUSE TRANSCRIPT, 13 MARCH 2023', a)
    return f

@scene(364.8, 366.25)
def caught(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 364.85, 365.2)
    y = 430 - 120 * (1 - ease(ramp(o, 364.85, 365.9)))
    # a hand-like net: arc under the coin
    d.arc((W / 2 - 260, 330, W / 2 + 260, 700), 20, 160, fill=GREEN + (int(255 * a),), width=14)
    coin(f, st, W / 2, y, a, size=240)
    txt(f, 'CAUGHT.', W / 2, 860, 110, 'InterDisplay-Black.otf', GREEN, r(o, 365.85, 366.1), glow=10)
    return f

ST = '02-07_fed-joint-statement_no-losses-taxpayer_special-assessment.png'
@scene(366.25, 373.35)
def buried(o, st):
    f = bg_glow().copy(); t = o - 366.25
    a = r(o, 366.3, 366.7)
    foc = lambda t: (470, 120 + 120 * ease(ramp(t, 2.6, 3.6)))
    dc(f, ST, (220, 230, 1190, 700), [(556, 213, 945, 244), (14, 242, 456, 272)], t, [(4.5, 5.6), (5.6, 6.9)],
       zoom=1.5 + .1 * ease(ramp(t, 2.6, 3.6)), focus=foc, drift=.0)
    txt(f, 'BURIED IN THE SAME ANNOUNCEMENT\u2026', W / 2, 1000, 34, 'Inter-Bold.otf', GOLD, a * (1 - ramp(o, 370.5, 370.7)), tracking=4)
    source_tag(f, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023', a)
    return f

@scene(373.35, 377.5)
def whopays(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13)); d = ImageDraw.Draw(f, 'RGBA')
    boxes = [('THE BANK', 520, 373.6, 374.3), ('THE TAXPAYER', 1400, 374.8, 375.7)]
    for nm, x, ta, tx in boxes:
        e = r(o, ta, ta + .3)
        if e <= 0: continue
        d.rounded_rectangle((x - 300, 300, x + 300, 470), 20, fill=(28, 30, 38, int(250 * e)), outline=(120, 126, 140, int(255 * e)), width=3)
        txt(f, nm, x, 385, 60, 'InterDisplay-Black.otf', WHITE, e)
        k = r(o, tx, tx + .25)
        if k > 0:
            txt(f, 'NOT PAYING', x, 530, 40, 'Inter-Black.otf', RED, k, tracking=3)
    q = r(o, 376.5, 376.8)
    txt(f, 'THEN WHO WAS?', W / 2, 780, 120, 'InterDisplay-Black.otf', HL, q, glow=12)
    return f

@scene(377.5, 400)
def tracker(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 377.6, 378.0)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, 'Inter-Bold.otf', GOLD, a, anchor='l', tracking=5)
    coin(f, st, 400, 520, a, size=260)
    nxt = r(o, 381.6, 382.2)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        col = GREEN if i == 0 else (HL if i == 1 else GREY)
        if i == 2: col = tuple(int(GREY[k] + (RED[k] - GREY[k]) * nxt) for k in range(3))
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, 'Inter-Bold.otf', col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE if i < 2 or nxt > .5 and i == 2 else (150, 156, 170), a, anchor='l')
    txt(f, 'RESCUED', 1150, 390, 30, 'Inter-Black.otf', GREEN, r(o, 377.8, 378.2), anchor='l', tracking=3)
    txt(f, '\u2026BUT WHO PAYS?', 1340, 390, 30, 'Inter-Black.otf', HL, r(o, 378.6, 379.0), anchor='l', tracking=3)
    txt(f, 'THE FEAR STARTS TO TRAVEL', 1250, 490, 30, 'Inter-Black.otf', RED, nxt, anchor='l', tracking=3)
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
