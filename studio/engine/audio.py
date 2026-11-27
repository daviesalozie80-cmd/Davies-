"""Sound: voiceover + generated music bed + sound effects, mixed and
loudness-normalised to YouTube's -14 LUFS.

Music and effects are synthesised here, so there is nothing to license and
no copyright claims. You can also pass your own music file.
"""
import subprocess
import wave

import numpy as np
from scipy.signal import lfilter

from .align import load_audio

SR = 48000

# chord roots (Hz) for moods; each chord lasts 8 s and crossfades
MOODS = {
    "tense": [(55.0, [1, 1.19, 1.5]), (43.65, [1, 1.26, 1.5]), (48.99, [1, 1.19, 1.5]), (41.2, [1, 1.26, 1.5])],
    "calm": [(65.41, [1, 1.26, 1.5, 1.89]), (49.0, [1, 1.26, 1.5, 1.89]), (55.0, [1, 1.19, 1.5, 1.78]),
             (43.65, [1, 1.26, 1.5, 1.89])],
    "dark": [(41.2, [1, 1.19, 1.5]), (38.89, [1, 1.19, 1.41]), (41.2, [1, 1.19, 1.5]), (36.71, [1, 1.26, 1.5])],
}


def _lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def _pad_chord(root, ratios, dur, seed):
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(seed)
    sig = np.zeros_like(t)
    for r in ratios:
        for oct_ in (1, 2):
            f = root * r * oct_
            for det in (-0.35, 0.0, 0.4):
                ph = rng.uniform(0, 2 * np.pi)
                # soft saw from a few harmonics
                for h in range(1, 6):
                    sig += np.sin(2 * np.pi * (f + det) * h * t + ph * h) / (h ** 1.6) * (0.55 if oct_ == 2 else 1.0)
    sig += 0.6 * np.sin(2 * np.pi * root * 0.5 * t)            # sub
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * t / dur * 1.0 - np.pi / 2)
    return sig * lfo


def music_bed(duration, mood="tense", seed=3):
    chords = MOODS.get(mood, MOODS["tense"])
    seg = 8.0
    xf = 2.0
    n = int(duration * SR) + SR
    out = np.zeros(n)
    cache = {}
    t0 = 0.0
    i = 0
    while t0 < duration + seg:
        root, ratios = chords[i % len(chords)]
        key = i % len(chords)
        if key not in cache:
            cache[key] = _pad_chord(root, ratios, seg + xf, seed + key)
        c = cache[key].copy()
        L = len(c)
        env = np.ones(L)
        k = int(xf * SR)
        env[:k] = np.linspace(0, 1, k)
        env[-k:] = np.linspace(1, 0, k)
        a = int(t0 * SR)
        if a >= n:
            break
        b = min(n, a + L)
        out[a:b] += (c * env)[: b - a]
        t0 += seg
        i += 1
    out = _lowpass(out, 900)
    # slow, quiet noise texture ("air")
    rng = np.random.default_rng(seed)
    air = _lowpass(rng.standard_normal(n) * 0.5, 2500) * 0.05
    out = out[: int(duration * SR)] + air[: int(duration * SR)]
    out /= np.max(np.abs(out)) + 1e-9
    return out


