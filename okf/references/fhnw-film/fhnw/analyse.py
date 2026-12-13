import numpy as np, cv2
names = ['7df18996', 'e91484c7', 'e4d2e0eb', '6c2cacf9']; lab = ['F→H', 'H→N', 'N→W', 'W→F']
V = [np.load(f'/home/claude/fhnw/{n}.npy', mmap_mode='r') for n in names]
g = lambda f: cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32)
for v, l in zip(V, lab):
    d = [float(np.abs(g(v[i + 1]) - g(v[i])).mean()) for i in range(0, 149, 1)]
    print(l, 'Bild-zu-Bild-Differenz (alle 10):', ' '.join(f'{x:.2f}' for x in d[::10]), '| letzte:', f'{d[-1]:.2f}', '| gleiche Bilder:', sum(x < 1e-3 for x in d))
print('Nahtstellen (mittlere Differenz, zum Vergleich Bild-zu-Bild oben):')
for k in range(4):
    a = g(V[k][-1]); b = g(V[(k + 1) % 4][0])
    print(lab[k], 'Ende  ↔ ', lab[(k + 1) % 4], 'Anfang: %.3f' % np.abs(a - b).mean(), 'max %.0f' % np.abs(a - b).max())
# Hintergrund und Tinte der Ruhebilder
for k, ch in enumerate('FHNW'):
    f = V[k][0]; gg = g(f)
    ys, xs = np.nonzero(cv2.GaussianBlur(gg, (0, 0), 2) > 30)
    print(ch, 'Hintergrund Ecken', f[5, 5], f[1070, 1910], f[540, 100], '| Tinte x %d–%d y %d–%d (B %d, H %d)' % (xs.min(), xs.max(), ys.min(), ys.max(), xs.max() - xs.min(), ys.max() - ys.min()))
