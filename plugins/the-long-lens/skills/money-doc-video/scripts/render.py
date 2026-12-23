#!/usr/bin/env python3
"""Render the opening of 'What Actually Happens to Your Money If the US Economy Collapses'.
Usage: render.py out.mp4 [--preview t1,t2,...] [--nocap]
"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS = 1920, 1080, 30
A = os.environ.get('VIDWORK', '/tmp/vidwork/') + 'collected/'
FD = '/usr/share/fonts/opentype/inter/'
BG = (13, 12, 10)          # The Long Lens: near-black
GOLD = (245, 183, 0)       # The Long Lens brand yellow
HL = (255, 206, 46)
INK = (10, 10, 10)
PANEL = (24, 22, 18)
LINE = (78, 70, 52)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
MONOR = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
RED = (229, 72, 77)
WHITE = (242, 242, 242)
GREY = (140, 146, 158)

@functools.lru_cache(None)
def font(name, size):
    return ImageFont.truetype(FD + name, size)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

# ---------- text layers ----------
@functools.lru_cache(None)
def text_layer(text, fname, size, color=WHITE, glow=0, tracking=0):
    f = font(fname, size)
    if tracking:
        widths = [f.getlength(c) + tracking for c in text]
        w = int(sum(widths)) + 4
    else:
        w = int(f.getlength(text)) + 4
    asc, desc = f.getmetrics()
    pad = glow * 3 + 4
    im = Image.new('RGBA', (w + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tracking:
        x = pad
        for c, cw in zip(text, widths):
            d.text((x, pad), c, font=f, fill=color + (255,)); x += cw
    else:
        d.text((pad, pad), text, font=f, fill=color + (255,))
    if glow:
        g = im.getchannel('A').filter(ImageFilter.GaussianBlur(glow))
        gl = Image.new('RGBA', im.size, color + (0,)); gl.putalpha(g.point(lambda v: int(v * 0.9)))
        out = Image.new('RGBA', im.size, (0, 0, 0, 0))
        out = Image.alpha_composite(out, gl); out = Image.alpha_composite(out, gl)
        out = Image.alpha_composite(out, im)
        im = out
    return im, pad

def put(frame, layer, x, y, op=1.0, anchor='c', pad=0):
    """paste RGBA layer onto RGB(A) frame with opacity. anchor c=center, l=left-middle"""
    if op <= 0.003: return
    if op < 0.999:
        a = layer.getchannel('A').point(lambda v: int(v * op))
        layer = layer.copy(); layer.putalpha(a)
    w, h = layer.size
    if anchor == 'c': px, py = int(x - w / 2), int(y - h / 2)
    elif anchor == 'l': px, py = int(x - pad), int(y - h / 2)
    elif anchor == 'tl': px, py = int(x - pad), int(y - pad)
    elif anchor == 'r': px, py = int(x - w + pad), int(y - h / 2)
    frame.paste(layer, (px, py), layer)

def txt(frame, text, x, y, size=60, fname='InterDisplay-Bold.otf', color=WHITE, op=1.0, glow=0, anchor='c', tracking=0, dy=0):
    L, pad = text_layer(text, fname, size, color, glow, tracking)
    put(frame, L, x, y + dy, op, anchor, pad)
    return L.size[0] - 2 * pad

# ---------- backgrounds ----------
def solid():
    return Image.new('RGB', (W, H), BG)

@functools.lru_cache(None)
def vignette(strength=0.55):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
    m = 1 - strength * np.clip(r, 0, 1) ** 1.8
    return m[..., None]

@functools.lru_cache(None)
def bg_glow():
    """dark background with soft radial gradient (video-4 look)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    base = np.array(BG, np.float32)
    lift = np.clip(1 - r * 1.5, 0, 1)[..., None] * np.array([16, 14, 9], np.float32)
    arr = base + lift
    # Long Lens canvas: fine + coarse warm grid, vignette
    arr[::60, :, :] += 6; arr[:, ::60, :] += 6
    arr[::300, :, :] += 8; arr[:, ::300, :] += 8
    arr = arr * vignette(.45)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def grade(img, dark=0.0, sat=1.0, vig=0.55, bw=False, grain=0, warm=0.0):
    a = np.asarray(img).astype(np.float32)
    if bw or sat != 1.0:
        g = (a[..., :1] * 0.299 + a[..., 1:2] * 0.587 + a[..., 2:3] * 0.114)
        s = 0.0 if bw else sat
        a = g + (a - g) * s
    if warm: a = a * np.array([1 + warm, 1 + warm * 0.4, 1 - warm], np.float32)
    if not bw:   # Long Lens look: warm highlights, neutral-warm shadows
        l = (a[..., :1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:3] * 0.11) / 255
        a = a + 255 * (l * np.array([.045, .025, -.04], np.float32) + (1 - l) * np.array([.0, -.004, -.018], np.float32))
    a = a * (1 - dark) * vignette(vig)
    if grain:
        a = a + np.random.normal(0, grain, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

class Video:
    def __init__(self, path, start, nframes, mirror=False):
        vf = f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
        if mirror: vf += ',hflip'
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-frames:v', str(nframes),
                                   '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.last = None
    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = Image.frombytes('RGB', (W, H), b)
        return self.last.copy()

@functools.lru_cache(None)
def still(name, maxw=2800, bw=False):
    im = Image.open(A + name)
    im = im.convert('L').convert('RGB') if (bw or im.mode in ('L', 'I;16', 'I')) else im.convert('RGB')
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im

def kenburns(im, p, z0, z1, c0, c1):
    """p 0..1; z = zoom relative to 'cover'; c = centre in 0..1 image coords"""
    p = ease(p)
    z = z0 + (z1 - z0) * p
    cx = c0[0] + (c1[0] - c0[0]) * p; cy = c0[1] + (c1[1] - c0[1]) * p
    cover = max(W / im.width, H / im.height)
    s = cover * z
    bw, bh = W / s, H / s
    x0 = clamp(cx * im.width - bw / 2, 0, im.width - bw); y0 = clamp(cy * im.height - bh / 2, 0, im.height - bh)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))

