"""Englische Hörprobe, Fassung 2: Kokoro v1.0 über kokoro-onnx, Text -> Laute mit misaki (dem Vorsatz, mit dem Kokoro trainiert wurde:
schwache Formen wie «the/a/to» stimmen, Zahlen und Abkürzungen werden gelesen, kein Wort fällt weg). Fachnamen mit eigener Lautschrift."""
import sys, re, numpy as np
sys.path.insert(0, "/home/claude/jb/ton/src")
import espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
from misaki import en, espeak
from kokoro_onnx import Kokoro
import englisch as E
from stimme import trim
M = "/home/claude/jb/ton/models/kokoro-onnx/"
# Eigene Aussprache (misaki-Lautzeichen: A = ei, I = ai, W = au, O = ou, Y = oi)
NAMEN = {"Buddhabrots": "bˈudəbɹˌɑts", "Buddhabrot": "bˈudəbɹˌɑt", "Nebulabrot": "nˈɛbjələbɹˌɑt", "Mandelbrot": "mˈændᵊlbɹˌɑt", "Julibrot": "ʤˈulibɹˌɑt",
         "Feigenbaum": "fˈIɡənbˌWm", "Douady": "dwɑdˈi", "Tan Lei's": "tˈɑn lˈAz", "Tan Lei": "tˈɑn lˈA"}
_g2p = None
def laute(text):
    global _g2p
    if _g2p is None: _g2p = en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))
    for w in sorted(NAMEN, key=len, reverse=True):
        text = re.sub(rf"(?<![\w\[/]){re.escape(w)}(?![\w\]])", lambda m: f"[{m.group(0)}](/{NAMEN[w]}/)", text)
    ph, toks = _g2p(text)
    guess = [(t.text, t.phonemes) for t in toks if t.phonemes and (t.rating is not None and t.rating < 3)]
    return ph, guess
if __name__ == "__main__":
    voices = sys.argv[1:] or ["am_michael", "af_heart"]
    k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin")
    P = []
    for t in E.TEXTE:
        ph, guess = laute(t); P.append(ph); print("  ", ph, ("   GERATEN: " + str(guess)) if guess else "")
    for v in voices:
        segs = []
        for t, ph in zip(E.TEXTE, P):
            a, rate = k.create(ph, voice=v, speed=1.0, lang="en-us", is_phonemes=True); segs.append((t, trim(np.asarray(a, dtype=np.float32), rate), rate))
        key = "en2-" + v.replace("_", "-"); E.check(key, segs); E.assemble(key, segs)
