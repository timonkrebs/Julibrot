# Neu gerechnete Clips (verlustfreie PNG, Standard-Darstellung) an den Look der Clips vom Gerät angleichen und als .npy ablegen
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, os, fx, dev
R = '/home/claude/fhnw/render'
load = lambda d, i: dev.load(f'{R}/{d}/{i:03d}.png')
pairs = [(load('t_NW', 0), np.ascontiguousarray(fx.V[2][0])), (load('t_NW', 149), np.ascontiguousarray(fx.V[2][149])),
         (load('c_HN', 149), np.ascontiguousarray(fx.V[2][0])), (load('c_FH', 0), np.ascontiguousarray(fx.V[3][149]))]
L = dev.fit(pairs)
for c, (bm, bt) in enumerate(zip((5, 6, 9), (4, 5, 7))): L[:bm + 1, c] = bt
np.save('/home/claude/fhnw/lut_dev2.npy', L)
g = lambda f: cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
for (a, b), n in zip(pairs, ('N (Probe)', 'W (Probe)', 'N: Ende H→N neu ↔ Anfang N→W', 'F: Anfang F→H neu ↔ Ende W→F')):
    a2 = dev.apply(a, L); print(n, 'Differenz %.2f → %.2f | Helligkeit %.1f → %.1f, Clip vom Gerät %.1f | Ausdehnung %s ↔ %s' % (np.abs(g(a) - g(b)).mean(), np.abs(g(a2) - g(b)).mean(), dev.bright(a), dev.bright(a2), dev.bright(b), fx.extent(a2), fx.extent(b)))
for d, name in (('c_FH', 'new_FH'), ('c_HN', 'new_HN')):
    out = np.lib.format.open_memmap(f'/home/claude/fhnw/{name}.npy', mode='w+', dtype=np.uint8, shape=(150, 1080, 1920, 3))
    for i in range(150): out[i] = dev.apply(load(d, i), L)
    out.flush(); del out; print(name, 'abgelegt')
