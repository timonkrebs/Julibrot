# Laden mit Spion: python3 spy.py <index.html> <Drosselung> <Sekunden> <noop 0/1> [Höhe] [scrollY]
import pathlib, sys, json, collections
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src, THR, DUR, NOOP = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4] == '1'; H = int(sys.argv[5]) if len(sys.argv) > 5 else 800
PAGE = pathlib.Path(src).resolve().as_uri(); spy = SPY_JS.read_text(encoding='utf8')
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    import os
    MOB = os.environ.get('MOB', '1') == '1'
    ctx = b.new_context(viewport={'width': int(os.environ.get('W', '984')), 'height': H}, device_scale_factor=2, color_scheme='dark', is_mobile=MOB, has_touch=MOB); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); cdp = ctx.new_cdp_session(pg)
    if THR > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
    pg.add_init_script(('window.__SPY_NOOP = %s;' % ('true' if NOOP else 'false')) + spy + "window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) __lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true });")
    pg.goto(PAGE, wait_until='commit'); pg.wait_for_timeout(int(DUR * 1000))
    print('pointer coarse:', pg.evaluate("matchMedia('(pointer: coarse)').matches"), '| Fenster', pg.evaluate('[innerWidth, innerHeight, devicePixelRatio]'))
    d = pg.evaluate("() => Object.assign(__spyDump(), { lt: __lt, status: (document.getElementById('status') || {}).textContent, nav: (() => { const n = performance.getEntriesByType('navigation')[0]; return [Math.round(n.domInteractive), Math.round(n.domContentLoadedEventEnd), Math.round(n.loadEventEnd)]; })() })")
    b.close()
print('Fehler:', errs, '| Status am Ende:', d['status'], '| domInteractive/DCL/load ms:', d['nav'])
print('GL-Kontexte:'); [print('   %d: ab %5d ms  %-22s %-10s im Dokument: %s  ← %s' % (i, c['t'], c['name'], c['size'], c['inDoc'], c['stack'][:110])) for i, c in enumerate(d['ctx'])]
n = int(DUR) + 1
for i in range(-1, len(d['ctx'])):
    dr = [d['draws'].get('%d:%d' % (i, s), 0) for s in range(n)]; px = [d['px'].get('%d:%d' % (i, s), 0) / 1e6 for s in range(n)]
    if sum(dr): print('   Kontext %d: Zeichenaufrufe je Sekunde: %s' % (i, ' '.join('%d' % v for v in dr))); print('              Megapixel je Sekunde:      %s  (Summe %.0f)' % (' '.join('%.0f' % v for v in px), sum(px)))
print('Shader:', ' '.join('%d:%s@%dms(%d)' % (c[1], c[2], c[0], c[3]) for c in d['compile']))
print('Abfragen (Zeit, Kontext, Art, Dauer ms):', ' '.join('%d:%s@%d=%.1f' % (c[1], c[2], c[0], c[3]) for c in d['sync'])[:900])
print('Textur/Lesen (Kontext:Aufruf → Anzahl, ms):', {k: (v[0], round(v[1])) for k, v in d['tex'].items()})
puts = collections.defaultdict(lambda: [0] * n)
for k, v in d['putpx'].items(): nm, s = k.rsplit(':', 1); puts[nm][min(n - 1, int(s))] += v / 1e6
print('putImageData (Megapixel je Sekunde):'); [print('   %-26s %s  (Summe %.1f)' % (nm, ' '.join('%.1f' % v for v in vals), sum(vals))) for nm, vals in puts.items()]
print('Worker gestartet bei ms:', d['workers'], '| Nachrichten je Sekunde:', {i: [d['msgs'].get('%d:%d' % (i, s), 0) for s in range(n)] for i in range(len(d['workers']))})
lt = d['lt']; print('lange Aufgaben: %d, zusammen %.1f s, längste %d ms | ' % (len(lt), sum(x[1] for x in lt) / 1000, max([x[1] for x in lt] or [0])) + ' '.join('%d:%d' % (a, b_) for a, b_ in lt)[:1200])
