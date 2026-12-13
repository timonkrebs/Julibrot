# Video 2: F steht, dann lösen sich H, N und W nacheinander nach rechts ab – am Schluss steht FHNW
import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx
REST = [fx.get(0, 0) if fx.NEW else fx.get(3, 149), fx.get(1, 0), fx.get(2, 0), fx.get(3, 0)]        # F, H, N, W in Ruhe
EXT = [fx.extent(f) for f in REST]
CEN = [((e[0] + e[1]) / 2, (e[2] + e[3]) / 2) for e in EXT]
WID = [e[1] - e[0] for e in EXT]; HGT = [e[3] - e[2] for e in EXT]
CAP = float(np.mean(HGT)); GAP = 0.15 * CAP
S = min(0.86 * fx.W_ / (sum(WID) + 3 * GAP), 1.0)
left = (fx.W_ - S * (sum(WID) + 3 * GAP)) / 2
XF = [left + S * (sum(WID[:i]) + i * GAP + WID[i] / 2) for i in range(4)]   # Endlage der Buchstaben-Mitten
def shift(k):                                                              # k Buchstaben sichtbar: Gruppe in die Bildmitte
    return fx.W_ / 2 - (XF[0] - S * WID[0] / 2 + XF[k - 1] + S * WID[k - 1] / 2) / 2
P = lambda i, k: XF[i] + shift(k)
YC = fx.H_ / 2
_small = {}
def small(key, frame):
    if key is None: return cv2.resize(frame, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    if key not in _small: _small[key] = cv2.resize(frame, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    return _small[key]
def place(canvas, sm, anchor, pos):
    """verkleinertes Bild so legen, dass sein Ankerpunkt (Quell-Pixel) auf pos landet; «heller gewinnt»"""
    M = np.float32([[1, 0, pos[0] - S * anchor[0]], [0, 1, pos[1] - S * anchor[1]]])
    t = cv2.warpAffine(sm, M, (fx.W_, fx.H_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fx.BG)
    np.maximum(canvas, t, out=canvas)
def blank():
    c = np.empty((fx.H_, fx.W_, 3), np.uint8); c[:] = fx.BG; return c
T0, TD, TR, TE = 45, 150, 15, 90
def standing(c, i, pos, fade=None):
    """ruhender Buchstabe i; nach seiner Ankunft gleitet er sanft vom letzten Bild seines Clips aufs erste des nächsten"""
    if i >= 1 and fade is not None: sm = small(None, fx.mix(fx.get(i - 1, 149), REST[i], fade))
    else: sm = small('FHNW'[i], REST[i])
    place(c, sm, CEN[i], (pos, YC))
def frame(n):
    c = blank()
    if n < T0:
        standing(c, 0, P(0, 1)); return c
    n -= T0
    for j in (1, 2, 3):                                   # Ablösung des Buchstabens j aus j−1
        if n < TD:
            e = fx.smoother(n / (TD - 1))
            for i in range(j):                            # stehende Buchstaben rücken mit der Gruppe zur Mitte
                standing(c, i, P(i, j) + e * (P(i, j + 1) - P(i, j)))
            a = (CEN[j - 1][0] + e * (CEN[j][0] - CEN[j - 1][0]), CEN[j - 1][1] + e * (CEN[j][1] - CEN[j - 1][1]))
            place(c, small(None, fx.get(j - 1, n)), a, (P(j - 1, j) + e * (P(j, j + 1) - P(j - 1, j)), YC))
            return c
        n -= TD
        hold = TR if j < 3 else TE
        if n < hold:
            for i in range(j + 1):
                standing(c, i, P(i, j + 1), fade=(n + 1) / (TR + 1) if (i == j and j < 3) else None)
            return c
        n -= hold
    raise IndexError
TOTAL = T0 + 3 * TD + 2 * TR + TE
if __name__ == '__main__':
    print('Ausdehnung F H N W:', EXT, '| Breiten', WID, 'Höhen', HGT, '| Massstab %.3f' % S, '| Endlagen', [round(x) for x in XF], '| Bilder', TOTAL, '= %.1f s' % (TOTAL / fx.FPS))
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        from PIL import Image
        idx = [0, T0 + 45, T0 + 75, T0 + 110, T0 + TD + 5, T0 + TD + TR + 75, T0 + 2 * TD + 2 * TR + 60, T0 + 2 * TD + 2 * TR + 110, TOTAL - 1]
        tiles = []
        for n in idx:
            f = frame(n); Image.fromarray(f).save(f'/home/claude/fhnw/t2_{n:03d}.png'); tiles.append(cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA))
        sheet = np.concatenate([np.concatenate(tiles[r * 3:r * 3 + 3], axis=1) for r in range(3)], axis=0)
        Image.fromarray(sheet).save('/home/claude/fhnw/t2_sheet.png'); print('Probebilder', idx)
    else:
        import os
        OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s2', exist_ok=True)
        cuts = [('1_F', 0, T0), ('2_H', T0, T0 + TD), ('3_FH', T0 + TD, T0 + TD + TR), ('4_N', T0 + TD + TR, T0 + 2 * TD + TR), ('5_FHN', T0 + 2 * TD + TR, T0 + 2 * TD + 2 * TR),
                ('6_W', T0 + 2 * TD + 2 * TR, T0 + 3 * TD + 2 * TR), ('7_FHNW', T0 + 3 * TD + 2 * TR, TOTAL)]
        parts = []
        for name, a_, b_ in cuts:
            p_ = f'{OUT}/s2/{name}.mp4'; parts.append(p_)
            print(name, fx.scene(p_, (frame(n) for n in range(a_, b_))), flush=True)
        fx.concat(parts, f'{OUT}/FHNW_Aufbau.mp4'); print('fertig')
