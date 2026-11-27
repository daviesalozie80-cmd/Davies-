#!/usr/bin/env python3
"""Video Studio - turns a title, script and voiceover into a finished video
in the channel's editing style.

Steps (the /make-video skill runs these for you):

  1. python3 studio/make_video.py align  PROJECT     # sync script to voice
  2. (write PROJECT/plan.json - the scene list)
  3. python3 studio/make_video.py stills PROJECT     # contact sheet to check
  4. python3 studio/make_video.py render PROJECT [--draft]

A PROJECT folder contains:
  script.txt        the narration (one sentence per line is fine)
  voiceover.*       mp3 / wav / m4a recording of the script
  title.txt         the video title (optional)
  media/            optional photos / clips you want used
  plan.json         scene plan (written by Claude, editable by you)
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from engine import align as aligner  # noqa: E402
from engine import render as renderer  # noqa: E402

AUDIO_EXT = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".webm", ".mp4")


def find_voice(project):
    for f in sorted(glob.glob(os.path.join(project, "*"))):
        name = os.path.basename(f).lower()
        if name.startswith(("voice", "vo", "narration")) and name.endswith(AUDIO_EXT):
            return f
    cands = [f for f in glob.glob(os.path.join(project, "*")) if f.lower().endswith(AUDIO_EXT)
             and "output" not in f and "music" not in os.path.basename(f).lower()]
    if len(cands) == 1:
        return cands[0]
    sys.exit(f"Could not find the voiceover in {project}. Name it voiceover.mp3 (or .wav/.m4a).")


def find_music(project):
    for f in glob.glob(os.path.join(project, "music.*")):
        return f
    return None


def cmd_align(a):
    script = open(os.path.join(a.project, "script.txt"), encoding="utf-8").read()
    voice = a.voice or find_voice(a.project)
    tl = aligner.align(script, voice)
    out = os.path.join(a.project, "timeline.json")
    aligner.save(tl, out)
    print(f"Voiceover: {voice}  ({tl['duration']:.1f}s, method: {tl['method']})")
    print(f"{len(tl['sentences'])} sentences -> {out}\n")
    for s in tl["sentences"]:
        print(f"[{s['i']:3d}] {s['start']:7.2f}-{s['end']:7.2f}  {s['text'][:90]}")


def cmd_stills(a):
    plan = renderer.load_json(os.path.join(a.project, "plan.json"))
    tl = renderer.load_json(os.path.join(a.project, "timeline.json"))
    out = a.out or os.path.join(a.project, "output", "stills.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    renderer.stills(plan, tl, out, media_dir=os.path.join(a.project, "media"), per_scene=a.per_scene)
    print(out)


def cmd_render(a):
    plan = renderer.load_json(os.path.join(a.project, "plan.json"))
    tl = renderer.load_json(os.path.join(a.project, "timeline.json"))
    voice = a.voice or find_voice(a.project)
    title = plan.get("title") or "video"
    slug = "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")[:60] or "video"
    out = a.out or os.path.join(a.project, "output", slug + ("-draft" if a.draft else "") + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    renderer.render(plan, tl, voice, out, media_dir=os.path.join(a.project, "media"),
                    quality="draft" if a.draft else "final", workers=a.workers,
                    music=a.music or find_music(a.project))


def cmd_prompts(a):
    """Write output/ai_prompts.md: what to generate in your image and video tools,
    scene by scene, with the narration each shot sits under."""
    from engine.media import character_prompt, shot_filename
    plan = renderer.load_json(os.path.join(a.project, "plan.json"))
    tl = renderer.load_json(os.path.join(a.project, "timeline.json"))
    slots, _ = renderer.schedule(plan, tl)
    chars = plan.get("characters", {})
    style = (plan.get("character_style") or "3d").lower()
    is3d = style == "3d"
    look = "3D (Unreal Engine cinematic)" if is3d else "realistic live-action"
    scenes = renderer.prepare(plan)
    sents = tl.get("sentences", [])

    def mmss(t):
        return f"{int(t // 60)}:{int(t % 60):02d}"

    def narration(t0, t1):
        said = [x["text"] for x in sents if x["start"] < t1 - 0.15 and x["end"] > t0 + 0.15]
        return " ".join(said) or "(no narration: music only)"

    def neighbour(i, step):
        j = i + step
        if 0 <= j < len(scenes):
            return scenes[j].get("type", "")
        return "start" if step < 0 else "end"

    shots = []
    for i, (sc, (f0, fr)) in enumerate(zip(scenes, slots)):
        if sc.get("type") == "character":
            shots.append((i, sc, f0 / 30, fr / 30))
    appears = {}
    for n, (i, sc, t0, dur) in enumerate(shots, 1):
        appears.setdefault(sc.get("character"), []).append(f"Scene {i} (shot {n})")

    lines = [f"# AI character shots ({look}): {plan.get('title', '')}", "",
             f"Style: **{look} characters**. Every prompt below already includes the style words, so paste it as it is.",
             "", "How to use this file:", "",
             "1. Make each **character reference image** once (section 1).",
             "2. For every scene in section 2, make the **image prompt** (start frame) in your image tool, "
             "using that character's reference image so they look the same.",
             "3. Put that start frame into your video tool (Kling, Google Veo, Runway...) as image-to-video "
             "with the **video prompt**, 16:9.",
             "4. Save the clip in the project's `media/` folder with the exact file name shown, and send it to me.",
             ""]
    if chars:
        lines += ["## 1. Character reference images (make these first)", ""]
        for k, desc in chars.items():
            where = ", ".join(appears.get(k, [])) or "not used yet"
            ref = (f"Character design sheet, full body and close-up of the face, {desc}. "
                   + ("Realistic 3D CGI character model, Unreal Engine 5 cinematic, high-end video-game cutscene look, "
                      "realistic human proportions and skin shading, front view and three-quarter view, "
                      "soft studio lighting, plain light-grey background, clearly a 3D render, not live action."
                      if is3d else
                      "Neutral background, soft natural light, photorealistic, documentary style."))
            lines += [f"### Character: {k}", f"Used in: {where}", "", "```", ref, "```", ""]
    lines += ["## 2. Scenes", ""]
    for n, (i, sc, t0, dur) in enumerate(shots, 1):
        need = 5 if dur <= 5 else 10
        fname = shot_filename(sc)
        lines += [f"### Scene {i} · Shot {n} · {mmss(t0)}-{mmss(t0 + dur)} · save as `media/{fname}`", "",
                  f"- **Narration over this shot:** \"{narration(t0, t0 + dur)}\"",
                  f"- **What we see:** {sc.get('character', '')}, {sc.get('action', '')}"
                  + (f" ({sc.get('setting')})" if sc.get("setting") else ""),
                  f"- **Comes after:** {neighbour(i, -1)} scene · **Followed by:** {neighbour(i, 1)} scene",
                  f"- **On screen:** {dur:.1f}s, so generate a {need}-second clip", "",
                  "**Image prompt (start frame):**", "", "```",
                  character_prompt(sc, chars, style, still=True), "```", "",
                  "**Video prompt:**", "", "```", character_prompt(sc, chars, style), "```", ""]
    if not shots:
        lines.append("This plan has no AI character shots.")
    lines += ["", "When you upload AI-generated people to YouTube, tick **Altered or synthetic content** in "
              "YouTube Studio if they could be mistaken for real people."]
    out = os.path.join(a.project, "output", "ai_prompts.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"{len(shots)} AI shots -> {out}")


def cmd_schedule(a):
    plan = renderer.load_json(os.path.join(a.project, "plan.json"))
    tl = renderer.load_json(os.path.join(a.project, "timeline.json"))
    slots, total = renderer.schedule(plan, tl)
    for i, (sc, (f0, n)) in enumerate(zip(plan["scenes"], slots)):
        print(f"#{i:3d} {sc['type']:9s} {f0 / 30:7.2f}s  {n / 30:5.1f}s")
    print(f"total {total:.1f}s")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("align", help="sync script.txt to the voiceover")
    s.add_argument("project")
    s.add_argument("--voice")
    s.set_defaults(fn=cmd_align)
    s = sub.add_parser("schedule", help="print when each scene starts")
    s.add_argument("project")
    s.set_defaults(fn=cmd_schedule)
    s = sub.add_parser("prompts", help="write the AI character-shot prompts")
    s.add_argument("project")
    s.set_defaults(fn=cmd_prompts)
    s = sub.add_parser("stills", help="contact sheet of every scene")
    s.add_argument("project")
    s.add_argument("--out")
    s.add_argument("--per-scene", type=int, default=2)
    s.set_defaults(fn=cmd_stills)
    s = sub.add_parser("render", help="render the final video")
    s.add_argument("project")
    s.add_argument("--voice")
    s.add_argument("--music", help="use your own music file instead of the generated bed")
    s.add_argument("--out")
    s.add_argument("--draft", action="store_true", help="fast half-resolution preview")
    s.add_argument("--workers", type=int)
    s.set_defaults(fn=cmd_render)
    a = p.parse_args()
    try:
        a.fn(a)
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
