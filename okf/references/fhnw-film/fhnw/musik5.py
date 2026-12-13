# Bett 2 prüfen und auf −16 LUFS bringen: Akkorde je Takt, Schlussakkord, Töne der Orgel, Nähte, Gegenprobe mit Whisper
import sys, json, subprocess, re; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, soundfile as sf, musik
from scipy.signal import resample_poly
OUT = musik.OUT; SR = musik.SR; import os; TAG = os.environ.get('BETT', '2'); P = json.load(open(f'{OUT}/plan{TAG}.json')); DROP, END, BAR = P['drop'], P['end'], P['bar']
x, _ = sf.read(f'{OUT}/bett{TAG}_roh.wav', dtype='float32'); mono = x.mean(axis=1); N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
def chroma(seg, lo=60, hi=1200):
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR); ok = (f > lo) & (f < hi)
    c = np.bincount(np.round(69 + 12 * np.log2(f[ok] / 440)).astype(int) % 12, weights=S[ok], minlength=12); return c / c.sum()
top = lambda c, k=3: '+'.join(N[i] for i in np.argsort(-c)[:k])
want = ['i', 'i', 'VI', 'III', 'iv', 'V'] + ['iv', 'iv', 'i', 'i', 'VI', 'III', 'iv', 'V'] * 2
ROOT = {'i': 11, 'VI': 7, 'III': 2, 'iv': 4, 'V': 6}; okb = 0; rows = []
for b, deg in enumerate(want):
    seg = mono[int((DROP + b * BAR) * SR):int((DROP + (b + 1) * BAR) * SR)]; bass = chroma(seg, 40, 130); r = int(np.argmax(bass)); okb += r == ROOT[deg]; rows.append(f'{deg}:{N[r]}')
print('Bass je Takt (Stufe:gemessen):', ' '.join(rows), '| richtig', okb, 'von', len(want))
print('Titel-Takte, stärkste Töne:', [top(chroma(mono[int(b * DROP / 4 * SR):int((b + 1) * DROP / 4 * SR)], 100, 2500), 4) for b in range(4)])
print('Schlussakkord %.1f–%.1f s:' % (END + 0.3, END + 1.5), top(chroma(mono[int((END + 0.3) * SR):int((END + 1.5) * SR)], 60, 3000), 4), '| Bass', top(chroma(mono[int((END + 0.3) * SR):int((END + 1.5) * SR)], 30, 130), 1))
def pitch(seg, fmin=700, fmax=1700):
    seg = seg - seg.mean(); ac = np.correlate(seg, seg, 'full')[len(seg) - 1:]; lo, hi = int(SR / fmax), int(SR / fmin); return SR / (lo + int(np.argmax(ac[lo:hi])))
from scipy.signal import butter, sosfilt
hp = sosfilt(butter(4, 800, 'highpass', fs=SR, output='sos'), mono[:int(6 * SR)])
got = []
for t_, m_ in P['toccata']:
    f = pitch(hp[int((t_ + 0.06) * SR):int((t_ + 0.2) * SR)]); mi = int(round(69 + 12 * np.log2(f / 440))); got.append(N[mi % 12] + str(mi // 12 - 1) + ('' if mi == m_ else '!'))
print('Orgel, gemessene Töne:', ' '.join(got))
def lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
I, pk = lufs(f'{OUT}/bett{TAG}_roh.wav'); g = -16.0 - I; y = x * 10 ** (g / 20); sf.write(f'{OUT}/bett{TAG}.wav', y, SR, subtype='PCM_24'); I2, pk2 = lufs(f'{OUT}/bett{TAG}.wav')
print('roh %.1f LUFS → %+.1f dB → %.1f LUFS, Spitze %.1f dBTP, Länge %.2f s' % (I, g, I2, pk2, len(x) / SR))
print('Pegel je 0.5 s ab %.1f s:' % (END - 3), ' '.join('%.0f' % q for q in musik.rms_db(y.mean(axis=1)[int((END - 3) * SR):], 0.5)))
print('Pegel je 0.5 s, 0–10 s:', ' '.join('%.0f' % q for q in musik.rms_db(y.mean(axis=1)[:int(10 * SR)], 0.5)))
if 'whisper' in sys.argv:
    import sherpa_onnx
    W = '/home/claude/jb/ton/models/whisper/sherpa-onnx-whisper-small/'
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W + 'small-encoder.int8.onnx', decoder=W + 'small-decoder.int8.onnx', tokens=W + 'small-tokens.txt', language='de', task='transcribe', num_threads=2)
    def hear(a):
        a = resample_poly(a.astype(np.float64), 160, 441).astype(np.float32); s = rec.create_stream(); s.accept_waveform(16000, a); rec.decode_stream(s); return s.result.text.strip()
    m2 = y.mean(axis=1) * 3
    for a in range(0, int(len(m2) / SR), 20): print('  Whisper %2d–%2d s: «%s»' % (a, min(a + 20, len(m2) // SR), hear(m2[a * SR:(a + 20) * SR])))
