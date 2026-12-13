# Gemeinsame Bausteine: Clips, Helligkeits-Rampen (Belichtungs-Ausgleich der Buchstaben nur im exakten Bild), Kodierung
import numpy as np, cv2, subprocess
D = '/home/claude/fhnw'
import os
NEW = bool(os.environ.get('FHNW_NEW'))                         # F→H und H→N neu gerechnet (neues H, Helligkeit gleitet schon im Clip)
NAMES = (['new_FH', 'new_HN'] if NEW else ['7df18996', 'e91484c7']) + ['e4d2e0eb', '6c2cacf9']        # F→H, H→N, N→W, W→F
V = [np.load(f'{D}/{n}.npy', mmap_mode='r') for n in NAMES]
W_, H_, FPS, NF = 1920, 1080, 30, 150
BG = (4, 5, 7)
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(float(np.clip(x, 0, 1)))
smoother = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(float(np.clip(x, 0, 1)))

def fit_lut(pairs):
    """Tonwert-Kurve a → b aus fast deckungsgleichen Bildpaaren: Verteilungen angleichen (alle Kanäle zusammen), monoton und glatt.
    Der Hintergrund bleibt, wie er ist (der Ausgleich wirkt nur aufs Fraktal)."""
    ha = np.zeros(256); hb = np.zeros(256)
    for a, b in pairs:
        ha += np.bincount(np.ascontiguousarray(a).reshape(-1), minlength=256); hb += np.bincount(np.ascontiguousarray(b).reshape(-1), minlength=256)
    ca = np.cumsum(ha) / ha.sum(); cb = np.cumsum(hb) / hb.sum()
    # Mitte jeder Stufe in der Verteilung von a → Wert gleicher Rangstelle in b (linear zwischen den Stufen)
    mid = ca - 0.5 * ha / ha.sum()
    lut = np.interp(mid, cb - 0.5 * hb / hb.sum(), np.arange(256))
    last = int(np.nonzero(ha >= 200)[0].max())
    lut[last + 1:] = np.interp(np.arange(last + 1, 256), [last, 255], [lut[last], 255.0])
    lut = np.maximum.accumulate(lut)
    k = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2); k /= k.sum()
    lut = np.convolve(np.pad(lut, 6, mode='edge'), k, mode='valid')
    w = np.clip((np.arange(256) - 8) / 8.0, 0, 1)                # unter Stufe 8 unverändert, bis 16 eingeblendet
    lut = np.arange(256) + w * (lut - np.arange(256))
    return np.clip(lut, 0, 255), last

LUT_N, _ln = fit_lut([(V[2][1], V[2][0])] if NEW else [(V[1][148], V[1][149]), (V[2][1], V[2][0])])
LUT_W, _lw = fit_lut([(V[2][148], V[2][149]), (V[3][1], V[3][0])])
ID = np.arange(256, dtype=np.float64)
RN, RW = 24, 48                                                 # Länge der Rampen in Bildern

def boost(k, i):
    """(Kurve, Stärke) für Bild i von Clip k: die Bilder neben dem exakten Buchstaben gleiten in dessen Helligkeit"""
    out = []
    if k == 1 and i <= 148 and not NEW: out.append((LUT_N, smooth((i - (148 - RN)) / RN)))          # Ankunft bei N
    if k == 2 and i >= 1: out.append((LUT_N, 1 - smooth((i - 1) / RN)))                 # Abgang von N
    if k == 2 and i <= 148: out.append((LUT_W, smooth((i - (148 - RW)) / RW)))          # Ankunft bei W
    if k == 3 and i >= 1: out.append((LUT_W, 1 - smooth((i - 1) / RW)))                 # Abgang von W
    return [(l, a) for l, a in out if a > 1e-4]

def get(k, i):
    f = np.ascontiguousarray(V[k][i])
    for lut, a in boost(k, i):
        f = cv2.LUT(f, np.clip(np.rint(ID + a * (lut - ID)), 0, 255).astype(np.uint8))
    return f

def mix(a, b, t):
    return cv2.addWeighted(a, 1 - t, b, t, 0)

class Encoder:
    """rohe RGB-Bilder → H.264 wie die Vorlage (bt709, voller Wertebereich), 30 Bilder/s"""
    def __init__(self, path, crf=15):
        self.path = path; tmp = path.replace('.mp4', '.part.mp4'); self.tmp = tmp
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-',
                                   '-vf', 'scale=out_color_matrix=bt709:out_range=pc,format=yuvj420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', str(crf),
                                   '-bf', '0', '-g', '30', '-color_range', 'pc', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        self.n = 0
    def add(self, f):
        self.p.stdin.write(np.ascontiguousarray(f).tobytes()); self.n += 1
    def close(self):
        import os
        self.p.stdin.close(); rc = self.p.wait()
        assert rc == 0, rc
        os.replace(self.tmp, self.path)
        return self.n

def extent(f, thr=30, q=0.0075):
    """robuste Ausdehnung der Tinte (98.5 % der Helligkeits-Masse): x0, x1, y0, y1"""
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
    m = cv2.GaussianBlur(g, (0, 0), 1.0) > thr
    w = np.clip(g - 16, 0, None) * m
    def lim(p):
        c = np.cumsum(p) / p.sum(); return int(np.searchsorted(c, q)), int(np.searchsorted(c, 1 - q)) + 1
    y0, y1 = lim(w.sum(axis=1)); x0, x1 = lim(w.sum(axis=0))
    return x0, x1, y0, y1

def scene(path, frames):
    """eine Szene als eigene Datei kodieren (gleiche Einstellungen für alle), gibt die Bildzahl zurück"""
    enc = Encoder(path)
    for f in frames: enc.add(f)
    return enc.close()

def concat(parts, out):
    import os
    lst = out.replace('.mp4', '.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    tmp = out.replace('.mp4', '.part.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
