import sys; sys.path.insert(0, '/tmp/claude-0/s/015275511889/scratchpad/op'); sys.argv = ['x']
import sound as S
T = 44.5
sec = [(0, 4.5, 'tension', .95), (4.5, 26.0, 'history', .85), (26.0, 29.2, 'tension', .8), (29.2, 39.6, 'cold', .9), (39.6, T, 'soft', .8)]
W = lambda ts: [(t, 'whoosh', .45, {'pan': -.6 if i % 2 else .6}) for i, t in enumerate(ts)]
ev = W([4.45, 7.9, 12.7, 17.7, 26.1]) + [
    (0.05, 'impact', .55), (1.45, 'impact', .5), (2.9, 'impact', .6), (3.0, 'braam', .4), (5.0, 'boom', .6),
    (5.6, 'piano', .4, {'note': 'D4'}),
    (8.95, 'tick', .5), (10.25, 'tick', .5), (11.45, 'tick', .5), (13.65, 'tick', .5), (15.65, 'tick', .55),
    (18.65, 'tick', .5), (20.05, 'tick', .5), (26.0, 'braam', .55), (28.65, 'impact', .45), (30.05, 'tick', .5),
    (31.25, 'tick', .5), (32.2, 'ping', .4), (35.6, 'boom', .7), (36.6, 'piano', .4, {'note': 'A3'}), (40.0, 'bell', .45, {'note': 'A4'})]
ris = [(4.5, 1.0, .6), (26.0, 3.0, .55), (35.6, 1.4, .6)]
S.build(T, sec, ev, 'score.wav', ris, [(36.0, .6, .4)], [(29.2, 35.4, 300, .18)], [(4.6, 26.0, .5)])
