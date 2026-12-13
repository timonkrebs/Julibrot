# Angleich meiner Export-Bilder (Standard-Darstellung, verlustfrei) an den Look der Clips vom Gerät: Tonwert-Kurve je Farbkanal
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx
def load(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
def fit_channel(pairs, c):
    ha = np.zeros(256); hb = np.zeros(256)
    for a, b in pairs:
        ha += np.bincount(a[..., c].reshape(-1), minlength=256); hb += np.bincount(b[..., c].reshape(-1), minlength=256)
    ca = np.cumsum(ha) / ha.sum(); cb = np.cumsum(hb) / hb.sum()
    lut = np.interp(ca - 0.5 * ha / ha.sum(), cb - 0.5 * hb / hb.sum(), np.arange(256))
    last = int(np.nonzero(ha >= 150)[0].max())
    lut[last + 1:] = np.interp(np.arange(last + 1, 256), [last, 255], [lut[last], min(255.0, lut[last] * 255 / last)])
    lut = np.maximum.accumulate(lut)
    k = np.exp(-0.5 * (np.arange(-5, 6) / 1.8) ** 2); k /= k.sum()
    sm = np.convolve(np.pad(lut, 5, mode='edge'), k, mode='valid'); sm[:12] = lut[:12]
    return np.clip(np.rint(sm), 0, 255).astype(np.uint8)
def fit(pairs): return np.stack([fit_channel(pairs, c) for c in range(3)], axis=1)      # [256, 3]
def apply(f, L): return np.stack([cv2.LUT(np.ascontiguousarray(f[..., c]), np.ascontiguousarray(L[:, c])) for c in range(3)], axis=-1)
def bright(f, thr=36):
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32); m = cv2.GaussianBlur(g, (0, 0), 1.0) > thr
    return float(np.sqrt(g[m].mean() * np.percentile(g[m], 90)))
if __name__ == '__main__':
    P = [(load('/home/claude/fhnw/render/t_NW/000.png'), np.ascontiguousarray(fx.V[2][0])), (load('/home/claude/fhnw/render/t_NW/149.png'), np.ascontiguousarray(fx.V[2][149]))]
    L = fit(P); np.save('/home/claude/fhnw/lut_dev.npy', L)
    print('Kurve (meins → deins) R G B bei', [(v, L[v].tolist()) for v in (5, 6, 9, 20, 40, 80, 120, 160, 200, 240)])
    g = lambda f: cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
    for (a, b), n in zip(P, ('N', 'W')):
        a2 = apply(a, L)
        print(n, 'Differenz vorher %.2f → nachher %.2f | Helligkeit meins %.1f → %.1f, deins %.1f | Ausdehnung nachher %s deins %s' % (np.abs(g(a) - g(b)).mean(), np.abs(g(a2) - g(b)).mean(), bright(a), bright(a2), bright(b), fx.extent(a2), fx.extent(b)))
    for n, f in (('F', fx.V[3][149]), ('N', fx.V[2][0]), ('W', fx.V[2][149]), ('H (dein Clip, Staub ∞)', fx.V[1][0])):
        f = np.ascontiguousarray(f); e = fx.extent(f); print(n, 'Helligkeit %.1f' % bright(f), 'Höhe', e[3] - e[2], 'Breite', e[1] - e[0], 'Mitte', (e[0] + e[1]) / 2, (e[2] + e[3]) / 2)
