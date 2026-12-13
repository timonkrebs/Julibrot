# Video 3: Mandelbrot-Menge → Scheiben stapeln (Kamera kreist) → Morph zum F → Schleife F → H → N → W → F → Aufbau zu FHNW
# Neu gerechnet sind nur die Bilder des Vorspanns (intro/frames, an den Look der Clips angeglichen); alles andere stammt aus v1/v2.
import sys, os, json; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, dev, v2
INTRO = '/home/claude/intro/frames'; NI = 510; REST = 15
LUT = np.load('/home/claude/fhnw/lut_dev2.npy')
def intro(n): return dev.apply(dev.load(f'{INTRO}/{n:04d}.png'), LUT)
F0 = fx.get(0, 0)                                    # der Buchstabe F, wie die Schleife beginnt
# Übergang in den Aufbau: Während sich das H aus dem F löst, schrumpft die Gruppe von voller Grösse auf den Massstab des Aufbaus
S, W, H, YC = v2.S, fx.W_, fx.H_, v2.YC
D0 = (v2.CEN[0][0] - W / 2, v2.CEN[0][1] - YC)       # Lage des F in der Schleife gegenüber der Bildmitte (Naht ohne Ruck)
def put(canvas, frame, s, anchor, pos):
    sm = frame if abs(s - 1) < 1e-9 else cv2.resize(frame, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    M = np.float32([[1, 0, pos[0] - s * anchor[0]], [0, 1, pos[1] - s * anchor[1]]])
    t = cv2.warpAffine(sm, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fx.BG)
    np.maximum(canvas, t, out=canvas)
def detach_h(n):
    e = fx.smoother(n / (v2.TD - 1)); s = S ** e                       # Massstab 1 → S, geometrisch
    X = lambda p: W / 2 + (p - W / 2) * s / S + (1 - e) * D0[0]; Y = YC + (1 - e) * D0[1]
    c = v2.blank()
    put(c, v2.REST[0], s, v2.CEN[0], (X(v2.P(0, 1) + e * (v2.P(0, 2) - v2.P(0, 1))), Y))
    a = (v2.CEN[0][0] + e * (v2.CEN[1][0] - v2.CEN[0][0]), v2.CEN[0][1] + e * (v2.CEN[1][1] - v2.CEN[0][1]))
    put(c, fx.get(0, n), s, a, (X(v2.P(0, 1) + e * (v2.P(1, 2) - v2.P(0, 1))), Y))
    return c
TAIL0 = v2.T0 + v2.TD                                 # ab hier läuft der Aufbau wie in Video 2 weiter
def clip(k): return (fx.get(k, i) for i in range(fx.NF))
def rest(k): return (fx.mix(fx.get(k, 149), fx.get((k + 1) % 4, 0), j / (REST + 1)) for j in range(1, REST + 1))
SCENES = [('a1', lambda: (intro(n) for n in range(0, 120))), ('a2', lambda: (intro(n) for n in range(120, 240))), ('a3', lambda: (intro(n) for n in range(240, 360))),
          ('b', lambda: (intro(n) for n in range(360, NI - 1))), ('f', lambda: (F0 for _ in range(1 + REST))),
          ('fh', lambda: clip(0)), ('h', lambda: rest(0)), ('hn', lambda: clip(1)), ('n', lambda: rest(1)), ('nw', lambda: clip(2)), ('w', lambda: rest(2)), ('wf', lambda: clip(3)), ('f2', lambda: rest(3)),
          ('th', lambda: (detach_h(n) for n in range(v2.TD))),
          ('fh2', lambda: (v2.frame(n) for n in range(TAIL0, TAIL0 + v2.TR))), ('tn', lambda: (v2.frame(n) for n in range(TAIL0 + v2.TR, TAIL0 + v2.TR + v2.TD))),
          ('fhn', lambda: (v2.frame(n) for n in range(TAIL0 + v2.TR + v2.TD, TAIL0 + 2 * v2.TR + v2.TD))),
          ('tw', lambda: (v2.frame(n) for n in range(TAIL0 + 2 * v2.TR + v2.TD, TAIL0 + 2 * v2.TR + 2 * v2.TD))), ('fhnw', lambda: (v2.frame(n) for n in range(TAIL0 + 2 * v2.TR + 2 * v2.TD, v2.TOTAL)))]
if __name__ == '__main__':
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s3', exist_ok=True)
    if sys.argv[1:2] == ['test']:
        c0 = detach_h(0); d = np.abs(c0.astype(int) - F0.astype(int)); print('Naht Schleife → Aufbau (Bild 0 gegen F): Mittel %.3f, grösste %d' % (d.mean(), d.max()))
        c1 = detach_h(v2.TD - 1); r = v2.frame(v2.T0 + v2.TD - 1); d = np.abs(c1.astype(int) - r.astype(int)); print('Ende der Ablösung gegen Video 2: Mittel %.3f, grösste %d' % (d.mean(), d.max()))
        tiles = [cv2.resize(detach_h(n), (640, 360), interpolation=cv2.INTER_AREA) for n in (0, 30, 55, 75, 100, 149)]
        cv2.imwrite('/home/claude/fhnw/t3_th.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[:3], axis=1), np.concatenate(tiles[3:], axis=1)], axis=0), cv2.COLOR_RGB2BGR))
    else:
        only = sys.argv[1:]; parts = []; total = 0
        for name, gen in SCENES:
            p = f'{OUT}/s3/{name}.mp4'; parts.append(p)
            if only and name not in only and os.path.exists(p): continue
            n = fx.scene(p, gen()); total += n; print(name, n, flush=True)
        fx.concat(parts, f'{OUT}/FHNW_Film.mp4'); print('fertig', total)
