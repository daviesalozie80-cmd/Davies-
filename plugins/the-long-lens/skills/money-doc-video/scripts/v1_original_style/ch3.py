#!/usr/bin/env python3
"""Chapter 3: The Contagion. Scenes are defined in ORIGINAL voiceover time."""
import os
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import (W, H, FPS, GOLD, HL, RED, WHITE, GREY, txt, put, grade, Video, still, kenburns,
                    lower_third, bg_glow, ramp, ease, eout, font)
from ch1 import credit, framed, coin, GREEN, CHAP
from ch2 import dc, card_ch, source_tag, person

C = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
V0 = 383.8
LEAD = 3.0
GAPS = [(395.55, 0.8), (413.55, 0.6), (441.15, 0.8), (454.8, 0.5)]
VEND = 457.0
TAIL = 2.5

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

# ---- £1 coin sprite
def gbp(st, size):
    k = ('gbp', size)
    if k not in st:
        im = Image.open(C + '03-02_pound-coin-graphic_own.png').convert('RGBA')
        st[k] = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
    return st[k]

def drop_coin(f, st, x, y, t, size=360):
    """coin falls in from above with a small bounce; t = seconds since drop start"""
    if t <= 0: return
    p = min(t / .35, 1)
    yy = y - (1 - p * p) * 500
    if t > .35: yy = y - abs(math.sin((t - .35) * 18)) * 30 * math.exp(-(t - .35) * 9)
    cs = gbp(st, size)
    sh = Image.new('RGBA', (cs.width + 120, cs.height + 120), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 170), (60, 80), cs.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(22))
    put(f, sh, x + 14, y + 14, min(1, t / .35))
    put(f, cs, x, yy, min(1, t / .15))

# ---- stylised map: dotted grid and three places
PL = {'US': (430, 520, 'UNITED STATES'), 'UK': (1170, 360, 'BRITAIN'), 'CH': (1330, 500, 'SWITZERLAND')}
def mapbg(f, a):
    d = ImageDraw.Draw(f, 'RGBA')
    for x in range(120, 1820, 40):
        for y in range(200, 900, 40):
            d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(90, 96, 110, int(90 * a)))
    return d

def place(f, d, k, a, col=WHITE, sub=None, pulse=0.0):
    if a <= 0: return
    x, y, name = PL[k]
    rr = 14 + 30 * pulse
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(160 * a * (1 - pulse)),), width=3)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=col + (int(255 * a),))
    txt(f, name, x, y + 50, 30, 'Inter-Bold.otf', col, a, tracking=4)
    if sub: txt(f, sub, x, y + 88, 24, 'Inter-Medium.otf', GREY, a, tracking=2)

def arc(d, k1, k2, p, col=RED, h=180):
    if p <= 0: return
    (x1, y1, _), (x2, y2, _) = PL[k1], PL[k2]
    pts = []
    for i in range(int(60 * p) + 1):
        s = i / 60
        pts.append((x1 + (x2 - x1) * s, y1 + (y2 - y1) * s - h * math.sin(math.pi * s)))
    if len(pts) > 1: d.line(pts, fill=col + (230,), width=5)
    x, y = pts[-1]; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (255,))

# ================= SCENES =================
@scene(380.8, 383.85)
def card(o, st): return card_ch(o, 380.8, 3, 'THE CONTAGION')

@scene(383.85, 389.0)
def britain(o, st):
    f = bg_glow().copy(); a = r(o, 383.9, 384.3)
    d = mapbg(f, a)
    place(f, d, 'US', a, RED, 'SVB FAILED, 10 MARCH')
    p = ease(ramp(o, 384.6, 386.0))
    arc(d, 'US', 'UK', p)
    place(f, d, 'UK', r(o, 385.6, 386.0), WHITE, 'SILICON VALLEY BANK UK', pulse=(o * .8) % 1)
    txt(f, 'SVB\u2019S BRITISH ARM', W / 2, 160, 40, 'Inter-Black.otf', GOLD, r(o, 385.4, 385.8), tracking=6)
    txt(f, 'thousands of customers', 1170, 230, 34, 'Inter-Medium.otf', WHITE, r(o, 387.2, 387.6))
    return f