# ------------------------------------------------------------------ sound effects
def sfx(kind, seed=0):
    rng = np.random.default_rng(seed)
    if kind == "whoosh":
        d = 0.7
        t = np.arange(int(d * SR)) / SR
        n = rng.standard_normal(len(t))
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
        cut = 300 + 3000 * np.sin(np.pi * t / d)
        y = np.zeros_like(n)
        zi = np.zeros(1)
        for i in range(0, len(n), 256):
            a = np.exp(-2 * np.pi * cut[i] / SR)
            y[i:i + 256], zi = lfilter([1 - a], [1, -a], n[i:i + 256], zi=zi * 1.0)
        return y * env * 0.5
    if kind in ("impact", "boom"):
        d = 2.2 if kind == "impact" else 1.8
        t = np.arange(int(d * SR)) / SR
        f = 34 + 70 * np.exp(-t * 9)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (2.0 if kind == "impact" else 2.8))
        click = _lowpass(rng.standard_normal(len(t)), 1800) * np.exp(-t * 26) * (1.6 if kind == "impact" else 0.6)
        tail = _lowpass(rng.standard_normal(len(t)), 400) * np.exp(-t * 2.2) * 0.5
        return (body + click + tail) * (1.0 if kind == "impact" else 0.75)
    if kind == "hit":
        d = 0.9
        t = np.arange(int(d * SR)) / SR
        f = 55 + 60 * np.exp(-t * 14)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5)
        click = _lowpass(rng.standard_normal(len(t)), 2400) * np.exp(-t * 40) * 0.8
        return (body + click) * 0.7
    if kind == "paper":
        d = 0.6
        t = np.arange(int(d * SR)) / SR
        n = rng.standard_normal(len(t))
        crackle = (rng.random(len(t)) > 0.985) * rng.standard_normal(len(t)) * 2
        env = np.exp(-((t - 0.18) / 0.12) ** 2)
        return (n - _lowpass(n, 1500) + crackle) * env * 0.25
    if kind == "stamp":
        d = 0.5
        t = np.arange(int(d * SR)) / SR
        body = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30)
        click = rng.standard_normal(len(t)) * np.exp(-t * 60)
        return (body + click * 0.6) * 0.8
    if kind == "tick":
        d = 0.05
        t = np.arange(int(d * SR)) / SR
        return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 120) * 0.3
    return np.zeros(1)


SFX_GAIN = {"whoosh": 0.22, "impact": 0.55, "boom": 0.42, "hit": 0.34, "paper": 0.3, "stamp": 0.45, "tick": 0.2}


def _env_follow(x, win):
    k = np.ones(win) / win
    return np.sqrt(np.convolve(x ** 2, k, mode="same"))


def mix(voice_path, duration, events, out_wav, mood="tense", music_path=None, music_level=0.16, sfx_level=1.0):
    v = load_audio(voice_path, SR, 1).astype(np.float64)
    n = int(duration * SR)
    voice = np.zeros(n)
    voice[: min(n, len(v))] = v[:n]
    if mood == "none" and not music_path:
        music = np.zeros(n)
    elif music_path:
        m = load_audio(music_path, SR, 1).astype(np.float64)
        reps = int(np.ceil(n / max(len(m), 1)))
        music = np.tile(m, reps)[:n]
        music /= np.max(np.abs(music)) + 1e-9
    else:
        music = music_bed(duration, mood)
    # fade music in over 3 s (as in the reference) and out over the last 4 s
    fi, fo = int(3 * SR), int(4 * SR)
    music[:fi] *= np.linspace(0, 1, fi) ** 2
    music[-fo:] *= np.linspace(1, 0, fo)
    # duck music under the voice
    env = _env_follow(voice[::48], 40)
    env = np.interp(np.arange(n) / 48, np.arange(len(env)), env)
    env /= np.percentile(env, 95) + 1e-9
    duck = 1 - 0.55 * np.clip(env, 0, 1)
    vpk = np.percentile(np.abs(voice), 99.5) + 1e-9
    out = voice / vpk * 0.7 + music * music_level * duck
    fx = np.zeros(n)
    for i, (t, kind) in enumerate(events):
        s = sfx(kind, seed=i)
        a = int(t * SR)
        if a >= n:
            continue
        b = min(n, a + len(s))
        fx[a:b] += s[: b - a] * SFX_GAIN.get(kind, 0.3)
    out += fx * sfx_level
    out /= max(1.0, np.max(np.abs(out)) / 0.98)
    stereo = np.stack([out, out], axis=1)
    pcm = np.int16(np.clip(stereo, -1, 1) * 32767)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def loudnorm_args():
    return ["-af", "loudnorm=I=-14:TP=-1.0:LRA=11"]


def measure(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128", "-f", "null", "-"], stderr=subprocess.PIPE, text=True)
    for line in r.stderr.splitlines()[::-1]:
        if line.strip().startswith("I:"):
            return line.strip()
    return ""
