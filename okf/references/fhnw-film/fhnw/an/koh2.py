# Annahme: Die Szenen des Films liegen auf Vielfachen von 0.1 s (Titel = 9.700 s, Takt 2.425 s); unbekannt ist nur der Versatz d der Tonspur.
# Probe: letzter Titel-Takt (Dominante: Flöten, Pedal, verminderter Septakkord) neu erzeugt und gegen den Film gelegt.
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, scipy.signal as sg, musik, musik8a
from musik4 import organ, in_range
SR = musik.SR; KEY = 59; Td = in_range(KEY, 62, 73)
def model(bar, S, t_a, t_b, parts=('fl', 'ped', 'dim')):
    """Summe der Orgeltöne des letzten Titel-Takts im Zeitfenster [t_a, t_b] (Film-Zeit ohne Versatz), Szenenwechsel bei S"""
    T3 = S - bar; n = int(round((t_b - t_a) * SR)); out = np.zeros(n + 2 * SR)
    def add(m, t_on, dur, reg, gain):
        y = organ(m, dur, reg) * gain; i = int(round((t_on - t_a) * SR)) + SR
        a = max(0, i); b = min(len(out), i + len(y))
        if b > a: out[a:b] += y[a - i:b - i]
    if 'fl' in parts:
        for m in (58, 61, 66): add(m, T3, bar * 0.98, 'floete', 0.42)
    if 'ped' in parts: add(in_range(KEY + 7, 33, 44), T3, bar * 0.98, 'pedal', 0.75)
    if 'dim' in parts:
        for k, st in enumerate((-1, 2, 5, 8, 11, 14)): add(Td + st, T3 + k * bar / 9, S - (T3 + k * bar / 9) + 0.12, 'plenum', 0.8 * (0.7 + 0.06 * k))
    return out[SR:SR + n]
if __name__ == '__main__':
    xe, _ = musik8a.load('en'); xd, _ = musik8a.load('de')
    t_a, t_b = 8.62, 9.66
    for lang, xx in (('en', xe),):
        x = xx.mean(axis=1); seg = x[int(t_a * SR) - 2000:int(t_b * SR) + 2000].copy(); tt = t_a - 2000 / SR + np.arange(len(seg)) / SR
        seg *= 10 ** (9.0 * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 8.12) / 1.0, 0, 1))) / 20)
        for band in ((200, 3000), (200, 700), (700, 3000)):
            bp = lambda z: sg.sosfiltfilt(sg.butter(3, band, 'band', fs=SR, output='sos'), z)
            F = bp(seg)
            for (bar, S, lab) in ((2.425, 9.700, 'Raster 0.1 s'), (2.42375, 9.695, 'bisher (9.695)')):
                Y = bp(model(bar, S, t_a, t_b)); n = len(Y); w = np.hanning(n); best = (-1, 0); vals = []
                for l in range(-600, 301):                                  # d = l / SR: Film(t) ≈ Modell(t − d)
                    f = F[2000 + l:2000 + l + n]; r = float((f * Y * w).sum() / np.sqrt((f * f * w).sum() * (Y * Y * w).sum())); vals.append(r)
                    if r > best[0]: best = (r, l)
                vals = np.array(vals); print('%s, %d–%d Hz, %s: beste Deckung %.3f bei d = %+.2f ms | bei 0: %.3f | Mittel |r| %.3f' % (lang, band[0], band[1], lab, best[0], best[1] / SR * 1000, vals[600], np.abs(vals).mean()))
