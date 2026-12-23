#!/usr/bin/env python3
"""Ending. Scenes are defined in ORIGINAL voiceover time."""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, coin, GREEN, CHAP
from ch2 import dc, source_tag
from ch3 import PL, mapbg, place, arc
from ch6 import photo_card, blurbg, shield

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
V0 = 777.05
LEAD = 1.0
GAPS = [(781.85, .5), (792.0, .6), (793.75, .4), (798.15, .5), (802.9, .3), (806.3, .5), (810.5, .4), (812.75, .5),
        (815.45, .6), (821.3, .5), (829.75, .6), (835.08, .5), (839.2, .3), (842.3, .8)]
VEND = 849.8
TAIL = 12.0          # room for YouTube end-screen elements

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
BILLS = '07-04_dollar-bills-on-table_pexels-3977225.mp4'
MACRO = '07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4'
PAY = '07-04_dollars-paying-bill-table_pexels-7735915.mp4'

def band(f, y0, y1, a):
    if a > 0: ImageDraw.Draw(f, 'RGBA').rectangle((0, y0, W, y1), fill=(8, 9, 13, int(190 * a)))

# ================= SCENES =================
@scene(776.0, 781.85)
def question(o, st):
    f = grade(vid(st, 'v', BILLS, 6.0, 7.0), dark=.45, sat=.8, vig=.85)
    a = r(o, 777.15, 777.6)
    txt(f, 'SO WHAT ACTUALLY HAPPENS', W / 2, 430, 84, DBLACK, WHITE, a, glow=8)
    txt(f, 'TO YOUR MONEY', W / 2, 540, 84, DBLACK, GOLD, r(o, 778.9, 779.3), glow=8)
    txt(f, 'IF THE US ECONOMY COLLAPSES?', W / 2, 660, 60, DBLACK, WHITE, r(o, 779.9, 780.3), glow=8, tracking=2)
    e = r(o, 776.0, 776.9)   # fade in from black
    if e < 1: f = Image.blend(Image.new('RGB', (W, H)), f, e)
    return f

LSE = '07-02_LSE-old-building-entrance-houghton-st_Shadowssette_CC-BY-SA-4.0.jpg'
QN = '07-03_queen-elizabeth-ii-slovakia-oct2008_Xmetov_CC-BY-SA-3.0.jpg'
TG = '07-01_telegraph-queen-asks-why-no-one-saw-credit-crunch_5nov2008.png'
@scene(781.85, 792.0)
def queen(o, st):
    if o < 788.2:
        im = still(LSE)
        f = grade(kenburns(im, (o - 781.85) / 6.4, 1.0, 1.12, (.5, .4), (.5, .3)), dark=.4, sat=.85, vig=.8)
        txt(f, '2008', 300, 200, 120, DBLACK, WHITE, r(o, 782.1, 782.5), glow=8)
        txt(f, 'AFTER THE CRASH', 300, 300, 34, BLACK, GOLD, r(o, 783.4, 783.8), tracking=4)
        if o < 784.85: lower_third(f, 'London School of Economics', '(PHOTOGRAPHED 2020)', o, 782.6)
        q = r(o, 784.85, 785.3)
        if q > 0:
            qi = still(QN).crop((0, 240, 1125, 1370))
            photo_card(f, qi, 1440, 560, 720, q)
            txt(f, 'Queen Elizabeth II, 2008', 1440, 980, 28, MED, WHITE, q)
        txt(f, 'ASKED THE EXPERTS A SIMPLE QUESTION', 560, 900, 40, DBLACK, WHITE, r(o, 788.2, 788.4))
        credit(f, 'Photos: Shadowssette, CC BY-SA 4.0 \u00b7 Xmetov, CC BY-SA 3.0')
        return f
    f = bg_glow().copy(); t = o - 788.2
    dc(f, TG, (0, 0, 1220, 295), [(18, 15, 985, 118), (197, 165, 1050, 205)], t, [(.3, 1.4), (2.2, 3.2)], zoom=1.35,
       focus=lambda t: (610, 150), drift=.012)
    source_tag(f, 'SOURCE: THE TELEGRAPH, 5 NOVEMBER 2008', r(o, 788.25, 788.6))
    txt(f, 'WHY DID NOBODY NOTICE?', W / 2, 900, 80, DBLACK, HL, r(o, 790.4, 790.7), glow=8)
    return f

