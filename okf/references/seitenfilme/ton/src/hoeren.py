"""Kleine Helfer: Whisper (small, sherpa-onnx) für Deutsch/Englisch, Pegel in dB."""
import re, numpy as np, sherpa_onnx
from scipy.signal import resample_poly
W = "/home/claude/jb/ton/models/whisper/sherpa-onnx-whisper-small/"
_rec = {}
def rec(lang):
    if lang not in _rec: _rec[lang] = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + "small-encoder.int8.onnx", decoder=W + "small-decoder.int8.onnx", tokens=W + "small-tokens.txt", language=lang, task="transcribe", num_threads=2)
    return _rec[lang]
def to16k(a, rate):
    a = np.asarray(a, dtype=np.float64); a = a.mean(axis=1) if a.ndim == 2 else a
    if rate == 16000: return a.astype(np.float32)
    g = int(np.gcd(16000, rate)); return resample_poly(a, 16000 // g, rate // g).astype(np.float32)
def hear(a, rate, lang="de"):
    """Bis 30 s am Stück; längere Stücke in 25-s-Teilen."""
    a = to16k(a, rate); out = []
    for i in range(0, len(a), 25 * 16000):
        s = rec(lang).create_stream(); s.accept_waveform(16000, a[i:i + 25 * 16000]); rec(lang).decode_stream(s); out.append(s.result.text.strip())
    return " ".join(out)
def db(x): return 20 * np.log10(float(np.sqrt(np.mean(np.asarray(x, dtype=np.float64) ** 2))) + 1e-12)
def words(t): return re.sub(r"[^a-zäöüß0-9' ]", " ", t.lower()).split()
