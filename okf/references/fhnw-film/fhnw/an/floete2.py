# Nachbau der Flöten-Melodie (de und en) aus den abgelesenen Zellen; Anpassung am Unterschied de − en; Güte = wie viel vom Unterschied danach übrig ist.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, pickle, floete as F, lauf
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1
NAT = (0, 2, 3, 5, 7, 8, 10); KEY = 59
def scale_step(m, d):
    if d < 0 and (m - KEY) % 12 == 0: return m - 1
    k = m + d
    while (k - KEY) % 12 not in NAT: k += d
    return k
def cells(det):
    """Zellen: Beginn-Schlitz und Grundton je Fassung. de beginnt mit dem Akkordton T (laut), en mit dem Ton darunter (T folgt einen Schlitz später)."""
    by = {n: (mp, gp, mn, gn) for n, mp, gp, mn, gn in det}; out = []
    starts = [n for n in sorted(by) if by[n][1] > 0.025 and all(by.get(n - q, (0, 0, 0, 0))[1] < 0.012 for q in (1, 2, 3))]
    for n in starts:
        if n + 4 in by and by[n + 1][3] < -0.025: out.append((n, by[n][0], by[n + 1][2]))
    return out
def lead(cell_list, which, dur=0.134375 * 1.08, n_tot=int((T1 - T0) * SRF)):
    """trockenes Signal (mono, Verstärkung 1.0/0.8) und Hall-Sendung der Melodie einer Fassung bei 48 kHz im Laborfenster"""
    y = np.zeros(n_tot)
    for n, Tde, Ten in cell_list:
        if which == 'de': T = Tde; seq = [T, scale_step(T, 1), scale_step(T, -1)] * 2
        else: T = Ten; seq = [scale_step(T, -1), T, scale_step(T, 1)] * 2
        for k, m in enumerate(seq):
            x = F.floete48(m, dur) * ((1.0 if k % 3 == 0 else 0.8) if which == 'de' else (1.0 if k % 3 == 1 else 0.8)); i = N4 + (n + k) * S16 - int(T0 * SRF)
            if 0 <= i and i + len(x) <= n_tot: y[i:i + len(x)] += x
    return y
if __name__ == '__main__':
    xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = cells(det)
    print('Zellen (Beginn, de-Grundton, en-Grundton):', ' '.join('%.2f:%s/%s' % ((N4 + n * S16) / SRF, F.nm(a), F.nm(b)) for n, a, b in C))
    ir = lauf.ir48(); bp = lambda z: sg.sosfiltfilt(sg.butter(3, [300, 6000], 'band', fs=SRF, output='sos'), z, axis=0)
    wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF); Db = bp(D)
    for dur_f in (1.08, 1.0):
        best = None
        for dly in np.arange(-2.0, 2.01, 0.25):
            cols = []; parts = {}
            for which in ('de', 'en'):
                y = lead(C, which, 0.134375 * dur_f); dry = F.eq48(y); wet = np.stack([F.eq48(sg.fftconvolve(0.55 * y, ir[:, ch])[:len(y)]) for ch in (0, 1)], axis=1)
                dry = lauf.shift(dry[:, None], dly)[:, 0]; wet = lauf.shift(wet, dly); parts[which] = (dry, wet)
                db_ = bp(dry[:, None])[:, 0]; wbp = bp(wet); z = np.zeros(wb - wa)
                cols += [np.concatenate([db_[wa:wb], z]), np.concatenate([z, db_[wa:wb]]), np.concatenate([wbp[wa:wb, 0], wbp[wa:wb, 1]])]
            A = np.stack(cols, axis=1); yv = np.concatenate([Db[wa:wb, 0], Db[wa:wb, 1]]); g, *_ = np.linalg.lstsq(A, yv, rcond=None); res = float(((yv - A @ g) ** 2).sum() / (yv ** 2).sum())
            if best is None or res < best[0]: best = (res, dly, g, parts)
        res, dly, g, parts = best
        print('Tonlänge %.2f Sechzehntel: bester Versatz %+.2f Abtastwerte (48 kHz) | de links %.4f rechts %.4f Hall %.4f | en links %.4f rechts %.4f Hall %.4f | Rest des Unterschieds im Band 300–6000 Hz: %.1f dB' % (dur_f, dly, g[0], g[1], g[2], -g[3], -g[4], -g[5], 10 * np.log10(res)))
    # Rest je Viertelsekunde ansehen (mit der besseren Tonlänge = letzte)
    R = D.copy(); (dd, dw), (ed, ew) = parts['de'], parts['en']
    R[:, 0] -= g[0] * dd + g[2] * dw[:, 0] + g[3] * ed + g[5] * ew[:, 0]; R[:, 1] -= g[1] * dd + g[2] * dw[:, 1] + g[4] * ed + g[5] * ew[:, 1]
    q0 = 10 * np.log10((bp(D).mean(axis=1)[wa:wa + 36 * (SRF // 4)].reshape(-1, SRF // 4) ** 2).mean(axis=1) + 1e-12); q1 = 10 * np.log10((bp(R).mean(axis=1)[wa:wa + 36 * (SRF // 4)].reshape(-1, SRF // 4) ** 2).mean(axis=1) + 1e-12)
    print('Unterschied de − en je 0.25 s ab 183.2 s: vorher ', ' '.join('%.0f' % v for v in q0)); print('                                      nachher', ' '.join('%.0f' % v for v in q1))
    pickle.dump(dict(C=C, g=g, dly=dly), open('/home/claude/fhnw/an/floete_fit.pkl', 'wb'))
