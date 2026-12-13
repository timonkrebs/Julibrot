# Datenstempel wie «Datenstempel wie bei alten Kameras» auf der Seite: Zeilen X, Y, Z (Richtung der Achsen in 4D) und w (4D Offset).
# Gezeichnet wird mit dem Code der Seite selbst (STAMP_SEGS … drawStampText, burnStamp, wörtlich aus index.html) in Chromium;
# hier nur: Zeilen je Bild, die Stempel-Bilder abholen, einbrennen (Mischmodus «screen» wie burnStamp).
import json, sys, base64, pathlib, numpy as np, cv2
sys.path.insert(0, '/home/claude/fhnw'); import axes
PAGE = '/home/claude/jb/v117/index.html'; D = '/home/claude/fhnw/stamp'
W, H, CW, CH = 1920, 1080, 440, 220                      # Ausschnitt unten rechts, in dem der Stempel liegt

def num(v, d):
    a = 0.0 if abs(v) < 0.5 * 10 ** -d else v
    return ('-' if a < 0 else ' ') + ('%.*f' % (d, abs(a)))
def lines(P):
    """wie stampLines der Seite (Formel «jul»)"""
    s = P['s']; M = axes.mapping(s['morph'], s['sweep'], s['phase'])
    return ['XYZ'[r] + ''.join(' ' + num(M[k][r], 2) for k in range(4)) for r in range(3)] + ['w ' + num(s['offset'], 3)]

def page_code():
    src = open(PAGE, encoding='utf-8').read()
    a = src.index("  const STAMP_SEGS = {"); b = src.index("  // Auf dem Bildschirm: Zeichenhöhe 2 %")
    c = src.index("  function burnStamp(px, w, h, lines) {"); d = src.index("  /* ── Bedienelemente")
    return src[a:b] + src[c:d]

def render(all_lines, w=W, h=H):
    """Stempel für jede Zeilengruppe: burnStamp der Seite auf ein schwarzes Bild w×h, Ausschnitt unten rechts als RGB"""
    from playwright.sync_api import sync_playwright
    html = "<!doctype html><meta charset=utf8><body><script>" + page_code() + """
    window.stampPatch = (lines, w, h, cw, ch) => {
      const px = new Uint8ClampedArray(w * h * 4);
      burnStamp(px, w, h, lines);
      let out = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { if ((i < w - cw || j < h - ch) && (px[(j * w + i) * 4] | px[(j * w + i) * 4 + 1] | px[(j * w + i) * 4 + 2])) out++; }
      const c = document.createElement('canvas'); c.width = cw; c.height = ch; const x = c.getContext('2d'), im = x.createImageData(cw, ch);
      for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { const s = ((h - ch + j) * w + (w - cw + i)) * 4, t = (j * cw + i) * 4;
        im.data[t] = px[s]; im.data[t + 1] = px[s + 1]; im.data[t + 2] = px[s + 2]; im.data[t + 3] = 255; }
      x.putImageData(im, 0, 0); return [out, c.toDataURL('image/png')];
    };</script>"""
    pathlib.Path(D + '/harness.html').write_text(html, encoding='utf-8')
    out = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(pathlib.Path(D + '/harness.html').as_uri())
        for ls in all_lines:
            key = '|'.join(ls)
            if key in out: continue
            outside, url = pg.evaluate("([l, w, h, cw, ch]) => window.stampPatch(l, w, h, cw, ch)", [ls, w, h, CW, CH])
            assert outside == 0 and not errs, (outside, errs)
            im = cv2.imdecode(np.frombuffer(base64.b64decode(url.split(',', 1)[1]), np.uint8), cv2.IMREAD_COLOR)
            out[key] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        br.close()
    return out

def burn(frame, patch):
    """in ein RGB-Bild einbrennen wie burnStamp: a + b − a·b/255 (gerundet wie Uint8ClampedArray)"""
    f = np.ascontiguousarray(frame); h, w = f.shape[:2]
    a = f[h - CH:, w - CW:].astype(np.float32); b = patch.astype(np.float32)
    f[h - CH:, w - CW:] = np.clip(np.rint(a + b - a * b / 255.0), 0, 255).astype(np.uint8)
    return f

if __name__ == '__main__':
    # alle 600 Stellen der Schleife: Zeilen, Stempel-Bilder; Ablage als stamp/lines.json + stamp/patches.npz
    L = [[lines(axes.pose(k, i)) for i in range(150)] for k in range(4)]
    P = render([ls for c in L for ls in c])
    json.dump(L, open(D + '/lines.json', 'w'))
    keys = sorted(P); np.savez_compressed(D + '/patches.npz', keys=np.array(keys), data=np.stack([P[k] for k in keys]))
    print('Stellen', sum(len(c) for c in L), '| verschiedene Stempel', len(keys))
    for k in range(4): print(axes.CLIPS[k], L[k][0], '…', L[k][149])
