# Musik-Bett bauen: Fenster 182.73 … 241.23 s des Films; wo gesprochen wird, dieselbe Stelle eines anderen Durchlaufs (Vielfache von 17.2 s).
# Wechsel nur auf dem Sechzehntel-Raster, kurz vor dem Einsatz, mit 50 ms Überblendung.
import sys, json; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, musik
SR, T, OUT = musik.SR, musik.T, musik.OUT
G = T / 128; T0 = 85 * 16 * G                      # Sechzehntel 0.134375 s; Start auf einem Taktanfang (182.75 s)
LEN = float(sys.argv[1]) if len(sys.argv) > 1 else 58.5
PRE = 0.02; XA, XB = 0.060, 0.010                  # Vorlauf; Überblendung von 60 bis 10 ms vor dem Rasterpunkt
SRC_LO, SRC_HI = 182.44, 234.0                     # nur Stellen, an denen die Schleife nachweislich dieselbe ist
x, v, m = musik.load(); clean = musik.clean_mask(v, m)
def cell_ok(t):                                    # Zelle eines Sechzehntels samt Überblend-Rand: Quelle sauber?
    a, b = t - XA - 0.01, t + G + 0.01
    if a < SRC_LO or b > SRC_HI: return False
    return bool(clean[int(a / musik.STEP):int(b / musik.STEP) + 1].all())
K = int(np.ceil((LEN + PRE) / G)) + 1; NS = list(range(-3, 4)); INF = 1e9
ok = np.array([[cell_ok(T0 + k * G + n * T) for k in range(K)] for n in NS])
cost = np.where(ok[:, 0], np.abs(np.array(NS)) * 0.02, INF); back = np.zeros((len(NS), K), int)
for k in range(1, K):
    best = int(np.argmin(cost)); sw = cost[best] + 1.0
    back[:, k] = np.where(cost <= sw, np.arange(len(NS)), best); new = np.minimum(cost, sw)
    cost = np.where(ok[:, k], new + np.abs(np.array(NS)) * 0.02, INF)
assert cost.min() < INF / 2, 'keine lückenlose Abdeckung'
a = int(np.argmin(cost)); seq = [0] * K
for k in range(K - 1, -1, -1): seq[k] = NS[a]; a = back[a, k]
runs = []; s = 0
for k in range(1, K + 1):
    if k == K or seq[k] != seq[s]: runs.append((s, k, seq[s])); s = k
n_out = int(round(LEN * SR)); out = np.zeros((n_out, 2), np.float32); wsum = np.zeros(n_out, np.float32)
t_of = lambda i: T0 - PRE + i / SR                 # Film-Zeit der Ausgabe-Probe i (Durchlauf 0)
plan = []
for (k0, k1, n) in runs:
    g0, g1 = T0 + k0 * G, T0 + k1 * G              # Film-Zeit (Durchlauf 0) der Rasterpunkte an den Rändern
    i0 = 0 if k0 == 0 else int(round((g0 - XA - (T0 - PRE)) * SR)); i1 = n_out if k1 == K else min(n_out, int(round((g1 - XB - (T0 - PRE)) * SR)))
    w = np.ones(i1 - i0, np.float32); L = int(round((XA - XB) * SR))
    if k0 > 0: w[:L] = np.linspace(0, 1, L, endpoint=False)
    if k1 < K and i1 < n_out: w[-L:] = np.linspace(1, 0, L, endpoint=False)
    src0 = int(round((t_of(i0) + n * T) * SR)); out[i0:i1] += x[src0:src0 + (i1 - i0)] * w[:, None]; wsum[i0:i1] += w
    plan.append(dict(aus=[round(i0 / SR, 3), round(i1 / SR, 3)], film=[round(t_of(i0) + n * T, 3), round(t_of(i1) + n * T, 3)], durchlauf=n))
assert abs(wsum - 1).max() < 1e-3, float(abs(wsum - 1).max())
sf.write(f'{OUT}/bett_roh.wav', out, SR, subtype='FLOAT'); json.dump(plan, open(f'{OUT}/plan.json', 'w'), indent=1)
print('Stücke', len(plan), '| am Platz (Durchlauf 0): %.1f s von %.1f s' % (sum(p['aus'][1] - p['aus'][0] for p in plan if p['durchlauf'] == 0), LEN))
for p in plan: print('  %6.2f–%6.2f s  aus Film %7.2f–%7.2f s  (Durchlauf %+d)' % (*p['aus'], *p['film'], p['durchlauf']))
# Prüfung: Stimm-Spur an allen verwendeten Stellen still? Pegel des Betts je 2 s; Nähte: Spektral-Sprung gegen übliche Rasterpunkte
vmax = -200.0
for p in plan:
    seg = v[int(p['film'][0] * SR):int(p['film'][1] * SR)]; vmax = max(vmax, float(musik.rms_db(seg, 0.05).max()))
print('lauteste 50 ms der Stimm-Spur an den verwendeten Stellen: %.1f dB (Stimme sonst um −17 dB)' % vmax)
mono = out.mean(axis=1); print('Pegel je 2 s:', ' '.join('%.0f' % q for q in musik.rms_db(mono, 2.0)))
def flux(i):                                       # Spektral-Sprung über einen Punkt (je 40 ms davor/danach)
    n = int(0.04 * SR); a = np.abs(np.fft.rfft(mono[i - n:i] * np.hanning(n))); b = np.abs(np.fft.rfft(mono[i:i + n] * np.hanning(n)))
    return float(np.sqrt(((np.log1p(200 * b) - np.log1p(200 * a)) ** 2).mean()))
grid = [int(round((PRE + k * G - 0.035) * SR)) for k in range(2, K - 2)]; fl = np.array([flux(i) for i in grid])
seams = [int(round((PRE + k0 * G - 0.035) * SR)) for (k0, k1, n) in runs if k0 > 0]
print('Spektral-Sprung an den Nähten:', ' '.join('%.2f' % flux(i) for i in seams), '| übliche Rasterpunkte: Median %.2f, 90 %% %.2f, grösster %.2f' % (np.median(fl), np.percentile(fl, 90), fl.max()))
