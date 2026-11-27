"""House style: palette, fonts, easing, text helpers and the cinematic grade.

Every visual decision from the reference-video breakdown lives here, so the
whole channel keeps one look:
  * muted, desaturated colour, lifted blacks, soft highlights
  * vignette + light film grain on every frame
  * one bright accent (route yellow / amber) to lead the eye
  * minimal text that blurs in and out
"""
import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
FONTS = os.path.join(ASSETS, "fonts")

FPS = 30
BASE_W, BASE_H = 1920, 1080

# ---------------------------------------------------------------- palette
INK = (30, 28, 25)
OFFWHITE = (236, 230, 216)
PAPER = (224, 214, 188)
OCEAN = (128, 150, 146)
OCEAN_DEEP = (112, 134, 131)
LAND = (186, 196, 148)
LAND_FOCUS = (214, 197, 150)
BORDER = (112, 98, 76)
COAST = (78, 70, 56)
ROUTE = (236, 186, 44)
ROUTE_EDGE = (92, 66, 18)
HEX_FILL = (36, 35, 32)
HEX_EDGE = (232, 223, 198)
AMBER = (236, 172, 58)
DANGER = (196, 64, 50)
POSITIVE = (104, 160, 98)
DARK_BG = (17, 17, 19)
WOOD = (52, 36, 26)

HIGHLIGHT = {
    "red": (183, 86, 64),
    "danger": (183, 86, 64),
    "sand": LAND_FOCUS,
    "amber": (222, 170, 84),
    "green": (136, 168, 112),
    "blue": (112, 140, 176),
    "grey": (160, 158, 148),
}
PINS = {
    "yellow": (226, 196, 40),
    "red": (206, 46, 44),
    "green": (78, 168, 70),
    "blue": (44, 84, 196),
    "cyan": (40, 172, 192),
    "white": (235, 235, 235),
}
PIN_ORDER = ["yellow", "red", "green", "blue", "cyan"]
TONES = {"danger": DANGER, "neutral": AMBER, "positive": POSITIVE, "amber": AMBER}

# ---------------------------------------------------------------- fonts
FONT_FILES = {
    "sans": ("Montserrat[wght].ttf", True),
    "condensed": ("Oswald[wght].ttf", True),
    "serif": ("PlayfairDisplay[wght].ttf", True),
    "hand": ("Caveat[wght].ttf", True),
    "type": ("SpecialElite-Regular.ttf", False),
}


@lru_cache(maxsize=256)
def font(kind="sans", size=40, weight=600):
    fname, variable = FONT_FILES[kind]
    f = ImageFont.truetype(os.path.join(FONTS, fname), max(6, int(size)))
    if variable:
        axes = f.get_variation_axes()
        lo, hi = axes[0]["minimum"], axes[0]["maximum"]
        f.set_variation_by_axes([max(lo, min(hi, weight))])
    return f


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def mix_rgb(c1, c2, t):
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- text
def text_size(txt, f, spacing=0):
    box = f.getbbox(txt)
    w = box[2] - box[0] + spacing * max(0, len(txt) - 1)
    return w, box[3] - box[1], box


def draw_spaced(draw, xy, txt, f, fill, spacing=0):
    """Draw text with letter-spacing (used for small uppercase labels)."""
    if spacing == 0:
        draw.text(xy, txt, font=f, fill=fill)
        return
    x, y = xy
    for ch in txt:
        draw.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + spacing


