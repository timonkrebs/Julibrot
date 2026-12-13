# Liegt meine Orgel an der Nahtstelle phasengleich über der Orgel des Films? Kreuzkorrelation Titel (neu erzeugt) ↔ Film, 250–1400 Hz
import sys, json; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, scipy.signal as sg, musik, musik8a, importlib
SR = musik.SR
src = open('/home/claude/fhnw/musik9.py').read()
a = src.index("    f_of = lambda m_:"); b = src.index("    title = M.out()")
ns = {}
exec("import sys, json, math\nimport numpy as np, soundfile as sf, scipy.signal as sg\nimport musik, musik8a\nfrom musik4 import organ, bowl, dim7_rise, Mix, ramp, in_range, rms_db\n" +
     src[src.index("SR, OUT, STEP"):src.index("if __name__ == '__main__':")], ns)
D1, S1, KEY = ns['D1'], ns['S1'], ns['KEY']
body = "\n".join(l[4:] if l.startswith("    ") else l for l in src[a:b].split("\n"))
SHIFT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
ns2 = dict(ns); ns2['D1'] = D1 + SHIFT                     # Titel probeweise um SHIFT verschoben erzeugen
exec(body + "\ntitle = M.out()\n", ns2); title = ns2['title']
xe, ce = musik8a.load('en')
bp = lambda z: sg.sosfiltfilt(sg.butter(3, [250, 1400], 'band', fs=SR, output='sos'), z)
title = np.stack([bp(title[:, 0]), bp(title[:, 1])], axis=1)
t0v, t1v = D1 - 0.95, D1 - 0.25; real = bp(xe[int((S1 - 0.95) * SR):int((S1 - 0.25) * SR)].mean(axis=1))
best = None
for lag in range(-int(0.012 * SR), int(0.012 * SR) + 1):
    i0 = int(t0v * SR) + lag; syn = title[i0:i0 + len(real)].mean(axis=1)
    if lag == -int(0.012 * SR): synb = None
    r = float(np.corrcoef(syn, real)[0, 1])
    if best is None or r > best[1]: best = (lag, r)
rs = {}
for lag in (-88, -44, 0, 44, 88, 176, 265):
    i0 = int(t0v * SR) + lag; rs[round(lag / SR * 1000, 1)] = round(float(np.corrcoef(title[i0:i0 + len(real)].mean(axis=1), real)[0, 1]), 3)
print('   Korrelation bei festen Versätzen (ms):', rs)
print('Verschiebung des Titels %+.1f ms: beste Korrelation %.3f bei Versatz %+.2f ms' % (SHIFT * 1000, best[1], best[0] / SR * 1000))
