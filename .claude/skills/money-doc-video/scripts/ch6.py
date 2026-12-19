#!/usr/bin/env python3
"""Chapter 6: The Last Time America Broke. Scenes are defined in ORIGINAL voiceover time."""
import os
import sys, math, subprocess, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, GOLD, HL, RED, WHITE, GREY, txt, put, grade, still, kenburns,
                    lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, coin, GREEN, CHAP
from ch2 import card_ch, source_tag
from ch4 import acct

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
V0 = 666.95
LEAD = 3.0
FQ = 744.3          # narrator's reading of the quote (744.3-748.3) is replaced by FDR's real voice
GAPS = [(671.1, .5), (675.75, .5), (680.3, .7), (690.95, .4), (693.75, .5), (699.65, .5), (709.4, .5), (715.55, .6),
        (724.0, .5), (730.62, .4), (734.45, .5), (FQ, 2.0), (754.6, .4), (763.1, .6), (768.12, .6)]
VEND = 777.0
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
FQ_T0 = to_new(FQ) - 2.0          # video time where the FDR section starts
FDR_AT = FQ_T0 + 0.25             # FDR clip starts here (video time)
CUR = {'T': 0.0}

r = lambda o, a, b: eout(ramp(o, a, b))
SC = []
def scene(a, b):
    def deco(fn): SC.append((a, b, fn)); return fn
    return deco
BOLD, BLACK, DBLACK, MED = 'Inter-Bold.otf', 'Inter-Black.otf', 'InterDisplay-Black.otf', 'Inter-Medium.otf'

class Clip:
    """newsreel reader: takes the 4:3 picture out of the pillarboxed 1280x720 frame"""
    def __init__(self, path, start, n, y=100):
        vf = f'fps={FPS},crop=960:720:160:0,scale=1920:1440,crop=1920:1080:0:{y}'
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-frames:v', str(n), '-an',
                                   '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.last = None
    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes('RGB', (W, H), b)
        return self.last.copy()

def bw(name): return still(name, bw=True)

