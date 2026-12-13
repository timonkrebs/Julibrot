import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, musik8a, lauf, pickle
xd, cd = musik8a.load('de'); out = {}
for label, t_first, t_a, t_b in (('A', 182.298, 182.46, 184.5), ('B', 210.141, 210.30, 212.3), ('C', 196.98, 197.10, 199.1)):
    i0, R = lauf.fit(xd, t_first, t_a, t_b, label); out[label] = (i0, R.astype(np.float32))
pickle.dump(out, open('/home/claude/fhnw/an/laeufe.pkl', 'wb'))
