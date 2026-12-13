"""Gegenprobe: jede Äusserung der Hörprobe mit Whisper (small) zurück in Text wandeln und mit dem Sprechtext vergleichen."""
import sys, json, re, difflib, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
W = "/home/claude/jb/ton/models/whisper/sherpa-onnx-whisper-small/"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + "small-encoder.int8.onnx", decoder=W + "small-decoder.int8.onnx", tokens=W + "small-tokens.txt", language="de", task="transcribe", num_threads=2)
def hear(a, rate):
    a = resample_poly(a.astype(np.float64), 320, 441).astype(np.float32) if rate == 22050 else a
    s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s); return s.result.text.strip()
NUM = {"0": "null", "1": "eins", "2": "zwei", "3": "drei", "4": "vier", "5": "fünf"}
def norm(t):
    t = t.lower().replace("ß", "ss"); t = re.sub(r"[^a-zäöü0-9 ]", " ", t)
    return [NUM.get(w, w) for w in t.split()]
plan = json.load(open(sys.argv[1])); tot = {}
for key, ent in plan.items():
    x, rate = sf.read(f"out/{key}.wav", dtype="float32"); bad = n = 0; print("==", key)
    for e in ent:
        a = x[int((e["start"] - 0.15) * rate): int((e["end"] + 0.25) * rate)]; h = hear(a, rate)
        A, B = norm(e["text"]), norm(h); sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        miss = [(" ".join(A[i1:i2]) or "–") + "→" + (" ".join(B[j1:j2]) or "–") for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
        err = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"); bad += err; n += len(A)
        print(f"   {err:2d}/{len(A):2d}  {h[:110]}" + (f"   [{'; '.join(miss)}]" if miss else ""))
    tot[key] = (bad, n); print(f"   abweichend erkannt: {bad} von {n} Wörtern ({100 * bad / n:.0f} %)")
