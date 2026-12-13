"""Tonhöhe und Tempo der Varianten messen: Median und Streuung der Grundfrequenz (Praat), Silben je Sekunde grob über Laute je Sekunde."""
import sys, numpy as np, parselmouth
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import say, EMO
T = ["Die Rechnung z wird zu z Quadrat plus c braucht zwei komplexe Zahlen: die Konstante c und den Startwert z null. Daraus entsteht eine Bahn. Sie bleibt gefangen, oder sie entkommt.",
     "An jeder Knospe der Mandelbrot-Menge sitzt eine Antenne. An ihrer Spitze treffen sich mehrere Speichen: bei der Knospe zwei Fünftel sind es fünf.",
     "Aus solchen Bahnen lassen sich auf drei Arten Bilder machen: Orbit Träp, Anziehung und Buddhabrot."]
def f0(a, rate):
    p = parselmouth.Sound(a.astype(np.float64), sampling_frequency=rate).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400)
    f = p.selected_array["frequency"]; f = f[f > 0]
    return (np.median(f), np.percentile(f, 10), np.percentile(f, 90), 12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))) if len(f) > 20 else (0, 0, 0, 0)
rows = [("hoch (ruhig)", "hoch", None)] + [(f"emo {k}", "emo", i) for k, i in EMO.items()]
for label, name, spk in rows:
    for scale, noise, nw in ((1.10, 0.55, 0.75), (1.0, 0.667, 0.8)):
        A = []; nph = 0
        for t in T:
            a, rate, sents, hits = say(name, t, spk, scale, noise, nw); A.append(a); nph += sum(len(s) for s in sents)
        a = np.concatenate(A); m, lo, hi, st = f0(a, rate)
        print(f"{label:16s} Tempo {scale:.2f}: Median {m:5.0f} Hz, 10–90 % {lo:4.0f}–{hi:4.0f} Hz ({st:4.1f} Halbtöne), {len(a) / rate:5.1f} s, {nph / (len(a) / rate):4.1f} Laute/s, Spitze {np.abs(a).max():.2f}")