HT = '03-02_hsbc-tower-london_mattbuck_CC-BY-SA.jpg'
@scene(389.0, 393.7)
def hsbc(o, st):
    im = still(HT)
    f = grade(kenburns(im, (o - 389.0) / 4.7, 1.0, 1.15, (.5, .45), (.52, .32)), dark=.25, sat=.85)
    txt(f, 'MONDAY MORNING', 1580, 300, 64, 'InterDisplay-Black.otf', WHITE, r(o, 389.2, 389.6), glow=4)
    txt(f, '13 MARCH 2023', 1580, 370, 32, 'Inter-Bold.otf', GOLD, r(o, 390.2, 390.6), tracking=6)
    lower_third(f, 'Sold to HSBC', 'HSBC TOWER, CANARY WHARF, LONDON', o, 391.6)
    credit(f, 'Photo: mattbuck, CC BY-SA')
    return f

HS = '03-01_hsbc-acquires-svb-uk-for-1-pound_13mar2023.png'
@scene(393.7, 396.3)
def onepound(o, st):
    f = bg_glow().copy(); t = o - 393.7
    dc(f, HS, (450, 340, 1450, 1000), [(18, 302, 156, 334), (18, 616, 626, 656)], t, [(.0, .3), (.4, 1.3)],
       zoom=1.15, focus=lambda t: (500, 330), drift=.01)
    source_tag(f, 'SOURCE: HSBC HOLDINGS MEDIA RELEASE, 13 MARCH 2023', r(o, 393.8, 394.2))
    drop_coin(f, st, 1690, 800, o - 395.0, 300)
    return f

@scene(396.3, 398.4)
def choc(o, st):
    fr = vid(st, 'v', '03-03_chocolate-bar_AI-google-flow_720p.mp4', 1.0, 2.6)
    f = grade(fr, dark=.35, sat=.85, vig=.8)
    cs = gbp(st, 300); put(f, cs, 360, 600, 1)
    txt(f, 'A WHOLE BANK', 360, 250, 64, 'InterDisplay-Black.otf', WHITE, r(o, 396.35, 396.7), glow=6)
    txt(f, '=', 760, 600, 120, 'InterDisplay-Black.otf', HL, r(o, 397.3, 397.5), glow=8)
    txt(f, 'THE PRICE OF A CHOCOLATE BAR', W / 2, 960, 54, 'InterDisplay-Black.otf', HL, r(o, 397.5, 397.9), glow=8)
    return f

@scene(398.4, 403.2)
def swiss(o, st):
    f = bg_glow().copy(); a = 1.0
    d = mapbg(f, 1)
    place(f, d, 'US', 1, RED); arc(d, 'US', 'UK', 1)
    place(f, d, 'UK', 1, RED)
    p = ease(ramp(o, 398.9, 400.3))
    arc(d, 'UK', 'CH', p, h=30)
    place(f, d, 'CH', r(o, 399.8, 400.2), WHITE, pulse=(o * .8) % 1)
    txt(f, 'THE FEAR CROSSES INTO SWITZERLAND', W / 2, 160, 40, 'Inter-Black.otf', RED, r(o, 398.6, 399.0), tracking=4)
    txt(f, 'home of the world\u2019s most famous banking system', W / 2, 960, 38, 'Inter-Medium.otf', WHITE, r(o, 400.8, 401.3))
    return f

@scene(403.2, 406.3)
def escher(o, st):
    f = bg_glow().copy(); a = r(o, 403.25, 403.8)
    framed(f, '03-04_alfred-escher-portrait_public-domain.jpg', 560, 470, 620, a, 'Alfred Escher', 'FOUNDER OF CREDIT SUISSE', bw=True)
    txt(f, 'CREDIT SUISSE', 1330, 400, 80, 'InterDisplay-Black.otf', WHITE, r(o, 403.4, 403.8))
    txt(f, 'FOUNDED', 1330, 500, 34, 'Inter-Bold.otf', GREY, r(o, 404.7, 405.0), tracking=6)
    txt(f, '1856', 1330, 610, 140, 'InterDisplay-Black.otf', GOLD, r(o, 405.2, 405.6), glow=8)
    txt(f, 'Portrait: unknown photographer, 19th century (public domain)', 560, 1030, 20, 'Inter-Medium.otf', GREY, a * .9)
    return f

