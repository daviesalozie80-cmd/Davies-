import sys, subprocess, wave, numpy as np
sys.argv = ['x']; sys.path.insert(0, '.')
import test4 as T
T.SEG = T.T3.SEG
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/claude-0/s/015275511889/scratchpad/op/vo_full.wav', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                                 capture_output=True).stdout, np.int16).astype(np.float32)
n = int(T.END * SR); y = np.zeros(n, np.float32)
fx = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', T.A + '06-08_FDR-voice-epidemic-of-bank-failures.wav', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                                  capture_output=True).stdout, np.int16).astype(np.float32)
for t, p in T.SEG:
    if p[0] == 'v':
        s = x[int(p[1] * SR):int(p[2] * SR)].copy(); f = 240; s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        k = int(t * SR); y[k:k + len(s)] += s[:n - k]
act = np.abs(y) > 0; nr = np.sqrt((y[act] ** 2).mean())
fr = np.sqrt((fx[np.abs(fx) > 0] ** 2).mean()); fx *= nr / fr * .95
k = int(T.FDR_T * SR); y[k:k + len(fx)] += fx[:n - k]
with wave.open('t4_vo_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(y, -32768, 32767).astype('<i2').tobytes())
# score
sys.path.insert(0, '/tmp/claude-0/s/015275511889/scratchpad/op'); import sound as S
N = T.N; E = T.END
sec = [(0, T.SLIDE0, 'tension', .9), (T.SLIDE0, N(724.0), 'history', .8), (N(724.0), N(744.3), 'dread', .8),
       (N(744.3), N(763.1), 'hope', .75), (N(763.1), N(777.0) + 2.4, 'sad', .8), (N(777.0) + 2.4, N(810.5), 'cold', .8),
       (N(810.5), N(829.75), 'tension', .75), (N(829.75), E - 4.6, 'soft', .8), (E - 4.6, E, 'soft', .7)]
W = lambda ts: [(t, 'whoosh', .4, {'pan': -.6 if i % 2 else .6}) for i, t in enumerate(ts)]
moves = [t for t in T.WHIPS if t > 1]
ev = W(moves) + [(T.SLIDE0, 'whoosh', .6), (0.4, 'impact', .5), (N(781.75) + .2, 'impact', .55), (N(670.5), 'impact', .5),
      (N(674.8), 'boom', .5), (N(677.6), 'ping', .4), (N(698.2), 'impact', .45), (N(712.5), 'tick', .4), (N(714.6), 'impact', .5),
      (N(721.2), 'impact', .5), (N(729.4), 'boom', .55), (N(733.3), 'braam', .5), (N(739.75), 'impact', .6),
      (N(749.8), 'bell', .4, {'note': 'D5'}), (N(762.0), 'coin', .45), (N(766.3), 'ping', .4), (N(775.0), 'boom', .55),
      (N(777.0) + .2, 'braam', .5), (N(801.0), 'coin', .45), (N(808.4), 'stamp', .5), (N(810.2), 'stamp', .5), (N(815.0), 'impact', .4),
      (N(825.6), 'impact', .5), (N(834.4), 'boom', .6), (N(839.5), 'piano', .4, {'note': 'A3'}), (E - 4.3, 'bell', .45, {'note': 'A4'})]
ris = [(T.SLIDE0, 1.2, .5), (N(733.3), 1.8, .5), (N(777.0) + 2.4, 2.6, .5), (N(834.4), 1.4, .5)]
S.build(E, sec, ev, 't4_score.wav', ris, [(N(749.8), .8, .4)], [(N(712.0), N(715.0), 600, .2)], [(T.SLIDE0, N(777.0), .45)])
print('ok', E)
