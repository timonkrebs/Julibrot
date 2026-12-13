# H am Video-Export abgleichen: Versalhöhe, Mitte und Helligkeit wie bei F, N, W in den Clips vom Gerät
import sys, json, copy, numpy as np
sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/render'); sys.path.insert(0, '/home/claude/jb/buch')
import cv2, fx, dev, vclip, proxy
LUT = np.load('/home/claude/fhnw/lut_dev.npy')
H_T, C_T, B_T = 732.0, (960.0, 541.0), 95.0
E = json.load(open(sys.argv[1])); n_it = int(sys.argv[2]); tag = sys.argv[3]
for it in range(n_it):
    out = f'/home/claude/fhnw/render/{tag}_{it}'
    vclip.clip('/home/claude/jb/v117/index.html', 'H', 'H', out, own={'H': E}, frames=[0], log=lambda *a: None)
    f = dev.apply(dev.load(f'{out}/000.png'), LUT)
    x0, x1, y0, y1 = fx.extent(f); h = y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; B = dev.bright(f)
    print(it, 'cap %.3f ev %.2f aim %s → Höhe %d (Ziel %d) Breite %d Mitte %.1f, %.1f Helligkeit %.1f (Ziel %.0f)' % (E['cap'], E.get('ev', 0), E['aim'], h, H_T, x1 - x0, cx, cy, B, B_T), flush=True)
    N = copy.deepcopy(E); k = E['cap'] / h                         # Fraktal-Einheiten je Pixel
    r_, u_, f_ = proxy.cam_basis(*E['cam'])
    N['aim'] = [round(float(a), 3) + 0.0 for a in np.asarray(E['aim']) + r_ * (cx - C_T[0]) * k - u_ * (cy - C_T[1]) * k]
    N['cap'] = round(E['cap'] * h / H_T, 3)
    ev = round(float(np.clip(E.get('ev', 0) + 3.0 * np.log2(B_T / B), -2, 2)), 2)
    if abs(ev) >= 0.03: N['ev'] = ev
    else: N.pop('ev', None)
    json.dump(N, open(f'/home/claude/fhnw/render/{tag}_{it + 1}.json', 'w'), indent=1); E = N
