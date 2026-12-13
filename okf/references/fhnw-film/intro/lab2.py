import sys, json, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/intro'); from lab import *
from lab1 import S0, box, BASE
sys.path.insert(0, '/home/claude/fhnw'); import axes
KF = axes.KEY['F']
tests = [
  ('F', dict(BASE, plane=False), KF, 4),
  ('voll s4', dict(BASE, plane=False), key(box(-2.4, 2.4), 0, 22, 0.5), 4),
  ('h1.2 s4', dict(BASE, planeA=0.6), key(box(0, 1.2), -40, 28, 0.6), 4),
  ('voll s2', dict(BASE, plane=False), key(box(-2.4, 2.4), 0, 22, 0.5), 2),
]
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE)
    for name, look, K, smp in tests:
        t0 = time.time(); im = shot(pg, look, K, size=(1920, 1080), samples=smp)[0]
        info = pg.evaluate("() => window.__ffDebug.videoInfo()")
        print(name, '%.1f s für 2 Bilder' % (time.time() - t0), 'ms', info['ms'], 'grid', info['grid'], flush=True)
        cv2.imwrite(f"/home/claude/intro/lab/t2_{name.replace(' ', '_')}.png", im)
    print(errs); br.close()
