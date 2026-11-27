---
name: make-video
description: Turn a title, script and voiceover into a finished YouTube video in the channel's documentary editing style (3D globe, 3D desk maps with routes and numbered markers, 3D pillars, count-up statistics, animated charts, newspaper/document close-ups, 2.5D photos, AI character shots, chapter cards, flash bursts, muted cinematic grade, generated music and sound effects, -14 LUFS). Use when the user asks to make, edit, render or preview a video from their script and voiceover, or invokes /make-video.
---

# Make Video

The user supplies only **title, script and voiceover** (plus, optionally,
their own photos/clips and AI character clips). You do everything else: sync
the script to the voice, plan every scene in the house editing style, write
the AI character prompts, check the plan visually, render, and deliver the MP4.

**Engine:** `${CLAUDE_PLUGIN_ROOT}/studio/make_video.py`. Below, `STUDIO`
means that path. Requires Python 3.10+, ffmpeg, Pillow, NumPy, SciPy. If
`import scipy` fails, run `pip install -r ${CLAUDE_PLUGIN_ROOT}/studio/requirements.txt`.

## 1. Project folder

Create `projects/<short-slug>/` in the user's working directory:

| File | What |
|---|---|
| `script.txt` | The narration exactly as recorded. Remove headings/stage directions, or keep notes in `[brackets]` (ignored for timing). |
| `voiceover.<mp3/wav/m4a>` | The user's recording. Never invent or synthesise a voiceover. |
| `title.txt` | The title. |
| `media/` | Photos/clips the user owns or licensed, and AI character clips (`shot_01.mp4` ...). |
| `music.mp3` | Optional licensed music; otherwise music is generated (copyright-free). |

If title, script or voiceover is missing, ask for it.

## 2. Sync script to voice

```bash
python3 STUDIO align projects/<slug>
```

Writes `timeline.json` and prints every sentence `[i]` with times. Scene
timing uses these indices. If the count looks wrong, fix `script.txt` to
match what was actually said and re-run.

## 3. Write `projects/<slug>/plan.json`

```json
{
  "title": "Why Indonesia Destroyed Its Economic Miracle",
  "music": "tense",
  "intro_caption": "Based on IMF and World Bank data",
  "characters": {
    "trader": "an Indonesian street trader in her 40s, warm brown skin, green headscarf, floral blouse"
  },
  "scenes": [
    {"type": "globe", "from": 0, "target": "Indonesia", "highlight": ["Indonesia"]},
    {"type": "character", "from": 2, "character": "trader", "shot": "Medium shot, slow push-in",
     "action": "counts banknotes at her market stall, worried", "setting": "busy Jakarta market, morning"},
    {"type": "map", "from": 4, "...": "..."}
  ]
}
```

- `from`: sentence index where the scene starts (the cut lands in the pause
  before it). `offset` (seconds) shifts it, e.g. to cut mid-sentence. Scenes
  must be in time order, ≥0.3 s apart. The first scene starts at 0; each
  scene lasts until the next starts.
- `transition`: `"cut"` (default, ~90% of cuts) or `"dissolve"` (6 frames).
- `caption`: small lower-left text that blurs in/out ("Source: IMF").
- `music`: `tense` (default), `dark`, `calm`, `none`. `music_level` default 0.16.
- `intro_caption`: blurs in at 0.8 s on the first shot.
- `characters`: one fixed description per recurring person (age, look,
  clothes). Re-used word for word in every prompt so the person stays
  consistent.

### Scene types

