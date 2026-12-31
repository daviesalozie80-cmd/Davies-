# 3-minute combined-style test (Video 1 material)

The combined style on real material: a fast hook, then scrapbook boards for history (kraft paper for 1929–33, charcoal for today), with Long Lens devices for the numbers (Dollar Tracker, Dow chart, counters, yellow blocks, source tags).

- Voice: Video 1 narration (`op/vo_full.wav`). Hook lines come from the Ending, followed by Chapter 6 and the second half of the Ending. FDR's real voice, 12 Mar 1933, is included.
- Media: the same public-domain, CC and Pexels assets credited in `videos/01-us-economy-collapse/CREDITS.txt`. No AI imagery.
- Output: 3:11, 1080p30, -14 LUFS. The video file is kept out of git.
- v2: every photo, clip and article zooms up to fill the screen while the narration talks about it (`focus=`), then returns to the board. Captions sit on top of the full-screen picture.
- `test3.py out.mp4 [--range a:b] [--preview t,...]` renders the video; `t3audio.py` builds the voice track and score.

## v3 (`test4.py`, `t4audio.py`): rebuilt after a second-by-second study of the reference
- Photos sit straight, in clusters of 2–3 that fill the frame, with almost no text. Labels are small tapes in the bottom-left corner.
- The camera is always moving: a slow drift, a glide-in until one item fills about 86% of the height, then a whip-pan (with motion blur) to the next cluster.
- Film plays inside its frame (newsreel, Pexels clips). The opening full-screen footage shrinks back into cards on the board.
- The background changes with a hard edge per section: kraft for 1929–32, black for 1933, charcoal for today.
- Numbers appear as tapes and note cards (graphics, not documents). Source tags and credits stay. FDR's voice gets a subtitle, like the reference's speaker subtitles.
