import sys
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import voice
v = voice("hoch")
W = ["Hühnchen", "Hähnchen", "München", "manchen", "Bienchen", "Steinchen", "Mädchen", "Brötchen", "Städtchen", "Kännchen", "Männchen", "Häschen", "Kaninchen", "Kanin", "Kanine", "Rosinchen", "Blümchen",
     "Buddha", "Buddhas", "Buddhismus", "Budapest", "Butter", "Butterbrot", "Bude", "Ruder", "Bruder", "Mandelbrot", "Brot", "Buddha-Brot", "Budda", "Buhda", "Buda", "Nebula", "Nebulabrot"]
for w in W: print(f"{w:14s} {' | '.join(''.join(s) for s in v.phonemize(w))}")
pm = v.config.phoneme_id_map
print("im Lautvorrat:", {c: (c in pm) for c in "tçɕxʃjɲʔˑəɐɑaʊuoɔdːh ‿|"})
