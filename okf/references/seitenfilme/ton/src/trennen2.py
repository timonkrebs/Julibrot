"""Stimme/Musik trennen mit UVR-MDX-NET-Inst_HQ_5, in Stücken zu 30 s mit 2 s Überblendung (das ganze Stück auf einmal sprengt den Speicher).
Aufruf: python3 trennen2.py <film>  -> film/<film>/hq5_stimme.wav, hq5_musik.wav"""
import sys, time, numpy as np, soundfile as sf, sherpa_onnx
film = sys.argv[1]; D = f"/home/claude/jb/ton/film/{film}/"
x, sr = sf.read(D + "alt.wav", dtype="float32"); n = len(x)
import gc, resource
def new_sep(): return sherpa_onnx.OfflineSourceSeparation(sherpa_onnx.OfflineSourceSeparationConfig(model=sherpa_onnx.OfflineSourceSeparationModelConfig(
    uvr=sherpa_onnx.OfflineSourceSeparationUvrModelConfig(model="/home/claude/jb/ton/models/sep/UVR-MDX-NET-Inst_HQ_5.onnx"), num_threads=2)))
L, O = 15 * sr, 1 * sr; mus = np.zeros_like(x); wsum = np.zeros(n, np.float32); t = time.time(); a = 0
while a < n:
    b = min(n, a + L); seg = x[a:b]
    sep = new_sep(); out = sep.process(sample_rate=sr, samples=np.ascontiguousarray(seg.T)); m = np.asarray(out.stems[0].data, dtype=np.float32).T
    m = np.pad(m, ((0, max(0, len(seg) - len(m))), (0, 0)))[: len(seg)]
    w = np.ones(len(seg), np.float32)
    if a > 0: w[:O] = np.linspace(0, 1, O)
    if b < n: w[-O:] = np.minimum(w[-O:], np.linspace(1, 0, O))
    mus[a:b] += m * w[:, None]; wsum[a:b] += w; del sep, out; gc.collect()
    print(f"  {b / sr:6.1f} s, Speicher max {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB", flush=True)
    if b == n: break
    a = b - O
mus /= np.maximum(wsum, 1e-6)[:, None]
sf.write(D + "hq5_musik.wav", mus, sr, subtype="FLOAT"); sf.write(D + "hq5_stimme.wav", x - mus, sr, subtype="FLOAT")
print(f"{film}: {time.time() - t:.0f} s für {n / sr:.0f} s Ton")
