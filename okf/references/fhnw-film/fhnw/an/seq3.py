# Sequenzer-Modell prüfen (Gruppen, Güte des Abziehens) und für den Anfang des Mittelteils speichern: Szene 4 (Film 185.5–193.5 s, deutsche Fassung)
# und der Anfang von Szene 1 (Film 9.7–10.5 s, englische Fassung – das echte Stück direkt nach dem Einschlag).
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, pickle, musik, musik8a, floete as F, seq as Q, seq2 as Q2
SR = musik.SR; SRF = 48000; fit = pickle.load(open('/home/claude/fhnw/an/seq_fit.pkl', 'rb')); a = fit['a']; K, DEC = fit['K'], fit['DEC']; nb = K * len(DEC); gv = np.concatenate([a.real.reshape(-1), -a.imag.reshape(-1)]); GS = fit.get('GS', (1.0, 1.0, 1.0, 1.0))
def model48(t_a, t_b, groups, notes_fn=None):
    if notes_fn is not None: old = Q.notes; Q.notes = notes_fn
    R, I = Q2.basis(t_a, t_b, groups=groups, gscale=GS)
    if notes_fn is not None: Q.notes = old
    return np.tensordot(gv[:nb], R, axes=1) + np.tensordot(gv[nb:], I, axes=1)
def notes_s1(bar_a, bar_b):                                   # Szene 1: Beginn 9.700 s, Schlag 0.525 s, Akkordfolge A; nur die ersten Takte
    N1 = 465600; S16 = 6300; ECHO1 = 18900; PROG_A = ["i", "i", "iv", "VII", "III", "VI", "iv", "V"]; out = []; pl = lambda p: (math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4))
    for b in range(0, 2):
        deg = PROG_A[b % 8]; base = Q.in_range(Q.KEY + Q.DEG[deg][0], 62, 73)
        for i16, off in enumerate(Q.bach_cell(deg, b % 2 == 0)):
            if off is None: continue
            i = N1 + (16 * b + i16) * S16; m = base + off
            if i16 % 2 == 0:
                g = 1.0 if i16 % 4 == 0 else 0.85; out.append((i, m, 0, g) + pl(-0.3)); out.append((i + ECHO1, m, 1, g * 0.3) + pl(0.75))
            else: out.append((i, m, 2 if i16 % 4 == 1 else 3, 0.55) + pl(0.4))
    return out
def up(x, i0, n44):
    z = sg.resample_poly(x[i0 - 2000:i0 + n44 + 2000].astype(np.float64), 160, 147, axis=0); off = int(round(2000 * 160 / 147)); return z[off:off + int(round(n44 * 160 / 147))]
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); xe, ce = musik8a.load('en'); LEAD = np.load('/home/claude/fhnw/an/lead_de.npy'); xw = xd.astype(np.float64).copy(); iL = int(181.0 * SR); xw[iL:iL + len(LEAD)] -= LEAD
    # 1) Gruppen: Wie stark steckt jede Gruppe (mit dem gemeinsamen Klang) in der Musik? Soll 1 / 1 / 1; Gruppe 3 = liegender Ton auf 3, 7, 11, 15
    t_a, t_b = 182.6, 193.9; n = int(round((t_b - t_a) * SRF)); X = up(xw, int(round(t_a * SR)), int(round((t_b - t_a) * SR)))[:n]; G = [model48(t_a, t_b, (g_,))[:n] for g_ in range(4)]
    A = np.stack([Q2.prep(z).reshape(-1) for z in G], axis=1); y = Q2.prep(X).reshape(-1); sc, *_ = np.linalg.lstsq(A, y, rcond=None)
    print('Stärke je Gruppe (Soll 1): bewegte Stimme %.2f | Echo %.2f | liegender Ton 1/5/9/13 %.2f | liegender Ton 3/7/11/15 %.2f' % tuple(sc))
    use = (0, 1, 2, 3); M4 = sum(G[g_] for g_ in use)
    # 2) Güte: Grundton der bewegten Töne, die nicht zum Akkord gehören (dort stört die Begleitung am wenigsten), vorher/nachher
    red = []; redc = []
    for (i, m, grp, g, l, r) in Q.notes(24, 30):
        t = i / SRF
        if grp != 0 or not (t_a + 0.1 < t < t_b - 0.4): continue
        b = int((t - 129.8) / 2.15); deg = Q.PROG_B[b % 8]; chord = {(Q.KEY + d) % 12 for d in Q.DEG[deg]}
        j = int((t - t_a + 0.01) * SRF); L = int(0.11 * SRF); tt = np.arange(L) / SRF; w = np.hanning(L) * np.exp(-2j * np.pi * F.f_of(m) * tt)
        p0 = abs((X[j:j + L].mean(axis=1) * w).sum()); p1 = abs(((X - M4)[j:j + L].mean(axis=1) * w).sum()); (redc if m % 12 in chord else red).append(20 * np.log10(p1 / p0))
    print('Grundton der bewegten Töne nach dem Abziehen: Töne ausserhalb des Akkords Median %.1f dB (%d Töne, schlechtester %.1f), Akkordtöne Median %.1f dB (%d Töne)' % (np.median(red), len(red), max(red), np.median(redc), len(redc)))
    q0 = Q2.prep(X); q1 = Q2.prep(X - M4); print('Energie im Band 250–7500 Hz nach dem Abziehen: %.1f dB' % (10 * np.log10((q1 ** 2).sum() / (q0 ** 2).sum())))
    # 3) Modelle speichern (44.1 kHz)
    ta4, tb4 = 185.5, 193.5; m4 = model48(ta4, tb4, use); np.save('/home/claude/fhnw/an/seq_de.npy', sg.resample_poly(m4, 147, 160, axis=0).astype(np.float32)); print('Szene 4 gespeichert ab Film', ta4)
    ta1, tb1 = 9.6, 10.6; n1 = int(round((tb1 - ta1) * SRF)); X1 = up(xe, int(round(ta1 * SR)), int(round((tb1 - ta1) * SR)))[:n1]; G1 = [model48(ta1, tb1, (g_,), notes_s1)[:n1] for g_ in range(4)]
    wa, wb = int((9.72 - ta1) * SRF), int((10.34 - ta1) * SRF); bp1 = lambda z: sg.sosfiltfilt(sg.butter(3, [350, 5000], 'band', fs=SRF, output='sos'), z, axis=0)
    A1 = np.stack([bp1(z)[wa:wb].reshape(-1) for z in G1 if np.abs(z).max() > 0], axis=1); y1 = bp1(X1)[wa:wb].reshape(-1); s1, *_ = np.linalg.lstsq(A1, y1, rcond=None)
    print('Szene 1 (Film 9.72–10.34 s, en): Stärke je Gruppe', ' '.join('%.2f' % v for v in s1), '| Gruppen mit Tönen:', [g_ for g_ in range(4) if np.abs(G1[g_]).max() > 0])
    m1 = sum(G1)                                                # alle Gruppen mit den Stärken aus Szene 4 (das Echo fällt erst hinter das Messfenster)
    np.save('/home/claude/fhnw/an/seq_s1.npy', sg.resample_poly(m1, 147, 160, axis=0).astype(np.float32)); print('Szene 1 gespeichert ab Film', ta1)
