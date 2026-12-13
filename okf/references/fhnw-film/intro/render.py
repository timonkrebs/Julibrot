# Vorspann in voller Grösse rechnen: Bildpaare (2k, 2k+1) über den Video-Export der Seite, verlustfrei abgegriffen. Wiederaufnehmbar.
# Aufruf: render.py <Arbeiter 0|1> <von> <bis>  – Arbeiter w nimmt die Paare mit (Paar-Nr. mod 2) == w
import sys, os, json, time
sys.path.insert(0, '/home/claude/intro'); sys.path.insert(0, '/home/claude/fhnw/render')
import chor, vclip
from playwright.sync_api import sync_playwright
PAGE = '/home/claude/jb/v117/index.html'; OUT = '/home/claude/intro/frames'
w = int(sys.argv[1]); lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0; hi = int(sys.argv[3]) if len(sys.argv) > 3 else chor.N
pairs = [k for k in range(lo // 2, (hi + 1) // 2) if k % 2 == w]
done = lambda n: os.path.exists(f'{OUT}/{n:04d}.png')
todo = [k for k in pairs if not (done(2 * k) and done(2 * k + 1))]
print(f'Arbeiter {w}: {len(todo)} von {len(pairs)} Paaren offen', flush=True)
tries = 0
while todo and tries < 6:
    tries += 1
    try:
        with sync_playwright() as pw:
            br, pg, errs = vclip.session(pw, PAGE)
            t0 = time.time(); cnt = 0
            for k in list(todo):
                n0, n1 = 2 * k, 2 * k + 1
                look, K0, smp = chor.spec(n0); K1 = chor.spec(n1)[1]; smp = max(smp, chor.spec(n1)[2])
                pg.evaluate("(L) => { Object.assign(window.__ffDebug.state, L); }", look)
                t1 = time.time(); pngs = vclip.mini(pg, K0, K1, samples=smp, size=(1920, 1080), timeout=900)
                for n, data in zip((n0, n1), pngs):
                    tmp = f'{OUT}/{n:04d}.part'; open(tmp, 'wb').write(data); os.replace(tmp, f'{OUT}/{n:04d}.png')
                todo.remove(k); cnt += 1
                print('A%d Bilder %d,%d s%d %.0f s | Schnitt %.0f s je Paar | offen %d | Fehler %s' % (w, n0, n1, smp, time.time() - t1, (time.time() - t0) / cnt, len(todo), errs[-1:]), flush=True)
            br.close()
    except Exception as e:
        print('A%d Neustart nach Fehler: %s' % (w, str(e)[:300]), flush=True); time.sleep(3)
print(f'Arbeiter {w} fertig, offen {len(todo)}', flush=True)
