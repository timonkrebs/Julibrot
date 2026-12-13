# Musik für Video 3, Fassung 13 (Film 13): wie Fassung 12, aber die Flöten setzen genau mit dem Beginn des Verdrehens ein (Morph ab 12.00 s): Die Gruppe
#   ab Video 11.70 s erklingt erst ab ihrem dritten Ton, auf dem Schlag bei 11.97 s; ihre ersten zwei Töne und ihr Glockenschlag (samt Echos) sind weg.
#   Lautstärke wie bisher dem Einblenden folgend (bei 12 s rund −6 dB, bei 13.2 s −3.5 dB, bei 14.7 s −0.8 dB).
# Musik für Video 3, Fassung 12 (Film 12): wie Fassung 11, aber jede Flöten-Gruppe mit allen 11 Tönen nachgebaut ([T U L] × 3 + [T U], an/floete7.py →
#   lead_cells3.npz). In Film 11 klangen die Töne 7–11 der drei entfernten Gruppen noch voll.
# Musik für Video 3, Fassung 11 (Film 11): wie Fassung 10, aber die Flöten-Gruppen (samt Glockenschlag und Echos) beginnen erst bei Sekunde 13, wenn sich der
#   Körper zu verdrehen beginnt: Die drei Gruppen davor (Video 8.9, 10.2, 11.7 s) sind ganz abgezogen (Modell je Gruppe: an/floete5.py); die Gruppen bei 13.2 und
#   14.7 s behalten ihre Stärke aus Fassung 10 (−3.3 und −0.6 dB), danach volle Stärke. Der Sequenzer blendet wie in Fassung 10 ein.
# Fassung 10 (Film 10): Beide schnellen Stimmen setzen am Anfang des Mittelteils leise ein und wachsen bis 15.4 s auf ihre
#   bisherige Stärke: (1) der Sequenzer (durchlaufende Sechzehntel, die Fugenfigur) ab dem Einschlag 9 dB zurückgenommen; sein Klang ist aus der Musik selbst
#   bestimmt (an/seq*.py: alle Töne aus Akkord und Takt, eine Ausgleichsrechnung über die sprechfreien Stellen; er trägt dort 31 % der Energie im Band
#   250–7500 Hz; Grundtöne nach dem Abziehen im Median 16 dB kleiner). (2) die Orgelflöte in Dreiergruppen samt Glockenschlägen 12 dB zurückgenommen.
# Fassung 9 (Zwischenstand): die schnelle Melodie (Orgelflöte in Dreiergruppen, samt ihren Glockenschlägen) setzt am
#   Anfang des Mittelteils leise ein: 12 dB zurückgenommen bei 8.8 s, gleichmässig wachsend, ab 15.4 s wie bisher. Dazu ist die Melodie der deutschen Fassung
#   exakt nachgebaut (an/floete*.py: Töne am Unterschied de − en abgelesen, dort hebt sich die Begleitung auf; Grundtöne der Flöte im Film danach im Median
#   18 dB kleiner) und wird im ersten Stück des Betts anteilig abgezogen. Begleitung, Schlagzeug und alles Spätere bleiben unverändert.
# Musik für Video 3, Fassung 8 (Film 9): wie Fassung 7, aber die Glockenläufe («Klimpertöne») erklingen nur noch beim Loslösen (39.5, 45.0, 50.5 s).
#   Die Läufe der Film-Musik an den anderen Stellen (Video 15.7, 19.8, 22.3, 32.9, 37.0, 54.2 s) sind exakt nachgebaut und abgezogen (an/lauf.py, an/lauf2.py:
#   Formeln des Erzeugers bei 48 kHz, je Teilton Stärke und Phase an den Film angepasst, Hall aus der Raumantwort des Erzeugers) – der Rest der Musik bleibt,
#   wie er war. Die Glocken nach dem Einschlag (Fassung 7) entfallen ebenfalls.
# Musik für Video 3, Fassung 7 (Film 8). Gegenüber Fassung 6 (musik9.py):
#   – Die hohen Glockentöne («Klimpertöne»), die beim ersten Loslösen (39.5 s) erklingen, sind der Glockenlauf aus dem Film (Anfang der Toccata als
#     Glockenspiel: fis e d cis h ais h, vierte Oktave über dem eingestrichenen; steht im Film 0.9 s nach Beginn jeder langen Sprechpause). Er erklingt
#     jetzt genauso beim zweiten und dritten Loslösen (45.0 und 50.5 s), nachgebaut mit den Formeln des Films. Der Lauf, der im Bett 0.35 s vor dem
#     dritten Loslösen lag, fällt weg: Das Stück davor läuft dort 0.7 s länger.
#   – Titel: Toccata etwas rascher; die Orgel steigt schon an, während der Hauptkörper fertig wird (erste Töne 3.5–3.9 s statt 3.9–4.9 s).
#   – Übergang in den Mittelteil ausgeschmückt: Orgellauf aufwärts in den Einschlag, Wirbel, Glocken durch den Dreiklang nach dem Einschlag, Nachhall.
# Ursprünglicher Kopf (Fassung 5): Übergänge wie im Film – und im richtigen Takt.
# Befund vom 10.12. abends: Mein Takt-Raster lag bisher 1.5 Schläge neben den Taktstrichen der Film-Musik (Szene 4 beginnt bei 129.795 s,
# nicht auf einem Vielfachen von 2.15 s). Einsatz und Schlussakkord fielen deshalb mitten in einen Takt – das war das «Holprige».
# Aufbau jetzt:
#   0 … D1      Titel: Orgel neu erzeugt (Formeln des Films); die letzten 1.1 s vor dem Einsatz, der Einschlag und der Szenenanfang sind der Film selbst
#               (Übergang Titel → Szene 1 bei 9.695 s, englische Fassung: dort ist die Stelle länger stimmfrei)
#   D1 … END    Szene 4 des Films (129.8–233.0 s, Takt 2.15 s, Folge iv iv i i VI III iv V), ab dem Tonika-Takt, nur stimmfreie Stellen, auf den Taktstrichen
#   END         nach dem vollen Dominant-Takt: Schlussakkord des Films (zwei Halbtöne tiefer, H-Dur), verhallend
import sys, json, math; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, scipy.signal as sg, musik, musik8a
from musik4 import organ, bowl, dim7_rise, Mix, ramp, in_range, rms_db, harmonics, noise_band, ORGAN, edges
SR, OUT, STEP = musik.SR, musik.OUT, musik.STEP
KEY = 59; BAR = 2.15; G = BAR / 16; P = 8 * BAR
S4 = 129.795; S4_END = S4 + 48 * BAR; S1 = 9.695; S1_BEAT = (47.495 - 9.695) / 18 / 4          # Szene 1: 18 Takte, Schlag 0.525 s
LEN = float(sys.argv[1]) if len(sys.argv) > 1 else 59.5; END = 55.5
SW16 = 5                                                    # Wechsel vom echten Szenenanfang in Szene 4: beim 6. Sechzehntel des Tonika-Takts
MID = SW16 * G * (S1_BEAT / (BAR / 4)) + (6 * BAR - SW16 * G) + 16 * BAR; D1 = END - MID
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(np.clip(u, 0, 1))
DET = (39.5, 45.0, 50.5)                                      # Bild: Beginn der drei Ablösungen (H, N, W)
G_RUN, WET_RUN = 0.095, 0.45                                 # Glocken: Lautstärke aus dem Film gemessen (an/kal.py), Hallanteil
f_of = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)
def bell(m, dur):                                           # Glocke des Films
    n = int(dur * SR); x = harmonics(f_of(m), n, [1.0, 0.42, 0.20, 0.09], [2.6, 4.5, 7.0, 10.0]); a = int(0.002 * SR); x[:a] *= ramp(a); r = int(0.05 * SR); x[-r:] *= ramp(r, False); return x
