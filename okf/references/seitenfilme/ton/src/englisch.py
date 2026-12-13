"""Englische Hörprobe: dieselben Sätze aus den englischen Filmen mit der bisherigen Stimme (Piper, LibriTTS-R Sprecher 203, nachgestellt)
und mit Kokoro v1.0 (Apache 2.0) über sherpa-onnx, mit eigenem Aussprache-Wörterbuch für die Fachnamen."""
import sys, json, re, difflib, pathlib, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import trim
from piper import PiperVoice, SynthesisConfig
ROOT = pathlib.Path("/home/claude/jb/ton/models"); K = ROOT / "kokoro" / "kokoro-multi-lang-v1_0"; OUT = pathlib.Path("/home/claude/jb/ton/out")
TEXTE = [
    "Trap, attraction, Buddhabrot. Three ways to turn the orbits of z squared plus c into a picture.",
    "Take a point c. Its orbit starts at z zero equals zero and keeps jumping: z becomes z squared plus c.",
    "The Nebulabrot: three Buddhabrots, for orbits that escape within twenty, two hundred and two thousand steps, layered as blue, green and red.",
    "Now c stays fixed, here the rabbit. The orbits start everywhere in the plane, each at its own z zero.",
    "Take exactly the antenna tip as c and draw its Julia set. At the point c it looks like the antenna: the same star, numbered the same way. That is Tan Lei's theorem.",
    "A cloud of orbits, three shadows: Mandelbrot glow, Feigenbaum and Buddhabrot.",
]
# Eigene Einträge fürs Kokoro-Wörterbuch (Lautzeichen wie in lexicon-us-en.txt: A = ei, I = ai, W = au, O = ou)
EIGEN = {"mandelbrot": "m ˈ æ n d ᵊ l b ɹ ˌ ɑ t", "mandelbrots": "m ˈ æ n d ᵊ l b ɹ ˌ ɑ t s", "buddhabrot": "b ˈ u d ə b ɹ ˌ ɑ t", "buddhabrots": "b ˈ u d ə b ɹ ˌ ɑ t s",
         "nebulabrot": "n ˈ ɛ b j ə l ə b ɹ ˌ ɑ t", "julibrot": "ʤ ˈ u l i b ɹ ˌ ɑ t", "feigenbaum": "f ˈ I ɡ ə n b ˌ W m", "douady": "d w ɑ d ˈ i",
         "lei's": "l ˈ A z", "anti-buddhabrot": "ˈ æ n t i b ˈ u d ə b ɹ ˌ ɑ t",
         # sherpa-onnx lässt Wörter, die nicht im Wörterbuch stehen, stillschweigend WEG («OOV word skipped») -> gebeugte Formen nachtragen
         "orbits": "ˈ ɔ ɹ b ə t s", "becomes": "b ɪ k ˈ ʌ m z"}
def fehlend(texte, lex_path):
    """Wörter der Texte, die im Wörterbuch fehlen (würden beim Sprechen ausgelassen)."""
    have = {l.split(" ", 1)[0] for l in pathlib.Path(lex_path).read_text().splitlines() if l}
    out = []
    for t in texte:
        for w in re.findall(r"[a-z0-9]+(?:['’-][a-z0-9]+)*", t.lower().replace("’", "'")):
            if w not in have and w not in out:
                parts = [x for x in re.split(r"-", w) if x]
                if not all(x in have for x in parts): out.append(w)
    return out
def kokoro(lex_extra=True):
    toks = {l.split(" ")[0] for l in (K / "tokens.txt").read_text().splitlines() if l.strip()}
    bad = sorted({t for v in EIGEN.values() for t in v.split() if t not in toks}); print("unbekannte Lautzeichen in den eigenen Einträgen:", bad or "keine")
    lex = K / "lexicon-us-en.txt"
    if lex_extra:
        mine = OUT / "lexicon-us-en-eigen.txt"; base = lex.read_text()
        have = {w for w in EIGEN if re.search(rf"^{re.escape(w)} ", base, flags=re.M)}
        mine.write_text("".join(f"{w} {p}\n" for w, p in EIGEN.items() if w not in have) + base); lex = mine
        print("schon im Wörterbuch:", sorted(have) or "keine")
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=str(K / "model.onnx"), voices=str(K / "voices.bin"), tokens=str(K / "tokens.txt"), lexicon=f"{lex},{K / 'lexicon-zh.txt'}",
        data_dir=str(K / "espeak-ng-data"), dict_dir=str(K / "dict")), num_threads=2, provider="cpu"), max_num_sentences=1)
    assert cfg.validate(); return sherpa_onnx.OfflineTts(cfg)
