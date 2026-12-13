# Wo liegt was beim Laden (984 × 800 CSS-px)? Abschnitte, Flächen, Videos; welche Schriften und Dateien werden geladen.
# Aufruf: python3 lage.py [index.html]
import pathlib, json, sys
from playwright.sync_api import sync_playwright
PAGE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2] / 'index.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 984, 'height': 800}, device_scale_factor=2, color_scheme='dark'); pg = ctx.new_page(); reqs = []
    pg.on('request', lambda r: reqs.append(r.url.split('/')[-1][:60]))
    pg.goto(PAGE); pg.wait_for_timeout(6000)
    r = pg.evaluate("""() => { const out = { H: document.documentElement.scrollHeight, secs: [], canv: [], vids: [], det: [] };
      for (const s of document.querySelectorAll('section, main, aside, header, nav')) { const q = s.getBoundingClientRect(); if (q.height > 40) out.secs.push([s.tagName.toLowerCase() + (s.id ? '#' + s.id : '') + (s.className ? '.' + String(s.className).split(' ')[0] : ''), Math.round(q.top + scrollY), Math.round(q.height), Math.round(q.left), Math.round(q.width)]); }
      for (const c of document.querySelectorAll('canvas')) { const q = c.getBoundingClientRect(); const sec = c.closest('section'); out.canv.push([c.id || c.className || '?', (sec && sec.id) || '-', c.width, c.height, Math.round(q.top + scrollY), Math.round(q.width), Math.round(q.height)]); }
      for (const v of document.querySelectorAll('video')) { const q = v.getBoundingClientRect(); out.vids.push([v.id || v.className, v.preload, v.currentSrc ? 'src' : 'ohne src', v.readyState, Math.round(q.top + scrollY), !!v.closest('details') && !v.closest('details').open ? 'in geschlossenem details' : 'offen']); }
      out.fonts = [...document.fonts].map((f) => f.family + ':' + f.status); return out; }""")
    print('Seitenhöhe', r['H'], 'px; Bildschirm 800 px')
    print('Abschnitte (oben, Höhe, links, Breite):'); [print('   ', s) for s in r['secs']]
    print('Zeichenflächen (id, Abschnitt, Pixel w×h, oben, CSS w×h):'); [print('   ', c) for c in r['canv']]
    print('Videos:', r['vids']); print('Schriften:', r['fonts']); print('Anfragen:', reqs)
    b.close()