@scene(406.3, 409.1)
def railway(o, st):
    im = still('03-04_swiss-railway-aarau-station-1870s_public-domain.jpg', bw=True)
    f = grade(kenburns(im, (o - 406.3) / 2.8, 1.05, 1.18, (.6, .55), (.72, .58)), bw=True, grain=9, vig=.7, warm=.08)
    txt(f, 'TO PAY FOR SWITZERLAND\u2019S', 140, 160, 44, 'InterDisplay-Bold.otf', WHITE, r(o, 406.5, 406.9), anchor='l')
    txt(f, 'FIRST RAILWAYS', 140, 240, 76, 'InterDisplay-Black.otf', GOLD, r(o, 407.6, 408.0), anchor='l', glow=6)
    txt(f, 'A Swiss railway station, 1870s \u00b7 public domain', 1860, 1040, 20, 'Inter-Medium.otf', (200, 200, 200), .85, anchor='r')
    return f

@scene(409.1, 413.6)
def years(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 409.1, 409.5)
    X0, X1, y = 220, 1700, 560
    p = ease(ramp(o, 409.2, 413.0))
    d.line((X0, y, X0 + (X1 - X0) * p, y), fill=GOLD + (int(255 * a),), width=6)
    txt(f, '1856', X0, y + 60, 40, 'InterDisplay-Bold.otf', WHITE, a)
    X = lambda yr: X0 + (yr - 1856) / (2023 - 1856) * (X1 - X0)
    for lab, yrs, ts, up in [('TWO WORLD WARS', (1914, 1939), 409.8, True), ('THE GREAT DEPRESSION', (1929,), 410.6, False), ('2008 CRASH', (2008,), 411.1, True)]:
        e = r(o, ts, ts + .3)
        if e <= 0: continue
        for yr in yrs: d.ellipse((X(yr) - 10, y - 10, X(yr) + 10, y + 10), fill=WHITE + (int(255 * e),))
        xm = sum(X(v) for v in yrs) / len(yrs)
        txt(f, lab, xm, y - 60 if up else y + 60, 26, 'Inter-Bold.otf', GREY, e, tracking=2)
        txt(f, '\u2713 SURVIVED', xm, y - 100 if up else y + 100, 24, 'Inter-Black.otf', GREEN, e, tracking=2)
    n = int(167 * ease(ramp(o, 411.7, 413.3)))
    txt(f, f'{n} YEARS', W / 2, 260, 120, 'InterDisplay-Black.otf', GOLD, r(o, 411.7, 412.0), glow=8)
    return f

CS = '00-10_credit-suisse-paradeplatz_ThomasWolf_CC-BY-SA-3.0-DE.jpg'
@scene(413.6, 416.5)
def died(o, st):
    im = still(CS)
    f = grade(kenburns(im, (o - 413.6) / 2.9, 1.1, 1.2, (.5, .5), (.5, .45)), dark=.55, sat=.15, vig=.8)
    txt(f, 'IT DID NOT SURVIVE', W / 2, 420, 90, 'InterDisplay-Black.otf', WHITE, r(o, 413.75, 414.1), glow=4)
    txt(f, 'MARCH 2023', W / 2, 560, 130, 'InterDisplay-Black.otf', RED, r(o, 415.0, 415.3), glow=12)
    credit(f, 'Photo: \u00a9 Thomas Wolf, www.foto-tw.de, CC BY-SA 3.0 DE')
    return f

FN = '03-05_finma-approves-ubs-cs-merger_19mar2023.png'
@scene(416.5, 425.1)
def finma(o, st):
    f = bg_glow().copy(); t = o - 416.5
    foc = lambda t: (418, 640 - 460 * ease(ramp(t, 2.8, 3.6)))
    dc(f, FN, (355, 320, 1190, 1020),
       [(14, 620, 735, 650), (14, 648, 735, 678), (14, 676, 318, 702), (14, 16, 132, 46), (14, 222, 594, 258)], t,
       [(.4, 1.0), (1.0, 1.6), (1.6, 2.1), (3.3, 4.0), (6.3, 8.2)], zoom=1.45, focus=foc, drift=.0)
    source_tag(f, 'SOURCE: FINMA (SWISS FINANCIAL MARKET SUPERVISORY AUTHORITY), PRESS RELEASE, 19 MARCH 2023', r(o, 416.6, 417.0))
    txt(f, 'INVESTORS RUN', W / 2, 1010, 40, 'Inter-Black.otf', RED, r(o, 417.4, 417.8) * (1 - ramp(o, 419.0, 419.3)), tracking=6)
    txt(f, 'SUNDAY, 19 MARCH 2023', W / 2, 1010, 40, 'Inter-Black.otf', GOLD, r(o, 419.6, 420.0) * (1 - ramp(o, 422.4, 422.7)), tracking=6)
    txt(f, 'UBS TAKES OVER CREDIT SUISSE', W / 2, 1010, 40, 'Inter-Black.otf', WHITE, r(o, 423.0, 423.4), tracking=4)
    return f