def photo_card(f, im, cx, cy, hmax, a, dy=0):
    """framed photo (for small / portrait images)"""
    if a <= 0: return
    s = hmax / im.height; pic = im.resize((int(im.width * s), hmax), Image.LANCZOS)
    L = Image.new('RGBA', (pic.width + 140, pic.height + 140), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((60, 75, pic.width + 80, pic.height + 95), fill=(0, 0, 0, 200)); L = L.filter(ImageFilter.GaussianBlur(24))
    d = ImageDraw.Draw(L); d.rectangle((58, 58, pic.width + 81, pic.height + 81), fill=(235, 230, 218, 255))
    L.paste(pic, (70, 70))
    put(f, L, cx, cy + (1 - a) * 80 + dy, a)

def blurbg(im, dark=.65):
    b = kenburns(im, 0, 1.0, 1.0, (.5, .5), (.5, .5)).filter(ImageFilter.GaussianBlur(30))
    return grade(b, dark=dark, sat=0, vig=.8)

def shield(d, x, y, s, col, a, dashed=False, width=8):
    pts = [(x - s, y - s * .9), (x, y - s * 1.2), (x + s, y - s * .9), (x + s, y + s * .1), (x, y + s * 1.25), (x - s, y + s * .1)]
    pts.append(pts[0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if not dashed:
            d.line((x0, y0, x1, y1), fill=col + (int(255 * a),), width=width); continue
        n = int(math.hypot(x1 - x0, y1 - y0) / 30)
        for k in range(0, n, 2):
            d.line((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n),
                   fill=col + (int(255 * a),), width=width)

# ================= SCENES =================
@scene(663.95, 666.95)
def card(o, st):
    t = o - 663.95
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(t, .1, .6) * (1 - ramp(t, 2.7, 3.05))
    txt(f, 'CHAPTER 6', W / 2, 360, 40, BOLD, GOLD, a, tracking=12)
    p = r(t, .4, 1.2)
    d.line((W / 2 - 300 * p, 415, W / 2 + 300 * p, 415), fill=GOLD + (int(220 * a),), width=3)
    txt(f, 'THE LAST TIME', W / 2, 520, 120, DBLACK, WHITE, r(t, .6, 1.2) * a, glow=8, tracking=8)
    txt(f, 'AMERICA BROKE', W / 2, 660, 120, DBLACK, RED, r(t, .9, 1.5) * a, glow=8, tracking=8)
    return f

NYSE = '06-01_crowd-outside-nyse-29oct1929_public-domain.jpg'
@scene(666.95, 671.1)
def crash(o, st):
    im = bw(NYSE)
    f = blurbg(im)
    photo_card(f, im, 560, 540, 860, r(o, 667.0, 667.6))
    txt(f, 'OCTOBER', 1300, 330, 60, BLACK, WHITE, r(o, 667.2, 667.6), tracking=10)
    txt(f, '1929', 1300, 460, 190, DBLACK, WHITE, r(o, 668.0, 668.4), glow=10)
    txt(f, 'THE STOCK MARKET', 1300, 640, 54, DBLACK, WHITE, r(o, 669.2, 669.6), tracking=2)
    txt(f, 'CRASHED', 1300, 740, 110, DBLACK, RED, r(o, 670.45, 670.7), glow=10)
    txt(f, 'Crowd outside the New York Stock Exchange, 29 Oct 1929', 1300, 960, 26, MED, GREY, r(o, 667.6, 668.0))
    return f

BR1 = '06-03_breadline-nyc_NARA-195524_public-domain.jpg'
@scene(671.1, 675.75)
def collapse(o, st):
    im = bw(BR1)
    f = grade(kenburns(im, (o - 671.1) / 4.6, 1.02, 1.15, (.5, .45), (.62, .4)), dark=.5, sat=0, vig=.85)
    txt(f, 'THE CLOSEST AMERICA', W / 2, 400, 80, DBLACK, WHITE, r(o, 672.4, 672.8), glow=8)
    txt(f, 'HAS EVER COME TO', W / 2, 500, 80, DBLACK, WHITE, r(o, 673.5, 673.9), glow=8)
    txt(f, 'TOTAL COLLAPSE', W / 2, 640, 120, DBLACK, RED, r(o, 674.75, 675.0), glow=10)
    lower_third(f, 'Breadline, New York', 'THE GREAT DEPRESSION \u00b7 NATIONAL ARCHIVES', o, 671.4)
    return f

BR2 = '06-03_breadline-nyc-1932_NARA-196506_public-domain.jpg'
@scene(675.75, 680.3)
def onein4(o, st):
    im = bw(BR2)
    f = grade(kenburns(im, (o - 675.75) / 4.6, 1.15, 1.02, (.62, .4), (.5, .45)), dark=.5, sat=0, vig=.85)
    txt(f, '1932', 1450, 250, 90, DBLACK, WHITE, r(o, 676.1, 676.5), glow=8)
    d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 677.4, 677.8)
    for i in range(4):
        x = 1240 + i * 140; col = RED if i == 0 else (200, 204, 214)
        e = r(o, 677.5 + i * .1, 677.8 + i * .1) * a
        d.ellipse((x - 30, 380, x + 30, 440), fill=col + (int(255 * e),))
        d.rounded_rectangle((x - 48, 452, x + 48, 580), 26, fill=col + (int(255 * e),))
    txt(f, '1 IN 4', 1450, 680, 120, DBLACK, RED, r(o, 677.6, 677.9), glow=8)
    txt(f, 'AMERICAN WORKERS HAD NO JOB', 1450, 790, 40, BLACK, WHITE, r(o, 678.4, 678.8), tracking=2)
    lower_third(f, 'Breadline, New York City', '1932 \u00b7 NATIONAL ARCHIVES', o, 676.0)
    return f

TENT = '06-05_migrant-mother-with-baby-at-tent_Lange-1936_LOC-fsa-8b29523_public-domain.jpg'
MM = '06-04_migrant-mother_Dorothea-Lange-1936_LOC-fsa-8b29516_public-domain.jpg'
@scene(680.3, 693.75)
def lange(o, st):
    if o < 686.45:
        im = bw(TENT)
        f = grade(kenburns(im, (o - 680.3) / 6.2, 1.0, 1.12, (.4, .5), (.33, .45)), dark=.25, sat=0, vig=.8)
        txt(f, '1936', 1560, 220, 110, DBLACK, WHITE, r(o, 680.55, 680.95), glow=8)
        lower_third(f, 'Photographer Dorothea Lange', 'PEA PICKERS\u2019 CAMP, CALIFORNIA', o, 682.0)
        credit(f, 'Dorothea Lange, 1936 \u00b7 Library of Congress')
        a = 1 - ramp(o, 686.1, 686.45)
        if a < 1: f = Image.blend(Image.new('RGB', (W, H)), f, a)
        return f
    im = bw(MM)
    f = blurbg(im, .7)
    pa = r(o, 686.45, 687.0)
    photo_card(f, im, 560, 530, 800 + int(30 * ramp(o, 686.45, 693.75)), pa)
    txt(f, 'FLORENCE OWENS', 1360, 360, 70, DBLACK, WHITE, r(o, 686.6, 687.0))
    txt(f, 'THOMPSON', 1360, 450, 70, DBLACK, WHITE, r(o, 687.3, 687.7))
    txt(f, 'MOTHER OF SEVEN', 1360, 570, 44, BLACK, GOLD, r(o, 688.3, 688.7), tracking=4)
    txt(f, '32 YEARS OLD', 1360, 635, 44, BLACK, GOLD, r(o, 689.6, 690.0), tracking=4)
    txt(f, 'THE FACE OF A WHOLE DECADE', 1360, 790, 44, DBLACK, WHITE, r(o, 692.4, 692.8), glow=6, tracking=2)
    txt(f, '\u201cMigrant Mother\u201d \u00b7 Dorothea Lange, 1936', 1360, 930, 26, MED, GREY, pa)
    txt(f, 'Library of Congress', 1360, 968, 26, MED, GREY, pa)
    return f

@scene(693.75, 699.65)
def savings(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'FOR MILLIONS OF FAMILIES, THE DEEPEST WOUND', W / 2, 150, 44, DBLACK, WHITE, r(o, 693.9, 694.3), tracking=1)
    a1 = r(o, 696.5, 696.8)
    txt(f, 'LOSING A JOB', 560, 300, 60, DBLACK, (200, 204, 214), a1)
    if o > 697.6:
        p = ease(ramp(o, 697.6, 697.9)); w = 440
        d.line((560 - w / 2, 300, 560 - w / 2 + w * p, 300), fill=RED + (255,), width=8)
    txt(f, 'LOSING THEIR SAVINGS', 1300, 300, 60, DBLACK, RED, r(o, 698.2, 698.5), glow=6)
    dr = ease(ramp(o, 698.4, 699.6))
    v = 10000 * (1 - dr)
    acct(f, r(o, 694.0, 694.5), f'${v:,.2f}', y=680, col=RED if dr > .98 else WHITE)
    return f

@scene(699.65, 709.4)
def nopromise(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'BACK THEN', W / 2, 140, 46, BLACK, GREY, r(o, 700.0, 700.4), tracking=8)
    failed = ramp(o, 704.9, 705.2)
    col = tuple(int(WHITE[k] + (RED[k] - WHITE[k]) * failed) for k in range(3))
    R.bank_icon(f, W / 2, 520, col, r(o, 699.8, 700.2), glow=failed > 0)
    sa = r(o, 701.8, 702.2)
    shield(d, W / 2, 500, 250, GREY, sa * .8, dashed=True, width=6)
    txt(f, 'NO GOVERNMENT PROMISE BEHIND YOUR BANK', W / 2, 820, 44, DBLACK, WHITE, r(o, 702.0, 702.4) * (1 - ramp(o, 704.0, 704.3)), tracking=1)
    txt(f, 'IF YOUR BANK FAILED\u2026', W / 2, 820, 54, DBLACK, RED, r(o, 704.3, 704.6) * (1 - ramp(o, 707.2, 707.4)))
    if o > 705.5:
        p = ramp(o, 705.5, 706.9)
        coin(f, st, W / 2 + 330, 470 + 260 * ease(p), 1 - p, size=150)
    txt(f, 'YOUR MONEY COULD SIMPLY BE GONE', W / 2, 920, 44, BLACK, WHITE, r(o, 706.6, 706.9) * (1 - ramp(o, 707.2, 707.4)), tracking=2)
    txt(f, 'AND BANKS WERE FAILING EVERYWHERE', W / 2, 860, 56, DBLACK, RED, r(o, 707.5, 707.9), glow=6)
    return f

@scene(709.4, 715.55)
def nine(o, st):
    f = bg_glow().copy()
    if 'ic' not in st:
        L = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); R.bank_icon(L, 150, 150, (255, 255, 255), 1)
        m = L.resize((44, 44), Image.LANCZOS).getchannel('A'); st['ic'] = {}
        for nm, c in [('g', (110, 116, 130)), ('r', RED)]:
            im = Image.new('RGBA', (44, 44), c + (255,)); im.putalpha(m); st['ic'][nm] = im
    txt(f, '1930 \u2013 1933', W / 2, 140, 80, DBLACK, WHITE, r(o, 709.6, 710.0), glow=6)
    a = r(o, 709.8, 710.3)
    p = ease(ramp(o, 712.5, 714.6))
    n = 0
    for i in range(300):
        row, col = divmod(i, 25)
        x, y = 360 + col * 50, 250 + row * 46
        red = (i * 0.61803) % 1 < p * .37
        put(f, st['ic']['r' if red else 'g'], x, y, a * (.95 if red else .5))
        n += red
    cnt = int(9000 * p / 100) * 100
    txt(f, f'ABOUT {cnt:,}' if p < 1 else 'ABOUT 9,000', W / 2, 890, 90, DBLACK, RED, r(o, 712.5, 712.8), glow=8)
    txt(f, 'AMERICAN BANKS SHUT THEIR DOORS', W / 2, 985, 44, BLACK, WHITE, r(o, 714.2, 714.6), tracking=2)
    source_tag(f, 'SOURCE: FDIC', r(o, 712.5, 712.9))
    return f

GATES = '06-06_crowd-at-closed-bank-gates-nyc_NYWT-LOC-cph-3c30861.jpg'
@scene(715.55, 724.0)
def rumor(o, st):
    im = bw(GATES)
    f = grade(kenburns(im, (o - 715.55) / 8.5, 1.0, 1.15, (.5, .5), (.42, .55)), dark=.62, sat=0, vig=.85)
    txt(f, 'IT ALWAYS BEGAN THE SAME WAY', W / 2, 150, 50, DBLACK, WHITE, r(o, 715.7, 716.1), tracking=2)
    for wd, ts, x in [('A RUMOR', 717.85, 520), ('\u2192', 718.4, 960), ('A RUSH', 718.75, 1400)]:
        txt(f, wd, x, 320, 90, DBLACK, HL if wd != '\u2192' else WHITE, r(o, ts, ts + .2), glow=8)
    ra = r(o, 721.2, 721.5); ImageDraw.Draw(f, 'RGBA').rounded_rectangle((W / 2 - 560, 420, W / 2 + 560, 595), 24, fill=(8, 9, 13, int(200 * ra)))
    txt(f, 'THE RUSH ITSELF DESTROYED BANKS', W / 2, 470, 56, DBLACK, RED, r(o, 721.2, 721.5), glow=6)
    txt(f, 'THAT MIGHT HAVE SURVIVED', W / 2, 545, 56, DBLACK, RED, r(o, 722.3, 722.6), glow=6)
    lower_third(f, 'Police tell depositors their bank is closed', 'NEW YORK, 1933 \u00b7 LIBRARY OF CONGRESS', o, 716.2)
    return f

@scene(724.0, 730.62)
def svb(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'THE SAME FEAR', W / 2, 150, 60, DBLACK, WHITE, r(o, 724.1, 724.5), tracking=3)
    a1 = r(o, 725.8, 726.2); a2 = r(o, 727.5, 727.9)
    for x, a, top, big, sub, col in [(560, a1, 'SILICON VALLEY BANK, 2023', 'ONE DAY', 'the run from Chapter 1', RED),
                                     (1360, a2, '1930s', 'MONTHS', 'bank after bank', GREY)]:
        d.rounded_rectangle((x - 340, 300, x + 340, 760), 26, fill=(24, 27, 36, int(240 * a)), outline=col + (int(255 * a),), width=4)
        txt(f, top, x, 380, 36, BLACK, col, a, tracking=3)
        txt(f, big, x, 540, 120, DBLACK, WHITE, a, glow=6)
        txt(f, sub, x, 680, 32, MED, GREY, a)
    txt(f, 'IT ENDED THE SAME WAY.', W / 2, 900, 64, DBLACK, RED, r(o, 729.4, 729.7), glow=6)
    return f

@scene(730.62, 734.45)
def edge(o, st):
    im = bw(GATES)
    f = grade(kenburns(im, .3, 1.25, 1.25, (.3, .5), (.3, .5)).filter(ImageFilter.GaussianBlur(6)), dark=.75, sat=0, vig=.9)
    txt(f, 'MARCH 1933', W / 2, 430, 150, DBLACK, WHITE, r(o, 730.9, 731.4), glow=10)
    txt(f, 'THE COUNTRY WAS ON THE EDGE', W / 2, 620, 64, DBLACK, RED, r(o, 733.3, 733.7), glow=6, tracking=2)
    return f

NR = '06-02_newsreel-FDR-1932-DNC_universal-newsreel.webm'
@scene(734.45, 739.55)
def fdr(o, st):
    if 'v' not in st: st['v'] = Clip(C + NR, 186.0, int(6 * FPS) + 10, y=60)
    f = grade(st['v'].next(), dark=.2, sat=0, vig=.75)
    lower_third(f, 'Franklin D. Roosevelt', 'THE NEW PRESIDENT', o, 735.6)
    txt(f, 'DID SOMETHING NO PRESIDENT HAD DONE BEFORE', W / 2, 960, 44, DBLACK, WHITE, r(o, 737.2, 737.6), glow=6, tracking=1)
    credit(f, 'Filmed 1932 \u00b7 Universal Newsreel')
    return f

DESK = '06-07_FDR-at-desk-22mar1933_Underwood-NatPhotoCo-LOC-npcc-28331.jpg'
@scene(739.55, 741.6)
def closed(o, st):
    im = bw(DESK)
    f = grade(kenburns(im, (o - 739.55) / 2.1, 1.0, 1.08, (.5, .45), (.52, .4)), dark=.35, sat=0, vig=.8)
    a = r(o, 739.75, 739.95)
    if a > 0:
        L = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle((20, 20, 880, 280), 20, outline=RED + (255,), width=12)
        txt(L, 'EVERY BANK', 450, 100, 70, DBLACK, RED, 1)
        txt(L, 'CLOSED', 450, 205, 100, DBLACK, RED, 1)
        L = L.rotate(-8, expand=True, resample=Image.BICUBIC)
        s = 1.3 - .3 * a
        L = L.resize((int(L.width * s), int(L.height * s)), Image.BICUBIC)
        put(f, L, 1400, 300, a)
    lower_third(f, 'Franklin D. Roosevelt at his desk', 'MARCH 1933 \u00b7 LIBRARY OF CONGRESS', o, 739.8)
    return f

MICS = '06-09_FDR-fireside-chat-microphones-1937_Harris-Ewing-LOC-hec-47304_public-domain.jpg'
@scene(741.6, FQ)
def radio(o, st):
    im = bw(MICS)
    f = grade(kenburns(im, (o - 741.6) / 2.7, 1.0, 1.1, (.55, .5), (.5, .42)), dark=.3, sat=0, vig=.8)
    txt(f, 'THEN HE WENT ON THE RADIO', W / 2, 140, 60, DBLACK, WHITE, r(o, 741.75, 742.1), glow=8, tracking=2)
    lower_third(f, 'Roosevelt at the radio microphones', 'A LATER FIRESIDE CHAT, 1937 \u00b7 HARRIS & EWING / LOC', o, 742.4)
    return f

# FDR's real voice: animated waveform + word captions, in real time
try:
    FW = json.load(open(os.environ.get('VIDWORK', '/tmp/vidwork/') + 'asr/fdrclip.json'))
except OSError:
    FW = []   # only needed to render Chapter 6 of the first video
def _env():
    with wave.open(C + '06-08_FDR-voice-epidemic-of-bank-failures.wav') as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels())[:, 0]
        sr = w.getframerate()
    hop = sr // 60
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    return e / e.max()
try:
    FENV = _env()
