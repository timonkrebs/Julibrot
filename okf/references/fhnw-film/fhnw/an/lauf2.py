# Zweite Stufe: Jeder Teilton jedes Glockentons bekommt eigene Stärke und Phase (fängt Klangregelung und Kodierung des Films auf); der Hall kommt aus dem Modell.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, musik, musik8a, lauf, pickle
SR = musik.SR; f_of = lauf.f_of; STEPT = 0.10078125; NOTES = (102, 100, 98, 97, 95, 94, 95)
def basis(t0, pattern, i0, L):
    """je Ton und Teilton (cos, sin) als Stereo-Signal im Ausschnitt [i0, i0 + L): Liste von (k, h, Array (L, 2, 2))"""
    t = (i0 + np.arange(L)) / SR; out = []
    for k, m in enumerate(NOTES):
        tau = t0 + (round(k * 4837.5 + (0.5 * pattern if k % 2 else 0))) / 48000.0; u = t - tau; on = u >= 0
        env = np.where(on, 1.0, 0.0) * np.where(u < 0.002, 0.5 - 0.5 * np.cos(np.pi * np.clip(u / 0.002, 0, 1)), 1.0) * np.where(u > 1.25, 0.5 + 0.5 * np.cos(np.pi * np.clip((u - 1.25) / 0.05, 0, 1)), 1.0)
        g = 0.5 - 0.03 * k; th = (-0.8 + 1.6 * k / 6 + 1) * math.pi / 4; lr = np.array([math.cos(th) * g, math.sin(th) * g])
        for h, d in ((1, 2.6), (2, 4.5), (3, 7.0)):
            e = env * np.exp(-d * np.clip(u, 0, None)); ph = 2 * np.pi * f_of(m) * h * u
            out.append((k, h, np.stack([np.outer(e * np.cos(ph), lr), np.outer(e * np.sin(ph), lr)], axis=2)))
    return out
