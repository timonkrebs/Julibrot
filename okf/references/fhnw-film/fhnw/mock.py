import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx, dev
L = np.load('/home/claude/fhnw/lut_dev.npy')
H = dev.apply(dev.load(sys.argv[1]), L)
REST = [fx.get(3, 149), H, fx.get(2, 0), fx.get(3, 0)]
EXT = [fx.extent(f) for f in REST]; CEN = [((e[0] + e[1]) / 2, (e[2] + e[3]) / 2) for e in EXT]; WID = [e[1] - e[0] for e in EXT]; HGT = [e[3] - e[2] for e in EXT]
print('Breiten', WID, 'Höhen', HGT, 'Helligkeit', [round(dev.bright(f)) for f in REST])
GAP = float(sys.argv[3]) * np.mean(HGT) if len(sys.argv) > 3 else 0.15 * np.mean(HGT)
S = min(0.86 * 1920 / (sum(WID) + 3 * GAP), 1.0); left = (1920 - S * (sum(WID) + 3 * GAP)) / 2
c = np.empty((1080, 1920, 3), np.uint8); c[:] = fx.BG
for i in range(4):
    X = left + S * (sum(WID[:i]) + i * GAP + WID[i] / 2)
    sm = cv2.resize(REST[i], None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    M = np.float32([[1, 0, X - S * CEN[i][0]], [0, 1, 540 - S * CEN[i][1]]])
    np.maximum(c, cv2.warpAffine(sm, M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fx.BG), out=c)
cv2.imwrite(sys.argv[2], cv2.cvtColor(c, cv2.COLOR_RGB2BGR)); print('Massstab %.3f' % S)
