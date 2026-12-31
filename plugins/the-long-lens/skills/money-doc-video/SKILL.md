---
name: money-doc-video
description: The channel's locked-in house style for making faceless economics / geopolitics documentary videos from the owner's script and narration — real sourced media collected by the owner, animated in code (Python/PIL/numpy/ffmpeg), with the procedural mood-based sound design. Use whenever the user sends a new video script or narration, asks to "make/build a video", "start chapter N", collect visuals, do sound design, join parts, or write a video description for their channel.
---

# Money Doc Video — house style (LOCKED)

The owner runs a **faceless YouTube channel about economics and geopolitics**. This style was approved on the first
video ("What Actually Happens to Your Money If the US Economy Collapses", Dec 2026) and is now the channel's
style. **From Video 2 on, the look is the "Long Lens" style** (approved Dec 2026, §3). Video 1 was published
in the original gold-on-navy style; its renderers are kept in `scripts/v1_original_style/`.
**Do not change the look, the sound or the rules below unless the owner asks.** Reuse the toolkit in
`scripts/`; don't rebuild it from scratch.

The owner's top priority is **no AI slop**: real images, real footage, real documents, real sources.
Never generate images or video with AI. All animation is done in code over real material.

## 1. Workflow (always in this order)

1. **Script + narration.** The owner writes the script and records the narration (`vo_full.wav`, one file for the whole video).
2. **Word timings.** Transcribe the narration with `scripts/asr_words.py <wav16k> END out.json START`
   (sherpa-onnx zipformer, prints `WORD@time`). Every scene is timed from these word times.
3. **Collect visuals, one part at a time** (Opening, Chapter 1…N, Ending):
   - Number items `NN-MM` (part-item, e.g. `06-04`). Ask for **one item at a time**, in **simple, short,
     numbered steps**, with a direct link (Wikimedia Commons MediaSearch, Library of Congress, National
     Archives, Pexels, official sites, news sites).
   - The owner downloads files by hand and sends them with a **licence screenshot** (and title/date when relevant).
   - On receipt: check the item, crop browser chrome and **personal tabs** (WhatsApp, contact names), save to
     `collected/` with a descriptive filename containing source + licence, append a line to
     `collected/CREDITS.txt`, confirm briefly ("NN-MM is done ✅"), then give the next item.
   - If the owner sends a long video, **analyse it yourself** (contact sheets every few seconds, ASR for
     speeches) and pick the exact cut points. Don't make them hunt for timestamps.
   - If a paid stock item / watermark is offered: refuse watermark removal and find a free alternative.
   - If the owner can't film something, prefer **real free stock (Pexels)** over AI prompts.
4. **Build each part as its own video** (`chN.py` renderer + voice track + score), send it, get feedback, fix.
5. **Sound design** with `scripts/sound.py` + a cue sheet in `scripts/score.py` (see §4).
6. **Join** all parts with `scripts/join.sh` (stereo, **about -14 LUFS** from Video 2), give YouTube chapter timestamps.
7. **Publishing package** (after the video is approved, always in this order): **description → tags →
   thumbnail → YouTube Studio tags/settings**. See §7. The owner may want to research competitors first: wait for them.

## 2. Editorial rules (non-negotiable)

- Never put an **unsourced figure or quote** on screen. Numbers on screen must come from a document we show
  or cite with a `source_tag` ("SOURCE: FDIC", "SOURCE: IMF COFER DATA…"). If a figure doesn't match the
  script, show what the source actually says (e.g. both quarters) and tell the owner.
- Write a quote in **quote marks only if we have the exact words from a source**; otherwise use a plain caption.
- **Never mislabel**: caption the real date/place of every photo ("PHOTOGRAPHED 2007", "FILMED 1932",
  "A LATER FIRESIDE CHAT, 1937"). Don't caption unknown locations. Don't imply a photo shows an event it doesn't.