W = str(ROOT / "whisper" / "sherpa-onnx-whisper-small") + "/"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + "small-encoder.int8.onnx", decoder=W + "small-decoder.int8.onnx", tokens=W + "small-tokens.txt", language="en", task="transcribe", num_threads=2)
def hear(a, rate):
    g = np.gcd(16000, rate); a = resample_poly(a.astype(np.float64), 16000 // g, rate // g).astype(np.float32)
    s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s); return s.result.text.strip()
NUM = {"0": "zero", "20": "twenty", "200": "two hundred", "2000": "two thousand", "3": "three", "2": "two"}
def norm(t):
    t = t.lower().replace("’", "'"); t = re.sub(r"(\d),(\d)", r"\1\2", t); t = re.sub(r"[^a-z0-9' ]", " ", t)
    return " ".join(NUM.get(w, w) for w in t.split()).split()
def check(key, segs):
    bad = n = 0; print("==", key)
    for txt, a, rate in segs:
        h = hear(a, rate); A, B = norm(txt), norm(h); sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        ops = [o for o in sm.get_opcodes() if o[0] != "equal"]; err = sum(max(o[2] - o[1], o[4] - o[3]) for o in ops); bad += err; n += len(A)
        print(f"   {err:2d}/{len(A):2d}  " + "; ".join((" ".join(A[o[1]:o[2]]) or "–") + "→" + (" ".join(B[o[3]:o[4]]) or "–") for o in ops))
    print(f"   abweichend erkannt: {bad} von {n} Wörtern ({100 * bad / n:.0f} %)"); return bad, n
def assemble(key, segs, gap=0.6):
    rate = segs[0][2]; parts = [np.zeros(int(0.3 * rate), np.float32)]
    for _, a, _ in segs: parts += [a, np.zeros(int(gap * rate), np.float32)]
    x = np.concatenate(parts); act = x[np.abs(x) > 0.01]; x = x * (10 ** (-20 / 20) / float(np.sqrt((act ** 2).mean())))
    if np.abs(x).max() > 0.97: x *= 0.97 / np.abs(x).max()
    sf.write(OUT / f"{key}.wav", x, rate, subtype="PCM_16"); print(f"   {key}.wav: {len(x) / rate:.1f} s")
if __name__ == "__main__":
    which = sys.argv[1:] or ["alt", "michael", "heart"]
    if "alt" in which:
        v = PiperVoice.load(str(ROOT / "en" / "vits-piper-en_US-libritts_r-medium" / "en_US-libritts_r-medium.onnx")); rate = v.config.sample_rate
        cfg = SynthesisConfig(speaker_id=203, length_scale=0.97, noise_scale=0.667, noise_w_scale=0.8, normalize_audio=False); segs = []
        for txt in TEXTE:
            parts = []
            for s in v.phonemize(txt):
                a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(s), cfg), dtype=np.float32); a = trim(a / 32768.0 if np.abs(a).max() > 4 else a, rate)
                if len(a): parts += [a, np.zeros(int(0.30 * 0.97 * rate), np.float32)]
            segs.append((txt, np.concatenate(parts[:-1]), rate))
        print("Laute bisher:", " | ".join("".join(s) for s in v.phonemize(TEXTE[2] + " " + TEXTE[5])))
        check("en-bisher", segs); assemble("en-bisher", segs)
    SID = {"michael": 16, "heart": 3, "fenrir": 14, "george": 26, "bella": 2, "emma": 21, "puck": 18, "adam": 11, "eric": 13, "liam": 15, "onyx": 17, "echo": 12}
    names = [w for w in which if w in SID]
    if names:
        tts = kokoro(); print("Kokoro: Rate", tts.sample_rate, "Sprecher", tts.num_speakers)
        print("fehlen im Wörterbuch (samt eigenen Einträgen):", fehlend(TEXTE, OUT / "lexicon-us-en-eigen.txt") or "keine")
        for nme in names:
            segs = []
            for txt in TEXTE:
                g = tts.generate(txt, sid=SID[nme], speed=1.0); a = trim(np.asarray(g.samples, dtype=np.float32), g.sample_rate); segs.append((txt, a, g.sample_rate))
            check(f"en-kokoro-{nme}", segs); assemble(f"en-kokoro-{nme}", segs)
