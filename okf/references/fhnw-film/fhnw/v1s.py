# Video 1 mit Datenstempel: gleiche Schleife F → H → N → W → F, unten rechts der Stempel der Seite («Datenstempel wie bei alten Kameras»)
import sys, os, json, numpy as np; sys.path.insert(0, '/home/claude/fhnw'); os.environ['FHNW_NEW'] = '1'
import fx, stamp
OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s1s', exist_ok=True)
REST = 15
L = json.load(open(stamp.D + '/lines.json')); Z = np.load(stamp.D + '/patches.npz'); PT = dict(zip([str(k) for k in Z['keys']], Z['data']))
for k in range(4): assert L[k][149] == L[(k + 1) % 4][0]                 # der Stempel steht während der Pausen
def st(k, i): return PT['|'.join(L[k][i])]
def clip(k): return (stamp.burn(fx.get(k, i).copy(), st(k, i)) for i in range(fx.NF))
def rest(k):
    a, b = fx.get(k, 149), fx.get((k + 1) % 4, 0)
    return (stamp.burn(fx.mix(a, b, j / (REST + 1)), st(k, 149)) for j in range(1, REST + 1))
scenes = [('1_FH', lambda: clip(0)), ('2_H', lambda: rest(0)), ('3_HN', lambda: clip(1)), ('4_N', lambda: rest(1)),
          ('5_NW', lambda: clip(2)), ('6_W', lambda: rest(2)), ('7_WF', lambda: clip(3)), ('8_F', lambda: rest(3))]
if len(sys.argv) > 1 and sys.argv[1] == 'test':
    import cv2
    full = stamp.burn(fx.get(0, 0).copy(), st(0, 0)); cv2.imwrite('/home/claude/fhnw/t_st_full.png', cv2.cvtColor(full, cv2.COLOR_RGB2BGR))
    crops = [stamp.burn(fx.get(k, i).copy(), st(k, i))[-260:, -520:] for k, i in ((0, 0), (0, 75), (1, 75), (2, 149), (3, 75), (1, 149))]
    cv2.imwrite('/home/claude/fhnw/t_st_crops.png', cv2.cvtColor(np.concatenate([np.concatenate(crops[:3], axis=1), np.concatenate(crops[3:], axis=1)], axis=0), cv2.COLOR_RGB2BGR))
else:
    parts = []
    for name, gen in scenes:
        p = f'{OUT}/s1s/{name}.mp4'; parts.append(p); print(name, fx.scene(p, gen()), flush=True)
    fx.concat(parts, f'{OUT}/FHNW_Schleife_Datenstempel.mp4'); print('fertig')
