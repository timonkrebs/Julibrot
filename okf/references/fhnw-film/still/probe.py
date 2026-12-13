# Probe: wie lange rechnet die Seite ein A4-Bild (7016 × 4960) eines Buchstabens? Teilbereich von 208 Zeilen durch die Mitte, hochgerechnet.
import sys, json, time, pathlib
sys.path.insert(0, '/home/claude/fhnw/render'); import vclip
from playwright.sync_api import sync_playwright
PAGE = '/home/claude/jb/v117/index.html'
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE)
    pg.click('button[data-letter="F"]'); pg.wait_for_timeout(2500)
    print('maxTex', pg.evaluate("() => { const g = window.__ffGL(); return g.getParameter(g.MAX_TEXTURE_SIZE); }"), 'Buchstabe', pg.evaluate("() => window.__ffDebug.letterShown()"))
    for smp, y0, y1 in ((16, 2400, 2608), (16, 600, 808)):
        pg.evaluate("([s, y0, y1]) => window.__ffDebug.exportStart({ size: [7016, 4960], samples: s, y0, y1 })", [smp, y0, y1]); t0 = time.time()
        while True:
            pg.wait_for_timeout(1000); info = pg.evaluate("() => window.__ffDebug.exportInfo()")
            if info and (info['done'] or info['error']): break
            if time.time() - t0 > 900: break
        print(smp, 'Durchgänge, Zeilen', y0, y1, '→ %.0f s' % (time.time() - t0), {k: info[k] for k in ('done', 'error', 'ms', 'grid', 'band', 'w', 'h', 'direct', 'bytes')}, flush=True)
    print(errs); br.close()
