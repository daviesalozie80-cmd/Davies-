#!/usr/bin/env python3
"""3-minute test v3: the reference's archive style.
Clusters of straight photos and film frames that fill the frame; a camera that is always drifting, glides in until one
item fills ~85% of the height, and whip-pans sideways (motion blur) to the next cluster; film plays inside the frames;
background colour changes with a hard edge; full-screen footage shrinks back into a card. Very little text.
usage: test4.py out.mp4 [--range a:b] [--preview t,...]   (preview: original voice times, prefix n for new time)"""
import sys, math, subprocess, functools
sys.argv, _argv = sys.argv[:1], sys.argv
import test3 as T3
sys.argv = _argv
from test3 import (W, H, FPS, A, N, END, FDR_T, SLIDE0, F, SERIF, MONO, MONOR, GOLD, INK, WHITE, RED, clamp, ease, eout, ramp, r,
                   sepia, torn_mask, tape, source_tag, mtxt, grain, vignette, font)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
SERIFR = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'

# ================= pages & backgrounds =================
PW = 2400
def PX(k): return 960 + k * PW
KRAFT, BLACK, CHARC = (120, 101, 78), (17, 16, 15), (36, 34, 31)
SEC = {0: CHARC, 1: KRAFT, 2: KRAFT, 3: KRAFT, 4: KRAFT, 5: KRAFT, 6: KRAFT, 7: BLACK, 8: BLACK, 9: BLACK, 10: BLACK,
       11: CHARC, 12: CHARC, 13: CHARC, 14: CHARC, 15: CHARC, 16: CHARC}
NP = 17; BW = PX(NP) - 960 + 1200 + 200; OY = 820; BH = 1080 + 2 * OY

