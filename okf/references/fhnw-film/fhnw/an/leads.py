# Melodietöne (Glocken) der Film-Musik finden: de und en haben dieselbe Begleitung, aber verschiedene Melodien → im Unterschied de − en stehen nur die Glocken.
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, musik, musik8a
SR = musik.SR; S4 = 129.795; BAR = 2.15; E8 = BAR / 8
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12)
N_ = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; nm = lambda m: '%s%d' % (N_[m % 12], m // 12 - 1)
def find(xd, xe, t0, t1, thr=0.0045):
    d = xd.mean(axis=1); e = xe.mean(axis=1); out = []
    n0 = int(np.ceil((t0 - S4) / E8)); n1 = int((t1 - S4) / E8)
    L = int(0.12 * SR); tt = np.arange(L) / SR; w = np.hanning(2 * L)[L:]            # Fenster nach dem Einsatz (fällt ab)
    wp = np.hanning(2 * L)[:L]
    for n in range(n0, n1 + 1):
        for off in (0.0,):
            t = S4 + n * E8 + off; i = int(round(t * SR))
            for m in range(64, 96):
                c = np.exp(-2j * np.pi * f_of(m) * tt)
                def amp(x, a, win): return abs((x[a:a + L] * win * c).sum()) / win.sum() * 2
                ad, ae = amp(d, i, w), amp(e, i, w); pd_, pe = amp(d, i - L, wp), amp(e, i - L, wp)
                rd, re_ = ad - pd_, ae - pe                       # Anstieg beim Einsatz
                diff = amp(d - e, i, w); pre = amp(d - e, i - L, wp)
                if diff > thr and diff > 2.2 * pre: out.append((round(t, 3), n, m, 'de' if ad > ae else 'en', round(float(diff), 4)))
    # je Zeitpunkt nur die stärkste Tonhöhe und ihre Nachbarn unterdrücken
    best = {}
    for (t, n, m, who, a) in out:
        k = (n, who)
        if k not in best or a > best[k][4]: best[k] = (t, n, m, who, a)
    return sorted(best.values())
if __name__ == '__main__':
    xd, _ = musik8a.load('de'); xe, _ = musik8a.load('en')
    for (a, b) in ((181.5, 200.0), (209.5, 215.5)):
        r = find(xd, xe, a, b)
        for who in ('de', 'en'):
            print('Film %.1f–%.1f, %s:' % (a, b, who), ' '.join('%s@%.2f(%.0f)' % (nm(m), t, a_ * 1000) for (t, n, m, w_, a_) in r if w_ == who))
