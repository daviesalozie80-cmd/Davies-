#!/usr/bin/env python3
"""Render any part in the Long Lens style: camera-glide transitions between canvas scenes + light grain.
usage: ll_render.py part out.mp4 [--preview T1,T2]   part = opening|ch1..ch6|end"""
import sys, importlib, subprocess, math
import numpy as np
from PIL import Image, ImageDraw
part, out = sys.argv[1], sys.argv[2]
PV = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')] if '--preview' in sys.argv else None
sys.argv = [sys.argv[0], 'x']
import render as R
W, H, FPS = R.W, R.H, R.FPS
if part == 'opening':
    M = R; frame = lambda T, st: R.frame_at(T, st, nocap=True)
    bounds = sorted(a for a, b, fn in R.SC)[1:]; TOTAL = R.TOTAL
else:
    M = importlib.import_module(part); frame = M.frame_at
    bounds = sorted(M.to_new(a) for a, b, fn in M.SC); bounds = [b for b in bounds if 0.2 < b < M.TOTAL - 0.5]; TOTAL = M.TOTAL
D, GAP = 0.5, 160
BGs = np.asarray(R.bg_glow().resize((192, 108))).astype(np.int16)
def canvas(img):
    a = np.asarray(img.resize((192, 108))).astype(np.int16)
    return (np.abs(a - BGs).sum(2) < 36).mean() > 0.75
def classify():
    g = {}
    for b in bounds:
        A = frame(b - 1 / FPS, {}); B0 = frame(b + 1 / FPS, {}); Bm = frame(min(b + 0.7, TOTAL - .1), {})
        diff = np.abs(np.asarray(A.resize((192, 108))).astype(int) - np.asarray(B0.resize((192, 108))).astype(int)).mean()
        g[b] = canvas(A) and canvas(Bm) and diff > 4
    return g
rng = np.random.default_rng(1)
def grain(f, amt=3.0):
    n = rng.normal(0, amt, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return Image.fromarray(np.clip(np.asarray(f).astype(np.float32) + n, 0, 255).astype(np.uint8))
BGI = np.asarray(R.bg_glow())
def glide(prev, cur, p, v):
    shift = int(p * (W + GAP))
    bg = np.roll(BGI, -(shift % 300), axis=1).copy()
    canvas_ = Image.fromarray(bg)
    canvas_.paste(prev, (-shift, 0)); canvas_.paste(cur, (W + GAP - shift, 0))
    d = ImageDraw.Draw(canvas_, 'RGBA')
    x0, x1 = W - shift - 30, W + GAP - shift + 30
    d.line((x0, H / 2, x1, H / 2), fill=R.GOLD + (255,), width=4)
    a = np.asarray(canvas_).astype(np.float32)
    k = min(.5 * v, 90)
    if k > 3:
        acc = a.copy(); n = 6
        for i in range(1, n + 1): acc += np.roll(a, int(k * (i / n - .5)), 1)
        a = acc / (n + 1)
    return Image.fromarray(a.astype(np.uint8))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def run(ts=None):
    G = classify(); print(part, 'glides', sum(G.values()), 'of', len(G), flush=True)
    n = int(round(TOTAL * FPS))
    if ts is None:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    st = {}; last = None; held = None; hb = None
    idx = range(n) if ts is None else sorted(set(int(round(t * FPS)) for t in ts))
    for i in idx:
        T = i / FPS
        f = frame(T, st)
        for b in bounds:
            if b <= T < b + D and G.get(b):
                if hb != b: held, hb = (last if last is not None else f), b
                q = (T - b) / D; pq = ease(q); v = (ease(q + 1 / FPS / D) - pq) * (W + GAP)
                f = glide(held, f, pq, v); break
        else:
            pass
        if hb is None or not (hb <= T < hb + D): last = f
        f = grain(f)
        if ts is None: p.stdin.write(f.tobytes())
        else: f.save(f'{out}_{T:07.2f}.jpg', quality=85)
        if i % 900 == 0: print(part, f'{T:.0f}s', flush=True)
    if ts is None: p.stdin.close(); p.wait()
    print(part, 'done', TOTAL)

if __name__ == '__main__':
    run(PV)
