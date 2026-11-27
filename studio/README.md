# Video Studio

Turns **title + script + voiceover** into a finished YouTube video in the
channel's documentary editing style.

## How to use it (in Claude Code)

1. Start a Claude Code session on this repository.
2. Type `/make-video` and give Claude:
   - the **title**
   - the **script** (paste it or upload a .txt)
   - the **voiceover** (upload the mp3/wav/m4a)
   - optional: photos or clips you own, and your own music
3. Claude syncs the script to your voice, plans every scene, shows you a
   contact sheet, renders the video and sends you the MP4.

## What it does automatically

| From the reference video | How the studio does it |
|---|---|
| Cold open with a scene, "Based on…" caption | Document-on-desk or map opener; caption blurs in at 0.8 s |
| Vintage desk map, yellow route, hexagon markers 1-2-3, pinned photos and handwritten notes | `map` scene: route draws itself, markers pop in, camera glides overview → 1 → 2 → 3 with easing, slight desk tilt |
| The "letter on the table" close-up | `document` scene: newspaper / report / letter, lamp light on dark wood, highlighter sweep, red stamp |
| Slow → fast flash burst → slow | `flash` scene: 3 shots × 0.6 s with impact sounds |
| Nothing is ever still | Every scene has a slow push-in or camera move |
| Mostly hard cuts, rare match dissolve | Hard cuts by default, 6-frame dissolve when asked |
| Muted cinematic grade, lifted blacks, soft highlights, vignette, grain | Applied to every frame; black-and-white archive look for archive media |
| Minimal text, blur-in / blur-out | All on-screen text animates this way |
| Music fades in, effects on hits, pause before new sections | Generated music bed (no copyright), ducked under the voice; whoosh / hit / impact / paper / stamp effects |
| -14 LUFS loudness | Final mix normalised to -14 LUFS (YouTube standard) |

Plus: count-up statistic cards, animated line/bar charts, then-vs-now
comparisons, chapter cards, quotes, title drop and an end card that leaves
room for YouTube end-screen elements.

## Manual commands

```bash
pip install -r studio/requirements.txt          # also needs ffmpeg
python3 studio/make_video.py align   projects/my-video
python3 studio/make_video.py stills  projects/my-video
python3 studio/make_video.py render  projects/my-video --draft   # 540p preview
python3 studio/make_video.py render  projects/my-video           # 1080p final
```

A project folder holds `script.txt`, `voiceover.mp3`, optional `media/` and
`music.mp3`, and the `plan.json` scene list (see
`.claude/skills/make-video/SKILL.md` for the format and
`studio/examples/hormuz-demo/` for an example).

## Limits

- No 3D characters or Unreal-style scenes; those need real 3D work.
- Stock footage isn't downloaded automatically. Put clips/photos you own
  or license in `media/` and Claude will place them.
- Numbers on charts and stat cards come only from your script, so check
  them before publishing.
- Rendering speed: about 3-4× the video length at 1080p on 4 CPU cores
  (a 12-minute video ≈ 40-50 minutes).
