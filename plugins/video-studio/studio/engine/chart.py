"""Animated charts in the house style: line charts that draw themselves and
bars that grow, muted greys with one accent, last value called out."""
import math

from PIL import Image, ImageDraw

from .cards import MUTED, Card
from .style import AMBER, OFFWHITE, TONES, blur_reveal, clamp, ease_io, ease_out, font, reveal_curve


def nice_ticks(lo, hi, n=5):
    if hi == lo:
        hi = lo + 1
    span = hi - lo
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    start = math.floor(lo / step) * step
    ticks = []
    v = start
    while v <= hi + step * 0.5:
        ticks.append(round(v, 10))
        v += step
    return ticks


def fmt(v, unit=""):
    if abs(v) >= 1e9:
        s = f"{v / 1e9:.1f}".rstrip("0").rstrip(".") + "B"
    elif abs(v) >= 1e6:
        s = f"{v / 1e6:.1f}".rstrip("0").rstrip(".") + "M"
    elif abs(v) >= 1e4:
        s = f"{v / 1e3:.0f}K"
    elif float(v).is_integer():
        s = f"{int(v):,}"
    else:
        s = f"{v:,.1f}"
    if unit in ("%",):
        return s + unit
    if unit in ("$", "€", "£", "₦"):
        return unit + s
    return s + (" " + unit if unit else "")


class ChartScene(Card):
    push = 0.03

    def setup(self):
        s = self.s
        sp = self.spec
        self.kind = sp.get("kind", "line")
        self.labels = [str(x) for x in sp.get("labels", [])]
        self.values = [float(v) for v in sp.get("values", [])]
        if not self.labels:
            self.labels = [str(i + 1) for i in range(len(self.values))]
        self.unit = sp.get("unit", "")
        self.tone = TONES.get(sp.get("tone", "neutral"), AMBER)
        self.ft = font("sans", 46 * s, 700)
        self.fax = font("sans", 24 * s, 500)
        self.fval = font("sans", 40 * s, 800)
        self.fsrc = font("sans", 20 * s, 500)
        zero = self.kind == "bar" or sp.get("zero", True)
        lo = min(self.values + ([0] if zero else []))
        hi = max(self.values)
        pad = (hi - lo) * 0.12 or 1
        if not (zero and lo >= 0):
            lo -= pad * 0.3
        self.ticks = nice_ticks(lo, hi + pad)
        self.lo, self.hi = self.ticks[0], self.ticks[-1]
        self.box = (230 * s, 250 * s, self.W - 200 * s, self.H - 190 * s)
        self.sfx = [(0.0, "whoosh")]
        hi_idx = sp.get("highlight")
        self.hi_idx = (len(self.values) - 1) if hi_idx in (None, "last") else hi_idx

    def ymap(self, v):
        x0, y0, x1, y1 = self.box
        return y1 - (v - self.lo) / (self.hi - self.lo) * (y1 - y0)

    def draw(self, img, t):
        s, W, H = self.s, self.W, self.H
        vis = reveal_curve(t, self.dur, 0.4, 0.35)
        x0, y0, x1, y1 = self.box
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        d.text((x0 - 60 * s, 150 * s), self.spec.get("title", ""), font=self.ft, fill=OFFWHITE, anchor="ls")
        sub = self.spec.get("sub", "")
        if sub:
            d.text((x0 - 60 * s, 196 * s), sub, font=self.fax, fill=MUTED, anchor="ls")
        for tv in self.ticks:
            y = self.ymap(tv)
            d.line((x0, y, x1, y), fill=(255, 255, 255, 34), width=max(1, int(1.5 * s)))
            d.text((x0 - 20 * s, y), fmt(tv, self.unit), font=self.fax, fill=MUTED, anchor="rm")
        src = self.spec.get("source", "")
        if src:
            d.text((x0 - 60 * s, H - 90 * s), "Source: " + src, font=self.fsrc, fill=MUTED, anchor="ls")
        n = len(self.values)
        if self.kind == "bar":
            slot = (x1 - x0) / max(n, 1)
            bw = slot * 0.62
            for i, v in enumerate(self.values):
                p = ease_out((t - 0.25 - i * 0.09) / 0.7)
                cx = x0 + slot * (i + 0.5)
                ytop = self.ymap(self.lo + (v - self.lo) * p) if v >= 0 else self.ymap(v * p)
                ybase = self.ymap(max(self.lo, 0))
                col = self.tone if i == self.hi_idx else (122, 120, 112)
                d.rectangle((cx - bw / 2, min(ytop, ybase), cx + bw / 2, max(ytop, ybase)), fill=col)
                d.text((cx, y1 + 38 * s), self.labels[i], font=self.fax, fill=MUTED, anchor="ms")
                if p > 0.95:
                    d.text((cx, ytop - 16 * s), fmt(v, self.unit), font=self.fax if i != self.hi_idx else self.fval,
                           fill=OFFWHITE if i == self.hi_idx else MUTED, anchor="ms")
        else:
            xs = [x0 + (x1 - x0) * (i / max(n - 1, 1)) for i in range(n)]
            ys = [self.ymap(v) for v in self.values]
            step = max(1, n // 8)
            for i in range(0, n, step):
                d.text((xs[i], y1 + 38 * s), self.labels[i], font=self.fax, fill=MUTED, anchor="ms")
            if (n - 1) % step:
                d.text((xs[-1], y1 + 38 * s), self.labels[-1], font=self.fax, fill=MUTED, anchor="ms")
            p = ease_io((t - 0.3) / max(0.8, min(2.6, self.dur * 0.55)))
            reach = p * (n - 1)
            k = int(math.floor(reach))
            pts = list(zip(xs[:k + 1], ys[:k + 1]))
            if k < n - 1:
                f = reach - k
                pts.append((xs[k] + (xs[k + 1] - xs[k]) * f, ys[k] + (ys[k + 1] - ys[k]) * f))
            if len(pts) > 1:
                area = pts + [(pts[-1][0], y1), (pts[0][0], y1)]
                d.polygon(area, fill=self.tone + (38,))
                d.line(pts, fill=self.tone, width=max(3, int(6 * s)), joint="curve")
            if pts:
                ex, ey = pts[-1]
                r = 11 * s
                d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=self.tone, outline=OFFWHITE, width=max(2, int(3 * s)))
                if p > 0.98:
                    lab = fmt(self.values[-1], self.unit)
                    d.text((ex - 24 * s, ey - 30 * s), lab, font=self.fval, fill=OFFWHITE, anchor="rs")
        self.put(img, L, vis)
