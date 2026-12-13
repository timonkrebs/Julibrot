# Vorschau des Vorspanns: jedes STEP-te Bild klein über den Export der Seite, als Übersichtsblätter
import sys, json, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/intro'); from lab import *; import chor
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 8; SIZE = (480, 270)
idx = list(range(0, chor.N, STEP))
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE); tiles = []; t0 = time.time()
    for a in range(0, len(idx), 2):
        n0 = idx[a]; n1 = idx[a + 1] if a + 1 < len(idx) else n0
        look, K0, _ = chor.spec(n0); K1 = chor.spec(n1)[1]
        ims = shot(pg, look, K0, K1, size=SIZE, samples=2)
        for n, im in zip((n0, n1), ims):
            cv2.putText(im, f'{n} {n / 30:.1f}s', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 210, 255), 1, cv2.LINE_AA); tiles.append(im)
    print('%.0f s' % (time.time() - t0), errs); br.close()
tiles = tiles[:len(idx)]
for part in range(0, len(tiles), 30):
    tl = tiles[part:part + 30]
    while len(tl) % 5: tl.append(np.zeros_like(tiles[0]))
    cv2.imwrite(f'/home/claude/intro/lab/prev_{part // 30}.png', np.concatenate([np.concatenate(tl[r:r + 5], axis=1) for r in range(0, len(tl), 5)], axis=0))