def organ_co(m, t_start, dur, reg, t_ref):                 # Orgelton ab t_start, phasengleich mit einem Ton derselben Höhe, der bei t_ref begonnen hat
    n = int(dur * SR); t = (round(t_start * SR) - round(t_ref * SR)) / SR + np.arange(n) / SR; x = np.zeros(n)
    for c in (-4, 4):
        fr = f_of(m) * 2 ** (c / 1200)
        for k, a in enumerate(ORGAN[reg], 1):
            if a and fr * k < 0.40 * SR: x += a * np.sin(2 * np.pi * fr * k * t)
    return edges(x.astype(np.float32), 0.012, min(0.09, dur * 0.3))
def klimper(t_det):                                         # der Glockenlauf, so gelegt und eingeblendet wie beim ersten Loslösen: (Beginn, Klang)
    R = Mix(4.5); T = in_range(KEY, 86, 97); STEPT = BAR / 32 * 1.5
    for k, stp in enumerate((7, 5, 3, 2, 0, -1, 0)): R.add(0.5 + k * STEPT, bell(T + stp, 1.3), 0.5 - 0.03 * k, -0.8 + 1.6 * k / 6, rev=0.9)
    y = R.out(WET_RUN); t0 = t_det + 0.005 - (0.5 + 3 * STEPT)                # der vierte Ton (cis) fällt 5 ms nach den Beginn der Ablösung
    tt = t0 + np.arange(len(y)) / SR; y *= np.clip((tt - (t_det - 0.051)) / 0.050, 0, 1).astype(np.float32)[:, None]   # wie im Bett: die ersten drei Töne klingen nur als Nachklang herein
    return t0, y
