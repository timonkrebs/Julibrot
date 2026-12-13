# Bett fertig machen: Ein-/Ausblenden, Lautheit −18 LUFS, Spitze prüfen; Gegenprobe mit Whisper (erkennt es im Bett noch Sprache?)
import sys, json, subprocess, re; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
OUT = '/home/claude/fhnw/musik'; SR = 44100; TARGET = -16.0; FADE_OUT = 3.0
x, sr = sf.read(f'{OUT}/bett_roh.wav', dtype='float32'); n = len(x)
env = np.ones(n, np.float32); k = int(0.02 * SR); env[:k] = np.linspace(0, 1, k) ** 2
k = int(FADE_OUT * SR); t = np.linspace(0, 1, k); env[-k:] = (0.5 + 0.5 * np.cos(np.pi * t)) ** 1.5      # weich ausklingen
y = x * env[:, None]
def lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
sf.write(f'{OUT}/_t.wav', y, SR, subtype='FLOAT'); I, pk = lufs(f'{OUT}/_t.wav'); g = TARGET - I
y2 = y * 10 ** (g / 20); sf.write(f'{OUT}/bett.wav', y2, SR, subtype='PCM_24'); I2, pk2 = lufs(f'{OUT}/bett.wav')
print('roh %.1f LUFS, Spitze %.1f dBTP → Verstärkung %+.1f dB → %.1f LUFS, Spitze %.1f dBTP, Länge %.3f s' % (I, pk, g, I2, pk2, n / SR))
if 'whisper' in sys.argv:
    import sherpa_onnx
    W = '/home/claude/jb/ton/models/whisper/sherpa-onnx-whisper-small/'
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + 'small-encoder.int8.onnx', decoder=W + 'small-decoder.int8.onnx', tokens=W + 'small-tokens.txt', language='de', task='transcribe', num_threads=2)
    def hear(a):
        a = resample_poly(a.astype(np.float64), 160, 441).astype(np.float32); s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s); return s.result.text.strip()
    mono = y2.mean(axis=1) * 4
    for a in range(0, int(n / SR), 20): print('  Bett %2d–%2d s: «%s»' % (a, min(a + 20, n // SR), hear(mono[a * SR:(a + 20) * SR])))
    o, _ = sf.read('/home/claude/jb/ton/film/de-viewer/alt.wav', dtype='float32', start=int(203 * SR), frames=20 * SR)
    print('  Gegenstück (Film-Ton mit Sprecher, 203–223 s): «%s»' % hear(o.mean(axis=1)))
