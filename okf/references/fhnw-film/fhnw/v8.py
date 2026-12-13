# Video 3, sechste Fassung der Ablösungen (wie die fünfte, aber der neue Buchstabe springt gleich zu Beginn ein Stück nach rechts):
# fünfte Fassung: deckungsgleicher Beginn; der neue Buchstabe hebt sich ab (wird etwas grösser, federt leicht nach),
# morpht aus dem alten heraus an seinen Platz und kommt dabei auf die Grösse der anderen zurück. Solange er über dem alten liegt, ist er «vorn»:
# er leuchtet leicht auf, der alte wird hinter ihm etwas abgedunkelt.
import sys, os, json, math; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, v2, v3, v5
S, W, H, YC, TD = v2.S, fx.W_, fx.H_, v2.YC, v2.TD
sm = fx.smooth
JUMP = 0.30                                                  # Anteil des Wegs, den der neue Buchstabe sofort springt
POP, ZETA, FREQ = 0.13, 0.42, 1.5                             # Abheben: +13 % Grösse; Dämpfung und Frequenz (Hz) des Nachfederns
def spring(tau):                                              # Antwort einer gedämpften Feder auf einen Sprung: 0 → 1 mit kleinem Überschwingen
    w = 2 * math.pi * FREQ; wd = w * math.sqrt(1 - ZETA ** 2)
    return 1 - math.exp(-ZETA * w * tau) * (math.cos(wd * tau) + ZETA / math.sqrt(1 - ZETA ** 2) * math.sin(wd * tau))
def gains(u):
    tau = u * (TD - 1) / fx.FPS
    c_new = 1 + POP * spring(tau) * (1 - fx.smoother((u - 0.28) / 0.72))     # hebt sich ab, federt, kehrt bis zum Schluss auf Grösse 1 zurück
    lift = sm(tau / 0.35) * (1 - sm((u - 0.45) / 0.4))                       # «vorn sein»: Aufleuchten und Abdunkeln dahinter
    jump = 1 - (1 + tau / 0.085) * math.exp(-tau / 0.085)                     # schneller Sprung ohne Zurückfedern (das Federn steckt in der Grösse)
    e_c = JUMP * jump + (1 - JUMP) * fx.smoother(u)                   # Weg nach rechts: ein Sprung gleich am Anfang (mit dem Abheben), der Rest weich
    return c_new, lift, e_c
def detach(j, n):
    u = n / (TD - 1); e = fx.smoother(u); c_new, lift, e_c = gains(u)
    rest, A, B = v2.blank(), v2.blank(), v2.blank()
    if j == 1:
        s = S ** e; X = lambda p: W / 2 + (p - W / 2) * s / S + (1 - e) * v3.D0[0]; Y = YC + (1 - e) * v3.D0[1]
    else:
        s = S; X = lambda p: p; Y = YC
        for i in range(j - 1): v2.standing(rest, i, v2.P(i, j) + e * (v2.P(i, j + 1) - v2.P(i, j)))
    xa = X(v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)))
    v3.put(A, v2.REST[j - 1], s, v2.CEN[j - 1], (xa, Y))
    a = (v2.CEN[j - 1][0] + e * (v2.CEN[j][0] - v2.CEN[j - 1][0]), v2.CEN[j - 1][1] + e * (v2.CEN[j][1] - v2.CEN[j - 1][1]))
    xl = v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)) + e_c * (v2.P(j, j + 1) - v2.P(j - 1, j + 1))      # Platz des alten (rückt mit der Gruppe) + eigener Weg
    v3.put(B, fx.get(j - 1, n), s * c_new, a, (X(xl), Y))
    base = np.maximum(rest, A)
    if lift > 0.003:
        g = cv2.cvtColor(B, cv2.COLOR_RGB2GRAY); q = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
        m = np.clip((cv2.GaussianBlur(q, (0, 0), 2.2) - 8.0) / 34.0, 0, 1)            # wo der neue Buchstabe liegt (weich)
        shade = cv2.resize(1 - 0.5 * lift * m, (W, H), interpolation=cv2.INTER_LINEAR)
        bg = np.array(fx.BG, np.float32)
        base = np.clip(np.rint(bg + (base.astype(np.float32) - bg) * shade[..., None]), 0, 255).astype(np.uint8)   # der alte tritt dahinter zurück
        B2 = np.maximum(cv2.convertScaleAbs(B, alpha=1 + 0.28 * lift, beta=0), v5.BGA)
        c = v5.screen(np.maximum(base, B2), v5.bloom(B, 0.30 * lift))
    else:
        c = np.maximum(base, B)
    return c
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    print('Weg nach rechts (Anteil):', ' '.join('%.2f@%.1fs' % (gains(n / (TD - 1))[2], n / 30) for n in (0, 3, 6, 9, 12, 15, 20, 30, 45, 75, 110, 149)))
    print('Naht: Bild 0 gegen Schleife', int(np.abs(detach(1, 0).astype(int) - v3.F0.astype(int)).max()), '| H Bild 149 gegen v3', int(np.abs(detach(1, 149).astype(int) - v3.detach_h(149).astype(int)).max()),
          '| N Bild 0 gegen Ruhe', int(np.abs(detach(2, 0).astype(int) - v2.frame(v2.T0 + TD + v2.TR - 1).astype(int)).max()), '| N Bild 149 gegen v2', int(np.abs(detach(2, 149).astype(int) - v2.frame(v2.T0 + 2 * TD + v2.TR - 1).astype(int)).max()),
          '| W Bild 149 gegen v2', int(np.abs(detach(3, 149).astype(int) - v2.frame(v2.T0 + 3 * TD + 2 * v2.TR - 1).astype(int)).max()))
    for j in (1, 2):
        ns = (0, 6, 12, 22, 38, 58, 82, 112, 149)
        tiles = [cv2.resize(detach(j, n), (640, 360), interpolation=cv2.INTER_AREA) for n in ns]
        for t, n in zip(tiles, ns): cv2.putText(t, f'{n / 30:.1f} s', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 210, 255), 1, cv2.LINE_AA)
        cv2.imwrite(f'/home/claude/fhnw/t8_{j}.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in (0, 3, 6)], axis=0), cv2.COLOR_RGB2BGR))
if __name__ == '__main__' and not sys.argv[1:]:
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s8', exist_ok=True)
    new = {'th': lambda: (detach(1, n) for n in range(TD)), 'tn': lambda: (detach(2, n) for n in range(TD)), 'tw': lambda: (detach(3, n) for n in range(TD))}
    parts = []
    for name, gen in v3.SCENES:
        if name in new:
            p = f'{OUT}/s8/{name}.mp4'; n = fx.scene(p, new[name]()); print(name, n, flush=True)
        elif name == 'fhnw': p = f'{OUT}/s4/fhnw.mp4'
        else: p = f'{OUT}/s3/{name}.mp4'
        assert os.path.exists(p), p; parts.append(p)
    fx.concat(parts, f'{OUT}/FHNW_Film7.mp4'); print('fertig')
