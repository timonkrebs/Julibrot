# Zeitleiste des Hauptfadens beim Laden (Chrome-Tracing): Wohin geht die Zeit – HTML lesen, Skripte übersetzen/ausführen, Layout, Zeichnen?
# Aufruf: python3 trace.py <index.html> <Drosselung> <Sekunden> [Höhe]
import pathlib, sys, json, collections, os
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src, THR, DUR = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); H = int(sys.argv[4]) if len(sys.argv) > 4 else 760
PAGE = pathlib.Path(src).resolve().as_uri(); NOOP = os.environ.get('NOOP', '1') == '1'
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': H}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    if THR > 1: cdp.send('Emulation.setCPUThrottlingRate', {'rate': THR})
    if NOOP: pg.add_init_script("window.__SPY_NOOP = true;" + SPY_JS.read_text(encoding='utf8'))
    b.start_tracing(page=pg, categories=['devtools.timeline', 'v8', 'v8.execute', 'blink.user_timing', 'loading', 'disabled-by-default-devtools.timeline', 'disabled-by-default-v8.compile', 'latencyInfo'])
    pg.goto(PAGE, wait_until='commit'); pg.wait_for_timeout(int(DUR * 1000)); raw = b.stop_tracing(); b.close()
ev = json.loads(raw)['traceEvents']
# Hauptfaden des Renderers: der Faden mit den meisten ParseHTML/EvaluateScript-Ereignissen
cnt = collections.Counter((e['pid'], e['tid']) for e in ev if e.get('name') in ('ParseHTML', 'EvaluateScript', 'FunctionCall', 'Layout'))
(pid, tid), _ = cnt.most_common(1)[0]
X = sorted([e for e in ev if e.get('ph') == 'X' and e['pid'] == pid and e['tid'] == tid and 'dur' in e], key=lambda e: (e['ts'], -e['dur']))
t0 = min(e['ts'] for e in ev if e.get('name') == 'navigationStart' or e.get('name') == 'ResourceSendRequest') if any(e.get('name') in ('navigationStart', 'ResourceSendRequest') for e in ev) else X[0]['ts']
# Eigenzeit je Ereignisname (verschachtelt): Stapel durchlaufen
self_t = collections.Counter(); stack = []; tasks = []
def close(until):
    while stack and stack[-1]['end'] <= until:
        s = stack.pop(); self_t[s['name']] += s['dur'] - s['child']
        if stack: stack[-1]['child'] += s['dur']
        elif s['dur'] >= 50000: tasks.append(s)
for e in X:
    close(e['ts'])
    n = {'name': e['name'], 'ts': e['ts'], 'dur': e['dur'], 'end': e['ts'] + e['dur'], 'child': 0, 'kids': collections.Counter(), 'args': e.get('args', {})}
    for s in stack: s['kids'][e['name']] += 0
    if stack:
        # Zeit dem obersten Stapel-Element als Kind anrechnen (für die Übersicht der langen Aufgaben)
        stack[0]['kids'][e['name']] += e['dur'] if len(stack) == 1 else 0
    stack.append(n)
close(float('inf'))
tot = sum(self_t.values()); print('Hauptfaden: Ereignisse zusammen %.2f s (über %.0f s)' % (tot / 1e6, DUR))
for k, v in self_t.most_common(22): print('  %7.0f ms  %s' % (v / 1e3, k))
print('── Aufgaben ≥ 50 ms (Beginn nach Start, Dauer; was darin steckt) ──')
for s in tasks[:40]:
    kids = ', '.join('%s %.0f' % (k, v / 1e3) for k, v in s['kids'].most_common(5) if v > 3000)
    print('  %6.0f ms  %5.0f ms  %s  { %s }' % ((s['ts'] - t0) / 1e3, s['dur'] / 1e3, s['name'], kids))
# Skripte: Übersetzen und Ausführen je Skript (Zeile im Dokument)
print('── Skripte ──')
for e in X:
    if e['name'] in ('EvaluateScript', 'v8.compile') and e['dur'] > 3000:
        d = e.get('args', {}).get('data', {}); print('  %6.0f ms  %5.0f ms  %s  Zeile %s  %s' % ((e['ts'] - t0) / 1e3, e['dur'] / 1e3, e['name'], d.get('lineNumber'), str(d.get('url', ''))[-40:]))
for nm in ('firstPaint', 'firstContentfulPaint', 'largestContentfulPaint::Candidate', 'MarkDOMContent', 'MarkLoad'):
    es = [e for e in ev if e.get('name') == nm and e.get('pid') == pid]
    if es: print('  %s bei %.0f ms' % (nm, (es[-1]['ts'] - t0) / 1e3))
