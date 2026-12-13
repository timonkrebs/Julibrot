"""Deutsche Sprecherstimme «Thorsten» (Piper) mit den Aussprache-Korrekturen aus der ersten Vertonung (Tabellen aus dem Chatverlauf, Zug 408).
voice("hoch") = ruhige Stimme (de_DE-thorsten-high, ein Sprecher); voice("emo") = Variante mit acht Stimmungen (de_DE-thorsten_emotional-medium)."""
import pathlib, re, numpy as np
from piper import PiperVoice, SynthesisConfig
ROOT = pathlib.Path("/home/claude/jb/ton/models")
MODELS = {"hoch": ROOT / "hoch" / "vits-piper-de_DE-thorsten-high" / "de_DE-thorsten-high.onnx",
          "emo": ROOT / "emo" / "vits-piper-de_DE-thorsten_emotional-medium" / "de_DE-thorsten_emotional-medium.onnx"}
EMO = {"amused": 0, "angry": 1, "disgusted": 2, "drunk": 3, "neutral": 4, "sleepy": 5, "surprised": 6, "whisper": 7}
_v = {}
def voice(name):
    if name not in _v: _v[name] = PiperVoice.load(str(MODELS[name]))
    return _v[name]
# Schweizer Schreibung -> Schreibung mit ß, damit die Vokallänge stimmt; dazu Schreibweisen, die sich besser lesen
SS = {"Kaninchen": "Kanienchen", "c-Ebene": "c Ebene", "z-Ebene": "z Ebene", "grösser": "größer", "vergrössert": "vergrößert", "grossen": "großen",
      "ausserhalb": "außerhalb", "draussen": "draußen", "weissen": "weißen", "heisst": "heißt"}
# Wörter, die espeak falsch betont oder falsch liest: richtige Lautschrift
FIX = {"Orbit": "ˈɔɾbɪt", "Auto-Orbit": "ˈaʊtoːˌɔɾbɪt", "Antenne": "antˈɛnə", "Antennenspitze": "antˈɛnənʃpˌɪtsə", "Labor": "labˈoːɾ", "Basilika": "bazˈiːlɪkɑː",
       "Bauplan": "bˈaʊplɑːn", "Imaginärteil": "ɪmaɡiːnˈɛːɾtˌaɪl", "Viewer": "vjˈuːɜ", "Versatz": "fɛɾzˈats", "Koordinaten": "koːˌɔɾdiːnˈɑːtən", "Koordinate": "koːˌɔɾdiːnˈɑːtə",
       "Achse": "ˈaksə", "Achsen": "ˈaksən", "Slice": "slˈaɪs", "reelle": "reˈɛlə", "reellen": "reˈɛlən", "reellem": "reˈɛləm"}
STRESS = "ˈˌ"
_wrong = {}
def wrong_form(v, w):
    if w not in _wrong: _wrong[w] = "".join("".join(s) for s in v.phonemize(w)).translate({ord(c): None for c in STRESS})
    return _wrong[w]
def to_phonemes(v, text, fix=True):
    """Text -> Liste von Lautfolgen (eine je Satz); gibt auch zurück, welche Korrekturen griffen."""
    for a, b in SS.items(): text = re.sub(rf"\b{a}\b", b, text)
    text = text.replace("Drei-D-Viewer", "Drei-D Viewer")
    hits, out = [], []
    need = [w for w in FIX if re.search(rf"(?<![A-Za-zÄÖÜäöü]){re.escape(w)}(?![A-Za-zÄÖÜäöüß])", text)] if fix else []
    for ph in v.phonemize(text):
        s = "".join(ph)
        for w in sorted(need, key=len, reverse=True):
            bad = wrong_form(v, w); pos = 0
            while True:
                idx = [i for i, c in enumerate(s) if c not in STRESS]; plain = "".join(s[i] for i in idx)
                k = plain.find(bad, pos)
                if k < 0: break
                a = idx[k]; b = idx[k + len(bad) - 1] + 1
                while a > 0 and s[a - 1] in STRESS: a -= 1
                s = s[:a] + FIX[w] + s[b:]; hits.append(w)
                pos = k + len(FIX[w].translate({ord(c): None for c in STRESS}))
        out.append(s)
    return out, hits
def trim(a, rate, thr=0.003, lead=0.02, tail=0.09):
    n = np.flatnonzero(np.abs(a) > thr)
    if not len(n): return a[:0]
    a = a[max(0, n[0] - int(lead * rate)): n[-1] + int(tail * rate)].copy()
    f = min(len(a) // 2, int(0.006 * rate)); g = min(len(a) // 2, int(0.03 * rate))
    a[:f] *= np.linspace(0, 1, f, dtype=np.float32); a[-g:] *= np.linspace(1, 0, g, dtype=np.float32)
    return a
def say(name, text, speaker=None, scale=1.10, noise=0.55, noise_w=0.75, pause=0.30, fix=True):
    """Ein Text (ein oder mehrere Sätze) -> (Ton float32, Rate, Lautfolgen, gegriffene Korrekturen)"""
    v = voice(name); rate = v.config.sample_rate
    cfg = SynthesisConfig(speaker_id=speaker, length_scale=scale, noise_scale=noise, noise_w_scale=noise_w, normalize_audio=False)
    sents, hits = to_phonemes(v, text, fix); parts = []
    for i, s in enumerate(sents):
        a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(s)), cfg), dtype=np.float32)
        if a.size and np.abs(a).max() > 4: a = a / 32768.0
        if i: parts.append(np.zeros(int(pause * min(1.0, scale) * rate), np.float32))
        parts.append(trim(a, rate))
    return (np.concatenate(parts) if parts else np.zeros(0, np.float32)), rate, sents, hits
