# Video 1 mit Koordinatenachsen: gleiche Schleife F → H → N → W → F, darüber die Achsen wie «Koordinatenachsen einblenden»
import sys, os; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import fx, axes
OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s1a', exist_ok=True)
REST, K, OP = 15, 1.8, 0.5
def ovl(k, i): return axes.draw(axes.primitives(axes.pose(k, i), fx.W_, fx.H_, K, fade=True), fx.W_, fx.H_, K)
def clip(k): return (axes.blend(fx.get(k, i), ovl(k, i), OP) for i in range(fx.NF))
def rest(k):
    o = ovl(k, fx.NF - 1); a, b = fx.get(k, 149), fx.get((k + 1) % 4, 0)
    return (axes.blend(fx.mix(a, b, j / (REST + 1)), o, OP) for j in range(1, REST + 1))
scenes = [('1_FH', lambda: clip(0)), ('2_H', lambda: rest(0)), ('3_HN', lambda: clip(1)), ('4_N', lambda: rest(1)),
          ('5_NW', lambda: clip(2)), ('6_W', lambda: rest(2)), ('7_WF', lambda: clip(3)), ('8_F', lambda: rest(3))]
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    import cv2, numpy as np
    tiles = []
    for k, i in ((0, 0), (0, 60), (0, 100), (1, 0), (1, 75), (2, 0), (2, 75), (3, 0), (3, 75)):
        o = axes.blend(fx.get(k, i), ovl(k, i), OP)
        if (k, i) in ((0, 0), (3, 75)): cv2.imwrite(f'/home/claude/fhnw/t_ax_{k}_{i}.png', cv2.cvtColor(o, cv2.COLOR_RGB2BGR))
        tiles.append(cv2.resize(o, (640, 360), interpolation=cv2.INTER_AREA))
    cv2.imwrite('/home/claude/fhnw/t_ax_sheet.png', cv2.cvtColor(np.concatenate([np.concatenate(tiles[r:r + 3], axis=1) for r in (0, 3, 6)], axis=0), cv2.COLOR_RGB2BGR))
else:
    parts = []
    for name, gen in scenes:
        p = f'{OUT}/s1a/{name}.mp4'; parts.append(p); print(name, fx.scene(p, gen()), flush=True)
    fx.concat(parts, f'{OUT}/FHNW_Schleife_Achsen.mp4'); print('fertig')
