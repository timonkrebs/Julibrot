# Sprung von ganz oben zum 3D-Viewer (Knopf in der Leiste): Was rechnet unterwegs los, wie ruckelt die Fahrt?
# Aufruf: python3 flug.py <index.html> [Drosselung] [Ziel in der Leiste: jx, bx, ta, kq, sf, vx]
import pathlib, sys, json
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src = sys.argv[1]; THR = float(sys.argv[2]) if len(sys.argv) > 2 else 4; TGT = sys.argv[3] if len(sys.argv) > 3 else 'vx'
SPY = SPY_JS.read_text(encoding='utf8')
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': 760}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:160])); cdp = ctx.new_cdp_session(pg)
    if THR > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
    pg.add_init_script('window.__SPY_NOOP = true;' + SPY + """window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) __lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true });
      window.__fr = []; (function tick(t) { __fr.push([Math.round(t), Math.round(scrollY)]); requestAnimationFrame(tick); })(0);""")
    pg.goto(pathlib.Path(src).resolve().as_uri() + '#lang=de'); pg.wait_for_timeout(5000)
    t0 = pg.evaluate("performance.now()"); pg.evaluate("(t) => document.querySelector('[data-toc=\"' + t + '\"]').click()", TGT); pg.wait_for_timeout(9000)
    d = pg.evaluate("() => ({ lt: __lt, fr: __fr, put: __spyDump().putpx, workers: __spyDump().workers, status: document.getElementById('status').textContent, y: scrollY })"); b.close()
lt = [(a - t0, dur) for a, dur in d['lt'] if a >= t0 - 5]; fr = [(t - t0, y) for t, y in d['fr'] if t >= t0 - 20]
end = next((t for (t, y), (t2, y2) in zip(fr, fr[8:]) if y == y2 and y > 100), fr[-1][0]); gaps = [(fr[i + 1][0] - fr[i][0], fr[i][0]) for i in range(len(fr) - 1) if fr[i][0] < end + 50]
print('Fahrt: %d px in %.2f s | Bilder während der Fahrt: %d, längste Pause zwischen zwei Bildern %d ms, Pausen > 50 ms: %d, > 100 ms: %d' % (d['y'], end / 1000, len(gaps), max(g for g, _ in gaps), sum(1 for g, _ in gaps if g > 50), sum(1 for g, _ in gaps if g > 100)))
print('lange Aufgaben ab dem Tippen (Beginn ms: Dauer ms):', ' '.join('%d:%d' % (a, dur) for a, dur in lt)[:700])
print('  davon während der Fahrt: %d, zusammen %d ms | in den 9 s danach insgesamt: %d, zusammen %d ms' % (sum(1 for a, _ in lt if a < end), sum(dur for a, dur in lt if a < end), len(lt), sum(dur for _, dur in lt)))
import collections; c = collections.Counter()
for k, v in d['put'].items(): c[k.rsplit(':', 1)[0]] += v / 1e6
print('putImageData gesamt (Megapixel):', {k: round(v, 1) for k, v in c.items()}, '| Worker gestartet:', len(d['workers']), '| Status:', d['status'], '| Fehler:', errs)