@scene(425.1, 427.9)
def ubs(o, st):
    im = still('03-05_ubs-headquarters-zurich_AnkKumar_CC-BY-SA-4.0.jpg')
    im = im.crop((0, 0, int(im.width * .62), int(im.width * .62 * 9 / 16)))
    f = grade(kenburns(im, (o - 425.1) / 2.8, 1.0, 1.1, (.4, .5), (.35, .45)), dark=.4, sat=.8, vig=.75)
    txt(f, 'FOR FAR LESS', 1540, 380, 80, 'InterDisplay-Black.otf', WHITE, r(o, 425.2, 425.6), glow=6)
    txt(f, 'than it had been worth', 1540, 470, 38, 'Inter-Medium.otf', WHITE, r(o, 426.2, 426.6))
    txt(f, 'JUST DAYS EARLIER', 1540, 540, 44, 'Inter-Black.otf', RED, r(o, 426.9, 427.3), tracking=3)
    credit(f, 'Photo: Ank Kumar, CC BY-SA 4.0')
    return f

FO = '03-06_fortune-cs-17B-bonds-worthless_19mar2023.png'
@scene(427.9, 433.65)
def bonds(o, st):
    f = bg_glow().copy()
    if o < 431.8:
        t = o - 427.9
        dc(f, FO, (95, 215, 945, 615), [(365, 54, 806, 112), (14, 114, 352, 172), (14, 370, 212, 392)], t,
           [(1.6, 2.8), (2.8, 3.4), (.2, .6)], zoom=1.6, drift=.015)
        source_tag(f, 'SOURCE: FORTUNE / BLOOMBERG, 19 MARCH 2023', r(o, 428.0, 428.4))
        return f
    a = r(o, 431.8, 432.1)
    txt(f, '$17 BILLION', W / 2, 460, 170, 'InterDisplay-Black.otf', WHITE, a * (1 - ramp(o, 432.2, 432.35)), glow=10)
    txt(f, '$0', W / 2, 460, 200, 'InterDisplay-Black.otf', RED, r(o, 432.35, 432.5), glow=12)
    txt(f, 'OF CREDIT SUISSE\u2019S RISKIEST BONDS', W / 2, 620, 40, 'Inter-Bold.otf', GREY, a, tracking=4)
    txt(f, 'WIPED OUT. COMPLETELY.', W / 2, 760, 80, 'InterDisplay-Black.otf', RED, r(o, 432.8, 433.1), glow=8)
    return f

@scene(433.65, 438.0)
def three(o, st):
    f = bg_glow().copy(); d = mapbg(f, 1)
    arc(d, 'US', 'UK', 1); arc(d, 'UK', 'CH', 1, h=30)
    for k, sub, ts in [('US', '10 MARCH', 433.7), ('UK', '13 MARCH', 434.0), ('CH', '19 MARCH', 434.3)]:
        place(f, d, k, 1, RED, sub if o > 434.8 else None, pulse=((o - ts) * .9) % 1 if o > ts else 0)
    txt(f, 'THREE COUNTRIES.', 700, 160, 64, 'InterDisplay-Black.otf', WHITE, r(o, 433.75, 434.1))
    txt(f, 'TEN DAYS.', 1340, 160, 64, 'InterDisplay-Black.otf', RED, r(o, 434.85, 435.2), glow=6)
    txt(f, 'one idea, spreading faster than any bank could stop it', W / 2, 980, 38, 'Inter-Medium.otf', WHITE, r(o, 436.2, 436.7))
    return f

@scene(438.0, 441.95)
def promise(o, st):
    f = Image.new('RGB', (W, H), (8, 9, 13))
    txt(f, 'THE PROMISE', W / 2, 440, 130, 'InterDisplay-Black.otf', WHITE, r(o, 439.35, 439.7), glow=6)
    txt(f, 'MIGHT NOT BE KEPT.', W / 2, 600, 110, 'InterDisplay-Black.otf', RED, r(o, 440.1, 440.45), glow=10)
    return f

