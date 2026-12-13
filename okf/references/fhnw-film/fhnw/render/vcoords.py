# Probe: Achsen-SVG der Seite für einen Buchstaben abgreifen (Vergleich mit dem Nachbau)
import json, sys, pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 1280, 'height': 800})
    pg.add_init_script("window.__FF_TEST = {state: {grid: 64, gridAuto: false}, maxAccum: 1}; localStorage.removeItem('fractal-forge-letters');")
    pg.goto(pathlib.Path('/home/claude/jb/v117/index.html').resolve().as_uri() + '#lang=de')
    pg.wait_for_function("document.getElementById('status') && /Voxel/.test(document.getElementById('status').textContent)", timeout=240000)
    out = {}
    for ch in sys.argv[1]:
        pg.click(f'button[data-letter="{ch}"]'); pg.wait_for_timeout(1800)
        pg.evaluate("() => { const c = document.getElementById('in-coords'); if (!c.checked) c.click(); }"); pg.wait_for_timeout(600)
        out[ch] = pg.evaluate("() => { const v = document.getElementById('view'), s = document.getElementById('coords'); return { w: v.clientWidth, h: v.clientHeight, svg: s.innerHTML, opacity: s.style.opacity }; }")
        pg.locator('.stage').first.screenshot(path=f'/home/claude/fhnw/render/coords_{ch}.png')
    json.dump(out, open('/home/claude/fhnw/render/coords_page.json', 'w'))
    br.close()
