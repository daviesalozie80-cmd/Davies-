# Video 1 re-rendered in the Long Lens style (test, not yet locked)

These are the changed renderer files. The original locked versions are in `.claude/skills/money-doc-video/scripts/`,
and the narration and sound are unchanged.

- `render.py`: brand palette (yellow #F5B700 on near-black) and a warm grid canvas. Also: a warm footage grade,
  monospace source tags, corner brackets on document cards, yellow-block lower thirds, and the chapter route card.
  It also adds `dollar_tracker()`.
- `ch1/ch2/ch6.py`: route-map chapter cards. `ch3.py`: warm map dots. `ch4.py`: Dollar Tracker in "It just got
  smaller". `end.py`: LL logo end screen.
- `ll_render.py`: renders any part with camera-glide transitions between canvas scenes, a yellow thread across
  the gap, and light film grain. `ll_all.sh` renders all parts; run at most 2 at a time, or memory runs out.
- Join: concat the `ll_*_silent.mp4` files, then mux `full/a_all.wav` with +1.1 dB (about -14 LUFS).