except Exception:
    FENV = np.zeros(1)
@scene(FQ, 748.3)
def voice(o, st):
    t = CUR['T'] - FQ_T0; tc = CUR['T'] - FDR_AT
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(t, 0, .4) * (1 - ramp(t, 5.85, 6.05))
    txt(f, 'HIS REAL VOICE', W / 2, 170, 34, BLACK, GOLD, a, tracking=10)
    txt(f, 'FRANKLIN D. ROOSEVELT \u00b7 RADIO ADDRESS ON THE BANKING CRISIS', W / 2, 235, 30, BOLD, GREY, a, tracking=3)
    # waveform bars
    nb = 64
    for k in range(nb):
        idx = int((tc - (nb - 1 - k) * 0.03) * 60)
        v = FENV[idx] if 0 <= idx < len(FENV) else 0
        h = 8 + 170 * v
        x = W / 2 - nb * 13 + k * 26
        d.rounded_rectangle((x - 7, 480 - h, x + 7, 480 + h), 7, fill=GOLD + (int(230 * a),))
    # captions: two lines, words light up as he says them
    lines = [FW[:7], FW[7:]]
    for li, ws in enumerate(lines):
        texts = [w for w, _ in ws]; full = ' '.join(texts)
        fs = 66; fnt = font(DBLACK, fs); x = W / 2 - fnt.getlength(full) / 2; y = 760 + li * 95
        for w, ts in ws:
            on = ramp(tc, ts - .05, ts + .1)
            col = tuple(int((95, 100, 115)[k] + (WHITE[k] - (95, 100, 115)[k]) * on) for k in range(3))
            txt(f, w, x, y, fs, DBLACK, col, a, anchor='l')
            x += fnt.getlength(w + ' ')
    txt(f, '12 MARCH 1933', W / 2, 1000, 30, BOLD, GOLD, a, tracking=6)
    credit(f, 'Audio: Fireside Chat 1, 12 Mar 1933 \u00b7 public domain')
    return f

