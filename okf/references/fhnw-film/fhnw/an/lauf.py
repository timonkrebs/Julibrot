# Glockenläufe der Film-Musik exakt nachbauen (Formeln des Erzeugers, 48 kHz, Hall, Klangregelung) und an den Film anpassen – zum Abziehen.
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, scipy.signal as sg, math, musik, musik8a
SR = musik.SR; SRF = 48000; KEY = 59; BAR = 2.15
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def ramp(n, up=True):
    x = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(1, n))); return x if up else x[::-1]
def bell48(m, dur):
    n = int(dur * SRF); t = np.arange(n) / SRF; x = np.zeros(n)
    for k, (a, d) in enumerate(zip([1.0, 0.42, 0.20, 0.09], [2.6, 4.5, 7.0, 10.0]), 1): x += a * np.sin(2 * np.pi * f_of(m) * k * t) * np.exp(-d * t)
    a_ = int(0.002 * SRF); x[:a_] *= ramp(a_); r = int(0.05 * SRF); x[-r:] *= ramp(r, False); return x
_ir = None
def ir48():
    global _ir
    if _ir is None:
        n_ir = int(2.3 * SRF); t = np.arange(n_ir, dtype=np.float32) / SRF
        ir = np.stack([sg.sosfilt(sg.butter(2, [250, 5200], "bandpass", fs=SRF, output="sos"), np.random.default_rng(s).standard_normal(n_ir)) for s in (1, 2)], axis=1) * np.exp(-t * (6.9 / 1.9))[:, None]
        ir[: int(0.018 * SRF)] = 0; ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :]; _ir = ir
    return _ir
LEAD = 0.05
def model(pattern, c):
    """(trocken, Hall) bei 44.1 kHz, je Stereo; der erste Ton setzt LEAD s nach Beginn ein. pattern ±1: Rundung der ungeraden Töne im 48-kHz-Raster."""
    n = int(5.0 * SRF); dry = np.zeros((n, 2)); T = 95; N0 = int(LEAD * SRF)
    for k, stp in enumerate((7, 5, 3, 2, 0, -1, 0)):
        i = N0 + int(round(k * 4837.5 + (0.5 * pattern if k % 2 else 0))); x = bell48(T + stp, 1.3); g = 0.5 - 0.03 * k; th = (-0.8 + 1.6 * k / 6 + 1) * math.pi / 4
        dry[i:i + len(x), 0] += math.cos(th) * g * x; dry[i:i + len(x), 1] += math.sin(th) * g * x
    ir = ir48(); wet = np.stack([sg.fftconvolve(0.9 * dry[:, ch], ir[:, ch])[:n] for ch in (0, 1)], axis=1)
    def eq(z):
        z = sg.sosfilt(sg.butter(2, 32, "highpass", fs=SRF, output="sos"), z, axis=0); z = sg.sosfilt(sg.butter(2, 13500, "lowpass", fs=SRF, output="sos"), z, axis=0)
        return z - c * sg.sosfilt(sg.butter(1, [1500, 3800], "bandpass", fs=SRF, output="sos"), z, axis=0)
    return [sg.resample_poly(eq(z), 147, 160, axis=0) for z in (dry, wet)]
def shift(z, d):                                             # um d Abtastwerte (auch gebrochen) später
    n = len(z); Z = np.fft.rfft(z, axis=0); f = np.fft.rfftfreq(n); return np.fft.irfft(Z * np.exp(-2j * np.pi * f * d)[:, None], n, axis=0)
