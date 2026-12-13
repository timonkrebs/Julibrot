# Eichung: Glockenlauf des Films (Lautstärke, Hallanteil) und Lautstärke der Claps im Bett
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, scipy.signal as sg, musik, musik8a
from musik4 import harmonics, ramp, in_range, Mix, noise_band
SR = musik.SR; KEY = 59; BAR = 2.15; G = BAR / 16; S4 = 129.795
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def bell(m, dur):
    n = int(dur * SR); x = harmonics(f_of(m), n, [1.0, 0.42, 0.20, 0.09], [2.6, 4.5, 7.0, 10.0]); a = int(0.002 * SR); x[:a] *= ramp(a); r = int(0.05 * SR); x[-r:] *= ramp(r, False); return x
def run(wet):
    R = Mix(4.5); T = in_range(KEY, 86, 97)
    for k, stp in enumerate((7, 5, 3, 2, 0, -1, 0)): R.add(0.5 + k * BAR / 32 * 1.5, bell(T + stp, 1.3), 0.5 - 0.03 * k, -0.8 + 1.6 * k / 6, rev=0.9)
    return R.out(wet)
def env(sig, f, t0, t1, win=0.012):
    tt = np.arange(int(t0 * SR), int(t1 * SR)) / SR; z = sig[int(t0 * SR):int(t1 * SR)] * np.exp(-2j * np.pi * f * tt); h = np.hanning(int(win * SR)); h /= h.sum()
    return np.abs(np.convolve(z, h, 'same')) * 2
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); d = xd.mean(axis=1)
    # Lauf A: cis''' (k=3) im Film bei 39.505 + 143.09 … genauer: aus dem Bett: Video 39.449 ↔ Film 182.5375 (Stück ab Zelle 228)
    off = (S4 + 3 * 8 * BAR + ((37 + 228) % 128) * G - 0.06) - (8.871875 + 228 * G - 0.06); print('Film − Video (Stück A): %.4f s' % off)
    for name, t0v in (('A (erstes Loslösen)', 39.203), ('B (bei 49.85)', 49.846)):
        offs = off if name[0] == 'A' else (S4 + 4 * 8 * BAR + ((37 + 307) % 128) * G) - (8.871875 + 307 * G)
        t0 = t0v + offs; print('Lauf', name, 'beginnt im Film bei %.3f s' % t0)
        for k, n in ((3, 97), (4, 95), (5, 94)):
            ta = t0 + k * BAR / 32 * 1.5; e = env(d, f_of(n), ta - 0.3, ta + 2.2)
            i0 = int(0.3 * SR); pk = e[i0:i0 + int(0.06 * SR)].max(); pre = e[int(0.05 * SR):int(0.2 * SR)].mean()
            tail = e[i0 + int(1.45 * SR):i0 + int(1.85 * SR)].mean(); mid = e[i0 + int(0.5 * SR):i0 + int(0.6 * SR)].mean()
            print('   Ton %d: davor %.4f | Spitze %.4f | nach 0.55 s %.4f | Nachhall (1.45–1.85 s) %.4f' % (n, pre, pk, mid, tail))
    for wet in (0.15, 0.30, 0.6):
        y = run(wet).mean(axis=1); print('Nachbau, Hall %.2f:' % wet)
        for k, n in ((3, 97), (4, 95), (5, 94)):
            ta = 0.5 + k * BAR / 32 * 1.5; e = env(y, f_of(n), ta - 0.3, ta + 2.2); i0 = int(0.3 * SR)
            print('   Ton %d: Spitze %.4f | nach 0.55 s %.4f | Nachhall %.4f' % (n, e[i0:i0 + int(0.06 * SR)].max(), e[i0 + int(0.5 * SR):i0 + int(0.6 * SR)].mean(), e[i0 + int(1.45 * SR):i0 + int(1.85 * SR)].mean()))
    # Claps im Bett (Schläge 2 und 4): Band 900–3600 Hz, Spitze der Hüllkurve an den Stellen 4 und 12 gegen 0 und 8
    import soundfile as sf
    x, _ = sf.read('/home/claude/fhnw/musik/bett6_roh.wav', dtype='float32'); m = x.mean(axis=1)
    bp = sg.sosfiltfilt(sg.butter(3, [900, 3600], 'band', fs=SR, output='sos'), m); h = np.hanning(int(0.02 * SR)); h /= h.sum(); e = np.sqrt(np.convolve(bp ** 2, h, 'same'))
    res = {p: [] for p in (0, 4, 8, 12)}
    for b in range(4, 20):
        tb = 55.5 - (22 - b) * BAR
        for p in res: i = int((tb + p * G) * SR); res[p].append(e[i:i + int(0.05 * SR)].max())
    print('Bett, Band 900–3600 Hz, Spitze je Zählzeit (Median): ' + ' '.join('%d: %.4f' % (p, np.median(v)) for p, v in res.items()))
    n = int(0.30 * SR); t = np.arange(n, dtype=np.float32) / SR; ee = np.exp(-t / 0.085)
    for dd in (0.0, 0.011, 0.022): ee += (t >= dd) * np.exp(-np.maximum(0, t - dd) / 0.006) * 0.8
    c = noise_band(n, 900, 3600) * ee; ec = np.sqrt(np.convolve(sg.sosfiltfilt(sg.butter(3, [900, 3600], 'band', fs=SR, output='sos'), c) ** 2, h, 'same'))
    print('Clap (Verstärkung 1), Spitze im selben Band: %.4f' % ec.max())
