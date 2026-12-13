import sys, json, numpy as np, cv2, time, math
sys.path.insert(0, '/home/claude/intro'); from lab import *; import chor
jobs = [(130, 0), (140, 0), (280, 0), (300, 0), (400, 0), (410, 0), (400, 1.2), (410, 1.2), (425, 0), (425, 1.2), (385, 0), (385, 1.2)]
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE); tiles = []
    for a in range(0, len(jobs), 2):
        (n0, b0), (n1, b1) = jobs[a], jobs[a + 1]
        chor.BULGE = b0; look, K0, _ = chor.spec(n0); chor.BULGE = b1; K1 = chor.spec(n1)[1]
        ims = shot(pg, look, K0, K1, size=(960, 540), samples=2)
        for (n, b), im in zip(jobs[a:a + 2], ims):
            cv2.putText(im, f'{n} {n / 30:.1f}s bulge {b}', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 210, 255), 1, cv2.LINE_AA); tiles.append(im)
    cv2.imwrite('/home/claude/intro/lab/t4.png', np.concatenate([np.concatenate(tiles[r:r + 4], axis=1) for r in range(0, len(tiles), 4)], axis=0)); print(errs); br.close()
