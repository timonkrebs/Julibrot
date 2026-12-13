"""Schreibweisen für «Kaninchen» und «Buddhabrot» mit der ruhigen Stimme: je fünf Durchgänge, Rückerkennung mit Whisper small."""
import sys, re, collections, numpy as np
sys.path.insert(0, "/home/claude/jb/ton/src")
import stimme
from stimme import voice, trim
from piper import SynthesisConfig
exec(open("/home/claude/jb/ton/src/gegenprobe.py").read().split("plan = json.load")[0])
v = voice("hoch"); rate = v.config.sample_rate
cfg = SynthesisConfig(speaker_id=None, length_scale=1.10, noise_scale=0.55, noise_w_scale=0.75, normalize_audio=False)
def speak(ph):
    a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(ph)), cfg), dtype=np.float32)
    return trim(a / 32768.0 if np.abs(a).max() > 4 else a, rate)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
CASES = [
 ("Kaninchen", "jˌɛtst blˈaɪpt tsˈeː fˈɛst, hˈiːɾ das {}.", r"das\s*(.*)$",
  ["kanˈiːnçən", "kanˈiːntçən", "kanˈiːnççən", "kanˈɪnçən", "kanˈiːnçjən", "kanˈiːndçən", "kaniːnçən", "kanˈiːnɕən", "kanˈiːn tçən", "kanˈiːntççən"]),
 ("Buddhabrot", "das ɪst das {}: ˌaɪnə lˈaŋtsˌaɪtbəlˌɪçtʊŋ.", r"das ist das\s*(.*?)\s+eine",
  ["bˈʊdabrˌoːt", "bˈʊdɑːbrˌoːt", "bˈuːdɑːbrˌoːt", "bˈuːdabrˌoːt", "bˈʊdhɑːbrˌoːt", "bˈʊddɑːbrˌoːt", "bˈʊdɑː brˌoːt", "bˈuːdɑː brˈoːt", "bˈʊdaːbrˌoːt"]),
]
for word, frame, rx, alts in CASES:
    print("==", word)
    for ph in alts:
        got = collections.Counter()
        for k in range(N):
            h = hear(speak(frame.format(ph)), rate); m = re.search(rx, " ".join(norm(h)))
            got[(m.group(1) if m else "?? " + " ".join(norm(h))[-28:])[:26]] += 1
        print(f"   {ph:18s} " + ", ".join(f"{k} ×{n}" for k, n in got.most_common()))
