# Die schnelle Melodie der Film-Musik (Orgelflöte, Dreiergruppen in Sechzehnteln) exakt nachbauen. Labor: de − en enthält nur die Melodien beider
# Sprachfassungen (die Begleitung ist gleich und hebt sich auf) – daran lassen sich Töne, Lautstärke und Güte des Nachbaus ohne Störung ablesen.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, musik, musik8a
SR = musik.SR; SRF = 48000; S16 = 6450; N4 = 6230400                # Szene 4 beginnt bei 129.800 s; ein Sechzehntel = 6450 Abtastwerte bei 48 kHz
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12); N_ = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; nm = lambda m: '%s%d' % (N_[m % 12], m // 12 - 1)
def ramp(n, up=True):
    x = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(1, n))); return x if up else x[::-1]
def floete48(m, dur=0.134375 * 1.08):
    n = int(dur * SRF); t = np.arange(n) / SRF; f = f_of(m); x = np.zeros(n)
    for c in (-4, 4):
        for k, a in enumerate([1, 0.3, 0.35, 0.08, 0.1, 0.03, 0.02], 1):
            if f * 2 ** (c / 1200) * k <= 0.40 * SRF: x += a * np.sin(2 * np.pi * f * 2 ** (c / 1200) * k * t)
    x += 0.5 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t / 0.022)
    na, nr = int(0.012 * SRF), max(1, int(min(0.09, dur * 0.3) * SRF)); x[:na] *= ramp(na); x[-nr:] *= ramp(nr, False); return x
def eq48(z, c=0.24):
    z = sg.sosfilt(sg.butter(2, 32, "highpass", fs=SRF, output="sos"), z, axis=0); z = sg.sosfilt(sg.butter(2, 13500, "lowpass", fs=SRF, output="sos"), z, axis=0)
    return z - c * sg.sosfilt(sg.butter(1, [1500, 3800], "bandpass", fs=SRF, output="sos"), z, axis=0)
T0 = 181.0; T1 = 195.0
def lab():
    xd, cd = musik8a.load('de'); xe, ce = musik8a.load('en'); i0, i1 = int(T0 * SR), int(T1 * SR)
    d = (xd[i0:i1].astype(np.float64) - xe[i0:i1]); D = sg.resample_poly(d, 160, 147, axis=0); XD = sg.resample_poly(xd[i0:i1].astype(np.float64), 160, 147, axis=0)
    return xd, xe, D, XD
if __name__ == '__main__':
    xd, xe, D, XD = lab(); Dm = D.sum(axis=1)
    TL = int(0.25 * SRF); tm = {}
    for m in range(62, 93): z = np.zeros(TL); x = floete48(m); z[:len(x)] = x; tm[m] = eq48(z)
    n_a = int(math.ceil(((T0 + 0.3) * SRF - N4) / S16)); n_b = int(((T1 - 0.4) * SRF - N4) / S16); seq = []
    for n in range(n_a, n_b + 1):
        i = N4 + n * S16 - int(T0 * SRF); best = max(((float((Dm[i:i + TL] * tm[m]).sum() / (2 * (tm[m] ** 2).sum())), m) for m in tm), key=lambda q: abs(q[0])); seq.append((n, best[1], best[0]))
    print('Schlitz: Zeit Ton(Stärke) – positiv = deutsche Fassung, negativ = englische')
    for r in range(0, len(seq), 11): print('  ' + ' '.join('%.2f:%s(%+.3f)' % ((N4 + n * S16) / SRF, nm(m), g) for n, m, g in seq[r:r + 11]))

def detect(Dm, lo=62, hi=93):
    TL = int(0.25 * SRF); tm = {}
    for m in range(lo, hi): z = np.zeros(TL); x = floete48(m); z[:len(x)] = x; tm[m] = eq48(z)
    n_a = int(math.ceil(((T0 + 0.3) * SRF - N4) / S16)); n_b = int(((T1 - 0.4) * SRF - N4) / S16); out = []
    for n in range(n_a, n_b + 1):
        i = N4 + n * S16 - int(T0 * SRF); r = {m: float((Dm[i:i + TL] * tm[m]).sum() / (2 * (tm[m] ** 2).sum())) for m in tm}
        mp = max(r, key=lambda m: r[m]); mn = min(r, key=lambda m: r[m]); out.append((n, mp, r[mp], mn, r[mn]))
    return out
