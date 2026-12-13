# Video 3, vierte Fassung der Ablösungen: Der neue Buchstabe leuchtet klein in der Mitte des alten auf, wächst und kommt aus ihm heraus.
import sys, os, json; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, v2, v3, v5
S, W, H, YC, TD = v2.S, fx.W_, fx.H_, v2.YC, v2.TD
sm = fx.smooth
C0 = 0.16                                                    # Anfangsgrösse des neuen Buchstabens (Anteil der Endgrösse)
def gains(u):
    a_new = sm(u / 0.035)                                             # blendet in wenigen Bildern ein (kein Sprung)
    c_new = C0 + (1 - C0) * sm(u / 0.78)                              # wächst von 16 % auf volle Grösse
    k_new = 1 + 0.9 * (1 - sm(u / 0.6))                               # leuchtet am Anfang hell (×1.9), kühlt ab
    g_new = sm(u / 0.05) * (1 - sm((u - 0.12) / 0.62))                # Schein um den neuen: am Anfang stark, verklingt bis er draussen ist
    zoom = 1 + 0.05 * np.sin(np.pi * min(1.0, u / 0.72)) ** 2
    return a_new, c_new, k_new, g_new, zoom
def detach(j, n):
    u = n / (TD - 1); e = fx.smoother(u); a_new, c_new, k_new, g_new, zoom = gains(u)
    rest, A, B = v2.blank(), v2.blank(), v2.blank()
    if j == 1:
        s = S ** e; X = lambda p: W / 2 + (p - W / 2) * s / S + (1 - e) * v3.D0[0]; Y = YC + (1 - e) * v3.D0[1]; zoom = 1.0
    else:
        s = S; X = lambda p: p; Y = YC
        for i in range(j - 1): v2.standing(rest, i, v2.P(i, j) + e * (v2.P(i, j + 1) - v2.P(i, j)))
    xa = X(v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)))
    v3.put(A, v2.REST[j - 1], s, v2.CEN[j - 1], (xa, Y))
    c = np.maximum(rest, A)
    if a_new > 0.003:
        a = (v2.CEN[j - 1][0] + e * (v2.CEN[j][0] - v2.CEN[j - 1][0]), v2.CEN[j - 1][1] + e * (v2.CEN[j][1] - v2.CEN[j - 1][1]))
        v3.put(B, fx.get(j - 1, n), s * c_new, a, (X(v2.P(j - 1, j) + e * (v2.P(j, j + 1) - v2.P(j - 1, j))), Y))
        Bk = np.maximum(cv2.convertScaleAbs(B, alpha=float(a_new * k_new), beta=0), v5.BGA) if abs(a_new * k_new - 1) > 0.003 else B
        c = np.maximum(c, Bk)
        c = v5.screen(c, v5.bloom(B, 1.25 * a_new * g_new / max(c_new, 0.3) ** 0.5))          # kleiner Körper: Schein etwas kräftiger, damit er trägt
    if zoom > 1.0005:
        M = np.float32([[zoom, 0, (1 - zoom) * xa], [0, zoom, (1 - zoom) * Y]])
        c = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fx.BG)
    return c
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    print('Naht: Bild 0 gegen Schleife', int(np.abs(detach(1, 0).astype(int) - v3.F0.astype(int)).max()), '| H Bild 149 gegen v3', int(np.abs(detach(1, 149).astype(int) - v3.detach_h(149).astype(int)).max()),
          '| N Bild 0 gegen Ruhe', int(np.abs(detach(2, 0).astype(int) - v2.frame(v2.T0 + TD + v2.TR - 1).astype(int)).max()), '| W Bild 149 gegen v2', int(np.abs(detach(3, 149).astype(int) - v2.frame(v2.T0 + 3 * TD + 2 * v2.TR - 1).astype(int)).max()))
    for j in (1, 2):
        ns = (3, 9, 18, 30, 45, 62, 85, 115, 149)
        tiles = [cv2.resize(detach(j, n), (640, 360), interpolation=cv2.INTER_AREA) for n in ns]
        for t, n in zip(tiles, ns): cv2.putText(t, f'{n / 30:.1f} s', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 210, 255), 1, cv2.LINE_AA)
        cv2.imwrite(f'/home/claude/fhnw/t6_{j}.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in (0, 3, 6)], axis=0), cv2.COLOR_RGB2BGR))
if __name__ == '__main__' and not sys.argv[1:]:
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s6', exist_ok=True)
    new = {'th': lambda: (detach(1, n) for n in range(TD)), 'tn': lambda: (detach(2, n) for n in range(TD)), 'tw': lambda: (detach(3, n) for n in range(TD))}
    parts = []
    for name, gen in v3.SCENES:
        if name in new:
            p = f'{OUT}/s6/{name}.mp4'; n = fx.scene(p, new[name]()); print(name, n, flush=True)
        elif name == 'fhnw': p = f'{OUT}/s4/fhnw.mp4'
        else: p = f'{OUT}/s3/{name}.mp4'
        assert os.path.exists(p), p; parts.append(p)
    fx.concat(parts, f'{OUT}/FHNW_Film4.mp4'); print('fertig')
