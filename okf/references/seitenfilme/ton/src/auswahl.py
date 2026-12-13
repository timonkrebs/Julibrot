"""Auswahl-Hörprobe: je drei Schreibweisen für «Kaninchen» und «Buddhabrot» mit der ruhigen Stimme, davor jeweils die Nummer gesprochen."""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import voice, trim
from piper import SynthesisConfig
v = voice("hoch"); rate = v.config.sample_rate
cfg = SynthesisConfig(speaker_id=None, length_scale=1.10, noise_scale=0.55, noise_w_scale=0.75, normalize_audio=False)
def speak(ph):
    a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(ph)), cfg), dtype=np.float32)
    return trim(a / 32768.0 if np.abs(a).max() > 4 else a, rate)
def phon(text): return ["".join(s) for s in v.phonemize(text)]
exec(open("/home/claude/jb/ton/src/gegenprobe.py").read().split("plan = json.load")[0])
def best_take(ph_sentence, want, tries=6):
    """Mehrere Durchgänge sprechen und den ersten nehmen, den die Rückerkennung richtig versteht (so würde ich es auch im Film machen)."""
    log = []
    for k in range(tries):
        a = speak(ph_sentence); h = " ".join(norm(hear(a, rate))); log.append(h)
        if all(w in h for w in want): return a, k + 1, log
    return a, 0, log
WANT = {"kaninchen": ["kaninchen"], "buddhabrot": ["buddha", "brot"]}
NUM = {1: "ˈaɪns.", 2: "tsvˈaɪ.", 3: "drˈaɪ."}
SETS = {
 "kaninchen": ("jˌɛtst blˈaɪpt tsˈeː fˈɛst, hˈiːɾ das {}.", ["kanˈiːnçjən", "kanˈiːnʃjən", "kanˈiːnʃən"]),
 "buddhabrot": ("das ɪst das {}: ˌaɪnə lˈaŋtsˌaɪtbəlˌɪçtʊŋ ˈalɜ flˈiːəndən bˈɑːnən.", ["bˈʊdɑː brˌoːt", "bˈuːdabrˌoːt", "bˈuːdɑː brˌoːt"]),
}
print("Rahmen:", phon("Das ist das Buddhabrot: eine Langzeitbelichtung aller fliehenden Bahnen."), phon("Eins. Zwei. Drei."))
plan = {}
for key, (frame, alts) in SETS.items():
    parts = [np.zeros(int(0.3 * rate), np.float32)]; t = 0.3; ent = []
    for i, ph in enumerate(alts, 1):
        n = speak(NUM[i]); s, took, log = best_take(frame.format(ph), WANT[key])
        print(f"   {key} {i} {ph}: Durchgang {took or 'keiner'} | " + " / ".join(x[-34:] if key == "kaninchen" else x[:30] for x in log))
        ent.append(dict(nr=i, laute=ph, start=round(t + len(n) / rate + 0.45, 2), end=round(t + len(n) / rate + 0.45 + len(s) / rate, 2)))
        parts += [n, np.zeros(int(0.45 * rate), np.float32), s, np.zeros(int(1.0 * rate), np.float32)]; t += len(n) / rate + 0.45 + len(s) / rate + 1.0
    x = np.concatenate(parts); act = x[np.abs(x) > 0.01]; x = x * (10 ** (-20 / 20) / float(np.sqrt((act ** 2).mean())))
    if np.abs(x).max() > 0.97: x *= 0.97 / np.abs(x).max()
    sf.write(f"out/auswahl-{key}.wav", x, rate, subtype="PCM_16"); plan[key] = ent
    print(f"== {key}: {len(x) / rate:.1f} s", [(e['nr'], e['laute'], e['start'], e['end']) for e in ent])
json.dump(plan, open("out/plan_auswahl.json", "w"), ensure_ascii=False, indent=1)