def wrap(txt, f, max_w):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_layer(size, items):
    """items: list of (xy, text, font, fill, spacing). Returns RGBA layer."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for xy, txt, f, fill, spacing in items:
        draw_spaced(d, xy, txt, f, fill, spacing)
    return layer


def blur_reveal(layer, p, max_blur=14):
    """Blur-in / blur-out (p: 0 hidden -> 1 fully sharp)."""
    p = clamp(p)
    if p >= 0.999:
        return layer
    out = layer
    r = max_blur * (1 - p)
    if r > 0.4:
        out = layer.filter(ImageFilter.GaussianBlur(r))
    a = out.getchannel("A").point(lambda v: int(v * p))
    out = out.copy()
    out.putalpha(a)
    return out


def reveal_curve(t, dur, fade_in=0.45, fade_out=0.35, delay=0.0):
    """0..1 visibility for an element that blurs in after `delay` and out at the end."""
    if t < delay:
        return 0.0
    a = ease_out((t - delay) / fade_in) if fade_in > 0 else 1.0
    b = ease_out((dur - t) / fade_out) if fade_out > 0 else 1.0
    return clamp(min(a, b))


# ---------------------------------------------------------------- textures
def noise(h, w, seed, scale=1.0):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((max(2, int(h / scale)), max(2, int(w / scale)))).astype(np.float32)
    img = Image.fromarray(np.uint8(np.clip(n * 40 + 128, 0, 255)))
    if scale != 1:
        img = img.resize((w, h), Image.BICUBIC)
    return np.asarray(img).astype(np.float32) / 255.0 - 0.5


def paper_texture(w, h, base, seed=1, strength=1.0):
    arr = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    n = noise(h, w, seed, 6) * 26 + noise(h, w, seed + 1, 1.5) * 10 + noise(h, w, seed + 2, 40) * 30
    arr += n[..., None] * strength
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)))


def wood_texture(w, h, seed=3):
    """Dark desk wood: long horizontal grain streaks with plank seams."""
    rng = np.random.default_rng(seed)
    streak = rng.standard_normal((max(2, h // 3), max(2, w // 160))).astype(np.float32)
    streak = np.asarray(Image.fromarray(np.uint8(np.clip(streak * 40 + 128, 0, 255))).resize((w, h), Image.BICUBIC),
                        np.float32) / 255.0 - 0.5
    fine = rng.standard_normal((max(2, h // 1), max(2, w // 30))).astype(np.float32)
    fine = np.asarray(Image.fromarray(np.uint8(np.clip(fine * 40 + 128, 0, 255))).resize((w, h), Image.BICUBIC),
                      np.float32) / 255.0 - 0.5
    y = np.arange(h, dtype=np.float32)[:, None]
    plank_h = h / 5.5
    seam = np.exp(-((y % plank_h) / (2.0 + 0 * y)) ** 2) * 0.35
    lum = 0.82 + streak * 0.5 + fine * 0.18 - seam + noise(h, w, seed + 5, 90) * 0.25
    arr = np.array(WOOD, np.float32)[None, None, :] * lum[..., None]
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)))


def spotlight(w, h, cx=0.5, cy=0.42, radius=0.65, floor=0.18):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - cx) * (w / h)) ** 2 + (yy / h - cy) ** 2) / radius
    return np.clip(1 - d ** 1.6, floor, 1.0)


# ---------------------------------------------------------------- grade
class Grader:
    """Applies the channel look to every frame (fast: all C-level PIL ops).

    muted saturation -> cool shadows / soft highlights (LUT) -> vignette -> grain
    archive=True gives the black-and-white archive look with heavier grain.
    """

    def __init__(self, w, h, seed=7):
        from PIL import ImageEnhance  # noqa: F401
        self.w, self.h = w, h
        x = np.arange(256, dtype=np.float32) / 255.0
        lift, gain = 0.055, 0.93          # raised blacks, soft highlights
        curve = x + 0.06 * np.sin(np.pi * x) * (x - 0.5) * 2   # gentle S-curve
        base = lift + (gain - lift) * np.clip(curve, 0, 1)
        r = np.clip(base * 0.985, 0, 1)
        g = base
        b = np.clip(base * 0.97 + 4 / 255.0, 0, 1)
        self.lut = [int(v * 255) for v in np.concatenate([r, g, b])]
        bw = np.clip(((x - 0.5) * 1.18 + 0.5), 0, 1)
        bw = lift + (gain - lift) * bw
        self.lut_bw = [int(v * 255) for v in np.concatenate([bw, bw, bw])]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx / w - 0.5) * 1.15) ** 2 + ((yy / h - 0.5)) ** 2)
        vig = 1 - 0.42 * np.clip((d - 0.32) / 0.5, 0, 1) ** 1.5
        v8 = np.uint8(np.clip(vig * 255, 0, 255))
        self.vig = Image.fromarray(np.dstack([v8, v8, v8]))
        rng = np.random.default_rng(seed)
        self.grain = []
        for _ in range(6):
            n = rng.normal(0, 1, (h, w)).astype(np.float32)
            pos = np.uint8(np.clip(n * 3.2, 0, 255))
            neg = np.uint8(np.clip(-n * 3.2, 0, 255))
            self.grain.append((Image.fromarray(np.dstack([pos] * 3)), Image.fromarray(np.dstack([neg] * 3))))

    def apply(self, img, idx, archive=False, sat=0.80):
        from PIL import ImageChops, ImageEnhance
        img = img.convert("RGB")
        if archive:
            img = img.convert("L").convert("RGB")
            lut = self.lut_bw
        else:
            img = ImageEnhance.Color(img).enhance(sat)
            lut = self.lut
        img = ImageChops.multiply(img, self.vig)
        pos, neg = self.grain[idx % len(self.grain)]
        img = ImageChops.subtract(ImageChops.add(img, pos), neg)
        if archive:
            pos2, neg2 = self.grain[(idx + 3) % len(self.grain)]
            img = ImageChops.subtract(ImageChops.add(img, pos2), neg2)
        return img.point(lut)


# ---------------------------------------------------------------- shapes
def hexagon(cx, cy, r, rot=30):
    return [(cx + r * math.cos(math.radians(rot + 60 * i)), cy + r * math.sin(math.radians(rot + 60 * i)))
            for i in range(6)]


def soft_shadow(size, box, radius=18, opacity=150, offset=(10, 14)):
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box
    d.rectangle((x0 + offset[0], y0 + offset[1], x1 + offset[0], y1 + offset[1]), fill=(0, 0, 0, opacity))
    return sh.filter(ImageFilter.GaussianBlur(radius))


def cover(img, w, h):
    """Resize/crop an image to fill w×h."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + 0.5), int(ih * s + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return img.crop((x, y, x + w, y + h))


def camera_crop(src, out_w, out_h, cx, cy, zoom, resample=Image.BILINEAR):
    """Crop a moving 'camera window' out of a large source image.
    cx, cy are 0..1 centre; zoom 1 = whole source width."""
    sw, sh = src.size
    vw = sw / zoom
    vh = vw * out_h / out_w
    if vh > sh:
        vh = sh
        vw = vh * out_w / out_h
    x0 = clamp(cx * sw - vw / 2, 0, sw - vw)
    y0 = clamp(cy * sh - vh / 2, 0, sh - vh)
    return src.resize((out_w, out_h), resample, box=(x0, y0, x0 + vw, y0 + vh)), (x0, y0, vw / out_w)
