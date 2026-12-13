import sys; sys.path.insert(0, '/home/claude/fhnw')
import subprocess, numpy as np, cv2, fx
def stream(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = 1080 * 1920 * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
g = lambda f: cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32)
psnr = lambda a, b: 10 * np.log10(255 ** 2 / max(np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2), 1e-9))
ref = {75: (0, 75), 240: (1, 75), 420: (2, 90), 600: (3, 105)} if 'Schleife' in sys.argv[1] else {}
d = []; lum = []; prev = None; first = None; keep = {}
for i, f in enumerate(stream(sys.argv[1])):
    gg = g(f)
    if prev is not None: d.append(float(np.abs(gg - prev).mean()))
    else: first = gg
    lum.append(float(gg[gg > 30].mean()))
    if i in ref: print('Güte gegen die Vorlage, Bild %d: %.1f dB' % (i, psnr(f, fx.get(*ref[i]))))
    if len(sys.argv) > 2 and str(i) in sys.argv[2].split(','): cv2.imwrite(f'/home/claude/fhnw/chk_{i:03d}.png', cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
    prev = gg
d = np.array(d); n = len(d) + 1
print('Bilder', n, '| grösste Bild-zu-Bild-Differenz %.2f bei Bild %d | Schleifen-Naht (letztes → erstes Bild) %.2f' % (d.max(), d.argmax(), np.abs(prev - first).mean()))
print('Differenzen je 15 Bilder (Mittel):', ' '.join(f'{d[a:a + 15].mean():.2f}' for a in range(0, n - 1, 15)))
print('grösste Sprünge:', [(int(i), round(float(d[i]), 2)) for i in np.argsort(-d)[:6]])
print('Helligkeit der Tinte je 15 Bilder:', ' '.join(f'{np.mean(lum[a:a + 15]):.0f}' for a in range(0, n, 15)))
