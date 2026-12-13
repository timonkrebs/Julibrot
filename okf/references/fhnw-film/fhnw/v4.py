# Video 3, zweite Fassung: wie v3, dazu (1) ein Lichtzeichen, wenn sich ein Buchstabe vom vorigen gelöst hat, (2) Schluss 1 s länger (Musik klingt aus)
import sys, os, json; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, v2, v3
S, W, H, YC, TD = v2.S, fx.W_, fx.H_, v2.YC, v2.TD
gray = lambda f: cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
def layers(j, n):
    """Ablösung des Buchstabens j (1 = H, 2 = N, 3 = W), Bild n: (übrige stehende Buchstaben, stehender Nachbar j−1, sich lösender Buchstabe), Massstab"""
    e = fx.smoother(n / (TD - 1)); rest, A, B = v2.blank(), v2.blank(), v2.blank()
    if j == 1:
        s = S ** e; X = lambda p: W / 2 + (p - W / 2) * s / S + (1 - e) * v3.D0[0]; Y = YC + (1 - e) * v3.D0[1]
        v3.put(A, v2.REST[0], s, v2.CEN[0], (X(v2.P(0, 1) + e * (v2.P(0, 2) - v2.P(0, 1))), Y))
        a = (v2.CEN[0][0] + e * (v2.CEN[1][0] - v2.CEN[0][0]), v2.CEN[0][1] + e * (v2.CEN[1][1] - v2.CEN[0][1]))
        v3.put(B, fx.get(0, n), s, a, (X(v2.P(0, 1) + e * (v2.P(1, 2) - v2.P(0, 1))), Y))
        return rest, A, B, s
    for i in range(j):
        v2.standing(A if i == j - 1 else rest, i, v2.P(i, j) + e * (v2.P(i, j + 1) - v2.P(i, j)))
    a = (v2.CEN[j - 1][0] + e * (v2.CEN[j][0] - v2.CEN[j - 1][0]), v2.CEN[j - 1][1] + e * (v2.CEN[j][1] - v2.CEN[j - 1][1]))
    v2.place(B, v2.small(None, fx.get(j - 1, n)), a, (v2.P(j - 1, j) + e * (v2.P(j, j + 1) - v2.P(j - 1, j)), YC))
    return rest, A, B, S
def measure(j):
    """je Bild: Anteil der Tinte des sich lösenden Buchstabens, der noch auf dem stehenden liegt; Ränder (rechter Rand von A, linker Rand von B)"""
    out = []
    for n in range(TD):
        _, A, B, s = layers(j, n); ga, gb = gray(A), gray(B); ma, mb = ga > 40, gb > 40
        ov = float((ma & mb).sum()) / max(1, int(mb.sum())); ea, eb = fx.extent(A), fx.extent(B)
        ys, xs = np.nonzero(ma & mb); cx, cy = (float(xs.mean()), float(ys.mean())) if len(xs) > 30 else (None, None)
        out.append(dict(n=n, ov=round(ov, 4), xr=ea[1], xl=eb[0], y0=min(ea[2], eb[2]), y1=max(ea[3], eb[3]), cx=cx, cy=cy, s=round(s, 4)))
    return out
if __name__ == '__main__' and sys.argv[1:2] == ['measure']:
    M = {}
    for j in (1, 2, 3):
        M[j] = measure(j); r = M[j]
        print('FHNW'[j], 'Überlappung je 10 Bilder:', ' '.join('%.2f' % r[n]['ov'] for n in range(0, TD, 10)))
        print('   Lücke (linker Rand neu − rechter Rand alt) je 10 Bilder:', ' '.join('%d' % (r[n]['xl'] - r[n]['xr']) for n in range(0, TD, 10)))
    json.dump(M, open('/home/claude/fhnw/split.json', 'w'))

# ── Lichtzeichen bei der Trennung ───────────────────────────────────────────────────────────────
SPLIT = json.load(open('/home/claude/fhnw/split.json')) if os.path.exists('/home/claude/fhnw/split.json') else None
CORE, GLOW = np.array([255, 246, 228], np.float32), np.array([255, 196, 120], np.float32)       # heller Kern, warmer Schein (wie die Fäden)
RISE, HOLD, FALL = 5, 3, 26                                                                       # Bilder: aufgehen, stehen, verklingen
def cue(j):
    """Bild, an dem sich die Ränder trennen; Mitte der Fuge je Bild danach (geglättet); Höhe"""
    r = SPLIT[str(j)]; gap = np.array([q['xl'] - q['xr'] for q in r], np.float32)
    n0 = next(n for n in range(TD) if all(gap[n:] >= -4))
    xm = np.array([(q['xl'] + q['xr']) / 2 for q in r], np.float32); k = np.ones(7, np.float32) / 7; xs = np.convolve(np.pad(xm, 3, mode='edge'), k, mode='valid')
    y0 = float(np.median([q['y0'] for q in r[n0:]])); y1 = float(np.median([q['y1'] for q in r[n0:]]))
    return n0, xs, y0, y1
