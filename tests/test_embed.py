# Einbettung in einen Rahmen fremder Herkunft (so zeigt zum Beispiel die Claude-App die Seite). A: Rahmen so gross wie das Fenster, die Seite scrollt innen.
# B: Rahmen so hoch wie der Inhalt, die äussere Seite scrollt. In beiden Fällen muss der Viewer ruhen, bis er wirklich auf dem Bildschirm ist.
# Aufruf: python3 tests/test_embed.py   Braucht playwright (mit Chromium) und die freien Ports 8791 (Wirtsseiten) und 8792 (die Seite selbst).
import json, time, sys, pathlib, threading, functools, http.server
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; SPY = (ROOT / 'tools' / 'spy.js').read_text(encoding='utf8'); res = []
class Still(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, *a): pass                     # abgebrochene Anfragen des Browsers nicht melden
def serve(folder, port):
    srv = Server(('127.0.0.1', port), functools.partial(Still, directory=str(folder))); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv
servers = [serve(HERE / 'host', 8791), serve(ROOT, 8792)]
def ok(n, c, info=''): res.append(c); print(('  ✓ ' if c else '  ✗ FEHLER ') + n + (' — ' + str(info) if info != '' else ''), flush=True)
Q = "(() => { const d = __spyDump(); const i = d.ctx.findIndex((c) => c.name.startsWith('view@')); let n = 0; for (const k in d.draws) if (k.startsWith(i + ':')) n += d.draws[k]; return [document.getElementById('status').textContent, n, window.__ffReady, Math.round(document.querySelector('.app').getBoundingClientRect().top), innerHeight, scrollY]; })()"
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for host in ('a', 'b'):
        ctx = b.new_context(viewport={'width': 984, 'height': 760}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:160])); ctx.add_init_script('window.__SPY_NOOP = true;' + "if (location.port === '8792') {" + SPY + "}")
        pg.goto(f'http://127.0.0.1:8791/{host}.html'); pg.wait_for_timeout(4500); fr = [f for f in pg.frames if ':8792' in f.url][0]
        print('Wirt', host.upper(), '– Rahmen fremder Herkunft:', fr.url[:50], '| Fenster des Rahmens innen:', fr.evaluate('[innerWidth, innerHeight]'))
        r = fr.evaluate(Q); ok('beim Laden: Viewer ruht', r[0] == 'Starte …' and r[1] == 0, r)
        if host == 'a':
            fr.evaluate("document.querySelector('[data-toc=\"vx\"]').click()")
        else:
            y = fr.evaluate("Math.round(document.querySelector('.app').getBoundingClientRect().top)"); pg.evaluate("(y) => window.scrollTo(0, y + 300 - 60)", y)
        t0 = time.time(); fr.wait_for_function("window.__ffReady === true", timeout=90000); r = fr.evaluate(Q); ok('zum Viewer gescrollt: rechnet bis fertig', 'Voxel' in r[0] and r[1] > 100, r + [round(time.time() - t0, 1)])
        if host == 'a': fr.evaluate("window.scrollTo(0, 0)")
        else: pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(800); fr.evaluate("document.querySelector('button[data-letter=\"H\"]').click()"); pg.wait_for_timeout(1500); r2 = fr.evaluate(Q)
        ok('wieder ausser Sicht: neue Form löst kein Rechnen aus', r2[1] == r[1] and r2[2] is False, r2)
        kq = fr.evaluate("[...document.querySelectorAll('#kq canvas.img')].map((c) => c.width)"); ok('Knospen (nie gesehen): nicht gerechnet', all(w == 300 for w in kq), kq); ok('keine Fehler', not errs, errs[:3]); ctx.close()
    b.close()
for srv in servers: srv.shutdown()
print('%d von %d bestanden' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
