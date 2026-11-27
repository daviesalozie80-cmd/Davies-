"""Graphic scenes: number, chapter, key-text, quote, versus, document, title, end.

All follow the reference rules: a slow push-in so nothing is ever still,
text that blurs in and out, one accent colour, dark moody backgrounds with
a single soft light.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .style import (AMBER, DARK_BG, OFFWHITE, TONES, blur_reveal, clamp, ease_io, ease_out, font,
                    lerp, noise, paper_texture, reveal_curve, smooth, spotlight, text_layer, wood_texture,
                    wrap)

MUTED = (150, 146, 136)


def dark_background(w, h, seed=1, warm=False, cx=0.5, cy=0.42):
    base = np.ones((h, w, 3), np.float32) * np.array(DARK_BG, np.float32)
    light = spotlight(w, h, cx, cy, 0.85, 0.0)[..., None]
    tint = np.array((58, 48, 40) if warm else (44, 46, 52), np.float32)
    arr = base + light * tint + (noise(h, w, seed, 3) * 7 + noise(h, w, seed + 1, 90) * 14)[..., None]
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)))


class Card:
    """Base: static background with a slow push-in; subclasses draw on top."""
    archive = False
    push = 0.06

    def __init__(self, spec, dur, W, H, media_dir="."):
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        self.s = W / 1920.0
        self.sfx = []
        self.bg = self.background()
        self.setup()

    def background(self):
        m = 1 + self.push + 0.02
        return dark_background(int(self.W * m), int(self.H * m), seed=hash(str(self.spec)) % 1000)

    def setup(self):
        pass

    def camera(self, t):
        p = ease_io(t / max(self.dur, 0.1)) * 0.6 + 0.4 * (t / max(self.dur, 0.1))
        bw, bh = self.bg.size
        vw = bw / (1 + self.push * clamp(p, 0, 1.3))
        vh = min(bh, vw * self.H / self.W)
        x0, y0 = max(0.0, (bw - vw) / 2), max(0.0, (bh - vh) / 2)
        return self.bg.resize((self.W, self.H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))

    def frame(self, t):
        img = self.camera(t).convert("RGBA")
        self.draw(img, t)
        return img.convert("RGB")

    def draw(self, img, t):
        pass

    def put(self, img, layer, p):
        if p > 0:
            img.alpha_composite(blur_reveal(layer, p))


# ------------------------------------------------------------------ number
NUM_RE = re.compile(r"(-?\d[\d,]*\.?\d*)")


class NumberScene(Card):
    """Big statistic that counts up, with a label underneath."""

    def setup(self):
        sp, s = self.spec, self.s
        self.value = str(sp.get("value", "0"))
        m = NUM_RE.search(self.value)
        self.prefix, self.suffix, self.target, self.decimals = self.value, "", None, 0
        if m:
            raw = m.group(1)
            self.prefix, self.suffix = self.value[:m.start()], self.value[m.end():]
            self.target = float(raw.replace(",", ""))
            self.decimals = len(raw.split(".")[1]) if "." in raw else 0
            self.commas = "," in raw or self.target >= 10000
        self.tone = TONES.get(sp.get("tone", "neutral"), AMBER)
        self.fbig = font("sans", 250 * s, 800)
        self.fsuf = font("sans", 250 * s * 0.62, 800)
        self.flab = font("sans", 50 * s, 600)
        self.fsub = font("sans", 30 * s, 500)
        self.sfx = [(0.0, "whoosh"), (1.15, "hit")]
        lab = sp.get("label", "")
        sub = sp.get("sub", "")
        self.lab_lines = wrap(lab, self.flab, 1300 * s)
        self.sub_lines = wrap(sub, self.fsub, 1200 * s)

    def fmt(self, v):
        if self.decimals:
            txt = f"{v:,.{self.decimals}f}" if self.commas else f"{v:.{self.decimals}f}"
        else:
            txt = f"{int(round(v)):,}" if self.commas else str(int(round(v)))
        return txt

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.35, 0.3)
        p = ease_out(t / 1.15)
        num = self.prefix + (self.fmt(self.target * p) if self.target is not None else "")
        if self.target is None:
            num = self.value
        main_w = self.fbig.getlength(num)
        suf_w = self.fsuf.getlength(self.suffix) if self.suffix else 0
        total = main_w + suf_w + (10 * s if self.suffix else 0)
        x = W / 2 - total / 2
        cap = self.fbig.size * 0.72
        below = (len(self.lab_lines) * 64 + len(self.sub_lines) * 42 + (90 if self.lab_lines else 40)) * s
        y = H / 2 + cap / 2 - below / 2
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.text((x, y), num, font=self.fbig, fill=OFFWHITE, anchor="ls")
        if self.suffix:
            d.text((x + main_w + 10 * s, y), self.suffix, font=self.fsuf, fill=self.tone, anchor="ls")
        # rule that grows
        rp = ease_io((t - 0.3) / 0.8)
        rw = 520 * s * rp
        d.rectangle((W / 2 - rw / 2, y + 46 * s, W / 2 + rw / 2, y + 50 * s), fill=self.tone)
        self.put(img, layer, vis)
        lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(lay2)
        yy = y + 120 * s
        for line in self.lab_lines:
            d2.text((W / 2, yy), line, font=self.flab, fill=OFFWHITE, anchor="ms")
            yy += 64 * s
        yy += 8 * s
        for line in self.sub_lines:
            d2.text((W / 2, yy), line, font=self.fsub, fill=MUTED, anchor="ms")
            yy += 42 * s
        self.put(img, lay2, reveal_curve(t, self.dur, 0.5, 0.3, delay=0.45))


# ------------------------------------------------------------------ chapter
class ChapterScene(Card):
    def setup(self):
        s = self.s
        self.sfx = [(0.0, "boom"), (0.05, "whoosh")]
        n = self.spec.get("number")
        self.kicker = f"CHAPTER {n}" if n is not None else self.spec.get("kicker", "").upper()
        self.fk = font("sans", 30 * s, 700)
        self.ft = font("serif", 104 * s, 800)
        self.lines = wrap(self.spec.get("title", ""), self.ft, 1500 * s)

    def background(self):
        m = 1 + self.push + 0.02
        return dark_background(int(self.W * m), int(self.H * m), seed=3, warm=True, cy=0.5)

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.6, 0.4)
        n = len(self.lines)
        top = H / 2 - (n * 118 * s) / 2 + 40 * s
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        sp = 9 * s
        kw = sum(self.fk.getlength(c) + sp for c in self.kicker) - sp
        x = W / 2 - kw / 2
        for c in self.kicker:
            d.text((x, top - 70 * s), c, font=self.fk, fill=AMBER, anchor="ls")
            x += self.fk.getlength(c) + sp
        for i, line in enumerate(self.lines):
            d.text((W / 2, top + 30 * s + i * 118 * s), line, font=self.ft, fill=OFFWHITE, anchor="ms")
        rp = ease_io((t - 0.4) / 1.0)
        rw = 340 * s * rp
        yb = top + 30 * s + (n - 1) * 118 * s + 60 * s
        d.rectangle((W / 2 - rw / 2, yb, W / 2 + rw / 2, yb + 3 * s), fill=AMBER)
        self.put(img, L, vis)


# ------------------------------------------------------------------ key text
class TextScene(Card):
    """A key sentence; words appear one by one, highlighted words in accent."""

    def setup(self):
        s = self.s
        self.f = font("sans", self.spec.get("size", 76) * s, 700)
        self.words = self.spec.get("text", "").split()
        hl = [h.lower().strip(".,!?") for h in self.spec.get("highlight", [])]
        self.hl = hl
        self.tone = TONES.get(self.spec.get("tone", "neutral"), AMBER)
        maxw = 1450 * s
        lines, cur = [], []
        for w in self.words:
            trial = " ".join(cur + [w])
            if self.f.getlength(trial) > maxw and cur:
                lines.append(cur)
                cur = [w]
            else:
                cur.append(w)
        if cur:
            lines.append(cur)
        self.lines = lines
        self.sfx = [(0.0, "whoosh")]

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        lh = self.f.size * 1.22
        top = H / 2 - len(self.lines) * lh / 2 + lh * 0.75
        k = 0
        out = reveal_curve(t, self.dur, 0.01, 0.35)
        for li, line in enumerate(self.lines):
            lw = self.f.getlength(" ".join(line))
            x = W / 2 - lw / 2
            for w in line:
                p = min(out, ease_out((t - 0.08 * k) / 0.35))
                k += 1
                ww = self.f.getlength(w + " ")
                if p > 0:
                    col = self.tone if w.lower().strip(".,!?\"'") in self.hl else OFFWHITE
                    L = Image.new("RGBA", (int(ww + 60 * s), int(lh * 1.5)), (0, 0, 0, 0))
                    ImageDraw.Draw(L).text((30 * s, lh), w, font=self.f, fill=col, anchor="ls")
                    L = blur_reveal(L, p, 10)
                    img.alpha_composite(L, (int(x - 30 * s), int(top + li * lh - lh + (1 - p) * 14 * s)))
                x += ww


# ------------------------------------------------------------------ quote
class QuoteScene(Card):
    def setup(self):
        s = self.s
        self.fq = font("serif", 62 * s, 600)
        self.fa = font("sans", 28 * s, 700)
        self.fm = font("serif", 300 * s, 800)
        self.lines = wrap(self.spec.get("text", ""), self.fq, 1350 * s)
        self.sfx = [(0.0, "whoosh")]

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.6, 0.35)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        lh = 84 * s
        top = H / 2 - len(self.lines) * lh / 2 + 30 * s
        d.text((W / 2, top - 40 * s), "“", font=self.fm, fill=AMBER + (200,), anchor="ms")
        for i, line in enumerate(self.lines):
            d.text((W / 2, top + 60 * s + i * lh), line, font=self.fq, fill=OFFWHITE, anchor="ms")
        author = self.spec.get("author", "")
        if author:
            a = "—  " + author.upper()
            sp = 4 * s
            aw = sum(self.fa.getlength(c) + sp for c in a) - sp
            x = W / 2 - aw / 2
            y = top + 60 * s + len(self.lines) * lh + 40 * s
            for c in a:
                d.text((x, y), c, font=self.fa, fill=AMBER, anchor="ls")
                x += self.fa.getlength(c) + sp
        self.put(img, L, vis)


# ------------------------------------------------------------------ versus
class VersusScene(Card):
    """Then vs now / A vs B comparison with counting numbers."""

    def setup(self):
        s = self.s
        self.fv = font("sans", 150 * s, 800)
        self.fl = font("sans", 40 * s, 600)
        self.ft = font("sans", 34 * s, 700)
        self.sfx = [(0.0, "whoosh"), (0.9, "hit")]
        self.left = self.spec.get("left", {})
        self.right = self.spec.get("right", {})
        self.tone = TONES.get(self.spec.get("tone", "danger"), AMBER)

    def _count(self, value, p):
        value = str(value)
        m = NUM_RE.search(value)
        if not m:
            return value
        raw = m.group(1)
        tgt = float(raw.replace(",", ""))
        dec = len(raw.split(".")[1]) if "." in raw else 0
        v = tgt * p
        txt = f"{v:,.{dec}f}" if ("," in raw) else f"{v:.{dec}f}"
        return value[:m.start()] + txt + value[m.end():]

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.5, 0.35)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        title = self.spec.get("title", "")
        if title:
            d.text((W / 2, H * 0.2), title.upper(), font=self.ft, fill=MUTED, anchor="ms")
        for side, data, col, delay in ((-1, self.left, OFFWHITE, 0.0), (1, self.right, self.tone, 0.45)):
            p = ease_out((t - delay) / 1.0)
            cx = W / 2 + side * W * 0.22
            d.text((cx, H * 0.55), self._count(data.get("value", ""), p), font=self.fv, fill=col, anchor="ms")
            d.text((cx, H * 0.55 + 80 * s), data.get("label", ""), font=self.fl, fill=MUTED, anchor="ms")
        lp = ease_io(t / 0.8)
        d.rectangle((W / 2 - 1.5 * s, H * 0.5 - 170 * s * lp, W / 2 + 1.5 * s, H * 0.5 + 170 * s * lp), fill=(90, 88, 84))
        self.put(img, L, vis)


# ------------------------------------------------------------------ document on the desk
class DocumentScene(Card):
    """The 'letter on the table' shot: a newspaper / report / letter lit by one
    lamp on a dark wooden desk, floating in with a soft shadow, slow orbit."""
    push = 0.0

    def background(self):
        w, h = self.W, self.H
        wood = np.asarray(wood_texture(w, h, seed=4), np.float32)
        light = spotlight(w, h, 0.5, 0.45, 0.75, 0.12)[..., None]
        return Image.fromarray(np.uint8(np.clip(wood * light * 1.15, 0, 255)))

    def setup(self):
        s = self.s
        sp = self.spec
        style = sp.get("style", "newspaper")
        pw, ph = int(980 * s), int(1240 * s)
        paper = paper_texture(pw, ph, (232, 224, 204) if style != "letter" else (236, 226, 200), seed=8, strength=0.8)
        d = ImageDraw.Draw(paper)
        m = 70 * s
        y = m
        kicker = sp.get("kicker", "")
        if style == "newspaper":
            mast = sp.get("masthead", "THE WORLD ECONOMIC REVIEW")
            msize = 64 * s
            while font("serif", msize, 900).getlength(mast) > pw - 2 * m and msize > 20:
                msize *= 0.94
            fmast = font("serif", msize, 900)
            d.text((pw / 2, y + 60 * s), mast, font=fmast, fill=(28, 26, 24), anchor="ms")
            y += 86 * s
            d.rectangle((m, y, pw - m, y + 3 * s), fill=(40, 38, 34))
            fk = font("sans", 20 * s, 600)
            d.text((m, y + 32 * s), kicker.upper(), font=fk, fill=(70, 66, 60), anchor="ls")
            y += 46 * s
            d.rectangle((m, y, pw - m, y + 1.5 * s), fill=(40, 38, 34))
            y += 40 * s
        elif style == "report":
            fk = font("sans", 22 * s, 700)
            d.text((m, y + 20 * s), (kicker or "REPORT").upper(), font=fk, fill=(150, 60, 46), anchor="ls")
            y += 50 * s
        else:
            fk = font("type", 26 * s)
            d.text((m, y + 20 * s), kicker, font=fk, fill=(60, 54, 46), anchor="ls")
            y += 60 * s
        fh = font("serif", 70 * s, 800) if style != "letter" else font("type", 44 * s)
        lines = wrap(sp.get("headline", ""), fh, pw - 2 * m)
        self.hl_boxes = []
        hl_word = (sp.get("highlight") or "").lower()
        for line in lines:
            y += fh.size * 1.12
            d.text((m, y), line, font=fh, fill=(24, 22, 20), anchor="ls")
            if hl_word and hl_word in line.lower():
                i = line.lower().index(hl_word)
                x0 = m + fh.getlength(line[:i])
                x1 = x0 + fh.getlength(line[i:i + len(hl_word)])
                self.hl_boxes.append((x0 - 6 * s, y - fh.size * 0.78, x1 + 6 * s, y + fh.size * 0.12))
        y += 40 * s
        sub = sp.get("sub", "")
        if sub:
            fs = font("serif", 30 * s, 500)
            for line in wrap(sub, fs, pw - 2 * m):
                y += 40 * s
                d.text((m, y), line, font=fs, fill=(70, 64, 58), anchor="ls")
            y += 30 * s
        # body copy as grey lines (implied text), two columns for newspapers
        rng = np.random.default_rng(5)
        cols = 2 if style == "newspaper" else 1
        gap = 40 * s
        cw = (pw - 2 * m - gap * (cols - 1)) / cols
        for c in range(cols):
            yy = y + 20 * s
            x0 = m + c * (cw + gap)
            while yy < ph - m:
                frac = 1.0 if rng.random() > 0.15 else rng.uniform(0.3, 0.8)
                d.rectangle((x0, yy, x0 + cw * frac, yy + 7 * s), fill=(150, 144, 132))
                yy += 22 * s
        self.paper = paper.filter(ImageFilter.GaussianBlur(0.4 * s))
        self.stamp = sp.get("stamp")
        self.sfx = [(0.0, "paper")]
        self.pw, self.ph = pw, ph

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        p_in = ease_out(t / 0.9)
        prog = t / max(self.dur, 0.1)
        paper = self.paper.copy().convert("RGBA")
        d = ImageDraw.Draw(paper, "RGBA")
        hp = ease_io((t - 0.9) / 0.7)
        for x0, y0, x1, y1 in self.hl_boxes:
            d.rectangle((x0, y0, x0 + (x1 - x0) * hp, y1), fill=(240, 200, 40, 110))
        if self.stamp:
            sp_ = ease_out((t - 1.2) / 0.25)
            if sp_ > 0:
                fst = font("condensed", 64 * s, 700)
                tw = fst.getlength(self.stamp.upper())
                st = Image.new("RGBA", (int(tw + 60 * s), int(110 * s)), (0, 0, 0, 0))
                sd = ImageDraw.Draw(st)
                sd.rectangle((4 * s, 4 * s, st.width - 4 * s, st.height - 4 * s), outline=(176, 40, 36, 220), width=int(6 * s))
                sd.text((st.width / 2, st.height / 2), self.stamp.upper(), font=fst, fill=(176, 40, 36, 220), anchor="mm")
                st = st.rotate(14, expand=True, resample=Image.BICUBIC)
                sc = 1.4 - 0.4 * sp_
                st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR)
                st.putalpha(st.getchannel("A").point(lambda v: int(v * sp_)))
                paper.alpha_composite(st, (int(self.pw * 0.55 - st.width / 2), int(self.ph * 0.18 - st.height / 2)))
        angle = lerp(-7, -3, ease_io(prog)) + (1 - p_in) * -4
        scale = (0.70 + 0.09 * ease_io(prog)) * (0.94 + 0.06 * p_in)
        pw, ph = int(self.pw * scale), int(self.ph * scale)
        sheet = paper.resize((pw, ph), Image.BILINEAR).rotate(angle, expand=True, resample=Image.BICUBIC)
        cx = W / 2 + lerp(-20, 20, prog) * s
        cy = H / 2 + 110 * s + (1 - p_in) * 160 * s
        lift = 18 * s + (1 - p_in) * 40 * s
        sh = Image.new("RGBA", (sheet.width + int(160 * s), sheet.height + int(160 * s)), (0, 0, 0, 0))
        shadow = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
        shadow.putalpha(sheet.getchannel("A").point(lambda v: int(v * 0.62)))
        sh.alpha_composite(shadow, (int(80 * s + lift), int(80 * s + lift * 1.3)))
        sh = sh.filter(ImageFilter.GaussianBlur(22 * s))
        img.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))
        if p_in < 1:
            sheet.putalpha(sheet.getchannel("A").point(lambda v: int(v * clamp(p_in * 1.6))))
        img.alpha_composite(sheet, (int(cx - sheet.width / 2), int(cy - sheet.height / 2)))


# ------------------------------------------------------------------ title drop
class TitleScene(Card):
    def setup(self):
        s = self.s
        self.ft = font("serif", 112 * s, 800)
        self.fs = font("sans", 34 * s, 600)
        self.lines = wrap(self.spec.get("title", ""), self.ft, 1600 * s)
        self.sfx = [(0.0, "boom")]

    def background(self):
        m = 1 + self.push + 0.02
        return dark_background(int(self.W * m), int(self.H * m), seed=9, warm=True, cy=0.48)

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.9, 0.5)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        lh = 126 * s
        top = H / 2 - len(self.lines) * lh / 2 + lh * 0.7
        for i, line in enumerate(self.lines):
            d.text((W / 2, top + i * lh), line, font=self.ft, fill=OFFWHITE, anchor="ms")
        sub = self.spec.get("sub", "")
        if sub:
            d.text((W / 2, top + len(self.lines) * lh + 10 * s), sub.upper(), font=self.fs, fill=AMBER, anchor="ms")
        self.put(img, L, vis)


# ------------------------------------------------------------------ end screen
class EndScene(Card):
    """Calm end card leaving room for YouTube end-screen elements on the right."""

    def setup(self):
        s = self.s
        self.ft = font("serif", 72 * s, 800)
        self.fs = font("sans", 30 * s, 600)

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.8, 0.8)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        d.text((150 * s, H * 0.42), self.spec.get("text", "Watch next"), font=self.ft, fill=OFFWHITE, anchor="ls")
        sub = self.spec.get("sub", "")
        if sub:
            for i, line in enumerate(wrap(sub, self.fs, 620 * s)):
                d.text((150 * s, H * 0.42 + 70 * s + i * 44 * s), line, font=self.fs, fill=MUTED, anchor="ls")
        d.rectangle((150 * s, H * 0.42 + 26 * s, 150 * s + 160 * s * ease_io(t / 1.2), H * 0.42 + 30 * s), fill=AMBER)
        self.put(img, L, vis)
