# Berichtigtes Zellen-Modell der deutschen Melodie. Fehler in floete4/5: Am Unterschied de − en wurde beim Zeitpunkt +0.806 s ein freies «zweites Echo» angepasst.
# Dort schlägt aber die Glocke der ENGLISCHEN Fassung (gleicher Ton, sechs Sechzehntel später) – das Modell hat sie mit umgekehrtem Vorzeichen übernommen, und
# beim Abziehen kam sie in die deutsche Musik hinein. Jetzt: Schlag frei angepasst (in der deutschen Fassung allein nachgeprüft), Echos nach der Regel des
# Erzeugers (0.4 und 0.16 der Stärke, rechts bzw. links); die Ereignisse der englischen Fassung werden nur als Störgrössen mitgeführt und dann verworfen.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, musik, floete as F, floete2 as F2, floete3 as F3
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1; SR = musik.SR; ECHO = 19350
xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = F2.cells(det); n_tot = len(D)
bp = lambda z, lo=300, hi=9000: sg.sosfiltfilt(sg.butter(3, [lo, hi], 'band', fs=SRF, output='sos'), z, axis=0)
wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF)
fl = lambda cells, which: [s for nm_, s in F3.components(cells, which) if nm_.startswith('Flöte')]
cd_, ce_ = fl(C, 'de'), fl(C, 'en'); A = np.stack([bp(s)[wa:wb].reshape(-1) for s in cd_ + ce_], axis=1); yv = bp(D)[wa:wb].reshape(-1); g, *_ = np.linalg.lstsq(A, yv, rcond=None)
FL_de = sum(v * s for s, v in zip(cd_, g[:3])); FL_en = sum(v * s for s, v in zip(ce_, g[3:])); R1 = D - FL_de - FL_en; t = np.arange(n_tot) / SRF
PL = lambda p: (math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)); (L1, R1p), (L2, R2p) = PL(0.75), PL(-0.75)
cells_out = []; HS = ((1, 2.6), (2, 4.5), (3, 7.0))
for n, Tde, Ten in C:
    fl_c = sum(v * s for s, v in zip(fl([(n, Tde, Ten)], 'de'), g[:3]))
    i_c = N4 + n * S16 - int(T0 * SRF); a, b = max(0, i_c - int(0.05 * SRF)), min(n_tot, i_c + 4 * ECHO + int(1.0 * SRF)); raw = []; ev = []
    for e in range(5):                                                   # 0 Schlag (de), 1 Echo 1 (de), 2 = Schlag der englischen Glocke (+ Echo 2 de), 3 und 4 = deren Echos
        u = t[a:b] - (i_c + e * ECHO) / SRF; env = (u >= 0) * np.where(u < 0.002, 0.5 - 0.5 * np.cos(np.pi * np.clip(u / 0.002, 0, 1)), 1.0) * np.where(u > 0.85, 0.5 + 0.5 * np.cos(np.pi * np.clip((u - 0.85) / 0.05, 0, 1)), 1.0)
        cols = []
        for h, dcy in HS:
            f = F.f_of(Tde + 12) * h; ee = env * np.exp(-dcy * np.clip(u, 0, None)) * (f <= 9000); cols += [ee * np.cos(2 * np.pi * f * u), ee * np.sin(2 * np.pi * f * u)]
        ev.append(np.stack(cols, axis=1)); raw += cols
    B = np.stack(raw, axis=1); Bb = bp(B, 700, 9000); seg = bp(R1[a:b], 700, 9000); gc = [np.linalg.lstsq(Bb, seg[:, c_], rcond=None)[0] for c_ in (0, 1)]
    ch = np.zeros_like(D); k6 = 6
    cL, cR = gc[0][:k6], gc[1][:k6]                                       # Schlag: je Teilton (cos, sin) links und rechts
    ch[a:b, 0] += ev[0] @ cL; ch[a:b, 1] += ev[0] @ cR
    G = np.sqrt(cL.reshape(3, 2) ** 2 + cR.reshape(3, 2) ** 2).sum(axis=1) ** 0 * 0                                     # (Platzhalter, unten je Teilton gerechnet)
    for hi_ in range(3):
        aL = complex(cL[2 * hi_], cL[2 * hi_ + 1]); aR = complex(cR[2 * hi_], cR[2 * hi_ + 1]); mag = math.hypot(abs(aL), abs(aR)); ph = (aL + aR) / (abs(aL + aR) + 1e-18)   # gemeinsame Stärke und Phase des Teiltons
        for e, fb, (lw, rw) in ((1, 0.4, (L1, R1p)), (2, 0.16, (L2, R2p))):
            cc = mag * fb * ph; ch[a:b, 0] += lw * (ev[e][:, 2 * hi_] * cc.real + ev[e][:, 2 * hi_ + 1] * cc.imag); ch[a:b, 1] += rw * (ev[e][:, 2 * hi_] * cc.real + ev[e][:, 2 * hi_ + 1] * cc.imag)
    f1 = lambda v: math.hypot(v[0], v[1]); e1L, e1R = f1(gc[0][6:8]), f1(gc[1][6:8]); dL, dR = f1(cL[:2]), f1(cR[:2]); mg = math.hypot(dL, dR)
    print('  Zelle %.2f %s: Schlag links %.4f rechts %.4f | Echo 1 frei angepasst links %.4f rechts %.4f, nach Regel %.4f %.4f | englische Glocke bei +0.806 s: links %.4f rechts %.4f' % ((N4 + n * S16) / SRF, F.nm(Tde + 12), dL, dR, e1L, e1R, 0.4 * L1 * mg, 0.4 * R1p * mg, f1(gc[0][12:14]), f1(gc[1][12:14])))
    cells_out.append(((N4 + n * S16) / SRF, sg.resample_poly(fl_c + ch, 147, 160, axis=0).astype(np.float32)))
k = min(len(c[1]) for c in cells_out); np.savez('/home/claude/fhnw/an/lead_cells2.npz', starts=np.array([c[0] for c in cells_out]), cells=np.stack([c[1][:k] for c in cells_out]))
# Probe in der deutschen Fassung allein: Glockenton zu den drei Zeitpunkten vorher/nachher
i0 = int(T0 * SR); x = xd[i0:i0 + k].astype(np.float64); tot = sum(c[1][:k].astype(np.float64) for c in cells_out); y = x - tot
def nb(sig, f, ta, tb):
    a_, b_ = int((ta - T0) * SR), int((tb - T0) * SR); tt = np.arange(b_ - a_) / SR; w = np.hanning(b_ - a_) * np.exp(-2j * np.pi * f * tt); return abs((sig[a_:b_].mean(axis=1) * w).sum()) / (b_ - a_) * 4
print('Glockenton in der deutschen Musik vorher → nachher: Schlag | +0.403 s | +0.806 s')
for (st, _), (n, Tde, Ten) in zip(cells_out, C):
    f = F.f_of(Tde + 12); print('  Zelle %.2f: ' % st + ' | '.join('%.4f → %.4f' % (nb(x, f, st + dt + 0.02, st + dt + 0.36), nb(y, f, st + dt + 0.02, st + dt + 0.36)) for dt in (0.0, 0.403125, 0.80625)))
