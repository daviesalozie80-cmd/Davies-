#!/usr/bin/env python3
"""Long Lens 'scrapbook archive' style sample. usage: scrap.py out.mp4 [--preview t1,t2,...]"""
import sys, os, math, subprocess, functools, random
OP = '/tmp/claude-0/s/015275511889/scratchpad/op'
sys.path.insert(0, OP)
from render import W, H, FPS, A, font, clamp, ease, eout, ramp, Video, vignette, yblock
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance

GOLD = (245, 183, 0); INK = (12, 11, 9); WHITE = (244, 240, 230)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
MONOR = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'
SERIF = '/tmp/claude-0/s/015275511889/scratchpad/thumb/PlayfairDisplay-SemiBoldItalic.ttf'
END = 44.5
KRAFT = np.array([122, 102, 78], np.float32); CHAR = np.array([27, 25, 22], np.float32)
BW, BH = 10400, 1080
ERA0, ERA1 = 6150, 7350          # paper colour blends kraft -> charcoal here
Y1933, Y2023 = 6450, 7640

@functools.lru_cache(None)
def F(p, s): return ImageFont.truetype(p, s)
def r(t, a, b): return eout(ramp(t, a, b))

# ---------------- the paper board ----------------
def make_board():
    rng = np.random.default_rng(7)
    hw, hh = BW // 2, BH // 2
    x = np.linspace(0, BW, hw)[None, :, None]
    m = np.clip((x - ERA0) / (ERA1 - ERA0), 0, 1); m = m * m * (3 - 2 * m)
    base = KRAFT * (1 - m) + CHAR * m
    low = Image.fromarray((rng.random((hh // 8, hw // 8)) * 255).astype(np.uint8)).resize((hw, hh), Image.BICUBIC).filter(ImageFilter.GaussianBlur(20))
    low = (np.asarray(low, np.float32)[..., None] / 255 - .5) * .16
    a = base * (1 + low) * np.ones((hh, hw, 1), np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC)
    # fibres + specks
    fib = Image.new('L', (BW, BH), 128); d = ImageDraw.Draw(fib)
    for _ in range(9000):
        x0, y0 = rng.random() * BW, rng.random() * BH; ang = rng.random() * math.pi; ln = 6 + rng.random() * 26
        v = int(128 + rng.choice([-1, 1]) * (10 + rng.random() * 22))
        d.line((x0, y0, x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln), fill=v, width=1)
    for _ in range(5000):
        x0, y0 = rng.random() * BW, rng.random() * BH; s = rng.random() * 1.8
        d.ellipse((x0, y0, x0 + s, y0 + s), fill=int(70 + rng.random() * 40))
    fine = rng.normal(0, 7, (BH, BW, 1)).astype(np.float32)
    a = np.asarray(img, np.float32) * (np.asarray(fib, np.float32)[..., None] / 128) ** .6 + fine
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # the 90-year timeline printed on the paper
    d = ImageDraw.Draw(img, 'RGBA')
    ly = 900
    d.line((Y1933 - 120, ly, Y2023 + 260, ly), fill=GOLD + (200,), width=4)
    for yr in range(1933, 2024, 10):
        xx = Y1933 + (yr - 1933) / 90 * (Y2023 - Y1933)
        d.ellipse((xx - 7, ly - 7, xx + 7, ly + 7), fill=GOLD + (255,))
        d.text((xx, ly + 34), str(yr), font=F(MONOR, 24), fill=(235, 225, 200, 170), anchor='mm')
    for yr, xx, col in ((1933, Y1933, (60, 48, 34, 120)), (2023, Y2023, (90, 84, 74, 110))):
        d.text((xx, 560), str(yr), font=F(SERIF, 300), fill=col, anchor='mm')
    return img

# ---------------- sprites ----------------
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
    """photo + soft shadow, rotated. returns RGBA with the photo centred."""
    w, h = im.size
    S = Image.new('RGBA', (w + PAD * 2, h + PAD * 2), (0, 0, 0, 0))
    sh = Image.new('L', S.size, 0); sh.paste(mask, (PAD + 10, PAD + 16))
    sh = sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * (.75 if dark_bg else .55)))
    S.paste(Image.new('RGBA', S.size, (0, 0, 0, 255)), (0, 0), sh)
    S.paste(im.convert('RGB'), (PAD, PAD), mask)
    return S.rotate(rot, Image.BICUBIC, expand=True)

class Card:
    def __init__(self, wx, wy, t0, rot, img=None, w=600, kind='photo', tone='sepia', crop=None, label=None,
                 clip=None, seed=1, hl=None):
        self.wx, self.wy, self.t0, self.rot, self.kind, self.label, self.clip, self.hl = wx, wy, t0, rot, kind, label, clip, hl
        self.dark = wx > ERA0 + 400
        if clip:
            self.w, self.h = w, int(w * clip['ar'])
            self.mask = rounded_mask(self.w, self.h, 16)
            self.reader = None
        else:
            im = Image.open(A + img); im = im.convert('RGB') if im.mode not in ('L', 'I;16', 'I') else im.convert('L').convert('RGB')
            if crop: im = im.crop(crop)
            if tone == 'sepia': im = sepia(im)
            elif tone == 'warm': im = ImageEnhance.Color(im).enhance(.85)
            im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
            self.w, self.h = im.size
            self.base = im
            self.mask = torn_mask(self.w, self.h, seed) if kind == 'clipping' else rounded_mask(self.w, self.h, 16)
            self.sprite = frame_sprite(im, self.mask, rot, self.dark)
    def video_frame(self, t):
        c = self.clip
        if self.reader is None:
            vf = (c.get('crop', '') + ',' if c.get('crop') else '') + f'fps={FPS},scale={self.w}:{self.h}:force_original_aspect_ratio=increase,crop={self.w}:{self.h}'
            n = int((END - self.t0 + 1) * FPS)
            self.reader = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(c['start']), '-i', A + c['path'], '-frames:v', str(n),
                                            '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            self.last = Image.new('RGB', (self.w, self.h)); self.fi = 0
        want = int((t - self.t0) * FPS)
        while self.fi <= want:
            b = self.reader.stdout.read(self.w * self.h * 3)
            if len(b) == self.w * self.h * 3: self.last = Image.frombytes('RGB', (self.w, self.h), b)
            self.fi += 1
        im = self.last
        return sepia(im) if c.get('tone') == 'sepia' else im
    def draw(self, canvas, x0, y0, t):
        a = r(t, self.t0, self.t0 + .55)
        if a <= 0: return
        if self.clip:
            spr = frame_sprite(self.video_frame(max(t, self.t0)), self.mask, self.rot, self.dark)
        elif self.hl:
            (hx0, hy0, hx1, hy1), ta, tb = self.hl
            p = ease(ramp(t, ta, tb))
            if p > 0:
                im = self.base.copy(); hlm = Image.new('RGB', im.size, (255, 255, 255))
                ImageDraw.Draw(hlm).rectangle((hx0, hy0, hx0 + (hx1 - hx0) * p, hy1), fill=(255, 206, 46))
                im = Image.fromarray((np.asarray(im).astype(np.uint16) * np.asarray(hlm) // 255).astype(np.uint8))
                spr = frame_sprite(im, self.mask, self.rot, self.dark)
            else: spr = self.sprite
        else: spr = self.sprite
        s = 1.07 - .07 * a
        if s != 1: spr = spr.resize((int(spr.width * s), int(spr.height * s)), Image.BILINEAR)
        if a < 1: spr.putalpha(spr.getchannel('A').point(lambda v: int(v * min(1, a * 1.6))))
        dx, dy = (1 - a) * 70, (1 - a) * 40
        cx, cy = self.wx - x0 + dx, self.wy - y0 + dy
        canvas.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))
        if self.label: tape(canvas, self.label, cx - self.w / 2 + 30, cy + self.h / 2 - 6, t - self.t0 - .45, self.rot)

def tape(canvas, s, x, y, tt, rot=0, size=30):
    """yellow tape strip with an italic serif label (black on yellow)"""
    p = eout(clamp(tt / .35, 0, 1))
    if p <= 0: return
    fo = F(SERIF, size); tw = int(fo.getlength(s)); th = int(size * 1.6)
    Tw, Th = tw + 44, th
    L = Image.new('RGBA', (Tw + 20, Th + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rng = random.Random(hash(s) & 0xffff)
    zz = lambda xx: [(xx + rng.uniform(-4, 4), 10 + i * Th / 6) for i in range(7)]
    left = zz(10); right = zz(10 + Tw)
    d.polygon(left + right[::-1], fill=GOLD + (236,))
    d.text((32, 10 + Th / 2 + 2), s, font=fo, fill=INK + (255,), anchor='lm')
    rv = Image.new('L', L.size, 0); ImageDraw.Draw(rv).rectangle((0, 0, int(L.width * p), L.height), fill=255)
    L.putalpha(Image.fromarray((np.asarray(L.getchannel('A'), np.uint16) * np.asarray(rv) // 255).astype(np.uint8)))
    L = L.rotate(rot * .6 + 1.2, Image.BICUBIC, expand=True)
    canvas.alpha_composite(L, (int(x), int(y - L.height / 2)))

# ---------------- the story on the board ----------------
CARDS = [
    Card(1860, 500, 8.9, -2.5, '06-01_crowd-outside-nyse-29oct1929_public-domain.jpg', 470, label='Wall Street, New York · 29 Oct 1929'),
    Card(2560, 640, 10.2, 1.8, '01-08_american-union-bank-run-1931_NARA_public-domain.jpg', 600, label='American Union Bank, New York · 1931'),
    Card(2960, 330, 11.4, 3.5, '06-03_breadline-nyc-1932_NARA-196506_public-domain.jpg', 470, label='Breadline, New York · 1932'),
    Card(3560, 470, 13.6, -1.2, w=780, clip=dict(path='06-02_newsreel-FDR-1932-DNC_universal-newsreel.webm', start=17.0, ar=.75,
                                                  crop='crop=960:720:160:0', tone='sepia'), label='Newsreel · Chicago · July 1932'),
    Card(4300, 720, 15.6, 4.0, '06-06_crowd-at-closed-bank-gates-nyc_NYWT-LOC-cph-3c30861.jpg', 520, kind='clipping', seed=3,
         label='Closed bank, New York · 1933'),
    Card(4990, 440, 18.6, -2.5, '06-07_FDR-at-desk-22mar1933_Underwood-NatPhotoCo-LOC-npcc-28331.jpg', 560, label='Washington · 22 March 1933'),
    Card(5600, 650, 20.0, 2.2, '06-09_FDR-fireside-chat-microphones-1937_Harris-Ewing-LOC-hec-47304_public-domain.jpg', 470,
         label='At the microphones · 1937'),
    Card(8290, 410, 28.6, -1.5, '00-09_svb-headquarters-13mar2023_MinhNguyen_CC-BY-SA-4.0.jpg', 600, tone='warm',
         label='Santa Clara, California · 13 March 2023'),
    Card(8760, 830, 30.0, 2.5, w=460, clip=dict(path='01-02_phone-banking-app-card_pexels-7821646.mp4', start=.5, ar=.5625),
         label='Today · banking by phone'),
    Card(8880, 350, 31.2, 1.5, '01-08x_fed-report-p18_40B-outflow-018.png', 620, kind='clipping', tone='none', crop=(200, 820, 1520, 1150),
         seed=5, label='Federal Reserve review · April 2023', hl=((44 * 620 / 1320, 24 * 620 / 1320, 1100 * 620 / 1320, 66 * 620 / 1320), 32.2, 33.4)),
]
CREDITS = {  # small credit, top-right, while the CC photo is on screen
    7: ('PHOTO: MINH NGUYEN / CC BY-SA 4.0', 28.6, 35.0),
}
CAM = [(4.6, 960, 1.0), (7.8, 960, 1.02), (9.3, 2370, 1.0), (12.6, 2400, 1.02), (14.0, 3820, 1.0), (17.6, 3850, 1.02),
       (19.0, 5270, 1.0), (26.0, 5300, 1.03), (29.2, 8320, 1.0), (34.2, 8340, 1.03), (35.4, 8340, 1.08), (END, 8340, 1.1)]
def cam(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    for (t0, x0, z0), (t1, x1, z1) in zip(CAM, CAM[1:]):
        if t0 <= t <= t1:
            p = ease((t - t0) / (t1 - t0)); return x0 + (x1 - x0) * p, z0 + (z1 - z0) * p
    return CAM[-1][1:]

BOARD = None
def board_frame(t):
    global BOARD
    if BOARD is None: BOARD = make_board().convert('RGBA')
    cx, z = cam(t)
    vw, vh = W / z, H / z
    x0 = clamp(cx - vw / 2, 0, BW - vw); y0 = (BH - vh) / 2
    ix0, iy0 = int(x0), int(y0)
    cv = BOARD.crop((ix0, iy0, ix0 + int(vw) + 2, iy0 + int(vh) + 2))
    # title card (chapter opener)
    ta = r(t, 5.3, 5.9)
    if ta > 0:
        d = ImageDraw.Draw(cv)
        d.text((960 - ix0, 380 - iy0), 'CHAPTER 6  ·  1929 – 1933', font=F(MONO, 26), fill=(240, 230, 205, int(255 * ta)), anchor='mm')
        tape(cv, 'The Last Time America Broke', 960 - ix0 - 330, 520 - iy0, t - 5.6, -1.5, 62)
    for c in CARDS:
        if c.wx + c.w > x0 - 200 and c.wx - c.w < x0 + vw + 200: c.draw(cv, ix0, iy0, t)
    f = cv.convert('RGB').resize((W, H), Image.BICUBIC, box=(x0 - ix0, y0 - iy0, x0 - ix0 + vw, y0 - iy0 + vh))
    # motion blur on camera moves
    dx = abs(cam(t + .5 / FPS)[0] - cam(t - .5 / FPS)[0]) * z
    if dx > 3:
        a = np.asarray(f, np.float32); k = int(min(10, dx / 4)) + 2; acc = np.zeros_like(a)
        pd = int(dx) + 2; ap = np.pad(a, ((0, 0), (pd, pd), (0, 0)), mode='edge')
        for i in range(k):
            sft = int((i / (k - 1) - .5) * dx); acc += ap[:, pd - sft:pd - sft + W]
        f = Image.fromarray((acc / k).astype(np.uint8))
    return f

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

HOOK = [('01-01_atm-card-tap_pexels-5700357.mp4', 1.0, 0.0, 1.45), ('01-02_phone-banking-app-card_pexels-7821646.mp4', 2.0, 1.45, 2.9),
        ('01-07b_blank-phone-screen-dark_pexels-6611954.mp4', 3.0, 2.9, 5.0)]
def hook_frame(t, st):
    for i, (p, s, a, b) in enumerate(HOOK):
        if a <= t < b or (i == 2 and t >= a):
            k = 'h%d' % i
            if k not in st: st[k] = Video(A + p, s, int((b - a + .2) * FPS))
            f = cine(st[k].next(), .25)
            if t - a < .07 and i > 0: f = Image.blend(f, Image.new('RGB', (W, H), (255, 248, 230)), .6)
            break
    yblock(f, 'WHERE IS YOUR MONEY', W / 2, 820, 58, r(t, .25, .5) * (1 - ramp(t, 2.6, 2.8)))
    yblock(f, 'RIGHT NOW?', W / 2, 820, 72, r(t, 2.95, 3.2))
    mtxt(f, 'BANK RUNS HAVE HAPPENED BEFORE.', W / 2, 920, 30, WHITE, r(t, 3.5, 3.8), 'mm', MONO)
    return f

def frame_at(t, st):
    if t < 4.4: f = hook_frame(t, st)
    elif t < 5.0:  # the paper board slides in over the hook
        e = ease(ramp(t, 4.4, 5.0)); hf = hook_frame(min(t, 4.99), st); bf = board_frame(t)
        f = Image.new('RGB', (W, H)); f.paste(hf, (int(-e * W * .35), 0)); f.paste(bf, (int(W * (1 - e)), 0))
        a = np.pad(np.asarray(f, np.float32), ((0, 0), (42, 42), (0, 0)), mode='edge'); acc = sum(a[:, 42 - int(s):42 - int(s) + W] for s in np.linspace(-40, 40, 7)) / 7
        f = Image.fromarray(acc.astype(np.uint8))
    elif t < 39.6:
        f = board_frame(t)
        if 20.6 <= t < 26.4: source_tag(f, 'VOICE: FRANKLIN D. ROOSEVELT  ·  FIRESIDE CHAT  ·  12 MARCH 1933', r(t, 20.6, 21.0) * (1 - ramp(t, 26.0, 26.4)))
        for i, (s, a, b) in CREDITS.items():
            op = r(t, a, a + .4) * (1 - ramp(t, b - .4, b))
            mtxt(f, s, W - 40, 50, 18, (230, 225, 215), op * .9, 'rm', MONOR)
        # closing statement
        o = r(t, 35.6, 36.1)
        if o > 0:
            f = Image.fromarray((np.asarray(f, np.float32) * (1 - .72 * o)).astype(np.uint8))
            yblock(f, '90 YEARS APART.', W / 2, 470, 78, o)
            mtxt(f, 'Same panic. New speed.', W / 2, 600, 54, WHITE, r(t, 36.6, 37.1), 'mm', SERIF)
        f = Image.fromarray((np.asarray(f, np.float32) * (1 - ramp(t, 39.0, 39.6))).astype(np.uint8))
    else:
        f = Image.new('RGB', (W, H), (10, 10, 10))
        e = eout(ramp(t, 39.8, 40.3)); out = 1 - ramp(t, 43.4, END - .1)
        if e > 0:
            d = ImageDraw.Draw(f, 'RGBA'); R = 150 * (.7 + .3 * e); cx, cy = W / 2, 470
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD + (int(255 * e * out),))
            d.text((cx, cy + 6), 'LL', font=font('InterDisplay-Black.otf', int(150 * (.7 + .3 * e))), fill=INK + (int(255 * e * out),), anchor='mm')
            yblock(f, 'THE LONG LENS', W / 2, 720, 64, eout(ramp(t, 40.1, 40.5)) * out)
            mtxt(f, 'GLOBAL ECONOMICS, SEEN THROUGH A LONGER LENS.', W / 2, 810, 26, WHITE, eout(ramp(t, 40.4, 40.8)) * out, 'mm', MONOR)
    if 5.0 <= t < 39.6:   # light vignette on the paper
        f = Image.fromarray(np.clip(np.asarray(f, np.float32) * vignette(.45), 0, 255).astype(np.uint8))
    return grain(f, 6)

if __name__ == '__main__':
    out = sys.argv[1]
    if '--preview' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]:
            frame_at(t, {}).save(f'{out}_{t:05.2f}.jpg', quality=85)
        sys.exit()
    n = int(END * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'grain', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    st = {}
    for i in range(n):
        p.stdin.write(frame_at(i / FPS, st).tobytes())
        if i % 150 == 0: print(f'{i / FPS:.0f}s', flush=True)
    p.stdin.close(); p.wait()
