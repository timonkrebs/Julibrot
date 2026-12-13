"""Neue Sprecherspur zu einem Film und neue Mischung.
Aufruf: python3 vertonen.py <film> [--nur-plan]
Liest film/<film>/saetze.json (alte Starts je Sprechtext), hq5_stimme.wav / hq5_musik.wav, schreibt neu_stimme.wav, neu_mix.wav, plan_neu.json.
Deutsch: Thorsten (ruhig) mit erweiterter Lautkorrektur, beste von bis zu drei Aufnahmen nach Whisper. Englisch: Kokoro af_heart (misaki)."""
import sys, json, re, difflib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, "/home/claude/jb/ton/src")
import stimme
from hoeren import hear, words, db
film = sys.argv[1]; D = f"/home/claude/jb/ton/film/{film}/"; P = json.load(open(D + "saetze.json")); lang = P["lang"]; SR = 44100
GAP, MIN_DE, MIN_EN = 0.35, 0.95, 1.12
# ── Deutsch: Tabellen wie in der gewählten Hörprobe (Kaninchen Fassung 3, Buddhabrot Fassung 2) ──
stimme.SS = {k: v for k, v in stimme.SS.items() if k != "Kaninchen"}
stimme.FIX.update({
    "solchen": "zˈɔlçən", "Schubs": "ʃˈʊps", "woanders": "voːˈandɜs", "Gegenpunkt": "ɡˈeːɡənpˌʊŋkt", "Dazwischen": "datsvˈɪʃən", "dazwischen": "datsvˈɪʃən",
    "Realteil": "reˈɑːltˌaɪl", "malnehmen": "mˈɑːlneːmən", "malgenommen": "mˈɑːlɡənˌɔmən", "Stapelt": "ʃtˈɑːpəlt", "stapelt": "ʃtˈɑːpəlt",
    "zufällig": "tsˈuːfɛlɪç", "zuläuft": "tsˈuːlɔøft", "dunkelblau": "dˈʊŋkəlblˌaʊ", "Explorer": "ɛksplˈoːrɜ", "Julia": "jˈuːlɪa",
    "Julia-Menge": "jˈuːlɪamˌɛŋə", "Julia-Mengen": "jˈuːlɪamˌɛŋən", "Träp": "trˈɛp",
    "Kaninchen": "kanˈiːnʃən", "Buddhabrot": "bˈuːdabrˌoːt", "Buddhabrote": "bˈuːdabrˌoːtə", "Buddhabrots": "bˈuːdabrˌoːts", "Nebulabrot": "nˈeːbulabrˌoːt",
    "Sweep": "swˈiːp", "Presets": "pɾˈiːsɛts", "Offset": "ˈɔfsɛt", "Vier-D-Offset": "fˈiːɾdeːˈɔfsɛt", "Dendriten": "dɛndrˈiːtən"})
stimme._wrong.clear()
def sim(a, b):
    A, B = words(a), words(b)
    return difflib.SequenceMatcher(None, A, B, autojunk=False).ratio() if A and B else 0.0
def norm_txt(t): return re.sub(r"\bz null\b", "z0", t.lower())
def synth_de(text, scale):
    best = None
    for k in range(3):
        a, rate, sents, hits = stimme.say("hoch", text, None, scale, 0.55, 0.75)
        s = sim(norm_txt(hear(a, rate, "de")), norm_txt(text).replace("z null", "z0"))
        if best is None or s > best[0]: best = (s, a, rate, hits)
        if s >= 0.9: break
    return best
_k = None
def synth_en(text, speed):
    global _k
    import englisch2 as E2
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(E2.M + "kokoro-v1.0.onnx", E2.M + "voices-v1.0.bin")
    ph, guess = E2.laute(text); a, rate = _k.create(ph, voice="af_heart", speed=speed, lang="en-us", is_phonemes=True)
    a = stimme.trim(np.asarray(a, dtype=np.float32), rate); return sim(hear(a, rate, "en"), text), a, rate, guess
import hashlib, pathlib, pickle
CACHE = pathlib.Path("/home/claude/jb/ton/cache"); CACHE.mkdir(exist_ok=True)
def cached(fn, text, t):
    f = CACHE / (hashlib.sha1(f"{fn.__name__}|{text}|{t:.3f}|v1".encode()).hexdigest()[:20] + ".pkl")
    if f.exists(): return pickle.loads(f.read_bytes())
    r = fn(text, t); f.write_bytes(pickle.dumps(r)); return r
def make(text, room):
    """Sprechen und, wenn nötig, schneller, bis es in room Sekunden passt."""
    if lang == "de":
        scale = 1.10
        while True:
            s, a, rate, info = cached(synth_de, text, scale); d = len(a) / rate
            if d <= room or scale <= MIN_DE: return s, a, rate, info, scale
            scale = max(MIN_DE, round(scale * max(0.9, room / d) - 0.005, 3))
    speed = 1.0
    while True:
        s, a, rate, info = cached(synth_en, text, speed); d = len(a) / rate
        if d <= room or speed >= MIN_EN: return s, a, rate, info, speed
        speed = min(MIN_EN, round(speed * min(1.12, d / room) + 0.005, 3))
