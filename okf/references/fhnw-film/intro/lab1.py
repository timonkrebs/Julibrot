import sys, json, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/intro'); from lab import *
S0 = {'morph': 0, 'sweep': 0, 'phase': 0, 'offset': 0, 'qc0': -0.213, 'qc1': -0.041, 'qc2': -0.563, 'qc3': -0.56, 'qtilt': 0, 'iters': 40, 'bailout': 16, 'fbLevel': 0,
      'cx': 0.2, 'cy': 0, 'cz': 0, 'bx': 2.7, 'by': 2.4, 'bz': 2.4, 'fb': False, 'auto': False, 'formula': 'jul'}
def box(z0, z1, **kw): return dict(S0, cz=(z0 + z1) / 2, bz=(z1 - z0) / 2, **kw)
BASE = {'plane': True, 'planeH': 0, 'planeA': 0.2, 'planeAx': 'z', 'planeCut': False, 'dust': 1.5}
tests = [
  ('top h0.03 A0.2', BASE, key(box(0, 0.03), -90, 89, 1.1, (-0.6, 0, 0))),
  ('top h0.03 A0.6', dict(BASE, planeA=0.6), key(box(0, 0.03), -90, 89, 1.1, (-0.6, 0, 0))),
  ('orbit h0.03 A0.6', dict(BASE, planeA=0.6), key(box(0, 0.03), -60, 32, 0.75, (-0.3, 0, 0))),
  ('orbit h0.5 A0.6', dict(BASE, planeA=0.6), key(box(0, 0.5), -60, 32, 0.6)),
  ('orbit h1.2 A0.6', dict(BASE, planeA=0.6), key(box(0, 1.2), -40, 28, 0.6)),
  ('orbit h2.4 A0.2', BASE, key(box(0, 2.4), -20, 25, 0.6)),
  ('orbit voll, ohne Ebene', dict(BASE, plane=False), key(box(-2.4, 2.4), 0, 22, 0.6)),
  ('Schnitt-Ebene h0.5 cut', dict(BASE, planeH=0.5, planeCut=True, planeA=0.6), key(box(0, 2.4), -60, 32, 0.6)),
]
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE)
    tiles = []
    for name, look, K in tests:
        t0 = time.time(); im = shot(pg, look, K)[0]; print(name, '%.1f s' % (time.time() - t0), flush=True)
        cv2.putText(im, name, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 210, 255), 2, cv2.LINE_AA); tiles.append(im)
    while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite('/home/claude/intro/lab/sheet1.png', np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in range(0, len(tiles), 3)], axis=0))
    print(errs); br.close()
