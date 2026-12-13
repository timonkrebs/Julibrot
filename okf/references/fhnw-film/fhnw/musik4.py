# Musik für Video 3, zweite Fassung: Anfang und Schluss wie in den Filmen.
#  0 … DROP     Titel wie in den Filmen (Fassung 3b des Musik-Erzeugers, Formeln aus dem Chatverlauf): Klangschale, Orgelpunkt, der Anfang der
#               Toccata BWV 565 langsam auf der Orgel (in h-Moll, der Tonart dieses Films), im letzten Takt der verminderte Septakkord. Neu erzeugt,
#               weil diese Stelle in den Filmen unter der Sprecherstimme liegt.
#  DROP … END   Musik aus dem Film selbst (nur stimmfreie Stellen, Schleife 17.2 s), ab dem Tonika-Takt: i i VI III iv V | iv iv i i VI III iv V | (noch einmal)
#  END          Schlussakkord des Films (dort Cis-Dur, hier zwei Halbtöne tiefer = H-Dur), ausklingend.
import sys, json, math; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, scipy.signal as sg, musik
SR, T, OUT = musik.SR, musik.T, musik.OUT
BAR = T / 8; G = BAR / 16; KEY = 59                                  # Takt 2.15 s; h-Moll
LEN = float(sys.argv[1]) if len(sys.argv) > 1 else 59.5
END = 55.5; NB = 22; DROP = END - NB * BAR                           # Schlussakkord, wenn FHNW steht; davor 22 Takte aus dem Film → Einsatz bei 8.2 s
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def ramp(n, up=True):
    x = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(1, n), dtype=np.float32)); return x if up else x[::-1]
def harmonics(freq, n, amps, decays=None):
    t = np.arange(n, dtype=np.float32) / SR; out = np.zeros(n, np.float32)
    for k, a in enumerate(amps, 1):
        f = freq * k
        if f > 0.40 * SR: break
        w = np.sin((2 * np.pi * f) * t, dtype=np.float32)
        if decays is not None: w *= np.exp(-decays[k - 1] * t, dtype=np.float32)
        out += a * w
    return out
def edges(x, a, r):
    na, nr = max(1, int(a * SR)), max(1, int(r * SR)); x[:na] *= ramp(na); x[-nr:] *= ramp(nr, False); return x
def in_range(pc, lo, hi): return next(m for m in range(lo, hi + 1) if m % 12 == pc % 12)
ORGAN = {"plenum": [1, 0.8, 0.45, 0.55, 0.12, 0.3, 0.06, 0.22, 0.04, 0.1, 0, 0.1, 0, 0, 0, 0.07], "floete": [1, 0.3, 0.35, 0.08, 0.1, 0.03, 0.02], "pedal": [1, 0.75, 0.4, 0.35, 0.15, 0.15, 0.06, 0.08]}
def organ(m, dur, reg="plenum"):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = f_of(m); amps = ORGAN[reg]
    x = harmonics(f * 2 ** (-4 / 1200), n, amps) + harmonics(f * 2 ** (4 / 1200), n, amps)
    x += 0.5 * np.sin(2 * np.pi * 2.01 * f * t, dtype=np.float32) * np.exp(-t / 0.022, dtype=np.float32)
    return edges(x.astype(np.float32), 0.012 if reg != "pedal" else 0.03, min(0.09, dur * 0.3))
def bowl(m, dur):                                                    # Klangschale (Näherung): Grundton und unharmonische Teiltöne, lang ausklingend
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; f = f_of(m); x = np.zeros(n, np.float32)
    for r, a, d in ((1.0, 1.0, 1.1), (2.67, 0.42, 2.2), (4.9, 0.16, 3.6), (1.005, 0.5, 1.1)): x += a * np.sin(2 * np.pi * f * r * t, dtype=np.float32) * np.exp(-d * t, dtype=np.float32)
    return edges(x, 0.004, 0.2)
rng = np.random.default_rng(7)
def noise_band(n, lo, hi):
    x = rng.standard_normal(n).astype(np.float32)
    sos = sg.butter(2, [lo, hi], "bandpass", fs=SR, output="sos") if lo and hi else sg.butter(2, lo, "highpass", fs=SR, output="sos")
    return sg.sosfilt(sos, x).astype(np.float32)
def impact():
    n = int(2.2 * SR); t = np.arange(n, dtype=np.float32) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 34 * np.exp(-t / 0.06)) / SR) * np.exp(-t / 0.45); crash = noise_band(n, 2500, None) * np.exp(-t / 0.7) * 0.22
    x = (boom + crash).astype(np.float32); r = int(0.3 * SR); x[-r:] *= ramp(r, False); return x