def fit(x, t_first, t_a, t_b, label):
    """Lauf mit erstem Ton nahe t_first (Film-Zeit); Anpassung im Fenster [t_a, t_b]. → (Beginn des Modells in Abtastwerten, Signal zum Abziehen)"""
    bp = lambda z: sg.sosfiltfilt(sg.butter(3, [1700, 6500], 'band', fs=SR, output='sos'), z, axis=0)
    i0 = int(round((t_first - LEAD) * SR)) - 400; L = int(5.0 * SR) + 800; F = x[i0:i0 + L].astype(np.float64); Fb = bp(F); wa, wb = int(round(t_a * SR)) - i0, int(round(t_b * SR)) - i0
    best = None
    for c in (0.24, 0.33, 0.0):
        for pattern in (1, -1):
            dry, wet = model(pattern, c); pad = np.zeros((L - len(dry), 2)); dry = np.concatenate([dry, pad]); wet = np.concatenate([wet, pad]); db, wb_ = bp(dry), bp(wet)
            # grob: Kreuzkorrelation über ±600 Abtastwerte
            xc = sum(sg.correlate(Fb[wa:wb, ch], db[:, ch], mode='full') for ch in (0, 1)); lags = np.arange(-len(db) + 1, wb - wa) + wa; sel = (lags >= 0) & (lags <= 800); l0 = int(lags[sel][np.argmax(xc[sel])])
            for d in np.arange(l0 - 1.5, l0 + 1.5001, 0.05):
                ds, ws = shift(db, d)[wa:wb], shift(wb_, d)[wa:wb]; A = np.stack([ds.reshape(-1), ws.reshape(-1)], axis=1); y = Fb[wa:wb].reshape(-1)
                g, *_ = np.linalg.lstsq(A, y, rcond=None); res = float(((y - A @ g) ** 2).sum() / (y ** 2).sum())
                if best is None or res < best[0]: best = (res, c, pattern, d, g)
    res, c, pattern, d, g = best; dry, wet = model(pattern, c); pad = np.zeros((L - len(dry), 2)); R = g[0] * shift(np.concatenate([dry, pad]), d) + g[1] * shift(np.concatenate([wet, pad]), d)
    t0 = (i0 + d) / SR + LEAD
    # Probe: Schmalband-Spitzen der Töne im Fenster vorher/nachher
    def pk(sig, f_, a_, b_):
        tt = np.arange(a_, b_) / SR; z = sig[a_:b_].mean(axis=1) * np.exp(-2j * np.pi * f_ * tt); h = np.hanning(int(0.012 * SR)); h /= h.sum(); return float(np.abs(np.convolve(z, h, 'same')).max() * 2)
    row = []
    for k, m in ((3, 97), (4, 95), (5, 94), (6, 95), (1, 100), (0, 102)):
        ta = int(round((t0 + k * 0.10078125 - 0.01) * SR)) - i0; tb = ta + int(0.08 * SR)
        if ta < wa: continue
        row.append('%d: %.4f → %.4f' % (m, pk(F, f_of(m), ta, tb), pk(F - R, f_of(m), ta, tb)))
    hb = bp(F - R)[wa:wb]; print('%s: erster Ton bei %.5f s | Klangregelung c = %.2f, Raster %+d | trocken %.4f, Hall %.4f | Rest im Band 1.7–6.5 kHz: %.1f dB (Fenster %.2f–%.2f) | Spitzen je Ton: %s' % (label, t0, c, pattern, g[0], g[1], 10 * np.log10(res), t_a, t_b, ' | '.join(row)))
    return i0, R
if __name__ == '__main__':
    xd, cd = musik8a.load('de')
    # grobe Suche nach Läufen in Szene 4 (de): Anstiege der sieben Töne im Abstand 0.1008 s
    m = xd.mean(axis=1); t0s, t1s = 129.8, 233.0; hop = 0.005; nh = int((t1s - t0s) / hop); score = np.zeros(nh)
    for k, n_ in enumerate((102, 100, 98, 97, 95, 94, 95)):
        tt = np.arange(int(t0s * SR), int(t1s * SR)) / SR; z = m[int(t0s * SR):int(t1s * SR)] * np.exp(-2j * np.pi * f_of(n_) * tt); h = np.hanning(int(0.02 * SR)); h /= h.sum(); e = np.abs(sg.fftconvolve(z, h, 'same'))
        eh = e[::int(hop * SR)][:nh]; on = np.clip(np.diff(eh, prepend=eh[0]), 0, None); sh = int(round(k * 0.10078125 / hop)); score[:nh - sh] += np.sqrt(on[sh:] + 1e-12)
    pk_i, _ = sg.find_peaks(score, height=np.percentile(score, 99.7), distance=int(0.5 / hop)); print('Läufe im Film (de), Szene 4 – Kandidaten (Beginn, Stärke):', ' '.join('%.2f(%.2f)' % (t0s + i * hop, score[i]) for i in pk_i))