FD = '06-10_FDIC-sign-washington-dc_GEdwardJohnson_CC-BY-4.0.jpg'
@scene(748.3, 754.6)
def fdic(o, st):
    im = still(FD)
    f = grade(kenburns(im, (o - 748.3) / 6.3, 1.0, 1.45, (.5, .45), (.56, .55)), dark=.35, sat=.6, vig=.8)
    txt(f, 'JUNE 1933', 330, 160, 70, DBLACK, WHITE, r(o, 748.7, 749.1), glow=8)
    txt(f, 'CONGRESS CREATES THE FDIC', 330, 240, 36, BLACK, GOLD, r(o, 749.8, 750.2), anchor='c', tracking=2)
    t2 = r(o, 751.3, 751.7)
    d = ImageDraw.Draw(f, 'RGBA')
    d.rounded_rectangle((W / 2 - 620, 860, W / 2 + 620, 1000), 24, fill=(10, 12, 18, int(220 * t2)))
    txt(f, 'IF YOUR BANK FAILS,', W / 2, 900, 46, DBLACK, WHITE, t2)
    txt(f, 'YOU\u2019LL BE PAID BACK.', W / 2, 960, 46, DBLACK, GREEN, r(o, 753.5, 753.8))
    credit(f, 'Photo: G. Edward Johnson, CC BY 4.0')
    return f

