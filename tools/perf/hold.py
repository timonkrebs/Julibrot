# Wartet die Feinarbeit des 3D-Viewers, solange die Seite scrollt? Zeichenaufrufe und Megapixel je Viertelsekunde, erst scrollend, dann stehend.
# Aufruf: python3 hold.py [index.html]
import pathlib, sys, json
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
PAGE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2] / 'index.html').resolve().as_uri() + '#lang=de'; SPY = SPY_JS.read_text(encoding='utf8')
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': 760}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page()
    pg.add_init_script('window.__SPY_NOOP = true;' + SPY); pg.goto(PAGE); pg.wait_for_timeout(3000)
    q = "(() => { const d = __spyDump(); const i = d.ctx.findIndex((c) => c.name.startsWith('view@')); let n = 0, px = 0; for (const k in d.draws) if (k.startsWith(i + ':')) { n += d.draws[k]; px += d.px[k]; } return [n, Math.round(px / 1e5) / 10, document.getElementById('status').textContent, window.__ffReady]; })()"
    pg.evaluate("document.querySelector('.app').scrollIntoView(); window.__wig = setInterval(() => window.scrollBy(0, (window.__k = -(window.__k || 1)) * 2), 40);")
    last = [0, 0]
    for k in range(12):
        pg.wait_for_timeout(250); r = pg.evaluate(q); print('  scrollend %4d ms: +%3d Zeichenaufrufe, +%5.1f Megapixel, Status «%s»' % ((k + 1) * 250, r[0] - last[0], r[1] - last[1], r[2])); last = r
    pg.evaluate("clearInterval(window.__wig)")
    for k in range(14):
        pg.wait_for_timeout(250); r = pg.evaluate(q); print('  steht     %4d ms: +%3d Zeichenaufrufe, +%5.1f Megapixel, Status «%s»%s' % ((k + 1) * 250, r[0] - last[0], r[1] - last[1], r[2], ' fertig' if r[3] else '')); last = r
    b.close()
