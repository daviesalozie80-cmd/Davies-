---
name: money-doc-video
description: The channel's locked-in house style for making faceless economics / geopolitics documentary videos from the owner's script and narration — real sourced media collected by the owner, animated in code (Python/PIL/numpy/ffmpeg), with the procedural mood-based sound design. Use whenever the user sends a new video script or narration, asks to "make/build a video", "start chapter N", collect visuals, do sound design, join parts, or write a video description for their channel.
---

# Money Doc Video — house style (LOCKED)

The owner runs a **faceless YouTube channel about economics and geopolitics**. This style was approved on the first
video ("What Actually Happens to Your Money If the US Economy Collapses", Dec 2026) and is now the channel's
style. **Do not change the look, the sound or the rules below unless the owner asks.** Reuse the toolkit in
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
6. **Join** all parts with `scripts/join.sh` (stereo, ~-15 LUFS), give YouTube chapter timestamps.
7. **Description**: summary, chapters, full credits list from `CREDITS.txt` (all CC attributions with
   licence links, public-domain sources, Pexels creators, news sources). The owner may want to research competitors first: wait for them.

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

## 3. Visual style

- **Format:** 1920×1080, 30 fps, H.264. Frames are drawn with PIL/numpy and piped to ffmpeg (rawvideo rgb24 → libx264 crf 18 for parts).
- **Palette** (`render.py`): dark navy background with soft glow `bg_glow()`; `GOLD (232,176,75)` for
  labels and accents, `HL (255,213,74)` for highlights and key phrases, `RED (229,72,77)` for danger/loss,
  `GREEN (80,200,120)` for safe/insured/survived, `WHITE (242,242,242)`, `GREY (140,146,158)` for secondary text.
- **Fonts:** Inter (`/usr/share/fonts/opentype/inter/`): `InterDisplay-Black` for big statements,
  `Inter-Black` / `Inter-Bold` with letter-spacing for small caps labels, `Inter-Medium` for captions.
- **No burned-in subtitles** (the owner asked for them removed). Render the opening with `--nocap`; viewers use YouTube CC.
  The glyphs ₵ € £ ¥ ↑ → ✓ all render.
- **Text:** big, bold, uppercase key phrases that appear **on the word** the narrator says them (eased fade+rise
  via `r(o,a,b)`), glow on the main line; colour carries meaning (red = bad, green = safe, gold = key).
- **Structure of every chapter:** 3-s **chapter card** (`card_ch`: "CHAPTER N" in gold tracking, gold line,
  huge white title; a two-line red/white card for dramatic titles) → scenes → **series tracker** at the end
  ("WHERE'S YOUR DOLLAR?" + coin + chapter list with status colours and a one-line verdict). For a new
  video, keep the tracker idea but adapt its question to the new topic.
- **Photos:** Ken Burns (`kenburns`) with `grade()` (darken, desaturate, vignette); historical photos in
  black and white; small/portrait photos as a **framed print** (`photo_card` over `blurbg`); `lower_third()`
  for place/person + gold sub-line with date and source.
- **Documents/articles:** `dc()` / `doc_card()` cards with **highlighter that sweeps across** the exact
  sentence as it is spoken; `dark_dc()` for dark-theme sites; zoom/focus on the relevant part; `source_tag()` top-left.
- **Data:** animated counters, rings, bars, simple line charts drawn from real data, icon grids
  (`bank_icon`), stylised dotted world map with arcs (`mapbg`, `place`, `arc`), account panel (`acct`),
  coin (`coin`), shields, stamps ("EVERY BANK CLOSED"), strikethroughs.
- **Footage:** `Video(...)` reader; mute original audio; crop pillarboxed 4:3 newsreels to fill (`Clip` in ch6.py).
- **Real voices from history** (e.g. FDR): replace the narrator's reading of the quote with the real clip;
  show a gold animated waveform with word-by-word captions and "HIS REAL VOICE" + date.
- Ending: 12-s end screen, left side only (coin + "Thanks for watching."), right side empty for YouTube end-screen elements.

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
each part and the full video at **about -15 LUFS**.

## 6. Setup in a new session

```bash
export VIDWORK=/path/to/work/   # holds collected/, asr/, op/ … (default /tmp/vidwork/)
bash .claude/skills/money-doc-video/scripts/setup.sh
```
Copy `scripts/*.py` into `$VIDWORK/op/` and work there. `render.py` (core helpers + the first video's
Opening), `ch1.py`…`ch6.py`, `end.py` are the first video's renderers: **reuse their helpers and copy
their patterns** for new chapters (helpers: `txt`, `put`, `grade`, `still`, `kenburns`, `Video`,
`doc_card`, `lower_third`, `bg_glow`, `ramp`, `ease`, `eout`, `font`, `bank_icon` in render.py;
`credit`, `coin`, `framed`, `CHAP` in ch1; `dc`, `card_ch`, `source_tag`, `person` in ch2; `PL`, `mapbg`,
`place`, `arc` in ch3; `acct`, `coin_img` in ch4; `zoomfr`, `badge`, `dark_dc`, `tank`, `badge_doc` in ch5;
`Clip`, `photo_card`, `blurbg`, `shield`, real-voice waveform scene in ch6; end screen in end.py).
`score.py` holds the first video's cue sheets as examples; write new ones the same way.
Network: archive.org is blocked in the cloud sandbox; use Wikimedia Commons / LOC instead.

Large media stays out of git (GitHub limit 100 MB per file); send finished videos to the owner directly.
