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
END = 55.5; NB = 22; DROP = END - NB * BAR; PREROLL = 1               # ein Takt Vorlauf des Betts vor dem Einsatz                           # Schlussakkord, wenn FHNW steht; davor 22 Takte aus dem Film → Einsatz bei 8.2 s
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
    # Fassung 3 (nach «zu holprig»): keine harten Wechsel mehr. Orgel und Film-Musik liegen im selben Takt-Raster und blenden ineinander:
    #   Anfang: Orgel im Raster (Achtel), das Bett kommt gedämpft schon einen Takt früher und öffnet sich über den Einsatz hinweg; kein Einschlag.
    #   Schluss: über den letzten zwei Takten tritt die Orgel dazu (iv, V), das Bett nimmt sich zurück; Schlussakkord H-Dur auf der Orgel, verhallend.
    n_out = int(round(LEN * SR)); out = np.zeros((n_out, 2), np.float32)
    def put(dst, t, src, gain=1.0):
        i = int(round(t * SR)); j = min(len(dst), i + len(src))
        if i < 0: src = src[-i:]; i = 0
        if j > i: dst[i:j] += gain * src[: j - i]
    lines = [DROP - k * BAR for k in range(4, -1, -1)]                       # Taktstriche vor dem Einsatz: −0.40, 1.75, 3.90, 6.05, 8.20 s
    E8 = BAR / 8
    # ── 1) Bett aus dem Film: ein Takt Vorlauf (iv), dann 22 Takte ab dem Tonika-Takt ──
    x, v, m = musik.load(); clean = musik.clean_mask(v, m)
    T0 = (86 - PREROLL) * BAR; XA, XB = 0.060, 0.010; LO, HI = 180.3, 234.0; K = (NB + PREROLL) * 16 + 3; NS = list(range(-3, 4)); INF = 1e9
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
    runs = []; s0 = 0
    for k in range(1, K + 1):
        if k == K or seq[k] != seq[s0]: runs.append((s0, k, seq[s0])); s0 = k
    PRE = 0.02; nb = int(round((K * G + PRE) * SR)); bed = np.zeros((nb, 2), np.float32); plan = []
    for (k0, k1, n) in runs:
        i0 = 0 if k0 == 0 else int(round((k0 * G - XA + PRE) * SR)); i1 = nb if k1 == K else int(round((k1 * G - XB + PRE) * SR))
        w = np.ones(i1 - i0, np.float32); L = int(round((XA - XB) * SR))
        if k0 > 0: w[:L] = np.linspace(0, 1, L, endpoint=False)
        if k1 < K: w[-L:] = np.linspace(1, 0, L, endpoint=False)
        src0 = int(round((T0 - PRE + i0 / SR + n * T) * SR)); bed[i0:i1] += x[src0:src0 + (i1 - i0)] * w[:, None]
        plan.append((round(i0 / SR - PRE, 2), round(i1 / SR - PRE, 2), round(T0 + i0 / SR - PRE + n * T, 2), n))
    tb0 = DROP - PREROLL * BAR - PRE; tbed = tb0 + np.arange(nb) / SR      # Zeit im Video je Probe des Betts
    lp = sg.sosfiltfilt(sg.butter(2, 320, 'lowpass', fs=SR, output='sos'), bed, axis=0).astype(np.float32)
    sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0, 1))
    open_ = sm((tbed - (DROP - 0.8)) / (4 * BAR + 0.8)) ** 0.55          # Fassung 4: die Dämpfung öffnet sich allmählich über vier Takte
    open__unused = sm((tbed - (DROP - 1.2)) / 2.2)                               # Dämpfung öffnet sich von kurz vor dem Einsatz über gut einen Takt
    lvl_in = -24 + 16 * sm((tbed - (DROP - PREROLL * BAR)) / (PREROLL * BAR)) + 8 * sm((tbed - DROP) / (4 * BAR))      # leise beginnen (−11 dB beim Einsatz), über vier Takte wachsen      # Lautstärke wächst vom Vorlauf bis 1.6 s nach dem Einsatz
    lp2 = sg.sosfiltfilt(sg.butter(2, 700, 'lowpass', fs=SR, output='sos'), bed, axis=0).astype(np.float32)
    close = sm((tbed - (END - 4.0 * BAR)) / (4.0 * BAR))                   # Schluss: im letzten Takt schliesst sich die Dämpfung wieder, das Bett tritt zurück
    lvl_out = -4.5 * sm((tbed - (END - 4 * BAR)) / (2 * BAR)) - 5.5 * sm((tbed - (END - 2 * BAR)) / (2 * BAR)) - 60 * sm((tbed - END) / 0.6)   # schon vier Takte vor dem Schluss zurücknehmen
    bedx = ((1 - open_)[:, None] * lp + open_[:, None] * ((1 - 0.8 * close)[:, None] * bed + (0.8 * close)[:, None] * lp2)) * (10 ** ((lvl_in + lvl_out) / 20))[:, None]
    put(out, tb0, bedx.astype(np.float32)); lvl_bed = rms_db(bed[int(6 * SR):int(40 * SR)])
    # ── 2) Orgel am Anfang: im Achtel-Raster des Betts; der letzte Ton (h) fällt auf den Taktstrich bei 3.9 s ──
    M = Mix(DROP + 8.0)
    M.add(0.0, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    t = lines[2] - 12 * E8; Tn = in_range(KEY, 74, 85); notes = []
    for st, d in ((7, 1), (5, 1), (7, 4), (5, 1), (3, 1), (2, 1), (0, 1), (-1, 2)):
        M.add(t, organ(Tn + st, d * E8 + 0.06), 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn + st)); t += d * E8
    M.add(t, organ(Tn, (lines[3] - t) + 0.9), 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn))
    segs = [(0.0, lines[1], 'i'), (lines[1], lines[2], 'i'), (lines[2], lines[3], 'i'), (lines[3], lines[4], 'V'), (lines[4], lines[4] + 3 * BAR, 'i')]
    for (ta, tb_, deg) in segs:
        root = KEY + (7 if deg == 'V' else 0); tri = [58, 61, 66] if deg == 'V' else [59, 62, 66]; d = tb_ - ta
        res = deg == 'i' and ta >= DROP - 1e-6                              # Auflösung: Tonika liegt zwei Takte und verklingt unter dem Bett
        for k, m_ in enumerate(tri):
            x_ = organ(m_, d * (1.0 if res else 0.98), "floete"); 
            if res: x_ *= (1 - sm(np.arange(len(x_)) / len(x_) * 1.15 - 0.1)).astype(np.float32)
            M.add(ta, x_, 0.42 * (1.9 if res else 1.0), (-0.5, 0.0, 0.5)[k], rev=0.7)
        p_ = organ(in_range(root, 33, 44), d * (1.0 if res else 0.98), "pedal")
        if res: p_ *= (1 - sm(np.arange(len(p_)) / len(p_) * 1.15 - 0.1)).astype(np.float32)
        M.add(ta, p_, 0.75 * (1.3 if res else 1.0), 0.0, rev=0.4)
    dim7_rise(M, lines[3], BAR, in_range(KEY, 62, 73), 0.6)
    title = M.out()
    g_org = 10 ** ((lvl_bed - 1.5 - rms_db(title[int(0.7 * SR):int(DROP * SR)])) / 20)
    put(out, 0.0, title, g_org)
    # ── 3) Orgel am Schluss: iv (leise), V mit dem verminderten Septakkord (anschwellend), dann H-Dur im vollen Werk, gehalten und verhallend ──
    C = Mix(2 * BAR + 9.0)
    for k, m_ in enumerate([59, 64, 67]): C.add(0.0, organ(m_, BAR * 0.99, "floete"), 0.30, (-0.5, 0.0, 0.5)[k], rev=0.7)          # iv: e-Moll (h e g)
    C.add(0.0, organ(in_range(KEY + 5, 33, 44), BAR * 0.99, "pedal"), 0.45, 0.0, rev=0.4)
    for k, m_ in enumerate([58, 61, 66]): C.add(BAR, organ(m_, BAR * 0.99, "floete"), 0.55, (-0.5, 0.0, 0.5)[k], rev=0.7)          # V: Fis-Dur (ais cis fis)
    C.add(BAR, organ(in_range(KEY + 7, 33, 44), BAR * 0.99, "pedal"), 0.75, 0.0, rev=0.4)
    dim7_rise(C, BAR, BAR, in_range(KEY, 62, 73), 0.8)
    HOLDS = 2.9
    def rel(x_, r=1.1):                                    # langsames Loslassen: der Akkord nimmt sich über 1.1 s zurück, dann bleibt der Raum
        k_ = int(r * SR); x_ = x_.copy(); x_[-k_:] *= ramp(k_, False) ** 1.5; return x_
    for k, m_ in enumerate([59, 63, 66, 71]): C.add(2 * BAR, rel(organ(m_, HOLDS, "plenum")), 1.0 if k < 3 else 0.8, (-0.5, 0.0, 0.5, 0.0)[k], rev=0.8)   # I: H-Dur (h dis fis h)
    C.add(2 * BAR, rel(organ(in_range(KEY, 33, 44), HOLDS, "pedal")), 0.75, 0.0, rev=0.4); C.add(2 * BAR, rel(organ(in_range(KEY, 33, 44) + 12, HOLDS, "pedal")), 0.6, 0.0, rev=0.5)
    C.add(2 * BAR, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    n_ir = int(3.6 * SR); tt = np.arange(n_ir, dtype=np.float32) / SR                                      # Schluss in einem grösseren Raum: Nachhall 3.4 s
    ir = np.stack([sg.sosfilt(sg.butter(2, [200, 6000], "bandpass", fs=SR, output="sos"), np.random.default_rng(q).standard_normal(n_ir)) for q in (5, 6)], axis=1) * np.exp(-tt * (6.9 / 3.4))[:, None]
    ir[: int(0.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :]
    cad = C.dry + 0.5 * np.stack([sg.fftconvolve(C.send[:, c], ir[:, c])[: C.n] for c in (0, 1)], axis=1).astype(np.float32)
    swell = 10 ** ((-4 + 4 * sm(np.arange(len(cad)) / SR / (2 * BAR))) / 20)                               # Orgel wächst über die zwei Takte heran
    ref = rms_db((cad * swell[:, None])[int((2 * BAR + 0.4) * SR):int((2 * BAR + 1.8) * SR)])
    put(out, END - 2 * BAR, cad * swell[:, None], 10 ** ((lvl_bed + 0.5 - ref) / 20))
    k = int(0.5 * SR); out[-k:] *= ramp(k, False)[:, None]
    pk = np.abs(out).max(axis=1); w = int(0.006 * SR); env = np.maximum.reduce([np.roll(pk, d) for d in range(-w, w + 1, max(1, w // 6))])
    gr = np.minimum(1.0, 0.36 / np.maximum(env, 1e-9)); h = np.hanning(int(0.03 * SR)); h /= h.sum(); gr = np.minimum(gr, np.convolve(gr, h, mode='same')); out *= gr[:, None]
    sf.write(f'{OUT}/bett4_roh.wav', out, SR, subtype='FLOAT')
    json.dump(dict(drop=DROP, end=END, bar=BAR, preroll=PREROLL, toccata=notes, plan=plan), open(f'{OUT}/plan4.json', 'w'), indent=1)
    N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    print('Taktstriche', [round(q, 2) for q in lines], '| Toccata:', ' '.join('%s%d@%.2f' % (N[m_ % 12], m_ // 12 - 1, t_) for t_, m_ in notes))
    print('Bett-Stücke:', plan)
    e = musik.rms_db(out.mean(axis=1), 0.25)
    print('Pegel je 0.5 s, 0–20 s:', ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[:40]))
    print('Pegel je 0.5 s, ab %.1f s:' % (END - 11), ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[int((END - 11) * 2):]))
    d = np.abs(np.diff(e[4:int((END + 2.5) * 4)])); i = int(np.argmax(d)); print('grösster Pegelsprung zwischen Viertelsekunden: %.1f dB bei %.2f s' % (d[i], (i + 5) * 0.25))
