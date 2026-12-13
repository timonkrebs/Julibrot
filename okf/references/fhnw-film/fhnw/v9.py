# Video 3, siebte Fassung der Ablösungen: wie die sechste (v8), dazu bekommt der Morph beim Abheben einen Schub.
# Die Clips laufen von sich aus langsam an (die ersten Bilder ändern sich kaum). Jetzt durchläuft der neue Buchstabe den Anfang seines Morphs
# in den ersten Zehntelsekunden schneller (zusammen mit dem Abheben und dem Sprung nach rechts) und läuft danach etwas gemächlicher zu Ende.
# Dazu braucht es Bilder zwischen den gerechneten: Sie entstehen aus den zwei Nachbarbildern per Bewegungsschätzung (kein Überblenden).
import sys, os, math; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, v2, v3, v5, v8
S, W, H, YC, TD = v2.S, fx.W_, fx.H_, v2.YC, v2.TD
# Zweite Fassung des Schubs: Der Verlauf wird nicht in Clip-Bildern, sondern in sichtbarer Veränderung geführt. Die Clips ändern sich in den ersten
# zehn Bildern kaum; ein Schub in Bildern gezählt blieb deshalb in den ersten 0.15 s fast unsichtbar. Jetzt: 14 % der ganzen Verwandlung als Schub gleich
# beim Abheben, danach gleichmässiges Tempo, über die letzten 1.5 s weich auslaufend.
MB, MTAU, U1 = 0.14, 0.13, 0.7                               # Anteil der Verwandlung, der als Schub kommt; Zeitkonstante (s); ab hier läuft der Morph aus
_arc = {}
def arc(k):                                                  # sichtbare Veränderung des Clips k, aufsummiert und auf 0 … 1 gebracht (je Clip-Bild)
    if k not in _arc:
        g = [cv2.resize(fx.get(k, i), (480, 270), interpolation=cv2.INTER_AREA) for i in range(fx.NF)]
        d = np.array([float(cv2.absdiff(g[i], g[i + 1]).mean()) for i in range(fx.NF - 1)]); d += 0.002 * d.mean()
        _arc[k] = np.concatenate([[0.0], np.cumsum(d)]) / d.sum()
    return _arc[k]
def progress(u):                                             # Anteil der Verwandlung zur Zeit u
    tau = u * (TD - 1) / fx.FPS; v = 1 / (0.5 + 0.5 * U1); x = min(1.0, max(0.0, (u - U1) / (1 - U1)))
    h = v * u if u < U1 else v * U1 + v * (1 - U1) * (x - x ** 3 + x ** 4 / 2)
    return min(1.0, MB * (1 - (1 + tau / MTAU) * math.exp(-tau / MTAU)) + (1 - MB) * h)
