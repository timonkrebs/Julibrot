# Zelle Film 189.19 s (Video 11.70 s) in Teile zerlegt: Flöte Töne 1–2, Flöte Töne 3–11, Glocke (Schlag + Echos). Damit kann die Gruppe auf dem Schlag
# bei Video 11.97 s (Ton 3) einsetzen, genau mit dem Beginn des Verdrehens (Morph ab 12.00 s).
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, floete as F, floete2 as F2, floete3 as F3, floete7 as F7
SRF, S16, N4, T0 = F.SRF, F.S16, F.N4, F.T0
def flute_slots(n, T, ks, dur=0.134375 * 1.08):
    y = np.zeros(F7.NT); seq = [T, F2.scale_step(T, 1), F2.scale_step(T, -1)] * 3 + [T, F2.scale_step(T, 1)]
    for k in ks:
        x = F.floete48(seq[k], dur) * (1.0 if k % 3 == 0 else 0.8); i = N4 + (n + k) * S16 - int(T0 * SRF); y[i:i + len(x)] += x
    z = np.zeros(F7.NT); st = lambda l, r: np.stack([l, r], axis=1)
    comps = [F.eq48(st(y, z)), F.eq48(st(z, y)), F.eq48(st(sg.fftconvolve(y, F7.ir[:, 0])[:F7.NT], sg.fftconvolve(y, F7.ir[:, 1])[:F7.NT]))]
    return sum(v * c for v, c in zip(F7.g[:3], comps))
c3 = np.load('/home/claude/fhnw/an/lead_cells3.npz'); K = c3['cells'].shape[1]; j = int(np.argmin(np.abs(c3['starts'] - 189.19))); n, Tde, Ten = F7.C[j]
c2 = np.load('/home/claude/fhnw/an/lead_cells2.npz')['cells'][j].astype(np.float64)
f6 = sg.resample_poly(sum(v * s for s, v in zip(F7.fl([(n, Tde, Ten)], 'de'), F7.g[:3])), 147, 160, axis=0)[:K]; bell = c2 - f6
fa = sg.resample_poly(flute_slots(n, Tde, (0, 1)), 147, 160, axis=0)[:K]; fb = sg.resample_poly(flute_slots(n, Tde, range(2, 11)), 147, 160, axis=0)[:K]
tot = c3['cells'][j].astype(np.float64); err = tot - (fa + fb + bell)
print('Zelle %.3f (%s): Teile zusammen gegen die ganze Zelle: %.1f dB darunter' % (c3['starts'][j], F.nm(Tde), 10 * np.log10((tot ** 2).sum() / (err ** 2).sum())))
print('Ton 3 beginnt im Film bei %.4f s (Video %.4f s)' % ((N4 + (n + 2) * S16) / SRF, (N4 + (n + 2) * S16) / SRF + 8.8719 - 186.3669))
np.savez('/home/claude/fhnw/an/lead_cell_1170.npz', start=c3['starts'][j], fa=fa.astype(np.float32), fb=fb.astype(np.float32), bell=bell.astype(np.float32))
