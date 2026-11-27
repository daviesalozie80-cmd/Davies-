"""Sync the script to the voiceover.

Finds the pauses in the voice recording and matches them to the sentence
breaks in the script, so every sentence gets a start/end time. No speech
model needed. If `faster-whisper` is installed (and can load a model), it is
used instead for word-accurate timing.
"""
import json
import re
import subprocess

import numpy as np

SR = 16000


def load_audio(path, sr=SR, channels=1):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    return a.reshape(-1, channels) if channels > 1 else a


def split_sentences(script):
    """Spoken sentences only. [Bracketed notes] are ignored. Blank lines and
    sentence punctuation both end a sentence."""
    text = re.sub(r"\[[^\]]*\]", " ", script)
    text = re.sub(r"^\s*#.*$", " ", text, flags=re.M)        # markdown headings
    out = []
    for para in re.split(r"\n\s*\n|\n", text):
        para = " ".join(para.split())
        if not para:
            continue
        parts = re.split(r"(?<=[.!?…])[\"'”’)]?\s+(?=[\"'“‘(]?[A-Z0-9…])", para)
        out += [p.strip() for p in parts if p.strip()]
    return out


def _syllables(word):
    w = word.lower()
    digits = re.sub(r"\D", "", w)
    if digits:
        return 1.6 * len(digits) + 1
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def weight(sentence):
    words = re.findall(r"[\w'%$€£₦,.-]+", sentence)
    return sum(_syllables(w) for w in words) + 0.5


def find_pauses(audio, hop=0.02, min_len=0.16):
    h = int(SR * hop)
    n = len(audio) // h
    frames = audio[: n * h].reshape(n, h)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    p10, p90 = np.percentile(db, 10), np.percentile(db, 92)
    thr = p10 + 0.32 * (p90 - p10)
    silent = db < thr
    voiced = np.where(~silent)[0]
    if len(voiced) == 0:
        return [], 0.0, len(audio) / SR
    first, last = voiced[0] * hop, (voiced[-1] + 1) * hop
    gaps = []
    i = voiced[0]
    while i <= voiced[-1]:
        if silent[i]:
            j = i
            while j <= voiced[-1] and silent[j]:
                j += 1
            s, e = i * hop, j * hop
            if e - s >= min_len:
                gaps.append({"start": s, "end": e, "mid": (s + e) / 2, "len": e - s})
            i = j
        else:
            i += 1
    return gaps, first, last


def align(script, audio_path):
    sents = split_sentences(script)
    if not sents:
        raise ValueError("Script has no sentences")
    audio = load_audio(audio_path)
    total = len(audio) / SR
    try:
        return _align_whisper(sents, audio_path, total)
    except Exception:
        pass
    gaps, first, last = find_pauses(audio)
    N = len(sents)
    w = np.array([weight(s) for s in sents], dtype=np.float64)
    cum = np.cumsum(w) / w.sum()
    span = last - first
    expected = first + cum[:-1] * span                     # expected boundary times
    M = len(gaps)
    INF = 1e18
    sigma = max(0.6, span / N * 0.6)
    virt = 9.0
    # dp[k][j]: best cost with k boundaries placed using first j gaps
    dp = np.full((N, M + 1), INF)
    back = np.zeros((N, M + 1, 2), dtype=np.int64)
    dp[0, :] = 0.0
    for k in range(1, N):
        E = expected[k - 1]
        for j in range(0, M + 1):
            best, arg = INF, (k, j)
            # boundary k placed on gap j-1
            if j >= 1 and dp[k - 1, j - 1] < INF:
                g = gaps[j - 1]
                c = dp[k - 1, j - 1] + ((g["mid"] - E) / sigma) ** 2 - min(g["len"], 1.2) * 2.2
                if c < best:
                    best, arg = c, (k - 1, j - 1)
            # gap j-1 skipped
            if j >= 1 and dp[k, j - 1] < best:
                best, arg = dp[k, j - 1], (-1, j - 1)
            # boundary placed without a gap (no clear pause)
            if dp[k - 1, j] + virt < best:
                best, arg = dp[k - 1, j] + virt, (-(k - 1) - 2, j)
            dp[k, j] = best
            back[k, j] = arg
    # backtrack
    bounds = [None] * (N - 1)
    k, j = N - 1, M
    while k > 0:
        pk, pj = back[k, j]
        if pk == -1:
            j = pj
            continue
        if pk <= -2:
            bounds[k - 1] = ("virtual", expected[k - 1])
            k = -pk - 2
            continue
        g = gaps[pj]
        bounds[k - 1] = ("gap", g)
        k, j = pk, pj
    out = []
    starts, ends, cuts = [first], [], [0.0]
    for b in bounds:
        if b[0] == "gap":
            g = b[1]
            ends.append(g["start"])
            starts.append(g["end"])
            cuts.append(g["mid"])
        else:
            ends.append(b[1])
            starts.append(b[1])
            cuts.append(b[1])
    ends.append(last)
    for i, s in enumerate(sents):
        out.append({"i": i, "text": s, "start": round(starts[i], 3), "end": round(ends[i], 3),
                    "cut": round(cuts[i], 3)})
    return {"duration": round(total, 3), "method": "pauses", "sentences": out}


def _align_whisper(sents, audio_path, total):
    from faster_whisper import WhisperModel  # optional dependency
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio_path, word_timestamps=True)
    words = [w for s in segs for w in (s.words or [])]
    if not words:
        raise RuntimeError("no words")
    out, wi = [], 0
    for i, s in enumerate(sents):
        n = max(1, len(s.split()))
        chunk = words[wi: wi + n] or words[-1:]
        wi += n
        out.append({"i": i, "text": s, "start": round(chunk[0].start, 3), "end": round(chunk[-1].end, 3)})
    for i, o in enumerate(out):
        o["cut"] = 0.0 if i == 0 else round((out[i - 1]["end"] + o["start"]) / 2, 3)
    return {"duration": round(total, 3), "method": "whisper", "sentences": out}


def save(timeline, path):
    with open(path, "w") as fh:
        json.dump(timeline, fh, indent=1, ensure_ascii=False)
