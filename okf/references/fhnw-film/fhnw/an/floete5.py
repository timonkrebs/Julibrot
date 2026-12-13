# Wie floete4.py, aber die Melodie der deutschen Fassung wird Zelle für Zelle gespeichert (jede Flöten-Gruppe samt ihrem Glockenschlag und dessen Echos),
# damit einzelne Gruppen ganz entfernt werden können.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, musik, floete as F, floete2 as F2, floete3 as F3
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1; SR = musik.SR; ECHO = 19350
xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = F2.cells(det); n_tot = len(D)
bp = lambda z, lo=300, hi=9000: sg.sosfiltfilt(sg.butter(3, [lo, hi], 'band', fs=SRF, output='sos'), z, axis=0)
wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF)
fl = lambda cells, which: [s for nm_, s in F3.components(cells, which) if nm_.startswith('Flöte')]
cd_, ce_ = fl(C, 'de'), fl(C, 'en'); A = np.stack([bp(s)[wa:wb].reshape(-1) for s in cd_ + ce_], axis=1); yv = bp(D)[wa:wb].reshape(-1); g, *_ = np.linalg.lstsq(A, yv, rcond=None)
FL_de = sum(v * s for s, v in zip(cd_, g[:3])); FL_en = sum(v * s for s, v in zip(ce_, g[3:])); R1 = D - FL_de - FL_en; t = np.arange(n_tot) / SRF
cells_out = []; total = np.zeros_like(D)
for n, Tde, Ten in C:
    fl_c = sum(v * s for s, v in zip(fl([(n, Tde, Ten)], 'de'), g[:3]))                      # die sechs Flötentöne dieser Zelle (mit Hall)
    i_c = N4 + n * S16 - int(T0 * SRF); a, b = max(0, i_c - int(0.05 * SRF)), min(n_tot, i_c + 2 * ECHO + int(1.0 * SRF)); raw = []
    for e in range(3):
        u = t[a:b] - (i_c + e * ECHO) / SRF; env = (u >= 0) * np.where(u < 0.002, 0.5 - 0.5 * np.cos(np.pi * np.clip(u / 0.002, 0, 1)), 1.0) * np.where(u > 0.85, 0.5 + 0.5 * np.cos(np.pi * np.clip((u - 0.85) / 0.05, 0, 1)), 1.0)
        for h, dcy in ((1, 2.6), (2, 4.5), (3, 7.0)):
            f = F.f_of(Tde + 12) * h
            if f > 9000: continue
            ee = env * np.exp(-dcy * np.clip(u, 0, None)); raw += [ee * np.cos(2 * np.pi * f * u), ee * np.sin(2 * np.pi * f * u)]
    B = np.stack(raw, axis=1); Bb = bp(B, 700, 9000); seg = bp(R1[a:b], 700, 9000); ch = np.zeros_like(D)
    for c_ in (0, 1):
        gc, *_ = np.linalg.lstsq(Bb, seg[:, c_], rcond=None); ch[a:b, c_] = B @ gc
    cell = fl_c + ch; total += cell; cells_out.append(((N4 + n * S16) / SRF, sg.resample_poly(cell, 147, 160, axis=0).astype(np.float32)))
old = np.load('/home/claude/fhnw/an/lead_de.npy'); new = sg.resample_poly(total, 147, 160, axis=0).astype(np.float32); k = min(len(old), len(new))
print('Summe der Zellen gegen das bisherige Gesamtmodell: Abweichung %.1f dB unter dem Pegel' % (10 * np.log10((old[:k] ** 2).sum() / ((old[:k] - new[:k]) ** 2).sum() + 1e-12)))
np.savez('/home/claude/fhnw/an/lead_cells.npz', starts=np.array([c[0] for c in cells_out]), cells=np.stack([c[1][:k] for c in cells_out]))
print('Zellen (Beginn im Film):', ' '.join('%.2f' % c[0] for c in cells_out))