@scene(792.0, 794.0)
def announce(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    txt(f, 'COLLAPSES DON\u2019T', W / 2, 470, 100, DBLACK, WHITE, r(o, 792.15, 792.5))
    txt(f, 'ANNOUNCE THEMSELVES.', W / 2, 600, 100, DBLACK, RED, r(o, 792.8, 793.1), glow=8)
    return f

@scene(794.0, 798.15)
def where(o, st):
    f = bg_glow().copy()
    txt(f, 'IF THE NEXT ONE CAME\u2026', W / 2, 220, 56, DBLACK, WHITE, r(o, 794.15, 794.5))
    coin(f, st, W / 2, 560, r(o, 795.5, 795.9), size=300)
    txt(f, 'HERE\u2019S WHERE YOUR DOLLAR WOULD MOST LIKELY END UP', W / 2, 880, 44, DBLACK, GOLD, r(o, 796.3, 796.7), tracking=1)
    return f

ST = '02-07_fed-joint-statement_no-losses-taxpayer_special-assessment.png'
@scene(798.15, 806.3)
def protect(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < 802.9:
        a = r(o, 798.3, 798.7)
        shield(d, W / 2, 520, 330, GREEN, a * .35, width=10)
        txt(f, 'IF YOUR BANK FAILED', W / 2, 160, 50, DBLACK, WHITE, a)
        txt(f, 'THE LAW PROTECTS YOU UP TO', W / 2, 380, 36, BLACK, GREY, r(o, 799.6, 800.0), tracking=4)
        txt(f, '$250,000', W / 2, 510, 150, DBLACK, GREEN, r(o, 801.0, 801.4), glow=10)
        source_tag(f, 'SOURCE: FDIC', a)
        return f
    t = o - 802.9
    dc(f, ST, (220, 355, 1190, 700), [(407, 64, 800, 90), (16, 90, 562, 116)], t, [(.6, 1.4), (1.6, 2.4)],
       zoom=1.5, focus=lambda t: (485, 215), drift=.01)
    source_tag(f, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023', r(o, 802.95, 803.3))
    txt(f, 'IN 2023 IT PROTECTED EVERY DEPOSITOR AT SVB', W / 2, 920, 48, DBLACK, GOLD, r(o, 803.6, 804.0), glow=6, tracking=1)
    return f

@scene(806.3, 810.5)
def notfrozen(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'YOUR DOLLAR WOULD PROBABLY NOT BE\u2026', W / 2, 220, 50, DBLACK, WHITE, r(o, 806.45, 806.8))
    for i, (wd, ts) in enumerate([('FROZEN', 808.1), ('VANISHED', 809.9)]):
        y = 430 + i * 200; a = r(o, ts - .2, ts + .1)
        txt(f, wd, W / 2, y, 120, DBLACK, (200, 204, 214), a)
        if o > ts + .15:
            p = ease(ramp(o, ts + .15, ts + .4)); w = font(DBLACK, 120).getlength(wd) + 40
            d.line((W / 2 - w / 2, y + 4, W / 2 - w / 2 + w * p, y + 4), fill=RED + (255,), width=14)
    return f

@scene(810.5, 815.45)
def quieter(o, st):
    f = grade(vid(st, 'v', PAY, 3.0, 6.5), dark=.45, sat=.8, vig=.85)
    band(f, 330, 750, r(o, 810.6, 811.0))
    txt(f, 'WHAT\u2019S FAR MORE LIKELY', W / 2, 420, 60, DBLACK, WHITE, r(o, 810.65, 811.0))
    txt(f, 'IS QUIETER.', W / 2, 510, 80, DBLACK, GOLD, r(o, 812.1, 812.4), glow=6)
    txt(f, 'YOUR DOLLAR WOULD SURVIVE\u2026', W / 2, 610, 54, DBLACK, WHITE, r(o, 813.5, 813.9))
    txt(f, 'AND BUY LESS.', W / 2, 690, 70, DBLACK, RED, r(o, 814.85, 815.1), glow=6)
    return f

@scene(815.45, 821.3)
def moves(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'THE VALUE IT LOST WOULD MOVE', W / 2, 160, 54, DBLACK, WHITE, r(o, 815.6, 816.0))
    sz = 260 - 60 * ease(ramp(o, 816.8, 820.8))
    coin(f, st, 420, 560, r(o, 815.7, 816.1), size=int(sz) // 10 * 10)
    for i, (nm, ts) in enumerate([('BORROWERS', 817.65), ('GOVERNMENTS', 818.65), ('WHOEVER GOT OUT FIRST', 819.7)]):
        y = 380 + i * 180; p = ease(ramp(o, ts - .35, ts))
        if p > 0:
            x0, x1 = 600, 600 + 300 * p
            d.line((x0, 560, x1, 560 + (y - 560) * p), fill=GOLD + (230,), width=8)
            d.ellipse((x1 - 12, 560 + (y - 560) * p - 12, x1 + 12, 560 + (y - 560) * p + 12), fill=GOLD + (255,))
        txt(f, nm, 960, y, 58, DBLACK, WHITE if i < 2 else HL, r(o, ts, ts + .2), anchor='l')
    return f

MK = '05-05_market-street-shoppers_pexels-13684863.mp4'
@scene(821.3, 829.75)
def outside(o, st):
    if o < 827.4:
        f = bg_glow().copy(); d = mapbg(f, 1)
        txt(f, 'OUTSIDE AMERICA', W / 2, 140, 56, DBLACK, WHITE, r(o, 821.45, 821.8))
        place(f, d, 'NY', 1, GOLD, None)
        for k, ts in [('LON', 823.0), ('TOK', 823.4), ('CAI', 823.8), ('ACC', 824.2)]:
            p = ease(ramp(o, ts - .5, ts))
            if p > 0: arc(d, 'NY', k, p, col=GOLD, h=140 if k != 'ACC' else 60)
            place(f, d, k, r(o, ts - .1, ts + .15), WHITE)
        txt(f, 'NOT THROUGH THE BANKS', W / 2, 920, 50, DBLACK, (200, 204, 214), r(o, 823.0, 823.4) * (1 - ramp(o, 825.4, 825.6)))
        txt(f, 'THROUGH THE DOLLAR ITSELF', W / 2, 920, 60, DBLACK, GOLD, r(o, 825.6, 825.9), glow=6)
        return f
    f = grade(vid(st, 'm', MK, 1.0, 3.2), dark=.4, sat=.85, vig=.85)
    txt(f, 'IN THE PRICE OF EVERYTHING', W / 2, 880, 70, DBLACK, WHITE, r(o, 827.5, 827.8), glow=8)
    txt(f, 'PEOPLE BUY', W / 2, 970, 50, DBLACK, HL, r(o, 828.8, 829.1), glow=6, tracking=4)
    return f

PL.update({'NY': (430, 520, 'NEW YORK'), 'LON': (1060, 330, 'LONDON'), 'TOK': (1690, 430, 'TOKYO'),
           'CAI': (1240, 520, 'CAIRO'), 'ACC': (1000, 680, 'ACCRA')})

@scene(829.75, 835.08)
def promise(o, st):
    f = grade(vid(st, 'v', MACRO, 7.0, 6.0), dark=.35, sat=.9, vig=.85)
    band(f, 360, 720, r(o, 829.9, 830.3))
    txt(f, 'THE MONEY IN YOUR ACCOUNT', W / 2, 430, 56, DBLACK, WHITE, r(o, 829.95, 830.3))
    txt(f, 'WAS NEVER REALLY A PILE OF CASH', W / 2, 510, 56, DBLACK, WHITE, r(o, 831.5, 831.9))
    txt(f, 'IT WAS ALWAYS A PROMISE.', W / 2, 640, 90, DBLACK, GOLD, r(o, 834.4, 834.7), glow=10)
    return f

@scene(835.08, 842.3)
def worth(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'IN A CRISIS, THE REAL QUESTION', W / 2, 200, 54, DBLACK, WHITE, r(o, 835.3, 835.7))
    a1 = r(o, 837.2, 837.5)
    y1 = 380; s1 = 'ISN\u2019T WHETHER THE PROMISE WILL BE KEPT'
    txt(f, s1, W / 2, y1, 50, DBLACK, (200, 204, 214), a1)
    if o > 839.1:
        p = ease(ramp(o, 839.1, 839.5)); w = font(DBLACK, 50).getlength(s1) + 30
        d.line((W / 2 - w / 2, y1 + 2, W / 2 - w / 2 + w * p, y1 + 2), fill=RED + (255,), width=8)
    txt(f, 'IT\u2019S WHAT THE PROMISE WILL BE WORTH', W / 2, 520, 66, DBLACK, GOLD, r(o, 839.5, 839.8), glow=8)
    txt(f, 'BY THE TIME IT IS.', W / 2, 610, 66, DBLACK, GOLD, r(o, 841.1, 841.4), glow=8)
    sz = int(240 - 100 * ease(ramp(o, 840.0, 842.2))) // 10 * 10
    coin(f, st, W / 2, 830, r(o, 839.6, 840.0), size=sz)
    return f

@scene(842.3, 900)
def nextvid(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13)); d = ImageDraw.Draw(f, 'RGBA')
    if o < VEND + .3:
        txt(f, 'NEXT VIDEO', W / 2, 260, 40, BLACK, GOLD, r(o, 842.45, 842.8), tracking=12)
        txt(f, 'A COUNTRY WHERE THE PROMISE', W / 2, 420, 70, DBLACK, WHITE, r(o, 843.6, 844.0))
        txt(f, 'BROKE COMPLETELY', W / 2, 520, 90, DBLACK, RED, r(o, 845.5, 845.8), glow=10)
        a = r(o, 847.2, 847.6)
        if a > 0:   # padlock
            cx, cy = W / 2, 760
            d.arc((cx - 60, cy - 130, cx + 60, cy - 10), 180, 360, fill=WHITE + (int(255 * a),), width=18)
            d.line((cx - 60, cy - 70, cx - 60, cy - 20), fill=WHITE + (int(255 * a),), width=18)
            d.line((cx + 60, cy - 70, cx + 60, cy - 20), fill=WHITE + (int(255 * a),), width=18)
            d.rounded_rectangle((cx - 100, cy - 30, cx + 100, cy + 110), 18, fill=WHITE + (int(255 * a),))
            d.ellipse((cx - 16, cy + 20, cx + 16, cy + 52), fill=(8, 9, 13, 255))
        txt(f, 'BANK ACCOUNTS FROZEN OVERNIGHT', W / 2, 940, 50, DBLACK, WHITE, r(o, 848.4, 848.8), tracking=3)
        e = 1 - ramp(o, VEND, VEND + .3)
        if e < 1: f = Image.blend(Image.new('RGB', (W, H), (8, 9, 13)), f, e)
        return f
    # end screen: left side only, right side left empty for YouTube end-screen elements
    f = bg_glow().copy()
    a = r(o, VEND + .3, VEND + .9)
    d = ImageDraw.Draw(f, 'RGBA'); Rr = 150 * (.7 + .3 * a); cx, cy = 420, 400
    d.ellipse((cx - Rr, cy - Rr, cx + Rr, cy + Rr), fill=GOLD + (int(255 * a),))
    d.text((cx, cy + 6), 'LL', font=font('InterDisplay-Black.otf', int(150 * (.7 + .3 * a))), fill=R.INK + (int(255 * a),), anchor='mm')
    R.yblock(f, 'THE LONG LENS', 420, 640, 56, r(o, VEND + .5, VEND + 1.0))
    txt(f, 'Thanks for watching.', 420, 730, 36, MED, WHITE, r(o, VEND + .8, VEND + 1.3))
    e = 1 - ramp(o, VEND + TAIL - 1.0, VEND + TAIL - 0.1)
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
