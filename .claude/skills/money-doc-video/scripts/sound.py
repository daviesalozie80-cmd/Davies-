"""Procedural sound design engine: mood beds (music) + cinematic sound effects, all synthesised.
Everything is in D minor / F major so the parts sit together when joined."""
import os
import numpy as np, wave, re
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(11)

def hz(n):
    m = re.match(r'([A-G])([#b]?)(-?\d)', n)
    k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m.group(1)] + {'#': 1, 'b': -1, '': 0}[m.group(2)]
    return 440 * 2 ** ((k - 9) / 12 + int(m.group(3)) - 4)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def tt(d): return np.arange(int(d * SR)) / SR
def fade(x, a=.01, r=.05):
    n = len(x); ka, kr = min(n, int(a * SR)), min(n, int(r * SR))
    e = np.ones(n); e[:ka] = np.linspace(0, 1, ka) if ka else 1; e[n - kr:] = np.linspace(1, 0, kr) if kr else 1
    return x * (e if x.ndim == 1 else e[:, None])
def st(x, pan=0.0):
    if x.ndim == 2: return x
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l * 1.414, x * r * 1.414], 1)
def norm(x, p=1.0): m = np.abs(x).max(); return x / m * p if m > 0 else x

# ---------------- instruments ----------------
def saw(f, d, harm=10, roll=1.0, ph=None):
    t = tt(d); y = np.zeros_like(t)
    for k in range(1, min(harm, int(16000 / f)) + 1):
        y += np.sin(2 * np.pi * k * f * t + (rng.uniform(0, 6.28) if ph is None else ph * k)) / k ** roll
    return y

def pad_chord(notes, d, bright=6, att=1.2, rel=1.5, trem=0.0):
    t = tt(d); L = np.zeros_like(t); R = np.zeros_like(t)
    for n in notes:
        f = hz(n) if isinstance(n, str) else n
        for c, out in ((-7, L), (7, R)):
            out += saw(f * 2 ** (c / 1200), d, bright, 1.3) + .6 * saw(f * 2 ** (-c / 2400), d, bright, 1.5)
    env = np.clip(t / att, 0, 1) * np.clip((d - t) / rel, 0, 1)
    env *= 1 + .15 * np.sin(2 * np.pi * .13 * t + rng.uniform(0, 6))
    if trem: env *= .65 + .35 * np.sin(2 * np.pi * trem * t) ** 2
    y = np.stack([L * env, R * env], 1)
    return lp(y, 2200) / (len(notes) * 2.5)

def prog(chords, step, d, **kw):
    """chord progression looped over d seconds, overlapping crossfades"""
    out = np.zeros((int(d * SR) + SR, 2)); i = 0; t0 = 0.0
    while t0 < d:
        seg = pad_chord(chords[i % len(chords)], step + 1.6, **kw)
        k = int(t0 * SR); m = min(len(seg), len(out) - k); out[k:k + m] += seg[:m]
        t0 += step; i += 1
    return out[:int(d * SR)]

def pluck(f, d=.45, bright=8, decay=7.0):
    t = tt(d); y = np.zeros_like(t)
    for k in range(1, min(bright, int(15000 / f)) + 1):
        y += np.sin(2 * np.pi * k * f * t) / k * np.exp(-t * decay * (1 + .45 * k))
    return fade(y, .002, .03)

def piano(f, d=3.5, vel=1.0):
    t = tt(d); y = np.zeros_like(t); B = .00035
    for k in range(1, 11):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 15000: break
        a = vel ** (1 + .15 * k) / k ** 1.25 * np.exp(-t * (.55 + .3 * k))
        y += a * (np.sin(2 * np.pi * fk * t) + .5 * np.sin(2 * np.pi * (fk + .35) * t))
    y += lp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 60) * .08 * vel
    return fade(y, .003, .3) * .5

def bell(f, d=5.0):
    t = tt(d); y = np.zeros_like(t)
    for r_, a, dc in ((1, 1, 1.0), (2.0, .55, 1.4), (2.76, .45, 2.0), (4.07, .3, 2.8), (5.4, .22, 3.5), (6.8, .12, 4.5)):
        y += a * np.sin(2 * np.pi * f * r_ * t) * np.exp(-t * dc)
    return fade(y, .002, .5) * .35

def boom(g=1.0, f0=90, f1=36, d=2.5):
    t = tt(d); f = (f0 - f1) * np.exp(-t * 4) + f1
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.7)
    y += lp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 35) * .35
    return fade(y, .001, .2) * g

