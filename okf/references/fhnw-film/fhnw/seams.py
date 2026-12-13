import numpy as np, cv2
from PIL import Image
names = ['7df18996', 'e91484c7', 'e4d2e0eb', '6c2cacf9']; lab = ['F→H', 'H→N', 'N→W', 'W→F']
V = [np.load(f'/home/claude/fhnw/{n}.npy', mmap_mode='r') for n in names]
g = lambda f: cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32)
def box(a, thr=40):
    ys, xs = np.nonzero(cv2.GaussianBlur(a, (0, 0), 2) > thr); return xs.min(), xs.max(), ys.min(), ys.max()
for k in range(4):
    a = g(V[k][-1]); a2 = g(V[k][-2]); b = g(V[(k + 1) % 4][0]); b2 = g(V[(k + 1) % 4][1])
    # Ähnlichkeits-Transformation b → a (ECC, affin)
    W = np.eye(2, 3, dtype=np.float32)
    try:
        cc, W = cv2.findTransformECC(cv2.GaussianBlur(a, (0, 0), 3) / 255, cv2.GaussianBlur(b, (0, 0), 3) / 255, W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-7), None, 5)
    except Exception as e:
        cc = -1
    m = (a > 40) | (b > 40)
    print(lab[k], 'Ende ↔', lab[(k + 1) % 4], 'Anfang | ECC %.4f' % cc, 'Affin', np.round(W, 4).tolist(), '| Helligkeit Ende %.1f Anfang %.1f | vorletztes %.1f zweites %.1f' % (a[m].mean(), b[m].mean(), a2[m].mean(), b2[m].mean()),
          '| Box Ende', box(a), 'Anfang', box(b))
a = V[0][-1].astype(np.int16); b = V[1][0].astype(np.int16)
d = np.clip(np.abs(a - b) * 4, 0, 255).astype(np.uint8)
row = np.concatenate([V[0][-1][100:1000, 500:1420], V[1][0][100:1000, 500:1420], d[100:1000, 500:1420]], axis=1)
Image.fromarray(row).resize((row.shape[1] // 2, row.shape[0] // 2)).save('/home/claude/fhnw/seam_H.png')
