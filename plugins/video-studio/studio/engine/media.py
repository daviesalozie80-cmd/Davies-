"""Your own footage and photos: slow Ken-Burns move, house grade,
optional black-and-white 'archive' treatment, and the flash-burst montage."""
import os
import subprocess

import numpy as np
from PIL import Image

from .style import FPS, cover, ease_io, lerp

MOVES = {
    "in": ((0.5, 0.5, 1.0), (0.5, 0.5, 1.12)),
    "out": ((0.5, 0.5, 1.12), (0.5, 0.5, 1.0)),
    "left": ((0.56, 0.5, 1.12), (0.44, 0.5, 1.12)),
    "right": ((0.44, 0.5, 1.12), (0.56, 0.5, 1.12)),
    "up": ((0.5, 0.56, 1.12), (0.5, 0.44, 1.12)),
    "down": ((0.5, 0.44, 1.12), (0.5, 0.56, 1.12)),
}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}


def _path(media_dir, f):
    return f if os.path.isabs(f) else os.path.join(media_dir, f)


class MediaScene:
    def __init__(self, spec, dur, W, H, media_dir="."):
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        self.archive = bool(spec.get("archive", False))
        self.path = _path(media_dir, spec["file"])
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"Media file not found: {self.path}")
        self.move = MOVES.get(spec.get("move", "in"), MOVES["in"])
        self.sfx = []
        self.is_video = os.path.splitext(self.path)[1].lower() in VIDEO_EXT
        if self.is_video:
            self._open_video()
        else:
            img = Image.open(self.path).convert("RGB")
            self.src = cover(img, int(W * 1.15), int(H * 1.15))
        fgp = spec.get("foreground")
        if fgp:
            fg = Image.open(_path(media_dir, fgp)).convert("RGBA")
            self.fg = cover(fg, int(W * 1.1), int(H * 1.1))

    def _open_video(self):
        bw, bh = int(self.W * 1.15) // 2 * 2, int(self.H * 1.15) // 2 * 2
        start = float(self.spec.get("start", 0))
        cmd = ["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(start), "-i", self.path,
               "-vf", f"fps={FPS},scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh}",
               "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.vsize = (bw, bh)
        self.last = None
        self.frames_read = 0

    def _video_frame(self, t):
        want = int(t * FPS)
        bw, bh = self.vsize
        n = bw * bh * 3
        while self.frames_read <= want:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                break
            self.last = Image.frombuffer("RGB", (bw, bh), buf, "raw", "RGB", 0, 1)
            self.frames_read += 1
        return self.last if self.last is not None else Image.new("RGB", (bw, bh))

    def _parallax(self, src, cx, cy, z):
        """2.5D: treat the bottom of the picture as near and the top as far, so a
        camera push/pan moves the foreground more than the background (fake depth)."""
        W, H = self.W, self.H
        sw, sh = src.size
        NX, NY = 12, 9
        strength = float(self.spec.get("depth", 1.0))

        def srcpt(u, v):
            nx, ny = u / W - 0.5, v / H - 0.5
            dpt = (v / H) ** 1.3
            ze = 1 + (z - 1) * (0.3 + 1.4 * dpt * strength)
            px = (cx - 0.5) * (0.35 + 1.3 * dpt * strength)
            py = (cy - 0.5) * (0.35 + 1.3 * dpt * strength)
            sx = (0.5 + px + nx / (1.15 * ze)) * sw
            sy = (0.5 + py + ny / (1.15 * ze)) * sh
            return min(max(sx, 0), sw - 1), min(max(sy, 0), sh - 1)
        mesh = []
        for j in range(NY):
            for i in range(NX):
                x0, x1 = W * i / NX, W * (i + 1) / NX
                y0, y1 = H * j / NY, H * (j + 1) / NY
                quad = srcpt(x0, y0) + srcpt(x0, y1) + srcpt(x1, y1) + srcpt(x1, y0)
                mesh.append(((int(x0), int(y0), int(round(x1)), int(round(y1))), quad))
        img = src.transform((W, H), Image.MESH, mesh, Image.BILINEAR)
        fg = getattr(self, "fg", None)
        if fg is not None:
            k = 1 + (z - 1) * 2.2
            fw, fh = int(W * 1.1 * k), int(H * 1.1 * k)
            f2 = fg.resize((fw, fh), Image.BILINEAR)
            ox = int(W / 2 - fw / 2 - (cx - 0.5) * W * 1.6)
            oy = int(H / 2 - fh / 2 - (cy - 0.5) * H * 1.6)
            img.paste(f2, (ox, oy), f2)
        return img

    def frame(self, t):
        a, b = self.move
        p = ease_io(t / max(self.dur, 0.1)) * 0.5 + 0.5 * (t / max(self.dur, 0.1))
        cx, cy, z = (lerp(a[i], b[i], p) for i in range(3))
        src = self._video_frame(t) if self.is_video else self.src
        if self.spec.get("parallax"):
            return self._parallax(src, cx, cy, z)
        sw, sh = src.size
        vw = min(sw, sw / z)
        vh = min(sh, vw * self.H / self.W)
        x0 = min(max(cx * sw - vw / 2, 0), sw - vw)
        y0 = min(max(cy * sh - vh / 2, 0), sh - vh)
        return src.resize((self.W, self.H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))

    def close(self):
        if self.is_video and self.proc:
            self.proc.kill()


class FlashScene:
    """Burst of quick shots (0.5-0.7 s each) with an impact on every cut."""

    def __init__(self, spec, dur, W, H, media_dir=".", factory=None):
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        items = spec.get("items", [])
        if not items:
            raise ValueError("flash needs items")
        self.each = float(spec.get("each", dur / len(items)))
        self.subs = []
        for i, it in enumerate(items):
            d = self.each if i < len(items) - 1 else max(self.each, dur - self.each * (len(items) - 1))
            self.subs.append((i * self.each, d, factory(it, d * 1.6, W, H, media_dir)))
        self.sfx = [(st, "impact" if i == 0 else "hit") for i, (st, _, _) in enumerate(self.subs)]
        self.archive = False

    def current(self, t):
        cur = self.subs[0]
        for sub in self.subs:
            if t >= sub[0]:
                cur = sub
        return cur

    def frame(self, t):
        st, d, sc = self.current(t)
        lt = t - st
        img = sc.frame(lt + d * 0.3)
        # quick punch-in on each cut
        z = 1.06 - 0.06 * min(1.0, lt / 0.25)
        if z > 1.001:
            w, h = img.size
            vw, vh = w / z, h / z
            img = img.resize((w, h), Image.BILINEAR, box=((w - vw) / 2, (h - vh) / 2, (w + vw) / 2, (h + vh) / 2))
        self.archive = getattr(sc, "archive", False)
        return img

    def is_archive(self, t):
        return getattr(self.current(t)[2], "archive", False)

    def close(self):
        for _, _, sc in self.subs:
            if hasattr(sc, "close"):
                sc.close()


STYLES = {
    "3d": ("Realistic 3D CGI animation, Unreal Engine 5 cinematic, high-end video-game cutscene look, "
           "detailed 3D character model with realistic human proportions and skin shading, "
           "fully 3D-rendered environment, soft natural lighting that matches the setting, gentle volumetric light, cinematic camera, "
           "shallow depth of field, slightly muted natural colours, clearly a 3D render, not live action, "
           "16:9, no text, no logos, no subtitles, no watermark."),
    "realistic": ("Cinematic documentary shot, photorealistic, natural light, muted desaturated colours, "
                  "subtle 35mm film grain, shallow depth of field, slow camera movement, 16:9, "
                  "no text, no logos, no subtitles, no watermark."),
}
STYLE_SUFFIX = STYLES["3d"]


def style_suffix(style=None):
    return STYLES.get((style or "3d").lower(), STYLES["3d"])


def character_prompt(spec, characters, style=None, still=False):
    """Build the AI-video prompt for a character shot. Re-uses the exact
    character description every time so the person stays consistent."""
    who = spec.get("character")
    desc = characters.get(who, who or "") if isinstance(characters, dict) else (who or "")
    parts = []
    cap = lambda x: x[:1].upper() + x[1:] if x else x
    if spec.get("shot"):
        shot = spec["shot"].rstrip(".")
        if still:   # a single frame: keep the framing, drop the camera move
            shot = shot.split(",")[0]
        parts.append(shot + ".")
    if desc:
        parts.append(cap(desc.rstrip(".")) + ".")
    if spec.get("action"):
        parts.append("The character " + spec["action"].rstrip(".") + "." if not spec["action"][:1].isupper() else spec["action"].rstrip(".") + ".")
    if spec.get("setting"):
        parts.append("Setting: " + spec["setting"].rstrip(".") + ".")
    suffix = style_suffix(style)
    if still:
        suffix = suffix.replace("16:9,", "16:9 still image,")
    parts.append(suffix)
    return " ".join(parts)


def shot_filename(spec):
    return spec.get("file") or f"shot_{int(spec.get('_shot', spec.get('_index', 0))):02d}.mp4"


class CharacterScene:
    """An AI-generated character clip. If the clip isn't in media/ yet, a
    storyboard card with the prompt is shown so drafts still render."""

    def __init__(self, spec, dur, W, H, media_dir="."):
        import os
        self.spec, self.dur, self.W, self.H = spec, dur, W, H
        self.archive = bool(spec.get("archive", False))
        name = shot_filename(spec)
        found = None
        base = os.path.splitext(name)[0]
        for ext in ("", ".mp4", ".mov", ".webm", ".m4v", ".png", ".jpg", ".jpeg", ".webp"):
            cand = os.path.join(media_dir, base + ext) if ext else os.path.join(media_dir, name)
            if os.path.exists(cand):
                found = cand
                break
        self.sfx = []
        if found:
            m = dict(spec)
            m["file"] = found
            m.setdefault("move", "in")
            self.inner = MediaScene(m, dur, W, H, media_dir)
        else:
            self.inner = None
            self.missing = name

    def frame(self, t):
        if self.inner:
            return self.inner.frame(t)
        from PIL import ImageDraw
        from .cards import dark_background
        from .style import AMBER, OFFWHITE, font, wrap
        if not hasattr(self, "_card"):
            W, H = self.W, self.H
            s = W / 1920
            img = dark_background(W, H, seed=21)
            d = ImageDraw.Draw(img)
            d.rectangle((60 * s, 60 * s, W - 60 * s, H - 60 * s), outline=(90, 86, 80), width=max(1, int(3 * s)))
            d.text((110 * s, 150 * s), f"AI CHARACTER SHOT  \u2192  media/{self.missing}", font=font("sans", 34 * s, 800),
                   fill=AMBER)
            prompt = self.spec.get("_prompt", "")
            y = 230 * s
            for line in wrap(prompt, font("sans", 30 * s, 500), W - 240 * s)[:14]:
                d.text((110 * s, y), line, font=font("sans", 30 * s, 500), fill=OFFWHITE)
                y += 44 * s
            self._card = img
        return self._card

    def close(self):
        if self.inner:
            self.inner.close()
