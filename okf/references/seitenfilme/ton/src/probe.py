"""Hörprobe: dieselben Sätze aus den Filmen in der lebhaften Variante (nachgestellt: Thorsten emotional, Stimmung «amused») und in der
ruhigen Variante (Thorsten high). Schreibt out/<name>.wav (22.05 kHz) und gibt die Lautschrift aus."""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import say, EMO
TEXTE = [
    "Vier-D-Julibrot: ein Objekt, viele Schnitte. Mandelbrot- und Julia-Mengen als Ebenen durch denselben Raum.",
    "Die Rechnung z wird zu z Quadrat plus c braucht zwei komplexe Zahlen: die Konstante c und den Startwert z null. Daraus entsteht eine Bahn. Sie bleibt gefangen, oder sie entkommt.",
    "Aus solchen Bahnen lassen sich auf drei Arten Bilder machen: Orbit Träp, Anziehung und Buddhabrot.",
    "An jeder Knospe der Mandelbrot-Menge sitzt eine Antenne. An ihrer Spitze treffen sich mehrere Speichen: bei der Knospe zwei Fünftel sind es fünf.",
]
VAR = {"lebhaft": dict(name="emo", speaker=EMO["amused"], scale=0.97, noise=0.667, noise_w=0.8),
       "ruhig": dict(name="hoch", speaker=None, scale=1.10, noise=0.55, noise_w=0.75)}
GAP = 0.55
plan = {}
for key, kw in VAR.items():
    parts = []; t = 0.3; ent = []
    parts.append(np.zeros(int(0.3 * 22050), np.float32))
    for txt in TEXTE:
        a, rate, sents, hits = say(**kw, text=txt)
        ent.append(dict(text=txt, start=round(t, 2), end=round(t + len(a) / rate, 2), laute=sents, korrigiert=hits))
        parts += [a, np.zeros(int(GAP * rate), np.float32)]; t += len(a) / rate + GAP
    x = np.concatenate(parts); peak = float(np.abs(x).max()); rms = float(np.sqrt((x[np.abs(x) > 0.01] ** 2).mean()))
    x = x * (0.89 / peak)
    sf.write(f"out/{key}.wav", x, rate, subtype="PCM_16"); plan[key] = ent
    print(f"== {key}: {len(x) / rate:.1f} s, Spitze vorher {peak:.2f}, Pegel beim Sprechen {20 * np.log10(rms):.1f} dB")
    if key == "ruhig":
        for e in ent: print("  ", " | ".join(e["laute"]), "   Korrekturen:", e["korrigiert"])
json.dump(plan, open("out/plan.json", "w"), ensure_ascii=False, indent=1)
