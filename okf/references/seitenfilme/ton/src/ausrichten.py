"""Sätze der Sprechtexte den feinen Stücken der alten Stimme zuordnen (monoton, dynamische Programmierung über Whisper-Ähnlichkeit).
Aufruf: python3 ausrichten.py <film> <skriptname> <de|en> [modell]  -> film/<film>/saetze.json
Ergebnis je Sprechtext: alter Start und altes Ende, gehörter Text, Ähnlichkeit."""
import sys, re, json, difflib, importlib.util, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/jb/ton/src")
from aeusserungen import segmente
from hoeren import hear, words
film, name, lang = sys.argv[1], sys.argv[2], sys.argv[3]; modell = sys.argv[4] if len(sys.argv) > 4 else "spleeter"
spec = importlib.util.spec_from_file_location("skr", "/home/claude/jb/hist/" + ("skripte_v1.py" if lang == "de" else "skripte_en_v1.py")); skr = importlib.util.module_from_spec(spec); spec.loader.exec_module(skr)
import os
_own = f"/home/claude/jb/ton/film/{film}/texte.json"
if os.path.exists(_own):                                # endgültige Sprechtexte dieses Films (aus Verlauf, Film und Gegenprobe zusammengestellt)
    TEXTS = json.load(open(_own)); REFS = [0.8] + list(range(1, len(TEXTS)))
else:
    TEXTS = [t for _, t in skr.FILME[name]]; REFS = [r for r, _ in skr.FILME[name]]
segs, thr, top = segmente(film, modell, fuge=0.22)
x, sr = sf.read(f"/home/claude/jb/ton/film/{film}/{modell}_stimme.wav", dtype="float32"); x = x.mean(axis=1)
H = [hear(x[int(max(0, a - 0.1) * sr): int((b + 0.2) * sr)], sr, lang) for a, b in segs]
W = [words(h) for h in H]
def sim(ws, text):
    t = words(text)
    return difflib.SequenceMatcher(None, ws, t, autojunk=False).ratio() if ws and t else 0.0
def align(TX):
    N, M = len(segs), len(TX); NEG = -1e9; MAXB = 8
    best = np.full((M + 1, N + 1), NEG); best[0, 0] = 0; back = {}
    for j in range(M + 1):
        for i in range(N + 1):
            if best[j, i] == NEG: continue
            if i < N and best[j, i] - 0.15 > best[j, i + 1]: best[j, i + 1] = best[j, i] - 0.15; back[(j, i + 1)] = (j, i, "skip")
            if j < M:
                ws = []
                for k in range(i, min(N, i + MAXB)):
                    ws = ws + W[k]; sc = best[j, i] + sim(ws, TX[j]) * len(words(TX[j])) ** 0.5
                    if sc > best[j + 1, k + 1]: best[j + 1, k + 1] = sc; back[(j + 1, k + 1)] = (j, i, "text")
    j, i = M, int(np.argmax(best[M])); score = best[M, i]; res = []
    while (j, i) != (0, 0):
        pj, pi, kind = back[(j, i)]
        if kind == "text": res.append(dict(text_nr=pj, i0=pi, i1=i, start=segs[pi][0], end=segs[i - 1][1], heard=" ".join(H[pi:i]), sim=round(sim(sum(W[pi:i], []), TX[pj]), 2)))
        j, i = pj, pi
    return score, res[::-1]
order = list(range(len(TEXTS)))
for k, r in enumerate(REFS):
    if isinstance(r, float) and k > 1:                  # fester Zeitpunkt mitten in der Liste: beste Stelle suchen
        cand = []
        for pos in range(1, len(order) + 1):
            o = [x for x in order if x != k]; o.insert(min(pos, len(o)), k)
            cand.append((align([TEXTS[x] for x in o])[0], o))
        order = max(cand, key=lambda c: c[0])[1]; print(f"Text {k} (fest bei {r} s) eingeordnet an Stelle {order.index(k)}")
score, res = align([TEXTS[x] for x in order])
for r in res: r["text_nr"] = order[r["text_nr"]]
# Übersprungene Stücke direkt vor einem Text dazunehmen, wenn er dadurch besser passt (Satzanfang, den Whisper allein nicht erkannte)
prev = 0
for r in res:
    T0 = TEXTS[r["text_nr"]]; base = sim(sum(W[r["i0"]:r["i1"]], []), T0); best_k = r["i0"]
    for k in range(r["i0"] - 1, prev - 1, -1):
        if r["start"] - segs[k][1] > 2.5: break
        sc = sim(sum(W[k:r["i1"]], []), T0)
        close = segs[best_k][0] - segs[k][1] <= 0.4         # Pause wie innerhalb eines Textes: gehört dazu
        if close or sc > base + 0.01: base, best_k = max(sc, base) if not close else sc, k
        else: break
    if best_k < r["i0"]:
        print(f"Text {r['text_nr']}: Anfang {r['start']:.2f} → {segs[best_k][0]:.2f} (Ähnlichkeit {r['sim']:.2f} → {base:.2f})")
        r.update(i0=best_k, start=segs[best_k][0], heard=" ".join(H[best_k:r["i1"]]), sim=round(base, 2))
    prev = r["i1"]
json.dump(dict(film=film, skript=name, lang=lang, modell=modell, texte=TEXTS, saetze=res, ende=round(len(x) / sr, 2)), open(f"/home/claude/jb/ton/film/{film}/saetze.json", "w"), ensure_ascii=False, indent=1)
for r in res: print(f"#{r['text_nr']:2d} {r['start']:7.2f}–{r['end']:7.2f} {r['sim']:.2f}{'  <<<' if r['sim'] < 0.75 else ''} | {r['heard'][:140]}")
