import sys, os; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import numpy as np, cv2, fx, axes, time
K = float(sys.argv[1]) if len(sys.argv) > 1 else 1.8
t = time.time(); n = 0
tiles = []
for clip, i, op in ((0, 0, 0.3), (0, 0, 0.55), (0, 75, 0.55), (1, 0, 0.55), (1, 75, 0.55), (2, 0, 0.55), (2, 75, 0.55), (3, 0, 0.55), (3, 75, 0.55)):
    f = fx.get(clip, i); ov = axes.draw(axes.primitives(axes.pose(clip, i), 1920, 1080, K), 1920, 1080, K); n += 1
    o = axes.blend(f, ov, op)
    if (clip, i, op) in ((0, 0, 0.55), (1, 75, 0.55)): cv2.imwrite(f'/home/claude/fhnw/t_ax_{clip}_{i}.png', cv2.cvtColor(o, cv2.COLOR_RGB2BGR))
    tl = cv2.resize(o, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(tl, f'{"FHNW"[clip]}→ Bild {i}, Deckkraft {op}', (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA); tiles.append(tl)
print('je Bild %.0f ms' % ((time.time() - t) / n * 1000))
cv2.imwrite('/home/claude/fhnw/t_ax_sheet.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in (0, 3, 6)], axis=0), cv2.COLOR_RGB2BGR))