S = P["saetze"]; T = P["texte"]; end_film = P["ende"]; plan = []; t_prev = -9
for n, r in enumerate(S):
    start = max(r["start"], t_prev + GAP)
    limit = (S[n + 1]["start"] - GAP) if n + 1 < len(S) else end_film - 1.0
    s, a, rate, info, tempo = make(T[r["text_nr"]], max(0.5, limit - start))
    a = resample_poly(a, SR // 50, rate // 50).astype(np.float32) if rate != SR else a
    d = len(a) / SR; t_prev = start + d
    plan.append(dict(nr=r["text_nr"], start=round(start, 3), end=round(start + d, 3), alt=[r["start"], r["end"]], limit=round(limit, 2), tempo=tempo, erkannt=round(s, 2), info=info, text=T[r["text_nr"]], audio=a))
    print(f"#{r['text_nr']:2d} {start:7.2f}–{start + d:7.2f} (alt {r['start']:.2f}–{r['end']:.2f}, Grenze {limit:.2f}) Tempo {tempo} erkannt {s:.2f}" + ("  ÜBERLAUF %.2f s" % (start + d - limit) if start + d > limit + 0.05 else ""))
# ── Spur und Mischung ──
alt_v, sr0 = sf.read(D + "hq5_stimme.wav", dtype="float32"); mus, _ = sf.read(D + "hq5_musik.wav", dtype="float32"); N = len(mus); assert sr0 == SR
voice = np.zeros(N, np.float32)
for p in plan:
    i = int(p["start"] * SR); voice[i:i + len(p["audio"])] += p["audio"][: max(0, N - i)]
def active(sig_mask_segments, pad_a=0.05, pad_b=0.15):
    m = np.zeros(N, bool)
    for a, b in sig_mask_segments: m[max(0, int((a - pad_a) * SR)): int((b + pad_b) * SR)] = True
    return m
old_act = active([(r["start"], r["end"]) for r in S]); new_act = active([(p["start"], p["end"]) for p in plan])
lv_old = db(alt_v[old_act].mean(axis=1)); lv_new = db(voice[new_act]); g_voice = 10 ** ((lv_old - lv_new) / 20); voice *= g_voice
# Einzelne sehr kurze Spitzen der Stimme (Knackser, v. a. Kokoro) weich abrunden, bevor sie den Begrenzer der Mischung auslösen
thr = 10 ** ((lv_old + 18) / 20); k = 0.8 * thr; a = np.abs(voice); over = a > k
voice[over] = np.sign(voice[over]) * (k + (thr - k) * np.tanh((a[over] - k) / (thr - k)))
print(f"Stimme: {int(over.sum())} Abtastwerte über {20 * np.log10(k):.1f} dB weich abgerundet")
# Musik: wie stark war sie beim alten Sprechen abgesenkt? (Pegel in 0.5-s-Fenstern, Median)
def lev(mask):
    w = int(0.5 * SR); L = []
    for i in range(0, N - w, w):
        if mask[i:i + w].all(): L.append(db(mus[i:i + w]))
    return np.median(L) if L else np.nan
duck = float(np.clip(lev(~old_act) - lev(old_act), 4, 16)) if not np.isnan(lev(old_act)) else 11.0
target = np.where(new_act & ~old_act, -duck, 0.0).astype(np.float32)
# sanfte Übergänge: 80 ms runter, 350 ms wieder hoch (in dB, auf 10-ms-Raster)
hop = int(0.01 * SR); tg = target[::hop]; g = np.zeros_like(tg); cur = 0.0
for i, v in enumerate(tg):
    k = 0.01 / 0.08 if v < cur else 0.01 / 0.35; cur += (v - cur) * min(1.0, k); g[i] = cur
gain = 10 ** (np.repeat(g, hop)[:N] / 20); gain = np.pad(gain, (0, N - len(gain)), constant_values=gain[-1])
mix = mus * gain[:, None] + voice[:, None]
sf.write(D + "neu_stimme.wav", voice, SR, subtype="FLOAT"); sf.write(D + "neu_mix_roh.wav", mix, SR, subtype="FLOAT")
json.dump(dict(film=film, lang=lang, duck_db=round(duck, 1), stimme_gain_db=round(20 * np.log10(g_voice), 1), plan=[{k: v for k, v in p.items() if k != "audio"} for p in plan]), open(D + "plan_neu.json", "w"), ensure_ascii=False, indent=1)
print(f"Musik war beim Sprechen um {duck:.1f} dB abgesenkt; neue Stimme {20 * np.log10(g_voice):+.1f} dB angepasst; Überläufe: {sum(1 for p in plan if p['end'] > p['limit'] + 0.05)}")
