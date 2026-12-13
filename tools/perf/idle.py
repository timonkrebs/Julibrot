# Was läuft nach dem Laden weiter, wenn man oben stehen bleibt? rAF-Aufrufe je Funktion, laufende CSS-Animationen, Timer.
# Aufruf: python3 idle.py <index.html> [Höhe] [CSS-Selektor, zu dem vorher gescrollt wird]
import pathlib, sys, json, os
from playwright.sync_api import sync_playwright
SPY_JS = pathlib.Path(__file__).resolve().parents[1] / 'spy.js'   # tools/spy.js
src = sys.argv[1]; H = int(sys.argv[2]) if len(sys.argv) > 2 else 760; Y = sys.argv[3] if len(sys.argv) > 3 else None
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': H}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True); pg = ctx.new_page()
    pg.add_init_script("window.__SPY_NOOP = true;" + SPY_JS.read_text(encoding='utf8') + """
      window.__raf = {}; window.__tm = {}; const R = window.requestAnimationFrame; window.requestAnimationFrame = function (f) { const sec = Math.floor(performance.now() / 1000), k = (f.name || '(anonym)') + '@' + ((new Error().stack || '').split('\\n')[2] || '').replace(/.*index\\.html/, '').replace(/\\)$/, ''); const e = __raf[k] || (__raf[k] = {}); e[sec] = (e[sec] || 0) + 1; return R.call(window, f); };
      const T = window.setTimeout; window.setTimeout = function (f, ms, ...a) { const sec = Math.floor(performance.now() / 1000), k = ((f && f.name) || '(anonym)') + '/' + Math.round(ms || 0) + '@' + ((new Error().stack || '').split('\\n')[2] || '').replace(/.*index\\.html/, '').replace(/\\)$/, ''); const e = __tm[k] || (__tm[k] = {}); e[sec] = (e[sec] || 0) + 1; return T.call(window, f, ms, ...a); };
      const I = window.setInterval; window.__iv = []; window.setInterval = function (f, ms, ...a) { __iv.push([Math.round(ms), ((new Error().stack || '').split('\\n')[2] || '').replace(/.*index\\.html/, '')]); return I.call(window, f, ms, ...a); };""")
    pg.goto(pathlib.Path(src).resolve().as_uri() + '#lang=de'); pg.wait_for_timeout(2500)
    if Y: pg.evaluate("(sel) => document.querySelector(sel).scrollIntoView()", Y); pg.wait_for_timeout(1500)
    pg.wait_for_timeout(8000)
    d = pg.evaluate("""() => ({ raf: __raf, tm: __tm, iv: __iv, y: scrollY, anims: document.getAnimations().map((a) => { const e = a.effect && a.effect.target; const r = e ? e.getBoundingClientRect() : null; return [(a.animationName || a.transitionProperty || a.constructor.name), a.playState, e ? (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + '.' + String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).split(' ')[0]) : '?', r ? Math.round(r.top + scrollY) : -1, a.effect && a.effect.getKeyframes ? Object.keys(a.effect.getKeyframes()[0] || {}).filter((k) => !['offset', 'easing', 'composite', 'computedOffset'].includes(k)).join(',') : '']; }) })""")
    b.close()
print('scrollY', d['y'])
def show(tab, title, lo):
    print(title)
    for k, v in sorted(tab.items(), key=lambda kv: -sum(kv[1].values())):
        late = sum(n for s, n in v.items() if int(s) >= lo)
        print('   %5d gesamt, %4d nach %d s  %s' % (sum(v.values()), late, lo, k[:110]))
show(d['raf'], 'requestAnimationFrame je Aufrufer:', 5); show(d['tm'], 'setTimeout je Aufrufer:', 5); print('setInterval:', d['iv'])
import collections
c = collections.Counter((a[0], a[1], a[2], a[4]) for a in d['anims']); print('laufende Animationen (Name, Zustand, Element, Eigenschaften): Anzahl')
for k, n in c.most_common(20): print('   ', n, k, 'bei y =', sorted(set(a[3] for a in d['anims'] if (a[0], a[1], a[2], a[4]) == k))[:6])
