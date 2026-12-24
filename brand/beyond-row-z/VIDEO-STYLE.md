# Beyond Row Z: video style

**Status: in use since video 1. Sample: `video-style/style-sample.mp4`.**

Base: the Long Lens method (`money-doc-video` skill): the owner's script and voice, word-timed animation in code,
real sourced material, no AI images or video, no burned-in subtitles, about -14 LUFS.
New for football: the ticket look, plus eight devices learned from three reference videos. We borrow techniques, never
another channel's design.

## 1. What the three videos do

| | Camp Nou roof (Graundit) | Lazio owner (The Speedrun of Time) | Mourinho (The Football Realm) |
|---|---|---|---|
| Length | 8:53 | 14:55 | 11:59 |
| Hard cuts found | 0 (soft fades) | 140, about 1 every 6 s | 139, about 1 every 5 s |
| Loudness | -12.0 LUFS | -13.3 LUFS | -14.2 LUFS |
| Mostly made of | 3D stadium model, photos, diagrams on one paper page | Drawn objects, big words, cut-out photos, licensed stills | TV clips, interviews, cut-out players |
| Main strength | One idea explained in 3D, always knowing where you are | A new visual joke or object for almost every sentence | Real voices and emotion |
| Main weakness for us | Can feel technical | Very busy, many colours | Depends on footage we don't have rights to |

### Best moments, with times

**Camp Nou:** stadium splits into 4 layers (2:30); bicycle wheel becomes the roof (3:55); 4 Eiffel Towers for the
weight (3:12); 7 pitches in the roof area (5:39); money bar grows to €1.8bn (7:25); "no roof, no stadium, no money"
circle (8:05); left panel with counter and timeline on screen throughout.

**Lazio:** win blocks stack and a giant 0 lands (0:03); stand empties block by block (0:13); notes travel from the
ticket gate to the owner's chair (0:25); trophy against protest on scales (0:31); four things the fans gave up, each
crossed out (2:33); calendar flips back to 2004 (3:34); shirts on a rail stamped SOLD (4:18); heartbeat line (4:39);
debt instalments along a line (4:55); three gauges go into the red (5:31); four money taps closed (6:23); missing
€6M shown as a dashed gap (7:08); €6M beside €90M in notes (7:20); four mystery cards (8:21); iceberg, loss above and
debt below (8:38); bus stopped by a €5M pothole (9:41); club placed on the series' "Danger Board" (13:58).

**Mourinho:** opens on the quote, not an introduction (0:00); score builds one side at a time (0:03); key word of a
quote in colour (1:33); price tags wipe in beside players (2:57); failed signings lose their colour (5:59); same
story, two men, split screen with years (7:53); the first quote returns at the end (11:12).

## 2. The eight devices we add

1. **The seat map (our signature).** A stand of 26 rows, A to Z. Seats fill with colour as a number is counted.
   For Chelsea, 1 seat = £1 million, so 1,600 seats fill and the last one lands in Row Z. Use once per video.
2. **Follow the money.** Notes travel along a dotted line and the camera travels with them, place to place.
3. **Rising headline.** Letters come up one after another from behind a line. Dark words set up, red word pays off.
4. **The ink stamp.** Lands on a verdict: WHO OWES IT?, NOT HERE, SOLD. Three to five per video, not more.
5. **The stub in the corner.** Not in use: the owner found the screen too busy. One main thing on screen at a time.
6. **Ticket labels.** A colour block wipes in, then the name, date or price. Beside photos and cut-outs.
7. **Everyday objects for hard ideas.** Iceberg, scales, taps, pothole. One per hard idea. Draw our own versions.
8. **Taped photo.** A real photo dropped on the paper with tape, real date and place, and credit.

The opening ticket, chapter stamp and torn ending stay as in the brand guide.

## 3. Rhythm

- Something new on screen every 2 to 4 seconds; a new scene every 6 to 10 seconds.
- Alternate red, paper, and real photo or footage. Never more than about 25 seconds without something real.
- One main idea on screen at a time, seven words or fewer.
- After a big reveal, hold still for about one second.
- First 30 seconds: surprising fact, the question, the promise. Then the ticket.
- Be fair to the other side, as the Lazio video does ("to be fair to Lotito"). It earns trust.
- Bring the first image back at the end.

## 4. Do not copy

- **Match and TV footage.** The Mourinho video's match clips are mirrored (advertising boards read backwards).
  Mirroring does not give permission to use footage. Risks: claims, blocks, strikes.
- Agency photos of players without a licence. Use Wikimedia Commons, licensed stock, or official material whose terms
  allow it, and check each one.
- Club badges as decoration. Use the club's name and colours in our own drawings.
- Full subtitles of every word.
- The Lazio video's yellow and navy, The Football Realm's circle behind the head, Graundit's side panel layout.

## 5. Plan for video 1 (Chelsea's £1.6 billion)

| Part | Devices |
|---|---|
| Cold open | Opening ticket, stamp WHO OWES IT?, seat map |
| How the club was bought | Taped photos, labels, stub shows "?" |
| Where the loans sit | Follow the money, stamps THE LOAN IS HERE / NOT HERE |
| Why it still matters to the club | Iceberg: club above the water, parent companies below |
| Who gets paid first | Taps or a queue |
| What a new lender changes | Scales, calendar with real due dates |
| Ending | Final seat in Row Z, ticket tears |

Facts to check again before scripting: the Apollo deal was reported by Bloomberg on 23 December 2026 as talks, **not
final**, and needs Premier League clearance. Reported borrowers are BlueCo 22 Ltd and 22 Holdco Ltd, not the club.

## 6. Files

`video-style/scene.js` draws every frame of the sample, `render.js` exports it (fonts are
in `fonts/`), `score.py` makes the sound with the Long Lens `sound.py`.

## Sound

Voice only. The owner rejected two sound designs (Long Lens style, and a football band with crowd). Do not add music or
effects unless the owner asks or sends a sound.

## Thumbnails

Chosen by the owner on 24 December 2026: plain ticket red background, one black and white engraved portrait (scripts/beyond-row-z/thumbnails/engrave.py), and one huge word in white Bevan with a gold question mark. Nothing else on it. The word asks the question and the title gives the story. Never use a club's colour as the background.
