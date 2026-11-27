"""3D globe: the Earth turns, then the camera flies down to the country in
the story. Same vintage map texture as the desk map, lit like a lamp-lit
desk globe, with a soft atmosphere rim. Routes are drawn as great-circle arcs
and markers as glowing pins on the surface.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import geo
from .style import (AMBER, BORDER, DARK_BG, HIGHLIGHT, LAND, OCEAN, OFFWHITE, ROUTE, clamp, ease_io, ease_out,
                    font, lerp, noise, reveal_curve)

TEX_W, TEX_H = 4096, 2048


def _texture(highlights):
    """Equirectangular vintage texture (lon -180..180, lat 90..-90)."""
    W, H = TEX_W, TEX_H
    arr = np.ones((H, W, 3), np.float32) * np.array(OCEAN, np.float32)
    arr += (noise(H, W, 41, 24) * 16 + noise(H, W, 42, 3) * 6)[..., None]
    img = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
    d = ImageDraw.Draw(img)
    feats, _ = geo.countries()
    hl = {id(f): c for f, c in highlights}
    to = lambda ring: [((lo + 180) / 360 * W, (90 - la) / 180 * H) for lo, la in ring]
    for lon in range(-180, 181, 30):
        d.line([(((lon + 180) / 360) * W, 0), (((lon + 180) / 360) * W, H)], fill=(110, 130, 126), width=2)
    for la in range(-60, 61, 30):
        d.line([(0, (90 - la) / 180 * H), (W, (90 - la) / 180 * H)], fill=(110, 130, 126), width=2)
    for f in feats:
        for r in geo.rings(f):
            pts = to(r)
            if len(pts) > 2:
                d.polygon(pts, fill=hl.get(id(f), LAND))
    for f in feats:
        for r in geo.rings(f):
            pts = to(r)
            if len(pts) > 2:
                d.line(pts + [pts[0]], fill=BORDER, width=2)
    a = np.asarray(img, np.float32)
    a += noise(H, W, 43, 60)[..., None] * 20
    return np.uint8(np.clip(a, 0, 255))


def _rot(lon0, lat0):
    """Rotation so that (lon0, lat0) faces the camera."""
    l, p = math.radians(lon0), math.radians(lat0)
    rz = np.array([[math.cos(-l), -math.sin(-l), 0], [math.sin(-l), math.cos(-l), 0], [0, 0, 1]])
    ry = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]])
    return ry @ rz


def _xyz(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    return np.array([math.cos(p) * math.cos(l), math.cos(p) * math.sin(l), math.sin(p)])


def _slerp_lonlat(a, b, n=64):
    va, vb = _xyz(*a), _xyz(*b)
    om = math.acos(clamp(float(va @ vb), -1, 1))
    pts = []
    for i in range(n + 1):
        t = i / n
        if om < 1e-6:
            v = va
        else:
            v = (math.sin((1 - t) * om) * va + math.sin(t * om) * vb) / math.sin(om)
        pts.append(v / np.linalg.norm(v))
    return pts


class GlobeScene:
    archive = False

    def __init__(self, spec, dur, W, H, media_dir="."):
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        hls = []
        for h in spec.get("highlight", []):
            if isinstance(h, str):
                h = {"country": h}
            f = geo.find_country(h["country"])
            if f:
                hls.append((f, HIGHLIGHT.get(h.get("color", "red"), HIGHLIGHT["red"])))
        self.tex = _texture(hls)
        tgt = spec.get("target") or (spec.get("highlight", [None])[0] if spec.get("highlight") else None)
        if isinstance(tgt, dict):
            tgt = tgt.get("country")
        self.target = geo.resolve_point(tgt) if tgt else (20.0, 20.0)
        st = spec.get("start")
        self.start = geo.resolve_point(st) if st else (self.target[0] - 110, clamp(self.target[1] * 0.3, -30, 30))
        self.zoom_end = float(spec.get("zoom", 2.4))
        self.arcs = []
        for r in spec.get("routes", []):
            path = r.get("path") if isinstance(r, dict) else r
            pts = [geo.resolve_point(p) for p in path]
            vs = []
            for a, b in zip(pts, pts[1:]):
                vs += _slerp_lonlat(a, b, 48)
            self.arcs.append(vs)
        self.marks = []
        for m in spec.get("markers", []):
            if not isinstance(m, dict):
                m = {"at": m}
            self.marks.append((_xyz(*geo.resolve_point(m["at"])), m.get("label", "")))
        self.sfx = [(0.0, "whoosh"), (max(0.0, dur * 0.55), "whoosh")]
        # background: dark room with warm light, faint stars of dust
        bg = np.ones((H, W, 3), np.float32) * np.array(DARK_BG, np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        glow = np.exp(-(((xx - W * 0.5) / (W * 0.45)) ** 2 + ((yy - H * 0.5) / (H * 0.55)) ** 2))
        bg += glow[..., None] * np.array((40, 36, 34), np.float32)
        bg += noise(H, W, 5, 2)[..., None] * 8
        rng = np.random.default_rng(3)
        for _ in range(int(W * H / 9000)):
            x, y = rng.integers(0, W), rng.integers(0, H)
            bg[y, x] += rng.uniform(20, 70)
        self.bg = np.clip(bg, 0, 255)
        self.yy, self.xx = yy, xx
        light = np.array([-0.45, -0.55, 0.70])
        self.light = light / np.linalg.norm(light)

    def camera(self, t):
        p = t / max(self.dur, 0.1)
        turn = ease_io(clamp(p / 0.62))
        lon = lerp(self.start[0], self.target[0], turn)
        lat = lerp(self.start[1], self.target[1], turn)
        zoom = lerp(1.0, self.zoom_end, ease_io(clamp((p - 0.45) / 0.55)))
        return lon, lat, zoom

    def frame(self, t):
        W, H = self.W, self.H
        lon0, lat0, zoom = self.camera(t)
        R = H * 0.42 * zoom
        cx, cy = W / 2, H / 2 + (H * 0.02)
        x = (self.xx - cx) / R
        y = (cy - self.yy) / R
        r2 = x * x + y * y
        inside = r2 <= 1.0
        z = np.sqrt(np.clip(1 - r2, 0, 1))
        # view space (x right, y up, z towards viewer) -> world
        # camera looks along -X_world after rotation; build world vector
        Rm = _rot(lon0, lat0).T
        vx, vy, vz = z, x, y            # facing point maps to (1,0,0)
        wx = Rm[0, 0] * vx + Rm[0, 1] * vy + Rm[0, 2] * vz
        wy = Rm[1, 0] * vx + Rm[1, 1] * vy + Rm[1, 2] * vz
        wz = Rm[2, 0] * vx + Rm[2, 1] * vy + Rm[2, 2] * vz
        lat = np.degrees(np.arcsin(np.clip(wz, -1, 1)))
        lon = np.degrees(np.arctan2(wy, wx))
        u = ((lon + 180) / 360 * (TEX_W - 1)).astype(np.int32) % TEX_W
        v = ((90 - lat) / 180 * (TEX_H - 1)).astype(np.int32).clip(0, TEX_H - 1)
        col = self.tex[v, u].astype(np.float32)
        # lambert lighting in view space + soft terminator
        lam = np.clip(x * self.light[0] * -1 + y * -self.light[1] + z * self.light[2], 0, 1)
        shade = 0.38 + 0.72 * lam ** 0.8
        col *= shade[..., None]
        out = self.bg.copy()
        out[inside] = col[inside]
        # atmosphere rim
        d = np.sqrt(r2)
        rim = np.exp(-((d - 1.0) / 0.035) ** 2) * (d > 0.96)
        out += rim[..., None] * np.array((120, 140, 150), np.float32) * 0.55
        edge = np.clip((d - 0.86) / 0.14, 0, 1) * inside
        out *= (1 - edge * 0.25)[..., None]
        img = Image.fromarray(np.uint8(np.clip(out, 0, 255)))
        # arcs + markers
        Rv = _rot(lon0, lat0)

        def proj(vw):
            vv = Rv @ vw
            return cx + vv[1] * R, cy - vv[2] * R, vv[0]
        if self.arcs or self.marks:
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(L)
            prog = ease_out(clamp((t - self.dur * 0.35) / max(0.6, self.dur * 0.35)))
            for arc in self.arcs:
                n = max(2, int(len(arc) * prog))
                seg = []
                for vw in arc[:n]:
                    px, py, depth = proj(vw * 1.004)
                    if depth > 0.02:
                        seg.append((px, py))
                    elif len(seg) > 1:
                        dr.line(seg, fill=ROUTE + (255,), width=max(3, int(R * 0.012)), joint="curve")
                        seg = []
                if len(seg) > 1:
                    dr.line(seg, fill=ROUTE + (255,), width=max(3, int(R * 0.012)), joint="curve")
            fl = font("sans", max(14, int(H * 0.026)), 700)
            for i, (vw, label) in enumerate(self.marks):
                px, py, depth = proj(vw)
                a = ease_out(clamp((t - self.dur * 0.5 - i * 0.2) / 0.4))
                if depth > 0.05 and a > 0:
                    rr = max(5, R * 0.018)
                    dr.ellipse((px - rr * 2.2, py - rr * 2.2, px + rr * 2.2, py + rr * 2.2), fill=AMBER + (int(60 * a),))
                    dr.ellipse((px - rr, py - rr, px + rr, py + rr), fill=AMBER + (int(255 * a),), outline=OFFWHITE)
                    if label:
                        dr.text((px + rr * 2.4, py), label, font=fl, fill=OFFWHITE + (int(255 * a),), anchor="lm")
            img = img.convert("RGBA")
            img.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.6)))
            img = img.convert("RGB")
        title = self.spec.get("title")
        if title:
            p = reveal_curve(t, self.dur, 0.6, 0.4, delay=0.3)
            if p > 0:
                from .style import blur_reveal
                f = font("serif", H * 0.06, 800)
                T = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(T).text((W / 2, H * 0.12), title, font=f, fill=OFFWHITE, anchor="mm")
                img = img.convert("RGBA")
                img.alpha_composite(blur_reveal(T, p))
                img = img.convert("RGB")
        return img