CUE = {j: cue(j) for j in (1, 2, 3)} if SPLIT else {}
def env(d):
    if d < 0: return 0.0
    if d < RISE: return fx.smooth(d / RISE)
    if d < RISE + HOLD: return 1.0
    return float((1 - fx.smooth((d - RISE - HOLD) / FALL)) ** 1.6) if d < RISE + HOLD + FALL else 0.0
def seam(canvas, x, y0, y1, a, grow):
    """senkrechte Lichtfuge bei x zwischen y0 und y1, Stärke a (0…1), grow: wie weit sie von der Mitte her aufgegangen ist"""
    if a <= 0.003: return
    yc, hh = (y0 + y1) / 2, (y1 - y0) / 2 * 1.08 * (0.35 + 0.65 * grow); xa, xb = int(max(0, x - 90)), int(min(W, x + 91)); ya, yb = int(max(0, yc - hh - 4)), int(min(H, yc + hh + 5))
    dx = (np.arange(xa, xb, dtype=np.float32) - x)[None, :]; dy = np.abs((np.arange(ya, yb, dtype=np.float32) - yc) / hh)[:, None]
    v = np.clip(1 - dy ** 2.2, 0, 1) ** 0.9
    core = np.exp(-0.5 * (dx / 1.5) ** 2) * v; glow = (0.55 * np.exp(-0.5 * (dx / 6.0) ** 2) + 0.22 * np.exp(-0.5 * (dx / 22.0) ** 2)) * v ** 1.5
    L = np.clip(a * (core[..., None] * CORE + glow[..., None] * GLOW) / 255.0, 0, 1)
    roi = canvas[ya:yb, xa:xb].astype(np.float32); canvas[ya:yb, xa:xb] = np.clip(np.rint(255 - (255 - roi) * (1 - L)), 0, 255).astype(np.uint8)   # «screen»: Licht addiert sich
def detach(j, n, mark=True):
    rest, A, B, s = layers(j, n)
    if not mark or j not in CUE: return np.maximum(np.maximum(rest, A), B)
    n0, xs, y0, y1 = CUE[j]; a = env(n - n0)
    if a > 0.003:                                           # der neue Buchstabe leuchtet kurz auf
        k = 1 + 0.30 * a; B = cv2.convertScaleAbs(B, alpha=k, beta=0); B = np.maximum(B, np.array(fx.BG, np.uint8))
    c = np.maximum(np.maximum(rest, A), B)
    seam(c, float(xs[min(n, TD - 1)]), y0, y1, a, fx.smooth((n - n0) / RISE))
    return c
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    for j in (1, 2, 3): print('FHNW'[j], 'Trennung bei Bild', CUE[j][0], '(%.1f s nach Beginn der Ablösung)' % (CUE[j][0] / 30), 'Fuge x', [round(float(CUE[j][1][n])) for n in (CUE[j][0], min(TD - 1, CUE[j][0] + 15), TD - 1)], 'y', round(CUE[j][2]), round(CUE[j][3]))
    d0 = detach(1, 0); print('Bild 0 gegen v3:', int(np.abs(d0.astype(int) - v3.detach_h(0).astype(int)).max()), '| Bild 149:', int(np.abs(detach(1, 149).astype(int) - v3.detach_h(149).astype(int)).max()),
                             '| N Bild 149 gegen v2:', int(np.abs(detach(2, 149).astype(int) - v2.frame(v2.T0 + 2 * TD + v2.TR - 1).astype(int)).max()))
    tiles = []
    for j in (1, 3):
        n0 = CUE[j][0]
        for d in (-2, 3, 7, 14, 24):
            f = detach(j, n0 + d); x = int(CUE[j][1][n0 + d]); x0 = int(np.clip(x - 480, 0, W - 960)); t = f[150:930, x0:x0 + 960]
            tiles.append(cv2.resize(t, (640, 520), interpolation=cv2.INTER_AREA))
    cv2.imwrite('/home/claude/fhnw/t4_cue.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[:5], axis=1), np.concatenate(tiles[5:], axis=1)], axis=0), cv2.COLOR_RGB2BGR))

if __name__ == '__main__' and not sys.argv[1:]:
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s4', exist_ok=True)
    HOLD = v2.TE + 30                                     # Schlussbild 1 s länger: die Musik klingt aus
    last = v2.frame(v2.TOTAL - 1)
    new = {'th': lambda: (detach(1, n) for n in range(TD)), 'tn': lambda: (detach(2, n) for n in range(TD)), 'tw': lambda: (detach(3, n) for n in range(TD)),
           'fhnw': lambda: (last for _ in range(HOLD))}
    assert all(int(np.abs(v2.frame(n).astype(int) - last.astype(int)).max()) == 0 for n in (v2.TOTAL - v2.TE, v2.TOTAL - 40))      # Schluss steht still
    parts = []; total = 0
    for name, gen in v3.SCENES:
        if name in new:
            p = f'{OUT}/s4/{name}.mp4'; n = fx.scene(p, new[name]()); print(name, n, flush=True)
        else:
            p = f'{OUT}/s3/{name}.mp4'; assert os.path.exists(p), p
        parts.append(p)
    fx.concat(parts, f'{OUT}/FHNW_Film2.mp4'); print('fertig')
