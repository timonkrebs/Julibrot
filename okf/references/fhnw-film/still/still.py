# Standbild eines Buchstabens über den Bild-Export der Seite: A4 quer (7016 × 4960, 600 dpi), mit Datenstempel. Aufruf: still.py <Buchstabe> <Durchgänge>
import sys, json, time, base64, os
sys.path.insert(0, '/home/claude/fhnw/render'); import vclip
from playwright.sync_api import sync_playwright
PAGE = '/home/claude/jb/v117/index.html'; ch = sys.argv[1]; smp = int(sys.argv[2]) if len(sys.argv) > 2 else 16; fmt = sys.argv[3] if len(sys.argv) > 3 else 'quer'
out = f'/home/claude/still/{ch}.png' if fmt == 'quer' else f'/home/claude/still/{ch}_{fmt}.png'
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, PAGE)
    pg.click(f'button[data-letter="{ch}"]'); pg.wait_for_timeout(2500)
    pg.evaluate("() => { const c = document.getElementById('in-stamp'); if (!c.checked) c.click(); }")
    shown = pg.evaluate("() => window.__ffDebug.letterShown()"); lines = pg.evaluate("() => window.__ffDebug.stampLines()")
    assert shown == ch, shown
    pg.evaluate("([s, f]) => { const D = window.__ffDebug; D.exportOpts.size = 'a4'; D.exportOpts.format = f; D.exportOpts.samples = s; D.exportStart({}); }", [smp, fmt]); t0 = time.time()
    print(ch, 'gestartet', smp, 'Durchgänge | Stempel', lines, flush=True); last = 0
    while True:
        pg.wait_for_timeout(5000); info = pg.evaluate("() => window.__ffDebug.exportInfo()")
        if info and (info['done'] or info['error']): break
        if time.time() - last > 120: last = time.time(); print(ch, '%.0f %%' % (100 * (info or {}).get('p', 0)), '%.0f min' % ((time.time() - t0) / 60), flush=True)
    assert info['done'] and not info['error'], info
    for _ in range(120):                                  # das PNG entsteht erst kurz nach «fertig»: warten, bis es da ist
        if info.get('png') and info.get('bytes', 0) > 0: break
        pg.wait_for_timeout(1000); info = pg.evaluate("() => window.__ffDebug.exportInfo()")
    assert info.get('bytes', 0) > 0, info
    print(ch, 'fertig nach %.0f min' % ((time.time() - t0) / 60), {k: info[k] for k in ('w', 'h', 'dpi', 'bytes', 'name', 'grid')}, flush=True)
    n = info['bytes']; data = bytearray()
    for a in range(0, n, 6 << 20):
        part = pg.evaluate("""([a, b]) => new Promise((res) => { const r = new FileReader(); r.onload = () => res(r.result.split(',')[1]); r.readAsDataURL(window.__ffExp.slice(a, b)); })""", [a, min(n, a + (6 << 20))]) if False else \
               pg.evaluate("""async ([a, b]) => { const D = window.__ffDebug; if (!window.__blob) { const u = await D.exportData(); window.__blob = await (await fetch(u)).blob(); }
                              const buf = new Uint8Array(await window.__blob.slice(a, b).arrayBuffer()); let s = ''; for (let i = 0; i < buf.length; i += 32768) s += String.fromCharCode.apply(null, buf.subarray(i, i + 32768)); return btoa(s); }""", [a, min(n, a + (6 << 20))])
        data += base64.b64decode(part)
    assert len(data) == n, (len(data), n)
    open(out + '.part', 'wb').write(data); os.replace(out + '.part', out); print(ch, 'gespeichert', out, len(data), errs, flush=True)
    br.close()
