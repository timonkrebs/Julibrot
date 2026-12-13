# Video 1: Endlos-Schleife F → H → N → W → F aus den vier Morph-Clips
import sys, os; sys.path.insert(0, '/home/claude/fhnw')
import fx
OUT = '/home/claude/fhnw/out'; os.makedirs(OUT + '/s1', exist_ok=True)
REST = 15                                           # Bilder Ruhe je Buchstabe (0.5 s)
def clip(k): return (fx.get(k, i) for i in range(fx.NF))
def fade(a, b): return (fx.mix(a, b, j / (REST + 1)) for j in range(1, REST + 1))
def hold(a): return (a for _ in range(REST))
def rest(k): return fade(fx.get(k, 149), fx.get((k + 1) % 4, 0))     # Ruhe: vom letzten Bild des Clips sanft aufs erste des nächsten
scenes = [('1_FH', lambda: clip(0)), ('2_H', lambda: rest(0)), ('3_HN', lambda: clip(1)), ('4_N', lambda: rest(1)),
          ('5_NW', lambda: clip(2)), ('6_W', lambda: rest(2)), ('7_WF', lambda: clip(3)), ('8_F', lambda: rest(3))]
only = sys.argv[1:]
parts = []; total = 0
for name, gen in scenes:
    p = f'{OUT}/s1/{name}.mp4'; parts.append(p)
    if only and name not in only and os.path.exists(p): continue
    n = fx.scene(p, gen()); total += n; print(name, n, flush=True)
fx.concat(parts, f'{OUT}/FHNW_Schleife.mp4'); print('fertig')