def fit2(x, t0, pattern, c, t_a, t_b, label):
    bp = lambda z: sg.sosfiltfilt(sg.butter(3, [1500, 9500], 'band', fs=SR, output='sos'), z, axis=0)
    i0 = int(round((t0 - 0.05) * SR)); L = int(5.0 * SR); F = x[i0:i0 + L].astype(np.float64); Fb = bp(F); wa, wb = int(round(t_a * SR)) - i0, int(round(t_b * SR)) - i0
    B = basis(t0, pattern, i0, L); cols = []
    for k, h, arr in B:
        for q in (0, 1): cols.append(bp(arr[:, :, q])[wa:wb].reshape(-1))
    A = np.stack(cols, axis=1); y = Fb[wa:wb].reshape(-1); g, *_ = np.linalg.lstsq(A, y, rcond=None)
    R = np.zeros((L, 2)); amp = {}
    for j, (k, h, arr) in enumerate(B): R += g[2 * j] * arr[:, :, 0] + g[2 * j + 1] * arr[:, :, 1]; amp[(k, h)] = (math.hypot(g[2 * j], g[2 * j + 1]), math.degrees(math.atan2(-g[2 * j + 1], g[2 * j])))
    # Hall aus dem Modell (48 kHz, Raumantwort des Erzeugers), Stärke am Rest angepasst
    dry, wet = lauf.model(pattern, c); d = (t0 - lauf.LEAD) * SR - i0; wet = np.concatenate([wet, np.zeros((max(0, L - len(wet)), 2))])[:L]; wet = lauf.shift(wet, d)
    rb = bp(F - R)[wa:wb].reshape(-1); wv = bp(wet)[wa:wb].reshape(-1); gw = float((rb * wv).sum() / (wv * wv).sum()); gw = max(gw, 0.0); R += gw * wet
    def pk(sig, f_, a_, b_):
        tt = np.arange(a_, b_) / SR; z = sig[a_:b_].mean(axis=1) * np.exp(-2j * np.pi * f_ * tt); hh = np.hanning(int(0.012 * SR)); hh /= hh.sum(); return float(np.abs(np.convolve(z, hh, 'same')).max() * 2)
    row = []
    for k, m in enumerate(NOTES):
        ta = int(round((t0 + k * STEPT - 0.01) * SR)) - i0; tb = ta + int(0.09 * SR)
        if ta < wa: ta = wa; tb = wa + int(0.09 * SR)
        bg = pk(F - R, f_of(m), wb + int(0.3 * SR), wb + int(0.9 * SR))
        row.append('%d: %.4f → %.4f (später %.4f)' % (m, pk(F, f_of(m), ta, tb), pk(F - R, f_of(m), ta, tb), bg))
    print('%s: Grundton-Stärken %s | Phasen %s | Hall %.4f' % (label, ' '.join('%.3f' % amp[(k, 1)][0] for k in range(7)), ' '.join('%+.0f' % amp[(k, 1)][1] for k in range(7)), gw)); print('   Spitzen je Ton vorher → nachher: ' + ' | '.join(row))
    hi = lambda z: sg.sosfiltfilt(sg.butter(3, [1700, 6500], 'band', fs=SR, output='sos'), z, axis=0)
    e0 = hi(F)[wa:wb]; e1 = hi(F - R)[wa:wb]; q0 = 10 * np.log10((e0.mean(axis=1)[:int(1.5 * SR)].reshape(-1, SR // 4) ** 2).mean(axis=1)); q1 = 10 * np.log10((e1.mean(axis=1)[:int(1.5 * SR)].reshape(-1, SR // 4) ** 2).mean(axis=1))
    print('   Band 1.7–6.5 kHz je 0.25 s ab Fensterbeginn: vorher', ' '.join('%.0f' % v for v in q0), '| nachher', ' '.join('%.0f' % v for v in q1))
    return i0, R
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); out = {}
    # C: Beginn erst grob suchen (Stufe 1 mit weitem Suchbereich)
    for label, t0, pattern, c, t_a, t_b in (('A', 182.29631, -1, 0.24, 182.46, 184.5), ('B', 210.13773, 1, 0.24, 210.30, 212.3)):
        i0, R = fit2(xd, t0, pattern, c, t_a, t_b, label); out[label] = (i0, R.astype(np.float32))
    best = None; bp = lambda z: sg.sosfiltfilt(sg.butter(3, [1700, 6500], 'band', fs=SR, output='sos'), z, axis=0)
    seg0 = int(196.6 * SR); Fb = bp(xd[seg0:seg0 + int(3.2 * SR)].astype(np.float64)); wa = int((197.10 - 196.6) * SR); wb = int((199.1 - 196.6) * SR)
    for pattern in (1, -1):
        dry, wet = lauf.model(pattern, 0.24); db = bp(dry)
        xc = sum(sg.correlate(Fb[wa:wb, ch], db[:, ch], mode='full') for ch in (0, 1)); lags = np.arange(-len(db) + 1, wb - wa) + wa; sel = (lags >= 0) & (lags <= int(0.9 * SR)); l0 = int(lags[sel][np.argmax(xc[sel])])
        for d in np.arange(l0 - 1.5, l0 + 1.5001, 0.05):
            ds = lauf.shift(np.concatenate([db, np.zeros((len(Fb) - len(db), 2))]) if len(db) < len(Fb) else db[:len(Fb)], d)[wa:wb]; yv = Fb[wa:wb].reshape(-1); a = ds.reshape(-1); g = float((yv * a).sum() / (a * a).sum()); res = float(((yv - g * a) ** 2).sum() / (yv ** 2).sum())
            if best is None or res < best[0]: best = (res, pattern, (seg0 + d) / SR + lauf.LEAD, g)
    print('C grob: erster Ton bei %.5f s, Raster %+d, Stärke %.4f, Rest %.1f dB' % (best[2], best[1], best[3], 10 * np.log10(best[0])))
    i0, R = fit2(xd, best[2], best[1], 0.24, 197.10, 199.1, 'C'); out['C'] = (i0, R.astype(np.float32))
    pickle.dump(out, open('/home/claude/fhnw/an/laeufe.pkl', 'wb'))
