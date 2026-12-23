import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = ['x']
import sound as S
T = 51.3; M = .8  # map/tracker shift
sec = [(0, 4.4, 'tension', .95), (4.4, 24.6, 'drive', .8), (24.6, 34.8, 'tension', .85), (34.8, 42.3, 'explain', .9), (42.3, T, 'cold', .95)]
W = lambda ts: [(t, 'whoosh', .55, {'pan': -.7 if i % 2 else .7}) for i, t in enumerate(ts)]
ev = W([1.0, 2.1, 3.2, 4.25, 7.4, 11.95, 16.55, 20.55, 24.55, 32.6, 34.7, 42.2]) + [
    (0.05, 'impact', .6), (1.1, 'impact', .5), (2.2, 'impact', .5), (3.3, 'impact', .7), (4.4, 'boom', .8), (4.4, 'braam', .5),
    (5.0, 'ping', .5, {'pan': -.5}), (5.45, 'ping', .5), (5.9, 'ping', .5, {'pan': .5}), (6.4, 'bell', .45, {'note': 'D5'}),
    (13.2, 'ping', .4), (14.0, 'tick', .6), (17.4, 'ping', .4), (21.6, 'stamp', .7), (22.8, 'impact', .5), (22.7, 'tick', .6),
    (25.4, 'ping', .4, {'pan': -.6}), (26.3, 'ping', .45), (28.4, 'ping', .45, {'pan': .4}), (29.2, 'ping', .45, {'pan': -.3}), (32.3, 'ping', .45, {'pan': .6}),
    (33.5, 'braam', .7), (34.8, 'impact', .55), (35.1, 'ping', .45, {'pan': -.6}), (37.3, 'ping', .45, {'pan': .3}),
    (40.5, 'ping', .45, {'pan': .5}), (40.6, 'impact', .45), (43.0, 'coin', .6), (46.1, 'impact', .55), (49.9, 'bell', .45, {'note': 'A4'})]
ris = [(4.4, 1.3, .7), (33.5, 1.5, .6), (46.1, 2.4, .6)]
swl = [(21.6, .8, .5), (42.3, .6, .4)]
tk = [(8.9, 11.6, 900, .22), (44.1, 46.1, 600, .25), (25.6, 32.6, 120, .3)]
S.build(T, sec, ev, 'score.wav', ris, swl, tk, [])