@scene(754.6, 763.1)
def limit(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 754.7, 755.1)
    shield(d, W / 2, 500, 330, GREEN, a * .35, width=10)
    txt(f, 'INSURED UP TO', W / 2, 340, 36, BLACK, GREY, a, tracking=6)
    p = ease(ramp(o, 760.0, 762.6))
    v = 2500 + (250000 - 2500) * p
    txt(f, f'${v:,.0f}', W / 2, 480, 120 + int(20 * p), DBLACK, WHITE if p < 1 else GREEN, r(o, 758.2, 758.6), glow=8)
    txt(f, '1934' if o < 760.0 else 'TODAY', W / 2, 620, 54, DBLACK, GOLD, r(o, 755.6, 756.0), tracking=6)
    txt(f, 'per depositor, per bank', W / 2, 700, 34, MED, GREY, r(o, 761.0, 761.4))
    source_tag(f, 'SOURCE: FDIC', a)
    return f

@scene(763.1, 768.12)
def rescues(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'EVERY RESCUE YOU\u2019VE SEEN IN THIS VIDEO', W / 2, 220, 54, DBLACK, WHITE, r(o, 763.3, 763.7), tracking=1)
    for i, nm in enumerate(CHAP[:5]):
        e = r(o, 764.0 + i * .2, 764.3 + i * .2)
        y = 360 + i * 80
        txt(f, '\u2713  ' + nm, 640, y, 46, 'InterDisplay-SemiBold.otf', GREEN, e, anchor='l')
    p = ease(ramp(o, 766.0, 766.8))
    if p > 0:
        d.line((1150, 520, 1150 + 120 * p, 520), fill=GOLD + (255,), width=8)
        d.polygon([(1150 + 120 * p + 24, 520), (1150 + 120 * p, 502), (1150 + 120 * p, 538)], fill=GOLD + (255,))
    txt(f, 'BEGAN IN', 1500, 470, 40, BLACK, GOLD, r(o, 766.3, 766.6), tracking=4)
    txt(f, '1930\u201333', 1500, 560, 90, DBLACK, GOLD, r(o, 766.9, 767.3), glow=8)
    return f

