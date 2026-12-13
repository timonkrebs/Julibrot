# Video-Export der Seite ohne Bildschirm antreiben: Eckpunkte = zwei Buchstaben, Fortschritt melden, MP4 holen
import json, sys, time, base64, pathlib
from playwright.sync_api import sync_playwright
def export(page, a, b, out, seconds=5, samples=4, size=(1920, 1080), own=None, limit=None, log=print, grid=None, band=None):
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = br.new_page(viewport={'width': 1280, 'height': 800}, device_scale_factor=1)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        T = {'state': {'grid': 96, 'gridAuto': False}, 'maxAccum': 2}
        if band: T['exportBand'] = band
        init = "window.__FF_TEST = " + json.dumps(T) + ";"
        init += ("localStorage.setItem('fractal-forge-letters', " + json.dumps(json.dumps(own)) + ");") if own else "localStorage.removeItem('fractal-forge-letters');"
        pg.add_init_script(init)
        pg.goto(pathlib.Path(page).resolve().as_uri() + '#lang=de')
        pg.wait_for_function("document.getElementById('status') && /Voxel/.test(document.getElementById('status').textContent)", timeout=240000)
        for ch, key in ((a, 'a'), (b, 'b')):
            pg.click(f'button[data-letter="{ch}"]'); pg.wait_for_timeout(1500)
            pg.evaluate("(k) => window.__ffDebug.videoKey(k)", key)
        keys = pg.evaluate("() => JSON.parse(JSON.stringify(window.__ffDebug.vkeys))")
        log('Eckpunkte', json.dumps(keys)[:900])
        pg.evaluate("(o) => window.__ffDebug.videoStart(o)", {'seconds': seconds, 'samples': samples, 'size': list(size)})
        t0 = time.time(); last = -1
        while True:
            pg.wait_for_timeout(5000)
            info = pg.evaluate("() => window.__ffDebug.videoInfo()")
            if info is None: log('kein Video', errs); break
            if info['i'] != last:
                last = info['i']; log('%6.0f s  Bild %d/%d  %s  %s  grid %s  direkt %s' % (time.time() - t0, info['i'], info['F'], info['phase'], info['codec'], info['grid'], info['direct']))
            if info['error']: log('Fehler:', info['error']); break
            if info['done'] or info['mp4']:
                data = pg.evaluate("() => window.__ffDebug.videoData()")
                open(out, 'wb').write(base64.b64decode(data.split(',', 1)[1])); log('gespeichert', out, info); break
            if limit and time.time() - t0 > limit: log('Zeitgrenze', info); break
        log('Seitenfehler', errs)
        br.close()
if __name__ == '__main__':
    page, a, b, out = sys.argv[1:5]
    kw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    if 'size' in kw: kw['size'] = tuple(kw['size'])
    own = json.load(open(kw.pop('own'))) if 'own' in kw else None
    export(page, a, b, out, own=own, **kw)
