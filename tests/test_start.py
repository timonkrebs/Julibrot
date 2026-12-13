# Prüfungen zum Start der Abschnitte: Jeder Abschnitt ruht, solange er nicht zu sehen ist, und rechnet, sobald man bei ihm ankommt.
# Aufruf: python3 tests/test_start.py [Szenen …]   Szenen A–L laufen ohne Angabe alle; R (echtes Zeichnen bis zum fertigen Bild) nur auf Zuruf.
# Braucht: playwright (mit Chromium), numpy, opencv-python. Bildschirmfotos landen in tests/out/.
import pathlib, sys, json, time
from playwright.sync_api import sync_playwright
ONLY = set(sys.argv[1:]); HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
PAGE = (ROOT / 'index.html').as_uri() + '#lang=de'; SPY = (ROOT / 'tools' / 'spy.js').read_text(encoding='utf8')
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
res = []
def ok(name, cond, info=''):
    res.append((name, bool(cond))); print(('  ✓ ' if cond else '  ✗ FEHLER ') + name + (' — ' + str(info) if info != '' else ''), flush=True)
def page(b, w, h, mobile=False, dpr=1, test=None, noop=False, thr=1):
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, color_scheme='dark', is_mobile=mobile, has_touch=mobile); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append('console: ' + m.text[:160]) if m.type == 'error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)
    init = ("window.__FF_TEST = " + json.dumps(test) + "; localStorage.removeItem('fractal-forge-letters');" if test is not None else '') + ('window.__SPY_NOOP = %s;' % ('true' if noop else 'false')) + SPY
    pg.add_init_script(init)
    if thr > 1: ctx.new_cdp_session(pg).send('Emulation.setCPUThrottlingRate', {'rate': thr})
    pg.goto(PAGE); return ctx, pg, errs
status = lambda pg: pg.evaluate("document.getElementById('status').textContent")
vdraws = lambda pg: pg.evaluate("(() => { const d = __spyDump(); const i = d.ctx.findIndex((c) => c.name.startsWith('view@')); let n = 0; for (const k in d.draws) if (k.startsWith(i + ':')) n += d.draws[k]; return n; })()")
def bright(pg, sel):                                     # mittlere Helligkeit eines Elements im Bildschirmfoto (0 … 255)
    import numpy as np, cv2
    png = pg.locator(sel).first.screenshot(); im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR); return float(im.mean()), float(im.std())
