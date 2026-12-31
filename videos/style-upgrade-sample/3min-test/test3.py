#!/usr/bin/env python3
"""3-minute test of the combined style (scrapbook boards + Long Lens devices), Video 1 Chapter 6 + Ending voice.
usage: test3.py out.mp4 [--preview o1,o2,...]   (preview times are ORIGINAL voiceover times; prefix n for new time)"""
import sys, os, math, subprocess, functools, random
OP = '/tmp/claude-0/s/015275511889/scratchpad/op'
sys.path.insert(0, OP)
from render import W, H, FPS, A, font, clamp, ease, eout, ramp, Video, vignette, yblock
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance

GOLD = (245, 183, 0); INK = (14, 12, 10); WHITE = (244, 240, 230); RED = (214, 58, 44); PAPERINK = (34, 27, 20)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
MONOR = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
SERIF = '/tmp/claude-0/s/015275511889/scratchpad/thumb/PlayfairDisplay-SemiBoldItalic.ttf'
@functools.lru_cache(None)
def F(p, s): return ImageFont.truetype(p, s)

# ================= timeline: voice pieces (original time) -> new time =================
PIECES = []
def G(d): PIECES.append(('g', d))
def V(a, b, gaps=()):
    pts = [a] + [g for g, _ in gaps] + [b]; gd = dict(gaps)
    for x, y in zip(pts, pts[1:]):
        PIECES.append(('v', x, y))
        if y in gd: PIECES.append(('g', gd[y]))
G(.5); V(777.2, 781.75); G(.35); V(792.05, 794.0); G(.3); V(664.32, 666.95); G(1.6)
V(666.95, 744.3, [(671.1, .5), (675.75, .5), (680.3, .6), (690.95, .4), (693.75, .5), (699.65, .5), (709.4, .5), (715.55, .6),
                  (724.0, .5), (730.62, .4), (734.45, .5)])
G(.5); PIECES.append(('fdr', 5.4)); G(.6)
V(748.3, 777.0, [(754.6, .4), (763.1, .6), (768.12, .6)]); G(2.4)
V(794.0, 842.1, [(798.15, .5), (802.9, .3), (806.3, .5), (810.5, .4), (812.75, .5), (815.45, .4), (821.3, .5), (829.75, .6), (835.08, .4)])
G(5.0)
SEG = []; _t = 0.0
for p in PIECES:
    d = p[1] if p[0] in ('g', 'fdr') else p[2] - p[1]
    SEG.append((_t, p)); _t += d
END = _t
FDR_T = [t for t, p in SEG if p[0] == 'fdr'][0]
def N(o):
    """original voice time -> new time (first piece that contains it)"""
    for t, p in SEG:
        if p[0] == 'v' and p[1] <= o <= p[2] + 1e-6: return t + o - p[1]
    best = min(((abs(p[1] - o), t) for t, p in SEG if p[0] == 'v'))
    return best[1]
def r(t, a, b): return eout(ramp(t, a, b))

