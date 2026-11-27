"""Vintage desk-map scene: the signature visual of the channel.

Built from the reference breakdown:
  * old-paper map, muted green/beige, compass + scale bar
  * thick yellow route that draws itself
  * dark hexagon markers with bold numbers 1, 2, 3 ...
  * black-and-white photo cards / paper notes pinned with coloured pins,
    handwritten labels, soft shadows
  * camera: overview -> glide to marker 1 -> 2 -> 3 with easing, never still
  * slight desk tilt (perspective)
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from . import geo
from .style import (BORDER, COAST, HEX_EDGE, HEX_FILL, HIGHLIGHT, INK, LAND, LAND_FOCUS, OCEAN, OFFWHITE,
                    PIN_ORDER, PINS, ROUTE, ROUTE_EDGE, clamp, cover, ease_io, ease_out, font,
                    hexagon, lerp, noise, smooth)

WORLD = (-170.0, -58.0, 180.0, 80.0)
SHORT = {"United States of America": "United States", "Dem. Rep. Congo": "DR Congo",
         "Central African Rep.": "C.A.R.", "Bosnia and Herz.": "Bosnia", "Dominican Rep.": "Dominican Rep",
         "S. Sudan": "South Sudan", "W. Sahara": "W. Sahara", "Eq. Guinea": "Eq. Guinea",
         "Solomon Is.": "Solomon Islands", "Falkland Is.": "Falklands"}


def _catmull(pts, n=24):
    if len(pts) < 3:
        out = []
        for i in range(len(pts) - 1):
            for k in range(n):
                t = k / n
                out.append((lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t)))
        out.append(pts[-1])
        return out
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def _perspective_coeffs(src, dst):
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    a = np.array(m, dtype=np.float64)
    b = np.array([c for p in src for c in p], dtype=np.float64)
    return np.linalg.solve(a, b).tolist()


class MapScene:
    archive = False

    def __init__(self, spec, dur, W, H, media_dir="."):
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        self.media_dir = media_dir
        self.flat = spec.get("camera", "3d") == "flat"
        self.M = 1.0 if self.flat else 1.7          # extra paper around the view for 3D camera angles
        self.CW = int(W * spec.get("detail", 2.2) * self.M)
        self.f = W * 1.25                            # lens focal length (px)
        self.sfx = [(0.0, "whoosh")]
        self._resolve()
        self._layout()
        self._render_base()
        self._render_overlay()
        self._plan_camera()

    # ------------------------------------------------------------ inputs
    def _resolve(self):
        s = self.spec
        self.highlights = []
        for h in s.get("highlight", []):
            if isinstance(h, str):
                h = {"country": h}
            f = geo.find_country(h["country"])
            if not f:
                raise ValueError(f"Map: unknown country {h['country']!r}")
            self.highlights.append((f, HIGHLIGHT.get(h.get("color", "red"), HIGHLIGHT["red"]), h.get("label", True)))
        self.markers = []
        for i, m in enumerate(s.get("markers", [])):
            if not isinstance(m, dict):
                m = {"at": m}
            lon, lat = geo.resolve_point(m["at"])
            self.markers.append({
                "lonlat": (lon, lat), "label": m.get("label"), "image": m.get("image"),
                "pin": m.get("pin", PIN_ORDER[i % len(PIN_ORDER)]), "number": m.get("number", i + 1),
                "side": m.get("side", "left" if i % 2 == 0 else "right"),
            })
        self.pillars_spec = s.get("pillars", [])
        self.routes = []
        for r in s.get("routes", []):
            if isinstance(r, dict):
                path = r.get("path") or [r["from"]] + r.get("via", []) + [r["to"]]
                arrow = r.get("arrow", True)
            else:
                path, arrow = r, True
            self.routes.append(([geo.resolve_point(p) for p in path], arrow))

    def _layout(self):
        s = self.spec
        region = s.get("region")
        if region == "world" or (not region and not self.highlights and not self.markers and not self.routes):
            lo0, la0, lo1, la1 = WORLD
        elif isinstance(region, (list, tuple)):
            lo0, la0, lo1, la1 = region
        else:
            pts = []
            for f, _, _ in self.highlights:
                b = geo.main_bbox(f)
                pts += [(b[0], b[1]), (b[2], b[3])]
            pts += [m["lonlat"] for m in self.markers]
            pts += [geo.resolve_point(pl["at"]) for pl in self.pillars_spec]
            for path, _ in self.routes:
                pts += path
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            lo0, lo1, la0, la1 = min(xs), max(xs), min(ys), max(ys)
            padx = max(6.0, (lo1 - lo0) * 0.35)
            pady = max(4.0, (la1 - la0) * 0.35)
            lo0, lo1, la0, la1 = lo0 - padx, lo1 + padx, la0 - pady, la1 + pady
        x0, y0 = geo.proj(lo0, la0)
        x1, y1 = geo.proj(lo1, la1)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w, h = abs(x1 - x0), abs(y1 - y0)
        aspect = self.W / self.H
        if w / h < aspect:
            w = h * aspect
        else:
            h = w / aspect
        self.view_w = self.CW / self.M                 # canvas px covered by the overview shot
        w, h = w * self.M, h * self.M
        self.px0, self.py1 = cx - w / 2, cy + h / 2
        self.pw, self.ph = w, h
        self.CH = int(self.CW * h / w)
        self.k = self.CW / w
        self.world = (lo1 - lo0) > 150

    def to_px(self, lon, lat):
        x, y = geo.proj(lon, lat)
        return (x - self.px0) * self.k, (self.py1 - y) * self.k

    # ------------------------------------------------------------ base map
    def _ring_px(self, ring):
        a = np.asarray(ring, dtype=np.float64)
        lat = np.clip(a[:, 1], -85, 85)
        x = np.radians(a[:, 0])
        y = 1.25 * np.log(np.tan(np.pi / 4 + 0.4 * np.radians(lat)))
        return list(zip((x - self.px0) * self.k, (self.py1 - y) * self.k))

    def _render_base(self):
        CW, CH = self.CW, self.CH
        feats, _ = geo.countries()
        u = self.view_w / 1920.0                            # unit: 1 "screen px" at overview (1080p)
        vx0 = (CW - self.view_w) / 2
        vy0 = (CH - self.view_w * self.H / self.W) / 2
        # ocean
        ocean = np.ones((CH, CW, 3), np.float32) * np.array(OCEAN, np.float32)
        ocean += (noise(CH, CW, 11, 30) * 18 + noise(CH, CW, 12, 4) * 8)[..., None]
        # land mask at 1/4 res for coastal water-lines
        q = 4
        mask = Image.new("L", (CW // q, CH // q), 0)
        md = ImageDraw.Draw(mask)
        polys = []
        for f in feats:
            for r in geo.rings(f):
                pts = self._ring_px(r)
                if len(pts) > 2:
                    polys.append((f, pts))
                    md.polygon([(x / q, y / q) for x, y in pts], fill=255)
        m = np.asarray(mask, np.float32) / 255.0
        lines = np.zeros_like(m)
        for rad, strength in ((3 * u, 0.55), (7 * u, 0.35), (12 * u, 0.2)):
            b = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(1, rad / q))), np.float32) / 255.0
            band = ((b > 0.04) & (b < 0.09)).astype(np.float32) * strength
            lines = np.maximum(lines, band)
        lines = lines * (1 - m)
        lines_img = Image.fromarray(np.uint8(lines * 255)).resize((CW, CH), Image.BILINEAR)
        ocean -= (np.asarray(lines_img, np.float32) / 255.0)[..., None] * 30
        base = Image.fromarray(np.uint8(np.clip(ocean, 0, 255)))
        d = ImageDraw.Draw(base)
        # graticule
        step = 30 if self.world else 10
        gcol = (112, 132, 128)
        for lon in range(-180, 181, step):
            pts = [self.to_px(lon, la) for la in range(-80, 81, 2)]
            d.line(pts, fill=gcol, width=max(1, int(1.2 * u)))
        for la in range(-80, 81, step):
            pts = [self.to_px(lo, la) for lo in range(-180, 181, 2)]
            d.line(pts, fill=gcol, width=max(1, int(1.2 * u)))
        # land
        hl = {id(f): c for f, c, _ in self.highlights}
        for f, pts in polys:
            if id(f) not in hl:
                d.polygon(pts, fill=LAND)
        # highlighted countries are raised off the paper: soft shadow + side wall + top
        if self.highlights:
            sh = Image.new("L", (CW, CH), 0)
            sd = ImageDraw.Draw(sh)
            for f, pts in polys:
                if id(f) in hl:
                    sd.polygon([(x + 7 * u, y + 12 * u) for x, y in pts], fill=150)
            sh = sh.filter(ImageFilter.GaussianBlur(9 * u))
            base = Image.composite(Image.new("RGB", (CW, CH), (20, 18, 14)), base, sh)
            d = ImageDraw.Draw(base)
            for f, pts in polys:
                if id(f) in hl:
                    side = tuple(int(v * 0.62) for v in hl[id(f)])
                    for k in range(1, int(7 * u) + 1, max(1, int(u))):
                        d.polygon([(x, y + k) for x, y in pts], fill=side)
                    d.polygon(pts, fill=hl[id(f)])
        # land texture
        arr = np.asarray(base, np.float32)
        landm = np.asarray(mask.resize((CW, CH), Image.BILINEAR), np.float32)[..., None] / 255.0
        arr += landm * (noise(CH, CW, 21, 8) * 16 + noise(CH, CW, 22, 60) * 22)[..., None]
        base = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
        d = ImageDraw.Draw(base)
        bw = max(1, int(1.3 * u))
        for f, pts in polys:
            d.line(pts + [pts[0]], fill=BORDER, width=bw, joint="curve")
        for f, c, _ in self.highlights:
            for r in geo.rings(f):
                pts = self._ring_px(r)
                if len(pts) > 2:
                    d.line(pts + [pts[0]], fill=COAST, width=max(2, int(2.4 * u)), joint="curve")
        # labels
        lab = self.spec.get("labels", "highlighted")
        named = {id(f) for f, _, show in self.highlights if show}
        seen = set()
        for f in feats:
            p = f["properties"]
            if id(f) in seen:
                continue
            seen.add(id(f))
            is_hl = id(f) in named
            if not is_hl and lab != "all":
                continue
            bx = geo.main_bbox(f)
            x0, y0 = self.to_px(bx[0], bx[1])
            x1, y1 = self.to_px(bx[2], bx[3])
            span = abs(x1 - x0)
            if not is_hl and span < 90 * u:
                continue
            name = SHORT.get(p.get("NAME"), p.get("NAME") or "").upper()
            size = (30 if is_hl else 17) * u
            size = min(size, max(12 * u, span / max(4, len(name)) * 1.5))
            fnt = font("serif", size, 700 if is_hl else 500)
            lx, ly = self.to_px(float(p["LABEL_X"]), float(p["LABEL_Y"]))
            sp = size * 0.18
            tw = sum(fnt.getlength(ch) + sp for ch in name) - sp
            x = lx - tw / 2
            col = (52, 40, 30) if is_hl else (96, 86, 68)
            for ch in name:
                d.text((x, ly - size * 0.6), ch, font=fnt, fill=col)
                x += fnt.getlength(ch) + sp
        # compass + scale bar (fixed on the paper, like the reference)
        self._compass(d, vx0 + 130 * u, vy0 + 150 * u, 48 * u)
        self._scalebar(d, u, vx0, vy0)
        # paper ageing: stains + edge burn
        arr = np.asarray(base, np.float32)
        stain = noise(CH, CW, 31, 140) * 26
        arr += stain[..., None]
        self.base = Image.fromarray(np.uint8(np.clip(arr, 0, 255)))
        self.u = u

    def _compass(self, d, x, y, r):
        col = (60, 52, 40)
        d.polygon([(x, y - r), (x + r * 0.22, y), (x, y + r * 0.35), (x - r * 0.22, y)], fill=(232, 226, 206), outline=col)
        d.polygon([(x, y - r), (x + r * 0.22, y), (x, y)], fill=col)
        f = font("serif", r * 0.6, 700)
        d.text((x, y - r * 1.15), "N", font=f, fill=col, anchor="ms")

    def _scalebar(self, d, u, vx0=0, vy0=0):
        lat_mid = 0.0
        km_per_px = (40075.0 / (2 * math.pi)) / self.k * math.cos(math.radians(lat_mid))
        target = 260 * u * km_per_px
        nice = 10 ** math.floor(math.log10(max(target, 1)))
        for m in (5, 2, 1):
            if nice * m <= target:
                nice *= m
                break
        length = nice / km_per_px
        x1 = self.CW - vx0 - 150 * u
        x0 = x1 - length
        y = self.CH - vy0 - 130 * u
        h = 7 * u
        seg = length / 4
        for i in range(4):
            d.rectangle((x0 + i * seg, y, x0 + (i + 1) * seg, y + h),
                        fill=(40, 36, 30) if i % 2 == 0 else (236, 230, 212), outline=(40, 36, 30))
        f = font("serif", 15 * u, 600)
        d.text((x1, y - 6 * u), f"{int(nice):,} km", font=f, fill=(50, 44, 34), anchor="rs")

    # ------------------------------------------------------------ overlay sprites
    def _hex_sprite(self, n, r):
        s = int(r * 2.6)
        im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))   # 2x supersample
        d = ImageDraw.Draw(im)
        c = s
        d.polygon(hexagon(c, c + r * 0.12 * 2, r * 2), fill=(0, 0, 0, 110))
        d.polygon(hexagon(c, c, r * 2), fill=HEX_EDGE)
        d.polygon(hexagon(c, c, r * 2 * 0.86), fill=HEX_FILL)
        f = font("sans", r * 2 * 1.0, 800)
        d.text((c, c + r * 0.06), str(n), font=f, fill=(246, 244, 238), anchor="mm")
        return im.resize((s, s), Image.LANCZOS)

    def _pin_sprite(self, color, r):
        s = int(r * 4)
        im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = s
        R = r * 2
        d.ellipse((c - R + R * 0.35, c - R + R * 0.9, c + R + R * 0.35, c + R + R * 0.9), fill=(0, 0, 0, 90))
        d.line((c, c, c + R * 0.25, c + R * 1.6), fill=(150, 150, 150), width=max(2, int(R * 0.18)))
        d.ellipse((c - R, c - R, c + R, c + R), fill=color)
        hi = tuple(min(255, int(v * 0.55 + 255 * 0.45)) for v in color)
        d.ellipse((c - R * 0.55, c - R * 0.65, c - R * 0.05, c - R * 0.2), fill=hi)
        im = im.filter(ImageFilter.GaussianBlur(0.6))
        return im.resize((s, s), Image.LANCZOS)

    def _card_sprite(self, m, u):
        label = m["label"] or ""
        img_path = m["image"]
        if img_path:
            import os
            path = img_path if os.path.isabs(img_path) else os.path.join(self.media_dir, img_path)
            photo = Image.open(path).convert("RGB")
            pw, ph = int(250 * u), int(170 * u)
            photo = ImageOps.grayscale(cover(photo, pw, ph)).convert("RGB")
            bw, bh = pw + int(24 * u), ph + int(70 * u)
            card = Image.new("RGBA", (bw, bh), (238, 234, 224, 255))
            card.paste(photo, (int(12 * u), int(12 * u)))
            d = ImageDraw.Draw(card)
            f = font("hand", 30 * u, 600)
            d.text((bw / 2, ph + int(12 * u) + int(34 * u)), label, font=f, fill=(34, 30, 26), anchor="mm")
        else:
            f = font("hand", 34 * u, 600)
            lines = []
            words = label.split()
            cur = ""
            for w in words:
                t = (cur + " " + w).strip()
                if f.getlength(t) > 260 * u and cur:
                    lines.append(cur)
                    cur = w
                else:
                    cur = t
            if cur:
                lines.append(cur)
            lw = max([f.getlength(l) for l in lines] + [80 * u])
            bw, bh = int(lw + 48 * u), int(len(lines) * 40 * u + 44 * u)
            card = Image.new("RGBA", (bw, bh), (240, 232, 206, 255))
            n = noise(bh, bw, 5, 3) * 18
            a = np.asarray(card, np.float32)
            a[..., :3] += n[..., None]
            card = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
            d = ImageDraw.Draw(card)
            for i, l in enumerate(lines):
                d.text((bw / 2, 26 * u + 40 * u * i + 20 * u), l, font=f, fill=(34, 30, 26), anchor="mm")
        card = card.rotate((-4 if m["side"] == "left" else 3.5), expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", (card.width + int(60 * u), card.height + int(60 * u)), (0, 0, 0, 0))
        alpha = card.getchannel("A")
        shadow = Image.new("RGBA", card.size, (0, 0, 0, 130))
        shadow.putalpha(alpha.point(lambda v: int(v * 0.5)))
        sh.alpha_composite(shadow, (int(36 * u), int(40 * u)))
        sh = sh.filter(ImageFilter.GaussianBlur(10 * u))
        sh.alpha_composite(card, (int(18 * u), int(18 * u)))
        return sh

    def _render_overlay(self):
        u = self.view_w / 1920.0
        self.route_px = []
        for path, arrow in self.routes:
            pts = [self.to_px(*p) for p in path]
            dense = _catmull(pts, 30)
            seg = [0.0]
            for a, b in zip(dense, dense[1:]):
                seg.append(seg[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
            self.route_px.append((dense, seg, arrow))
        self.sprites = []
        hex_r = 24 * u
        for m in self.markers:
            x, y = self.to_px(*m["lonlat"])
            hs = self._hex_sprite(m["number"], hex_r)
            item = {"xy": (x, y), "hex": hs, "card": None}
            if m["label"] or m["image"]:
                card = self._card_sprite(m, u * 0.85)
                pin = self._pin_sprite(PINS.get(m["pin"], PINS["red"]), 7 * u)
                dx = (-0.55 if m["side"] == "left" else 0.55) * card.width
                item.update(card=card, card_off=(dx, -hex_r * 1.6 - card.height * 0.42), pin=pin)
            self.sprites.append(item)
        self.hex_r = hex_r
        self.u = u
        self.pillars = []
        vals = [abs(float(p.get("value", 1))) for p in self.pillars_spec] or [1]
        top = max(vals)
        for i, p in enumerate(self.pillars_spec):
            x, y = self.to_px(*geo.resolve_point(p["at"]))
            v = abs(float(p.get("value", 1)))
            colr = HIGHLIGHT.get(p.get("color", ""), None) or ((222, 170, 84) if v == top else (186, 176, 152))
            self.pillars.append({"xy": (x, y), "h": (v / top) * self.spec.get("pillar_height", 380) * u,
                                 "label": p.get("label", ""), "name": p.get("name", ""), "color": colr})

    # ------------------------------------------------------------ camera
    def _plan_camera(self):
        """Keyframes: (cx, cy, zoom, pitch°, yaw°). Overview -> marker 1 -> 2 -> ...
        The 3D camera tilts down over the desk and swings slightly between stops."""
        dur = self.dur
        zoom_in = self.spec.get("zoom", 2.1)
        flat = self.flat
        p_over, p_close = (0, 0) if flat else (self.spec.get("pitch", 24), self.spec.get("pitch_close", 40))
        keys = []
        if self.markers:
            t_over = clamp(dur * 0.22, 1.2, 4.0)
            keys.append((0.0, (0.5, 0.5, 0.92, p_over * 0.6, 0)))
            keys.append((t_over, (0.5, 0.5, 1.0, p_over, 0)))
            per = (dur - t_over) / len(self.markers)
            for i, sp in enumerate(self.sprites):
                x, y = sp["xy"]
                fx, fy = x / self.CW, y / self.CH
                yaw = 0 if flat else (7 if i % 2 == 0 else -7)
                t_arrive = t_over + per * (i + 0.42)
                t_leave = t_over + per * (i + 1)
                keys.append((t_arrive, (fx, fy - 0.02 / zoom_in, zoom_in, p_close, yaw)))
                keys.append((t_leave, (fx + 0.008 / zoom_in, fy - 0.02 / zoom_in, zoom_in * 1.05, p_close + 3, yaw * 1.3)))
            self.reveal_end = min(t_over, 1.6)
        elif self.highlights or self.pillars:
            xs, ys = [], []
            for f, _, _ in self.highlights:
                b = geo.main_bbox(f)
                for lon, lat in ((b[0], b[1]), (b[2], b[3])):
                    px, py = self.to_px(lon, lat)
                    xs.append(px / self.CW)
                    ys.append(py / self.CH)
            for pl in self.pillars:
                xs.append(pl["xy"][0] / self.CW)
                ys.append(pl["xy"][1] / self.CH)
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            span = max(max(xs) - min(xs), (max(ys) - min(ys)) * self.W / self.H) * self.M
            z = clamp(0.62 / max(span, 0.05), 1.0, self.spec.get("zoom", 1.9))
            if self.pillars:
                z = min(z, 1.3)
            keys = [(0.0, (0.5, 0.5, 0.95, p_over * 0.5, 0)), (dur * 0.15, (0.5, 0.5, 1.0, p_over, 0)),
                    (dur, (cx, cy, z, p_close if not self.pillars else min(p_close, 34), 0 if flat else -6))]
            self.reveal_end = min(1.6, dur * 0.3)
        else:
            keys = [(0.0, (0.5, 0.5, 1.0, p_over * 0.5, 0)), (dur, (0.52, 0.5, 1.12, p_over, 0 if flat else 5))]
            self.reveal_end = min(1.6, dur * 0.3)
        if self.routes and not self.markers:
            self.reveal_end = min(2.2, dur * 0.45)
        self.keys = keys

    def camera(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t <= t1:
                p = (t - t0) / max(1e-6, t1 - t0)
                moving = (abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) / max(a[2], 1)) > 0.08
                e = ease_io(p) if moving else p
                return tuple(lerp(a[i], b[i], e) for i in range(5))
        (t0, a), (t1, b) = ks[-2], ks[-1]
        extra = (t - t1) / max(1e-6, t1 - t0)
        return (b[0] + (b[0] - a[0]) * extra * 0.3, b[1] + (b[1] - a[1]) * extra * 0.3,
                b[2] * (1 + 0.02 * extra), b[3], b[4])

    def _view(self, t):
        """Pinhole camera looking at the paper plane. Returns helpers to map
        screen <-> canvas and project 3D points (canvas px, z up)."""
        cx, cy, zoom, pitch, yaw = self.camera(t)
        W, H, f = self.W, self.H, self.f
        T = np.array([cx * self.CW, cy * self.CH, 0.0])
        Vw = self.view_w / zoom
        D = Vw * f / W
        th, ph = math.radians(pitch), math.radians(yaw)
        fwd_plane = np.array([math.sin(ph), -math.cos(ph), 0.0])
        C = T - fwd_plane * D * math.sin(th) + np.array([0, 0, D * math.cos(th)])
        F = (T - C) / np.linalg.norm(T - C)
        R = np.array([math.cos(ph), math.sin(ph), 0.0])
        Dn = np.cross(R, F)
        Dn /= np.linalg.norm(Dn)

        def to_canvas(u, v):
            d = F * f + R * (u - W / 2) + Dn * (v - H / 2)
            s_ = -C[2] / d[2] if d[2] < -1e-9 else 1e9
            pnt = C + d * s_
            return pnt[0], pnt[1]

        def project(x, y, z=0.0):
            v = np.array([x, y, z]) - C
            depth = float(v @ F)
            if depth <= 1:
                return None
            return W / 2 + f * float(v @ R) / depth, H / 2 + f * float(v @ Dn) / depth, f / depth

        corners = [(0, 0), (W, 0), (W, H), (0, H)]
        src = [to_canvas(u, v) for u, v in corners]
        coeffs = _perspective_coeffs(src, corners)
        return coeffs, project

    def _settle_time(self):
        return self.reveal_end + 0.05 if self.route_px else 0.0

    def _bake(self):
        """Once the route has drawn itself, paint it onto the paper so later
        frames are just a camera move."""
        base = self.base.convert("RGBA")
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        w = max(3, int(5.5 * self.u))
        for dense, seg, arrow in self.route_px:
            self._draw_route(d, dense, w, arrow)
        base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.9)))
        self.baked = base.convert("RGB")

    def _draw_route(self, d, pts, w, arrow):
        d.line(pts, fill=ROUTE_EDGE + (255,), width=w + max(2, w // 2), joint="curve")
        d.line(pts, fill=ROUTE + (255,), width=w, joint="curve")
        if arrow and len(pts) > 3:
            (ax, ay), (bx, by) = pts[-4], pts[-1]
            ang = math.atan2(by - ay, bx - ax)
            al = w * 3.2
            tri = [(bx + math.cos(ang) * al * 0.4, by + math.sin(ang) * al * 0.4),
                   (bx + math.cos(ang + 2.5) * al, by + math.sin(ang + 2.5) * al),
                   (bx + math.cos(ang - 2.5) * al, by + math.sin(ang - 2.5) * al)]
            d.polygon(tri, fill=ROUTE + (255,), outline=ROUTE_EDGE + (255,))

    # ------------------------------------------------------------ 3D pillars
    def _draw_pillars(self, img, t, project):
        if not self.pillars:
            return
        L = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(L)
        u = self.u
        order = []
        for i, pl in enumerate(self.pillars):
            x, y = pl["xy"]
            pr = project(x, y)
            if pr:
                order.append((-pr[2], i, pl))
        order.sort()                                 # far (small scale) first
        for _, i, pl in order:
            g = ease_out((t - 0.5 - i * 0.18) / 0.9)
            if g <= 0:
                continue
            x, y = pl["xy"]
            h = pl["h"] * g
            b = 30 * u
            col = pl["color"]
            bot = [(x - b, y - b), (x + b, y - b), (x + b, y + b), (x - b, y + b)]
            sh = [project(px + 10 * u, py + 14 * u) for px, py in bot]
            if all(sh):
                d.polygon([(p[0], p[1]) for p in sh], fill=(0, 0, 0, 90))
            faces = []
            shades = [0.78, 0.62, 0.9, 0.7]          # north, east, south, west
            for k in range(4):
                p0, p1 = bot[k], bot[(k + 1) % 4]
                quad = [project(p0[0], p0[1]), project(p1[0], p1[1]), project(p1[0], p1[1], h), project(p0[0], p0[1], h)]
                if all(quad):
                    depth = (quad[0][2] + quad[1][2]) / 2
                    faces.append((depth, quad, shades[k]))
            faces.sort(key=lambda z: z[0])
            for depth, quad, shd in faces:
                d.polygon([(q[0], q[1]) for q in quad], fill=tuple(int(c * shd) for c in col) + (255,))
            top = [project(px, py, h) for px, py in bot]
            if all(top):
                d.polygon([(q[0], q[1]) for q in top], fill=tuple(min(255, int(c * 1.08)) for c in col) + (255,))
                if g > 0.95 and pl["label"]:
                    tx = sum(q[0] for q in top) / 4
                    ty = min(q[1] for q in top)
                    sc = top[0][2] * u
                    fl2 = font("sans", max(12, 40 * sc), 800)
                    fs2 = font("sans", max(10, 24 * sc), 600)
                    d.text((tx, ty - 44 * sc), pl["label"], font=fl2, fill=OFFWHITE + (255,), anchor="ms",
                           stroke_width=max(1, int(3 * sc)), stroke_fill=(20, 18, 16, 200))
                    if pl["name"]:
                        d.text((tx, ty - 12 * sc), pl["name"], font=fs2, fill=(230, 220, 196, 255), anchor="ms",
                               stroke_width=max(1, int(2 * sc)), stroke_fill=(20, 18, 16, 200))
        img.alpha_composite(L)

    # ------------------------------------------------------------ frame
    def frame(self, t):
        settled = t >= self._settle_time()
        if settled and self.route_px and not hasattr(self, "baked"):
            self._bake()
        src = self.baked if (settled and self.route_px) else self.base
        coeffs, project = self._view(t)
        img = src.transform((self.W, self.H), Image.PERSPECTIVE, coeffs, Image.BILINEAR,
                            fillcolor=(30, 25, 20)).convert("RGBA")
        # route draws itself during the reveal
        if self.route_px and not settled:
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            prog = ease_out(t / max(0.3, self.reveal_end))
            for dense, seg, arrow in self.route_px:
                L = seg[-1] * prog
                pts = []
                scs = []
                for p, l in zip(dense, seg):
                    if l > L:
                        break
                    pr = project(*p)
                    if pr:
                        pts.append((pr[0], pr[1]))
                        scs.append(pr[2])
                if len(pts) > 1:
                    w = max(3, int(5.5 * self.u * sum(scs) / len(scs)))
                    self._draw_route(d, pts, w, arrow and prog > 0.98)
            img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.7)))
        self._draw_pillars(img, t, project)
        # markers + pinned cards stand on the desk (billboards), popping in one by one
        for i, sp in enumerate(self.sprites):
            appear = 0.25 + i * 0.22
            p = ease_out((t - appear) / 0.35)
            if p <= 0:
                continue
            x, y = sp["xy"]
            pr = project(x, y)
            if not pr:
                continue
            hx_, hy_, sc0 = pr
            if sp["card"] is not None:
                cp = ease_out((t - appear - 0.12) / 0.4)
                if cp > 0:
                    card = sp["card"]
                    sc = sc0 * (1.12 - 0.12 * cp)
                    cw, ch = max(2, int(card.width * sc)), max(2, int(card.height * sc))
                    ox, oy = sp["card_off"]
                    ccx, ccy = hx_ + ox * sc0, hy_ + oy * sc0
                    if cw < self.W * 2:
                        c2 = card.resize((cw, ch), Image.BILINEAR)
                        if cp < 1:
                            c2.putalpha(c2.getchannel("A").point(lambda v, cp=cp: int(v * cp)))
                        img.alpha_composite(c2, (int(ccx - cw / 2), int(ccy - ch / 2)))
                        pin = sp["pin"]
                        pw = max(2, int(pin.width * sc0))
                        p2 = pin.resize((pw, pw), Image.BILINEAR)
                        if cp < 1:
                            p2.putalpha(p2.getchannel("A").point(lambda v, cp=cp: int(v * cp)))
                        img.alpha_composite(p2, (int(ccx - pw / 2), int(ccy - ch / 2 - pw * 0.05)))
            hx = sp["hex"]
            sc = sc0 * (0.6 + 0.4 * p) * (1 + 0.15 * math.sin(math.pi * clamp(p)))
            hw = max(2, int(hx.width * sc))
            h2 = hx.resize((hw, hw), Image.BILINEAR)
            if p < 1:
                h2.putalpha(h2.getchannel("A").point(lambda v, p=p: int(v * p)))
            img.alpha_composite(h2, (int(hx_ - hw / 2), int(hy_ - hw / 2)))
        return img.convert("RGB")
