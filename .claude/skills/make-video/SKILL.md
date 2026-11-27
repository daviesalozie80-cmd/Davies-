---
name: make-video
description: Turn a title, script and voiceover into a finished YouTube video in the channel's documentary editing style (vintage desk maps with routes and numbered markers, count-up statistics, animated charts, newspaper/document close-ups, chapter cards, flash bursts, muted cinematic grade, generated music and sound effects, -14 LUFS). Use when the user asks to make, edit, render or preview a video from their script and voiceover, or invokes /make-video.
---

# Make Video

The user supplies only **title, script and voiceover**. You do everything else:
sync the script to the voice, plan every scene in the house editing style,
check the plan visually, render, and deliver the MP4.

Engine: `studio/make_video.py` (Python 3, Pillow, NumPy, SciPy, ffmpeg).
If `import scipy` fails, run `pip install -r studio/requirements.txt` first.

## 1. Set up the project folder

Create `projects/<short-slug>/` containing:

| File | What |
|---|---|
| `script.txt` | The narration exactly as recorded. Copy the user's script; remove headings and stage directions, or keep notes in `[brackets]` (ignored for timing). |
| `voiceover.mp3` / `.wav` / `.m4a` | The user's recording. Copy their uploaded file here and name it `voiceover.<ext>`. |
| `title.txt` | The title. |
| `media/` | Optional photos or clips the user provided. Only use media the user gave you or that they confirm they have rights to. |
| `music.mp3` | Optional. User's own licensed music. Otherwise music is generated. |

If the user has not given all three (title, script, voiceover), ask for the
missing one. Never invent the voiceover.

## 2. Sync script to voice

```bash
python3 studio/make_video.py align projects/<slug>
```

This writes `timeline.json` and prints every sentence with its index `[i]` and
start/end time. Read the printed list. Scene timing uses these indices. If the
sentence count looks wrong (e.g. the voice skipped a line), fix `script.txt`
to match what was actually said and re-run.

## 3. Write `projects/<slug>/plan.json`

```json
{
  "title": "Why Indonesia Destroyed Its Economic Miracle",
  "music": "tense",
  "intro_caption": "Based on IMF and World Bank data",
  "scenes": [
    {"type": "document", "from": 0, "...": "..."},
    {"type": "map", "from": 3, "...": "..."}
  ]
}
```

- `from`: sentence index where the scene starts (cut lands in the pause before
  that sentence). Optional `offset` in seconds shifts it (e.g. `1.8` to cut
  mid-sentence). Scenes must be in time order, at least 0.3 s apart. The
  first scene always starts at 0. Each scene lasts until the next one starts.
- `transition`: `"cut"` (default, use for ~90% of cuts) or `"dissolve"` (6
  frames, for a gentle change of place or time, or a match between similar
  shapes).
- `caption`: small lower-left text that blurs in and out ("Source: IMF",
  "Data: World Bank, 2025"). Use for sources and context.
- `music`: `tense` (default), `dark`, `calm`, or `none`.
- `intro_caption`: blurs in at 0.8 s on the first shot ("Based on real data").

### Scene types

| type | Use for | Fields |
|---|---|---|
| `map` | Any country, region, route, trade flow or "where". **The signature shot. Use it often.** | `highlight`: `["Iran", {"country":"Egypt","color":"sand"}]` (colors: red, sand, amber, green, blue, grey). `routes`: `[{"path":["persian gulf","strait of hormuz",[60,22],"suez canal"], "arrow": true}]` (names, countries or `[lon,lat]`; add `[lon,lat]` waypoints so sea routes stay in water). `markers`: `[{"at":"strait of hormuz","label":"Strait of Hormuz","image":"photo.jpg"}]` (numbered 1,2,3 automatically; camera visits them in order). `region`: `"world"` or `[lon_min,lat_min,lon_max,lat_max]` (default: auto-fit). `labels`: `"highlighted"` or `"all"`. `zoom` (default 2.1). |
| `number` | One striking statistic. | `value` ("82%", "$1.2 trillion", "1 in 5": the number counts up), `label`, `sub`, `tone` (danger, neutral, positive). |
| `chart` | A trend or comparison over time. | `kind` (line or bar), `title`, `sub`, `labels`, `values`, `unit` ("%", "$", "B"...), `tone`, `source`, `highlight` (bar index or "last"). |
| `versus` | Then vs now, plan vs reality, A vs B. | `title`, `left` {value,label}, `right` {value,label}, `tone`. |
| `document` | The "letter on the desk" shot: a headline, report, law, letter or leaked memo. Great for cold opens and "officially..." moments. | `style` (newspaper, report, letter), `masthead`, `kicker`, `headline`, `sub`, `highlight` (word(s) inside one headline line that get a yellow highlighter sweep), `stamp` ("CONFIDENTIAL", "URGENT", "DEFAULT"). |
| `title` | The title drop after the hook. | `title`, `sub`. |
| `chapter` | Start of each chapter. Place on a pause. | `number`, `title`. |
| `text` | One key sentence on screen, word by word. | `text`, `highlight` (list of words in accent color), `tone`. |
| `quote` | A real quote from a named person. | `text`, `author`. |
| `media` | User-supplied photo or clip from `media/`. | `file`, `move` (in, out, left, right, up, down), `archive` (true = black-and-white archive look), `start` (seconds into a clip). |
| `flash` | Burst of 3 quick shots for shock moments, with an impact sound on every cut. | `items`: list of 2-4 scene specs (any type), `each` (0.5-0.7). |
| `end` | Final 8-15 s, leaves the right side clear for YouTube end-screen elements. | `text` ("Watch next"), `sub`. |