# ================= paper board =================
KRAFT = np.array([122, 102, 78], np.float32); CHAR = np.array([27, 25, 22], np.float32)
ERA0, ERA1 = 35200, 36500
Y1933, Y2023 = 35000, 36700
BW, BH = 51500, 1080
def make_board():
    rng = np.random.default_rng(7)
    hw, hh = BW // 4, BH // 4
    x = np.linspace(0, BW, hw)[None, :, None]
    m = np.clip((x - ERA0) / (ERA1 - ERA0), 0, 1); m = m * m * (3 - 2 * m)
    base = KRAFT * (1 - m) + CHAR * m
    low = Image.fromarray((rng.random((hh // 4 + 1, hw // 4 + 1)) * 255).astype(np.uint8)).resize((hw, hh), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
    low = (np.asarray(low, np.float32)[..., None] / 255 - .5) * .16
    img = Image.fromarray(np.clip(base * (1 + low), 0, 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC)
    # fibre/speck texture tile (2048 wide), repeated
    TW = 2048; fib = Image.new('L', (TW, BH), 128); d = ImageDraw.Draw(fib)
    for _ in range(1900):
        x0, y0 = rng.random() * TW, rng.random() * BH; ang = rng.random() * math.pi; ln = 6 + rng.random() * 26
        v = int(128 + rng.choice([-1, 1]) * (10 + rng.random() * 22))
        d.line((x0, y0, x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln), fill=v, width=1)
    for _ in range(1100):
        x0, y0 = rng.random() * TW, rng.random() * BH; s = rng.random() * 1.8
        d.ellipse((x0, y0, x0 + s, y0 + s), fill=int(70 + rng.random() * 40))
    tex = (np.asarray(fib, np.float32) / 128) ** .6 + rng.normal(0, .045, (BH, TW)).astype(np.float32)
    reps = BW // TW + 1
    tex = np.tile(tex, (1, reps))[:, :BW]
    a = np.asarray(img, np.float32) * tex[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, 'RGBA')
    ly = 900
    d.line((Y1933 - 300, ly, Y2023 + 400, ly), fill=GOLD + (200,), width=4)
    for yr in range(1933, 2024, 10):
        xx = Y1933 + (yr - 1933) / 90 * (Y2023 - Y1933)
        d.ellipse((xx - 7, ly - 7, xx + 7, ly + 7), fill=GOLD + (255,))
        d.text((xx, ly + 34), str(yr), font=F(MONOR, 24), fill=(235, 225, 200, 170), anchor='mm')
    for yr, xx, col in ((1933, Y1933, (60, 48, 34, 130)), (2023, Y2023, (96, 90, 80, 120))):
        d.text((xx, 540), str(yr), font=F(SERIF, 300), fill=col, anchor='mm')
    return img.convert('RGBA')

# ================= sprites =================
def sepia(im):
    g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
    return ImageOps.colorize(g, (22, 17, 12), (238, 228, 206), mid=(128, 112, 90))
def rounded_mask(w, h, rad):
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), rad * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)
def torn_mask(w, h, seed):
    rng = random.Random(seed); pts = []
    for i in range(0, w + 1, 9): pts.append((i, rng.uniform(0, 7)))
    for i in range(0, h + 1, 9): pts.append((w - rng.uniform(0, 7), i))
    for i in range(w, -1, -9): pts.append((i, h - rng.uniform(0, 7)))
    for i in range(h, -1, -9): pts.append((rng.uniform(0, 7), i))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return m
PAD = 60
def frame_sprite(im, mask, rot, dark_bg=False):
    w, h = im.size
    S = Image.new('RGBA', (w + PAD * 2, h + PAD * 2), (0, 0, 0, 0))
    sh = Image.new('L', S.size, 0); sh.paste(mask, (PAD + 10, PAD + 16))
    sh = sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * (.8 if dark_bg else .55)))
    S.paste(Image.new('RGBA', S.size, (0, 0, 0, 255)), (0, 0), sh)
    S.paste(im.convert('RGB'), (PAD, PAD), mask)
    return S.rotate(rot, Image.BICUBIC, expand=True)

def tape_img(s, size=30, seed=None):
    fo = F(SERIF, size); tw = int(fo.getlength(s)); th = int(size * 1.6)
    Tw, Th = tw + 44, th
    L = Image.new('RGBA', (Tw + 20, Th + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rng = random.Random(seed if seed is not None else sum(map(ord, s)))
    zz = lambda xx: [(xx + rng.uniform(-4, 4), 10 + i * Th / 6) for i in range(7)]
    d.polygon(zz(10) + zz(10 + Tw)[::-1], fill=GOLD + (236,))
    d.text((32, 10 + Th / 2 + 2), s, font=fo, fill=INK + (255,), anchor='lm')
    return L
@functools.lru_cache(256)
def tape_cached(s, size): return tape_img(s, size)
def tape(canvas, s, x, y, tt, rot=0, size=30, anchor='l'):
    p = eout(clamp(tt / .35, 0, 1))
    if p <= 0: return
    L = tape_cached(s, size).copy()
    if p < 1:
        rv = Image.new('L', L.size, 0); ImageDraw.Draw(rv).rectangle((0, 0, int(L.width * p), L.height), fill=255)
        L.putalpha(Image.fromarray((np.asarray(L.getchannel('A'), np.uint16) * np.asarray(rv) // 255).astype(np.uint8)))
    L = L.rotate(rot * .6 + 1.2, Image.BICUBIC, expand=True)
    xx = x - (L.width / 2 if anchor == 'c' else 0)
    canvas.alpha_composite(L, (int(xx), int(y - L.height / 2)))

@functools.lru_cache(24)
def hires(name, crop=None, tone='sepia'):
    im = Image.open(A + name)
    im = im.convert('L').convert('RGB') if im.mode in ('L', 'I;16', 'I') else im.convert('RGB')
    if crop: im = im.crop(crop)
    if max(im.size) > 2600: im.thumbnail((2600, 2600), Image.LANCZOS)
    if tone == 'sepia': im = sepia(im)
    elif tone == 'warm': im = ImageEnhance.Color(im).enhance(.88)
    return im
@functools.lru_cache(64)
def load(name, crop=None, tone='sepia', w=600, kind='photo', seed=1):
    im = Image.open(A + name)
    im = im.convert('L').convert('RGB') if im.mode in ('L', 'I;16', 'I') else im.convert('RGB')
    if crop: im = im.crop(crop)
    if tone == 'sepia': im = sepia(im)
    elif tone == 'warm': im = ImageEnhance.Color(im).enhance(.88)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    mask = torn_mask(im.width, im.height, seed) if kind == 'clipping' else rounded_mask(im.width, im.height, 16)
    return im, mask

# ================= elements on the board (world coords, ORIGINAL times) =================
EL = []
class Card:
    def __init__(self, wx, wy, o0, rot, img=None, w=600, kind='photo', tone='sepia', crop=None, label=None, clip=None, seed=1,
                 hl=None, lsize=28, focus=None, fit=False, fc=(.5, .5), ftext=()):
        self.wx, self.wy, self.rot, self.label, self.clip, self.hl, self.lsize = wx, wy, rot, label, clip, hl, lsize
        self.focus, self.fit, self.fc, self.ftext, self.kind, self.seed = focus, fit, fc, ftext, kind, seed
        self.sxy = None; self._tm = None; self._bg = None
        self.t0 = N(o0); self.dark = wx > ERA0 + 600
        self.args = (img, crop, tone, w, kind, seed)
        if clip:
            self.w, self.h = w, int(w * clip['ar']); self.mask = rounded_mask(self.w, self.h, 16); self.reader = None
            self.hw, self.hh = (int(1080 / clip['ar']) // 2 * 2, 1080) if fit else (1920, int(1920 * clip['ar']) // 2 * 2)
        else:
            im, self.mask = load(img, crop, tone, w, kind, seed); self.w, self.h = im.size; self.sprite = None
        EL.append(self)
    def base(self): return load(*self.args)[0]
    def video_frame(self, t):
        c = self.clip
        if self.reader is None:
            vf = (c['crop'] + ',' if c.get('crop') else '') + f'fps={FPS},scale={self.hw}:{self.hh}:force_original_aspect_ratio=increase,crop={self.hw}:{self.hh}'
            n = int((c.get('secs', 12)) * FPS)
            self.reader = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(c['start']), '-i', A + c['path'], '-frames:v', str(n), '-an',
                                            '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            self.last = Image.new('RGB', (self.hw, self.hh), (30, 30, 30)); self.fi = 0; self.outk = None
        want = int((t - self.t0) * FPS)
        while self.fi <= want:
            b = self.reader.stdout.read(self.hw * self.hh * 3)
            if len(b) == self.hw * self.hh * 3: self.last = Image.frombytes('RGB', (self.hw, self.hh), b)
            self.fi += 1
        if self.outk != self.fi:
            self.out = sepia(self.last) if c.get('tone') == 'sepia' else self.last; self.outk = self.fi
        return self.out
    def fprog(self, t):
        if not self.focus: return 0
        a = N(self.focus[0]); p = ease(ramp(t, a, a + .5))
        if self.focus[1] is not None:
            b = N(self.focus[1]); p *= 1 - ease(ramp(t, b - .45, b))
        return p
    def focus_src(self, t):
        if self.clip: return self.video_frame(max(t, self.t0))
        img, crop, tone, w, kind, seed = self.args
        im = hires(img, crop, tone)
        if self.hl:
            pv = [ease(ramp(t, N(ta), N(tb))) for (_, ta, tb) in self.hl]
            if any(v > 0 for v in pv):
                k = im.width / self.w; im = im.copy(); hlm = Image.new('RGB', im.size, (255, 255, 255)); d = ImageDraw.Draw(hlm)
                for ((hx0, hy0, hx1, hy1), _, _), v in zip(self.hl, pv):
                    if v > 0: d.rectangle((hx0 * k, hy0 * k, (hx0 + (hx1 - hx0) * v) * k, hy1 * k), fill=(255, 206, 46))
                im = Image.fromarray((np.asarray(im).astype(np.uint16) * np.asarray(hlm) // 255).astype(np.uint8))
        return im
    def draw(self, cv, x0, y0, t):
        a = r(t, self.t0, self.t0 + .55)
        if a <= 0: return
        cx, cy = self.wx - x0 + (1 - a) * 70, self.wy - y0 + (1 - a) * 40
        self.scr = (cx, cy)
        if self.fprog(t) > .001:
            if self.clip: self.video_frame(max(t, self.t0))
            return
        if self.clip: spr = frame_sprite(self.video_frame(max(t, self.t0)).resize((self.w, self.h), Image.BILINEAR), self.mask, self.rot, self.dark)
        else:
            p = 0
            if self.hl:
                p = [ease(ramp(t, N(ta), N(tb))) for (_, ta, tb) in self.hl]
            if self.hl and any(v > 0 for v in p):
                im = self.base().copy(); hlm = Image.new('RGB', im.size, (255, 255, 255)); d = ImageDraw.Draw(hlm)
                for ((hx0, hy0, hx1, hy1), _, _), v in zip(self.hl, p):
                    if v > 0: d.rectangle((hx0, hy0, hx0 + (hx1 - hx0) * v, hy1), fill=(255, 206, 46))
                im = Image.fromarray((np.asarray(im).astype(np.uint16) * np.asarray(hlm) // 255).astype(np.uint8))
                spr = frame_sprite(im, self.mask, self.rot, self.dark)
            else:
                if self.sprite is None: self.sprite = frame_sprite(self.base(), self.mask, self.rot, self.dark)
                spr = self.sprite
        s = 1.07 - .07 * a
        if s != 1: spr = spr.resize((int(spr.width * s), int(spr.height * s)), Image.BILINEAR)
        if a < 1: spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * min(1, a * 1.6))))
        cx, cy = self.wx - x0 + (1 - a) * 70, self.wy - y0 + (1 - a) * 40
        cv.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
        if self.label: tape(cv, self.label, cx - self.w / 2 + 26, cy + self.h / 2 - 4, t - self.t0 - .45, self.rot, self.lsize)

class Txt:
    """printed text on the board. kind: serif | yblock | mono | tape | strike"""
    def __init__(self, wx, wy, o0, s, kind='serif', size=48, col=None, anchor='c', o1=None, rot=0):
        self.wx, self.wy, self.s, self.kind, self.size, self.anchor, self.rot = wx, wy, s, kind, size, anchor, rot
        self.t0 = N(o0); self.t1 = N(o1) if o1 else None
        self.col = col if col else (PAPERINK if wx < ERA0 + 600 else WHITE)
        EL.append(self)
    def draw(self, cv, x0, y0, t):
        a = r(t, self.t0, self.t0 + .35)
        if self.t1: a *= 1 - ramp(t, self.t1 - .25, self.t1)
        if a <= 0: return
        x, y = self.wx - x0, self.wy - y0 + (1 - a) * 14
        if self.kind == 'yblock':
            yblock(cv, self.s, x, y, self.size, a, 'c' if self.anchor == 'c' else 'l')
        elif self.kind == 'tape':
            tape(cv, self.s, x, y, t - self.t0, self.rot, self.size, self.anchor)
        else:
            path = SERIF if self.kind == 'serif' else MONO
            ImageDraw.Draw(cv, 'RGBA').text((x, y), self.s, font=F(path, self.size), fill=self.col + (int(255 * a),),
                                            anchor='mm' if self.anchor == 'c' else 'lm')

class Strike:
    def __init__(self, wx, wy, w, o0): self.wx, self.wy, self.w, self.t0 = wx, wy, w, N(o0); EL.append(self)
    def draw(self, cv, x0, y0, t):
        p = ease(ramp(t, self.t0, self.t0 + .3))
        if p > 0: ImageDraw.Draw(cv, 'RGBA').line((self.wx - x0, self.wy - y0, self.wx - x0 + self.w * p, self.wy - y0 - 6 * p), fill=RED + (255,), width=12)

class Fn:
    """custom device drawn in world space: fn(cv, x, y, t)"""
    def __init__(self, wx, w, fn): self.wx, self.w, self.fn = wx, w, fn; EL.append(self)
    def draw(self, cv, x0, y0, t): self.fn(cv, self.wx - x0, -y0, t)

# ---------------- camera stations: (orig time when the move starts, x, zoom) ----------------
CAMK = []
def station(o, x, z=1.0, dur=1.0): CAMK.append((N(o) - .25, N(o) - .25 + dur, x, z))

# --- S0 title
station(664.0, 960)
Txt(960, 400, 664.3, 'CHAPTER 6   ·   1929 – 1933', 'mono', 26, (240, 230, 205))
Txt(960 - 330, 520, 664.6, 'The Last Time America Broke', 'tape', 62, anchor='l', rot=-1.5)
# --- S1 crash
X = 2900; station(666.95, X)
Card(X - 420, 520, 667.0, -2.5, '06-01_crowd-outside-nyse-29oct1929_public-domain.jpg', 470, label='Wall Street, New York · 29 Oct 1929', focus=(667.15, 670.35), fit=True, ftext=[(667.3, 'October 1929', 'serif', 880)])
Txt(X + 330, 380, 667.3, 'October 1929', 'serif', 110)
Txt(X + 330, 560, 670.45, 'THE STOCK MARKET CRASHED', 'yblock', 52)
# --- S2 total collapse
X = 4800; station(671.1, X)
Card(X - 330, 500, 671.15, 1.8, '06-03_breadline-nyc_NARA-195524_public-domain.jpg', 620, label='Breadline, New York · Great Depression', focus=(671.3, 674.65), ftext=[(672.4, 'What followed was the closest America has ever come to', 'serif', 880)])
Txt(X + 420, 400, 672.4, 'What followed was the closest', 'serif', 50)
Txt(X + 420, 470, 673.5, 'America has ever come to', 'serif', 50)
Txt(X + 420, 590, 674.75, 'TOTAL COLLAPSE', 'yblock', 76)
# --- S3 1 in 4
X = 6700; station(675.75, X)
Card(X - 400, 500, 675.8, -2.0, '06-03_breadline-nyc-1932_NARA-196506_public-domain.jpg', 600, label='Breadline, New York · 1932', focus=(675.9, 677.35), ftext=[(676.1, '1932', 'serif', 880)])
def workers(cv, x, y0, t):
    d = ImageDraw.Draw(cv, 'RGBA')
    for i in range(4):
        e = r(t, N(677.5) + i * .1, N(677.8) + i * .1)
        if e <= 0: continue
        cx = x + 210 + i * 130; col = RED if i == 0 else (236, 226, 204)
        d.ellipse((cx - 26, 330 + y0, cx + 26, 382 + y0), fill=col + (int(255 * e),))
        d.rounded_rectangle((cx - 44, 392 + y0, cx + 44, 500 + y0), 30, fill=col + (int(255 * e),))
Fn(X, 900, workers)
Txt(X + 405, 270, 676.1, '1932', 'serif', 70)
Txt(X + 405, 600, 677.6, '1 IN 4', 'yblock', 80)
Txt(X + 405, 700, 678.4, 'American workers had no job', 'serif', 44)
# --- S4 Lange
X = 8600; station(680.3, X)
Card(X - 280, 500, 680.4, 2.0, '06-05_migrant-mother-with-baby-at-tent_Lange-1936_LOC-fsa-8b29523_public-domain.jpg', 760,
     label='Pea pickers’ camp, California · 1936', focus=(680.55, 686.25), fc=(.5, .45), ftext=[(682.0, 'Photographer Dorothea Lange', 'serif', 880)])
Txt(X + 470, 420, 682.0, 'Photographer', 'serif', 44)
Txt(X + 470, 490, 682.5, 'Dorothea Lange', 'serif', 64)
X = 10300; station(686.2, X)
Card(X - 330, 540, 686.45, -1.5, '06-04_migrant-mother_Dorothea-Lange-1936_LOC-fsa-8b29516_public-domain.jpg', 560,
     label='Florence Owens Thompson · March 1936', focus=(686.6, 692.3), fc=(.5, .33), ftext=[(686.6, 'Florence Owens Thompson', 'serif', 840), (688.4, 'MOTHER OF SEVEN  ·  32 YEARS OLD', 'mono', 915)])
Txt(X + 380, 360, 686.6, 'Florence Owens Thompson', 'serif', 58)
Txt(X + 380, 450, 688.3, 'MOTHER OF SEVEN  ·  32 YEARS OLD', 'mono', 30)
Txt(X + 380, 600, 692.4, 'THE FACE OF A WHOLE DECADE', 'yblock', 50)
# --- S5 savings
X = 12200; station(693.75, X)
def ledger(cv, x, y0, t):
    a = r(t, N(694.0), N(694.5))
    if a <= 0: return
    L = Image.new('RGBA', (620, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((0, 0, 619, 379), fill=(236, 228, 208, 255)); d.rectangle((0, 0, 619, 70), fill=(60, 48, 34, 255))
    d.text((30, 36), 'SAVINGS ACCOUNT', font=F(MONO, 30), fill=(240, 230, 205), anchor='lm')
    d.text((590, 36), 'EXAMPLE', font=F(MONOR, 20), fill=GOLD, anchor='rm')
    for i in range(5): d.line((30, 130 + i * 48, 590, 130 + i * 48), fill=(170, 150, 120, 255), width=1)
    p = ease(ramp(t, N(698.4), N(699.6))); v = 1200 * (1 - p)
    d.text((30, 200), 'BALANCE', font=F(MONOR, 26), fill=PAPERINK, anchor='lm')
    d.text((590, 270), f'${v:,.2f}', font=F(SERIF, 86), fill=(RED if p > .98 else PAPERINK), anchor='rm')
    S = frame_sprite(L.convert('RGB'), rounded_mask(620, 380, 6), -2)
    S.putalpha(S.getchannel('A').point(lambda q: int(q * a)))
    cv.alpha_composite(S, (int(x - 330 - S.width / 2), int(520 + y0 - S.height / 2)))
Fn(X, 900, ledger)
Txt(X + 400, 400, 693.9, 'For millions of families,', 'serif', 50)
Txt(X + 400, 470, 695.7, 'the deepest wound', 'serif', 50)
Txt(X + 400, 600, 698.2, 'LOSING THEIR SAVINGS', 'yblock', 60)
# --- S6 no promise
X = 14100; station(699.65, X)
Card(X - 470, 460, 699.8, -3.0, '00-08_michigan-bank-run-feb-1933_NARA_public-domain_SMALL.jpg', 520, label='Bank run, Michigan · Feb 1933', focus=(699.9, 701.9), fit=True)
Card(X + 420, 640, 707.5, 2.5, '01-08_american-union-bank-run-1931_NARA_public-domain.jpg', 560, label='American Union Bank, New York · 1931', focus=(707.6, 709.2), ftext=[(707.6, 'And banks were failing everywhere', 'serif', 880)])
Txt(X + 300, 250, 702.0, 'NO GOVERNMENT PROMISE BEHIND YOUR BANK', 'yblock', 44)
Txt(X - 470, 830, 704.3, 'If your bank failed, your money could simply be gone.', 'serif', 40)
# --- S7 9,000 banks
X = 16000; station(709.4, X)
def banks(cv, x, y0, t):
    p = ease(ramp(t, N(712.5), N(714.6))); a = r(t, N(709.8), N(710.3))
    if a <= 0: return
    d = ImageDraw.Draw(cv, 'RGBA'); n = int(900 * p)
    for i in range(900):
        cx = x - 590 + (i % 45) * 26; cy = 330 + y0 + (i // 45) * 22
        col = RED if i < n else (236, 226, 204)
        d.rectangle((cx, cy, cx + 16, cy + 13), fill=col + (int(220 * a),))
Fn(X, 1300, banks)
Txt(X, 240, 709.6, '1930 – 1933', 'serif', 72)
Txt(X + 200, 840, 712.6, 'ABOUT 9,000 AMERICAN BANKS SHUT THEIR DOORS', 'yblock', 44)
Txt(X - 590, 790, 713.0, 'EACH SQUARE = 10 BANKS', 'mono', 22, anchor='l')
# --- S8 rumor -> rush
X = 17900; station(715.55, X)
Card(X - 300, 500, 715.6, -1.5, '00-08_MAIN_loc-2002709319_policemen-announce-bank-closed_1933.tif', 760,
     label='Police tell depositors their bank is closed · New York, 1933', lsize=26, focus=(715.75, 717.6), ftext=[(715.8, 'It always began the same way', 'serif', 880)])
Txt(X + 430, 300, 715.7, 'It always began the same way', 'serif', 44)
Txt(X + 300, 400, 717.9, 'A rumour', 'tape', 50, anchor='l', rot=-2)
Txt(X + 360, 490, 718.8, 'A rush to withdraw', 'tape', 50, anchor='l', rot=1.5)
Txt(X + 470, 640, 721.2, 'THE RUSH ITSELF', 'yblock', 52)
Txt(X + 470, 720, 722.0, 'destroyed banks that might have survived', 'serif', 36)
# --- S9 same fear, SVB
X = 19800; station(724.0, X)
Card(X - 380, 470, 724.1, -2.0, '00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg', 620, tone='warm',
     label='Silicon Valley Bank, Santa Clara · 13 March 2023', lsize=26, focus=(724.2, 726.5), ftext=[(724.2, 'THE SAME FEAR', 'mono', 900)])
Txt(X + 420, 300, 724.1, 'THE SAME FEAR', 'mono', 40)
Txt(X + 200, 420, 726.7, '2023 · one day', 'tape', 56, anchor='l', rot=-1.5)
Txt(X + 200, 520, 727.8, '1930s · months', 'tape', 56, anchor='l', rot=1.2)
Txt(X + 420, 680, 729.4, 'IT ENDED THE SAME WAY.', 'yblock', 56)
# --- S10 March 1933
X = 21700; station(730.62, X)
Txt(X - 250, 440, 730.9, 'March 1933', 'serif', 150)
Txt(X - 250, 600, 733.3, 'THE COUNTRY WAS ON THE EDGE', 'yblock', 56)
Card(X + 560, 560, 730.9, 4.0, '06-06_crowd-at-closed-bank-gates-nyc_NYWT-LOC-cph-3c30861.jpg', 480, kind='clipping', seed=3,
     label='Closed bank, New York · 1933', lsize=26, focus=(731.15, 733.2), ftext=[(731.0, 'March 1933', 'serif', 880)])
# --- S11 Roosevelt newsreel
X = 23600; station(734.45, X)
Card(X - 280, 500, 734.5, -1.2, w=800, clip=dict(path='06-02_newsreel-FDR-1932-DNC_universal-newsreel.webm', start=17.0, ar=.75,
                                                 crop='crop=960:720:160:0', tone='sepia', secs=10), label='Newsreel · Chicago · July 1932', focus=(734.65, 739.4), fit=True, ftext=[(735.6, 'Franklin Roosevelt', 'serif', 870), (736.97, 'DID WHAT NO PRESIDENT HAD DONE', 'yblock', 950)])
Txt(X + 470, 400, 735.0, 'The new president', 'serif', 46)
Txt(X + 470, 480, 735.7, 'Franklin Roosevelt', 'serif', 66)
Txt(X + 470, 620, 737.2, 'DID WHAT NO PRESIDENT HAD DONE', 'yblock', 40)
# --- S12 closed every bank + radio + FDR voice
X = 25500; station(739.55, X)
Card(X - 420, 450, 739.6, -2.5, '06-07_FDR-at-desk-22mar1933_Underwood-NatPhotoCo-LOC-npcc-28331.jpg', 560,
     label='Roosevelt at his desk · March 1933', focus=(739.75, 741.55), fc=(.5, .45), ftext=[(739.75, 'HE CLOSED EVERY BANK IN AMERICA', 'yblock', 930)])
Txt(X - 420, 860, 739.75, 'HE CLOSED EVERY BANK IN AMERICA', 'yblock', 40)
Card(X + 400, 470, 741.7, 2.2, '06-09_FDR-fireside-chat-microphones-1937_Harris-Ewing-LOC-hec-47304_public-domain.jpg', 500,
     label='At the microphones · a later fireside chat, 1937', lsize=24, focus=(741.85, 748.45), fc=(.5, .45), ftext=[(742.0, 'Then he went on the radio', 'serif', 880, 744.3)])
Txt(X + 400, 800, 742.1, 'Then he went on the radio', 'serif', 44)
# --- S13 FDIC
X = 27400; station(748.3, X)
Card(X - 360, 520, 748.4, -2.0, '06-10_FDIC-sign-washington-dc_GEdwardJohnson_CC-BY-4.0.jpg', 620, tone='warm',
     label='FDIC sign, Washington DC · 2025', lsize=26, focus=(748.55, 752.3), ftext=[(748.8, 'June 1933', 'serif', 840), (749.85, 'CONGRESS CREATES THE FDIC', 'yblock', 930)])
Txt(X + 420, 360, 748.7, 'June 1933', 'serif', 100)
Txt(X + 420, 500, 749.8, 'CONGRESS CREATES THE FDIC', 'yblock', 46)
Txt(X + 420, 620, 752.4, 'If your bank fails, you’ll be paid back.', 'serif', 40)
# --- S14 $2,500 -> $250,000
X = 29300; station(754.6, X)
def insured(cv, x, y0, t):
    a = r(t, N(755.0), N(755.4))
    if a <= 0: return
    d = ImageDraw.Draw(cv, 'RGBA')
    d.text((x, 330 + y0), 'INSURED UP TO', font=F(MONO, 34), fill=PAPERINK + (int(255 * a),), anchor='mm')
    p = ease(ramp(t, N(760.0), N(762.0)))
    v = 2500 + (250000 - 2500) * p
    d.text((x, 490 + y0), f'${v:,.0f}', font=F(SERIF, 170), fill=PAPERINK + (int(255 * r(t, N(758.2), N(758.6))),), anchor='mm')
    d.text((x, 760 + y0), 'per depositor, per bank', font=F(SERIF, 40), fill=PAPERINK + (int(255 * r(t, N(761.0), N(761.4))),), anchor='mm')
Fn(X, 1200, insured)
Txt(X - 60, 640, 755.6, '1934', 'tape', 48, anchor='c', o1=760.0)
Txt(X - 60, 640, 760.0, 'Today', 'tape', 48, anchor='c')
# --- S15 every rescue
X = 31200; station(763.1, X)
Txt(X, 260, 763.3, 'Every rescue you’ve seen in this video', 'serif', 56)
for i, nm in enumerate(['The Run', 'The Rescue', 'The Contagion', 'The Quiet Thief', 'The Flood']):
    Txt(X - 520 + (i % 3) * 360, 420 + (i // 3) * 110, 764.0 + i * .2, nm, 'tape', 40, anchor='l', rot=(-1.5, 1, -.5, 1.8, -1)[i])
Txt(X, 740, 766.3, 'BEGAN IN 1930–33', 'yblock', 60)
# --- S16 Dow chart
X = 33100; station(768.12, X)
DOW = [(1929.0, 300.0), (1929.67, 381.17), (1929.99, 248.48), (1930.99, 164.58), (1931.99, 77.90), (1932.52, 41.22), (1932.99, 59.93),
       (1933.99, 99.90), (1934.99, 104.04), (1935.99, 144.13), (1936.99, 179.90), (1937.99, 120.85), (1938.99, 154.76),
       (1939.99, 150.24), (1940.99, 131.13), (1941.99, 110.96), (1942.99, 119.40), (1943.99, 135.89), (1944.99, 152.32),
       (1945.99, 192.91), (1946.99, 177.20), (1947.99, 181.16), (1948.99, 177.30), (1949.99, 200.13), (1950.99, 235.41),
       (1951.99, 269.23), (1952.99, 291.90), (1953.99, 280.90), (1954.89, 382.0), (1954.99, 404.39)]
def dow(cv, x, y0, t):
    a = r(t, N(768.3), N(768.8))
    if a <= 0: return
    cw, ch = 1300, 640; L = Image.new('RGBA', (cw, ch), (236, 228, 208, 255)); d = ImageDraw.Draw(L)
    for gx in range(0, cw, 40): d.line((gx, 0, gx, ch), fill=(206, 194, 168, 255), width=1)
    for gy in range(0, ch, 40): d.line((0, gy, cw, gy), fill=(206, 194, 168, 255), width=1)
    X0, X1, Yb, Yt = 90, cw - 60, ch - 80, 110
    Xf = lambda yr: X0 + (yr - 1929) / (1955 - 1929) * (X1 - X0); Yf = lambda v: Yb - v / 420 * (Yb - Yt)
    d.text((40, 50), 'DOW JONES INDUSTRIAL AVERAGE, 1929 – 1954', font=F(MONO, 26), fill=PAPERINK, anchor='lm')
    for yr in (1929, 1932, 1935, 1940, 1945, 1950, 1954):
        d.text((Xf(yr), Yb + 36), str(yr), font=F(MONOR, 22), fill=PAPERINK, anchor='mm')
    pk = Yf(381.17)
    for xx in range(X0, X1, 24): d.line((xx, pk, xx + 12, pk), fill=(150, 120, 60, 255), width=3)
    d.text((X0 + 10, pk - 24), '1929 PEAK', font=F(MONO, 22), fill=(120, 90, 30), anchor='lm')
    yr_end = 1929 + (1955 - 1929) * ease(ramp(t, N(768.6), N(775.3)))
    pts = [(Xf(y), Yf(v)) for y, v in DOW if y <= yr_end]
    if len(pts) > 1: d.line(pts, fill=(200, 140, 0, 255), width=7, joint='curve')
    if t > N(769.6): d.text((Xf(1933.2), Yf(41.22) + 20), '−89%', font=F(SERIF, 64), fill=RED, anchor='lm')
    S = frame_sprite(L.convert('RGB'), rounded_mask(cw, ch, 8), -.8)
    S.putalpha(S.getchannel('A').point(lambda q: int(q * a)))
    cv.alpha_composite(S, (int(x - S.width / 2), int(500 + y0 - S.height / 2)))
Fn(X, 1500, dow)
Txt(X + 200, 900, 770.3, 'Didn’t get back to its 1929 peak until 1954', 'serif', 40)
Txt(X + 360, 150, 775.0, '25 YEARS. A WHOLE GENERATION.', 'yblock', 50)
# --- the 90-year pan into today (charcoal)
CAMK.append((N(777.0) - .1, N(794.2) + .6, 38300, 1.0))
X = 38300
Card(X - 330, 500, 794.0, -1.5, w=640, clip=dict(path='07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4', start=2.0, ar=.5625, secs=6),
     label='Your dollar', focus=(794.6, 797.95), ftext=[(794.6, 'If the next one came,', 'serif', 840), (795.6, 'WHERE WOULD YOUR DOLLAR END UP?', 'yblock', 930)])
Txt(X + 420, 400, 794.3, 'If the next one came,', 'serif', 50)
Txt(X + 420, 540, 795.6, 'WHERE WOULD YOUR DOLLAR END UP?', 'yblock', 40)
# --- T2 protection
X = 40200; station(798.15, X)
Txt(X - 400, 300, 798.3, 'If your bank failed, the law protects you up to', 'serif', 40)
Txt(X - 400, 430, 801.0, '$250,000', 'yblock', 90)
Card(X + 360, 620, 802.95, 1.5, '02-07_fed-joint-statement_no-losses-taxpayer_special-assessment.png', 760, kind='clipping', tone='none',
     crop=(220, 355, 1190, 700), seed=5, label='Joint statement · Treasury, Fed & FDIC · 12 March 2023', lsize=24,
     hl=[((407 * 760 / 970, 64 * 760 / 970, 800 * 760 / 970, 90 * 760 / 970), 803.5, 804.3),
         ((16 * 760 / 970, 90 * 760 / 970, 562 * 760 / 970, 116 * 760 / 970), 804.5, 805.3)], focus=(803.1, 806.1), fit=True)
Txt(X - 400, 800, 803.6, 'In 2023 it protected every depositor at SVB', 'serif', 36)
# --- T3 not frozen
X = 42100; station(806.3, X)
Txt(X, 300, 806.45, 'Your dollar probably wouldn’t be…', 'serif', 56)
Txt(X - 160, 480, 807.9, 'Frozen', 'tape', 80, anchor='c', rot=-2)
Strike(X - 330, 490, 340, 808.4)
Txt(X + 160, 640, 809.7, 'Vanished', 'tape', 80, anchor='c', rot=1.5)
Strike(X - 30, 650, 380, 810.2)
# --- T4 quieter + Dollar Tracker
X = 44000; station(810.5, X)
Card(X - 380, 470, 810.55, -2.0, w=640, clip=dict(path='07-04_dollars-paying-bill-table_pexels-7735915.mp4', start=3.0, ar=.5625, secs=7), focus=(810.7, 812.75), ftext=[(810.7, 'What’s far more likely is quieter.', 'serif', 880)])
Txt(X - 380, 800, 810.65, 'What’s far more likely is quieter.', 'serif', 44)
def tracker(cv, x, y0, t):
    a = r(t, N(812.9), N(813.3))
    if a <= 0: return
    ww, hh = 560, 330
    P = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rectangle((0, 0, ww - 1, hh - 1), fill=(19, 18, 15, 245), outline=(78, 70, 52, 255), width=2)
    d.rectangle((0, 0, ww - 1, 52), fill=GOLD + (255,))
    d.text((22, 27), 'DOLLAR TRACKER', font=F(MONO, 24), fill=INK, anchor='lm')
    p = ease(ramp(t, N(814.6), N(815.4))); v = 100 - 8.34 * p
    d.text((ww / 2, 150), f'${v:,.2f}', font=font('InterDisplay-Black.otf', 104), fill=(WHITE if p < .02 else RED), anchor='mm')
    d.text((ww / 2, 238), 'WHAT YOUR $100 BUYS', font=F(MONOR, 22), fill=(200, 196, 186), anchor='mm')
    d.text((ww / 2, 285), 'EXAMPLE: PRICES +9.1% IN ONE YEAR', font=F(MONOR, 20), fill=GOLD, anchor='mm')
    P.putalpha(P.getchannel('A').point(lambda q: int(q * a)))
    cv.alpha_composite(P, (int(x + 140), int(260 + y0)))
Fn(X, 1300, tracker)
Txt(X + 420, 700, 813.5, 'Your dollar would survive…', 'serif', 44)
Txt(X + 420, 790, 814.85, 'AND BUY LESS.', 'yblock', 56)
# --- T5 value moves
X = 45900; station(815.45, X)
Card(X - 470, 520, 815.5, -1.5, w=560, clip=dict(path='07-04_dollar-bills-on-table_pexels-3977225.mp4', start=1.0, ar=.5625, secs=7), focus=(815.6, 817.35), ftext=[(815.6, 'The value it lost would move to…', 'serif', 880)])
Txt(X - 470, 230, 815.6, 'The value it lost would move to…', 'serif', 44)
def threads(cv, x, y0, t):
    d = ImageDraw.Draw(cv, 'RGBA')
    for i, ts in enumerate((817.65, 818.65, 819.7)):
        p = ease(ramp(t, N(ts) - .35, N(ts)))
        if p <= 0: continue
        sx, sy = x - 170, 520 + y0; ex, ey = x + 100, 330 + i * 170 + y0
        d.line((sx, sy, sx + (ex - sx) * p, sy + (ey - sy) * p), fill=GOLD + (235,), width=5)
        d.ellipse((sx + (ex - sx) * p - 9, sy + (ey - sy) * p - 9, sx + (ex - sx) * p + 9, sy + (ey - sy) * p + 9), fill=GOLD + (255,))
Fn(X, 1200, threads)
for i, (nm, ts) in enumerate([('Borrowers', 817.65), ('Governments', 818.65), ('Whoever got out first', 819.7)]):
    Txt(X + 120, 330 + i * 170, ts, nm, 'tape', 46, anchor='l', rot=(-1.5, 1, -1)[i])
# --- T6 outside America
X = 47800; station(821.3, X)
Txt(X, 190, 821.45, 'Outside America, the shock wouldn’t arrive through the banks', 'serif', 40)
Card(X - 540, 500, 822.2, -3.0, '05-03_wsj-pound-record-low-vs-dollar_26sep2022.png', 600, kind='clipping', tone='none', crop=(0, 120, 820, 320), seed=7,
     label='WSJ · 26 Sep 2022', lsize=24, focus=(824.9, 826.55), fit=True, ftext=[(825.25, 'IT WOULD ARRIVE THROUGH THE DOLLAR ITSELF', 'yblock', 930)])
Card(X + 60, 390, 822.8, 2.0, '05-04_cnbc-egypt-pound-worst-performing-lost-half-2022_4apr2023.png', 640, kind='clipping', tone='none',
     crop=(0, 30, 1130, 290), seed=8, label='CNBC · 4 Apr 2023', lsize=24, focus=(826.55, 828.1), fit=True, ftext=[(827.5, 'in the price of everything people buy', 'serif', 900)])
Card(X + 560, 580, 823.4, -1.5, '05-04_thecable-ghana-cedi-worlds-worst-performing_17oct2022.png', 640, kind='clipping', tone='none', seed=9,
     label='TheCable · 17 Oct 2022', lsize=24, focus=(828.1, 829.65), fit=True)
# --- T7 promise
X = 49700; station(829.75, X)
Card(X, 470, 829.8, -1.0, w=820, clip=dict(path='07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4', start=7.0, ar=.5625, secs=18), focus=(830.0, None), ftext=[(830.0, 'The money in your account was never really a pile of cash.', 'serif', 880, 834.3), (834.4, 'IT WAS ALWAYS A PROMISE.', 'yblock', 930, 835.4)])
Txt(X, 130, 829.95, 'The money in your account was never really a pile of cash.', 'serif', 44, o1=835.3)
Txt(X, 830, 834.4, 'IT WAS ALWAYS A PROMISE.', 'yblock', 70, o1=835.4)
CAMK.append((N(835.0), N(842.0), X, 1.06))
CAMK.sort()

def cam(t):
    x, z = 960, 1.0
    for t0, t1, x1, z1 in CAMK:
        if t >= t1: x, z = x1, z1
        elif t > t0:
            p = ease((t - t0) / (t1 - t0)); x, z = x + (x1 - x) * p, z + (z1 - z) * p
            break
        else: break
    return x, z

BOARD = None
def board_frame(t):
    global BOARD
    if BOARD is None: BOARD = make_board()
    cx, z = cam(t)
    vw, vh = W / z, H / z
    x0 = clamp(cx - vw / 2, 0, BW - vw); y0 = (BH - vh) / 2
    ix0, iy0 = int(x0), int(y0)
    cv = BOARD.crop((ix0, iy0, ix0 + int(vw) + 2, iy0 + int(vh) + 2))
    for e in EL:
        if isinstance(e, Card): e.scr = None
        w = getattr(e, 'w', 1600) or 1600
        if e.wx + w > x0 - 300 and e.wx - w < x0 + vw + 300: e.draw(cv, ix0, iy0, t)
    f = cv.convert('RGB').resize((W, H), Image.BICUBIC, box=(x0 - ix0, y0 - iy0, x0 - ix0 + vw, y0 - iy0 + vh))
    for e in FOCUS:
        e.sxy = None if getattr(e, 'scr', None) is None else ((e.scr[0] - (x0 - ix0)) * z, (e.scr[1] - (y0 - iy0)) * z); e.sz = z
    dx = abs(cam(t + .5 / FPS)[0] - cam(t - .5 / FPS)[0]) * z
    if dx > 3:
        a = np.asarray(f, np.float32); k = int(min(10, dx / 4)) + 2; acc = np.zeros_like(a)
        pd = int(dx) + 2; ap = np.pad(a, ((0, 0), (pd, pd), (0, 0)), mode='edge')
        for i in range(k):
            s = int((i / (k - 1) - .5) * dx); acc += ap[:, pd - s:pd - s + W]
        f = Image.fromarray((acc / k).astype(np.uint8))
    return f

# ================= screen overlays =================
def grain(f, amt=6):
    a = np.asarray(f).astype(np.int16) + np.random.normal(0, amt, (H // 2, W // 2, 1)).astype(np.int16).repeat(2, 0).repeat(2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def cine(img, dark=.15):
    a = np.asarray(img).astype(np.float32) / 255
    l = (a[..., :1] * .3 + a[..., 1:2] * .59 + a[..., 2:3] * .11)
    a = l + (a - l) * .8
    a = a + (1 - l) * np.array([.0, -.005, -.02]) + l * np.array([.05, .03, -.045])
    a = np.clip(a, 0, 1) ** 1.12 * (1 - dark)
    return Image.fromarray(np.clip(a * 255 * vignette(.75), 0, 255).astype(np.uint8))
def mtxt(f, s, x, y, size, col, op, anchor='lm', path=MONO):
    if op > 0: ImageDraw.Draw(f, 'RGBA').text((x, y), s, font=F(path, size), fill=col + (int(255 * op),), anchor=anchor)
def source_tag(f, s, op):
    if op <= 0: return
    d = ImageDraw.Draw(f, 'RGBA'); fo = F(MONOR, 20); tw = fo.getlength(s)
    d.rectangle((40, 40, 40 + tw + 44, 82), fill=(14, 13, 11, int(220 * op))); d.rectangle((40, 40, 47, 82), fill=GOLD + (int(255 * op),))
    d.text((64, 61), s, font=fo, fill=(235, 230, 220, int(255 * op)), anchor='lm')
TAGS = [  # (orig a, orig b, text)
    (677.5, 680.3, 'SOURCE: US BUREAU OF LABOR STATISTICS (UNEMPLOYMENT 1932: 23.6%)'),
    (712.5, 715.55, 'SOURCE: FDIC'), (755.0, 763.1, 'SOURCE: FDIC'), (768.3, 777.0, 'SOURCE: DOW JONES INDUSTRIAL AVERAGE, HISTORICAL CLOSES'),
    (798.3, 802.9, 'SOURCE: FDIC'), (802.95, 806.3, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023'),
    (812.9, 815.45, 'EXAMPLE: US CPI +9.1% IN THE YEAR TO JUNE 2022 (BLS).  $100 ÷ 1.091 = $91.66'),
]
CREDS = [(680.4, 693.75, 'DOROTHEA LANGE, 1936 · LIBRARY OF CONGRESS'), (724.1, 730.6, 'PHOTO: MINH NGUYEN / CC BY-SA 4.0'),
         (734.5, 739.55, 'FILMED 1932 · UNIVERSAL NEWSREEL'), (748.4, 754.6, 'PHOTO: G. EDWARD JOHNSON / CC BY 4.0')]

HOOK = [('07-04_dollar-bills-on-table_pexels-3977225.mp4', 0.5, 0.0, N(781.75) + .2), ('00-06_stock-market_pexels-8480244.mp4', 1.0, N(781.75) + .2, N(794.0) + .3)]
SLIDE0 = N(664.32) - .45
def hook_frame(t, st):
    for i, (p, s, a, b) in enumerate(HOOK):
        if a <= t < b or (i == 1 and t >= a):
            k = 'h%d' % i
            if k not in st: st[k] = Video(A + p, s, int((b - a + 1.0) * FPS))
            f = cine(st[k].next(), .3)
            if t - a < .07 and i > 0: f = Image.blend(f, Image.new('RGB', (W, H), (255, 248, 230)), .6)
            break
    f = Image.fromarray((np.asarray(f, np.float32) * ramp(t, 0, .5)).astype(np.uint8))
    yblock(f, 'WHAT HAPPENS TO YOUR MONEY', W / 2, 800, 60, r(t, N(778.0), N(778.3)) * (1 - ramp(t, N(781.75), N(781.75) + .15)))
    yblock(f, 'IF THE US ECONOMY COLLAPSES?', W / 2, 900, 60, r(t, N(780.2), N(780.5)) * (1 - ramp(t, N(781.75), N(781.75) + .15)))
    mtxt(f, 'Collapses don’t announce themselves.', W / 2, 860, 64, WHITE, r(t, N(792.2), N(792.5)), 'mm', SERIF)
    return f

FOCUS = [e for e in EL if isinstance(e, Card) and e.focus]
YG = np.clip((np.arange(H, dtype=np.float32) - 560) / 520, 0, 1)[:, None, None]
def draw_focus(f, e, t, p):
    S = e.focus_src(t); sw, sh = S.size
    fa = N(e.focus[0]); fb = N(e.focus[1]) if e.focus[1] is not None else END
    u = clamp((t - fa) / max(1, fb - fa), 0, 1)
    if e.fit:
        sc = min(1760 / sw, 960 / sh) * (1 + .035 * u); TW = sw * sc; C1 = (0, 0, sw, sh)
    else:
        cw, ch = sw, sw * 9 / 16
        if ch > sh: ch, cw = sh, sh * 16 / 9
        k = 1 - .07 * u; cw *= k; ch *= k
        cx = clamp(e.fc[0] * sw, cw / 2, sw - cw / 2); cy = clamp(e.fc[1] * sh, ch / 2, sh - ch / 2)
        C1 = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2); TW = W
    C = tuple(a0 * (1 - p) + a1 * p for a0, a1 in zip((0, 0, sw, sh), C1))
    z = e.sz; w0 = e.w * z; sx, sy = e.sxy
    rw = w0 + (TW - w0) * p; rh = rw * (C[3] - C[1]) / (C[2] - C[0])
    ox, oy = sx + (W / 2 - sx) * p, sy + (H / 2 - sy) * p
    rot = e.rot * (1 - p)
    base = np.asarray(f, np.float32)
    if e.fit and e.kind != 'clipping':
        if e.clip or e._bg is None:
            bw = min(sw, sh * 16 / 9); bh = bw * 9 / 16
            b = S.crop((int((sw - bw) / 2), int((sh - bh) / 2), int((sw + bw) / 2), int((sh + bh) / 2))).resize((240, 135), Image.BILINEAR)
            e._bg = np.asarray(b.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC), np.float32) * .42
        base = base * (1 - p) + e._bg * p
    else:
        base = base * (1 - (.6 if e.fit else .3) * p)
    f = Image.fromarray(base.astype(np.uint8))
    iw, ih = max(2, int(rw)), max(2, int(rh))
    im = S.crop(tuple(int(v) for v in C)).resize((iw, ih), Image.BICUBIC if p > .95 else Image.BILINEAR)
    if e.kind == 'clipping':
        if e._tm is None: e._tm = torn_mask(int(TW), int(TW * sh / sw), e.seed)
        m = e._tm.resize((iw, ih), Image.BILINEAR)
    else:
        rad = 14 if e.fit else 16 * z * (1 - p)
        m = Image.new('L', (iw, ih), 255)
        if rad >= 1:
            m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), rad, fill=255)
    P = 40; L = Image.new('RGBA', (iw + 2 * P, ih + 2 * P), (0, 0, 0, 0))
    if e.fit or p < .999:
        sm = Image.new('L', (L.width // 4, L.height // 4), 0); sm.paste(m.resize((max(1, iw // 4), max(1, ih // 4))), ((P + 6) // 4, (P + 10) // 4))
        sm = sm.filter(ImageFilter.GaussianBlur(4)).resize(L.size, Image.BILINEAR).point(lambda v: int(v * .65))
        L.paste(Image.new('RGBA', L.size, (0, 0, 0, 255)), (0, 0), sm)
    L.paste(im, (P, P), m)
    if abs(rot) > .05: L = L.rotate(rot, Image.BICUBIC, expand=True)
    f.paste(L, (int(ox - L.width / 2), int(oy - L.height / 2)), L)
    q = clamp((p - .6) / .4, 0, 1)
    if e.ftext and q > 0 and not e.fit:
        f = Image.fromarray((np.asarray(f, np.float32) * (1 - .62 * q * YG)).astype(np.uint8))
    if e.label:
        lx0, ly0 = sx - w0 / 2 + 26, sy + e.h * z / 2 - 4
        lx1, ly1 = (60, 1012) if not e.fit else (ox - rw / 2 + 26, oy + rh / 2 - 4)
        fr = f.convert('RGBA')
        tape(fr, e.label, lx0 + (lx1 - lx0) * p, ly0 + (ly1 - ly0) * p, 9, rot, e.lsize if p < .6 else 34)
        f = fr.convert('RGB')
    for it in e.ftext:
        o, s_, kind, y = it[:4]
        a = r(t, N(o), N(o) + .35) * q
        if len(it) > 4: a *= 1 - ramp(t, N(it[4]) - .25, N(it[4]))
        if a <= 0: continue
        if kind == 'yblock': yblock(f, s_, W / 2, y, 54, a)
        elif kind == 'mono': mtxt(f, s_, W / 2, y, 30, GOLD, a, 'mm', MONO)
        else:
            mtxt(f, s_, W / 2 + 3, y + 3, 52, (0, 0, 0), a * .7, 'mm', SERIF); mtxt(f, s_, W / 2, y, 52, WHITE, a, 'mm', SERIF)
    return f

def frame_at(t, st):
    if t < SLIDE0: f = hook_frame(t, st)
    elif t < SLIDE0 + .6:
        e = ease(ramp(t, SLIDE0, SLIDE0 + .6)); hf = hook_frame(t, st); bf = board_frame(t)
        f = Image.new('RGB', (W, H)); f.paste(hf, (int(-e * W * .35), 0)); f.paste(bf, (int(W * (1 - e)), 0))
        a = np.pad(np.asarray(f, np.float32), ((0, 0), (42, 42), (0, 0)), mode='edge')
        f = Image.fromarray((sum(a[:, 42 - int(s):42 - int(s) + W] for s in np.linspace(-40, 40, 7)) / 7).astype(np.uint8))
    elif t < END - 4.6:
        f = board_frame(t)
        for e in FOCUS:
            pf = e.fprog(t)
            if pf > .001 and e.sxy is not None: f = draw_focus(f, e, t, pf)
        for a, b, s in TAGS:
            if N(a) - .3 < t < N(b) + .3: source_tag(f, s, r(t, N(a), N(a) + .35) * (1 - ramp(t, N(b) - .3, N(b))))
        for a, b, s in CREDS:
            if N(a) - .3 < t < N(b) + .3: mtxt(f, s, W - 40, 50, 18, (235, 228, 214), .9 * r(t, N(a), N(a) + .35) * (1 - ramp(t, N(b) - .3, N(b))), 'rm', MONOR)
        # FDR's real voice
        fa = r(t, FDR_T - .3, FDR_T + .2) * (1 - ramp(t, FDR_T + 5.6, FDR_T + 6.0))
        if fa > 0:
            f = Image.fromarray((np.asarray(f, np.float32) * (1 - .6 * fa)).astype(np.uint8))
            mtxt(f, 'HIS REAL VOICE', W / 2, 330, 30, GOLD, fa, 'mm', MONO)
            mtxt(f, '“We do not want and will not have', W / 2, 480, 64, WHITE, fa * r(t, FDR_T + .3, FDR_T + .7), 'mm', SERIF)
            mtxt(f, 'another epidemic of bank failures.”', W / 2, 570, 64, WHITE, fa * r(t, FDR_T + 2.4, FDR_T + 2.8), 'mm', SERIF)
            mtxt(f, 'FRANKLIN D. ROOSEVELT  ·  FIRESIDE CHAT ON THE BANKING CRISIS  ·  12 MARCH 1933', W / 2, 700, 22, (225, 218, 205), fa, 'mm', MONOR)
            source_tag(f, 'AUDIO: FIRESIDE CHAT 1, 12 MARCH 1933 · PUBLIC DOMAIN', fa)
        # closing question
        o = r(t, N(835.2), N(835.7))
        if o > 0:
            f = Image.fromarray((np.asarray(f, np.float32) * (1 - .7 * o)).astype(np.uint8))
            mtxt(f, 'In a crisis, the real question', W / 2, 300, 54, WHITE, o, 'mm', SERIF)
            s1 = 'isn’t whether the promise will be kept'; a1 = r(t, N(837.2), N(837.5))
            mtxt(f, s1, W / 2, 400, 48, (200, 196, 186), a1, 'mm', SERIF)
            if t > N(839.1):
                p = ease(ramp(t, N(839.1), N(839.5))); w = F(SERIF, 48).getlength(s1) + 30
                ImageDraw.Draw(f).line((W / 2 - w / 2, 404, W / 2 - w / 2 + w * p, 400), fill=RED, width=7)
            yblock(f, 'IT’S WHAT THE PROMISE WILL BE WORTH', W / 2, 560, 58, r(t, N(839.5), N(839.8)))
            yblock(f, 'BY THE TIME IT IS.', W / 2, 660, 58, r(t, N(841.1), N(841.4)))
        f = Image.fromarray((np.asarray(f, np.float32) * (1 - ramp(t, END - 5.2, END - 4.6))).astype(np.uint8))
    else:
        f = Image.new('RGB', (W, H), (10, 10, 10)); t0 = END - 4.6
        e = eout(ramp(t, t0 + .2, t0 + .7)); out = 1 - ramp(t, END - 1.0, END - .1)
        if e > 0:
            d = ImageDraw.Draw(f, 'RGBA'); R = 150 * (.7 + .3 * e); cx, cy = W / 2, 470
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD + (int(255 * e * out),))
            d.text((cx, cy + 6), 'LL', font=font('InterDisplay-Black.otf', int(150 * (.7 + .3 * e))), fill=INK + (int(255 * e * out),), anchor='mm')
            yblock(f, 'THE LONG LENS', W / 2, 720, 64, eout(ramp(t, t0 + .5, t0 + .9)) * out)
            mtxt(f, 'GLOBAL ECONOMICS, SEEN THROUGH A LONGER LENS.', W / 2, 810, 26, WHITE, eout(ramp(t, t0 + .8, t0 + 1.2)) * out, 'mm', MONOR)
    if SLIDE0 + .6 <= t < END - 4.6:
        f = Image.fromarray(np.clip(np.asarray(f, np.float32) * vignette(.45), 0, 255).astype(np.uint8))
    return grain(f, 6)

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for s in sys.argv[sys.argv.index('--preview') + 1].split(','):
            t = float(s[1:]) if s.startswith('n') else N(float(s))
            frame_at(t, {}).save(f'{out}_{t:06.2f}.jpg', quality=85)
        sys.exit()
    if '--info' in sys.argv:
        print('END', END, 'FDR_T', FDR_T); sys.exit()
    a0, a1 = 0, int(END * FPS)
    if '--range' in sys.argv:
        a0, a1 = [int(float(x) * FPS) for x in sys.argv[sys.argv.index('--range') + 1].split(':')]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'grain', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    st = {}
    for i in range(a0, a1):
        p.stdin.write(frame_at(i / FPS, st).tobytes())
        if i % 300 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()
