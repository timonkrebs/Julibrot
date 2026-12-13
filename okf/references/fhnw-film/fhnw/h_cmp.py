import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx, dev
L = np.load('/home/claude/fhnw/lut_dev.npy')
old = np.ascontiguousarray(fx.V[1][0]); new = dev.apply(dev.load('/home/claude/fhnw/render/hc_2/000.png'), L)
def tile(f, label):
    t = cv2.resize(np.ascontiguousarray(f[40:1040, 460:1460]), (640, 640), interpolation=cv2.INTER_AREA)
    cv2.putText(t, label, (16, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 214, 110), 2, cv2.LINE_AA); return t
row = np.concatenate([tile(old, 'H bisher (aus deinem Clip)'), np.full((640, 8, 3), 30, np.uint8), tile(new, 'H neu (Version 117)')], axis=1)
cv2.imwrite('/home/claude/fhnw/out/H_alt_neu.png', cv2.cvtColor(row, cv2.COLOR_RGB2BGR))