## 4. Editing grammar (follow this, it is the channel style)

From the reference analysis. These rules matter more than any single scene.

1. **Cold open with a scene, not an explanation.** Scene 0 is a `document`,
   `map` or `media` that shows the hook's strange fact. Add `intro_caption`.
2. **Hook rhythm: slow, then a fast burst, then slow.** Shots get shorter
   through the hook (≈8 s → 5 s → 4 s), then a `flash` (3 items × 0.6 s) on the
   most shocking line, then a calmer shot. Use one flash in the hook, and at
   most one more per chapter.
3. **Title drop** (`title`) right after the hook question, around 0:30-0:60.
4. **New visual every 3-8 s.** Long sentences can hold one scene; otherwise
   cut on most sentence boundaries. Never let a static idea stay >10 s
   (a `map` with several markers can run 10-15 s because the camera keeps
   travelling).
5. **Three visual layers, alternated:** story/proof (`document`, `media`,
   `quote`), explanation (`map`, `chart`, `versus`), emphasis (`number`,
   `text`, `flash`). Avoid two `number` or two `chart` scenes in a row.
6. **Maps for anything geographic.** Every country, route, border, trade
   flow or chokepoint gets a map. Order markers the way the narration tells
   the story; the camera goes overview → 1 → 2 → 3.
7. **Chapters start on a pause** with a `chapter` card (2.5-4 s).
8. **Brightness contrast:** alternate light scenes (map) and dark ones
   (cards, document). The darkest moment before a reveal, then a bright map.
9. **Numbers must come from the script or the user.** Never invent data for
   a `chart`, `number` or `versus`. If the script says "prices doubled",
   use a `versus` or `number` with exactly that. If no data series exists,
   use a `text` or `map` instead of a chart. Put sources in `caption`.
10. **Comment question at the end:** if the script ends with a question to
    viewers, show it as `text` with the key words highlighted, then `end`.
11. Keep on-screen text short: labels 2-6 words, headlines under 12 words.

## 5. Check before rendering

```bash
python3 studio/make_video.py schedule projects/<slug>   # timing of every scene
python3 studio/make_video.py stills projects/<slug>     # contact sheet -> output/stills.jpg
```

Open `output/stills.jpg` with Read and check: text fits, no overlapping
labels, map markers are where the narration says, the right highlighted
countries. Fix `plan.json` and re-run stills once if needed.

## 6. Render

```bash
python3 studio/make_video.py render projects/<slug> --draft   # quick 540p preview (optional)
python3 studio/make_video.py render projects/<slug>           # final 1080p30
```

A 10-15 minute video takes a while at 1080p. Run the final render in the
background and tell the user. Output: `projects/<slug>/output/<title>.mp4`,
loudness-normalised to -14 LUFS.

## 7. Deliver

- Send the MP4 to the user (SendUserFile with display "attach" for large files).
- Tell them: length, number of scenes, which parts are generated data
  visuals, and anything they should double-check (facts in captions,
  numbers on screen).
- Remind them: generated maps, cards, music and effects are original. Any
  media they supplied must be theirs or licensed.
- If projects should be kept, offer to commit `projects/<slug>/plan.json`,
  `script.txt` and `title.txt` (not the large audio/video files) to the repo.