- Credit every CC image on screen (`credit()` top-right, small grey) and in the description.
- **No TV clips, no Getty/AP/Reuters/PA agency photos.** Crop agency photos out of article screenshots.
- Avoid close-ups of identifiable people in a bad light from stock (Pexels terms); zoom to objects instead.
- Never remove watermarks or use paid stock without a licence.
- Public-domain material can get false Content ID claims: keep licence screenshots so the owner can dispute.
- Tell the owner they can answer **No** to YouTube's "altered/synthetic content" question (real media, own voice, procedural audio).

## 3. Visual style: "Long Lens" (LOCKED from Video 2)

The channel is **The Long Lens** ("Global economics, seen through a longer lens."). The logo is a yellow circle
with black "LL". The banner is a dark world map with dotted yellow routes and glowing yellow dots. Every video
must look like this brand.
This style came from studying 4 competitor videos; see `videos/STYLE-UPGRADE-PLAN.md`.

- **Format:** 1920×1080, 30 fps, H.264, light film grain (added by `ll_render.py`).
- **Palette** (`render.py`):
  - near-black canvas `BG (13,12,10)` with a warm two-level grid and vignette (`bg_glow()`);
  - **brand yellow `GOLD (245,183,0)`** for accents, lines and brackets, `HL (255,206,46)` for highlights;
  - `INK (10,10,10)` for black-on-yellow text;
  - panels `PANEL (24,22,18)`, outlines `LINE (78,70,52)`;
  - `RED` = danger or loss, `GREEN` = safe, `WHITE`/`GREY` for text.
  - Never a navy/blue background (that is The Marrow's look).
  - Never a full yellow background; yellow is the accent.
- **Fonts:**
  - `InterDisplay-Black` for big statements;
  - **JetBrains Mono** (`MONO`/`MONOR`, `mfont()`) for labels, source tags, captions and data panels;
  - Inter for body text.
- **No burned-in subtitles.** Viewers use YouTube CC.
- **Brand devices (use them in every video):**
  - `yblock()`: black text on a solid yellow block (logo style), for names, places and headline cards.
  - `lower_third()`: a yellow-block name with a mono sub-line underneath.
  - `route_card(t, n, lines)`: the chapter card. It shows a yellow "CHAPTER N" block, a huge title, and the
    route of all chapters (done = filled yellow, current = pulsing). Set `ROUTE` to the new video's chapter
    names (short).
  - `dollar_tracker(...)`: the channel's signature panel showing what "your $100" buys or is worth. It needs
    a source tag and the sum shown, e.g. `$100 ÷ 1.091 = $91.66`. Use it at least once per video, where the
    money changes.
  - `brackets()`: yellow corner brackets around documents, photos and panels (`doc_card` draws them
    automatically).
  - `source_tag()`: a mono tag on a dark pill with a yellow bar, top-left.
  - `credit()`: mono, upper-case, top-right.
  - **Camera glides** (`ll_render.py`): between two canvas scenes the camera slides across the grid with a
    yellow line bridging the gap. Cuts to or from footage stay hard cuts.
  - Ending: the yellow **LL** logo, a "THE LONG LENS" block and "Thanks for watching.", left side only.
- **Bigger devices** (built in `scripts/longlens_devices.py`, which is the 51-s approved sample; copy from it):
  - one continuous canvas with keyframed camera (`CAM`, `cam()`, `w2s()`, `place_img`);
  - a self-drawing yellow thread linking items (`THREAD`, `thread()`);
  - a split-flap board (`flipboard`);
  - a magnifying glass on a document line (`magnifier`);
  - a framed photo with a date + place caption;
  - a stat stamp with its source document underneath;
  - a day-by-day timeline ruler with the real documents pinned on their dates and a day counter;
  - a Natural Earth map with dotted yellow arcs that zoom in (`world_img`, `map_scene`; data from `setup.sh`);
  - the cinematic cold open (`cine()` grade, 1-s cuts with flash frames).

  **For Video 2, build chapters as continuous canvases** with these devices, not as separate screens.
  Cut to real footage or photos about every 20–30 s so it never feels cold.
- **Text:** key phrases appear **on the word** the narrator says them (`r(o,a,b)`). Colour carries meaning.
- **Photos and footage:**
  - Ken Burns + `grade()` (now with a warm Long Lens tone); historical photos in black and white;
  - photos framed in yellow with a caption of the real date and place;
  - `Video(...)` reader, original audio muted.
- **Documents:** `doc_card()` / `dc()` with the highlighter sweeping across the exact sentence as it is spoken.
- **Data:** counters, bars, line charts with callouts, icon grids, maps with arcs. Always from real, cited data.
- **Real voices from history:** as before (ch6 waveform scene).

### Render pipeline
- Render each part with `python3 ll_render.py <part> out.mp4`. It wraps the part's `frame_at`, adds the
  glides and the grain, and keeps the exact length.
- Run at most 2 parts at once: 3 in parallel ran out of memory.
- Join with concat plus the stereo mix.
- Files over 400 MB can't be sent in chat: split with
  `ffmpeg -f segment -segment_times ... -c copy` (no quality loss).

## 4. Timing and voice

- Scenes are defined in **original narration time**. `to_new()`/`to_orig()` map to video time with
  `LEAD` (3 s chapter card), `GAPS` (silent breathing pauses inserted at real silences, 0.3–0.9 s,
  found by 25 ms RMS energy) and `TAIL` (3 s outro). Check gap points have true silence before inserting.
- Voice track: cut `vo_full.wav` into the chapter with gaps (`voice_track_example.py`), then
  `clean_voice.sh` (highpass 80, afftdn, compressor, loudnorm -16).
- **Sync check** after every render: transcribe a few windows of the chapter voice track and compare word times to `to_new(orig)`.
- Preview frames (`chN.py out --preview t1,t2,...`), make contact sheets, look at them, fix overlaps/readability before the full render.

## 5. Sound design (LOCKED — the owner loves it)

Everything is **synthesised in code** (`scripts/sound.py`): no samples, no music libraries, so it is
copyright-free and Content-ID-safe. All music is in **D minor / F major** so parts join smoothly.

Read the script and decide what the viewer should feel at each moment, then write a cue sheet in `score.py`:

| Mood | Sound | Use for |
|---|---|---|
| `explain` | soft pad + light plucked pattern | explaining how things work |
| `drive` | driving 8th-note pulse + hi-hats | momentum, stories in motion, money flowing |
| `tension` | low pulse + tremolo strings + drone | the trap, rising danger, runs, currencies falling |
| `dread` | dissonant cluster + slow heartbeat + sub | collapse, failure, loss |
| `sad` | warm pad + sparse piano | human cost, trapped people, poor countries, "a whole generation" |
| `hope` | major chords + rising arpeggio (+ bells) | rescues, survival, protections created |
| `cold` | ticking clock + lonely high piano | quiet threats (inflation), unsettling calm |
| `history` | sad chords + vinyl crackle, muffled | 1900s/1930s archive sections |
| `soft` | very quiet pad | under real historical voices / quotes |
| `silence` | nothing | the drop before the biggest lines |

Events: `whoosh` on every scene change (alternating pan), `impact` / `braam` on key reveals
(with a `riser` building into it), `boom` small hits, `stamp`, `coin` (money appears), `ticks` (counters),
`ping` (phone notifications, panned), `bell` (good news), `piano` single notes (emotional beats),
`crackle` (archive), `heart`. Every chapter card starts with a whoosh + braam stinger.

Mix (`mix2.sh`): music bed EQ'd out of the voice range (high-pass 55 Hz, dip 180–1500 Hz) and reverb;
score at volume 0.42, sidechain-ducked by the voice (threshold 0.05, ratio 3); limiter 0.89; **stereo**;
each part and the full video at **about -14 LUFS** (Video 1 was -15; the best competitors sit at -14).

## 6. Setup in a new session

```bash
export VIDWORK=/path/to/work/   # holds collected/, asr/, op/ … (default /tmp/vidwork/)
bash .claude/skills/money-doc-video/scripts/setup.sh
```
Copy `scripts/*.py` into `$VIDWORK/op/` and work there. `render.py` (core helpers incl. the Long Lens brand devices + the first video's
Opening), `ch1.py`…`ch6.py`, `end.py` are the first video's renderers: **reuse their helpers and copy
their patterns** for new chapters (helpers: `txt`, `put`, `grade`, `still`, `kenburns`, `Video`,
`doc_card`, `lower_third`, `bg_glow`, `ramp`, `ease`, `eout`, `font`, `bank_icon` in render.py;
`credit`, `coin`, `framed`, `CHAP` in ch1; `dc`, `card_ch`, `source_tag`, `person` in ch2; `PL`, `mapbg`,
`place`, `arc` in ch3; `acct`, `coin_img` in ch4; `zoomfr`, `badge`, `dark_dc`, `tank`, `badge_doc` in ch5;
`Clip`, `photo_card`, `blurbg`, `shield`, real-voice waveform scene in ch6; end screen in end.py).
`score.py` holds the first video's cue sheets as examples; write new ones the same way.
Network: archive.org is blocked in the cloud sandbox; use Wikimedia Commons / LOC instead.

Large media stays out of git (GitHub limit 100 MB per file); send finished videos to the owner directly.

## 7. Publishing package (LOCKED: approved on Video 1)

Save each file in `videos/<NN-slug>/`. Video 1's files are the model to copy:
`videos/01-us-economy-collapse/DESCRIPTION.txt` and `TAGS.txt`.

### Description (`DESCRIPTION.txt`)
1. `TITLE:` line, then `----- DESCRIPTION (paste everything below this line) -----`.
2. **Two hook paragraphs:**
   - the question;
   - then 3–4 real, sourced facts from the video and the promise of the answer.
3. `⏱ CHAPTERS`: `0:00` first, one line each with the chapter name and a short hook. Take the times from the
   joined video.
4. `📚 SOURCES`, starting with "Every number in this video comes from these, so you can check it yourself."
   - **Group by topic/chapter**, one `•` line each: publisher, title or what it shows, date, and a URL where we
     have one.
   - List **only sources we actually collected or showed**. No unsourced items.
5. `📷 IMAGE CREDITS (required by the photos' Creative Commons licences)`:
   - CC photographers with their licences;
   - the public-domain archives;
   - "Stock footage: Pexels.";
   - "Music and sound design: original, made for this channel."
6. `⚠️ This video is for education, not financial advice. Facts are correct as of <Month Year>.`
7. Three hashtags.
8. **Do not add:**
   - a "short answer" line;
   - a "Next:" line;
   - credits to competitor channels.
9. Must be **≤ 5,000 characters** (count UTF-16).
10. Owner's preference: the **full** version, not a shortened one.

### Tags (`TAGS.txt`)
- About 20 tags, **≤ 500 characters** by YouTube's count: each tag with a space adds 2 (quotes), plus commas.
- Mix the main search phrase, its variations, the key events and names in the video, a timely year tag, and the
  genre ("economics documentary").

### Thumbnail (LOCKED: the owner's style, Dec 2026)
Every thumbnail follows the same recipe, so the channel page looks like one series:
- **Background:** dark warm charcoal (about #1C1A16) with a faint world map, like the banner.
- **Hero shape:** the country or region the video is about, as a **glowing neon outline in brand yellow**
  (#F5B700) with a slightly lighter fill. Add a small black-on-yellow name tag when it helps ("CHINA", "HAITI").
  - Other colours only when they mean something: blue for "blue wave", green vs white for a comparison.
  - A red slash means "not / broken".
- **One person or object:** the central figure as a **black-and-white cut-out** on the opposite side,
  big, from the chest up. Or one strong object (a scale, a pyramid, a crop) outlined in yellow glow.
  - Use a licensed photo: official government portraits (public domain) or CC.
- **Text:** 2–4 words in **two lines** of tall condensed bold type, bottom-left (or bottom-right when the figure
  is on the left).
  - Line 1 is white. Line 2 is **black on a solid yellow block**.
  - Write it as a question or a punchy claim ("WHO'S BUYING EVERYTHING?", "HE DIDN'T SEE IT COMING").
- **Small yellow binoculars logo** top-left on every thumbnail.
- **Never:**
  - an unsourced number;
  - a claim the video doesn't answer;
  - fake-looking AI images (garbled text on banknotes, warped hands);
  - mirrored or backwards metaphors (on a scale, the heavier side sits lower).
- Readable at phone size: check it at 320×180 before delivering.
- **Build it in code** with `scripts/thumbnail.py "LINE 1" "LINE 2" out.png`:
  - Anton font for the text, Oswald for tags;
  - Natural Earth map and outlines (Great Lakes cut out for the USA);
  - neon glow in 3 layers;
  - the photo fades into the background on the left.
  - Change the country, photo and crop for each video. Video 1's is
    `videos/01-us-economy-collapse/THUMBNAIL-if-america-collapses.png` (1933 LOC photo, no known restrictions).
- Deliver 2 text options (e.g. "IF AMERICA / COLLAPSES?" and "WHERE DOES / YOUR MONEY GO?") so the owner can use
  YouTube's Test & Compare.

### YouTube Studio
- Answer **No** to "altered or synthetic content" (real media, the owner's own voice, sound made in code).
- Add the chapters (from the description).
- Add an end screen on the right half (left half is our end card).
- Keep licence screenshots in case of false Content ID claims.

## 8. Lessons from published videos (apply to every new video)

**Video 1** (first 4.5 days: 44 views, CTR 6.47%, average view duration 3:27 = 22%; about 15 viewers in the
retention graph, so read it as a trend, not a verdict):
- **The first 20 s lose the most viewers** (93% → 53% by 0:19, 40% by 0:56). The opening spent its first minute
  on world stats (gold reserves, French borrowing) before the title's promise.
  - **Rule:** within the first 15 s, say the viewer's own stake and what the video will show them, in the
    title's words ("your money").
  - Put the world stats after the hook, not before.
  - Still use the cold-open visuals, but the narration must hit the promise first.
- **Real events hold and lift viewers.** Retention rose at the FDIC rescue (5:27) and at the crisis spreading
  to Britain and Switzerland (6:42).
  - **Rule:** build each chapter around a real dated event with documents and photos, not abstract explanation.
- **Viewers left around chapter changes** (3:35; 10:07, just after "The Flood", which was the least about the
  viewer's own money).
  - **Rule:** end each chapter with an open question that the next chapter answers.
  - Tie every chapter back to "your money".
  - Keep chapter cards short (about 3 s).
- **Viewers who passed 10:07 stayed to the end**, so the ending works.
- **No comments yet.**
  - **Rule:** give the owner a pinned-comment question with every publishing package (e.g. "Where do you think
    is the safest place to keep savings right now?").
  - Ask one question in the narration near the end.
- **CTR 6.47% is good:** the series thumbnail style works, so keep it.

## 9. Possible upgrade after Video 2 (NOT locked: Video 2 uses Long Lens, §3)
The owner decided to make Video 2 in the Long Lens style and to judge an upgrade only after seeing how it performs.
The candidate tested on Video 1 material is in `videos/style-upgrade-sample/3min-test/` (v3 = `test4.py`). It uses the reference
"archive board" grammar: straight photos in clusters, a camera that is always moving (drift, glide-in until an item fills ~86% of the
height, whip-pan with motion blur), film playing inside frames, and hard-edged background changes. The expert review favoured
**combining** it with the Long Lens devices: the board for history and stories; big number reveals, the Dollar Tracker, charts and
highlighted articles for data; and a real-archive cold open. Revisit after Video 2's analytics; don't switch without the owner's go-ahead.
