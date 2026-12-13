# Choreografie des Vorspanns: Mandelbrot-Menge → Scheiben stapeln → ganzer Körper «Mandelbrot Im» → Morph zum F
# Bild n (30 Bilder/s): Aussehen (Regler ausserhalb der Video-Eckpunkte), Eckpunkt (wie snapKey der Seite), Durchgänge
import math, sys
sys.path.insert(0, '/home/claude/fhnw'); import axes
FPS = 30; TA, TB = 12.0, 5.0; NA, NB = int(TA * FPS), int(TB * FPS); N = NA + NB        # 360 + 150 = 510
KF = axes.KEY['F']                                    # Eckpunkt des Buchstabens F (aus der Seite)
S0 = {k: KF['s'][k] for k in KF['s']}; S0.update(morph=0, sweep=0, phase=0, offset=0)
REG = dict(cx=-0.2, cy=0.0, bx=3.1, by=2.4)           # Boden: so breit, dass er zu Beginn das ganze Bild füllt
ZTOP = 2.4; H0 = 0.06; PLANE_A = 0.5                 # erste Scheibe 0.06 dick: dünner zeigt die Fläche ein Punktmuster
YAW0, YAWF = -90.0, 175.0 - 720.0                     # eine ganze Runde und gut ein Viertel, rückwärts: erst die schönen Seiten des Stapels
PITCH_TOP = math.degrees(KF['pitch'])
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, x)))
lerp = lambda a, b, t: a + (b - a) * t
def pchip(pts):
    """glatte Kurve durch Stützpunkte (t, v) ohne Überschwingen (Fritsch–Carlson), an den Enden waagrecht"""
    T = [q[0] for q in pts]; V = [q[1] for q in pts]; n = len(T)
    d = [(V[i + 1] - V[i]) / (T[i + 1] - T[i]) for i in range(n - 1)]; m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * (T[i + 1] - T[i]) + (T[i] - T[i - 1]); w2 = (T[i + 1] - T[i]) + 2 * (T[i] - T[i - 1])
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(t):
        if t <= T[0]: return V[0]
        if t >= T[-1]: return V[-1]
        i = max(j for j in range(n - 1) if T[j] <= t); h = T[i + 1] - T[i]; x = (t - T[i]) / h
        return (2 * x ** 3 - 3 * x ** 2 + 1) * V[i] + (x ** 3 - 2 * x ** 2 + x) * h * m[i] + (-2 * x ** 3 + 3 * x ** 2) * V[i + 1] + (x ** 3 - x ** 2) * h * m[i + 1]
    return f
PITCH = pchip([(0, PITCH_TOP), (0.5, PITCH_TOP), (4.0, 31), (7.0, 28), (10.0, 16), (TA, 16)])
LSCALE = pchip([(0, math.log(0.95)), (0.5, math.log(0.95)), (3.5, math.log(0.66)), (5.0, math.log(0.56)), (7.0, math.log(0.50)), (9.3, math.log(0.43)), (TA, math.log(0.43))])
TGX = pchip([(0, -0.6), (0.5, -0.6), (4.0, -0.15), (7.0, -0.1), (10.0, 0.1), (TA, 0.1)])
TGZ = pchip([(0, 0), (0.5, 0), (3.5, 0.35), (5.0, 0.6), (7.0, 0.55), (9.3, -0.22), (TA, -0.22)])
# Orbit: Drehgeschwindigkeit läuft weich an (0.4 … 3 s), bleibt gleich, läuft über den Morph zum F weich aus
def _speed(t): return sm((t - 0.4) / 2.6) * (1 - sm((t - TA) / TB))
_DT = 1 / 600; _cum = [0.0]
for _i in range(int(round((TA + TB) / _DT))): _cum.append(_cum[-1] + 0.5 * (_speed(_i * _DT) + _speed((_i + 1) * _DT)) * _DT)
OMEGA = (YAWF - YAW0) / _cum[-1]                      # Grad je Sekunde im gleichmässigen Teil
def yaw(t):
    x = min(max(t / _DT, 0), len(_cum) - 1); i = min(int(x), len(_cum) - 2)
    return YAW0 + OMEGA * lerp(_cum[i], _cum[i + 1], x - i)
BULGE = 0.0
NOPLANE = {'plane': False, 'planeH': 0, 'planeA': 0.0, 'planeAx': 'z', 'planeCut': False, 'dust': 1.5}
def pose_a(t):
    top = H0 + (ZTOP - H0) * sm((t - 1.5) / 6.0); bot = -ZTOP * sm((t - 7.3) / 2.7)
    s = dict(S0, **REG, cz=(top + bot) / 2, bz=(top - bot) / 2)
    return {'s': s, 'yaw': math.radians(yaw(t)), 'pitch': math.radians(PITCH(t)), 'dist': 5, 'scale': math.exp(LSCALE(t)), 'tgt': [TGX(t), 0.0, TGZ(t)], 'ev': 0}
def spec(n):
    """→ (look, key, samples)"""
    t = n / FPS
    if n < NA:
        pa = PLANE_A * (1 - sm((t - 7.0) / 1.5))
        K = pose_a(t)
        return dict(NOPLANE, plane=pa > 0.004, planeA=round(pa, 4)), K, (4 if K['s']['cz'] + K['s']['bz'] < 0.6 else 2)   # dünner Stapel: mehr Durchgänge (kostet wenig)
    i = n - NA; p = 0.5 - 0.5 * math.cos(math.pi * i / (NB - 1)); A = pose_a(TA)
    s = {k: (lerp(A['s'][k], KF['s'][k], p) if isinstance(KF['s'][k], (int, float)) and not isinstance(KF['s'][k], bool) else KF['s'][k]) for k in KF['s']}
    s['iters'] = round(s['iters'])
    for k in ('bx', 'by', 'bz'): s[k] += BULGE * math.sin(math.pi * p) ** 2      # unterwegs mehr Raum: sonst schneidet die Box den Körper flach an
    K = {'s': s, 'yaw': math.radians(yaw(t)), 'pitch': lerp(A['pitch'], KF['pitch'], p), 'dist': 5, 'scale': A['scale'] * (KF['scale'] / A['scale']) ** p,
         'tgt': [lerp(a_, b_, p) for a_, b_ in zip(A['tgt'], KF['tgt'])], 'ev': 0}
    if i == NB - 1: K = dict(KF)                       # letztes Bild: genau der Buchstabe
    return dict(NOPLANE), K, (4 if i >= 100 else 2)
if __name__ == '__main__':
    print('Bilder', N, '| Orbit %.1f°/s' % OMEGA, '| Gier am Ende von A %.1f°, am Schluss %.1f° (F: %.1f°)' % (yaw(TA), yaw(TA + TB), math.degrees(KF['yaw'])))
    for n in (0, 30, 60, 90, 120, 150, 180, 210, 225, 240, 270, 300, 330, 359, 360, 400, 440, N - 2, N - 1):
        l, K, smp = spec(n); s = K['s']
        print(n, 'yaw %.1f pitch %.1f scale %.3f tgt %s | z %.2f…%.2f morph %.1f | Ebene %s %.2f | s%d' % (math.degrees(K['yaw']), math.degrees(K['pitch']), K['scale'], [round(v, 2) for v in K['tgt']],
              s['cz'] - s['bz'], s['cz'] + s['bz'], s['morph'], l['plane'], l['planeA'], smp))
