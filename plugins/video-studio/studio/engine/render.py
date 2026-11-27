"""Turns a scene plan + voiceover into the finished video.

  timeline.json  (from align)  -> when each sentence is spoken
  plan.json      (scene list)  -> what is on screen for each sentence
  ------------------------------------------------------------------
  every scene rendered in parallel -> graded -> joined -> music/SFX mixed
  -> loudness -14 LUFS -> final MP4 (1080p30, H.264 + AAC)
"""
import json
import os
import shutil
import subprocess
import tempfile
from multiprocessing import Pool

from PIL import Image, ImageDraw

from . import audio
from .cards import (ChapterScene, DocumentScene, EndScene, NumberScene, QuoteScene, TextScene, TitleScene,
                    VersusScene)
from .chart import ChartScene
from .mapscene import MapScene
from .globe import GlobeScene
from .media import CharacterScene, FlashScene, MediaScene, character_prompt
from .style import FPS, OFFWHITE, Grader, blur_reveal, clamp, font, reveal_curve

TYPES = {
    "map": MapScene, "number": NumberScene, "chart": ChartScene, "document": DocumentScene,
    "chapter": ChapterScene, "text": TextScene, "quote": QuoteScene, "versus": VersusScene,
    "title": TitleScene, "end": EndScene, "media": MediaScene, "flash": FlashScene,
    "globe": GlobeScene, "character": CharacterScene,
}


def prepare(plan):
    """Give every scene its index and build AI prompts for character shots."""
    chars = plan.get("characters", {})
    out = []
    shot = 0
    for i, sc in enumerate(plan["scenes"]):
        sc = dict(sc)
        sc["_index"] = i
        if sc.get("type") == "character":
            shot += 1
            sc["_shot"] = shot
            sc["_prompt"] = character_prompt(sc, chars, plan.get("character_style"))
        out.append(sc)
    return out
DISSOLVE_FRAMES = 6


def build(spec, dur, W, H, media_dir):
    kind = spec.get("type")
    if kind not in TYPES:
        raise ValueError(f"Unknown scene type {kind!r}. Use one of: {', '.join(TYPES)}")
    cls = TYPES[kind]
    if cls is FlashScene:
        return FlashScene(spec, dur, W, H, media_dir, factory=build)
    sc = cls(spec, dur, W, H, media_dir)
    if kind == "document" and spec.get("stamp"):
        sc.sfx = list(sc.sfx) + [(1.2, "stamp")]
    return sc


# ------------------------------------------------------------------ timing
def schedule(plan, timeline):
    sents = timeline["sentences"]
    total = timeline["duration"] + float(plan.get("tail", 1.2))
    starts = []
    for i, sc in enumerate(plan["scenes"]):
        if i == 0:
            starts.append(0.0)
            continue
        if "at" in sc:
            t = float(sc["at"])
        else:
            k = int(sc.get("from", 0))
            if not 0 <= k < len(sents):
                raise ValueError(f"Scene {i}: 'from' {k} is outside the script (0-{len(sents) - 1})")
            t = sents[k]["cut"] + float(sc.get("offset", 0.0))
        starts.append(t)
    for i in range(1, len(starts)):
        if starts[i] <= starts[i - 1] + 0.3:
            raise ValueError(f"Scene {i} starts at {starts[i]:.2f}s, not after scene {i - 1} ({starts[i - 1]:.2f}s). "
                             "Scenes must be in time order and at least 0.3 s long.")
    fr = [round(s * FPS) for s in starts] + [round(total * FPS)]
    return [(fr[i], fr[i + 1] - fr[i]) for i in range(len(starts))], total


# ------------------------------------------------------------------ overlays
def caption_layer(text, W, H, p):
    """Small lower-left caption with blur-in/out (the 'Based on a true story' style)."""
    s = W / 1920.0
    f = font("sans", 26 * s, 600)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((64 * s, H - 70 * s), text, font=f, fill=OFFWHITE + (235,), anchor="ls")
    return blur_reveal(L, p, 10)


def scene_frame(sc, spec, t, dur, W, H):
    img = sc.frame(t)
    cap = spec.get("caption")
    if cap:
        p = reveal_curve(t, dur, 0.5, 0.4, delay=0.5)
        if p > 0:
            img = img.convert("RGBA")
            img.alpha_composite(caption_layer(cap, W, H, p))
            img = img.convert("RGB")
    return img


def _is_archive(sc, t):
    if isinstance(sc, FlashScene):
        return sc.is_archive(t)
    return getattr(sc, "archive", False)