def braam(root='D1', d=3.2, g=1.0):
    t = tt(d); f = hz(root); y = np.zeros_like(t)
    for m, a in ((1, 1), (1.5, .6), (2, .7), (3, .35), (4, .25)):
        y += a * saw(f * m * (1 + rng.uniform(-.002, .002)), d, 14, 1.0)
    y = lp(y, 1400) * (np.clip(t / .05, 0, 1) * np.exp(-t * 1.0))
    return norm(y, .7) * g + boom(.9 * g, 100, 34, d)

def riser(d=2.5, g=1.0):
    t = tt(d); p = t / d
    f = 180 * (8 ** p)
    y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * p ** 2.2
    y *= .7 + .3 * np.sin(2 * np.pi * np.cumsum(4 + 18 * p) / SR)
    nz = hp(rng.normal(0, 1, len(t)), 2500) * p ** 3 * .6
    y = y * .5 + nz
    return st(fade(y, .2, .015) * g * .5)

def swell(d=1.6, g=1.0):
    """reverse-cymbal swell that ends exactly at the hit"""
    t = tt(d); y = hp(rng.normal(0, 1, len(t)), 1500) * (t / d) ** 3
    y = lp(y, 9000)
    return st(fade(y, .1, .01) * g * .5)

def whoosh(d=.8, g=1.0, pan_from=-.7):
    t = tt(d); p = t / d; nz = rng.normal(0, 1, len(t))
    lo, hi = lp(nz, 700), bp(nz, 700, 5000)
    shape = np.sin(np.pi * p) ** 2
    y = (lo * (1 - p) + hi * p) * shape
    pan = pan_from + (-2 * pan_from) * p
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([y * l, y * r], 1) * g * 1.2

def tick(hi=True):
    t = tt(.05); f = 2600 if hi else 1900
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 180) + hp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 400) * .6
    return y * .5

def heart():
    t = tt(.6)
    def th(a): f = 70 * np.exp(-t * 8) + 42; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * a
    y = th(1.0); k = int(.27 * SR); y[k:] += th(.7)[:len(y) - k]
    return lp(y, 300) * 1.4

def ping():
    y = np.zeros(int(.5 * SR))
    for f, at in ((1568, 0), (2093, .08)):
        t = tt(.4); s = (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 14)
        k = int(at * SR); y[k:k + len(s)] += s[:len(y) - k]
    return y * .25

def coin():
    t = tt(.7); y = np.zeros_like(t)
    for f, a, dc in ((3150, 1, 6), (4720, .7, 8), (6050, .5, 10), (8300, .3, 13), (2100, .4, 5)):
        y += a * np.sin(2 * np.pi * f * t) * np.exp(-t * dc)
    y += hp(rng.normal(0, 1, len(t)), 4000) * np.exp(-t * 200) * .5
    return y * .22

def stamp():
    t = tt(.6); f = 85 * np.exp(-t * 12) + 48
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    y += lp(rng.normal(0, 1, len(t)), 1800) * np.exp(-t * 30) * .7
    return y * .9

def crackle(d):
    n = int(d * SR); y = lp(hp(rng.normal(0, 1, n), 400), 5000) * .05
    k = rng.random(n) < 40 / SR
    imp = np.zeros(n); imp[k] = rng.normal(0, 1, k.sum()) * rng.random(k.sum()) ** 2
    y += hp(lp(imp, 6000), 800) * 1.2
    return y * .35

def drone(root, d):
    t = tt(d); f = hz(root); y = np.zeros_like(t)
    for m, a, det in ((1, 1, 0), (1, .8, .25), (1.5, .4, -.2), (2, .35, .15), (.5, .7, 0)):
        y += a * np.sin(2 * np.pi * (f * m + det) * t + rng.uniform(0, 6))
    y *= .75 + .25 * np.sin(2 * np.pi * t / 7.0)
    rum = lp(rng.normal(0, 1, len(t)), 120) * .6
    return st(lp(y, 500) * .5 + rum * .3)

# ---------------- moods (beds) ----------------
DM, BB, FM, CM, AM, GM = ['D3', 'F3', 'A3', 'E4'], ['Bb2', 'D3', 'F3', 'A3'], ['F3', 'A3', 'C4', 'E4'], ['C3', 'E3', 'G3', 'D4'], ['A2', 'E3', 'A3', 'C#4'], ['G2', 'D3', 'G3', 'Bb3']

