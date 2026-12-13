import sys, json, numpy as np, cv2, time, math
sys.path.insert(0, '/home/claude/intro'); from lab import *; import chor
jobs = [('s8 h0.02', 8, 0.02), ('s16 h0.02', 16, 0.02), ('s8 h0.06', 8, 0.06), ('s4 h0.06', 4, 0.06)]
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE); tiles = []
    for name, smp, h0 in jobs:
        chor.H0 = h0; look, K0, _ = chor.spec(0); t0 = time.time()
        im = shot(pg, look, K0, K0, size=(1920, 1080), samples=smp)[0]; print(name, '%.0f s' % (time.time() - t0), flush=True)
        c = im[300:780, 500:1460].copy(); cv2.putText(c, name, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 210, 255), 2, cv2.LINE_AA); tiles.append(c)
    cv2.imwrite('/home/claude/intro/lab/t5.png', np.concatenate([np.concatenate(tiles[:2], axis=1), np.concatenate(tiles[2:], axis=1)], axis=0)); print(errs); br.close()
