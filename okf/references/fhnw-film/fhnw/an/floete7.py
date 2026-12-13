# Berichtigung 2 (12.12.): Jede Zelle der Melodie hat 11 Töne – [T U L] × 3 + [T U] (so steht es im Erzeuger, Chat-Zug 417) – und keine Pause; die nächste Zelle
# beginnt direkt danach. Bisher waren nur die ersten sechs Töne nachgebaut (am Unterschied de − en waren die späteren kaum zu sehen). Klang und Stärken der Flöte
# bleiben wie angepasst; der Glockenteil jeder Zelle bleibt wie in floete6 (lead_cells2.npz).
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, musik, floete as F, floete2 as F2, floete3 as F3, lauf
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1; SR = musik.SR; NT = int((T1 - T0) * SRF)
xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = F2.cells(det)
bp = lambda z, lo=300, hi=9000: sg.sosfiltfilt(sg.butter(3, [lo, hi], 'band', fs=SRF, output='sos'), z, axis=0)
wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF)
fl = lambda cells, which: [s for nm_, s in F3.components(cells, which) if nm_.startswith('Flöte')]
cd_, ce_ = fl(C, 'de'), fl(C, 'en'); A = np.stack([bp(s)[wa:wb].reshape(-1) for s in cd_ + ce_], axis=1); yv = bp(D)[wa:wb].reshape(-1); g, *_ = np.linalg.lstsq(A, yv, rcond=None)
print('Flöte de (aus der bisherigen Anpassung): links %.4f rechts %.4f Hall %.4f' % tuple(g[:3]))
ir = lauf.ir48()
def flute11(n, T, dur=0.134375 * 1.08):
    y = np.zeros(NT); seq = [T, F2.scale_step(T, 1), F2.scale_step(T, -1)] * 3 + [T, F2.scale_step(T, 1)]
    for k, m in enumerate(seq):
        x = F.floete48(m, dur) * (1.0 if k % 3 == 0 else 0.8); i = N4 + (n + k) * S16 - int(T0 * SRF)
        if 0 <= i and i + len(x) <= NT: y[i:i + len(x)] += x
    z = np.zeros(NT); st = lambda l, r: np.stack([l, r], axis=1)
    comps = [F.eq48(st(y, z)), F.eq48(st(z, y)), F.eq48(st(sg.fftconvolve(y, ir[:, 0])[:NT], sg.fftconvolve(y, ir[:, 1])[:NT]))]
    return sum(v * c for v, c in zip(g[:3], comps))
old = np.load('/home/claude/fhnw/an/lead_cells2.npz'); cells = old['cells'].astype(np.float64).copy(); K = cells.shape[1]; out = []
for j, (n, Tde, Ten) in enumerate(C):
    f6 = sg.resample_poly(sum(v * s for s, v in zip(fl([(n, Tde, Ten)], 'de'), g[:3])), 147, 160, axis=0)[:K]
    f11 = sg.resample_poly(flute11(n, Tde), 147, 160, axis=0)[:K]
    out.append(cells[j] - f6 + f11)
out = np.stack(out).astype(np.float32); np.savez('/home/claude/fhnw/an/lead_cells3.npz', starts=old['starts'], cells=out)
# Probe in der deutschen Musik allein (Film-Zeit): Grundton je Schlitz 0–10 jeder Zelle, vorher → nach Abziehen von Modell 2 → nach Abziehen von Modell 3
i0 = int(T0 * SR); x = xd[i0:i0 + K].astype(np.float64).mean(axis=1); m2 = x - cells.sum(axis=0).mean(axis=1); m3 = x - out.astype(np.float64).sum(axis=0).mean(axis=1)
def amp(y, f, t):
    i = int((t - T0) * SR); L = int(0.10 * SR); tt = np.arange(L) / SR; w = np.hanning(L) * np.exp(-2j * np.pi * f * tt); return abs((y[i:i + L] * w).sum()) / L * 4
print('Grundton je Schlitz in der deutschen Film-Musik: vorher → Modell 2 → Modell 3 (Median über die Zellen 184.76–190.67, in dB gegenüber vorher)')
for k in range(11):
    r2, r3 = [], []
    for st_, (n, Tde, Ten) in zip(old['starts'][1:6], C[1:6]):
        seq = [Tde, F2.scale_step(Tde, 1), F2.scale_step(Tde, -1)]; f = F.f_of(seq[k % 3]); t = st_ + k * 0.134375 + 0.012; a0 = amp(x, f, t); r2.append(20 * np.log10(amp(m2, f, t) / a0)); r3.append(20 * np.log10(amp(m3, f, t) / a0))
    print('   Schlitz %2d: Modell 2 %6.1f dB | Modell 3 %6.1f dB' % (k, np.median(r2), np.median(r3)))
