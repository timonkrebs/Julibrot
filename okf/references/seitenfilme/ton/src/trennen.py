"""Stimme und Musik eines Filmtons trennen. Aufruf: python3 trennen.py <film> <spleeter|hq5>
Liest film/<film>/alt.wav (44.1 kHz Stereo), schreibt film/<film>/<modell>_stimme.wav und <modell>_musik.wav (gleiche Länge wie alt.wav)."""
import sys, time, glob, numpy as np, soundfile as sf, sherpa_onnx
film, model = sys.argv[1], sys.argv[2]; D = f"/home/claude/jb/ton/film/{film}/"; S = "/home/claude/jb/ton/models/sep/"
x, sr = sf.read(D + "alt.wav", dtype="float32"); x = np.ascontiguousarray(x.T); assert sr == 44100
if model == "spleeter":
    d = S + "sherpa-onnx-spleeter-2stems/"; mc = sherpa_onnx.OfflineSourceSeparationModelConfig(spleeter=sherpa_onnx.OfflineSourceSeparationSpleeterModelConfig(vocals=d + "vocals.onnx", accompaniment=d + "accompaniment.onnx"), num_threads=2, provider="cpu"); iv, im = 0, 1
else:
    mc = sherpa_onnx.OfflineSourceSeparationModelConfig(uvr=sherpa_onnx.OfflineSourceSeparationUvrModelConfig(model=S + "UVR-MDX-NET-Inst_HQ_5.onnx"), num_threads=2, provider="cpu"); iv, im = 1, 0
cfg = sherpa_onnx.OfflineSourceSeparationConfig(model=mc); assert cfg.validate()
t = time.time(); out = sherpa_onnx.OfflineSourceSeparation(cfg).process(sample_rate=sr, samples=x); n = x.shape[1]
def fit(a):
    a = np.asarray(a.data, dtype=np.float32)
    return np.pad(a, ((0, 0), (0, max(0, n - a.shape[1]))))[:, :n].T
sf.write(D + f"{model}_stimme.wav", fit(out.stems[iv]), sr, subtype="PCM_16"); sf.write(D + f"{model}_musik.wav", fit(out.stems[im]), sr, subtype="PCM_16")
print(f"{film} {model}: {time.time() - t:.0f} s für {n / sr:.0f} s Ton")
