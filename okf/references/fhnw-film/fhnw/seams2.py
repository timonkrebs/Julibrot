import numpy as np, cv2
names = ['7df18996', 'e91484c7', 'e4d2e0eb', '6c2cacf9']
V = [np.load(f'/home/claude/fhnw/{n}.npy', mmap_mode='r') for n in names]
g = lambda f: cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32)
def shift(a, b, crop):
    y0, y1, x0, x1 = crop
    A = cv2.GaussianBlur(a[y0:y1, x0:x1], (0, 0), 1.5); B = cv2.GaussianBlur(b[y0:y1, x0:x1], (0, 0), 1.5)
    (dx, dy), resp = cv2.phaseCorrelate(A, B, cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F))
    return round(dx, 2), round(dy, 2), round(resp, 3)
a = g(V[0][-1]); b = g(V[1][0])
print('H: Mitte', shift(a, b, (400, 700, 560, 1360)), 'oben', shift(a, b, (150, 400, 560, 1360)), 'unten', shift(a, b, (700, 950, 560, 1360)), 'links', shift(a, b, (250, 850, 560, 960)), 'rechts', shift(a, b, (250, 850, 960, 1360)))
a = g(V[3][-1]); b = g(V[0][0])
print('F: Mitte', shift(a, b, (400, 700, 560, 1360)), 'oben', shift(a, b, (150, 400, 560, 1360)), 'unten', shift(a, b, (700, 950, 560, 1360)), 'links', shift(a, b, (250, 850, 560, 960)), 'rechts', shift(a, b, (250, 850, 960, 1360)))
# Helligkeits-Verhältnis nach Stufen (Mitte, gleiche Geometrie): Median von b bei a in Klassen
for name, a3, b3 in (('H: Clip1-Ende → Clip2-Anfang', V[0][-1], V[1][0]), ('F: Clip1-Anfang → Clip4-Ende', V[0][0], V[3][-1]), ('N-Blitz: Clip2 Bild 148 → 149', V[1][148], V[1][149]), ('W-Blitz: Clip3 Bild 148 → 149', V[2][148], V[2][149]), ('W-Blitz: Clip4 Bild 1 → 0', V[3][1], V[3][0])):
    A = cv2.GaussianBlur(np.ascontiguousarray(a3[300:800, 560:1360]), (0, 0), 2).reshape(-1).astype(np.float32); B = cv2.GaussianBlur(np.ascontiguousarray(b3[300:800, 560:1360]), (0, 0), 2).reshape(-1).astype(np.float32)
    out = []
    for lo in (10, 20, 40, 60, 90, 120, 160, 200):
        m = (A >= lo) & (A < lo * 1.25)
        out.append('%d→%.0f' % (np.median(A[m]), np.median(B[m])) if m.sum() > 300 else '-')
    print(name, ' '.join(out))
