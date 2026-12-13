# Koordinatenachsen wie «Koordinatenachsen einblenden» auf der Seite (updateCoords), für die Bilder der Videos nachgebaut
import json, math, numpy as np, cairocffi as cairo
R = '/home/claude/fhnw/render'
_k1 = json.load(open(f'{R}/c_FH/keys.json')); _k2 = json.load(open(f'{R}/c_HN/keys.json')); _k3 = json.load(open(f'{R}/t_NW/keys.json'))
KEY = {'F': _k1['A'], 'H': _k1['B'], 'N': _k2['B'], 'W': _k3['B']}
CLIPS = [('F', 'H'), ('H', 'N'), ('N', 'W'), ('W', 'F')]
FOV = math.radians(30); TAU = 2 * math.pi
VIDEO_KEYS = [k for k in KEY['F']['s'] if isinstance(KEY['F']['s'][k], (int, float)) and not isinstance(KEY['F']['s'][k], bool)]
wrap_pi = lambda a: (a + math.pi) % TAU - math.pi
def pose(clip, i, F=150):
    """Stelle i des Clips wie poseAt der Seite: weich (Kosinus), Winkel der Kamera auf kurzem Weg, Abstand und Massstab geometrisch"""
    A, B = KEY[CLIPS[clip][0]], KEY[CLIPS[clip][1]]
    p = 0.5 - 0.5 * math.cos(math.pi * i / (F - 1))
    s = {k: A['s'][k] + (B['s'][k] - A['s'][k]) * p for k in VIDEO_KEYS}
    return {'s': s, 'yaw': A['yaw'] + wrap_pi(B['yaw'] - A['yaw']) * p, 'pitch': A['pitch'] + (B['pitch'] - A['pitch']) * p,
            'dist': A['dist'] * (B['dist'] / A['dist']) ** p, 'scale': A['scale'] * (B['scale'] / A['scale']) ** p,
            'tgt': [a + (b - a) * p for a, b in zip(A['tgt'], B['tgt'])]}
def mapping(morph, sweep, phase):
    m, s, f = math.radians(morph), math.radians(sweep), math.radians(phase)
    cm, sm, cs, ss, cf, sf = math.cos(m), math.sin(m), math.cos(s), math.sin(s), math.cos(f), math.sin(f)
    rz = [-sm, 0, ss * cm, cs * cm]; iz = [0, -sm, cs * cm, -ss * cm]
    return [[cm, 0, ss * sm, cs * sm], [0, cm, cs * sm, -ss * sm], [cf * a - sf * b for a, b in zip(rz, iz)], [sf * a + cf * b for a, b in zip(rz, iz)]]
COMP = ['Re c', 'Im c', 'Re z₀', 'Im z₀']
minus = lambda t: t.replace('-', '−')
def fmt_tick(v):
    return minus(str(round(v)) if abs(v - round(v)) < 1e-6 else '%.1f' % v)
def axis_info(M, r):
    comps = [k for k in range(4) if abs(M[k][r]) > 0.005]
    if len(comps) == 1:
        sgn = 1 if M[comps[0]][r] > 0 else -1
        return COMP[comps[0]], (lambda v: sgn * v)
    txt = ''.join((('−' if M[k][r] < 0 else '') if n == 0 else (' − ' if M[k][r] < 0 else ' + ')) + '%.2f ' % abs(M[k][r]) + COMP[k] for n, k in enumerate(comps))
    return f"{'XYZ'[r]} = {txt}", (lambda v: v)
