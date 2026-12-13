"""Wie sauber trennen die Modelle? Reine Musik aus einer Sprechpause des Films (abgesenkt wie unter Sprache) + bekannte Stimme mischen,
trennen und messen: Rest der Stimme im Musikanteil und Verfälschung der Musik (dB relativ zur Stimme bzw. Musik)."""
import sys, time, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import say
from hoeren import db
x, sr = sf.read("/home/claude/jb/ton/film/de-ebenen/alt.wav", dtype="float32"); m = x[int(124.3 * sr): int(133.7 * sr)] * 10 ** (-11 / 20)
v, vr, _, _ = say("hoch", "Aus vier Achsen lassen sich sechs Paare bilden, also sechs Ebenen entlang der Achsen. Zwei kennst du schon.")
v = resample_poly(v, 44100 * 2, vr * 2).astype(np.float32)[: len(m)]; v = np.pad(v, (0, len(m) - len(v))); v = np.stack([v, v], 1)
v *= 10 ** ((db(m) + 14 - db(v[np.abs(v[:, 0]) > 0.01])) / 20)   # Stimme rund 14 dB über der abgesenkten Musik (beim Sprechen)
mix = m + v; S = "/home/claude/jb/ton/models/sep/"
print(f"Musik {db(m):.1f} dB, Stimme {db(v):.1f} dB, Gemisch Spitze {np.abs(mix).max():.2f}")
cfgs = {"spleeter": (sherpa_onnx.OfflineSourceSeparationModelConfig(spleeter=sherpa_onnx.OfflineSourceSeparationSpleeterModelConfig(vocals=S + "sherpa-onnx-spleeter-2stems/vocals.onnx", accompaniment=S + "sherpa-onnx-spleeter-2stems/accompaniment.onnx"), num_threads=2), 0, 1),
        "hq5": (sherpa_onnx.OfflineSourceSeparationModelConfig(uvr=sherpa_onnx.OfflineSourceSeparationUvrModelConfig(model=S + "UVR-MDX-NET-Inst_HQ_5.onnx"), num_threads=2), 1, 0)}
for name, (mc, iv, im) in cfgs.items():
    t = time.time(); out = sherpa_onnx.OfflineSourceSeparation(sherpa_onnx.OfflineSourceSeparationConfig(model=mc)).process(sample_rate=sr, samples=np.ascontiguousarray(mix.T))
    n = len(m); ms = np.asarray(out.stems[im].data, dtype=np.float32).T; ms = np.pad(ms, ((0, max(0, n - len(ms))), (0, 0)))[:n]
    err = ms - m; speech = np.abs(v[:, 0]) > 0.01
    print(f"{name:9s} {time.time() - t:5.1f} s | Fehler im Musikanteil {db(err) - db(m):6.1f} dB rel. Musik, {db(err[speech]) - db(v[speech]):6.1f} dB rel. Stimme | Rest beim Sprechen {db(err[speech]):.1f} dB, in Pausen {db(err[~speech]):.1f} dB")
    sf.write(f"/home/claude/jb/ton/film/de-ebenen/tt_{name}_musik.wav", ms, sr, subtype="PCM_16")