def make_board():
    rng = np.random.default_rng(11)
    base = np.zeros((1, BW, 3), np.float32)
    for k in range(NP):
        a = max(0, PX(k) - PW // 2); b = min(BW, PX(k) + PW // 2); base[0, a:b] = SEC[k]
    base[0, :max(0, PX(0) - PW // 2)] = SEC[0]; base[0, PX(NP - 1) + PW // 2:] = SEC[NP - 1]
    TW = 2048; fib = Image.new('L', (TW, BH), 128); d = ImageDraw.Draw(fib)
    for _ in range(3200):
        x0, y0 = rng.random() * TW, rng.random() * BH; ang = rng.random() * math.pi; ln = 6 + rng.random() * 24
        d.line((x0, y0, x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln), fill=int(128 + rng.choice([-1, 1]) * (8 + rng.random() * 18)))
    for _ in range(1800):
        x0, y0 = rng.random() * TW, rng.random() * BH; s = rng.random() * 1.8
        d.ellipse((x0, y0, x0 + s, y0 + s), fill=int(80 + rng.random() * 40))
    low = Image.fromarray((rng.random((BH // 64 + 2, TW // 64 + 2)) * 255).astype(np.uint8)).resize((TW, BH), Image.BICUBIC)
    tex = (np.asarray(fib, np.float32) / 128) ** .55 * (1 + (np.asarray(low, np.float32) / 255 - .5) * .14)
    tex += rng.normal(0, .04, (BH, TW)).astype(np.float32)
    tex = np.tile(tex, (1, BW // TW + 1))[:, :BW]
    return Image.fromarray(np.clip(base * tex[..., None], 0, 255).astype(np.uint8))

# ================= items =================
GEN = {}
@functools.lru_cache(40)
def src(name, crop=None, tone='bw'):
    if name in GEN: return GEN[name]
    im = Image.open(A + name)
    im = im.convert('L').convert('RGB') if im.mode in ('L', 'I;16', 'I') else im.convert('RGB')
    if crop: im = im.crop(crop)
    if max(im.size) > 2600: im.thumbnail((2600, 2600), Image.LANCZOS)
    if tone == 'bw':  # archive photos: keep them black & white with a faint warm paper tone, like the reference
        g = ImageOps.autocontrast(im.convert('L'), cutoff=.5)
        im = ImageOps.colorize(g, (18, 16, 14), (242, 238, 228), mid=(124, 118, 108))
    return im
@functools.lru_cache(40)
def src_small(name, crop, tone):
    im = src(name, crop, tone); return im.resize((900, int(900 * im.height / im.width)), Image.LANCZOS) if im.width > 900 else im

ITEMS = []
class Item:
    """photo / film frame / clipping / note on page k at (dx,dy) from the page centre; w = world width"""
    def __init__(self, k, dx, dy, w, img=None, crop=None, tone='bw', clip=None, kind='photo', labels=(), pop=None, seed=1, hl=None, dyn=None,
                 ar=None):
        self.wx, self.wy, self.w = PX(k) + dx, 540 + dy, w
        self.img, self.crop, self.tone, self.clip, self.kind, self.seed, self.hl, self.dyn = img, crop, tone, clip, kind, seed, hl, dyn
        self.labels = [(N(l[0]), l[1], N(l[2]) if len(l) > 2 else 1e9) for l in labels]
        self.pop = N(pop) if pop is not None else None
        if clip:
            self.ar = clip['ar']; self.reader = None; self.fi = -1; self.last = None
            fit = clip['ar'] > .6
            self.hw, self.hh = (int(1080 / clip['ar']) // 2 * 2, 1080) if fit else (1920, int(1920 * clip['ar']) // 2 * 2)
            self.play = N(clip['play'])
        elif dyn: self.ar = ar
        else:
            s = src(img, crop, tone); self.ar = s.height / s.width
        self.h = self.w * self.ar; self._tm = None
        ITEMS.append(self)
    def frame(self, t):
        if self.dyn: return self.dyn(t)
        if self.clip:
            c = self.clip
            if self.reader is None:
                vf = (c['crop'] + ',' if c.get('crop') else '') + f'fps={FPS},scale={self.hw}:{self.hh}:force_original_aspect_ratio=increase,crop={self.hw}:{self.hh}'
                self.reader = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(c['start']), '-i', A + c['path'], '-frames:v', str(int(c.get('secs', 14) * FPS)),
                                                '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            want = max(0, int((t - self.play) * FPS))
            while self.fi < want or self.last is None:
                b = self.reader.stdout.read(self.hw * self.hh * 3)
                if len(b) == self.hw * self.hh * 3:
                    im = Image.frombytes('RGB', (self.hw, self.hh), b)
                    self.last = src_tone(im, c.get('tone'))
                elif self.last is None: self.last = Image.new('RGB', (self.hw, self.hh), (20, 20, 20))
                self.fi += 1
            return self.last
        im = src(self.img, self.crop, self.tone)
        if self.hl:
            pv = [ease(ramp(t, N(a), N(b))) for (_, a, b) in self.hl]
            if any(v > 0 for v in pv):
                k = im.width / self.w; im = im.copy(); m = Image.new('RGB', im.size, (255, 255, 255)); d = ImageDraw.Draw(m)
                for ((x0, y0, x1, y1), _, _), v in zip(self.hl, pv):
                    if v > 0: d.rectangle((x0 * k, y0 * k, (x0 + (x1 - x0) * v) * k, y1 * k), fill=(255, 206, 46))
                im = Image.fromarray((np.asarray(im).astype(np.uint16) * np.asarray(m) // 255).astype(np.uint8))
        return im
    def small(self, t):
        if self.clip or self.dyn or self.hl: return None
        return src_small(self.img, self.crop, self.tone)

def src_tone(im, tone):
    if tone == 'sepia':
        g = ImageOps.autocontrast(im.convert('L'), cutoff=.5)
        return ImageOps.colorize(g, (18, 16, 14), (242, 238, 228), mid=(124, 118, 108))
    return im

class Text:
    """text printed on a page (world coords): kind title | serif | tape"""
    def __init__(self, k, dx, dy, o, s, kind='serif', size=60, o1=None, strike=None):
        self.wx, self.wy, self.o, self.s, self.kind, self.size = PX(k) + dx, 540 + dy, N(o), s, kind, size
        self.o1 = N(o1) if o1 else None; self.strike = N(strike) if strike else None
        TEXTS.append(self)
TEXTS = []

# ================= camera =================
SHOTS = []  # (t_start, dur, x, y, z, kind)
def shot(t, x, y, z, dur=.9, kind='glide'): SHOTS.append((t, dur, x, y, z, kind))
def focus(o, it, dur=1.0, fill=.86, new=False, dz=0):
    z = min(fill * 1080 / it.h, .86 * 1920 / it.w) + dz
    shot(o if new else N(o), it.wx, it.wy, z, dur, 'glide')
def page(o, k, z=1.0, dur=1.0, kind='glide', new=False, dx=0, dy=0): shot(o if new else N(o), PX(k) + dx, 540 + dy, z, dur, kind)
def whip(o, k_or_item, new=False, dur=.6):
    t = o if new else N(o)
    if isinstance(k_or_item, Item):
        it = k_or_item; z = min(.86 * 1080 / it.h, .86 * 1920 / it.w); SHOTS.append((t, dur, it.wx, it.wy, z, 'whip'))
    else: SHOTS.append((t, dur, PX(k_or_item), 540, 1.0, 'whip'))

DRIFT = 9.0   # screen px / s, always moving like the reference
def cam(t):
    S = sorted(SHOTS); x, y, z = S[0][2:5]; arrive = 0; dsign = 1
    for i, (t0, d, x1, y1, z1, kind) in enumerate(S):
        if t < t0: break
        hx = x + DRIFT * dsign * (t0 - arrive) / z; hz = z * (1 + .004 * (t0 - arrive))
        if t < t0 + d:
            p = (t - t0) / d
            e = (p * p * (3 - 2 * p)) if kind == 'glide' else (1 - (1 - p) ** 3 if p > .5 else 4 * p ** 3) if kind == 'whip' else p
            if kind == 'whip': e = ease(p) ** 1.0
            zz = math.exp(math.log(hz) + (math.log(z1) - math.log(hz)) * e)
            return hx + (x1 - hx) * e, y + (y1 - y) * e, zz, kind
        x, y, z = x1, y1, z1; arrive = t0 + d; dsign = -dsign if i % 3 == 0 else dsign
    return x + DRIFT * dsign * (t - arrive) / z, y, z * (1 + .004 * (t - arrive)), 'hold'

# ================= rendering =================
BOARD = None
def rmask(w, h, rad):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=255); return m
def put_item(f, it, t, sx, sy, sw, sh):
    if sx + sw < -50 or sx > W + 50 or sy + sh < -50 or sy > H + 50: return
    a = 1.0; sc = 1.0
    if it.pop is not None:
        a = eout(ramp(t, it.pop, it.pop + .3))
        if a <= 0: return
        sc = 1.08 - .08 * a
    sw2, sh2 = sw * sc, sh * sc; sx -= (sw2 - sw) / 2; sy -= (sh2 - sh) / 2
    iw, ih = max(2, int(sw2)), max(2, int(sh2))
    sm = it.small(t)
    base = sm if (sm is not None and iw <= sm.width) else it.frame(t)
    im = base.resize((iw, ih), Image.BILINEAR if iw < base.width else Image.BICUBIC)
    if it.kind == 'clipping':
        if it._tm is None: it._tm = torn_mask(1200, int(1200 * it.ar), it.seed)
        m = it._tm.resize((iw, ih), Image.BILINEAR)
    else: m = rmask(iw, ih, max(3, min(14, int(iw / 60))))
    if a < 1: m = m.point(lambda v: int(v * a))
    # soft shadow, quarter res
    P = 30; qs = (max(1, (iw + 2 * P) // 4), max(1, (ih + 2 * P) // 4))
    sh_ = Image.new('L', qs, 0); sh_.paste(m.resize((max(1, iw // 4), max(1, ih // 4))), (P // 4 + 1, P // 4 + 2))
    sh_ = sh_.filter(ImageFilter.GaussianBlur(3)).resize((iw + 2 * P, ih + 2 * P), Image.BILINEAR).point(lambda v: int(v * .45 * a))
    f.paste((0, 0, 0), (int(sx) - P, int(sy) - P), sh_)
    f.paste(im, (int(sx), int(sy)), m)
    # tape labels, bottom-left, stacked upward
    vis = [(o, s) for o, s, e in it.labels if o <= t < e]
    if vis and sw >= 380:
        fr = f.convert('RGBA'); size = 26 if sw < 700 else 32
        for i, (o, s) in enumerate(vis[::-1]):
            tape(fr, s, sx + 22, sy + sh - 8 - i * size * 1.75, t - o, 0, size)
        f.paste(fr.convert('RGB'))

def put_text(f, tx, t, x, y, z):
    a = eout(ramp(t, tx.o, tx.o + .4))
    if tx.o1: a *= 1 - ramp(t, tx.o1 - .3, tx.o1)
    if a <= 0: return
    sx, sy = (tx.wx - x) * z + W / 2, (tx.wy - y) * z + H / 2
    size = max(8, int(tx.size * z))
    if tx.kind == 'tape':
        fr = f.convert('RGBA'); tape(fr, tx.s, sx, sy, t - tx.o, 0, size, 'c'); f.paste(fr.convert('RGB')); return
    path = SERIFR if tx.kind == 'title' else SERIF
    d = ImageDraw.Draw(f, 'RGBA'); fo = F(path, size)
    d.text((sx, sy), tx.s, font=fo, fill=(240, 234, 222, int(255 * a)), anchor='mm')
    if tx.strike and t > tx.strike:
        p = ease(ramp(t, tx.strike, tx.strike + .35)); w = fo.getlength(tx.s) + 20
        d.line((sx - w / 2, sy + 4, sx - w / 2 + w * p, sy), fill=RED + (255,), width=max(2, int(6 * z)))

def board_frame(t):
    global BOARD
    if BOARD is None: BOARD = make_board()
    x, y, z, kind = cam(t)
    vw, vh = W / z, H / z
    bx0, by0 = x - vw / 2, y + OY - vh / 2
    bx0 = clamp(bx0, 0, BW - vw - 1); by0 = clamp(by0, 0, BH - vh - 1)
    f = BOARD.resize((W, H), Image.BILINEAR, box=(bx0, by0, bx0 + vw, by0 + vh))
    x, y = bx0 + vw / 2, by0 + vh / 2 - OY
    for it in ITEMS:
        sw, sh = it.w * z, it.h * z
        put_item(f, it, t, (it.wx - x) * z + W / 2 - sw / 2, (it.wy - y) * z + H / 2 - sh / 2, sw, sh)
    for tx in TEXTS: put_text(f, tx, t, x, y, z)
    # motion blur on fast moves
    x2 = cam(t + .5 / FPS)[0]; x1 = cam(t - .5 / FPS)[0]; dx = abs(x2 - x1) * z
    if dx > 4 and kind == 'whip':
        a = np.asarray(f, np.float32); k = int(min(14, dx / 5)) + 2; acc = np.zeros_like(a)
        pd = int(dx) + 2; ap = np.pad(a, ((0, 0), (pd, pd), (0, 0)), mode='edge')
        for i in range(k):
            s = int((i / (k - 1) - .5) * dx); acc += ap[:, pd - s:pd - s + W]
        f = Image.fromarray((acc / k).astype(np.uint8))
    return f

# ================= generated objects (clearly graphics, not documents) =================
def note(lines, w=560, h=330):
    im = Image.new('RGB', (w, h), (238, 230, 210)); d = ImageDraw.Draw(im)
    for yy in range(70, h, 38): d.line((24, yy, w - 24, yy), fill=(200, 188, 160), width=1)
    d.line((70, 0, 70, h), fill=(214, 150, 140), width=2)
    for (s, path, size, yy, col) in lines: d.text((w / 2 + 20, yy), s, font=F(path, size), fill=col, anchor='mm')
    return im
PINK = (34, 27, 20)
GEN['note1934'] = note([('1934', MONO, 30, 70, PINK), ('insured up to', SERIF, 34, 135, PINK), ('$2,500', SERIF, 96, 230, PINK)])
GEN['noteToday'] = note([('TODAY', MONO, 30, 70, PINK), ('insured up to', SERIF, 34, 135, PINK), ('$250,000', SERIF, 92, 228, (170, 40, 30)),
                         ('per depositor, per bank', SERIF, 26, 300, PINK)], h=340)
GEN['note250'] = GEN['noteToday']
DOW = T3.DOW
def dow_img(t):
    cw, ch = 1300, 700; L = Image.new('RGB', (cw, ch), (236, 228, 208)); d = ImageDraw.Draw(L)
    for gx in range(0, cw, 40): d.line((gx, 0, gx, ch), fill=(208, 196, 170), width=1)
    for gy in range(0, ch, 40): d.line((0, gy, cw, gy), fill=(208, 196, 170), width=1)
    X0, X1, Yb, Yt = 90, cw - 60, ch - 90, 120
    Xf = lambda yr: X0 + (yr - 1929) / (1955 - 1929) * (X1 - X0); Yf = lambda v: Yb - v / 420 * (Yb - Yt)
    d.text((44, 56), 'DOW JONES INDUSTRIAL AVERAGE, 1929 – 1954', font=F(MONO, 28), fill=PINK, anchor='lm')
    for yr in (1929, 1932, 1935, 1940, 1945, 1950, 1954): d.text((Xf(yr), Yb + 40), str(yr), font=F(MONOR, 24), fill=PINK, anchor='mm')
    pk = Yf(381.17)
    for xx in range(X0, X1, 24): d.line((xx, pk, xx + 12, pk), fill=(150, 120, 60), width=3)
    d.text((X0 + 10, pk - 26), '1929 PEAK', font=F(MONO, 24), fill=(120, 90, 30), anchor='lm')
    yr_end = 1929 + 26 * ease(ramp(t, N(768.6), N(775.3)))
    pts = [(Xf(a), Yf(v)) for a, v in DOW if a <= yr_end]
    if len(pts) > 1: d.line(pts, fill=(196, 130, 0), width=8, joint='curve')
    if t > N(769.6): d.text((Xf(1933.2), Yf(41.22) + 24), '−89%', font=F(SERIF, 70), fill=(180, 40, 30), anchor='lm')
    return L

# ================= the edit =================
P = 'clip'
# --- page 0 · hook (full-screen footage that shrinks into cards)
h1 = Item(0, -300, -120, 1100, clip=dict(path='07-04_dollar-bills-on-table_pexels-3977225.mp4', start=.5, ar=.5625, play=0, secs=16))
h2 = Item(0, 560, 300, 720, clip=dict(path='00-06_stock-market_pexels-8480244.mp4', start=1.0, ar=.5625, play=781.0, secs=10))
h3 = Item(0, 620, -270, 560, clip=dict(path='01-07b_blank-phone-screen-dark_pexels-6611954.mp4', start=1.0, ar=.5625, play=0, secs=16))
shot(0, h1.wx, h1.wy, W / h1.w * 1.07, .01)
page(N(781.75) - .5, 0, .92, .9, new=True, dx=120)
shot(N(792.05) - .35, h2.wx, h2.wy, W / h2.w * 1.07, .8)
# --- page 1 · title
Text(1, 0, -40, 664.4, 'THE LAST TIME AMERICA BROKE', 'title', 64)
Text(1, 0, 60, 664.9, '1929 – 1933', 'tape', 34)
whip(SLIDE0 - .1, 1, new=True, dur=.7)
# --- page 2 · the crash
nyse = Item(2, -560, 0, 540, '06-01_crowd-outside-nyse-29oct1929_public-domain.jpg', labels=[(667.4, 'Wall Street, New York · 29 Oct 1929')])
br1 = Item(2, 330, 10, 840, '06-03_breadline-nyc_NARA-195524_public-domain.jpg', labels=[(671.5, 'Breadline, New York · Great Depression')])
whip(666.95 - .55, 2)
focus(667.5, nyse, 1.0)
focus(671.1, br1, 1.0)
# --- page 3 · 1 in 4, Lange
br2 = Item(3, -560, -248, 570, '06-03_breadline-nyc-1932_NARA-196506_public-domain.jpg',
           labels=[(676.1, 'Breadline, New York · 1932'), (677.5, '1 in 4 workers had no job')])
lange = Item(3, -560, 250, 570, '06-05_migrant-mother-with-baby-at-tent_Lange-1936_LOC-fsa-8b29523_public-domain.jpg',
             labels=[(680.7, 'Pea pickers’ camp, California · 1936')])
mm = Item(3, 400, 0, 640, '06-04_migrant-mother_Dorothea-Lange-1936_LOC-fsa-8b29516_public-domain.jpg',
          labels=[(686.7, 'Florence Owens Thompson · March 1936')])
whip(675.75 - .5, br2)
focus(680.4, lange, 1.0)
focus(686.3, mm, 1.1)
# --- page 4 · savings, no guarantee
mich = Item(4, -470, -200, 600, '00-08_michigan-bank-run-feb-1933_NARA_public-domain_SMALL.jpg', labels=[(694.2, 'Bank run, Michigan · Feb 1933')])
amu = Item(4, 400, 160, 780, '01-08_american-union-bank-run-1931_NARA_public-domain.jpg',
           labels=[(702.6, 'American Union Bank, New York · 1931'), (703.6, 'No federal guarantee')])
whip(693.75 - .5, 4)
focus(696.4, mich, 1.1, fill=.7)
focus(702.0, amu, 1.0)
# --- page 5 · 9,000 banks, the rumour
gates = Item(5, -430, -170, 720, '06-06_crowd-at-closed-bank-gates-nyc_NYWT-LOC-cph-3c30861.jpg',
             labels=[(709.8, 'Closed bank, New York · 1933'), (712.6, '1930–33 · about 9,000 US banks shut')])
police = Item(5, 400, 190, 760, '00-08_MAIN_loc-2002709319_policemen-announce-bank-closed_1933.tif',
              labels=[(715.8, 'Police tell depositors their bank is closed · 1933')])
whip(709.4 - .5, gates)
focus(715.4, police, 1.0)
# --- page 6 · SVB, the same fear
svb = Item(6, 0, 0, 980, '00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg', tone='none',
           labels=[(724.3, 'Silicon Valley Bank, Santa Clara · 13 March 2023'), (727.1, '2023 · in a day'), (728.0, '1930s · months')])
whip(724.0 - .5, 6)
focus(724.6, svb, 1.2)
# --- page 7 · black · March 1933 + newsreel
Text(7, -560, -30, 730.8, 'March 1933', 'serif', 120, o1=734.6)
Text(7, -560, 90, 732.0, 'The country on the edge', 'tape', 32, o1=734.6)
news = Item(7, 380, 0, 960, clip=dict(path='06-02_newsreel-FDR-1932-DNC_universal-newsreel.webm', start=17.0, ar=.75, crop='crop=960:720:160:0',
                                      tone='sepia', play=730.7, secs=14), labels=[(735.0, 'Newsreel · Chicago · July 1932')])
whip(730.62 - .5, 7)
focus(734.4, news, 1.0)
# --- page 8 · black · closed every bank, the radio
desk = Item(8, -420, -180, 740, '06-07_FDR-at-desk-22mar1933_Underwood-NatPhotoCo-LOC-npcc-28331.jpg',
            labels=[(739.7, 'Roosevelt at his desk · March 1933'), (740.2, '6 March 1933 · every bank closed')])
mic = Item(8, 400, 170, 760, '06-09_FDR-fireside-chat-microphones-1937_Harris-Ewing-LOC-hec-47304_public-domain.jpg',
           labels=[(741.9, 'At the microphones · a later fireside chat, 1937', 744.3)])
whip(739.55 - .5, desk)
focus(741.45, mic, 1.0)
# --- page 9 · black · FDIC
fdic = Item(9, -380, -40, 860, '06-10_FDIC-sign-washington-dc_GEdwardJohnson_CC-BY-4.0.jpg', tone='none',
            labels=[(748.8, 'FDIC sign, Washington DC · 2025'), (749.4, 'June 1933 · Congress creates the FDIC')])
n1 = Item(9, 560, -210, 520, 'note1934', tone='none', kind='note', pop=757.3)
n2 = Item(9, 600, 200, 520, 'noteToday', tone='none', kind='note', pop=760.2)
shot(N(748.3) - .55, fdic.wx, fdic.wy, min(.86 * 1080 / fdic.h, .86 * 1920 / fdic.w), .6, 'whip')
page(754.5, 9, 1.0, 1.1, dx=60)
# --- every rescue: pull right back over the whole 1933 wall
page(763.1, 9, 1.1, 3.0, dx=420)
# --- page 10 · Dow chart
dow = Item(10, 0, 0, 1300, 'dow', dyn=dow_img, ar=700 / 1300, kind='note',
           labels=[(769.8, '−89% by July 1932'), (774.0, '25 years to get back')])
whip(768.12 - .45, dow, dur=.8)
# --- page 11 · charcoal · today
macro = Item(11, -380, -210, 900, clip=dict(path='07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4', start=2.0, ar=.5625, play=794.0, secs=14))
n3 = Item(11, 600, -250, 480, 'note250', tone='none', kind='note', pop=800.9)
js = Item(11, 300, 270, 900, '02-07_fed-joint-statement_no-losses-taxpayer_special-assessment.png', tone='none', kind='clipping', crop=(220, 355, 1190, 700),
          seed=5, labels=[(803.0, 'Joint statement · Treasury, Fed & FDIC · 12 March 2023')],
          hl=[((407 * 900 / 970, 64 * 900 / 970, 800 * 900 / 970, 90 * 900 / 970), 803.6, 804.4),
              ((16 * 900 / 970, 90 * 900 / 970, 562 * 900 / 970, 116 * 900 / 970), 804.6, 805.4)])
shot(N(777.0) + 1.0, macro.wx, macro.wy, min(.86 * 1080 / macro.h, .86 * 1920 / macro.w), 1.3, 'whip')
page(798.2, 11, 1.0, 1.0)
focus(802.8, js, 1.0)
# --- page 12 · frozen? / buy less
atm = Item(12, -420, -200, 820, clip=dict(path='01-01_atm-card-tap_pexels-5700357.mp4', start=1.0, ar=.5625, play=806.3, secs=12))
groc = Item(12, 400, 200, 820, clip=dict(path='04-02_couple-grocery-shopping_pexels-4121625.mp4', start=1.0, ar=.5625, play=810.4, secs=8),
            labels=[(812.9, '2022 · US prices up 9.1% in a year')])
whip(806.3 - .5, atm)
focus(810.4, groc, 1.0)
# --- page 13 · where the value goes
ny = Item(13, 0, -40, 1000, clip=dict(path='00-07a_new-york_pexels-2985410.mp4', start=1.0, ar=.5625, play=815.4, secs=8),
          labels=[(817.65, 'Borrowers'), (818.65, 'Governments'), (819.7, 'Whoever got out first')])
whip(815.45 - .5, ny)
# --- page 14 · the headlines
wsj = Item(14, -260, -240, 760, '05-03_wsj-pound-record-low-vs-dollar_26sep2022.png', tone='none', kind='clipping', crop=(0, 120, 820, 320), seed=7,
           pop=822.2, labels=[(822.5, 'WSJ · 26 Sep 2022')])
cnbc = Item(14, 220, 10, 820, '05-04_cnbc-egypt-pound-worst-performing-lost-half-2022_4apr2023.png', tone='none', kind='clipping', crop=(0, 30, 1130, 290),
            seed=8, pop=822.8, labels=[(823.1, 'CNBC · 4 Apr 2023')])
gh = Item(14, -120, 250, 820, '05-04_thecable-ghana-cedi-worlds-worst-performing_17oct2022.png', tone='none', kind='clipping', seed=9, pop=823.4,
          labels=[(823.7, 'TheCable · 17 Oct 2022')])
whip(821.3 - .5, 14)
for it, o in ((wsj, 824.9), (cnbc, 826.5), (gh, 828.0)):
    shot(N(o), it.wx, it.wy, .84 * 1920 / it.w, .7)
# --- page 15 · the promise
macro2 = Item(15, 0, 0, 1100, clip=dict(path='07-04_dollar-macro-in-god-we-trust_pexels-4145893.mp4', start=7.0, ar=.5625, play=829.6, secs=9),
              labels=[(834.4, 'It was always a promise')])
whip(829.75 - .5, macro2)
# --- page 16 · closing words
Text(16, 0, -170, 835.3, 'In a crisis, the real question', 'serif', 60)
Text(16, 0, -70, 837.25, 'isn’t whether the promise will be kept', 'serif', 52, strike=839.1)
Text(16, 0, 70, 839.5, 'It’s what the promise will be worth', 'tape', 50)
Text(16, 0, 160, 841.1, 'by the time it is.', 'tape', 50)
whip(835.0, 16)

TAGS = [(677.5, 680.3, 'SOURCE: US BUREAU OF LABOR STATISTICS (UNEMPLOYMENT 1932: 23.6%)'), (712.6, 715.5, 'SOURCE: FDIC'),
        (757.3, 763.1, 'SOURCE: FDIC'), (768.3, 777.0, 'SOURCE: DOW JONES INDUSTRIAL AVERAGE, HISTORICAL CLOSES'), (800.9, 802.8, 'SOURCE: FDIC'),
        (803.0, 806.3, 'SOURCE: JOINT STATEMENT BY TREASURY, FEDERAL RESERVE AND FDIC, 12 MARCH 2023'),
        (812.9, 815.45, 'SOURCE: US BUREAU OF LABOR STATISTICS, CPI, 12 MONTHS TO JUNE 2022')]
CREDS = [(680.4, 693.75, 'DOROTHEA LANGE, 1936 · LIBRARY OF CONGRESS'), (724.1, 730.6, 'PHOTO: MINH NGUYEN / CC BY-SA 4.0'),
         (734.4, 739.5, 'FILMED 1932 · UNIVERSAL NEWSREEL'), (748.4, 754.6, 'PHOTO: G. EDWARD JOHNSON / CC BY 4.0')]

def subtitle(f, lines, a):
    d = ImageDraw.Draw(f, 'RGBA'); fo = F('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 34)
    for i, s in enumerate(lines):
        y = 960 + i * 46
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)): d.text((W / 2 + ox, y + oy), s, font=fo, fill=(0, 0, 0, int(200 * a)), anchor='mm')
        d.text((W / 2, y), s, font=fo, fill=(255, 255, 255, int(255 * a)), anchor='mm')

def frame_at(t, st):
    if t < END - 4.6:
        f = board_frame(t)
        # hook words, kept minimal
        a = eout(ramp(t, N(777.9), N(778.3))) * (1 - ramp(t, N(781.75) - .1, N(781.75) + .2))
        if a > 0: subtitle(f, ['So what actually happens to your money', 'if the US economy collapses?'], a)
        a = eout(ramp(t, N(792.2), N(792.5))) * (1 - ramp(t, N(794.0), N(794.0) + .25))
        if a > 0: subtitle(f, ['Collapses don’t announce themselves.'], a)
        for a0, b0, s in TAGS:
            if N(a0) - .3 < t < N(b0) + .3: source_tag(f, s, r(t, N(a0), N(a0) + .35) * (1 - ramp(t, N(b0) - .3, N(b0))))
        for a0, b0, s in CREDS:
            if N(a0) - .3 < t < N(b0) + .3:
                mtxt(f, s, W - 40, 50, 18, (235, 228, 214), .85 * r(t, N(a0), N(a0) + .35) * (1 - ramp(t, N(b0) - .3, N(b0))), 'rm', MONOR)
        fa = r(t, FDR_T - .2, FDR_T + .2) * (1 - ramp(t, FDR_T + 5.5, FDR_T + 5.9))
        if fa > 0:
            subtitle(f, ['“We do not want and will not have', 'another epidemic of bank failures.”'], fa)
            source_tag(f, 'AUDIO: FRANKLIN D. ROOSEVELT, FIRESIDE CHAT, 12 MARCH 1933 · PUBLIC DOMAIN', fa)
        f = Image.fromarray((np.asarray(f, np.float32) * (1 - ramp(t, END - 5.2, END - 4.6))).astype(np.uint8))
    else:
        f = Image.new('RGB', (W, H), (10, 10, 10)); t0 = END - 4.6
        e = eout(ramp(t, t0 + .2, t0 + .7)); out = 1 - ramp(t, END - 1.0, END - .1)
        if e > 0:
            d = ImageDraw.Draw(f, 'RGBA'); R = 150 * (.7 + .3 * e); cx, cy = W / 2, 470
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD + (int(255 * e * out),))
            d.text((cx, cy + 6), 'LL', font=font('InterDisplay-Black.otf', int(150 * (.7 + .3 * e))), fill=INK + (int(255 * e * out),), anchor='mm')
            T3.yblock(f, 'THE LONG LENS', W / 2, 720, 64, eout(ramp(t, t0 + .5, t0 + .9)) * out)
            mtxt(f, 'GLOBAL ECONOMICS, SEEN THROUGH A LONGER LENS.', W / 2, 810, 26, WHITE, eout(ramp(t, t0 + .8, t0 + 1.2)) * out, 'mm', MONOR)
    if t < END - 4.6: f = Image.fromarray(np.clip(np.asarray(f, np.float32) * vignette(.35), 0, 255).astype(np.uint8))
    return grain(f, 5)

CAMK = [(t0, t0 + d, x, z) for (t0, d, x, y, z, k) in SHOTS]  # for the audio script (whoosh on every move)
WHIPS = [t0 for (t0, d, x, y, z, k) in SHOTS if k == 'whip']

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for s in sys.argv[sys.argv.index('--preview') + 1].split(','):
            t = float(s[1:]) if s.startswith('n') else N(float(s))
            frame_at(t, {}).save(f'{out}_{t:06.2f}.jpg', quality=85)
        sys.exit()
    a0, a1 = 0, int(END * FPS)
    if '--range' in sys.argv: a0, a1 = [int(float(v) * FPS) for v in sys.argv[sys.argv.index('--range') + 1].split(':')]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'grain', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a0, a1):
        p.stdin.write(frame_at(i / FPS, {}).tobytes())
        if i % 300 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()
