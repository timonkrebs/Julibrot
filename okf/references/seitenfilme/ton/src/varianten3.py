"""Zweite Runde «Kaninchen» (ruhige Stimme): weitere Schreibweisen, dazu Tempo und Rauschanteil. Je acht Durchgänge."""
import sys, re, collections, numpy as np
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import voice, trim
from piper import SynthesisConfig
exec(open("/home/claude/jb/ton/src/gegenprobe.py").read().split("plan = json.load")[0])
v = voice("hoch"); rate = v.config.sample_rate
def speak(ph, scale=1.10, noise=0.55, nw=0.75):
    cfg = SynthesisConfig(speaker_id=None, length_scale=scale, noise_scale=noise, noise_w_scale=nw, normalize_audio=False)
    a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(ph)), cfg), dtype=np.float32)
    return trim(a / 32768.0 if np.abs(a).max() > 4 else a, rate)
N = 8; frame = "jˌɛtst blˈaɪpt tsˈeː fˈɛst, hˈiːɾ das {}."; rx = r"das\s*(.*)$"
ALTS = [("kanˈiːnçən", {}), ("kanˈiːnçən", dict(scale=1.3)), ("kanˈiːnçən", dict(noise=0.3, nw=0.4)), ("kanˈiːnçən", dict(scale=1.25, noise=0.3, nw=0.4)),
        ("kanˈiːntççən", {}), ("kanˈiːntççən", dict(noise=0.3, nw=0.4)), ("kanˈiːntçən", dict(noise=0.3, nw=0.4)),
        ("kanˈiːnxən", {}), ("kanˈiːnʃən", {}), ("kanˈiːnçççən", {}), ("kanˈiːnçˌən", {}), ("kanˈiːnjçən", {}), ("kanˈiːnçjən", dict(noise=0.3, nw=0.4)),
        ("kanˈiːnɪçən", dict(noise=0.3, nw=0.4)), ("kanˈiːn.çən", {}), ("kanˈiːŋçən", {}), ("kanˈiːɲçən", {}), ("kanˈiːnçn", {}), ("kanˈiːnçeːn", {})]
pm = v.config.phoneme_id_map
for ph, kw in ALTS:
    miss = [c for c in ph if c not in pm]
    if miss: print(f"   {ph:16s} übersprungen, unbekannt: {miss}"); continue
    got = collections.Counter()
    for k in range(N):
        h = hear(speak(frame.format(ph), **kw), rate); m = re.search(rx, " ".join(norm(h)))
        got[(m.group(1) if m else "?? " + " ".join(norm(h))[-24:])[:22]] += 1
    print(f"   {ph:16s} {str(kw):38s} " + ", ".join(f"{k} ×{n}" for k, n in got.most_common(5)))