def primitives(P, W, H, k=1.0, fade=False):
    """Linien und Texte wie updateCoords; k skaliert die Pixel-Masse (Viewer: k = 1)"""
    cp, sp, cy, sy = math.cos(P['pitch']), math.sin(P['pitch']), math.cos(P['yaw']), math.sin(P['yaw'])
    fwd = np.array([-cp * cy, -cp * sy, -sp]); right = np.array([-sy, cy, 0.0]); up = np.cross(right, fwd)
    sc = P['scale']; pos = P['dist'] * np.array([cp * cy, cp * sy, sp]) + np.array(P['tgt']) * sc
    f = 0.5 * min(W, H) / math.tan(FOV / 2)
    def proj(p):
        rel = np.array(p) * sc - pos; z = rel @ fwd
        return (W / 2 + f * (rel @ right) / z, H / 2 - f * (rel @ up) / z) if z > 0.05 else None
    M = mapping(P['s']['morph'], P['s']['sweep'], P['s']['phase'])
    halo, lines, texts = [], [], []
    RK = ['cx', 'cy', 'cz', 'bx', 'by', 'bz']
    for r in (2, 1, 0):
        c, b = P['s'][RK[r]], P['s'][RK[r + 3]]
        a0 = min(0, math.floor((c - b) * 2) / 2); a1 = max(0, math.ceil((c + b) * 2) / 2)
        Pt = lambda v: proj([v if i == r else 0 for i in range(3)])
        p0, p1 = Pt(a0), Pt(a1)
        if not p0 or not p1: continue
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dx, dy)
        if ln < 8 * k: continue
        dx /= ln; dy /= ln
        nx, ny = -dy, dx
        if ny < -0.2 or (abs(ny) <= 0.2 and nx < 0): nx, ny = -nx, -ny
        t_ = min(max((ln - 40 * k) / (45 * k), 0.0), 1.0) if fade else 1.0
        w = t_ * t_ * (3 - 2 * t_)                      # Video: eine Achse, die fast auf die Kamera zeigt, blendet weich aus (sonst liegen ihre Zahlen aufeinander)
        if w <= 0: continue
        halo.append((p0, p1, w)); lines.append((r, 'main' if r == 0 else '', p0, p1, w))
        name, value = axis_info(M, r)
        ppu = ln / (a1 - a0)
        step = 0.5 if r == 0 else 1
        while step * ppu < 30 * k and step < 4: step *= 2
        minor = 0.1 if (r == 0 and ppu > 60 * k) else 0.5
        for i in range(round(a0 / minor), round(a1 / minor) + 1):
            v = i * minor; p = Pt(v)
            if not p: continue
            major = abs(v * 2 - round(v * 2)) < 1e-6
            L = (5 if major else 2.5) * k
            t0, t1 = (p[0] - nx * L, p[1] - ny * L), (p[0] + nx * L, p[1] + ny * L)
            if major: halo.append((t0, t1, w))
            lines.append((r, '' if major else 'minor', t0, t1, w))
            if abs(v / step - round(v / step)) < 1e-6 and not (r > 0 and abs(v) < 1e-6):
                texts.append((r, False, p[0] + nx * 15 * k, p[1] + ny * 15 * k, 'middle', fmt_tick(value(v)), w))
        anchor = 'start' if dx > 0.35 else 'end' if dx < -0.35 else 'middle'
        texts.append((r, True, p1[0] + dx * 12 * k, p1[1] + dy * 12 * k, anchor, name, w))
    return halo, lines, texts
COL = [(0xff / 255, 0x60 / 255, 0x70 / 255), (0xa2 / 255, 0xe0 / 255, 0x5a / 255), (0x62 / 255, 0xac / 255, 0xff / 255)]
DARK = (5 / 255, 6 / 255, 9 / 255)
def draw(prims, W, H, k=2.0, keep_in=True):
    """Überlagerung als vormultipliziertes BGRA-Bild (uint8)"""
    halo, lines, texts = prims
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    cx.set_line_width(3.4 * k)
    for a, b, w in halo: cx.set_source_rgba(*DARK, 0.7 * w); cx.move_to(*a); cx.line_to(*b); cx.stroke()
    for r, cls, a, b, w in lines:
        cx.set_source_rgba(*COL[r], (0.75 if cls == 'minor' else 1.0) * w); cx.set_line_width((1.7 if cls == 'main' else 0.9 if cls == 'minor' else 1.1) * k)
        cx.move_to(*a); cx.line_to(*b); cx.stroke()
    for r, is_name, x, y, anchor, txt, w in texts:
        if is_name: cx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cx.set_font_size(11.5 * k)
        else: cx.select_font_face('DejaVu Sans Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cx.set_font_size(11 * k)
        xb, yb, tw, th, xa, ya = cx.text_extents(txt)
        fe = cx.font_extents()                           # ascent, descent, …
        x0 = x - (tw / 2 + xb if anchor == 'middle' else (tw + xb if anchor == 'end' else xb)) if anchor != 'start' else x - xb
        y0 = y + (fe[0] - fe[1]) / 2                      # «central»
        if keep_in:                                       # im Video nichts über den Rand hinaus schreiben
            m = 8 * k
            x0 = min(max(x0, m - xb), W - m - tw - xb); y0 = min(max(y0, m + fe[0]), H - m - fe[1])
        cx.move_to(x0, y0); cx.text_path(txt)
        cx.set_source_rgba(*DARK, 0.9 * w); cx.set_line_width(3 * k); cx.stroke_preserve()
        cx.set_source_rgba(*COL[r], w); cx.fill()
    return np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4).copy()
def blend(frame_rgb, ovl, opacity):
    """Überlagerung (BGRA, vormultipliziert) mit Deckkraft aufs RGB-Bild; nur im belegten Rechteck gerechnet"""
    a = ovl[..., 3]
    ys = np.nonzero(a.any(axis=1))[0]; xs = np.nonzero(a.any(axis=0))[0]
    if len(ys) == 0: return frame_rgb
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    out = frame_rgb.copy(); f = out[y0:y1, x0:x1].astype(np.uint16); o = ovl[y0:y1, x0:x1].astype(np.uint16)
    q = int(round(opacity * 256))
    inv = 255 - ((o[..., 3:4] * q) >> 8)
    out[y0:y1, x0:x1] = ((f * inv + ((o[..., 2::-1] * q) >> 8) * 255 + 127) // 255).astype(np.uint8)
    return out
