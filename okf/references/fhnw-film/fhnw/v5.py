# Video 3, dritte Fassung der Ablösungen: Der neue Buchstabe entsteht aus dem alten.
#  – der alte beginnt zu glühen (warmer Schein, der sich aufbaut)
#  – der neue kommt klein und dunkel aus seiner Mitte heraus, wächst und wird hell, während er nach rechts wandert und sich verwandelt
#  – der Schein geht dabei vom alten auf den neuen über und verklingt; die Kamera rückt kurz etwas näher (ab dem zweiten Buchstaben)
import sys, os, json; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, v2, v3
S, W, H, YC, TD = v2.S, fx.W_, fx.H_, v2.YC, v2.TD
sm = fx.smooth
BGA = np.array(fx.BG, np.uint8)
WARM = np.array([1.0, 0.80, 0.56], np.float32)                 # Farbe des Glühens
def bloom(img, strength):
    """weicher Schein um die hellen Stellen eines Bildes (zwei Weiten), als Licht-Ebene 0…255 (float32, Viertel-Grösse gerechnet)"""
    if strength <= 0.004: return None
    q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); q = np.maximum(q - 14.0, 0)
    g = 0.9 * cv2.GaussianBlur(q, (0, 0), 3.0) + 1.5 * cv2.GaussianBlur(q, (0, 0), 9.0) + 1.2 * cv2.GaussianBlur(q, (0, 0), 22.0)
    lum = g.mean(axis=2, keepdims=True)
    return cv2.resize(strength * (0.45 * g + 0.55 * lum * WARM), (W, H), interpolation=cv2.INTER_LINEAR)
def screen(canvas, light):
    if light is None: return canvas
    L = np.clip(light, 0, 255) / 255.0
    return np.clip(np.rint(255 - (255 - canvas.astype(np.float32)) * (1 - L)), 0, 255).astype(np.uint8)
def gains(u):
    """u = Zeit in der Ablösung (0…1): Glühen des alten, Helligkeit / Grösse / Glühen des neuen, Kamera-Nähe"""
    g_old = sm(u / 0.16) * (1 - sm((u - 0.42) / 0.40))                 # baut sich in 0.8 s auf, verklingt, wenn der neue draussen ist
    b_new = sm((u - 0.05) / 0.27)                                      # der neue wird sichtbar
    c_new = 0.42 + 0.58 * sm(u / 0.62)                                 # und wächst von 42 % auf volle Grösse
    g_new = sm((u - 0.08) / 0.25) * (1 - sm((u - 0.50) / 0.42))        # er glüht nach
    zoom = 1 + 0.05 * np.sin(np.pi * min(1.0, u / 0.72)) ** 2
    return g_old, b_new, c_new, g_new, zoom
def detach(j, n):
    u = n / (TD - 1); e = fx.smoother(u); g_old, b_new, c_new, g_new, zoom = gains(u)
    rest, A, B = v2.blank(), v2.blank(), v2.blank()
    if j == 1:
        s = S ** e; X = lambda p: W / 2 + (p - W / 2) * s / S + (1 - e) * v3.D0[0]; Y = YC + (1 - e) * v3.D0[1]; zoom = 1.0
    else:
        s = S; X = lambda p: p; Y = YC
        for i in range(j - 1): v2.standing(rest, i, v2.P(i, j) + e * (v2.P(i, j + 1) - v2.P(i, j)))
    xa = X(v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)))
    v3.put(A, v2.REST[j - 1], s, v2.CEN[j - 1], (xa, Y))
    if b_new > 0.003:
        a = (v2.CEN[j - 1][0] + e * (v2.CEN[j][0] - v2.CEN[j - 1][0]), v2.CEN[j - 1][1] + e * (v2.CEN[j][1] - v2.CEN[j - 1][1]))
        v3.put(B, fx.get(j - 1, n), s * c_new, a, (X(v2.P(j - 1, j) + e * (v2.P(j, j + 1) - v2.P(j - 1, j))), Y))
        if b_new < 0.997: B = np.maximum(cv2.convertScaleAbs(B, alpha=float(b_new), beta=0), BGA)
    A2 = np.maximum(cv2.convertScaleAbs(A, alpha=1 + 0.14 * g_old, beta=0), BGA) if g_old > 0.003 else A
    c = np.maximum(np.maximum(rest, A2), B)
    c = screen(c, bloom(A, 0.55 * g_old)); c = screen(c, bloom(B, 0.48 * g_new))
    if zoom > 1.0005:                                        # Kamera rückt kurz näher an den alten Buchstaben
        M = np.float32([[zoom, 0, (1 - zoom) * xa], [0, zoom, (1 - zoom) * Y]])
        c = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fx.BG)
    return c
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    print('Naht: Bild 0 gegen Schleife', int(np.abs(detach(1, 0).astype(int) - v3.F0.astype(int)).max()), '| H Bild 149 gegen v3', int(np.abs(detach(1, 149).astype(int) - v3.detach_h(149).astype(int)).max()),
          '| N Bild 0 gegen Ruhe', int(np.abs(detach(2, 0).astype(int) - v2.frame(v2.T0 + TD + v2.TR - 1).astype(int)).max()), '| N Bild 149 gegen v2', int(np.abs(detach(2, 149).astype(int) - v2.frame(v2.T0 + 2 * TD + v2.TR - 1).astype(int)).max()),
          '| W Bild 149 gegen v2', int(np.abs(detach(3, 149).astype(int) - v2.frame(v2.T0 + 3 * TD + 2 * v2.TR - 1).astype(int)).max()))
    for j in (1, 3):
        tiles = [cv2.resize(detach(j, n), (640, 360), interpolation=cv2.INTER_AREA) for n in (0, 12, 26, 40, 56, 75, 98, 124, 149)]
        for t, n in zip(tiles, (0, 12, 26, 40, 56, 75, 98, 124, 149)): cv2.putText(t, f'{n / 30:.1f} s', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 210, 255), 1, cv2.LINE_AA)
        cv2.imwrite(f'/home/claude/fhnw/t5_{j}.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in (0, 3, 6)], axis=0), cv2.COLOR_RGB2BGR))

if __name__ == '__main__' and not sys.argv[1:]:
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s5', exist_ok=True)
    new = {'th': lambda: (detach(1, n) for n in range(TD)), 'tn': lambda: (detach(2, n) for n in range(TD)), 'tw': lambda: (detach(3, n) for n in range(TD))}
    parts = []
    for name, gen in v3.SCENES:
        if name in new:
            p = f'{OUT}/s5/{name}.mp4'; n = fx.scene(p, new[name]()); print(name, n, flush=True)
        elif name == 'fhnw': p = f'{OUT}/s4/fhnw.mp4'                       # Schlussbild 4 s (120 Bilder)
        else: p = f'{OUT}/s3/{name}.mp4'
        assert os.path.exists(p), p; parts.append(p)
    fx.concat(parts, f'{OUT}/FHNW_Film3.mp4'); print('fertig')
