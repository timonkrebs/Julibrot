# Musik-Bett für Video 3 aus dem Film «Vom Schnitt zum Körper»: nur Stellen ohne Sprecherstimme (Original-Ton alt.wav, dort reine Musik).
# Die Musik ist eine Schleife von genau 17.2 s (32 Schläge); besprochene Stellen werden durch dieselbe Stelle eines anderen Durchlaufs ersetzt.
import json, sys, numpy as np, soundfile as sf
D = '/home/claude/jb/ton/film/de-viewer'; OUT = '/home/claude/fhnw/musik'
SR = 44100; T = 17.2; LEN = 58.5; STEP = 0.01
def load():
    x, sr = sf.read(f'{D}/alt.wav', dtype='float32'); assert sr == SR
    v, _ = sf.read(f'{D}/hq5_stimme.wav', dtype='float32'); m, _ = sf.read(f'{D}/hq5_musik.wav', dtype='float32')
    return x, v.mean(axis=1), m.mean(axis=1)
def rms_db(a, win):
    n = int(SR * win); k = len(a) // n; return 10 * np.log10((a[:k * n] ** 2).reshape(k, n).mean(axis=1) + 1e-12)
def clean_mask(v, m):
    """je 10 ms: keine Stimme (auch nicht kurz davor/danach: Absenkung der Musik läuft 0.45 s vor und 1.0 s nach) und Musik in voller Lautstärke"""
    ev = rms_db(v, STEP); voiced = ev > -48
    k = len(voiced); bad = np.zeros(k, bool); idx = np.nonzero(voiced)[0]
    for i in idx: bad[max(0, i - 50):min(k, i + 105)] = True          # 0.5 s davor, 1.05 s danach
    em = rms_db(m, 0.5); low = np.repeat(em < -29.5, 50)[:k]; bad[:len(low)] |= low
    return ~bad
def plan(clean, t0, lo=128.0, hi=292.0, ns=range(-4, 5)):
    """für jede Stelle τ den Durchlauf n wählen (Quelle t0 + τ + n·T sauber), mit möglichst wenigen Wechseln (dynamische Programmierung)"""
    K = int(round(LEN / STEP)); ns = list(ns); INF = 1e9
    ok = np.zeros((len(ns), K), bool)
    for a, n in enumerate(ns):
        s = t0 + n * T; i0 = int(round(s / STEP))
        if s < lo or s + LEN > hi + 1e-9 and False: pass
        j = np.arange(K) + i0; good = (j >= int(lo / STEP)) & (j < min(len(clean), int(hi / STEP)))
        ok[a, good] = clean[j[good]]
    cost = np.where(ok[:, 0], np.abs(np.array(ns)) * 0.01, INF); back = np.zeros((len(ns), K), np.int8)
    for k in range(1, K):
        best = int(np.argmin(cost)); sw = cost[best] + 1.0
        new = np.where(cost <= sw, cost, sw); back[:, k] = np.where(cost <= sw, np.arange(len(ns)), best)
        cost = np.where(ok[:, k], new + np.abs(np.array(ns)) * 1e-5, INF)
    if cost.min() >= INF / 2: return None
    a = int(np.argmin(cost)); seq = np.zeros(K, int)
    for k in range(K - 1, -1, -1): seq[k] = ns[a]; a = back[a, k]
    runs = []; s = 0
    for k in range(1, K + 1):
        if k == K or seq[k] != seq[s]: runs.append((round(s * STEP, 2), round(k * STEP, 2), int(seq[s]))); s = k
    return float(cost.min()), runs
if __name__ == '__main__':
    x, v, m = load(); clean = clean_mask(v, m)
    iv = []; s = None
    for i, c in enumerate(clean):
        if c and s is None: s = i
        if (not c or i == len(clean) - 1) and s is not None:
            if (i - s) * STEP >= 1.0: iv.append((round(s * STEP, 2), round(i * STEP, 2)))
            s = None
    print('saubere Stücke ≥ 1 s (128–292 s):', [q for q in iv if 128 <= q[0] <= 292])
    res = []
    for t0 in np.arange(128.0, 234.0, 0.05):
        p = plan(clean, float(t0))
        if p: res.append((len(p[1]), -min(b - a for a, b, _ in p[1]), round(float(t0), 2), p[1]))
    res.sort(); print('Kandidaten:', len(res))
    for r in res[:12]: print(r[0], 'Stücke, kürzestes %.2f s, Start %.2f s (Phase %.2f):' % (-r[1], r[2], r[2] % T), r[3])
    json.dump([(r[2], r[3]) for r in res[:200]], open(f'{OUT}/kandidaten.json', 'w'))
