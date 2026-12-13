# Musik für Video 3, Fassung 5: Übergänge wie im Film – und im richtigen Takt.
# Befund vom 10.12. abends: Mein Takt-Raster lag bisher 1.5 Schläge neben den Taktstrichen der Film-Musik (Szene 4 beginnt bei 129.795 s,
# nicht auf einem Vielfachen von 2.15 s). Einsatz und Schlussakkord fielen deshalb mitten in einen Takt – das war das «Holprige».
# Aufbau jetzt:
#   0 … D1      Titel: Orgel neu erzeugt (Formeln des Films); die letzten 1.1 s vor dem Einsatz, der Einschlag und der Szenenanfang sind der Film selbst
#               (Übergang Titel → Szene 1 bei 9.695 s, englische Fassung: dort ist die Stelle länger stimmfrei)
#   D1 … END    Szene 4 des Films (129.8–233.0 s, Takt 2.15 s, Folge iv iv i i VI III iv V), ab dem Tonika-Takt, nur stimmfreie Stellen, auf den Taktstrichen
#   END         nach dem vollen Dominant-Takt: Schlussakkord des Films (zwei Halbtöne tiefer, H-Dur), verhallend
import sys, json, math; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, scipy.signal as sg, musik, musik8a
from musik4 import organ, bowl, dim7_rise, Mix, ramp, in_range, rms_db
SR, OUT, STEP = musik.SR, musik.OUT, musik.STEP
KEY = 59; BAR = 2.15; G = BAR / 16; P = 8 * BAR
S4 = 129.795; S4_END = S4 + 48 * BAR; S1 = 9.695; S1_BEAT = (47.495 - 9.695) / 18 / 4          # Szene 1: 18 Takte, Schlag 0.525 s
LEN = float(sys.argv[1]) if len(sys.argv) > 1 else 59.5; END = 55.5
SW16 = 5                                                    # Wechsel vom echten Szenenanfang in Szene 4: beim 6. Sechzehntel des Tonika-Takts
MID = SW16 * G * (S1_BEAT / (BAR / 4)) + (6 * BAR - SW16 * G) + 16 * BAR; D1 = END - MID
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0, 1))
def put(dst, t, src, gain=1.0):
    i = int(round(t * SR)); j = min(len(dst), i + len(src))
    if i < 0: src = src[-i:]; i = 0
    if j > i: dst[i:j] += gain * src[: j - i]
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); xe, ce = musik8a.load('en'); X = {'de': xd, 'en': xe}; C = {'de': cd, 'en': ce}
    n_out = int(round(LEN * SR)); out = np.zeros((n_out, 2), np.float32)
    # ── 1) Szene 4 im richtigen Raster: je Sechzehntel eine saubere Quelle (Sprache, Durchlauf) ──
    XA, XB = 0.060, 0.010; p0 = 2 * 16 + SW16; K = (6 * 16 - SW16) + 16 * 16 + 3; LO, HI = S4 + BAR, S4_END - 2 * BAR - 0.05
    cand = [(l, k) for l in ('de', 'en') for k in range(6)]
    def src_t(k, cell): q = p0 + cell; return S4 + k * P + (q % 128) * G        # Stelle im Film für Zelle cell aus Durchlauf k (Lage im Durchlauf bleibt)
    def ok(l, k, cell):
        t = src_t(k, cell); a, b = t - XA - 0.01, t + G + 0.01
        return a >= LO and b <= HI and bool(C[l][int(a / STEP):int(b / STEP) + 1].all())
    okm = np.array([[ok(l, k, c) for c in range(K)] for (l, k) in cand]); INF = 1e9
    pref = np.array([0.0 if l == 'de' else 0.004 for (l, k) in cand])
    cost = np.where(okm[:, 0], pref, INF); back = np.zeros((len(cand), K), int)
    for c in range(1, K):
        # weiter in derselben Quelle heisst: gleiche Sprache und der Film läuft einfach weiter (über das Durchlauf-Ende hinweg in den nächsten Durchlauf)
        wrap = (p0 + c) % 128 == 0; new = np.full(len(cand), INF); bk = np.zeros(len(cand), int); best = int(np.argmin(cost)); sw = cost[best] + 1.0
        for i, (l, k) in enumerate(cand):
            j = cand.index((l, k - 1)) if (wrap and k >= 1) else (i if not wrap else -1)
            stay = cost[j] if j >= 0 else INF
            if stay <= sw: new[i], bk[i] = stay, j
            else: new[i], bk[i] = sw, best
        cost = np.where(okm[:, c], new + pref, INF); back[:, c] = bk
    assert cost.min() < INF / 2, 'keine lückenlose Abdeckung'
    i = int(np.argmin(cost)); seq = [0] * K
    for c in range(K - 1, -1, -1): seq[c] = i; i = back[i, c]
    runs = []; s0 = 0
    for c in range(1, K + 1):
        cont = c < K and (seq[c] == seq[c - 1] if (p0 + c) % 128 else cand[seq[c]] == (cand[seq[c - 1]][0], cand[seq[c - 1]][1] + 1))
        if not cont: runs.append((s0, c, seq[s0])); s0 = c
    nb = int(round(K * G * SR)); bed = np.zeros((nb, 2), np.float32); plan = []
    for (c0, c1, i) in runs:
        l, k = cand[i]; i0 = 0 if c0 == 0 else int(round((c0 * G - XA) * SR)); i1 = nb if c1 == K else int(round((c1 * G - XB) * SR))
        w = np.ones(i1 - i0, np.float32); L = int(round((XA - XB) * SR))
        if c0 > 0: w[:L] = np.linspace(0, 1, L, endpoint=False)
        if c1 < K: w[-L:] = np.linspace(1, 0, L, endpoint=False)
        t_src = src_t(k, c0) + (i0 / SR - c0 * G); a = int(round(t_src * SR)); bed[i0:i1] += X[l][a:a + (i1 - i0)] * w[:, None]
        plan.append((round(i0 / SR, 2), round(i1 / SR, 2), l, round(t_src, 2)))
    t_bed = D1 + SW16 * G * (S1_BEAT / (BAR / 4))            # Video-Zeit, an der Zelle 0 des Betts beginnt
    end_i = int(round((END - t_bed) * SR)); fo = int(0.10 * SR); bedx = bed.copy(); bedx[end_i:end_i + fo] *= ramp(fo, False)[:, None]; bedx[end_i + fo:] = 0
    L0 = int(0.05 * SR); bedx[:L0] *= np.linspace(0, 1, L0)[:, None]
    put(out, t_bed - 0.06, np.concatenate([np.zeros((int(0.06 * SR) - L0, 2), np.float32), bedx]) if False else bedx, 1.0) if False else None
    put(out, t_bed - 0.055, bedx[int(0 * SR):], 1.0) if False else None
    # Überblendung echter Szenenanfang → Bett: 50 ms, endet 10 ms vor dem Rasterpunkt
    bed_in = bed.copy(); bed_in[end_i:end_i + fo] *= ramp(fo, False)[:, None]; bed_in[end_i + fo:] = 0
    pre = int(0.06 * SR); src_pre = X[cand[runs[0][2]][0]][int(round((src_t(cand[runs[0][2]][1], 0) - 0.06) * SR)):][:pre].copy()
    wpre = np.concatenate([np.linspace(0, 1, int(0.05 * SR), endpoint=False), np.ones(pre - int(0.05 * SR))]).astype(np.float32)
    put(out, t_bed - 0.06, np.concatenate([src_pre * wpre[:, None], bed_in]))
    lvl_bed = rms_db(bed[int(4 * SR):int(40 * SR)])
    # ── 2) Echter Übergang Titel → Szene 1 (englische Fassung): Absenkung unter der Stimme zurückgerechnet, ab 8.55 s ──
    fa, fb = 8.50, S1 + SW16 * G * (S1_BEAT / (BAR / 4)) - 0.010; seg = xe[int(fa * SR):int(fb * SR)].copy(); tt = fa + np.arange(len(seg)) / SR
    g = np.clip((tt - 8.12) / 1.0, 0, 1); seg *= (10 ** (9.0 * (0.5 + 0.5 * np.cos(np.pi * g)) / 20))[:, None]            # Stimme endet 8.02 s; die Musik kam im Film über 1 s zurück
    wr = sm((tt - 8.60) / 0.45).astype(np.float32); wo = np.ones(len(seg), np.float32); L = int(0.05 * SR); wo[-L:] = np.linspace(1, 0, L, endpoint=False)
    put(out, D1 - (S1 - fa), seg * (wr * wo)[:, None])
    # ── 3) Titel neu erzeugt (Fassung 6): auf das Bild gelegt ──
    #   0.25–3.85 s  Toccata-Anfang; ab T_RISE (die Fäden werden sichtbar) steigt die Orgel an: Dominant-Akkord und der verminderte Septakkord bauen sich
    #   von unten auf und schwellen an; ab etwa 7.1 s (die rote Ebene blendet aus, der Körper wächst nach unten) übernimmt der Übergang des Films.
    #   Damit die Orgel beim Überblenden in den Film nicht gegen sich selbst schwebt, setzen meine Töne um ganze Vielfache von 432 Schwingungen früher ein
    #   als im Film: Dann liegen beide Schwingungen (auch die zwei leicht verstimmten Pfeifenreihen) genau übereinander.
    f_of = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)
    Dt = D1 + 0.004                                        # gemessen: Die Orgel des Films liegt 4 ms hinter meiner Rechnung – so deckt sie sich (Korrelation 0.30 genau bei 0 ms)
    TB = S1 / 4; t4 = Dt - TB; T_RISE = 4.35
    def early(t_film, m_, want):                           # Einsatz vor t_film, möglichst nah an want, phasengleich mit dem Ton des Films
        d = 432.0 / f_of(m_); k_ = max(0, round((t_film - want) / d)); return t_film - k_ * d
    def swell(x_, dur_up, lo=0.4):                          # Ton schwillt an (Lautstärke, nicht Tonhöhe): von lo auf 1 über dur_up Sekunden
        n_ = min(len(x_), int(dur_up * SR)); e_ = np.ones(len(x_), np.float32); e_[:n_] = lo + (1 - lo) * sm(np.arange(n_) / n_); return x_ * e_
    M = Mix(D1 + 4.0); M.add(0.0, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    t = 0.25; Tn = in_range(KEY, 74, 85); notes = []
    for st, d in ((7, 1), (5, 1), (7, 4), (5, 1), (3, 1), (2, 1), (0, 1), (-1, 2)):
        M.add(t, organ(Tn + st, d * 0.3 + 0.06), 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn + st)); t += d * 0.3
    hb = organ(Tn, (T_RISE + 1.6 - t)); k_ = int(1.6 * SR); hb[-k_:] *= ramp(k_, False) ** 1.5                 # das gehaltene h klingt aus, während der Anstieg beginnt
    M.add(t, hb, 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn))
    for (ta, tb_) in ((0.0, 2.2), (2.2, T_RISE + 1.0)):                                                        # Tonika: leiser Akkord und Orgelpunkt
        for k, m_ in enumerate([59, 62, 66]):
            x_ = organ(m_, (tb_ - ta) * 0.98, "floete")
            if tb_ > T_RISE: kk = int(1.2 * SR); x_[-kk:] *= ramp(kk, False)
            M.add(ta, x_, 0.42, (-0.5, 0.0, 0.5)[k], rev=0.7)
    M.add(0.0, organ(in_range(KEY, 33, 44), 2.2 * 0.98, "pedal"), 0.75, 0.0, rev=0.4); M.add(2.2, organ(in_range(KEY, 33, 44), (t4 - 2.2) * 0.99, "pedal"), 0.75, 0.0, rev=0.4)   # Orgelpunkt h bis zum letzten Takt
    rise = []
    for k, m_ in enumerate([58, 61, 66]):                                                                      # Dominante (ais cis fis), im Film ab t4
        t_on = early(t4, m_, T_RISE + 0.15 * k); x_ = swell(organ(m_, Dt - t_on - 0.02 * TB, "floete"), 2.0, 0.6); M.add(t_on, x_, 0.42, (-0.5, 0.0, 0.5)[k], rev=0.7); rise.append((round(t_on, 2), m_))
    M.add(t4, organ(in_range(KEY + 7, 33, 44), TB * 0.98, "pedal"), 0.75, 0.0, rev=0.4)
    Td = in_range(KEY, 62, 73)
    for k, st in enumerate((-1, 2, 5, 8, 11, 14)):                                                             # verminderter Septakkord, im Film ab t4 alle 0.27 s ein Ton
        t_film = t4 + k * TB / 9; t_on = early(t_film, Td + st, T_RISE + 0.25 + 0.42 * k)
        x_ = swell(organ(Td + st, Dt - t_on + 0.12), 1.8, 0.5); M.add(t_on, x_, 0.6 * (0.7 + 0.06 * k), (-0.5, 0.5, -0.3, 0.3, -0.1, 0.1)[k], rev=0.8); rise.append((round(t_on, 2), Td + st))
    title = M.out()
    tv = np.arange(len(title)) / SR; title *= (10 ** ((-3.0 + 3.0 * sm((tv - 3.5) / 3.5)) / 20))[:, None].astype(np.float32)    # der Titel beginnt etwas leiser und wächst bis zum Übergang
    band = lambda z: sg.sosfiltfilt(sg.butter(3, [250, 1400], 'band', fs=SR, output='sos'), z, axis=0)
    a0, a1 = int((D1 - 1.05) * SR), int((D1 - 0.55) * SR); r0 = int((8.65 - fa) * SR)
    ref = rms_db(band(seg[r0:r0 + (a1 - a0)])); cur = rms_db(band(title[a0:a1])); g_t = 10 ** ((ref - cur) / 20)
    wt = (1 - sm((tv - (D1 - (S1 - 8.60))) / 0.45)).astype(np.float32)
    put(out, 0.0, title * wt[:, None], g_t)
    # Anlauf (Rauschen, das heller und lauter wird): im Film über den letzten Titel-Takt; hier dasselbe, bis der Film übernimmt
    from musik4 import riser
    hi = lambda z: sg.sosfiltfilt(sg.butter(3, 3500, 'high', fs=SR, output='sos'), z, axis=0)
    rz = riser(TB); rz2 = np.stack([rz, rz], axis=1); i0 = int((8.75 - (S1 - TB)) * SR); i1 = int((9.25 - (S1 - TB)) * SR)
    g_r = 10 ** ((rms_db(hi(seg[int((8.75 - fa) * SR):int((9.25 - fa) * SR)])) - rms_db(hi(rz2[i0:i1]))) / 20) * 0.8
    tr = t4 + np.arange(len(rz2)) / SR; wz = np.sqrt(np.clip(1 - sm((tr - (D1 - (S1 - 8.60))) / 0.45), 0, 1)).astype(np.float32)
    put(out, t4, rz2 * wz[:, None], g_r)
    # ── 4) Schluss: verminderter Septakkord der Orgel über dem Dominant-Takt (wie im Film), dann der Schlussakkord des Films ──
    Cm = Mix(BAR + 3.0); dim7_rise(Cm, 0.0, BAR, in_range(KEY, 62, 73), 0.8); cad = Cm.out(); cad[int(BAR * SR):] *= (ramp(len(cad) - int(BAR * SR), False)[:, None] ** 2)
    put(out, END - BAR, cad, g_t * 0.42)
    fa2, fb2 = 345.45, 347.49; sg2 = xd[int(fa2 * SR):int(fb2 * SR)].copy(); t2 = fa2 + np.arange(len(sg2)) / SR
    g2 = np.clip((t2 - 345.61) / 1.0, 0, 1); dk = -9.0 * (0.5 + 0.5 * np.cos(np.pi * g2)); dk[t2 < 345.61] = -9.0
    u2 = np.clip((t2 - (347.904 - 1.1)) / 1.1, 0, 1); sg2 = sg2 / (10 ** (dk / 20) * (0.5 + 0.5 * np.cos(np.pi * u2)))[:, None]
    e = musik.rms_db(sg2.mean(axis=1), 0.01); on = int(np.argmax(np.diff(e[20:60]))) + 21; t_on = fa2 + on * 0.01
    chord = sg2[int((t_on - fa2 - 0.012) * SR):]; chord = np.stack([sg.resample_poly(chord[:, c], 55, 49) for c in (0, 1)], axis=1).astype(np.float32)
    chord[:int(0.006 * SR)] *= ramp(int(0.006 * SR))[:, None]
    hold = min(len(chord), int(1.85 * SR)); ch = chord[:hold].copy(); rel = int(0.7 * SR); ch[-rel:] *= (ramp(rel, False) ** 1.3)[:, None]
    g_ch = 10 ** ((lvl_bed - 0.5 - rms_db(chord[int(0.6 * SR):int(1.6 * SR)])) / 20)
    put(out, END - 0.012, ch, g_ch)
    n_ir = int(3.6 * SR); ti = np.arange(n_ir, dtype=np.float32) / SR
    ir = np.stack([sg.sosfilt(sg.butter(2, [200, 6000], "bandpass", fs=SR, output="sos"), np.random.default_rng(q).standard_normal(n_ir)) for q in (5, 6)], axis=1) * np.exp(-ti * (6.9 / 3.4))[:, None]
    ir[: int(0.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :]
    srcc = ch.copy(); srcc[:int(0.4 * SR)] *= ramp(int(0.4 * SR))[:, None]; hall = np.stack([sg.fftconvolve(srcc[:, c], ir[:, c]) for c in (0, 1)], axis=1).astype(np.float32)
    put(out, END - 0.012, hall, g_ch * 10 ** ((rms_db(ch[int(0.6 * SR):int(1.3 * SR)]) - 6.0 - rms_db(hall[hold:hold + int(0.3 * SR)])) / 20))
    k = int(0.6 * SR); out[-k:] *= ramp(k, False)[:, None]
    pk = np.abs(out).max(axis=1); w = int(0.006 * SR); env = np.maximum.reduce([np.roll(pk, d) for d in range(-w, w + 1, max(1, w // 6))])
    gr = np.minimum(1.0, 0.40 / np.maximum(env, 1e-9)); h = np.hanning(int(0.03 * SR)); h /= h.sum(); gr = np.minimum(gr, np.convolve(gr, h, mode='same')); out *= gr[:, None]
    sf.write(f'{OUT}/bett6_roh.wav', out, SR, subtype='FLOAT')
    json.dump(dict(drop=D1, end=END, bar=BAR, t_bed=t_bed, p0=p0, toccata=notes, anstieg=rise, plan=plan, titel_gain_db=round(20 * math.log10(g_t), 1)), open(f'{OUT}/plan6.json', 'w'), indent=1)
    print('Einsatz %.3f s, Schluss %.2f s, Bett ab %.3f s | Titel %+.1f dB angepasst | Schlussakkord im Film ab %.2f s' % (D1, END, t_bed, 20 * math.log10(g_t), t_on))
    N_ = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; print('Anstieg der Orgel (Einsätze):', ' '.join('%s%d@%.2f' % (N_[m_ % 12], m_ // 12 - 1, t_) for t_, m_ in sorted(rise)))
    print('Pegel je 0.5 s, 0–16 s:', ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[:32]))
    print('Pegel je 0.5 s, ab %.1f s:' % (END - 5), ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[int((END - 5) * 2):]))
