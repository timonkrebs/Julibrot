# Sprung zum 3D-Viewer als Zeitleiste (Chrome-Tracing): die Aufgaben ab 50 ms während der Fahrt und was in ihnen steckt.
# Aufruf: python3 flugtrace.py <index.html> [Drosselung]
import pathlib, sys, json, collections
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src = sys.argv[1]; THR = float(sys.argv[2]) if len(sys.argv) > 2 else 4
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': 760}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
    if THR > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
    pg.add_init_script("window.__SPY_NOOP = true;" + SPY_JS.read_text(encoding='utf8')); pg.goto(pathlib.Path(src).resolve().as_uri() + '#lang=de'); pg.wait_for_timeout(5000)
    b.start_tracing(page=pg, categories=['devtools.timeline', 'v8.execute', 'disabled-by-default-devtools.timeline', 'disabled-by-default-v8.cpu_profiler'])
    pg.evaluate("document.querySelector('[data-toc=\"vx\"]').click()"); pg.wait_for_timeout(3500); raw = b.stop_tracing(); b.close()
ev = json.loads(raw)['traceEvents']; cnt = collections.Counter((e['pid'], e['tid']) for e in ev if e.get('name') in ('FunctionCall', 'Layout', 'FireAnimationFrame', 'UpdateLayoutTree', 'EventDispatch'))
(pid, tid), _ = cnt.most_common(1)[0]; X = sorted([e for e in ev if e.get('ph') == 'X' and e['pid'] == pid and e['tid'] == tid and 'dur' in e], key=lambda e: (e['ts'], -e['dur'])); t0 = X[0]['ts']
top = [e for e in X if e['name'] == 'RunTask' and e['dur'] >= 50000]
for T in top[:14]:
    kids = [e for e in X if e['ts'] >= T['ts'] and e['ts'] + e['dur'] <= T['ts'] + T['dur'] and e is not T and e['dur'] > 8000]
    desc = []
    for k in kids[:9]:
        d = k.get('args', {}).get('data', {}) or {}; fn = d.get('functionName') or d.get('type') or ''; ln = d.get('lineNumber'); desc.append('%s%s %.0f' % (k['name'], ('(' + str(fn) + (':' + str(ln) if ln else '') + ')') if fn or ln else '', k['dur'] / 1e3))
    print('%5.0f ms  %4.0f ms  %s' % ((T['ts'] - t0) / 1e3, T['dur'] / 1e3, ' | '.join(desc)[:330]))