def seq_plucks(d, bpm, notes, div=2, g=1.0, bright=6, decay=7.0, swing=0.0):
    out = np.zeros(int(d * SR) + SR); step = 60 / bpm / div; i = 0; t0 = 0.0
    while t0 < d:
        n = notes[i % len(notes)]
        if n:
            acc = 1.0 if i % (div * 2) == 0 else .65
            s = pluck(hz(n), .5, bright, decay) * acc
            k = int((t0 + (swing * step if i % 2 else 0)) * SR); out[k:k + len(s)] += s[:len(out) - k]
        t0 += step; i += 1
    return out[:int(d * SR)] * g

def piano_line(d, notes, every, g=1.0, start=.3):
    out = np.zeros(int(d * SR) + 4 * SR); t0 = start; i = 0
    while t0 < d:
        n = notes[i % len(notes)]
        if n:
            s = piano(hz(n), 3.5, .8); k = int(t0 * SR); out[k:k + len(s)] += s[:len(out) - k]
        t0 += every; i += 1
    return out[:int(d * SR)] * g

def mood(name, d, seed=0):
    global rng
    rng = np.random.default_rng(seed + 100)
    if name == 'explain':      # curious, light: soft pad + gentle pluck pattern
        y = prog([DM, BB, FM, CM], 4.0, d, bright=5) * .9
        y += st(seq_plucks(d, 92, ['D4', 'A4', 'F4', 'A4', 'E4', 'A4', 'F4', 'A4'], 2, .22, 5, 9), .3)
        return y * .55
    if name == 'drive':        # momentum: driving 8ths + pad
        y = prog([DM, DM, BB, CM], 2.6, d, bright=6) * .8
        y += st(seq_plucks(d, 112, ['D2', 'D3', 'D2', 'D3', 'D2', 'D3', 'C3', 'D3'], 2, .5, 7, 8))
        y += st(seq_plucks(d, 112, [None, 'A4', None, 'F4', None, 'A4', None, 'G4'], 2, .12, 4, 12), -.4)
        hat = np.zeros(int(d * SR)); step = 60 / 112 / 2
        for k in np.arange(step, d, step * 2): s = tick(True) * .25; i = int(k * SR); hat[i:i + len(s)] += s[:len(hat) - i]
        return (y + st(hat, .2)) * .6
    if name == 'tension':      # suspense: low pulse + tremolo strings + drone
        y = drone('D2', d) * .8
        y += st(seq_plucks(d, 104, ['D2'] * 7 + ['Eb2'], 2, .55, 5, 10))
        y += prog([['D4', 'F4', 'A4'], ['D4', 'F4', 'Bb4'], ['C#4', 'E4', 'A4']], 5.0, d, bright=7, trem=6.5) * .55
        return y * .38
    if name == 'dread':        # danger: dissonant cluster + heartbeat + sub
        y = drone('D1', d) * 1.1
        y += prog([['D3', 'Eb3', 'A3'], ['D3', 'Eb3', 'Ab3']], 6.0, d, bright=5) * .6
        hb = np.zeros(int(d * SR))
        for k in np.arange(.2, d, 60 / 62): s = heart(); i = int(k * SR); hb[i:i + len(s)] += s[:len(hb) - i]
        return (y + st(hb)) * .41
    if name == 'sad':          # emotional: warm pad + sparse piano
        y = prog([DM, BB, FM, ['A2', 'E3', 'A3', 'C#4']], 4.8, d, bright=4) * .8
        y += st(piano_line(d, ['A4', 'F4', 'D5', None, 'F4', 'E4', 'C#5', None], 1.2, .55), -.15)
        return y * .55
    if name == 'hope':         # relief: major pad + rising piano arpeggio
        y = prog([FM, CM, DM, BB], 3.6, d, bright=6) * .85
        y += st(seq_plucks(d, 84, ['F4', 'A4', 'C5', 'A4', 'E4', 'G4', 'C5', 'G4', 'D4', 'F4', 'A4', 'F4', 'D4', 'F4', 'Bb4', 'F4'], 2, .28, 5, 6), .25)
        return y * .77
    if name == 'cold':         # uneasy, quiet: clock + high lonely piano + thin pad
        y = prog([['D3', 'A3', 'E4'], ['Bb2', 'F3', 'D4']], 6.0, d, bright=3) * .6
        ck = np.zeros(int(d * SR))
        for j, k in enumerate(np.arange(.1, d, 1.0)): s = tick(j % 2 == 0) * .55; i = int(k * SR); ck[i:i + len(s)] += s[:len(ck) - i]
        y += st(ck, .35) + st(piano_line(d, ['A5', None, 'F5', None, 'E5', None, 'D5', None], 1.25, .35, 1.0), -.3)
        return y * .55
    if name == 'history':      # old-film feel: sad pad + crackle + piano, a little muffled
        y = prog([DM, ['G2', 'D3', 'G3', 'Bb3'], BB, ['A2', 'E3', 'A3', 'C#4']], 5.0, d, bright=4) * .8
        y += st(piano_line(d, ['D5', 'C5', 'Bb4', 'A4', None, 'F4', 'G4', 'A4'], 1.4, .5), .1)
        y = lp(y, 3500) + st(crackle(d)) * .9
        return y * .55
    if name == 'soft':         # very quiet bed (under quotes / real voices)
        return prog([DM, BB], 6.0, d, bright=3) * .28
    return np.zeros((int(d * SR), 2))