T_SMALL = {'state': {'grid': 56, 'gridAuto': False}, 'maxAccum': 1, 'rest': True}
with sync_playwright() as pw:
    b = pw.chromium.launch(args=ARGS)
    if not ONLY or 'A' in ONLY:
        print('A  Viewer ruht beim Laden, startet beim Hinscrollen, Export läuft ausser Sicht weiter (breit 984 × 760, echte Zeichenaufrufe)')
        ctx, pg, errs = page(b, 984, 760, test=T_SMALL); pg.wait_for_timeout(3500)
        ok('beim Laden: Status unverändert «Starte …»', status(pg) == 'Starte …', status(pg)); ok('beim Laden: kein Zeichenaufruf des Viewers', vdraws(pg) == 0, vdraws(pg))
        ok('beim Laden: kein Volumen', pg.evaluate("__ffDebug.grid().cur") is None)
        pg.evaluate("document.querySelector('.app').scrollIntoView()"); t0 = time.time(); pg.wait_for_function("window.__ffReady === true", timeout=240000)
        ok('nach dem Hinscrollen: fertig gerechnet', 'Voxel' in status(pg), '%s nach %.1f s' % (status(pg), time.time() - t0))
        m, sd = bright(pg, '#view'); ok('Bild steht (nicht schwarz, mit Zeichnung)', m > 4 and sd > 8, 'Mittel %.1f, Streuung %.1f' % (m, sd)); pg.locator('#view').screenshot(path=str(OUT / 't_view.png'))
        # weg scrollen, etwas ändern: ruht; zurück: rechnet weiter
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(600); n0 = vdraws(pg)
        pg.evaluate("document.querySelector('button[data-letter=\"H\"]').click()"); pg.wait_for_timeout(1500)
        ok('ausser Sicht: neue Form (Buchstabe H) löst kein Rechnen aus', vdraws(pg) == n0 and pg.evaluate("window.__ffReady") is False and pg.evaluate('scrollY') == 0, 'Zeichenaufrufe +%d, bereit %s' % (vdraws(pg) - n0, pg.evaluate("window.__ffReady")))
        pg.evaluate("document.querySelector('.app').scrollIntoView()"); pg.wait_for_function("window.__ffReady === true", timeout=240000); ok('zurück in Sicht: rechnet die neue Form bis fertig', vdraws(pg) > n0 and pg.evaluate('__ffDebug.letterShown()') == 'H', '+%d Zeichenaufrufe, gezeigt: %s, Status «%s»' % (vdraws(pg) - n0, pg.evaluate('__ffDebug.letterShown()'), status(pg)))
        # Standbild-Export starten, sofort nach oben scrollen
        pg.evaluate("__ffDebug.exportStart({ size: [480, 300], samples: 2 })"); pg.evaluate("window.scrollTo(0, 0)"); t0 = time.time(); info = None
        while time.time() - t0 < 180:
            pg.wait_for_timeout(500); info = pg.evaluate("__ffDebug.exportInfo()")
            if info and (info.get('error') or (info.get('done') and info.get('bytes', 0) > 0)): break
        ok('Standbild-Export läuft ausser Sicht zu Ende', bool(info and info.get('done') and info.get('bytes', 0) > 0 and not info.get('error')), {k: (info or {}).get(k) for k in ('w', 'h', 'bytes', 'done', 'error')} | {'s': round(time.time() - t0, 1), 'scrollY': pg.evaluate('scrollY')})
        pg.evaluate("(() => { const b = document.querySelector('#export-close, [data-export-close]'); if (b) b.click(); })()")
        # Video (2 Bilder) ausser Sicht
        pg.evaluate("document.querySelector('.app').scrollIntoView()"); pg.wait_for_timeout(400)
        pg.evaluate("(() => { const D = __ffDebug; D.videoKey('a'); D.state.morph = (D.state.morph || 0) + 3; D.videoKey('b'); D.videoStart({ seconds: 2 / 30, samples: 1, size: [320, 180] }); })()"); pg.evaluate("window.scrollTo(0, 0)"); t0 = time.time(); vi = None
        while time.time() - t0 < 240:
            pg.wait_for_timeout(500); vi = pg.evaluate("__ffDebug.videoInfo()")
            if vi and (vi.get('error') or vi.get('done') or vi.get('mp4')): break
        ok('Video-Export läuft ausser Sicht zu Ende', bool(vi and (vi.get('done') or vi.get('mp4')) and not vi.get('error')), {k: (vi or {}).get(k) for k in ('done', 'error', 'phase', 'frames')} | {'s': round(time.time() - t0, 1)})
        ok('A: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'B' in ONLY:
        print('B  Schmal (400 × 800, Handy): Regler unter dem Bild – der Viewer rechnet, solange Bild ODER Regler zu sehen sind')
        ctx, pg, errs = page(b, 400, 800, mobile=True, dpr=1, test=T_SMALL); pg.wait_for_timeout(3000)
        ok('beim Laden: ruht', status(pg) == 'Starte …' and vdraws(pg) == 0, status(pg))
        pg.evaluate("document.getElementById('h-export').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(300)
        r = pg.evaluate("(() => { const s = document.getElementById('stage').getBoundingClientRect(), a = document.querySelector('.app').getBoundingClientRect(); return { stageBottom: Math.round(s.bottom), appTop: Math.round(a.top), appBottom: Math.round(a.bottom), ih: innerHeight }; })()")
        ok('Lage: Bild oberhalb des Bildschirms, Regler sichtbar', r['stageBottom'] < 0 and r['appBottom'] > 0, r)
        pg.wait_for_function("window.__ffReady === true", timeout=240000); ok('Viewer rechnet, obwohl nur die Regler zu sehen sind', 'Voxel' in status(pg), status(pg))
        n0 = vdraws(pg); pg.click('button[data-letter="N"]'); pg.wait_for_timeout(600); r2 = pg.evaluate("(() => { const s = document.getElementById('stage').getBoundingClientRect(); return [Math.round(s.top), Math.round(s.bottom), innerHeight]; })()"); pg.wait_for_function("window.__ffReady === true", timeout=240000)
        ok('Änderung (Buchstabe N) wird gerechnet, auch wenn das Bild selbst nicht zu sehen ist', vdraws(pg) > n0 and pg.evaluate('__ffDebug.letterShown()') == 'N', '+%d Zeichenaufrufe; Bild oben/unten %s' % (vdraws(pg) - n0, r2)); ok('B: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'C' in ONLY:
        print('C  Knospen: nichts beim Laden, alles beim Erscheinen; Grössenänderung ausser Sicht wird nachgeholt (ohne Test-Schalter, 984 × 760)')
        ctx, pg, errs = page(b, 984, 760); pg.wait_for_timeout(3500)
        kq = """(() => [...document.querySelectorAll('#kq canvas.img')].map((c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let s = 0; for (let i = 0; i < d.length; i += 4 * 61) s += d[i] + d[i + 1] + d[i + 2]; const r = c.getBoundingClientRect(); return [c.width, c.height, s, Math.round(r.width)]; }))()"""
        puts = lambda: pg.evaluate("(() => { const d = __spyDump(); let n = 0; for (const k in d.putpx) if (k.startsWith('img@kq')) n += d.putpx[k]; return Math.round(n / 1e4) / 100; })()")
        v = pg.evaluate(kq); ok('beim Laden: Knospen-Bilder nicht gerechnet', all(c[2] == 0 for c in v) and puts() == 0, v)
        pg.evaluate("document.getElementById('kq').scrollIntoView()"); pg.wait_for_timeout(4000); v = pg.evaluate(kq)
        ok('beim Erscheinen: beide Bilder gerechnet', len(v) == 2 and all(c[2] > 0 and abs(c[0] - c[3]) <= 6 for c in v), v); p1 = puts()
        m, sd = bright(pg, '#kq .kq-panels'); ok('Knospen-Bilder sichtbar', sd > 10, 'Streuung %.1f' % sd); pg.locator('#kq .kq-panels').screenshot(path=str(OUT / 't_kq.png'))
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(400); pg.set_viewport_size({'width': 720, 'height': 760}); pg.wait_for_timeout(900)
        ok('Grösse ausser Sicht geändert: nichts gerechnet', puts() == p1, '%.2f → %.2f Megapixel' % (p1, puts()))
        pg.evaluate("document.getElementById('kq').scrollIntoView()"); pg.wait_for_timeout(4000); v2 = pg.evaluate(kq)
        ok('wieder in Sicht: in neuer Grösse gerechnet', all(c[2] > 0 and abs(c[0] - c[3]) <= 6 for c in v2) and v2[0][0] != v[0][0] and puts() > p1, v2); ok('C: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'D' in ONLY:
        print('D  Wie am Handy (Touch, 984 × 760, 2×, ohne Test-Schalter; Zeichenaufrufe gezählt, nicht ausgeführt; Rechner 4× gebremst)')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=2, noop=True, thr=4); pg.wait_for_timeout(4000)
        ok('beim Laden: Viewer ruht', status(pg) == 'Starte …' and vdraws(pg) == 0, '%s, %d Zeichenaufrufe' % (status(pg), vdraws(pg)))
        pg.click('[data-toc="vx"]'); t0 = time.time(); pg.wait_for_function("/Voxel/.test(document.getElementById('status').textContent)", timeout=60000); t1 = time.time() - t0
        ok('Knopf «3D-Viewer»: erstes Bild (Vorschau) kommt', True, '%.1f s nach dem Tippen (4× gebremst, inkl. Fahrt), Status «%s»' % (t1, status(pg)))
        pg.wait_for_timeout(700); mid = status(pg); pg.evaluate("window.scrollTo({ top: 0, behavior: 'instant' })"); pg.wait_for_timeout(1200); n0 = vdraws(pg); pg.wait_for_timeout(2500); n1 = vdraws(pg); st = status(pg)
        ok('mitten im Rechnen weggescrollt: Viewer hält an', n1 == n0 and pg.evaluate("window.__ffReady") is False, 'Status «%s» → «%s», Zeichenaufrufe in 2.5 s: %d' % (mid, st, n1 - n0))
        pg.click('[data-toc="vx"]'); pg.wait_for_function("window.__ffReady === true", timeout=120000); ok('zurück: rechnet zu Ende', '%' not in status(pg) and 'Voxel' in status(pg), status(pg))
        ok('D: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'E' in ONLY:
        print('E  Werkzeuge und Übergaben: mit Test-Schalter (ohne rest) rechnet der Viewer wie bisher sofort; «Im 3D-Viewer zeigen» aus Staub und Faden')
        ctx, pg, errs = page(b, 1280, 800, test={'state': {'grid': 56, 'gridAuto': False}, 'maxAccum': 1}); pg.wait_for_function("/Voxel/.test(document.getElementById('status').textContent)", timeout=240000)
        ok('Test-Schalter ohne rest: Viewer rechnet ohne Scrollen (Render-Skripte laufen weiter)', pg.evaluate('scrollY') == 0, status(pg)); ctx.close()
        ctx, pg, errs = page(b, 984, 760, test=T_SMALL); pg.wait_for_timeout(2500); pg.evaluate("document.getElementById('sf').scrollIntoView()"); pg.wait_for_timeout(2500)
        vis = pg.evaluate("(() => { const g = document.getElementById('sf-go'); return g && !g.hidden; })()"); pg.evaluate("document.getElementById('sf-go').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(300); pg.click('#sf-go'); pg.wait_for_timeout(1500)
        pg.wait_for_function("window.__ffReady === true", timeout=240000); r = pg.evaluate("(() => { const a = document.querySelector('.app').getBoundingClientRect(); return [Math.round(a.top), innerHeight]; })()")
        ok('«Im 3D-Viewer zeigen»: springt hin, Viewer rechnet die übergebene Ansicht', vis and 0 <= r[0] < r[1] and 'Voxel' in status(pg), 'Knopf sichtbar %s, .app oben bei %d px, Status «%s»' % (vis, r[0], status(pg)))
        ok('E: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'F' in ONLY:
        print('F  Staub und Faden: Bild-Schleife schläft ausser Sicht, läuft und spielt ab, wenn der Abschnitt zu sehen ist (984 × 760)')
        ctx = b.new_context(viewport={'width': 984, 'height': 760}, color_scheme='dark'); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script("window.__ticks = 0; const R = window.requestAnimationFrame; window.requestAnimationFrame = function (f) { if (f && f.name === 'tick') window.__ticks++; return R.call(window, f); };")
        pg.goto(PAGE); pg.wait_for_timeout(3000); a = pg.evaluate('__ticks'); pg.wait_for_timeout(1500); a2 = pg.evaluate('__ticks')
        ok('oben, Abschnitt nicht zu sehen: Schleife steht', a2 == a and a <= 3, '%d → %d Aufrufe in 1.5 s' % (a, a2))
        pg.evaluate("document.getElementById('sf').scrollIntoView()"); pg.wait_for_timeout(2500); c = pg.evaluate('__ticks'); ok('Abschnitt zu sehen: Schleife läuft', c > a2 + 30, '+%d Aufrufe in 2.5 s' % (c - a2))
        m, sd = bright(pg, '#sf-j'); ok('Bilder gezeichnet', sd > 5, 'Streuung %.1f' % sd)
        v0 = pg.evaluate("document.getElementById('sf-t').value"); pg.evaluate("document.getElementById('sf-play').scrollIntoView({ block: 'center' })"); pg.click('#sf-play'); pg.wait_for_timeout(1800); v1 = pg.evaluate("document.getElementById('sf-t').value")
        ok('Abspielen bewegt den Regler', v0 != v1, '%s → %s' % (v0, v1)); pg.locator('#sf .sf-grid').screenshot(path=str(OUT / 't_sf.png'))
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(800); d0 = pg.evaluate('__ticks'); pg.wait_for_timeout(1500); d1 = pg.evaluate('__ticks'); ok('wieder ausser Sicht: Schleife steht', d1 == d0, '%d → %d' % (d0, d1))
        pg.evaluate("document.getElementById('sf').scrollIntoView()"); pg.wait_for_timeout(1500); v2 = pg.evaluate("document.getElementById('sf-t').value"); ok('zurück: spielt weiter', pg.evaluate('__ticks') > d1 + 20 and v2 != v1, 'Regler %s → %s' % (v1, v2))
        ok('F: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'G' in ONLY:
        print('G  Grafik-Kontext geht verloren und kommt wieder: Viewer rechnet neu (Staub-Feld entsteht dabei neu)')
        ctx, pg, errs = page(b, 984, 760, test=T_SMALL); pg.wait_for_timeout(1500); pg.evaluate("document.querySelector('.app').scrollIntoView()"); pg.wait_for_function("window.__ffReady === true", timeout=240000); m0, sd0 = bright(pg, '#view')
        pg.evaluate("(() => { const gl = __ffGL(), e = gl.getExtension('WEBGL_lose_context'); window.__lose = e; e.loseContext(); setTimeout(() => e.restoreContext(), 400); })()"); pg.wait_for_timeout(1500)
        pg.wait_for_function("window.__ffReady === true", timeout=240000); m1, sd1 = bright(pg, '#view')
        ok('nach Verlust und Rückkehr: gleiches Bild wie vorher', abs(m1 - m0) < 2 and abs(sd1 - sd0) < 2 and 'Voxel' in status(pg), 'Mittel %.1f → %.1f, Streuung %.1f → %.1f, Status «%s»' % (m0, m1, sd0, sd1, status(pg)))
        errs2 = [e for e in errs if 'CONTEXT_LOST' not in e and 'context lost' not in e.lower()]; ok('G: keine Fehler', not errs2, errs2[:3]); ctx.close()
    if not ONLY or 'H' in ONLY:
        print('H  Beim Scrollen nur Vorschau: Das Feine beginnt erst, wenn die Seite steht (Touch, 984 × 760, Zeichenaufrufe gezählt, nicht ausgeführt)')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=2, noop=True); pg.wait_for_timeout(3000)
        pg.evaluate("document.querySelector('.app').scrollIntoView(); window.__wig = setInterval(() => window.scrollBy(0, (window.__k = -(window.__k || 1)) * 2), 40);"); pg.wait_for_timeout(1500)
        n_a = vdraws(pg); pg.wait_for_timeout(1500); n_h = vdraws(pg); st_h = status(pg); rdy = pg.evaluate('window.__ffReady'); pg.evaluate("clearInterval(window.__wig)"); pg.wait_for_function("window.__ffReady === true", timeout=120000); n_e = vdraws(pg)
        ok('während des Scrollens: Vorschau steht, das Feine wartet', st_h.startswith('Vorschau') and rdy is False and n_h == n_a and n_e > n_h + 100, 'Status «%s»; Zeichenaufrufe: %d in den ersten 1.5 s (Vorschau), +%d in den nächsten 1.5 s, +%d nach dem Stillstand' % (st_h, n_a, n_h - n_a, n_e - n_h))
        ok('nach dem Scrollen: rechnet zu Ende', 'Voxel' in status(pg) and '%' not in status(pg) and 'Vorschau' not in status(pg), status(pg)); ok('H: keine Fehler', not errs, errs[:3]); ctx.close()
    if 'R' in ONLY:
        print('R  Echter Ablauf ohne Test-Schalter, echte Zeichenaufrufe (Touch, 984 × 760, 1×): laden, zum Viewer, fertig rechnen lassen')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=1); pg.wait_for_timeout(4000)
        ok('beim Laden: Viewer ruht', status(pg) == 'Starte …' and vdraws(pg) == 0, status(pg)); m, sd = bright(pg, '#jx .jx-panels, #jx'); ok('2D-Ebenen oben sind gezeichnet', sd > 10, 'Streuung %.1f' % sd)
        pg.click('[data-toc="vx"]'); t0 = time.time(); pg.wait_for_function("/Voxel/.test(document.getElementById('status').textContent)", timeout=120000); t1 = time.time() - t0; s1 = status(pg)
        last = ''; done = False
        while time.time() - t0 < 900:
            pg.wait_for_timeout(5000); st = status(pg)
            if st != last: print('     %4.0f s: %s' % (time.time() - t0, st), flush=True); last = st
            if pg.evaluate('window.__ffReady') is True: done = True; break
        m, sd = bright(pg, '#view'); pg.locator('#view').screenshot(path=str(OUT / 't_view_real.png'))
        ok('Viewer rechnet nach dem Sprung zu Ende', done and 'Voxel' in status(pg), 'erstes Bild nach %.1f s («%s»), fertig nach %.0f s: «%s»' % (t1, s1, time.time() - t0, status(pg)))
        ok('Bild steht', m > 4 and sd > 8, 'Mittel %.1f, Streuung %.1f' % (m, sd)); ok('R: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'I' in ONLY:
        print('I  Sprung quer über die Seite (Knopf «3D-Viewer»): unterwegs legt kein Abschnitt los; jeder beginnt, wenn man bei ihm anhält (Touch, 984 × 760, ohne Test-Schalter)')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=2, noop=True); pg.wait_for_timeout(3500)
        info = """(() => { const d = __spyDump(); const px = (n) => { let s = 0; for (const k in d.putpx) if (k.startsWith(n)) s += d.putpx[k]; return Math.round(s / 1e5) / 10; };
                  return { kq: [...document.querySelectorAll('#kq canvas.img')].map((c) => c.width), ta: [...document.querySelectorAll('.ta-panels canvas.img')].map((c) => c.width), kqPx: px('img@kq'), taPx: px('img@bx'), workers: d.workers.length, y: Math.round(scrollY), st: document.getElementById('status').textContent }; })()"""
        pg.click('[data-toc="vx"]'); pg.wait_for_function("window.__ffReady === true", timeout=120000); pg.wait_for_timeout(1200); r = pg.evaluate(info)
        ok('nach dem Sprung: Viewer fertig, Knospen/Trap/Labor nicht angeworfen', 'Voxel' in r['st'] and r['kqPx'] == 0 and r['taPx'] == 0 and r['workers'] == 0, r)
        pg.evaluate("document.getElementById('kq').scrollIntoView()"); pg.wait_for_timeout(2500); r = pg.evaluate(info); ok('bei den Knospen angehalten: sie rechnen', r['kqPx'] > 0 and all(w > 300 for w in r['kq']), {k: r[k] for k in ('kq', 'kqPx')})
        pg.evaluate("document.querySelector('.ta-panels').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(2500); r = pg.evaluate(info); ok('bei Trap und Anziehung angehalten: rechnet; das Labor darüber läuft an', r['taPx'] > 0 and r['workers'] >= 1, {k: r[k] for k in ('ta', 'taPx', 'workers')})
        ok('I: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'J' in ONLY:
        print('J  Scharfe Bilder pausieren ausser Sicht und rechnen beim Wiedersehen weiter (Knospen; Trap und Anziehung), Rechner 4× gebremst')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=2, noop=True, thr=4); pg.wait_for_timeout(4000)
        px = lambda n: pg.evaluate("(n) => { const d = __spyDump(); let s = 0; for (const k in d.putpx) if (k.startsWith(n)) s += d.putpx[k]; return Math.round(s / 1e4) / 100; }", n)
        for name, sel, key in (('Knospen', '#kq', 'img@kq'), ('Trap und Anziehung', '.ta-panels', 'img@bx')):
            pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel); pg.wait_for_timeout(1300); a = px(key)
            pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(700); b0 = px(key); pg.wait_for_timeout(2000); b1 = px(key)
            ok(name + ': mitten im scharfen Bild weggescrollt – Rechnung hält an', a > 0 and b1 == b0, 'Megapixel: %.2f nach 1.3 s im Bild, %.2f → %.2f in 2 s ausser Sicht' % (a, b0, b1))
            pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel); pg.wait_for_timeout(1200); c0 = px(key)
            for _ in range(40):
                pg.wait_for_timeout(1000); c1 = px(key)
                if c1 == c0: break
                c0 = c1
            ok(name + ': zurück im Bild – rechnet weiter und wird fertig', c1 > b1, 'Megapixel %.2f → %.2f' % (b1, c1))
            m, sd = bright(pg, sel); ok(name + ': Bilder vollständig gezeichnet', sd > 10, 'Streuung %.1f' % sd); pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(400)
        ok('J: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'K' in ONLY:
        print('K  Langsames Scrollen (600 px/s) in die Knospen hinein: Der Abschnitt beginnt schon während des Scrollens (kein leeres Bild bis zum Stillstand)')
        ctx, pg, errs = page(b, 984, 760, mobile=True, dpr=2, noop=True); pg.wait_for_timeout(3000)
        y = pg.evaluate("Math.round(document.getElementById('kq').getBoundingClientRect().top + scrollY)"); pg.evaluate("(y) => window.scrollTo(0, y - 900)", y); pg.wait_for_timeout(600)
        pg.evaluate("window.__slow = setInterval(() => window.scrollBy(0, 10), 16)"); pg.wait_for_timeout(1800)
        r = pg.evaluate("({ w: [...document.querySelectorAll('#kq canvas.img')].map((c) => c.width), moving: true, y: Math.round(scrollY) })"); pg.evaluate("clearInterval(window.__slow)")
        ok('Knospen rechnen, während die Seite langsam weiter scrollt', all(w > 300 for w in r['w']), r); ok('K: keine Fehler', not errs, errs[:3]); ctx.close()
    if not ONLY or 'L' in ONLY:
        print('L  Vollbild des Viewers: rechnet weiter, was auch immer der Beobachter meldet (984 × 760)')
        ctx, pg, errs = page(b, 984, 760, test=T_SMALL); pg.wait_for_timeout(1500); pg.evaluate("document.querySelector('.app').scrollIntoView()"); pg.wait_for_function("window.__ffReady === true", timeout=240000)
        en = pg.evaluate("document.fullscreenEnabled && !document.getElementById('btn-full').hidden")
        if en:
            pg.click('#btn-full'); pg.wait_for_timeout(1200); fs = pg.evaluate("document.fullscreenElement === document.getElementById('stage')"); pg.wait_for_function("window.__ffReady === true", timeout=240000)
            n0 = vdraws(pg); pg.evaluate("document.querySelector('button[data-letter=\"W\"]').click()"); pg.wait_for_timeout(500); pg.wait_for_function("window.__ffReady === true", timeout=240000)
            ok('im Vollbild: neue Form wird gerechnet', fs and vdraws(pg) > n0 and pg.evaluate('__ffDebug.letterShown()') == 'W', 'Vollbild %s, +%d Zeichenaufrufe, Status «%s»' % (fs, vdraws(pg) - n0, status(pg)))
            # künstlich: Beobachter meldet «nicht zu sehen» – im Vollbild darf das nichts anhalten
            n1 = vdraws(pg); pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('button[data-letter=\"F\"]').click()"); pg.wait_for_timeout(500); pg.wait_for_function("window.__ffReady === true", timeout=240000)
            ok('im Vollbild, Seite dahinter weggescrollt: rechnet trotzdem', vdraws(pg) > n1 and pg.evaluate('__ffDebug.letterShown()') == 'F', '+%d Zeichenaufrufe, scrollY %d' % (vdraws(pg) - n1, pg.evaluate('scrollY')))
            pg.evaluate("document.exitFullscreen()"); pg.wait_for_timeout(600)
        else: ok('Vollbild in dieser Prüfumgebung nicht verfügbar (übersprungen)', True)
        ok('L: keine Fehler', not errs, errs[:3]); ctx.close()
    b.close()
bad = [n for n, c in res if not c]; print('\n%d von %d Prüfungen bestanden' % (len(res) - len(bad), len(res)), '| FEHLER: ' + '; '.join(bad) if bad else '')
sys.exit(1 if bad else 0)
