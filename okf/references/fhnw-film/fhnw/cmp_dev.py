import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx
g = lambda f: cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32)
def load(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
rows = []
for i in (0, 1, 148, 149):
    m = load(f'/home/claude/fhnw/render/t_NW/{i:03d}.png'); u = np.ascontiguousarray(fx.V[2][i])
    gm, gu = g(m), g(u)
    (dx, dy), resp = cv2.phaseCorrelate(cv2.GaussianBlur(gm, (0, 0), 1.5), cv2.GaussianBlur(gu, (0, 0), 1.5))
    ink = (gm > 30) | (gu > 30)
    print('Bild %3d: mittlere Differenz %.2f | Versatz %.2f, %.2f | Helligkeit Tinte meins %.1f, deins %.1f | Ausdehnung meins %s deins %s | Hintergrund %s %s' % (
        i, np.abs(gm - gu).mean(), dx, dy, gm[gm > 30].mean(), gu[gu > 30].mean(), fx.extent(m), fx.extent(u), m[5, 5], u[5, 5]))
    if i in (0, 149): rows.append(np.concatenate([m[240:840, 560:1360], u[240:840, 560:1360], np.clip(np.abs(m[240:840, 560:1360].astype(int) - u[240:840, 560:1360]) * 4, 0, 255).astype(np.uint8)], axis=1))
cv2.imwrite('/home/claude/fhnw/cmp_dev.png', cv2.cvtColor(cv2.resize(np.concatenate(rows, axis=0), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
