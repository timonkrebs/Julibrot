# Prüfung des Datenstempels gegen die Seite: (1) Zeilen aller 600 Stellen aus stampLines der Seite, (2) ein Mini-Video der Seite mit
# eingeschaltetem Stempel (Bilder 0 und 1 von F→H) gegen dieselben Bilder ohne Stempel + mein Einbrennen.
import json, sys, numpy as np, cv2
sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/render')
import axes, stamp, vclip
from playwright.sync_api import sync_playwright
L = json.load(open(stamp.D + '/lines.json')); Z = np.load(stamp.D + '/patches.npz'); PT = dict(zip([str(k) for k in Z['keys']], Z['data']))
with sync_playwright() as pw:
    br, pg, errs = vclip.session(pw, stamp.PAGE)
    bad = 0
    for k, (a, b) in enumerate(axes.CLIPS):
        page = pg.evaluate("""([A, B]) => { const D = window.__ffDebug; D.vkeys.a = A; D.vkeys.b = B; const out = [];
                              for (let i = 0; i < 150; i++) { D.previewAt(i / 149); out.push(D.stampLines()); } return out; }""", [axes.KEY[a], axes.KEY[b]])
        diff = [i for i in range(150) if page[i] != L[k][i]]; bad += len(diff)
        print(f'Zeilen {a}→{b}: {150 - len(diff)} von 150 gleich', diff[:5], [(page[i], L[k][i]) for i in diff[:2]], flush=True)
    # (2) Export der Seite mit Stempel
    A, B = axes.KEY['F'], axes.KEY['H']
    K0 = vclip.pose_key(pg, A, B, 0); K1 = vclip.pose_key(pg, A, B, 1 / 149)
    pg.evaluate("() => { const c = document.getElementById('in-stamp'); if (!c.checked) c.click(); }")
    print('Stempel an:', pg.evaluate("() => window.__ffDebug.state.stamp"), flush=True)
    pngs = vclip.mini(pg, K0, K1)
    for i, data in enumerate(pngs):
        got = cv2.cvtColor(cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
        cv2.imwrite(f'{stamp.D}/page_{i}.png', cv2.cvtColor(got, cv2.COLOR_RGB2BGR))
        raw = cv2.cvtColor(cv2.imread(f'/home/claude/fhnw/render/c_FH/{i:03d}.png'), cv2.COLOR_BGR2RGB)
        mine = stamp.burn(raw.copy(), PT['|'.join(L[0][i])])
        d = np.abs(got.astype(int) - mine.astype(int)); dr = np.abs(got.astype(int) - raw.astype(int))
        crop = d[-stamp.CH:, -stamp.CW:]
        print(f'Bild {i}: Stempel-Ausschnitt grösste Abweichung {crop.max()}, Mittel {crop.mean():.4f} | übriges Bild grösste {d.max()} | Stempel selbst verändert {int((dr[-stamp.CH:, -stamp.CW:].max(axis=2) > 0).sum())} Pixel, ausserhalb {int((dr.max(axis=2) > 0).sum() - (dr[-stamp.CH:, -stamp.CW:].max(axis=2) > 0).sum())}', flush=True)
    print('Seitenfehler', errs, '| Zeilen abweichend', bad)
    br.close()
