# Labor: einzelne Stellen des Vorspanns klein über den Video-Export der Seite rechnen (Bildpaar K0 = K1), Aussehen frei setzbar
import json, sys, math, base64, numpy as np, cv2
sys.path.insert(0, '/home/claude/fhnw/render'); import vclip
from playwright.sync_api import sync_playwright
PAGE = '/home/claude/jb/v117/index.html'
def key(s, yaw, pitch, scale, tgt=(0, 0, 0), dist=5, ev=0):
    return {'s': s, 'yaw': math.radians(yaw), 'pitch': math.radians(pitch), 'dist': dist, 'scale': scale, 'tgt': list(tgt), 'ev': ev}
def shot(pg, look, K0, K1=None, size=(960, 540), samples=2):
    pg.evaluate("(L) => { Object.assign(window.__ffDebug.state, L); }", look)
    pngs = vclip.mini(pg, K0, K1 or K0, samples=samples, size=size)
    return [cv2.imdecode(np.frombuffer(p, np.uint8), cv2.IMREAD_COLOR) for p in pngs]
if __name__ == '__main__':
    with sync_playwright() as pw:
        br, pg, errs = vclip.session(pw, PAGE)
        info = pg.evaluate("""() => { const D = window.__ffDebug; D.videoKey('a'); const L = D.letters;
            return { state: JSON.parse(JSON.stringify(D.state)), key: JSON.parse(JSON.stringify(D.vkeys.a)), F: L.F || (L.find && L.find((x) => x.ch === 'F')), names: Object.keys(L).slice(0, 40) }; }""")
        json.dump(info, open('/home/claude/intro/lab/info.json', 'w'), indent=1)
        print(json.dumps(info['state'])[:1500]); print(json.dumps(info['key'])); print(json.dumps(info['F'])[:600]); print(errs)
        br.close()
