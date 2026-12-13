"""Fertigen Film prüfen: jede neue Äusserung aus dem fertigen Ton zurückhören und mit dem Text vergleichen; Stellen, an denen nur die alte
Stimme sprach (mögliche Geisterstimme), abhören. Aufruf: python3 pruefen.py <film> <fertige.mp4>"""
import sys, json, subprocess, difflib, numpy as np
sys.path.insert(0, "/home/claude/jb/ton/src")
from hoeren import hear, words, db
film, mp4 = sys.argv[1], sys.argv[2]; P = json.load(open(f"/home/claude/jb/ton/film/{film}/plan_neu.json")); lang = P["lang"]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-map", "0:a", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32); sr = 16000; tot = bad = 0; low = []
for p in P["plan"]:
    h = hear(a[int((p["start"] - 0.1) * sr): int((p["end"] + 0.25) * sr)], sr, lang); A, B = words(p["text"]), words(h)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False); err = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal")
    tot += len(A); bad += err
    if sm.ratio() < 0.8: low.append((p["nr"], round(sm.ratio(), 2), h[:110]))
print(f"{film}: {len(P['plan'])} Äusserungen, {100 * bad / tot:.0f} % der Wörter anders erkannt (Zahlen und Schreibweisen eingeschlossen)")
for l in low: print("   niedrig:", l)
# Geisterstimme: alte Äusserung ohne neue darüber, mindestens 0.4 s
new = sorted((p["start"], p["end"]) for p in P["plan"]); ghosts = []
for p in P["plan"]:
    a0, a1 = p["alt"]
    if a1 - p["end"] >= 0.4: ghosts.append((p["end"] + 0.1, a1 + 0.1))
for g0, g1 in ghosts:
    seg = a[int(g0 * sr): int(g1 * sr)]; h = hear(np.concatenate([np.zeros(sr // 2, np.float32), seg, np.zeros(sr // 2, np.float32)]), sr, lang)
    print(f"   nur alte Stimme {g0:.2f}–{g1:.2f}: Pegel {db(seg):.1f} dB, gehört: «{h[:60]}»")