| type | Use for | Fields |
|---|---|---|
| `globe` | **3D Earth** that turns and zooms to the story's country. Best cold open or "where in the world" moment. 4-8 s. | `target` (country/place), `start` (where it turns from), `highlight`, `routes` (great-circle arcs), `markers` (glowing pins with labels), `zoom` (default 2.4), `title`. |
| `map` | Any country, region, route, trade flow, chokepoint. **The signature shot; use often.** 3D desk camera: tilts and swings between stops; highlighted countries are raised off the paper. | `highlight`: `["Iran", {"country":"Egypt","color":"sand"}]` (red, sand, amber, green, blue, grey). `routes`: `[{"path":["persian gulf","strait of hormuz",[60,22],"suez canal"],"arrow":true}]` (add `[lon,lat]` waypoints so sea routes stay at sea). `markers`: `[{"at":"strait of hormuz","label":"Strait of Hormuz","image":"photo.jpg"}]` (numbered automatically; camera visits in order). `pillars`: `[{"at":"China","value":18.5,"label":"$18.5T","name":"China"}]` (**3D bars rising from the map**; use for comparing countries). `region`: `"world"` or `[lon_min,lat_min,lon_max,lat_max]`. `labels`: `"highlighted"`/`"all"`. `camera`: `"3d"` (default) or `"flat"`. `zoom`, `pitch`, `pitch_close`. |
| `character` | **A person in the story** (worker, trader, captain, official, family). **3D character** clip (realistic Unreal Engine 5 cinematic style, like a high-end game cutscene; not cartoon) the user generates (plan field `character_style`: `"3d"` default, `"realistic"` only if the user asks). | `character` (key in `characters`), `shot` (e.g. "Close-up, slow push-in"), `action`, `setting`, `archive` (B&W). The user saves the clip as `media/shot_NN.mp4`; until then a storyboard card renders in its place. |
| `media` | User photo/clip. | `file`, `move` (in, out, left, right, up, down), `archive` (B&W archive look), `start` (s into clip), `parallax: true` (**2.5D**: near part of a photo moves more than the far part; best on landscapes, streets, ports), `depth` (0.5-1.5), `foreground` (PNG cut-out with transparency that floats in front). |
| `number` | One striking statistic, counts up. | `value` ("82%", "$1.2 trillion", "1 in 5"), `label`, `sub`, `tone` (danger, neutral, positive). |
| `chart` | Trend or comparison over time. | `kind` (line, bar), `title`, `sub`, `labels`, `values`, `unit`, `tone`, `source`, `highlight`. |
| `versus` | Then vs now, A vs B. | `title`, `left` {value,label}, `right` {value,label}, `tone`. |
| `document` | Headline/report/letter on a lamp-lit desk (the "letter" shot). | `style` (newspaper, report, letter), `masthead`, `kicker`, `headline`, `sub`, `highlight` (words inside one headline line), `stamp`. |
| `title` | Title drop after the hook. | `title`, `sub`. |
| `chapter` | Start of a chapter, on a pause. | `number`, `title`. |
| `text` | Key sentence, word by word. | `text`, `highlight` (words), `tone`. |
| `quote` | Real quote from a named person. | `text`, `author`. |
| `flash` | Burst of 3 quick shots with impacts. | `items` (2-4 scene specs of any type), `each` (0.5-0.7). |
| `end` | Last 8-15 s, room for YouTube end screen. | `text`, `sub`. |

## 4. Editing grammar (the channel style; follow it)

1. **Cold open with a scene, not an explanation**: `globe`, `document`,
   `character` or `map` showing the hook's strange fact, plus `intro_caption`.
2. **Hook rhythm: slow → fast burst → slow.** Shots shorten through the hook
   (≈8 → 5 → 4 s), then one `flash` on the most shocking line, then calm.
   Max one more flash per chapter.
3. **Title drop** (`title`) right after the hook question (≈0:30-1:00).
4. **New visual every 3-8 s.** Maps with several markers may run 10-15 s.
5. **Alternate three layers:** story (`character`, `document`, `media`,
   `quote`), explanation (`globe`, `map`, `chart`, `versus`), emphasis
   (`number`, `text`, `flash`). No two `number`/`chart` scenes in a row.
6. **Geography = map or globe.** Order markers the way the narration tells it.
   Use `pillars` when comparing countries' numbers.
7. **People = character shots.** When the script describes a person, a
   group of workers, a leader's decision or a "picture this" moment, add a
   `character` scene (3-6 per 10 minutes is plenty). Never depict a
   **real, named living person** with AI: use `media` (user's licensed photo)
   or a `quote` instead, and keep AI characters generic and fictional.
8. **Chapters start on a pause** with a `chapter` card (2.5-4 s).
9. **Brightness contrast:** alternate bright scenes (maps) and dark ones.
10. **Numbers only from the script or the user.** Never invent data for
    `chart`, `number`, `versus` or `pillars`. Put sources in `caption`.
11. **End:** viewer question as `text`, then `end`.
12. Keep on-screen text short (labels 2-6 words, headlines under 12 words).

## 5. AI character prompts

```bash
python3 STUDIO prompts projects/<slug>
```

Writes `output/ai_prompts.md`: one 3D character-sheet prompt per character, then
scene by scene (scene number as on the contact sheet, time, the narration
over the shot, what comes before/after) an **image prompt** (start frame) and a
**video prompt**, with the file name to save it as
(`media/shot_01.mp4` ...) and the clip length to generate. Send this file to
the user and explain: make the portrait first in an image tool, then use it
as the start image (image-to-video) in Kling / Google Veo / Runway for each
shot, download the clips and upload them back. Remind them to tick YouTube's
**Altered or synthetic content** box for realistic AI people. You can render
a draft before the clips arrive (storyboard cards show where they go).

## 6. Check before rendering

```bash
python3 STUDIO schedule projects/<slug>
python3 STUDIO stills projects/<slug>      # -> output/stills.jpg
```

Read `output/stills.jpg`: text fits, labels don't collide, markers where the
narration says, correct countries. Fix `plan.json` and re-run stills once.

## 7. Render

```bash
python3 STUDIO render projects/<slug> --draft   # fast 540p preview
python3 STUDIO render projects/<slug>           # final 1080p30, -14 LUFS
```

Final renders take ~3-4× the video length; run in the background and tell
the user. Output: `projects/<slug>/output/<title>.mp4`.

## 8. Deliver

- Send the MP4 (SendUserFile, display "attach").
- Report: length, scene count, which AI shots are still storyboard cards,
  numbers/captions to double-check.
- Generated maps, globe, cards, music and effects are original. User media
  and AI clips must be theirs / licensed under a commercial-use plan.
