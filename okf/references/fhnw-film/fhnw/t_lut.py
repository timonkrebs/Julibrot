import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx
g = lambda f: cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
print('LUT N:', [int(round(fx.LUT_N[v])) for v in (4, 7, 11, 22, 45, 66, 98, 122, 160, 200, 240)], 'bis Stufe', fx._ln)
print('LUT W:', [int(round(fx.LUT_W[v])) for v in (4, 7, 11, 22, 45, 65, 96, 120, 160, 200, 240)], 'bis Stufe', fx._lw)
def lum(f):
    gg = g(f); return gg[gg > 30].mean()
for k, rng in ((1, range(118, 150, 4)), (2, list(range(0, 30, 4)) + list(range(96, 150, 6)) + [148, 149]), (3, range(0, 56, 5))):
    print('Clip', k + 1, ' '.join(f'{i}:{lum(fx.V[k][i]):.0f}→{lum(fx.get(k, i)):.0f}' for i in rng))
for (k, i, j) in ((1, 148, 149), (2, 0, 1), (2, 148, 149), (3, 0, 1)):
    a, b = g(fx.get(k, i)), g(fx.get(k, j)); a0, b0 = g(np.ascontiguousarray(fx.V[k][i])), g(np.ascontiguousarray(fx.V[k][j]))
    print('Clip', k + 1, 'Bilder', i, j, 'Differenz vorher %.2f → nachher %.2f' % (np.abs(a0 - b0).mean(), np.abs(a - b).mean()))