@scene(441.95, 449.2)
def twist(o, st):
    if o < 446.9:
        f = bg_glow().copy()
        txt(f, 'BUT HERE\u2019S THE TWIST.', W / 2, 300, 80, 'InterDisplay-Black.otf', HL, r(o, 442.0, 442.4), glow=8)
        a = r(o, 443.1, 443.5)
        for i, (nm, x) in enumerate([('SVB', 560), ('SVB UK', 960), ('CREDIT SUISSE', 1360)]):
            e = r(o, 443.2 + i * .3, 443.5 + i * .3)
            R.bank_icon(f, x, 640, RED, e)
            txt(f, nm, x, 800, 30, 'Inter-Bold.otf', WHITE, e, tracking=3)
        txt(f, 'how most people imagine losing their money', W / 2, 950, 38, 'Inter-Medium.otf', WHITE, r(o, 444.6, 445.0))
        return f
    im = still('00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg')
    f = grade(kenburns(im, (o - 446.9) / 2.3, 1.2, 1.35, (.5, .6), (.5, .6)), dark=.6, sat=.2, vig=.8)
    for wd, ts, y in [('LOUD.', 447.3, 330), ('SUDDEN.', 447.8, 520), ('TERRIFYING.', 448.4, 710)]:
        txt(f, wd, W / 2, y, 130, 'InterDisplay-Black.otf', RED if wd == 'TERRIFYING.' else WHITE, r(o, ts, ts + .15), glow=8)
    credit(f, 'Photo: Minh Nguyen, CC BY-SA 4.0')
    return f

@scene(449.2, 454.85)
def andyet(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = r(o, 449.3, 449.7)
    coin(f, st, W / 2, 470, a, size=300)
    txt(f, 'IF THE US ECONOMY REALLY BROKE\u2026', W / 2, 170, 50, 'InterDisplay-Black.otf', WHITE, r(o, 450.1, 450.5))
    b = r(o, 452.4, 452.8)
    txt(f, 'A BANK COLLAPSE', W / 2, 790, 64, 'InterDisplay-Black.otf', GREY, b)
    x = r(o, 453.1, 453.4)
    if x > 0:
        w = font('InterDisplay-Black.otf', 64).getlength('A BANK COLLAPSE')
        d = ImageDraw.Draw(f, 'RGBA'); d.line((W / 2 - w / 2 - 10, 792, W / 2 - w / 2 - 10 + (w + 20) * x, 792), fill=RED + (255,), width=10)
    txt(f, 'probably wouldn\u2019t be what got your dollar', W / 2, 890, 38, 'Inter-Medium.otf', WHITE, r(o, 453.4, 453.8))
    return f

@scene(454.85, 470)
def quieter(o, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    if o < 457.0:
        txt(f, 'What gets it is much quieter.', W / 2, H / 2, 64, 'InterDisplay-Medium.otf', (200, 204, 214), r(o, 454.9, 455.6) * (1 - ramp(o, 456.8, 457.0)))
        return f
    a = r(o, 457.0, 457.4)
    txt(f, 'WHERE\u2019S YOUR DOLLAR?', 700, 180, 40, 'Inter-Bold.otf', GOLD, a, anchor='l', tracking=5)
    coin(f, st, 400, 520, a, size=260)
    nxt = r(o, 457.7, 458.2)
    for i, ch in enumerate(CHAP):
        y = 290 + i * 100
        col = GREEN if i < 3 else GREY
        if i == 3: col = tuple(int(GREY[k] + (HL[k] - GREY[k]) * nxt) for k in range(3))
        d.rounded_rectangle((700, y - 28, 756, y + 28), 8, outline=col + (int(255 * a),), width=3)
        txt(f, f'{i + 1}', 728, y, 28, 'Inter-Bold.otf', col, a)
        txt(f, ch, 790, y, 46, 'InterDisplay-SemiBold.otf', WHITE if i < 3 or (i == 3 and nxt > .5) else (150, 156, 170), a, anchor='l')
    txt(f, 'SURVIVED THE CONTAGION', 1200, 490, 28, 'Inter-Black.otf', GREEN, a, anchor='l', tracking=3)
    txt(f, 'NEXT: THE QUIET THIEF', 1200, 590, 28, 'Inter-Black.otf', HL, nxt, anchor='l', tracking=3)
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
