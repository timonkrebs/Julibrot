"""Neue Mischung auf die Lautheit des Originals bringen, als AAC kodieren und ohne Neukodierung des Bildes in die Filmdatei(en) setzen.
Aufruf: python3 fertig.py <film> <original.mp4> [weitere Kopie desselben Films, z. B. AV1] -> out_filme/<name>.mp4, mit Prüfungen."""
import os, sys, json, subprocess, re, pathlib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
film = sys.argv[1]; vids = sys.argv[2:]; D = f"/home/claude/jb/ton/film/{film}/"; OUT = pathlib.Path("/home/claude/jb/ton/out_filme")
def run(*a): return subprocess.run(list(a), capture_output=True, text=True)
def loud(path):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]); return I, TP
I_alt, TP_alt = loud(D + "alt.wav")
x, sr = sf.read(D + "neu_mix_roh.wav", dtype="float32"); tmp = D + "_t.wav"; sf.write(tmp, x, sr, subtype="FLOAT"); I_neu, _ = loud(tmp)
x *= 10 ** ((I_alt - I_neu) / 20)
def limit(x, sr, ceil_db=-2.0):
    """Begrenzer mit Vorschau: Spitzenpegel je 1 ms (4fach überabgetastet), Absenkung 5 ms vorher einsetzend, 120 ms Erholung."""
    ceil = 10 ** (ceil_db / 20); hop = sr // 1000
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(axis=1); n = len(x) // hop
    blk = np.array([pk[4 * i * hop: 4 * (i + 1) * hop].max() for i in range(n)] + [pk[4 * n * hop:].max() if len(pk) > 4 * n * hop else 0])
    need = np.minimum(1.0, ceil / np.maximum(blk, 1e-9))
    need = np.minimum.reduce([np.roll(need, -k) for k in range(0, 6)])          # 5 ms Vorschau
    g = np.empty_like(need); cur = 1.0; rel = 1 - np.exp(-1 / 120)
    for i, v in enumerate(need):
        cur = v if v < cur else cur + (v - cur) * rel; g[i] = cur
    gs = np.interp(np.arange(len(x)), np.arange(len(g)) * hop + hop / 2, g)
    return (x * gs[:, None]).astype(np.float32), float(1 - gs.min())
x, red = limit(x, sr, float(os.environ.get("CEIL", "-2.0"))); print(f"  Begrenzer: höchstens {20 * np.log10(1 - red + 1e-9):.1f} dB abgesenkt")
x48 = resample_poly(x, 160, 147, axis=0).astype(np.float32); sf.write(D + "neu_mix48.wav", x48, 48000, subtype="FLOAT")
m4a = D + "neu_ton.m4a"; r = run("ffmpeg", "-y", "-loglevel", "error", "-i", D + "neu_mix48.wav", "-c:a", "aac", "-b:a", os.environ.get("KBIT", "96") + "k", m4a); assert r.returncode == 0, r.stderr
I_f, TP_f = loud(m4a); print(f"{film}: Lautheit alt {I_alt:.1f} LUFS (Spitze {TP_alt:.1f}), neu {I_f:.1f} LUFS (Spitze {TP_f:.1f})")
for v in vids:
    name = pathlib.Path(v).stem; o = OUT / f"{name}.mp4"; part = OUT / f"{name}.part.mp4"
    r = run("ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", m4a, "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-shortest", "-movflags", "+faststart", str(part)); assert r.returncode == 0, r.stderr
    part.rename(o)
    md5 = lambda f: run("ffmpeg", "-loglevel", "error", "-i", f, "-map", "0:v", "-c", "copy", "-f", "md5", "-").stdout.strip()
    dur = lambda f: float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
    same = md5(v) == md5(str(o)); size = o.stat().st_size
    print(f"  {o.name}: {size / 1048576:.2f} MiB {'(zu gross!)' if size > 20 * 1048576 else ''}, Bild unverändert: {'ja' if same else 'NEIN'}, Dauer {dur(v):.2f} → {dur(str(o)):.2f} s")