def warp(u, k=0):                                            # Stelle im Clip k (0 … 149) zur Zeit u (0 … 1)
    return float(np.interp(progress(u), arc(k), np.arange(fx.NF))) if u < 1 else float(fx.NF - 1)
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
_XY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def between(a, b, t):                                        # Bild zwischen a (t = 0) und b (t = 1): beide entlang der geschätzten Bewegung verschoben (Lanczos: hält die feinen Fäden scharf), dann gemischt
    ga, gb = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.cvtColor(b, cv2.COLOR_RGB2GRAY)
    fab = _dis.calc(ga, gb, None); fba = _dis.calc(gb, ga, None); X, Y = _XY
    wa = cv2.remap(a, X + t * fba[..., 0], Y + t * fba[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, X + (1 - t) * fab[..., 0], Y + (1 - t) * fab[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa, 1 - t, wb, t, 0)
def clip_at(k, p):                                           # Clip k an der (gebrochenen) Stelle p
    i = int(math.floor(p)); f = p - i
    if f < 0.02 or i >= fx.NF - 1: return fx.get(k, min(i, fx.NF - 1))
    if f > 0.98: return fx.get(k, i + 1)
    return between(fx.get(k, i), fx.get(k, i + 1), f)
def detach(j, n):
    u = n / (TD - 1); e = fx.smoother(u); c_new, lift, e_c = v8.gains(u); p = warp(u, j - 1); em = fx.smoother(p / (TD - 1))
    rest, A, B = v2.blank(), v2.blank(), v2.blank()
    if j == 1:
        s = S ** e; X = lambda q: W / 2 + (q - W / 2) * s / S + (1 - e) * v3.D0[0]; Y = YC + (1 - e) * v3.D0[1]
    else:
        s = S; X = lambda q: q; Y = YC
        for i in range(j - 1): v2.standing(rest, i, v2.P(i, j) + e * (v2.P(i, j + 1) - v2.P(i, j)))
    xa = X(v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)))
    v3.put(A, v2.REST[j - 1], s, v2.CEN[j - 1], (xa, Y))
    a = (v2.CEN[j - 1][0] + em * (v2.CEN[j][0] - v2.CEN[j - 1][0]), v2.CEN[j - 1][1] + em * (v2.CEN[j][1] - v2.CEN[j - 1][1]))     # Mitte der Form: folgt dem Stand des Morphs
    xl = v2.P(j - 1, j) + e * (v2.P(j - 1, j + 1) - v2.P(j - 1, j)) + e_c * (v2.P(j, j + 1) - v2.P(j - 1, j + 1))
    v3.put(B, clip_at(j - 1, p), s * c_new, a, (X(xl), Y))
    base = np.maximum(rest, A)
    if lift > 0.003:
        g = cv2.cvtColor(B, cv2.COLOR_RGB2GRAY); q = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
        m = np.clip((cv2.GaussianBlur(q, (0, 0), 2.2) - 8.0) / 34.0, 0, 1)
        shade = cv2.resize(1 - 0.5 * lift * m, (W, H), interpolation=cv2.INTER_LINEAR)
        bg = np.array(fx.BG, np.float32)
        base = np.clip(np.rint(bg + (base.astype(np.float32) - bg) * shade[..., None]), 0, 255).astype(np.uint8)
        B2 = np.maximum(cv2.convertScaleAbs(B, alpha=1 + 0.28 * lift, beta=0), v5.BGA)
        c = v5.screen(np.maximum(base, B2), v5.bloom(B, 0.30 * lift))
    else:
        c = np.maximum(base, B)
    return c
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    for k in (1, 2): print('Clip %d, Stelle im Clip:' % k, ' '.join('%.1f@%.2fs' % (warp(n / (TD - 1), k), n / 30) for n in (1, 2, 3, 4, 6, 9, 12, 20, 30, 75, 120, 140, 148, 149)))
    ps = [warp(n / (TD - 1)) for n in range(TD)]; dp = np.diff(ps)
    print('Clip 0, Stelle im Clip:', ' '.join('%.1f@%.2fs' % (ps[n], n / 30) for n in (1, 2, 3, 4, 6, 9, 12, 20, 30, 75, 120, 140, 148, 149)))
    print('Tempo des Morphs (Clip-Bilder je Bild): grösstes %.2f bei %.2f s, am Schluss %.2f, kleinstes %.2f | rückwärts nie: %s' % (dp.max(), (int(dp.argmax()) + 1) / 30, dp[-1], dp.min(), bool((dp >= 0).all())))
    print('Naht: Bild 0 gegen Schleife', int(np.abs(detach(1, 0).astype(int) - v3.F0.astype(int)).max()), '| H Bild 149 gegen v3', int(np.abs(detach(1, 149).astype(int) - v3.detach_h(149).astype(int)).max()),
          '| N Bild 0 gegen Ruhe', int(np.abs(detach(2, 0).astype(int) - v2.frame(v2.T0 + TD + v2.TR - 1).astype(int)).max()), '| N Bild 149 gegen v2', int(np.abs(detach(2, 149).astype(int) - v2.frame(v2.T0 + 2 * TD + v2.TR - 1).astype(int)).max()),
          '| W Bild 149 gegen v2', int(np.abs(detach(3, 149).astype(int) - v2.frame(v2.T0 + 3 * TD + 2 * v2.TR - 1).astype(int)).max()))
    # Zwischenbilder gegen gerechnete prüfen: Bild n aus n−1 und n+1 geschätzt (doppelter Abstand – im Film ist der Abstand halb so gross)
    for k, n in ((0, 8), (0, 30), (1, 30), (2, 30), (2, 100)):
        m = fx.get(k, n); est = between(fx.get(k, n - 1), fx.get(k, n + 1), 0.5); bl = cv2.addWeighted(fx.get(k, n - 1), 0.5, fx.get(k, n + 1), 0.5, 0)
        print('Clip %d Bild %d: Fehler Zwischenbild %.2f, blosses Überblenden %.2f (mittlere Abweichung, 0 … 255)' % (k, n, cv2.absdiff(est, m).mean(), cv2.absdiff(bl, m).mean()))
    for j in (1, 2, 3):
        ns = (0, 2, 4, 6, 9, 12, 30, 60, 149)
        tiles = []
        for n in ns:
            new = cv2.resize(detach(j, n), (640, 360), interpolation=cv2.INTER_AREA); old = cv2.resize(v8.detach(j, n), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(new, f'{n / 30:.1f} s neu', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 210, 255), 1, cv2.LINE_AA); cv2.putText(old, f'{n / 30:.1f} s Film 7', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 190, 150), 1, cv2.LINE_AA)
            tiles.append(np.concatenate([old, new], axis=0))
        cv2.imwrite(f'/home/claude/fhnw/t9_{j}.png', cv2.cvtColor(np.concatenate(tiles[1:7], axis=1), cv2.COLOR_RGB2BGR))
    # ein Zwischenbild in voller Grösse zum Ansehen (Ausschnitt), daneben die zwei Nachbarn
    a, b = fx.get(0, 20), fx.get(0, 21); m = between(a, b, 0.5); y0, x0 = 300, 700
    cv2.imwrite('/home/claude/fhnw/t9_zw.png', cv2.cvtColor(np.concatenate([q[y0:y0 + 480, x0:x0 + 560] for q in (a, m, b)], axis=1), cv2.COLOR_RGB2BGR))
if __name__ == '__main__' and not sys.argv[1:]:
    OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s9', exist_ok=True)
    new = {'th': lambda: (detach(1, n) for n in range(TD)), 'tn': lambda: (detach(2, n) for n in range(TD)), 'tw': lambda: (detach(3, n) for n in range(TD))}
    parts = []
    for name, gen in v3.SCENES:
        if name in new:
            p = f'{OUT}/s9/{name}.mp4'; n = fx.scene(p, new[name]()); print(name, n, flush=True)
        elif name == 'fhnw': p = f'{OUT}/s4/fhnw.mp4'
        else: p = f'{OUT}/s3/{name}.mp4'
        assert os.path.exists(p), p; parts.append(p)
    fx.concat(parts, f'{OUT}/FHNW_Film8.mp4'); print('fertig')