# ---------- document card ----------
@functools.lru_cache(None)
def card_src(name, box):
    im = Image.open(A + name).convert('RGB').crop(box)
    return im

def doc_card(frame, name, box, hls, t, focus, zoom, hl_times, enter=0.0, tilt=True):
    """Show a crop of a screenshot as a paper card with a camera focusing on points.
    hls: list of rects (in crop coords) ; hl_times: list of (start,end) for each highlight sweep.
    focus(t) -> (fx,fy) crop coords; zoom(t)-> scale"""
    src = card_src(name, box).copy()
    d = ImageDraw.Draw(src, 'RGBA')
    # highlighter: multiply yellow so text stays dark
    hl_layer = Image.new('RGB', src.size, (255, 255, 255))
    hd = ImageDraw.Draw(hl_layer)
    for (x0, y0, x1, y1), (ta, tb) in zip(hls, hl_times):
        p = eout(ramp(t, ta, tb))
        if p > 0:
            hd.rectangle((x0, y0, x0 + (x1 - x0) * p, y1), fill=HL)
    src = Image.fromarray((np.asarray(src).astype(np.uint16) * np.asarray(hl_layer) // 255).astype(np.uint8))
    s = zoom(t)
    fx, fy = focus(t)
    cw, ch = int(src.width * s), int(src.height * s)
    sc = src.resize((cw, ch), Image.BICUBIC)
    ox, oy = W / 2 - fx * s, H / 2 - fy * s
    e = eout(ramp(t, enter, enter + 0.6))
    oy += (1 - e) * 120
    # shadow
    sh = Image.new('RGBA', (cw + 120, ch + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60, 70, cw + 60, ch + 70), fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    put(frame, sh, ox - 60, oy - 60, e, 'tl')
    m = Image.new('L', (cw, ch), int(255 * e))
    frame.paste(sc, (int(ox), int(oy)), m)
    bx0, by0 = max(ox, 30), max(oy, 30); bx1, by1 = min(ox + cw, W - 30), min(oy + ch, H - 30)
    if bx1 - bx0 > 200 and by1 - by0 > 100: brackets(frame, (bx0, by0, bx1 - bx0, by1 - by0), e)

@functools.lru_cache(None)
def mfont(p, s): return ImageFont.truetype(p, s)

def source_tag(frame, text, op=1.0):
    if op <= 0: return
    fo = mfont(MONOR, 19); w = fo.getlength(text)
    d = ImageDraw.Draw(frame, 'RGBA')
    d.rectangle((44, 32, 84 + w, 68), fill=(10, 10, 9, int(225 * op)), outline=LINE + (int(255 * op),))
    d.rectangle((44, 32, 49, 68), fill=GOLD + (int(255 * op),))
    d.text((64, 50), text, font=fo, fill=(196, 190, 176, int(255 * op)), anchor='lm')

def brackets(frame, box, op=1.0, col=None, L=28, g=12):
    if op <= 0: return
    x, y, w, h = box; d = ImageDraw.Draw(frame, 'RGBA'); a = (col or GOLD) + (int(255 * op),)
    for (px, py, dx, dy) in ((x - g, y - g, 1, 1), (x + w + g, y - g, -1, 1), (x - g, y + h + g, 1, -1), (x + w + g, y + h + g, -1, -1)):
        d.line((px, py, px + dx * L, py), fill=a, width=3); d.line((px, py, px, py + dy * L), fill=a, width=3)

def yblock(frame, s, x, y, size=40, op=1.0, anchor='c', fname='InterDisplay-Black.otf'):
    """black text on a solid brand-yellow block (logo style)"""
    if op <= 0: return
    fo = font(fname, size); tw = fo.getlength(s); h = size * 1.45
    x0 = x - tw / 2 - size * .45 if anchor == 'c' else x
    d = ImageDraw.Draw(frame, 'RGBA')
    d.rectangle((x0, y - h / 2, x0 + tw + size * .9, y + h / 2), fill=GOLD + (int(255 * op),))
    d.text((x0 + size * .45, y + size * .04), s, font=fo, fill=INK + (int(255 * op),), anchor='lm')

def dollar_tracker(frame, x, y, a, v, l1, l2, t=0.0):
    """Long Lens signature device: what your $100 buys"""
    if a <= 0: return
    ww, hh = 560, 330
    P = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle((0, 0, ww - 1, hh - 1), fill=(19, 18, 15, 240), outline=LINE + (255,), width=2)
    d.rectangle((0, 0, ww - 1, 52), fill=GOLD + (255,))
    d.text((22, 27), 'DOLLAR TRACKER', font=mfont(MONO, 24), fill=INK, anchor='lm')
    d.ellipse((ww - 40, 19, ww - 24, 35), fill=RED if int(t * 2) % 2 else (120, 40, 30))
    col = WHITE if v > 99.9 else RED
    d.text((22, 118), f'${v:.2f}', font=font('InterDisplay-Black.otf', 104), fill=col, anchor='lm')
    d.text((ww - 22, 100), 'YOUR $100', font=mfont(MONOR, 20), fill=GREY, anchor='rm')
    d.text((ww - 22, 130), 'BUYS NOW', font=mfont(MONOR, 20), fill=GREY, anchor='rm')
    bx0, bx1, by = 22, ww - 22, 205
    d.rectangle((bx0, by, bx1, by + 20), fill=(40, 37, 30))
    d.rectangle((bx0, by, bx0 + (bx1 - bx0) * v / 100, by + 20), fill=GOLD)
    if v < 99.9: d.rectangle((bx0 + (bx1 - bx0) * v / 100, by, bx1, by + 20), fill=RED)
    d.text((22, 262), l1, font=mfont(MONO, 24), fill=WHITE, anchor='lm')
    d.text((22, 298), l2, font=mfont(MONOR, 20), fill=GREY, anchor='lm')
    if a < 1: P.putalpha(P.getchannel('A').point(lambda q: int(q * a)))
    yy = y + (1 - a) * 60
    frame.paste(P, (int(x), int(yy)), P)
    brackets(frame, (x, yy, ww, hh), a)

ROUTE = ['THE RUN', 'THE RESCUE', 'THE CONTAGION', 'THE QUIET THIEF', 'THE FLOOD', 'THE LAST TIME']
def route_card(t, num, lines, cols=None, dur=3.0):
    """Long Lens chapter card: yellow CHAPTER block, big title, and the 6-stop route with this stop lit"""
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    a = eout(ramp(t, .05, .45)) * (1 - ramp(t, dur - .35, dur))
    yblock(f, f'CHAPTER {num}', W / 2, 240, 40, a * eout(ramp(t, .1, .4)))
    for k, ln in enumerate(lines):
        sz = 150 if len(lines) == 1 else 112
        y = 430 if len(lines) == 1 else 390 + k * 125
        col = (cols[k] if cols else WHITE)
        txt(frame=f, text=ln, x=W / 2, y=y + (1 - eout(ramp(t, .3 + .15 * k, .8 + .15 * k))) * 30, size=sz,
            fname='InterDisplay-Black.otf', color=col, op=a * eout(ramp(t, .3 + .15 * k, .8 + .15 * k)), glow=6, tracking=6)
    x0, x1, ry = 260, 1660, 790
    step = (x1 - x0) / 5
    cur_x = x0 + step * (num - 1)
    p = ease(ramp(t, .4, 1.4))
    d.line((x0 - 60, ry, x1 + 60, ry), fill=LINE + (int(255 * a),), width=4)
    d.line((x0 - 60, ry, x0 - 60 + (cur_x - x0 + 60) * p, ry), fill=GOLD + (int(255 * a),), width=5)
    for i, nm in enumerate(ROUTE):
        x = x0 + step * i
        done, cur = i < num - 1, i == num - 1
        reach = p * (cur_x - x0 + 60) >= (x - x0 + 60) - 1
        R_ = 30
        if cur and reach:
            ph = (t * 1.1) % 1
            pr = R_ + 10 + 26 * ph
            d.ellipse((x - pr, ry - pr, x + pr, ry + pr), outline=HL + (int(170 * a * (1 - ph)),), width=3)
        fill = GOLD if (cur and reach) else (GOLD if done else PANEL)
        d.ellipse((x - R_, ry - R_, x + R_, ry + R_), fill=fill + (int(255 * a),), outline=GOLD + (int(255 * a * (1 if (done or cur) else .45)),), width=4)
        d.text((x, ry + 1), str(i + 1), font=mfont(MONO, 28), fill=(INK if (done or (cur and reach)) else GOLD) + (int(255 * a * (1 if cur or done else .55)),), anchor='mm')
        d.text((x, ry + 66), nm, font=mfont(MONO, 24), fill=(WHITE if cur else (150, 144, 130)) + (int(255 * a * (1 if cur else .7)),), anchor='mm')
    return f

def label(frame, text, x, y, op=1.0, size=34, color=GOLD):
    if op <= 0: return
    ImageDraw.Draw(frame, 'RGBA').text((x, y), text, font=mfont(MONO, int(size * .9)), fill=color + (int(255 * op),), anchor='lm')

def lower_third(frame, title, sub, t, t0):
    e = eout(ramp(t, t0, t0 + 0.5))
    if e <= 0: return
    x = 90 - (1 - e) * 60
    yblock(frame, title, x - 20, 725, 46, e, 'l')
    if sub:
        d = ImageDraw.Draw(frame, 'RGBA'); fo = mfont(MONO, 24); w = fo.getlength(sub)
        d.rectangle((x - 20, 760, x + 18 + w, 800), fill=(10, 10, 9, int(225 * e)))
        d.text((x - 2, 780), sub, font=fo, fill=WHITE + (int(255 * e),), anchor='lm')

# ---------- scenes ----------
SC = []  # (start, end, fn, setup)
def scene(t0, t1):
    def deco(fn):
        SC.append([t0, t1, fn]); return fn
    return deco

# S1 NEW: news-headline slam montage -> pile -> collapse into a gold flash
NEWS = [  # file, highlight rect (crop coords), final offset from centre (x,y), rotation deg, slam time, tag
    ('00-00a_cnbc-dollar-dips-risk-appetite_20dec2026.png', (6, 40, 352, 112), (-95, -205), -3.0, 0.45, 'CNBC / REUTERS · 20 DEC 2026'),
    ('00-00b_kitco-reuters-dollar-falls-awaits-inflation-data_21dec2026.png', (298, 38, 526, 96), (85, -95), 2.4, 1.55, 'KITCO NEWS / REUTERS · 21 DEC 2026'),
    ('00-00c_cnbc-dollar-retreats-pound-falls_17dec2026.png', (6, 10, 490, 80), (-65, 85), -1.8, 2.55, 'CNBC / REUTERS · 17 DEC 2026'),
    ('00-00d_forexfactory-chipping-away-us-dollar-dominance_10dec2026.png', (404, 26, 826, 78), (55, 215), 1.6, 3.50, 'FOREX FACTORY (BOND VIGILANTES) · 10 DEC 2026'),
]
CARD_W = 1180

@functools.lru_cache(None)
def news_src(i):
    name = NEWS[i][0]
    im = Image.open(A + name).convert('RGB')
    return im

def news_card(i, hp):
    """paper card with highlighter progress hp (0..1); returns RGBA incl. soft shadow margin"""
    src = news_src(i).copy()
    x0, y0, x1, y1 = NEWS[i][1]
    if hp > 0:
        hl = Image.new('RGB', src.size, (255, 255, 255))
        ImageDraw.Draw(hl).rectangle((x0, y0, x0 + (x1 - x0) * eout(hp), y1), fill=HL)
        src = Image.fromarray((np.asarray(src).astype(np.uint16) * np.asarray(hl) // 255).astype(np.uint8))
    return src

@functools.lru_cache(None)
def shadow_for(w, h):
    m = 70
    sh = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((m, m + 18, w + m, h + m + 18), fill=(0, 0, 0, 200))
    return sh.filter(ImageFilter.GaussianBlur(26)), m

def blit_card(frame, img, cx, cy, scale, rot, op=1.0, dim=0.0):
    w, h = max(2, int(img.width * scale)), max(2, int(img.height * scale))
    im = img.resize((w, h), Image.BICUBIC)
    if dim > 0: im = ImageEnhance.Brightness(im).enhance(1 - dim)
    sh, m = shadow_for(w, h)
    lay = sh.copy(); lay.paste(im, (m, m))
    lay = lay.rotate(rot, Image.BICUBIC, expand=True)
    put(frame, lay, cx, cy, op)

def s1_bg(st):
    if 'v' not in st: st['v'] = Video(A + '07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4', 1, 160)
    f = st['v'].next().resize((480, 270), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    return grade(f, dark=0.72, sat=0.55, vig=0.75, warm=0.06)

@scene(0.0, 5.0)
def s1(t, st):
    f = s1_bg(st)
    f = Image.blend(Image.new('RGB', (W, H)), f, ease(ramp(t, 0, 0.5)))
    # camera: follows newest card, slow push; pull back at 4.05; collapse at 4.62
    k = sum(1 for n in NEWS if t >= n[4]) - 1
    def tgt(j): return NEWS[j][2] if j >= 0 else (0, 0)
    if k >= 0:
        pa = ease(ramp(t, NEWS[k][4], NEWS[k][4] + 0.35))
        fa, fb = tgt(k - 1), tgt(k)
        fx, fy = fa[0] + (fb[0] - fa[0]) * pa, fa[1] + (fb[1] - fa[1]) * pa
    else:
        fx, fy = 0, 0
    zoom = 1.06 + 0.06 * t / 4.0
    pb = ease(ramp(t, 4.05, 4.6))
    fx, fy = fx * (1 - pb), (fy * (1 - pb)) + 0 * pb
    zoom = zoom * (1 - pb) + 0.78 * pb
    col = ramp(t, 4.62, 4.98) ** 2.2
    zoom *= (1 - 0.97 * col)
    # shake after each slam
    sx = sy = 0.0
    for n in NEWS:
        dt = t - n[4]
        if 0 <= dt < 0.35:
            a = 16 * math.exp(-dt * 14)
            sx += a * math.sin(dt * 90); sy += a * math.cos(dt * 77)
    for i, (name, hr, (ox, oy), rot, ts, tag) in enumerate(NEWS):
        if t < ts: break
        dt = t - ts
        e = eout(ramp(dt, 0, 0.22))
        sl = 1.45 - 0.45 * e          # slams down from 1.45x
        op = ramp(dt, 0, 0.07)
        dim = 0.0
        if i < k: dim = 0.5 * ease(ramp(t, NEWS[i + 1][4], NEWS[i + 1][4] + 0.25)) + 0.12 * (k - i - 1)
        if t > 4.05 and i == len(NEWS) - 1: dim = 0.15 * pb
        hp = ramp(dt, 0.28, 0.7)
        img = news_card(i, hp)
        base = CARD_W / img.width
        cx = W / 2 + (ox - fx) * zoom + sx
        cy = H / 2 + (oy - fy) * zoom + sy
        blit_card(f, img, cx, cy, base * sl * zoom, rot * (1 + (1 - e) * 2), op, min(dim, 0.75))
    # impact flash
    a = np.asarray(f).astype(np.float32)
    fl = 0.0
    for n in NEWS:
        dt = t - n[4]
        if 0 <= dt < 0.18: fl = max(fl, (1 - dt / 0.18) ** 2 * 0.22)
    # collapse bloom (gold) peaking at the cut
    bl = math.exp(-((t - 4.97) / 0.09) ** 2) if t > 4.6 else 0
    if fl > 0: a = a + (255 - a) * fl
    if bl > 0.01:
        a = a + bl * 255 * gold_bloom()
    # film grain
    a = a + np.random.normal(0, 5, (H, W, 1)).astype(np.float32)
    f = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # source tag for current card
    if k >= 0 and t < 4.05:
        op_ = min(ramp(t, NEWS[k][4] + 0.1, NEWS[k][4] + 0.3), 1 - ramp(t, 3.9, 4.05))
        if op_ > 0:
            tl = 'SOURCE: ' + NEWS[k][5]; tw = font('Inter-Medium.otf', 22).getlength(tl)
            ImageDraw.Draw(f, 'RGBA').rounded_rectangle((44, 30, 76 + tw, 70), 8, fill=(0, 0, 0, int(190 * op_)))
            source_tag(f, tl, op_)
    return f

@functools.lru_cache(None)
def gold_bloom():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / W) ** 2)
    m = np.exp(-(r / 0.09) ** 2) + 0.35 * np.exp(-(r / 0.35) ** 2)
    return m[..., None] * (np.array(GOLD, np.float32) / 255)


# S2 Morningstar card: headline then the 27% vs 22% line
MS = '00-01_gold-overtakes-treasuries_top.png'
MSBOX = (280, 230, 1120, 940)
@scene(5.0, 10.6)
def s2(t, st):
    f = bg_glow().copy()
    def focus(t):
        p = ease(ramp(t, 2.1, 2.9))
        return (420, 75 + (650 - 75) * p)
    zoom = lambda t: 1.45 + 0.08 * t / 5.6
    doc_card(f, MS, MSBOX, [(112, 30, 660, 82), (20, 634, 802, 668), (20, 668, 66, 700)],
             t, focus, zoom, [(0.5, 1.4), (3.0, 4.1), (4.1, 4.3)])
    source_tag(f, 'SOURCE: MARKETWATCH / MORNINGSTAR, 2 JUNE 2026 · ECB DATA', ramp(t, 0.6, 1.2))
    return f

# S3a gold footage + GOLD.
@scene(10.6, 11.25)
def s3a(t, st):
    if 'v' not in st: st['v'] = Video(A + '00-02_gold-bars_pexels-8733007.mp4', 1, 60)
    f = grade(st['v'].next(), dark=0.15, vig=0.5)
    txt(f, 'GOLD.', W / 2, H / 2, 190, 'InterDisplay-Black.otf', (255, 226, 150), eout(ramp(t, 0.05, 0.3)), glow=18, tracking=18)
    return f

# S3b bars gold vs treasurys over dimmed gold footage
@scene(11.25, 16.7)
def s3b(t, st):
    if 'v' not in st: st['v'] = Video(A + '00-02_gold-bars_pexels-8733007.mp4', 3, 190)
    f = grade(st['v'].next(), dark=0.72, sat=0.6, vig=0.7)
    d = ImageDraw.Draw(f, 'RGBA')
    txt(f, 'SHARE OF CENTRAL BANKS\u2019 OFFICIAL RESERVES', W / 2, 120, 34, 'Inter-Bold.otf', GREY, ramp(t, 0, .5), tracking=4)
    txt(f, 'End of 2025', W / 2, 165, 30, 'Inter-Medium.otf', GREY, ramp(t, 0, .5))
    base = 820; maxh = 480
    bars = [('GOLD', 27, GOLD, 0.3), ('US TREASURYS', 22, (120, 150, 200), 0.7)]
    for i, (name, v, col, ts) in enumerate(bars):
        x = W / 2 - 330 + i * 460
        p = eout(ramp(t, ts, ts + 1.6))
        h = maxh * v / 30 * p
        d.rectangle((x, base - h, x + 200, base), fill=col + (235,))
        txt(f, f'{v * p:.0f}%', x + 100, base - h - 60, 84, 'InterDisplay-Bold.otf', col, ramp(t, ts, ts + .3), glow=10 if i == 0 else 0)
        txt(f, name, x + 100, base + 50, 36, 'Inter-Bold.otf', WHITE, ramp(t, ts, ts + .4), tracking=3)
    d.line((W / 2 - 420, base, W / 2 + 420, base), fill=(200, 200, 200, 120), width=2)
    # crown / "No.1" tag
    p = eout(ramp(t, 2.6, 3.2))
    if p > 0:
        txt(f, 'No.1 RESERVE ASSET', W / 2 - 230, base - maxh * 27 / 30 - 130, 30, 'Inter-Black.otf', HL, p, tracking=3, glow=6)
    source_tag(f, 'SOURCE: EUROPEAN CENTRAL BANK, VIA MARKETWATCH (2026)', ramp(t, .5, 1))
    return f

# S4 line chart: dollar share of world reserves
PTS = [(1999, 71), (2001, 72), (2004, 66), (2008, 64), (2012, 61), (2015, 65), (2017, 63), (2020, 59), (2023, 58.4), (2026.5, 56.7)]
@scene(16.7, 24.2)
def s4(t, st):
    f = bg_glow().copy()
    d = ImageDraw.Draw(f, 'RGBA')
    X0, X1, Y0, Y1 = 260, 1660, 300, 820  # plot box
    vmin, vmax = 50, 75
    X = lambda yr: X0 + (yr - 1999) / (2026.5 - 1999) * (X1 - X0)
    Y = lambda v: Y1 - (v - vmin) / (vmax - vmin) * (Y1 - Y0)
    op = ramp(t, 0, .5)
    txt(f, 'THE DOLLAR\u2019S SHARE OF THE WORLD\u2019S RESERVES', W / 2, 170, 38, 'Inter-Bold.otf', WHITE, op, tracking=4)
    for v in (55, 60, 65, 70, 75):
        d.line((X0, Y(v), X1, Y(v)), fill=(255, 255, 255, int(22 * op)), width=1)
        txt(f, f'{v}%', X0 - 30, Y(v), 26, 'Inter-Medium.otf', GREY, op, anchor='c')
    for yr in (2000, 2005, 2010, 2015, 2020, 2025):
        txt(f, str(yr), X(yr), Y1 + 40, 26, 'Inter-Medium.otf', GREY, op)
    # line draws: 1999 point at 1.0s, ends at 2020 at 5.3, then to 2026 at 6.2
    p = ramp(t, 0.8, 5.0)
    years = PTS[-1][0] - 1999
    cur = 1999 + years * ease(p)
    pts = [(X(y), Y(v)) for y, v in PTS if y <= cur]
    # interpolate last
    for (y0_, v0), (y1_, v1) in zip(PTS, PTS[1:]):
        if y0_ <= cur <= y1_:
            k = (cur - y0_) / (y1_ - y0_); pts.append((X(cur), Y(v0 + (v1 - v0) * k)))
    if len(pts) > 1:
        # glow line
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        gd.line(pts, fill=GOLD + (180,), width=16, joint='curve')
        gl = gl.filter(ImageFilter.GaussianBlur(10))
        f.paste(gl, (0, 0), gl)
        d = ImageDraw.Draw(f, 'RGBA')
        d.line(pts, fill=GOLD + (255,), width=6, joint='curve')
        ex, ey = pts[-1]; d.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=(255, 236, 190))
    # callouts
    a = eout(ramp(t, 1.0, 1.5))
    if a > 0:
        d.ellipse((X(1999) - 10, Y(71) - 10, X(1999) + 10, Y(71) + 10), fill=WHITE + (int(255 * a),))
        txt(f, '71%', X(1999) + 30, Y(71) - 75, 64, 'InterDisplay-Bold.otf', WHITE, a, anchor='l')
        txt(f, '1999', X(1999) + 32, Y(71) - 28, 26, 'Inter-Medium.otf', GREY, a, anchor='l')
    cur_v = vmin + (Y1 - pts[-1][1]) / (Y1 - Y0) * (vmax - vmin) if len(pts) > 1 else 71
    b = eout(ramp(t, 3.6, 4.0))
    if b > 0:
        txt(f, f'{cur_v:.1f}%' if t < 5.0 else '56.7%', X(2026.5) - 40, Y(56.7) + 70, 76, 'InterDisplay-Bold.otf', HL, b, anchor='c', glow=10)
        txt(f, 'MID-2026', X(2026.5) - 40, Y(56.7) + 120, 26, 'Inter-Bold.otf', GREY, b, tracking=3)
    source_tag(f, 'SOURCE: IMF COFER DATA (1999\u20132026). LINE SIMPLIFIED BETWEEN MARKED POINTS', op * (1 - ramp(t, 5.4, 5.6)))
    # at 8.0 the IMF document slides in over the chart
    if t > 5.4:
        tt = t - 5.4
        dim = Image.new('RGB', (W, H), (0, 0, 0))
        f = Image.blend(f, dim, 0.65 * ramp(tt, 0, .4))
        doc_card(f, '00-03_imf-key-line-56.70.png', (420, 140, 1480, 400),
                 [(395, 50, 706, 82)], tt, lambda t: (530, 70), lambda t: 1.35 + 0.04 * t, [(0.3, 1.0)])
        source_tag(f, 'SOURCE: IMF DATA BRIEF, 30 SEPTEMBER 2026', ramp(tt, .3, .6))
    return f

# S5 three out of four central banks
@scene(24.2, 31.9)
def s5(t, st):
    f = bg_glow().copy()
    if t < 3.6:
        op = ramp(t, 0, .4) * (1 - ramp(t, 3.3, 3.6))
        txt(f, 'CENTRAL BANKS SURVEYED, 2026', W / 2, 220, 34, 'Inter-Bold.otf', GREY, op, tracking=4)
        for i in range(4):
            x = W / 2 - 540 + i * 360; y = 480
            lit = i < 3 and t > 1.0 + i * 0.35
            col = GOLD if lit else (70, 76, 90)
            e = eout(ramp(t, 0.2 + i * .12, .6 + i * .12)) * op
            bank_icon(f, x, y, col, e, glow=lit)
        p = eout(ramp(t, 2.2, 2.7)) * op
        txt(f, '3 out of 4', W / 2, 720, 80, 'InterDisplay-Bold.otf', HL, p, glow=8)
        txt(f, 'expect the dollar\u2019s share to fall within five years', W / 2, 800, 36, 'Inter-Medium.otf', WHITE, p)
    else:
        tt = t - 3.6
        doc_card(f, '00-04_wgc-key-line-74pct.png', (50, 480, 1220, 670),
                 [(828, 88, 1160, 124), (20, 122, 262, 158)], tt, lambda t: (620, 110), lambda t: 1.45 + .04 * t,
                 [(0.5, 1.4), (1.4, 1.9)])
        source_tag(f, 'SOURCE: WORLD GOLD COUNCIL, CENTRAL BANK GOLD RESERVES SURVEY, JUNE 2026', ramp(tt, .3, .6))
    return f

def bank_icon(f, x, y, col, op, glow=False):
    if op <= 0: return
    L = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = col + (255,)
    d.polygon([(150, 30), (40, 100), (260, 100)], fill=c)
    for i in range(4):
        x0 = 62 + i * 50; d.rectangle((x0, 115, x0 + 26, 215), fill=c)
    d.rectangle((40, 225, 260, 250), fill=c)
    if glow:
        g = L.filter(ImageFilter.GaussianBlur(16)); L = Image.alpha_composite(g, L)
    put(f, L, x, y, op)

# S6 France: Bercy + 4.94% then Euronews
@scene(31.9, 40.4)
def s6(t, st):
    if t < 4.6:
        im = still('00-05_bercy-finance-ministry_FredRomero_CC-BY-2.0.jpg')
        f = grade(kenburns(im, t / 4.6, 1.05, 1.18, (.5, .5), (.42, .45)), dark=.3, sat=.8, vig=.6)
        lower_third(f, 'Paris, France', 'MINISTRY OF THE ECONOMY AND FINANCE', t, 0.2)
        p = eout(ramp(t, 1.8, 2.3))
        v = 4.0 + 0.94 * eout(ramp(t, 1.8, 3.3))
        txt(f, f'{v:.2f}%', 1560, 380, 130, 'InterDisplay-Bold.otf', HL, p, glow=12)
        txt(f, '10-YEAR BORROWING RATE', 1560, 470, 28, 'Inter-Bold.otf', WHITE, p, tracking=3)
        txt(f, 'Highest since 2002', 1560, 515, 30, 'Inter-Medium.otf', GOLD, eout(ramp(t, 3.0, 3.5)))
        txt(f, 'Photo: Fred Romero, CC BY 2.0', 1860, 50, 20, 'Inter-Medium.otf', GREY, .8, anchor='r')
        return f
    tt = t - 4.6
    f = bg_glow().copy()
    doc_card(f, '00-05_euronews-headline.png', (180, 170, 1270, 1010),
             [(16, 92, 912, 152)], tt, lambda t: (560, 120 + 60 * ease(t / 4.0)), lambda t: 1.35 + .05 * t, [(2.3, 3.4)])
    source_tag(f, 'SOURCE: EURONEWS, 1 OCTOBER 2026', ramp(tt, .3, .6))
    return f

# S7 stock market footage
@scene(40.4, 48.5)
def s7(t, st):
    if 'v' not in st: st['v'] = Video(A + '00-06_stock-market_pexels-8480244.mp4', 1, 260)
    f = grade(st['v'].next(), dark=.35, sat=.45, vig=.65)
    if t > 7.4: f = Image.blend(f, Image.new('RGB', (W, H)), ramp(t, 7.4, 8.0))
    return f

# S8 What if it did?  (silence)
@scene(48.5, 51.8)
def s8(t, st):
    f = Image.new('RGB', (W, H), (0, 0, 0))
    txt(f, 'What if it did?', W / 2, H / 2, 110, 'InterDisplay-Bold.otf', WHITE, eout(ramp(t, 1.25, 1.6)))
    return f

# S9 Not a bad year... A real collapse
@scene(51.8, 58.7)
def s9(t, st):
    f = bg_glow().copy()
    op1 = ramp(t, 0, .4)
    w = txt(f, 'Not a bad year on the stock market.', W / 2, 430, 70, 'InterDisplay-Bold.otf', GREY, op1)
    p = eout(ramp(t, 1.9, 2.4))
    if p > 0:
        d = ImageDraw.Draw(f, 'RGBA'); x0 = W / 2 - w / 2
        d.line((x0, 440, x0 + w * p, 440), fill=RED + (255,), width=8)
    q = eout(ramp(t, 2.5, 2.9))
    txt(f, 'A real collapse.', W / 2, 600, 110, 'InterDisplay-Black.otf', WHITE, q, glow=6)
    r = eout(ramp(t, 3.6, 4.0))
    txt(f, 'of the economy that prints the money the whole world runs on', W / 2, 720, 36, 'Inter-Medium.otf', GOLD, r)
    return f

# S10 cities
@scene(58.7, 63.8)
def s10(t, st):
    if t < 3.2:
        if 'a' not in st: st['a'] = Video(A + '00-07a_new-york_pexels-2985410.mp4', 32, 100)
        f = grade(st['a'].next(), dark=.2, sat=.85)
        lower_third(f, 'New York', 'UNITED STATES', t, 2.2)
    elif t < 4.15:
        if 'b' not in st: st['b'] = Video(A + '00-07b_london-bank-junction_pexels-12538487.mp4', 1.5, 45)
        f = grade(st['b'].next(), dark=.2, sat=.85)
        lower_third(f, 'London', 'UNITED KINGDOM', t, 3.2)
    else:
        if 'c' not in st: st['c'] = Video(A + '00-07c_cairo-giza_pexels-10719817.mp4', 20, 75)
        f = grade(st['c'].next(), dark=.2, sat=.9)
        lower_third(f, 'Cairo', 'EGYPT', t, 4.15)
    return f

# S11 timeline
EVENTS = [('1933', 'Every US bank closed'), ('MARCH 2023', 'Silicon Valley Bank'), ('MARCH 2023', 'Credit Suisse')]
@scene(63.8, 67.8)
def s11(t, st):
    f = bg_glow().copy(); d = ImageDraw.Draw(f, 'RGBA')
    p = eout(ramp(t, 0.2, 1.6))
    d.line((240, 540, 240 + 1440 * p, 540), fill=(255, 255, 255, 110), width=3)
    for i, (yr, lab) in enumerate(EVENTS):
        x = 400 + i * 560; e = eout(ramp(t, .5 + i * .45, .9 + i * .45))
        if e <= 0: continue
        d.ellipse((x - 14, 526, x + 14, 554), fill=GOLD + (int(255 * e),))
        txt(f, yr, x, 470, 50, 'InterDisplay-Bold.otf', GOLD, e, glow=6)
        txt(f, lab, x, 610, 34, 'Inter-Medium.otf', WHITE, e)
    txt(f, 'IT HAS ALREADY HAPPENED', W / 2, 260, 34, 'Inter-Bold.otf', GREY, ramp(t, 0, .4), tracking=6)
    return f

# S12 1933 LOC photo
@scene(67.8, 72.0)
def s12(t, st):
    im = still('00-08_MAIN_loc-2002709319_policemen-announce-bank-closed_1933.tif', maxw=3000, bw=True)
    f = grade(kenburns(im, t / 4.2, 1.0, 1.15, (.5, .48), (.5, .42)), dark=.1, bw=True, vig=.7, grain=9, warm=.05)
    txt(f, '1933', 1700, 150, 110, 'InterDisplay-Black.otf', WHITE, eout(ramp(t, .4, .9)), glow=4)
    txt(f, 'Library of Congress, NY World-Telegram & Sun collection', 1860, 50, 20, 'Inter-Medium.otf', (190, 190, 190), .8, anchor='r')
    return f

# S13 SVB
@scene(72.0, 77.6)
def s13(t, st):
    im = still('00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg')
    f = grade(kenburns(im, t / 5.5, 1.0, 1.25, (.5, .55), (.5, .6)), dark=.35, sat=.7, vig=.65)
    lower_third(f, 'Silicon Valley Bank', 'SANTA CLARA, CALIFORNIA \u00b7 13 MARCH 2023', t, 0.2)
    p = eout(ramp(t, 2.0, 2.4))
    v = int(200 * eout(ramp(t, 2.0, 3.2)))
    txt(f, f'${v} BILLION', 1450, 330, 110, 'InterDisplay-Bold.otf', WHITE, p, glow=6)
    txt(f, 'IN THE BANK', 1450, 415, 30, 'Inter-Bold.otf', GREY, p, tracking=4)
    q = eout(ramp(t, 3.8, 4.2))
    txt(f, 'GONE IN 48 HOURS', 1450, 520, 64, 'InterDisplay-Black.otf', RED, q, glow=6)
    txt(f, 'Photo: Minh Nguyen, CC BY-SA 4.0', 1860, 50, 20, 'Inter-Medium.otf', GREY, .8, anchor='r')
    return f

# S14 Credit Suisse
@scene(77.6, 84.9)
def s14(t, st):
    im = still('00-10_credit-suisse-paradeplatz_ThomasWolf_CC-BY-SA-3.0-DE.jpg')
    sat = 1 - 0.9 * ramp(t, 5.3, 6.6)
    f = grade(kenburns(im, t / 7.3, 1.0, 1.55, (.5, .5), (.6, .28)), dark=.25 + .25 * ramp(t, 5.3, 6.6), sat=sat * .9, vig=.6)
    lower_third(f, 'Credit Suisse', 'ZURICH, SWITZERLAND \u00b7 FOUNDED 1856', t, 0.2)
    a = eout(ramp(t, 3.0, 3.4)) * (1 - ramp(t, 5.0, 5.3))
    txt(f, '167 YEARS', W / 2, 300, 130, 'InterDisplay-Black.otf', WHITE, a, glow=6)
    b = eout(ramp(t, 5.3, 5.6))
    txt(f, '10 DAYS', W / 2, 300, 150, 'InterDisplay-Black.otf', RED, b, glow=8)
    txt(f, '\u00a9 Thomas Wolf, www.foto-tw.de (CC BY-SA 3.0 DE)', 1860, 50, 20, 'Inter-Medium.otf', GREY, .8, anchor='r')
    return f

# S15 your dollar + tracker
CHAPTERS = ['The Run', 'The Rescue', 'The Contagion', 'The Quiet Thief', 'The Flood', 'The Last Time America Broke']
@scene(84.9, 91.9)
def s15(t, st):
    f = bg_glow().copy()
    e = eout(ramp(t, 0, .8))
    # dollar coin
    if 'coin' not in st:
        L = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.ellipse((60, 60, 460, 460), outline=GOLD + (255,), width=10)
        d.ellipse((90, 90, 430, 430), outline=GOLD + (130,), width=3)
        fnt = font('InterDisplay-Black.otf', 230)
        d.text((260, 262), '$1', font=fnt, fill=GOLD + (255,), anchor='mm')
        g = L.filter(ImageFilter.GaussianBlur(22)); st['coin'] = Image.alpha_composite(Image.alpha_composite(g, g), L)
    x = W / 2 - 520 * ease(ramp(t, 3.4, 4.3))
    s = 1 + 0.03 * math.sin(t * 2)
    c = st['coin'].resize((int(520 * s), int(520 * s)), Image.BICUBIC)
    put(f, c, x, 500, e)
    txt(f, 'YOUR DOLLAR', x, 820, 44, 'Inter-Black.otf', WHITE, e, tracking=8)
    # tracker
    q = ramp(t, 4.0, 4.5)
    if q > 0:
        txt(f, 'WHERE\u2019S YOUR DOLLAR?', 1000, 230, 34, 'Inter-Bold.otf', GOLD, q, anchor='l', tracking=4)
        d = ImageDraw.Draw(f, 'RGBA')
        for i, ch in enumerate(CHAPTERS):
            r = eout(ramp(t, 4.3 + i * .2, 4.7 + i * .2))
            y = 320 + i * 95
            d.rounded_rectangle((1000, y - 26, 1052, y + 26), 8, outline=GREY + (int(255 * r),), width=3)
            txt(f, f'{i + 1}', 1026, y, 26, 'Inter-Bold.otf', GREY, r)
            txt(f, ch, 1080, y, 44, 'InterDisplay-SemiBold.otf', WHITE, r, anchor='l')
    return f

# S16 ending of opening
@scene(91.9, 98.8)
def s16(t, st):
    f = bg_glow().copy()
    a = eout(ramp(t, 1.4, 2.0)) * (1 - ramp(t, 4.0, 4.3))
    txt(f, 'Money doesn\u2019t disappear', W / 2, 470, 90, 'InterDisplay-Bold.otf', WHITE, a)
    txt(f, 'when an economy breaks.', W / 2, 580, 90, 'InterDisplay-Bold.otf', WHITE, a)
    b = eout(ramp(t, 4.35, 4.9))
    txt(f, 'It does something far stranger.', W / 2, H / 2, 96, 'InterDisplay-Bold.otf', GOLD, b, glow=10)
    if t > 5.8: f = Image.blend(f, Image.new('RGB', (W, H)), ramp(t, 5.8, 6.3))
    return f

@scene(98.8, 103.25)
def s17(t, st):
    f = Image.new('RGB', (W, H), (0, 0, 0))
    a = ramp(t, .05, .4) * (1 - ramp(t, 3.8, 4.4))
    txt(f, 'This video is for education, not financial advice.', W / 2, H / 2, 40, 'Inter-Medium.otf', GREY, a)
    return f

# ---------- temporary captions (stand-in for voiceover) ----------
CAPS = [
    (0.3, 5.0, "Right now, something strange is happening to the most powerful money on Earth."),
    (5.0, 11.4, "The world's central banks now hold more of their savings in gold than in US government debt."),
    (11.5, 13.2, "Gold."),
    (13.3, 19.4, "The metal people once buried in their gardens is outranking the promise of the United States."),
    (19.5, 25.0, "At the start of this century, more than seventy percent of the world's reserves were held in dollars."),
    (25.0, 29.9, "Today, it's below fifty-seven."),
    (30.0, 36.9, "And in a survey this year, almost three out of four central banks said they expect to hold even fewer dollars within the next five years."),
    (37.0, 43.9, "Across the Atlantic, France, one of the richest countries on Earth, is paying more to borrow money than at any time in more than twenty years."),
    (44.0, 47.4, "None of this means America is about to collapse."),
    (47.5, 50.8, "But it means a question the world stopped asking a long time ago is being asked again."),
    (54.0, 59.4, "Not a bad year on the stock market. A real collapse, of the economy that prints the money the whole world runs on."),
    (59.5, 61.4, "What happens to the money in your bank? In New York?"),
    (61.5, 62.9, "In London?"),
    (63.0, 65.4, "In Cairo?"),
    (65.5, 68.9, "We don't have to guess. Because pieces of it have already happened."),
    (69.0, 73.4, "In 1933, America closed every bank in the country."),
    (73.5, 78.9, "In 2023, a bank holding two hundred billion dollars vanished in forty-eight hours."),
    (79.0, 85.4, "And that same month, a Swiss bank that had survived for a hundred and sixty-seven years was gone in ten days."),
    (85.5, 91.9, "So today, we're going to follow a single dollar, your dollar, through the collapse of the world's biggest economy."),
    (92.0, 95.5, "And by the end, you'll see that money doesn't disappear when an economy breaks."),
    (95.6, 98.4, "It does something far stranger."),
]

@functools.lru_cache(None)
def cap_layer(text):
    f = font('Inter-SemiBold.otf', 36)
    words, lines, cur = text.split(), [], ''
    for w in words:
        if f.getlength(cur + ' ' + w) > 1400 and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    lh = 50; w = int(max(f.getlength(l) for l in lines)) + 60; h = lh * len(lines) + 30
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=(0, 0, 0, 165))
    for i, l in enumerate(lines):
        d.text((w / 2, 15 + lh * i + lh / 2), l, font=f, fill=(255, 255, 255, 255), anchor='mm')
    return L

def captions(f, t):
    for a, b, s in CAPS:
        if a <= t < b:
            op = min(ramp(t, a, a + .15), 1 - ramp(t, b - .15, b))
            L = cap_layer(s); put(f, L, W / 2, 1010 - L.height / 2 + 20, op)

def frame_at(t, states, nocap=False):
    for i, (a, b, fn) in enumerate(SC):
        if a <= t < b:
            f = fn(t - a, states.setdefault(i, {}))
            break
    else:
        f = Image.new('RGB', (W, H))
    if not nocap: captions(f, t)
    return f

TOTAL = SC[-1][1]

if __name__ == '__main__':
    out = sys.argv[1]; nocap = '--nocap' in sys.argv
    if '--preview' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
        for t in ts:
            frame_at(t, {}, nocap).save(f'{out}_{t:06.2f}.jpg', quality=85)
        sys.exit()
    n = int(round(TOTAL * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    states = {}
    for i in range(n):
        t = i / FPS
        p.stdin.write(frame_at(t, states, nocap).tobytes())
        if i % 300 == 0: print(f'{t:.0f}s', flush=True)
    p.stdin.close(); p.wait()
