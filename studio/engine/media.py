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

    def frame(self, t):
        a, b = self.move
        p = ease_io(t / max(self.dur, 0.1)) * 0.5 + 0.5 * (t / max(self.dur, 0.1))
        cx, cy, z = (lerp(a[i], b[i], p) for i in range(3))
        src = self._video_frame(t) if self.is_video else self.src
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
