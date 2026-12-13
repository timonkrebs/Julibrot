"""Äusserungen der alten Stimme im abgetrennten Stimmanteil finden.
segmente(film, modell) -> Liste (start, ende) in Sekunden; Pausen unter `fuge` s werden überbrückt."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
def huelle(film, modell="spleeter", hop=0.01):
    x, sr = sf.read(f"/home/claude/jb/ton/film/{film}/{modell}_stimme.wav", dtype="float32"); x = x.mean(axis=1)
    x = sosfiltfilt(butter(4, [150, 5000], "bandpass", fs=sr, output="sos"), x).astype(np.float32)
    h = int(hop * sr); n = len(x) // h; e = np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(e), hop
def segmente(film, modell="spleeter", fuge=0.15, schwelle=None, minlen=0.12):
    e, hop = huelle(film, modell); top = np.percentile(e, 95); thr = (top - 32) if schwelle is None else schwelle
    act = e > thr; segs = []; i = 0; n = len(act)
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            segs.append([i * hop, j * hop]); i = j
        else: i += 1
    out = []
    for s in segs:
        if out and s[0] - out[-1][1] < fuge: out[-1][1] = s[1]
        else: out.append(s)
    return [(round(a, 2), round(b, 2)) for a, b in out if b - a >= minlen], thr, top
if __name__ == "__main__":
    film = sys.argv[1]; modell = sys.argv[2] if len(sys.argv) > 2 else "spleeter"
    segs, thr, top = segmente(film, modell); gaps = np.array([b[0] - a[1] for a, b in zip(segs, segs[1:])])
    print(f"{film} {modell}: Schwelle {thr:.1f} dB (95 %: {top:.1f}), {len(segs)} Stücke, gesprochen {sum(b - a for a, b in segs):.1f} s")
    h, edges = np.histogram(gaps, bins=[0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.8, 1.2, 2, 4, 8, 60])
    print("Pausen:", " ".join(f"{a:.2f}–{b:.2f}: {k}" for a, b, k in zip(edges, edges[1:], h) if k))
