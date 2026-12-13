# Fertiges Modell der Melodie der deutschen Fassung (Flöte + ihre Glockenschläge mit zwei Echos), angepasst am Unterschied de − en, gespeichert bei 44.1 kHz.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, pickle, musik, floete as F, floete2 as F2, floete3 as F3, lauf
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1; SR = musik.SR; ECHO = 19350
xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = F2.cells(det); n_tot = len(D)
bp = lambda z, lo=300, hi=9000: sg.sosfiltfilt(sg.butter(3, [lo, hi], 'band', fs=SRF, output='sos'), z, axis=0)
wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF)
# 1) Flöten beider Fassungen (je links, rechts, Hall) gemeinsam
def fl(which):
    c = F3.components(C, which); return [s for nm_, s in c if nm_.startswith('Flöte')]
cd_, ce_ = fl('de'), fl('en'); A = np.stack([bp(s)[wa:wb].reshape(-1) for s in cd_ + ce_], axis=1); yv = bp(D)[wa:wb].reshape(-1); g, *_ = np.linalg.lstsq(A, yv, rcond=None)
FL_de = sum(v * s for s, v in zip(cd_, g[:3])); FL_en = sum(v * s for s, v in zip(ce_, g[3:])); R1 = D - FL_de - FL_en
print('Flöte de: links %.4f rechts %.4f Hall %.4f | en: links %.4f rechts %.4f Hall %.4f' % (g[0], g[1], g[2], -g[3], -g[4], -g[5]))
# 2) Glockenschläge der deutschen Fassung je Zelle: Schlag und zwei Echos, je Teilton und Seite eigene Stärke und Phase
t = np.arange(n_tot) / SRF; CH = np.zeros_like(D)
for n, Tde, Ten in C:
    i_c = N4 + n * S16 - int(T0 * SRF); a, b = max(0, i_c - int(0.05 * SRF)), min(n_tot, i_c + 2 * ECHO + int(1.0 * SRF)); cols = []; raw = []
    for e in range(3):
        u = t[a:b] - (i_c + e * ECHO) / SRF; env = (u >= 0) * np.where(u < 0.002, 0.5 - 0.5 * np.cos(np.pi * np.clip(u / 0.002, 0, 1)), 1.0) * np.where(u > 0.85, 0.5 + 0.5 * np.cos(np.pi * np.clip((u - 0.85) / 0.05, 0, 1)), 1.0)
        for h, dcy in ((1, 2.6), (2, 4.5), (3, 7.0)):
            f = F.f_of(Tde + 12) * h
            if f > 9000: continue
            ee = env * np.exp(-dcy * np.clip(u, 0, None)); raw += [ee * np.cos(2 * np.pi * f * u), ee * np.sin(2 * np.pi * f * u)]
    B = np.stack(raw, axis=1); Bb = bp(B, 700, 9000); seg = bp(R1[a:b], 700, 9000)
    for ch in (0, 1):
        gc, *_ = np.linalg.lstsq(Bb, seg[:, ch], rcond=None); CH[a:b, ch] += B @ gc
    amp = [math.hypot(*np.linalg.lstsq(Bb[:, 6 * e:6 * e + 2], seg[:, 0], rcond=None)[0]) for e in range(3)]
    print('  Zelle %.2f, Glocke %s: Stärke des Grundtons links (Schlag, Echo 1, Echo 2, einzeln geschätzt): %s' % ((N4 + n * S16) / SRF, F.nm(Tde + 12), ' '.join('%.4f' % v for v in amp)))
R2 = R1 - CH
for lab_, (lo, hi) in (('300–1500 Hz', (300, 1500)), ('1500–9000 Hz', (1500, 9000))):
    q = [10 * np.log10((bp(z, lo, hi).mean(axis=1)[wa:wa + 36 * (SRF // 4)].reshape(-1, SRF // 4) ** 2).mean(axis=1) + 1e-12) for z in (D, R1, R2)]
    print(lab_, 'je 0.25 s ab 183.2 s:'); [print('   %-28s' % nm_, ' '.join('%.0f' % v for v in qq)) for nm_, qq in zip(('Unterschied de − en', 'ohne beide Flöten', 'auch ohne de-Glocken'), q)]
LEAD = sg.resample_poly(FL_de + CH, 147, 160, axis=0).astype(np.float32); FLO = sg.resample_poly(FL_de, 147, 160, axis=0).astype(np.float32)
np.save('/home/claude/fhnw/an/lead_de.npy', LEAD); print('Modell gespeichert:', LEAD.shape, 'ab Film', T0, 's')
# 3) Probe an der deutschen Fassung selbst: Grundton jedes Flötentons zur Zeit des Tons, vorher/nachher
i0 = int(T0 * SR); x = xd[i0:i0 + len(LEAD)].astype(np.float64); y = x - LEAD; red = []
for n, Tde, Ten in C:
    seq = [Tde, F2.scale_step(Tde, 1), F2.scale_step(Tde, -1)] * 2
    for k, m in enumerate(seq):
        ta = (N4 + (n + k) * S16) / SRF - T0 + 0.02; a = int(ta * SR); L = int(0.10 * SR); tt = np.arange(L) / SR; w = np.hanning(L) * np.exp(-2j * np.pi * F.f_of(m) * tt)
        p0 = abs((x[a:a + L].mean(axis=1) * w).sum()); p1 = abs((y[a:a + L].mean(axis=1) * w).sum()); red.append(20 * np.log10(p1 / p0))
red = np.array(red); print('Grundton der %d Flötentöne in der deutschen Fassung nach dem Abziehen: Median %.1f dB, schlechtester %.1f dB, bester %.1f dB' % (len(red), np.median(red), red.max(), red.min()))
