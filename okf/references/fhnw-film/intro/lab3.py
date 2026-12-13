import sys, json, numpy as np, cv2, time, math
sys.path.insert(0, '/home/claude/intro'); from lab import *; import chor
def K(yaw, pitch, scale, tgt, z0, z1): return {'s': dict(chor.S0, **chor.REG, cz=(z0 + z1) / 2, bz=(z1 - z0) / 2), 'yaw': math.radians(yaw), 'pitch': math.radians(pitch), 'dist': 5, 'scale': scale, 'tgt': list(tgt), 'ev': 0}
L1 = {'plane': True, 'planeH': 0, 'planeA': 0.5, 'planeAx': 'z', 'planeCut': False, 'dust': 1.5}; L0 = dict(L1, plane=False)
yaws = [-180, -150, -120, -90, -60, -30, 0, 30]
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE); rows = []
    for name, look, mk in (('voll', L0, lambda y: K(y, 16, 0.45, (0.1, 0, 0), -2.4, 2.4)), ('h1.3', L1, lambda y: K(y, 30, 0.6, (-0.1, 0, 0.5), 0, 1.3)), ('h2.4', L1, lambda y: K(y, 30, 0.55, (-0.1, 0, 0.5), 0, 2.4))):
        tiles = []
        for a in range(0, len(yaws), 2):
            ims = shot(pg, look, mk(yaws[a]), mk(yaws[a + 1]), size=(480, 270), samples=2)
            for y, im in zip(yaws[a:a + 2], ims):
                cv2.putText(im, f'{name} yaw {y}', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 210, 255), 1, cv2.LINE_AA); tiles.append(im)
        rows.append(np.concatenate(tiles[:4], axis=1)); rows.append(np.concatenate(tiles[4:], axis=1))
    cv2.imwrite('/home/claude/intro/lab/yaws.png', np.concatenate(rows, axis=0)); print(errs); br.close()
