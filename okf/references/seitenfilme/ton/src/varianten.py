"""Für Wörter, die die Gegenprobe trotz richtiger Lautschrift anders versteht: Schreibweisen der Laute durchprobieren (ruhige Stimme),
je drei Durchgänge, und zählen, wie oft das Wort richtig zurückkommt."""
import sys, re, numpy as np
sys.path.insert(0, "/home/claude/jb/ton/src")
import stimme
from stimme import voice, trim
from piper import SynthesisConfig
exec(open("/home/claude/jb/ton/src/gegenprobe.py").read().split("plan = json.load")[0])
name = sys.argv[1] if len(sys.argv) > 1 else "hoch"; spk = stimme.EMO["amused"] if name == "emo" else None
v = voice(name); rate = v.config.sample_rate
cfg = SynthesisConfig(speaker_id=spk, length_scale=1.10 if name == "hoch" else 0.97, noise_scale=0.55 if name == "hoch" else 0.667, noise_w_scale=0.75 if name == "hoch" else 0.8, normalize_audio=False)
def speak(ph):
    a = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(ph)), cfg), dtype=np.float32)
    return trim(a / 32768.0 if np.abs(a).max() > 4 else a, rate)
CASES = [
 ("solchen", "ˌaʊs {} bˈɑːnən lˈasən zɪç aʊf drˈaɪ ˈɑːɾtən bˈɪldɜ mˈaxən.", ["zˈɔlçən", "zˈoːlçən", "zˈɔl çən", "zˈɔlɪçən", "zˈɔlçɛn"]),
 ("kaninchen", "jˌɛtst blˈaɪpt tsˈeː fˈɛst, hˈiːɾ das {}.", ["kanˈiːnçən", "kanˈiːn çən", "kanˈiːnçɛn", "kɑnˈiːnçən", "kˈɑnɪʲənçən", "kanˈiːnɪçən"]),
 ("schubs", "ɡˈiːp dɛɾ bˈɑːn ˌaɪnən vˈɪntsɪɡən {}.", ["ʃˈʊps", "ʃˈuːps", "ʃˈʊbs", "ʃˈʊpz"]),
 ("woanders", "diːzˈɛlbən bˈɑːnən, ˌɑːbɜ diː fˈaɾbə lˈandət {}.", ["voːˈandɜs", "vˈoːandɜs", "voˈandɜs"]),
 ("realteil", "nɑːx rˈɛçts lˈɔøft dɛɾ {} fɔn tsˈeː.", ["reˈɑːltˌaɪl", "rˈeːaltˌaɪl", "reːˈɑːltˌaɪl", "rɛˈɑːltˌaɪl"]),
 ("buddhabrot", "ˈɔɾbɪt trˈɛp, ˈantsˌiːʊŋ ʊnt {}.", ["bˈʊdabrˌoːt", "bˈʊdhabrˌoːt", "bˈʊdɑːbrˌoːt", "bˈʊda brˈoːt"]),
 ("malnehmen", "tsvˈaɪ pfˈaɪlə {} hˈaɪst: lˈɛŋən tsuːzˈaməntsˌɛːlən.", ["mˈɑːlneːmən", "mˈalneːmən", "mˈɑːl nˌeːmən"]),
]
for word, frame, alts in CASES:
    print("==", word)
    for ph in alts:
        ok = 0; heard = []
        for k in range(3):
            h = hear(speak(frame.format(ph)), rate); heard.append(h); ok += word in "".join(norm(h)) or word in " ".join(norm(h))
        print(f"   {ph:16s} {ok}/3   {heard[0][:70]} | {heard[1][-34:]} | {heard[2][-34:]}")
