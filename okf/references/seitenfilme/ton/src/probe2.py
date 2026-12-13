"""Hörprobe 2: zehn Sätze aus den Filmen, die Wörter enthalten, welche die Lautumschrift (espeak) falsch liest.
A «bisher»: lebhafte Variante (Thorsten emotional, Stimmung amused), Korrekturtabelle wie nach der ersten Vertonung (nachgestellt).
B «lebhaft, korrigiert»: dieselbe Stimme, erweiterte Tabelle.   C «ruhig, korrigiert»: Thorsten high, erweiterte Tabelle."""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/jb/ton/src")
import stimme
from stimme import say, EMO, voice
TEXTE = [
    "Aus solchen Bahnen lassen sich auf drei Arten Bilder machen: Orbit Träp, Anziehung und Buddhabrot.",
    "Gib der Bahn einen winzigen Schubs: Ein Kreis von Nachbarpunkten springt mit.",
    "Jetzt bleibt c fest, hier das Kaninchen. Die Bahnen starten überall in der Ebene.",
    "Dieselben Bahnen, aber die Farbe landet woanders.",
    "Nach rechts läuft der Realteil von c, nach oben der Realteil von z.",
    "Halte umgekehrt c fest und male für jeden Startwert z null einen Bildpunkt. Das ist die Julia-Menge von c.",
    "Für zufällig gewählte c startet je eine Bahn bei z null gleich null.",
    "Stapelt man viele parallele Ebenen, entsteht ein Körper.",
    "Drittens: Dazwischen liegen beliebig viele weitere Ebenen.",
    "Zwei Pfeile malnehmen heisst: Längen malnehmen, Richtungen zusammenzählen.",
]
SS_ALT, FIX_ALT = dict(stimme.SS), dict(stimme.FIX)
SS_NEU = {k: v for k, v in stimme.SS.items() if k != "Kaninchen"}
FIX_NEU = dict(stimme.FIX)
FIX_NEU.update({
    "solchen": "zˈɔlçən", "Schubs": "ʃˈʊps", "woanders": "voːˈandɜs", "Gegenpunkt": "ɡˈeːɡənpˌʊŋkt", "Dazwischen": "datsvˈɪʃən", "dazwischen": "datsvˈɪʃən",
    "Realteil": "reˈɑːltˌaɪl", "malnehmen": "mˈɑːlneːmən", "malgenommen": "mˈɑːlɡənˌɔmən", "Stapelt": "ʃtˈɑːpəlt", "stapelt": "ʃtˈɑːpəlt",
    "zufällig": "tsˈuːfɛlɪç", "zuläuft": "tsˈuːlɔøft", "dunkelblau": "dˈʊŋkəlblˌaʊ", "Kaninchen": "kanˈiːnçən", "Explorer": "ɛksplˈoːrɜ",
    "Buddhabrot": "bˈʊdabrˌoːt", "Julia": "jˈuːlɪa", "Julia-Menge": "jˈuːlɪamˌɛŋə", "Julia-Mengen": "jˈuːlɪamˌɛŋən", "Träp": "trˈɛp",
})
VAR = {"a-bisher": dict(name="emo", speaker=EMO["amused"], scale=0.97, noise=0.667, noise_w=0.8, tab=(SS_ALT, FIX_ALT)),
       "b-lebhaft-korrigiert": dict(name="emo", speaker=EMO["amused"], scale=0.97, noise=0.667, noise_w=0.8, tab=(SS_NEU, FIX_NEU)),
       "c-ruhig-korrigiert": dict(name="hoch", speaker=None, scale=1.10, noise=0.55, noise_w=0.75, tab=(SS_NEU, FIX_NEU))}
# Kennt jede Stimme alle Lautzeichen der Tabelle?
for m in ("hoch", "emo"):
    pm = voice(m).config.phoneme_id_map
    bad = sorted({c for s in FIX_NEU.values() for c in s if c not in pm})
    print(m, "unbekannte Lautzeichen in der Tabelle:", bad or "keine")
GAP = 0.6; plan = {}
for key, kw in VAR.items():
    kw = dict(kw); stimme.SS, stimme.FIX = kw.pop("tab"); stimme._wrong.clear()
    parts = [np.zeros(int(0.3 * 22050), np.float32)]; t = 0.3; ent = []
    for txt in TEXTE:
        a, rate, sents, hits = say(**kw, text=txt)
        need = [w for w in stimme.FIX if __import__("re").search(rf"(?<![A-Za-zÄÖÜäöü]){__import__('re').escape(w)}(?![A-Za-zÄÖÜäöüß])", txt)]
        ent.append(dict(text=txt, start=round(t, 2), end=round(t + len(a) / rate, 2), laute=sents, korrigiert=hits, verpasst=[w for w in need if w not in hits]))
        parts += [a, np.zeros(int(GAP * rate), np.float32)]; t += len(a) / rate + GAP
    x = np.concatenate(parts); x = x * (0.89 / float(np.abs(x).max()))
    sf.write(f"out/{key}.wav", x, rate, subtype="PCM_16"); plan[key] = ent
    print(f"== {key}: {len(x) / rate:.1f} s; Korrekturen gegriffen: {sum(len(e['korrigiert']) for e in ent)}; verpasst: {[w for e in ent for w in e['verpasst']]}")
    if key != "b-lebhaft-korrigiert":
        for e in ent: print("   ", " | ".join(e["laute"]))
json.dump(plan, open("out/plan2.json", "w"), ensure_ascii=False, indent=1)
