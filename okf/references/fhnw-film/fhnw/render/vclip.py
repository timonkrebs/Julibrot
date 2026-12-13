# Clip Bild für Bild über den Video-Export der Seite rechnen (je zwei aufeinanderfolgende Bilder als Mini-Video, verlustfrei abgegriffen).
# Wiederaufnehmbar: fertige Bilder werden übersprungen.
import json, sys, time, base64, pathlib, os
from playwright.sync_api import sync_playwright
HOOK = """
(() => {
  const E = window.VideoEncoder; if (!E) return;
  const orig = E.prototype.encode; let cv = null, cx = null; window.__cap = [];
  E.prototype.encode = function (frame, o) {
    try {
      const w = frame.displayWidth, h = frame.displayHeight;
      if (!cv || cv.width !== w || cv.height !== h) { cv = new OffscreenCanvas(w, h); cx = cv.getContext('2d', { willReadFrequently: true }); }
      cx.drawImage(frame, 0, 0);
      window.__cap.push(cx.getImageData(0, 0, w, h));
    } catch (e) { window.__capErr = String(e); }
    return orig.call(this, frame, o);
  };
  window.__capPng = async (k) => {
    const d = window.__cap[k]; const c = new OffscreenCanvas(d.width, d.height); c.getContext('2d').putImageData(d, 0, 0);
    const b = await c.convertToBlob({ type: 'image/png' });
    return await new Promise((res) => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(b); });
  };
})();
"""
def session(pw, page, own=None):
    br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = br.new_page(viewport={'width': 1280, 'height': 800}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    T = {'state': {'grid': 96, 'gridAuto': False}, 'maxAccum': 2, 'exportBand': 2200000}
    init = "window.__FF_TEST = " + json.dumps(T) + ";" + HOOK
    init += ("localStorage.setItem('fractal-forge-letters', " + json.dumps(json.dumps(own)) + ");") if own else "localStorage.removeItem('fractal-forge-letters');"
    pg.add_init_script(init)
    pg.goto(pathlib.Path(page).resolve().as_uri() + '#lang=de')
    pg.wait_for_function("document.getElementById('status') && /Voxel/.test(document.getElementById('status').textContent)", timeout=240000)
    return br, pg, errs
def letter_key(pg, ch):
    pg.click(f'button[data-letter="{ch}"]'); pg.wait_for_timeout(1800)
    pg.evaluate("() => window.__ffDebug.videoKey('a')")
    return pg.evaluate("() => JSON.parse(JSON.stringify(window.__ffDebug.vkeys.a))")
def pose_key(pg, A, B, u):
    """Eckpunkt, der genau der Stelle u der Fahrt A→B entspricht"""
    return pg.evaluate("""([A, B, u]) => { const D = window.__ffDebug; D.vkeys.a = A; D.vkeys.b = B; D.previewAt(u); D.videoKey('a');
                          const K = JSON.parse(JSON.stringify(D.vkeys.a)); D.vkeys.a = A; return K; }""", [A, B, u])
def mini(pg, K0, K1, samples=4, size=(1920, 1080), timeout=600):
    pg.evaluate("""([K0, K1, o]) => { const D = window.__ffDebug; D.vkeys.a = K0; D.vkeys.b = K1; window.__cap = []; D.videoStart(o); }""",
                [K0, K1, {'seconds': 2 / 30, 'samples': samples, 'size': list(size)}])
    t0 = time.time()
    while True:
        pg.wait_for_timeout(1500)
        info = pg.evaluate("() => window.__ffDebug.videoInfo()")
        if info and info['error']: raise RuntimeError(info['error'])
        if info and (info['done'] or info['mp4']): break
        if time.time() - t0 > timeout: raise TimeoutError(str(info))
    n = pg.evaluate("() => window.__cap.length")
    assert n == 2, (n, pg.evaluate("() => window.__capErr || ''"))
    return [base64.b64decode(pg.evaluate("(k) => window.__capPng(k)", k).split(',', 1)[1]) for k in range(2)]
def clip(page, a, b, outdir, F=150, own=None, frames=None, log=print, samples=4):
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as pw:
        br, pg, errs = session(pw, page, own)
        A = letter_key(pg, a); B = letter_key(pg, b)
        json.dump({'A': A, 'B': B}, open(f'{outdir}/keys.json', 'w'))
        log('Eckpunkte', a, json.dumps(A)[:330], '|', b, 'ev', B.get('ev'), 'scale', B.get('scale'))
        todo = [i for i in (frames if frames is not None else range(0, F, 2))]
        t0 = time.time(); done = 0
        for i in todo:
            j = min(i + 1, F - 1)
            if os.path.exists(f'{outdir}/{i:03d}.png') and os.path.exists(f'{outdir}/{j:03d}.png'): continue
            K0 = pose_key(pg, A, B, i / (F - 1)); K1 = pose_key(pg, A, B, j / (F - 1))
            pngs = mini(pg, K0, K1, samples=samples)
            for idx, data in zip((i, j), pngs):
                tmp = f'{outdir}/{idx:03d}.part'; open(tmp, 'wb').write(data); os.replace(tmp, f'{outdir}/{idx:03d}.png')
            done += 1
            log('%s→%s Bilder %d,%d fertig | %.0f s je Paar | ev %.3f→%.3f | Fehler %s' % (a, b, i, j, (time.time() - t0) / done, K0.get('ev', 0), K1.get('ev', 0), errs[-1:] ))
        br.close()
if __name__ == '__main__':
    page, a, b, outdir = sys.argv[1:5]
    kw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    own = json.load(open(kw.pop('own'))) if 'own' in kw else None
    clip(page, a, b, outdir, own=own, **kw)