# Dow Jones Industrial Average: 1929 peak (3 Sep 1929), year-end closes, 1932 low (8 Jul 1932), back above the 1929 peak Nov 1954
DOW = [(1929.0, 300.0), (1929.67, 381.17), (1929.99, 248.48), (1930.99, 164.58), (1931.99, 77.90), (1932.52, 41.22), (1932.99, 59.93),
       (1933.99, 99.90), (1934.99, 104.04), (1935.99, 144.13), (1936.99, 179.90), (1937.99, 120.85), (1938.99, 154.76),
       (1939.99, 150.24), (1940.99, 131.13), (1941.99, 110.96), (1942.99, 119.40), (1943.99, 135.89), (1944.99, 152.32),
       (1945.99, 192.91), (1946.99, 177.20), (1947.99, 181.16), (1948.99, 177.30), (1949.99, 200.13), (1950.99, 235.41),
       (1951.99, 269.23), (1952.99, 291.90), (1953.99, 280.90), (1954.89, 382.0), (1954.99, 404.39)]
@scene(768.12, 800)
def dow(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < VEND:
        X = lambda yr: 200 + (yr - 1929) / 26 * 1520
        Y = lambda v: 900 - v / 420 * 640
        a = r(o, 768.2, 768.6)
        txt(f, 'THE STOCK MARKET', W / 2, 110, 50, DBLACK, WHITE, a, tracking=3)
        d.line((180, 900, 1760, 900), fill=(90, 96, 110, int(255 * a)), width=3)
        for yr in (1929, 1932, 1940, 1950, 1954):
            txt(f, str(yr), X(yr), 940, 30, BOLD, GOLD if yr in (1929, 1954) else GREY, a)
        pk = Y(381.17)
        for x in range(200, 1720, 30): d.line((x, pk, x + 15, pk), fill=GOLD + (int(200 * a),), width=3)
        txt(f, '1929 PEAK', 260, pk - 30, 30, BLACK, GOLD, a, anchor='l', tracking=3)
        p = ease(ramp(o, 769.0, 774.4)); yr_end = 1929 + 26 * p
        pts = [(X(y), Y(v)) for y, v in DOW if y <= yr_end]
        if len(pts) > 1: d.line(pts, fill=WHITE + (255,), width=6, joint='curve')
        if o > 769.6:
            txt(f, '\u221289%', X(1932.52), Y(41.22) + 50, 50, DBLACK, RED, r(o, 769.6, 770.0))
        txt(f, 'DIDN\u2019T GET BACK TO ITS 1929 PEAK UNTIL 1954', W / 2, 190, 40, BLACK, WHITE, r(o, 770.3, 770.7), tracking=1)
        if o > 774.0:
            e = r(o, 774.0, 774.4)
            d.line((X(1929.67), 300, X(1954.89), 300), fill=RED + (int(255 * e),), width=5)
            for xx in (X(1929.67), X(1954.89)): d.line((xx, 280, xx, 320), fill=RED + (int(255 * e),), width=5)
            txt(f, '25 YEARS', W / 2, 262, 56, DBLACK, RED, e, glow=6)
        ga = r(o, 775.6, 775.9)
        d.rounded_rectangle((W / 2 - 470, 540, W / 2 + 470, 680), 24, fill=(10, 12, 18, int(230 * ga)))
        txt(f, 'A WHOLE GENERATION', W / 2, 610, 80, DBLACK, WHITE, ga, glow=10)
        source_tag(f, 'DATA: DOW JONES INDUSTRIAL AVERAGE', a)
        return f
    a = r(o, VEND, VEND + .4)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, BOLD, GOLD, a, anchor='l', tracking=5)
    coin(f, st, 400, 520, a, size=260)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        col = GREEN if i < 5 else RED
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, BOLD, col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE, a, anchor='l')
    txt(f, 'BROKE. 25 YEARS TO RECOVER.', 790, 860, 30, BLACK, RED, r(o, VEND + .6, VEND + 1.0), anchor='l', tracking=3)
    e = 1 - ramp(o, VEND + TAIL - 0.8, VEND + TAIL - 0.1)
    if e < 1: f = Image.blend(Image.new('RGB', (W, H)), f, e)
    return f

def frame_at(T, states):
    CUR['T'] = T
    o = to_orig(T)
    for i, (a, b, fn) in enumerate(SC):
        if a <= o < b:
            return fn(o, states.setdefault(i, {}))
    return Image.new('RGB', (W, H))

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for o in [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]:
            T = to_new(o) if o > 0 else -o
            frame_at(T, {}).save(f'{out}_{o:06.2f}.jpg', quality=85)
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
