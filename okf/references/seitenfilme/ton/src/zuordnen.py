"""Alte Äusserungen (aus dem Stimmanteil) den Sprechtexten zuordnen.
Aufruf: python3 zuordnen.py <film> <skriptname> <de|en> [modell] [fuge]  -> film/<film>/alt_plan.json und Tabelle."""
import sys, json, difflib, importlib.util, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/jb/ton/src")
from aeusserungen import segmente
from hoeren import hear, words
film, name, lang = sys.argv[1], sys.argv[2], sys.argv[3]; modell = sys.argv[4] if len(sys.argv) > 4 else "spleeter"; fuge = float(sys.argv[5]) if len(sys.argv) > 5 else 0.45
spec = importlib.util.spec_from_file_location("skr", "/home/claude/jb/hist/" + ("skripte_v1.py" if lang == "de" else "skripte_en_v1.py")); skr = importlib.util.module_from_spec(spec); spec.loader.exec_module(skr)
SCRIPT = [t for _, t in skr.FILME[name]]
segs, thr, top = segmente(film, modell, fuge=fuge)
x, sr = sf.read(f"/home/claude/jb/ton/film/{film}/{modell}_stimme.wav", dtype="float32"); x = x.mean(axis=1)
def sim(a, b): return difflib.SequenceMatcher(None, words(a), words(b), autojunk=False).ratio()
rows = []; used = set()
for (a, b) in segs:
    h = hear(x[int(max(0, a - 0.15) * sr): int((b + 0.25) * sr)], sr, lang)
    cand = sorted(((sim(h, t), k) for k, t in enumerate(SCRIPT)), reverse=True)[:2]
    rows.append(dict(start=a, end=b, heard=h, best=cand[0][1], sim=round(cand[0][0], 2), second=round(cand[1][0], 2)))
json.dump(dict(film=film, modell=modell, fuge=fuge, rows=rows), open(f"/home/claude/jb/ton/film/{film}/alt_plan.json", "w"), ensure_ascii=False, indent=1)
print(f"{film}: {len(rows)} Äusserungen, {len(SCRIPT)} Sprechtexte; Schwelle {thr:.0f} dB")
for r in rows:
    flag = "" if r["sim"] >= 0.72 else "  <<< unsicher"
    print(f"{r['start']:7.2f}–{r['end']:7.2f} ({r['end'] - r['start']:5.2f}s) #{r['best']:2d} {r['sim']:.2f}{flag} | {r['heard'][:150]}")
miss = [k for k in range(len(SCRIPT)) if k not in {r['best'] for r in rows if r['sim'] >= 0.5}]
print("nicht gefundene Sprechtexte:", [(k, SCRIPT[k][:60]) for k in miss])
