# Laden der Seite ausmessen: CPU-Profil des Hauptfadens (Chrome-Profiler), lange Aufgaben (> 50 ms), Auslastung über die Zeit.
# Aufruf: python3 prof.py <index.html> <Drosselung> <Sekunden> <Ausgabe.json> [Breite] [Höhe]
import json, pathlib, sys, time
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src = sys.argv[1]; THR = float(sys.argv[2]); DUR = float(sys.argv[3]); out = sys.argv[4]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 984; H = int(sys.argv[6]) if len(sys.argv) > 6 else 1100
PAGE = pathlib.Path(src).resolve().as_uri()
import os
NOOP = os.environ.get('NOOP') == '1'
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    MOB = os.environ.get('MOB', '1') == '1'
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, color_scheme='dark', is_mobile=MOB, has_touch=MOB); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    cdp = ctx.new_cdp_session(pg)
    if THR > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
    if NOOP: pg.add_init_script("window.__SPY_NOOP = true;" + SPY_JS.read_text(encoding='utf8'))
    pg.add_init_script("""window.__lt = []; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) __lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch (e) {}
      window.__marks = {}; const _raf = window.requestAnimationFrame; let n = 0, last = 0; window.__frames = [];
      (function tick(t) { if (last) __frames.push(Math.round(t - last)); last = t; _raf(tick); })(0);""")
    cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 500}); cdp.send('Profiler.start')
    t0 = time.time(); pg.goto(PAGE, wait_until='commit')
    marks = {}
    def poll():
        try: return pg.evaluate("() => ({ rs: document.readyState, st: (document.getElementById('status') || {}).textContent || '', now: Math.round(performance.now()) })")
        except Exception as e: return {'rs': '?', 'st': '', 'now': -1}
    while time.time() - t0 < DUR:
        r = poll(); el = time.time() - t0
        if 'dcl' not in marks and r['rs'] in ('interactive', 'complete'): marks['dcl'] = round(el, 2)
        if 'load' not in marks and r['rs'] == 'complete': marks['load'] = round(el, 2)
        if 'voxel' not in marks and ('Voxel' in r['st'] or 'voxel' in r['st']): marks['voxel'] = round(el, 2); marks['status'] = r['st'][:80]
        time.sleep(0.25)
    prof = cdp.send('Profiler.stop')['profile']
    info = pg.evaluate("""() => ({ lt: window.__lt, frames: window.__frames, nav: (() => { const n = performance.getEntriesByType('navigation')[0]; return n ? { dcl: Math.round(n.domContentLoadedEventEnd), load: Math.round(n.loadEventEnd), interactive: Math.round(n.domInteractive) } : null; })(),
        paint: performance.getEntriesByType('paint').map((p) => [p.name, Math.round(p.startTime)]), status: (document.getElementById('status') || {}).textContent, mem: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null })""")
    json.dump(dict(profile=prof, info=info, marks=marks, errs=errs, thr=THR), open(out, 'w')); print('gespeichert', out, '| Marken', marks, '| nav', info['nav'], '| paint', info['paint'], '| Fehler', errs, '| Status', (info['status'] or '')[:70], '| Heap MB', info['mem'])
    b.close()
