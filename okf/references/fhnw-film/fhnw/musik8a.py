# Grundlagen für die neue Komposition: beide Sprachfassungen des Films (gleiche Musik, andere Sprechzeiten), saubere Stellen, Szenen-Raster
import sys, json; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, scipy.signal as sg, musik
SR, STEP = musik.SR, musik.STEP; F = '/home/claude/jb/ton/film'
def load(lang):
    x, _ = sf.read(f'{F}/{lang}-viewer/alt.wav', dtype='float32'); v, _ = sf.read(f'{F}/{lang}-viewer/hq5_stimme.wav', dtype='float32'); m, _ = sf.read(f'{F}/{lang}-viewer/hq5_musik.wav', dtype='float32')
    return x, musik.clean_mask(v.mean(axis=1), m.mean(axis=1))
def intervals(mask, t0, t1, minlen=0.5):
    out = []; s = None
    for i in range(int(t0 / STEP), min(len(mask), int(t1 / STEP))):
        if mask[i] and s is None: s = i
        if (not mask[i] or i == min(len(mask), int(t1 / STEP)) - 1) and s is not None:
            if (i - s) * STEP >= minlen: out.append((round(s * STEP, 2), round(i * STEP, 2)))
            s = None
    return out
if __name__ == '__main__':
    xd, cd = load('de'); xe, ce = load('en'); n = min(len(xd), len(xe))
    a, b = xd[:n].mean(axis=1), xe[:n].mean(axis=1)
    both = cd[:min(len(cd), len(ce))] & ce[:min(len(cd), len(ce))]
    # sind die beiden Fassungen an sauberen Stellen wirklich dieselbe Musik (Probe für Probe)?
    for t0, t1 in ((0.1, 1.0), (8.6, 10.4), (129.3, 130.5), (183.0, 190.0), (230.0, 233.5), (255.0, 259.0), (346.0, 347.3)):
        i0, i1 = int(t0 * SR), int(t1 * SR); ok = both[int(t0 / STEP):int(t1 / STEP)].all()
        r = float(np.corrcoef(a[i0:i1], b[i0:i1])[0, 1]); g = 10 * np.log10((b[i0:i1] ** 2).mean() / (a[i0:i1] ** 2).mean())
        print('%.1f–%.1f s: beide sauber %s, Korrelation de↔en %.4f, Pegel en − de %+.2f dB' % (t0, t1, ok, r, g))
    print('de sauber 225–292:', intervals(cd, 225, 292)); print('en sauber 225–292:', intervals(ce, 225, 292))
    print('de sauber 176–234:', intervals(cd, 176, 234)); print('en sauber 176–234:', intervals(ce, 176, 234))
    print('de sauber 6–12:', intervals(cd, 6, 12, 0.2), '| en:', intervals(ce, 6, 12, 0.2)); print('de sauber 340–348:', intervals(cd, 340, 348, 0.2), '| en:', intervals(ce, 340, 348, 0.2))
    lo = sg.sosfiltfilt(sg.butter(4, [35, 110], 'band', fs=SR, output='sos'), a)
    for t0 in (9.70, 47.5, 86.8, 129.81, 233.02, 288.82, 305.92, 327.53):
        e = np.array([10 * np.log10((lo[int((t0 - 0.15 + j * 0.005) * SR):int((t0 - 0.14 + j * 0.005) * SR)] ** 2).mean() + 1e-12) for j in range(60)]); j = int(np.argmax(np.diff(e)))
        print('Einschlag %.2f → genauer %.3f s' % (t0, t0 - 0.15 + (j + 1) * 0.005))
