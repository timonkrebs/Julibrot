import sys; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, cv2, fx
from PIL import Image
a = fx.get(0, 0); b = fx.get(3, 149)
print('F Clip1-Anfang', fx.extent(a), 'F Clip4-Ende', fx.extent(b), '| H Clip1-Ende', fx.extent(fx.get(0, 149)), 'H Clip2-Anfang', fx.extent(fx.get(1, 0)))
row = np.concatenate([a[60:1020, 480:1440], b[60:1020, 480:1440]], axis=1)
Image.fromarray(cv2.resize(row, (1280, 640), interpolation=cv2.INTER_AREA)).save('/home/claude/fhnw/t_F2.png')