# ---------------- reverb + build ----------------
def reverb(x, rt=2.2, wet=1.0):
    n = int(rt * SR); t = np.arange(n) / SR
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 6.9 / rt)[:, None]
    ir = lp(ir, 6000); ir[:int(.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1) * wet

EV = {'boom': lambda g=1: st(boom(g)), 'impact': lambda g=1: st(boom(g, 110, 38, 2.8)) + swell_tail(g),
      'braam': lambda g=1, root='D1': st(braam(root, 3.2, g)), 'whoosh': lambda g=1, pan=-.7: whoosh(.8, g, pan),
      'tick': lambda g=1: st(tick() * g), 'ping': lambda g=1, pan=0: st(ping() * g, pan), 'coin': lambda g=1: st(coin() * g, .2),
      'stamp': lambda g=1: st(stamp() * g), 'bell': lambda g=1, note='A5': st(bell(hz(note)) * g, .1),
      'piano': lambda g=1, note='D4': st(piano(hz(note), 4.0) * g), 'heart': lambda g=1: st(heart() * g)}
def swell_tail(g): t = tt(2.8); y = lp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 3) * .15 * g; return st(y)

def build(T, sections, events, out, risers=(), swells=(), ticks=(), crackles=(), master=1.0, seed=0):
    """sections: (t0, t1, mood, gain) in video seconds; events: (t, kind, gain, kwargs)"""
    global rng
    n = int(T * SR); bed = np.zeros((n, 2)); fx = np.zeros((n, 2)); send = np.zeros((n, 2))
    XF = 1.2
    for i, (a, b, m, g) in enumerate(sections):
        a0 = max(0, a - XF / 2); d = min(T, b + XF / 2) - a0
        if d <= 0 or m == 'silence': continue
        y = mood(m, d, seed + i) * g
        e = np.clip(np.arange(len(y)) / SR / XF, 0, 1) * np.clip((d - np.arange(len(y)) / SR) / XF, 0, 1)
        y *= e[:, None]; k = int(a0 * SR); m_ = min(len(y), n - k); bed[k:k + m_] += y[:m_]
    rng = np.random.default_rng(seed + 7)
    def place(buf, y, t):
        k = int(t * SR)
        if k < 0: y = y[-k:]; k = 0
        m_ = min(len(y), n - k)
        if m_ > 0: buf[k:k + m_] += y[:m_]
    for ev in events:
        t, kind, g = ev[:3]; kw = ev[3] if len(ev) > 3 else {}
        y = EV[kind](g, **kw); place(fx, y, t)
        if kind in ('impact', 'braam', 'bell', 'piano', 'boom', 'stamp', 'coin', 'ping'): place(send, y * .5, t)
    for t, d, g in risers: y = riser(d, g); place(fx, y, t - d); place(send, y * .4, t - d)
    for t, d, g in swells: y = swell(d, g); place(fx, y, t - d)
    for a, b, bpm, g in ticks:
        for j, k in enumerate(np.arange(a, b, 60 / bpm)): place(fx, st(tick(j % 2 == 0) * g, .3), k)
    for a, b, g in crackles: place(fx, st(crackle(b - a) * g), a)
    bed = hp(bed, 55, 2)
    bed = bed - .45 * bp(bed, 180, 1500)          # make room for the narrator's voice
    bed_v = bed + reverb(bed * .35, 2.6) * .6
    fx_v = fx + reverb(send, 2.2) * .5
    mix = bed_v * .55 + fx_v * .7
    mix *= master
    pk = np.abs(mix).max()
    if pk > .95: mix = np.tanh(mix / pk * 1.2) * .95 / np.tanh(1.2)
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
    return mix