# ------------------------------------------------------------------ workers
def _render_segment(job):
    (idx, spec, prev_spec, f0, nframes, prev_nframes, total_frames, W, H, media_dir, seg_path, crf, preset,
     intro_caption) = job
    dur = nframes / FPS
    sc = build(spec, dur, W, H, media_dir)
    prev = None
    dissolve = spec.get("transition") == "dissolve" and prev_spec is not None
    if dissolve:
        prev = build(prev_spec, prev_nframes / FPS, W, H, media_dir)
    grader = Grader(W, H, seed=idx)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-g", "60",
           seg_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nframes):
        t = i / FPS
        img = scene_frame(sc, spec, t, dur, W, H)
        archive = _is_archive(sc, t)
        if dissolve and i < DISSOLVE_FRAMES:
            pt = prev_nframes / FPS + t
            pimg = scene_frame(prev, prev_spec, pt, prev_nframes / FPS, W, H)
            a = (i + 1) / (DISSOLVE_FRAMES + 1)
            out = Image.blend(grader.apply(pimg, f0 + i, _is_archive(prev, pt)), grader.apply(img, f0 + i, archive), a)
        else:
            out = grader.apply(img, f0 + i, archive)
        g = f0 + i
        # fade up from black at the very start, down to black at the very end
        fade = min(1.0, g / (0.6 * FPS)) if g < 0.6 * FPS else 1.0
        tail = (total_frames - g) / (1.0 * FPS)
        fade = min(fade, clamp(tail))
        if intro_caption and idx == 0:
            p = reveal_curve(t, 3.6, 0.35, 0.35, delay=0.8)
            if p > 0:
                o = out.convert("RGBA")
                o.alpha_composite(caption_layer(intro_caption, W, H, p))
                out = o.convert("RGB")
        if fade < 1:
            out = Image.blend(Image.new("RGB", (W, H)), out, fade)
        proc.stdin.write(out.tobytes())
    proc.stdin.close()
    proc.wait()
    for x in (sc, prev):
        if x is not None and hasattr(x, "close"):
            x.close()
    events = [(f0 / FPS + t, k) for t, k in getattr(sc, "sfx", [])]
    return idx, events


# ------------------------------------------------------------------ main entry points
def render(plan, timeline, voice, out_path, media_dir=".", quality="final", workers=None, keep_temp=False,
           music=None, log=print):
    W, H = (1920, 1080) if quality == "final" else (960, 540)
    crf, preset = (19, "medium") if quality == "final" else (26, "veryfast")
    slots, total = schedule(plan, timeline)
    total_frames = slots[-1][0] + slots[-1][1]
    tmp = tempfile.mkdtemp(prefix="studio_")
    scenes = prepare(plan)
    jobs = []
    for i, (f0, n) in enumerate(slots):
        prev_spec = scenes[i - 1] if i > 0 else None
        prev_n = slots[i - 1][1] if i > 0 else 0
        jobs.append((i, scenes[i], prev_spec, f0, n, prev_n, total_frames, W, H, media_dir,
                     os.path.join(tmp, f"seg_{i:04d}.mp4"), crf, preset,
                     plan.get("intro_caption") if i == 0 else None))
    workers = workers or max(1, min(os.cpu_count() or 2, 8))
    log(f"Rendering {len(jobs)} scenes, {total:.1f}s of video at {W}x{H} with {workers} workers...")
    events = []
    order = sorted(range(len(jobs)), key=lambda i: -jobs[i][4])     # longest first
    with Pool(workers) as pool:
        done = 0
        for idx, ev in pool.imap_unordered(_render_segment, [jobs[i] for i in order]):
            events += ev
            done += 1
            log(f"  scene {idx + 1}/{len(jobs)} done ({scenes[idx]['type']})  [{done}/{len(jobs)}]")
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        for j in jobs:
            fh.write(f"file '{j[10]}'\n")
    video = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video],
                   check=True)
    log("Mixing voiceover, music and sound effects...")
    wav = os.path.join(tmp, "mix.wav")
    audio.mix(voice, total, sorted(events), wav, mood=plan.get("music", "tense"), music_path=music,
              music_level=float(plan.get("music_level", 0.16)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", *audio.loudnorm_args(), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", out_path], check=True)
    if not keep_temp:
        shutil.rmtree(tmp, ignore_errors=True)
    log(f"Done: {out_path}  ({audio.measure(out_path)})")
    return out_path


def stills(plan, timeline, out_path, media_dir=".", per_scene=2):
    """Contact sheet: frames from every scene, to check the plan before a full render."""
    W, H = 960, 540
    slots, _ = schedule(plan, timeline)
    grader = Grader(W, H)
    thumbs = []
    for i, (spec, (f0, n)) in enumerate(zip(prepare(plan), slots)):
        dur = n / FPS
        sc = build(spec, dur, W, H, media_dir)
        for k in range(per_scene):
            t = dur * (0.35 if per_scene == 1 else (0.25 + 0.6 * k / max(1, per_scene - 1)))
            img = grader.apply(scene_frame(sc, spec, t, dur, W, H), i, _is_archive(sc, t))
            im = img.resize((480, 270))
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 480, 26), fill=(0, 0, 0))
            d.text((6, 4), f"#{i} {spec['type']}  @{f0 / FPS:.1f}s  ({dur:.1f}s)", font=font("sans", 16, 600),
                   fill=(255, 220, 90))
            thumbs.append(im)
        if hasattr(sc, "close"):
            sc.close()
    cols = per_scene * 2 if per_scene < 3 else per_scene
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480, rows * 270), (10, 10, 10))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
    sheet.save(out_path, quality=85)
    return out_path


def load_json(path):
    with open(path) as fh:
        return json.load(fh)