def put(dst, t, src, gain=1.0):
    i = int(round(t * SR)); j = min(len(dst), i + len(src))
    if i < 0: src = src[-i:]; i = 0
    if j > i: dst[i:j] += gain * src[: j - i]
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); xe, ce = musik8a.load('en'); X = {'de': xd, 'en': xe}; C = {'de': cd, 'en': ce}
    import pickle; xdc = xd.copy()                              # deutsche Fassung ohne die drei Glockenläufe, die im Bett vorkommen (Film 182.30, 196.94, 210.14 s)
    for lab_, (i0_, R_) in pickle.load(open('/home/claude/fhnw/an/laeufe.pkl', 'rb')).items(): xdc[i0_:i0_ + len(R_)] -= R_
    XC = {'de': xdc, 'en': xe}; t_bed0 = D1 + SW16 * G * (S1_BEAT / (BAR / 4)); kept = []
    n_out = int(round(LEN * SR)); out = np.zeros((n_out, 2), np.float32)
    # ── 1) Szene 4 im richtigen Raster: je Sechzehntel eine saubere Quelle (Sprache, Durchlauf) ──
    XA, XB = 0.060, 0.010; p0 = 2 * 16 + SW16; K = (6 * 16 - SW16) + 16 * 16 + 3; LO, HI = S4 + BAR, S4_END - 2 * BAR - 0.05
    cand = [(l, k) for l in ('de', 'en') for k in range(6)]
    def src_t(k, cell): q = p0 + cell; return S4 + k * P + (q % 128) * G        # Stelle im Film für Zelle cell aus Durchlauf k (Lage im Durchlauf bleibt)
    def ok(l, k, cell):
        if (l, k) == ('de', 4) and 300 <= cell < 312: return False            # dort stünde der Glockenlauf des Films 0.35 s vor dem dritten Loslösen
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
    # Melodie am Anfang zurücknehmen: Modell der deutschen Melodie (Film 181–195 s) im ersten Stück anteilig abziehen
    A0, TV_A, TV_B = 12.0, 8.8, 15.4; l0_, k0_ = cand[runs[0][2]]; assert l0_ == 'de'; t_src0 = src_t(k0_, 0); LEADM = np.load('/home/claude/fhnw/an/lead_de.npy'); iL = int(181.0 * SR)
    tvL = t_bed0 + ((iL + np.arange(len(LEADM))) / SR - t_src0); att = 10 ** (-A0 * (1 - np.clip((tvL - TV_A) / (TV_B - TV_A), 0, 1)) / 20)
    xdf = xdc.copy(); CZ = np.load('/home/claude/fhnw/an/lead_cells3.npz'); P11 = np.load('/home/claude/fhnw/an/lead_cell_1170.npz'); T_FL = 13.0; fl_log = []
    for st_, cell_ in zip(CZ['starts'], CZ['cells']):                                        # jede Flöten-Gruppe einzeln: vor Sekunde 13 ganz weg, danach wie in Fassung 10
        assert len(cell_) == len(LEADM); tv_c = t_bed0 + (float(st_) - t_src0)
        if abs(float(st_) - float(P11['start'])) < 1e-6:                                    # die Gruppe, die ins Verdrehen fällt: erst ab Ton 3 (11.97 s)
            rem = P11['bell'].astype(np.float64) + P11['fa'] + (1 - att)[:, None] * P11['fb']; tag = 'ab Ton 3, %.1f dB' % (20 * np.log10(att[int((float(st_) + 0.5 - 181.0) * SR)]))
        elif tv_c < T_FL: rem = cell_; tag = 'weg'
        else: rem = (1 - att)[:, None] * cell_; tag = '%.1f dB' % (20 * np.log10(att[int((float(st_) + 0.3 - 181.0) * SR)]))
        xdf[iL:iL + len(cell_)] -= rem.astype(np.float32); fl_log.append((round(tv_c, 2), tag))
    print('Flöten-Gruppen (Beginn im Video, Stärke):', fl_log); XF = {'de': xdf, 'en': xe}
    A_S = 9.0; att_seq = lambda tv_: 10 ** (-A_S * (1 - np.clip((tv_ - D1) / (TV_B - D1), 0, 1)) / 20)              # Sequenzer: ab dem Einschlag −9 dB, bis 15.4 s auf 0 dB
    SEQ4 = np.load('/home/claude/fhnw/an/seq_de.npy'); iS = int(round(185.5 * SR)); tvS = t_bed0 + ((iS + np.arange(len(SEQ4))) / SR - t_src0)
    xdf[iS:iS + len(SEQ4)] -= ((1 - att_seq(tvS))[:, None] * SEQ4).astype(np.float32)
    for (c0, c1, i) in runs:
        l, k = cand[i]; i0 = 0 if c0 == 0 else int(round((c0 * G - XA) * SR)); i1 = nb if c1 == K else int(round((c1 * G - XB) * SR))
        w = np.ones(i1 - i0, np.float32); L = int(round((XA - XB) * SR))
        if c0 > 0: w[:L] = np.linspace(0, 1, L, endpoint=False)
        if c1 < K: w[-L:] = np.linspace(1, 0, L, endpoint=False)
        t_src = src_t(k, c0) + (i0 / SR - c0 * G); a = int(round(t_src * SR)); tv0 = t_bed0 + i0 / SR
        keep = abs(tv0 - (DET[0] - 0.05)) < 0.15                   # das Stück, das genau beim ersten Loslösen beginnt, behält seinen Lauf
        if keep: kept.append(round(tv0, 2))
        bed[i0:i1] += (X if keep else (XF if c0 == runs[0][0] else XC))[l][a:a + (i1 - i0)] * w[:, None]
        plan.append((round(i0 / SR, 2), round(i1 / SR, 2), l, round(t_src, 2)))
    t_bed = D1 + SW16 * G * (S1_BEAT / (BAR / 4))            # Video-Zeit, an der Zelle 0 des Betts beginnt
    end_i = int(round((END - t_bed) * SR)); fo = int(0.10 * SR); bedx = bed.copy(); bedx[end_i:end_i + fo] *= ramp(fo, False)[:, None]; bedx[end_i + fo:] = 0
    L0 = int(0.05 * SR); bedx[:L0] *= np.linspace(0, 1, L0)[:, None]
    put(out, t_bed - 0.06, np.concatenate([np.zeros((int(0.06 * SR) - L0, 2), np.float32), bedx]) if False else bedx, 1.0) if False else None
    put(out, t_bed - 0.055, bedx[int(0 * SR):], 1.0) if False else None
    # Überblendung echter Szenenanfang → Bett: 50 ms, endet 10 ms vor dem Rasterpunkt
    bed_in = bed.copy(); bed_in[end_i:end_i + fo] *= ramp(fo, False)[:, None]; bed_in[end_i + fo:] = 0
    pre = int(0.06 * SR); src_pre = XF[cand[runs[0][2]][0]][int(round((src_t(cand[runs[0][2]][1], 0) - 0.06) * SR)):][:pre].copy()
    wpre = np.concatenate([np.linspace(0, 1, int(0.05 * SR), endpoint=False), np.ones(pre - int(0.05 * SR))]).astype(np.float32)
    put(out, t_bed - 0.06, np.concatenate([src_pre * wpre[:, None], bed_in]))
    lvl_bed = rms_db(bed[int(4 * SR):int(40 * SR)])
    # ── 2) Echter Übergang Titel → Szene 1 (englische Fassung): Absenkung unter der Stimme zurückgerechnet, ab 8.55 s ──
    fa, fb = 8.50, S1 + SW16 * G * (S1_BEAT / (BAR / 4)) - 0.010; seg = xe[int(fa * SR):int(fb * SR)].copy(); tt = fa + np.arange(len(seg)) / SR
    g = np.clip((tt - 8.12) / 1.0, 0, 1); seg *= (10 ** (9.0 * (0.5 + 0.5 * np.cos(np.pi * g)) / 20))[:, None]            # Stimme endet 8.02 s; die Musik kam im Film über 1 s zurück
    SEQ1 = np.load('/home/claude/fhnw/an/seq_s1.npy'); j1 = int(round((9.6 - fa) * SR)); n1 = min(len(SEQ1), len(seg) - j1); tv1 = D1 + (9.6 + np.arange(n1) / SR - S1)   # der Sequenzer im echten Anfang von Szene 1
    seg[j1:j1 + n1] -= ((1 - att_seq(tv1))[:, None] * SEQ1[:n1]).astype(np.float32)
    wr = sm((tt - 8.60) / 0.45).astype(np.float32); wo = np.ones(len(seg), np.float32); L = int(0.05 * SR); wo[-L:] = np.linspace(1, 0, L, endpoint=False)
    tvs = (D1 - (S1 - fa)) + np.arange(len(seg)) / SR; wa = (10 ** (-4.0 * (1 - sm((tvs - (D1 - 0.62)) / 0.60)) / 20)).astype(np.float32)   # der Übergang des Films kommt als Schicht 4 dB leiser herein
    put(out, D1 - (S1 - fa), seg * (wr * wo * wa)[:, None])                                                     # und wächst bis zum Einschlag auf volle Stärke: die Orgel bleibt darüber liegen
    # ── 3) Titel neu erzeugt (Fassung 6): auf das Bild gelegt ──
    #   0.25–3.85 s  Toccata-Anfang; ab T_RISE (die Fäden werden sichtbar) steigt die Orgel an: Dominant-Akkord und der verminderte Septakkord bauen sich
    #   von unten auf und schwellen an; ab etwa 7.1 s (die rote Ebene blendet aus, der Körper wächst nach unten) übernimmt der Übergang des Films.
    #   Damit die Orgel beim Überblenden in den Film nicht gegen sich selbst schwebt, setzen meine Töne um ganze Vielfache von 432 Schwingungen früher ein
    #   als im Film: Dann liegen beide Schwingungen (auch die zwei leicht verstimmten Pfeifenreihen) genau übereinander.
    # Befund vom 10.12. nachts (an/koh2.py): Die Szenen des Films liegen genau auf Vielfachen von 0.1 s (Titel 9.700 s, Takt 2.425 s, kein Versatz der Tonspur).
    # Mit diesem Raster deckt sich meine Orgel mit der des Films (Korrelation 0.53–0.65 statt 0.20–0.30 mit 9.695 s) – erst jetzt wirklich phasengleich.
    S1X = 9.700; TB = S1X / 4; Dt = D1 + (S1X - S1); t4 = Dt - TB; U = 0.27; T_FULL = 7.0; KEEP = 0.6; A_FILM = 4.0
    def early(t_film, m_, want):                           # Einsatz vor t_film, möglichst nah an want, phasengleich mit dem Ton des Films
        d = 432.0 / f_of(m_); k_ = max(0, round((t_film - want) / d)); return t_film - k_ * d
    def swell(x_, dur_up, lo=0.4):                          # Ton schwillt an (Lautstärke, nicht Tonhöhe): von lo auf 1 über dur_up Sekunden
        n_ = min(len(x_), int(dur_up * SR)); e_ = np.ones(len(x_), np.float32); e_[:n_] = lo + (1 - lo) * sm(np.arange(n_) / n_); return x_ * e_
    M = Mix(D1 + 4.0); M.add(0.0, bowl(in_range(KEY, 69, 80), 4.0), 0.5, 0.2, rev=0.8)
    t = 0.25; Tn = in_range(KEY, 74, 85); notes = []
    for st, d in ((7, 1), (5, 1), (7, 4), (5, 1), (3, 1), (2, 1), (0, 1), (-1, 2)):
        M.add(t, organ(Tn + st, d * U + 0.06), 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn + st)); t += d * U
    hb = organ(Tn, 1.25); k_ = int(1.0 * SR); hb[-k_:] *= ramp(k_, False) ** 1.5                               # das gehaltene h klingt aus, während der Anstieg beginnt
    M.add(t, hb, 1.2, 0.0, rev=0.9); notes.append((round(t, 3), Tn))
    for (ta, tb_) in ((0.0, 2.2), (2.2, 4.0)):                                                                 # Tonika: leiser Akkord und Orgelpunkt
        for k, m_ in enumerate([59, 62, 66]):
            x_ = organ(m_, (tb_ - ta) * 0.98, "floete")
            if tb_ > 3: kk = int(1.0 * SR); x_[-kk:] *= ramp(kk, False)
            M.add(ta, x_, 0.42, (-0.5, 0.0, 0.5)[k], rev=0.7)
    M.add(0.0, organ(in_range(KEY, 33, 44), 2.2 * 0.98, "pedal"), 0.75, 0.0, rev=0.4); M.add(2.2, organ(in_range(KEY, 33, 44), (t4 - 2.2) * 0.99, "pedal"), 0.75, 0.0, rev=0.4)   # Orgelpunkt h bis zum letzten Takt
    rise = []
    for k, (m_, want) in enumerate(((58, 3.9), (61, 4.2), (66, 3.5))):                                         # Dominante (ais cis fis), im Film ab t4: hier ab 3.5 s
        t_on = early(t4, m_, want); x_ = swell(organ(m_, Dt - t_on - 0.02 * TB, "floete"), T_FULL - t_on, 0.5); M.add(t_on, x_, 0.42, (-0.5, 0.0, 0.5)[k], rev=0.7); rise.append((round(t_on, 2), m_))
    M.add(t4, organ(in_range(KEY + 7, 33, 44), TB * 0.98, "pedal"), 0.75, 0.0, rev=0.4)
    Td = in_range(KEY, 62, 73); t_ref = {66: t4}
    for k, (st, want) in enumerate(((-1, 3.95), (2, 3.7), (5, 4.4), (8, 4.95), (11, 5.5), (14, 6.0))):          # verminderter Septakkord: im Film ab t4 alle 0.27 s ein Ton, hier ab 3.7 s
        t_film = t4 + k * TB / 9; t_on = early(t_film, Td + st, want); t_ref[Td + st] = t_film
        x_ = swell(organ(Td + st, Dt - t_on + 0.12), T_FULL - t_on, 0.5); M.add(t_on, x_, 0.6 * (0.7 + 0.06 * k), (-0.5, 0.5, -0.3, 0.3, -0.1, 0.1)[k], rev=0.8); rise.append((round(t_on, 2), Td + st))
    title = M.out()
    tv = np.arange(len(title)) / SR; title *= (10 ** ((-3.0 + 3.0 * sm((tv - 3.0) / 3.5)) / 20))[:, None].astype(np.float32)    # der Titel beginnt etwas leiser und wächst bis zum Übergang
    # Lautstärke des Anstiegs führen: Zwischen Toccata und vollem Akkord soll der Pegel stetig wachsen (kein Loch, solange erst wenige Töne liegen).
    mt = title.mean(axis=1).astype(np.float64); cs = np.concatenate([[0.0], np.cumsum(mt ** 2)]); wn = int(0.4 * SR)
    def lvl(tc): i_ = int(tc * SR); a_ = max(0, i_ - wn // 2); b_ = min(len(mt), i_ + wn // 2); return 10 * np.log10((cs[b_] - cs[a_]) / (b_ - a_) + 1e-12)
    L_toc = float(np.median([lvl(q) for q in np.arange(0.6, 3.3, 0.05)])); L_full = lvl(7.25); tg = np.arange(3.0, 7.2, 0.05)
    want = L_toc + (L_full - L_toc) * np.clip((tg - 3.5) / 3.5, 0, 1); corr = np.clip(want - np.array([lvl(q) for q in tg]), -3.0, 7.0) * sm((tg - 3.1) / 0.4) * (1 - sm((tg - 6.5) / 0.5))
    hk = np.hanning(9); hk /= hk.sum(); corr = np.convolve(np.pad(corr, 4, mode='edge'), hk, mode='valid')
    title *= (10 ** (np.interp(tv, tg, corr, left=0.0, right=0.0) / 20))[:, None].astype(np.float32)
    print('Titel: Toccata %.1f dB, voller Akkord %.1f dB; Nachführung 3.0–7.2 s (dB je 0.25 s):' % (L_toc, L_full), ' '.join('%+.1f' % c for c in corr[::5]))
    band = lambda z: sg.sosfiltfilt(sg.butter(3, [250, 1400], 'band', fs=SR, output='sos'), z, axis=0)
    a0, a1 = int((D1 - 1.05) * SR), int((D1 - 0.55) * SR); r0 = int((8.65 - fa) * SR)
    ref = rms_db(band(seg[r0:r0 + (a1 - a0)])); cur = rms_db(band(title[a0:a1])); g_t = 10 ** ((ref - cur) / 20)
    # Bisher blendete meine Orgel hier ganz aus und die des Films übernahm – die ist dort aber rund 11 dB leiser (im Film tragen Fläche und Chor): Die Orgel
    # sackte also weg. Jetzt bleibt sie bis zum Einschlag liegen (3 dB zurückgenommen), der Übergang des Films kommt als Schicht dazu; nach dem Einschlag verhallt sie.
    wt = ((1 - (1 - KEEP) * sm((tv - (D1 - (S1 - 8.60))) / 0.45)) * (1 - sm((tv - (Dt + 0.15)) / 1.0))).astype(np.float32)
    put(out, 0.0, title * wt[:, None], g_t)
    bk = lambda z: sg.sosfiltfilt(sg.butter(3, [600, 3000], 'band', fs=SR, output='sos'), z); ia, ib = int((D1 - 0.62) * SR), int((D1 - 0.06) * SR); ja = int((S1 - 0.62 - fa) * SR)
    fq = bk(seg.mean(axis=1))[ja:ja + (ib - ia)]; mq = bk(title.mean(axis=1))[ia:ib]; print('Deckung meiner Orgel mit der des Films kurz vor dem Einschlag (600–3000 Hz): %.2f' % (float((fq * mq).sum() / np.sqrt((fq ** 2).sum() * (mq ** 2).sum()))))
    # Anlauf (Rauschen, das heller und lauter wird): im Film über den letzten Titel-Takt; hier dasselbe, bis der Film übernimmt
    from musik4 import riser
    hi = lambda z: sg.sosfiltfilt(sg.butter(3, 3500, 'high', fs=SR, output='sos'), z, axis=0)
    rz = riser(TB); rz2 = np.stack([rz, rz], axis=1); i0 = int((8.75 - (S1X - TB)) * SR); i1 = int((9.25 - (S1X - TB)) * SR)
    g_r = 10 ** ((rms_db(hi(seg[int((8.75 - fa) * SR):int((9.25 - fa) * SR)])) - rms_db(hi(rz2[i0:i1]))) / 20) * 0.8
    tr = t4 + np.arange(len(rz2)) / SR; wz = np.sqrt(np.clip(1 - sm((tr - (D1 - (S1 - 8.60))) / 0.45), 0, 1)).astype(np.float32)
    put(out, t4, rz2 * wz[:, None], g_r)
    # ── 3b) Übergang ausgeschmückt ──
    #  (a) Orgellauf aufwärts in den Einschlag: Tonleiter der Dominante (fis g ais h cis d e) über zwei Oktaven, wird schneller und lauter, landet auf dem fis,
    #      mit dem im Film der Mordent des Szenenanfangs beginnt. Töne, die im Akkord schon liegen, setzen phasengleich mit ihnen ein.
    Z = Mix(D1 + 2.0); run_ms = [66, 67, 70, 71, 73, 74, 76, 78, 79, 82, 83, 85, 86, 88]; dd = [0.085 * 0.9629 ** k for k in range(14)]; tz = Dt - sum(dd); lauf = []
    for k, (m_, d_) in enumerate(zip(run_ms, dd)):
        x_ = organ_co(m_, tz, d_ * 1.12, "floete", t_ref[m_]) if m_ in t_ref else organ(m_, d_ * 1.12, "floete")
        Z.add(tz, x_, 0.45 + 0.40 * k / 13, -0.3 + 0.6 * k / 13, rev=0.6); lauf.append((round(tz, 3), m_)); tz += d_
    put(out, 0.0, Z.out(), g_t)
    #  (b) Wirbel auf den letzten zwei Schlägen (wie an den Szenenwechseln des Films): acht Schläge, lauter werdend; der letzte knapp unter einem Clap des Mittelteils
    nc = int(0.30 * SR); tc = np.arange(nc, dtype=np.float32) / SR; ec = np.exp(-tc / 0.085)
    for d_ in (0.0, 0.011, 0.022): ec += (tc >= d_) * np.exp(-np.maximum(0, tc - d_) / 0.006) * 0.8
    clap = (noise_band(nc, 900, 3600) * ec).astype(np.float32)[: int(0.12 * SR)]; clap[-int(0.02 * SR):] *= ramp(int(0.02 * SR), False); clap2 = np.stack([clap, clap], axis=1)
    for k in range(8): put(out, Dt - (8 - k) * TB / 16, clap2, (0.18 + 0.07 * k) * 0.070)
    #  (d) Der echte Szenenanfang (Einschlag, Klangschale, Becken) bricht nach 0.65 s ab, weil dort das Bett übernimmt: Er verhallt jetzt (Raumantwort 2.6 s)
    n_ir = int(3.0 * SR); ti = np.arange(n_ir, dtype=np.float32) / SR
    irz = np.stack([sg.sosfilt(sg.butter(2, [300, 6000], "bandpass", fs=SR, output="sos"), np.random.default_rng(q).standard_normal(n_ir)) for q in (8, 9)], axis=1) * np.exp(-ti * (6.9 / 2.6))[:, None]
    irz[: int(0.02 * SR)] = 0; irz /= np.sqrt((irz ** 2).sum(axis=0))[None, :]
    i_imp = int(round((S1 - fa) * SR)); srcz = (seg * (wr * wo)[:, None])[i_imp:]
    hz = np.stack([sg.fftconvolve(srcz[:, c], irz[:, c]) for c in (0, 1)], axis=1).astype(np.float32); th = np.arange(len(hz)) / SR; hz *= sm((th - 0.30) / 0.35).astype(np.float32)[:, None]
    bz = lambda z: sg.sosfiltfilt(sg.butter(3, [300, 6000], 'band', fs=SR, output='sos'), z, axis=0)
    g_hz = 10 ** ((rms_db(bz(srcz[int(0.30 * SR):int(0.60 * SR)])) - 9.0 - rms_db(bz(hz[int(0.66 * SR):int(0.96 * SR)]))) / 20); put(out, D1, hz, g_hz)
    # ── 3c) Glockenlauf beim zweiten und dritten Loslösen (beim ersten steht er im Bett) ──
    for t_det in DET[1:]:
        t0r, yr = klimper(t_det); put(out, t0r, yr, G_RUN)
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
    print('Begrenzer, stärkste Rücknahme je 0.25 s von 7.0 bis 9.0 s (dB):', ' '.join('%.1f' % (20 * np.log10(gr[int(q * SR):int((q + 0.25) * SR)].min())) for q in np.arange(7.0, 9.0, 0.25)), '| sonst stärkste: %.1f dB' % (20 * np.log10(min(gr[:int(7 * SR)].min(), gr[int(9 * SR):].min()))))
    sf.write(f'{OUT}/bett13_roh.wav', out, SR, subtype='FLOAT')
    json.dump(dict(drop=D1, end=END, bar=BAR, t_bed=t_bed, p0=p0, toccata=notes, anstieg=rise, lauf=lauf, plan=plan, titel_gain_db=round(20 * math.log10(g_t), 1)), open(f'{OUT}/plan13.json', 'w'), indent=1)
    print('Einsatz %.3f s, Schluss %.2f s, Bett ab %.3f s | Titel %+.1f dB angepasst | Schlussakkord im Film ab %.2f s' % (D1, END, t_bed, 20 * math.log10(g_t), t_on))
    N_ = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; print('Anstieg der Orgel (Einsätze):', ' '.join('%s%d@%.2f' % (N_[m_ % 12], m_ // 12 - 1, t_) for t_, m_ in sorted(rise)))
    print('Stück mit erhaltenem Glockenlauf beginnt bei (Video):', kept); assert len(kept) == 1
    print('Orgellauf in den Einschlag:', ' '.join('%s%d@%.2f' % (N_[m_ % 12], m_ // 12 - 1, t_) for t_, m_ in lauf)); print('Bett-Stücke (Video-Zeit):', [(round(a_ + t_bed, 2), round(b_ + t_bed, 2), l_, f_) for a_, b_, l_, f_ in plan])
    print('Pegel je 0.5 s, 0–16 s:', ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[:32]))
    print('Pegel je 0.5 s, ab %.1f s:' % (END - 5), ' '.join('%.0f' % q for q in musik.rms_db(out.mean(axis=1), 0.5)[int((END - 5) * 2):]))