def riser(dur):
    n = int(dur * SR); t = np.arange(n, dtype=np.float32) / SR; u = t / dur; fc = 250 * (9000 / 250) ** u; out = np.zeros(n, np.float32)
    for lo, hi in ((200, 500), (500, 1200), (1200, 2800), (2800, 6000), (6000, 11000)):
        c = math.sqrt(lo * hi); out += noise_band(n, lo, hi) * np.exp(-0.5 * ((np.log(c) - np.log(fc)) / 0.55) ** 2).astype(np.float32)
    tone = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (1.5 * u)) / SR) * 0.25
    return ((out + tone) * (u ** 2.2)).astype(np.float32)
class Mix:
    def __init__(self, total):
        self.n = int(total * SR); self.dry = np.zeros((self.n, 2), np.float32); self.send = np.zeros((self.n, 2), np.float32)
    def add(self, t, x, gain=1.0, pan=0.0, rev=0.0):
        i = int(round(t * SR))
        if i < 0: x = x[-i:]; i = 0
        j = min(self.n, i + len(x))
        if j <= i: return
        x = x[: j - i]; th = (pan + 1) * math.pi / 4; l, r = math.cos(th) * gain, math.sin(th) * gain
        self.dry[i:j, 0] += l * x; self.dry[i:j, 1] += r * x
        if rev: self.send[i:j, 0] += rev * l * x; self.send[i:j, 1] += rev * r * x
    def out(self, wet=0.30):
        n_ir = int(2.3 * SR); t = np.arange(n_ir, dtype=np.float32) / SR
        ir = np.stack([sg.sosfilt(sg.butter(2, [250, 5200], "bandpass", fs=SR, output="sos"), np.random.default_rng(s).standard_normal(n_ir)) for s in (1, 2)], axis=1) * np.exp(-t * (6.9 / 1.9))[:, None]
        ir[: int(0.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :]
        w = np.stack([sg.fftconvolve(self.send[:, c], ir[:, c])[: self.n] for c in (0, 1)], axis=1).astype(np.float32)
        return self.dry + wet * w
def toccata_slow(M, t, Tn, span, gain=1.0, pan=0.0):
    u = min(0.3, span / 14.0); notes = []
    for st, d in ((7, 1), (5, 1), (7, 4), (5, 1), (3, 1), (2, 1), (0, 1), (-1, 2)):
        M.add(t, organ(Tn + st, d * u + 0.06), gain, pan, rev=0.9); notes.append((round(t, 3), Tn + st)); t += d * u
    M.add(t, organ(Tn, max(0.5, span - 12 * u) + 0.4), gain, pan, rev=0.9); notes.append((round(t, 3), Tn)); return notes
def dim7_rise(M, t0, dur, Tn, gain=0.8):
    for k, st in enumerate((-1, 2, 5, 8, 11, 14)):
        tk = t0 + k * dur / 9
        M.add(tk, organ(Tn + st, t0 + dur - tk + 0.12), gain * (0.7 + 0.06 * k), (-0.5, 0.5, -0.3, 0.3, -0.1, 0.1)[k], rev=0.8)
def rms_db(a): return 10 * np.log10(float((a ** 2).mean()) + 1e-12)

if __name__ == '__main__':
    n_out = int(round(LEN * SR)); out = np.zeros((n_out, 2), np.float32)
    # ── 1) Titel ──
    tb = DROP / 4                                                    # vier Takte, wie in den Filmen (dort 2.4 s je Takt, hier 2.05 s)
    M = Mix(DROP + 3.0)
    M.add(0.0, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    notes = toccata_slow(M, 0.25, in_range(KEY, 74, 85), 3 * tb - 0.25, 1.2)
    for b in range(4):
        last = b == 3; root = KEY + (7 if last else 0); tri = [59, 62, 66] if not last else [58, 61, 66]      # h-Moll; Dominante Fis mit Leitton (ais cis fis)
        for k, m in enumerate(tri): M.add(b * tb, organ(m, tb * 0.98, "floete"), 0.42, (-0.5, 0.0, 0.5)[k], rev=0.7)
        M.add(b * tb, organ(in_range(root, 33, 44), tb * 0.98, "pedal"), 0.75, 0.0, rev=0.4)
    dim7_rise(M, 3 * tb, tb, in_range(KEY, 62, 73), 0.6)
    title = M.out()
    # ── 2) Einsatz: Einschlag, Klangschale, Mordent auf der Quinte in zwei Oktaven (wie an jedem Szenenanfang der Filme) ──
    D = Mix(6.0)
    D.add(0.0, impact(), 0.55, 0.0, rev=0.5); D.add(0.0, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    for o, g in ((0, 1.1), (12, 0.7)):
        A = in_range(KEY + 7, 69, 80) + o
        for k, (st_, d) in enumerate(((0, 0.5), (-2, 0.5), (0, 7.0))): D.add((0, 0.5, 1.0)[k] * G, organ(A + st_, d * G + 0.04), g * 0.5, 0.15 - 0.3 * (o > 0), rev=0.8)
    drop = D.out()
    # ── 3) Bett aus dem Film: ab Tonika-Takt (Film 184.9 s), 22 Takte ──
    x, v, m = musik.load(); clean = musik.clean_mask(v, m)
    T0 = 86 * BAR; XA, XB = 0.060, 0.010; LO, HI = 182.44, 234.0; K = NB * 16 + 3; NS = list(range(-3, 4)); INF = 1e9
    def cell_ok(t):
        a, b = t - XA - 0.01, t + G + 0.01
        return a >= LO and b <= HI and bool(clean[int(a / musik.STEP):int(b / musik.STEP) + 1].all())
    ok = np.array([[cell_ok(T0 + k * G + n * T) for k in range(K)] for n in NS])
    cost = np.where(ok[:, 0], np.abs(np.array(NS)) * 0.02, INF); back = np.zeros((len(NS), K), int)
    for k in range(1, K):
        best = int(np.argmin(cost)); sw = cost[best] + 1.0
        back[:, k] = np.where(cost <= sw, np.arange(len(NS)), best); cost = np.where(ok[:, k], np.minimum(cost, sw) + np.abs(np.array(NS)) * 0.02, INF)
    assert cost.min() < INF / 2, 'keine lückenlose Abdeckung'
    a = int(np.argmin(cost)); seq = [0] * K
    for k in range(K - 1, -1, -1): seq[k] = NS[a]; a = back[a, k]
    runs = []; s = 0
    for k in range(1, K + 1):
        if k == K or seq[k] != seq[s]: runs.append((s, k, seq[s])); s = k
    PRE = 0.02; nb = int(round((K * G + PRE) * SR)); bed = np.zeros((nb, 2), np.float32); plan = []
    for (k0, k1, n) in runs:
        i0 = 0 if k0 == 0 else int(round((k0 * G - XA + PRE) * SR)); i1 = nb if k1 == K else int(round((k1 * G - XB + PRE) * SR))
        w = np.ones(i1 - i0, np.float32); L = int(round((XA - XB) * SR))
        if k0 > 0: w[:L] = np.linspace(0, 1, L, endpoint=False)
        if k1 < K: w[-L:] = np.linspace(1, 0, L, endpoint=False)
        src0 = int(round((T0 - PRE + i0 / SR + n * T) * SR)); bed[i0:i1] += x[src0:src0 + (i1 - i0)] * w[:, None]
        plan.append((round(i0 / SR - PRE, 2), round(i1 / SR - PRE, 2), round(T0 + i0 / SR - PRE + n * T, 2), n))
    # ── 4) Schlussakkord aus dem Film: Absenkung und Ausblenden zurückrechnen, zwei Halbtöne tiefer ──
    fa, fb = 345.45, 347.49; seg = x[int(fa * SR):int(fb * SR)].copy(); tt = fa + np.arange(len(seg)) / SR
    g = np.clip((tt - 345.61) / 1.0, 0, 1); duck_db = -9.0 * (0.5 + 0.5 * np.cos(np.pi * g)); duck_db[tt < 345.61] = -9.0
    u = np.clip((tt - (347.904 - 1.1)) / 1.1, 0, 1); fade = 0.5 + 0.5 * np.cos(np.pi * u)
    seg = seg / (10 ** (duck_db / 20) * fade)[:, None]
    e = musik.rms_db(seg.mean(axis=1), 0.01); on = int(np.argmax(np.diff(e[20:60]))) + 21        # Einsatz des Akkords: grösster Anstieg zwischen 345.65 und 346.05 s
    t_on = fa + on * 0.01; chord = seg[int((t_on - fa - 0.012) * SR):]
    chord = np.stack([sg.resample_poly(chord[:, c], 55, 49) for c in (0, 1)], axis=1).astype(np.float32)   # 2^(2/12) länger = zwei Halbtöne tiefer
    chord[:int(0.006 * SR)] *= ramp(int(0.006 * SR))[:, None]
    # ── 5) Zusammensetzen ──
    def put(dst, t, src, gain=1.0):
        i = int(round(t * SR)); j = min(len(dst), i + len(src))
        if j > i: dst[i:j] += gain * src[: j - i]
    bed_g = 1.0; lvl_bed = rms_db(bed[int(2 * SR):int(40 * SR)])
    g_title = 10 ** ((lvl_bed - 1.5 - rms_db(title[int(0.3 * SR):int(DROP * SR)])) / 20)       # Titel 1.5 dB unter dem Bett, wie die ruhigeren Teile der Filme
    tail = title[int(DROP * SR):].copy(); k = len(tail); tail *= ramp(k, False)[:, None] ** 2          # Nachhall des Titels klingt in den Einsatz hinein
    put(out, 0.0, np.concatenate([title[:int(DROP * SR)], tail]), g_title)
    put(out, DROP, drop, g_title * 0.9)
    bedx = bed.copy(); cut = int(round((NB * BAR + PRE) * SR)); fo = int(0.12 * SR); bedx[cut:cut + fo] *= ramp(fo, False)[:, None]; bedx[cut + fo:] = 0
    bedx[:int(PRE * SR)] *= ramp(int(PRE * SR))[:, None]
    put(out, DROP - PRE, bedx, bed_g)
    C = Mix(BAR + 3.0); dim7_rise(C, 0.0, BAR, in_range(KEY, 62, 73), 0.8); C.add(BAR - 2.0, riser(2.0), 0.9, 0.0, rev=0.4); cad = C.out()
    cad[int(BAR * SR):] *= (ramp(len(cad) - int(BAR * SR), False)[:, None] ** 2)
    put(out, END - BAR, cad, g_title * 0.55)
    lvl_ch = rms_db(chord[int(0.6 * SR):int(1.6 * SR)]); g_ch = 10 ** ((lvl_bed - 0.5 - lvl_ch) / 20)
    hold = min(len(chord), int(1.80 * SR)); ch = chord[:hold].copy(); rel = int(0.45 * SR); ch[-rel:] *= ramp(rel, False)[:, None]    # Akkord 1.8 s gehalten, dann losgelassen
    put(out, END - 0.012, ch, g_ch)
    # Ausklang: der gehaltene Akkord verhallt (Raumantwort 2.6 s), kein blosses Ausblenden
    n_ir = int(3.6 * SR); t = np.arange(n_ir, dtype=np.float32) / SR
    ir = np.stack([sg.sosfilt(sg.butter(2, [200, 6000], "bandpass", fs=SR, output="sos"), np.random.default_rng(s).standard_normal(n_ir)) for s in (5, 6)], axis=1) * np.exp(-t * (6.9 / 3.4))[:, None]
    ir[: int(0.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :]
    src = ch.copy(); src[:int(0.4 * SR)] *= ramp(int(0.4 * SR))[:, None]
    hall = np.stack([sg.fftconvolve(src[:, c], ir[:, c]) for c in (0, 1)], axis=1).astype(np.float32)
    i_rel = hold; h_lvl = rms_db(hall[i_rel:i_rel + int(0.3 * SR)]); c_lvl = rms_db(ch[int(0.6 * SR):int(1.3 * SR)])
    put(out, END - 0.012, hall, g_ch * 10 ** ((c_lvl - 6.0 - h_lvl) / 20))                  # Nachhall setzt 7 dB unter dem Akkord an und klingt über gut 2 s aus
    k = int(0.6 * SR); out[-k:] *= ramp(k, False)[:, None]
    # Begrenzer mit Vorschau: einzelne Spitzen (Einschlag, Einsatz des Schlussakkords) sanft zurücknehmen
    pk = np.abs(out).max(axis=1); w = int(0.006 * SR); env = np.maximum.reduce([np.roll(pk, d) for d in range(-w, w + 1, max(1, w // 6))])
    gr = np.minimum(1.0, 0.36 / np.maximum(env, 1e-9)); h = np.hanning(int(0.03 * SR)); h /= h.sum(); gr = np.minimum(gr, np.convolve(gr, h, mode='same')); out *= gr[:, None]
    sf.write(f'{OUT}/bett2_roh.wav', out, SR, subtype='FLOAT')
    json.dump(dict(drop=DROP, end=END, bar=BAR, toccata=notes, plan=plan, akkord_einsatz_film=round(t_on, 3)), open(f'{OUT}/plan2.json', 'w'), indent=1)
    N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    print('Einsatz %.2f s, Schlussakkord %.2f s | Toccata:' % (DROP, END), ' '.join('%s%d@%.2f' % (N[m_ % 12], m_ // 12 - 1, t_) for t_, m_ in notes))
    print('Bett-Stücke:', plan)
    print('Schlussakkord im Film ab %.2f s | Pegel Bett %.1f dB, Titel %.1f dB, Akkord %.1f dB' % (t_on, lvl_bed, rms_db(out[int(0.3 * SR):int(DROP * SR)]), rms_db(out[int((END + 0.6) * SR):int((END + 1.6) * SR)])))
    print('Pegel je 1 s:', ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 1.0)))
