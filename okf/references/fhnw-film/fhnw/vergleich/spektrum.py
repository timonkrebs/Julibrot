# Film 9 und Film 10 übereinandergelegt: Frequenzen über die Zeit (Sekunde 7–15). Grau = in beiden gleich (dunkler = lauter), Blau = in Film 10 leiser, Rot = lauter.
import sys, math, numpy as np, soundfile as sf, scipy.signal as sg, scipy.ndimage as ndi
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T_A, T_B = 7.0, 15.0; F_LO, F_HI = 80.0, 12000.0; D_MAX = 12.0; IMPACT = 8.2156
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'; BLUE, RED = '#257de0', '#ec4647'
def load(p):
    x, sr = sf.read(p); return x, sr
def power(x, sr):
    NP, HOP = 4096, 220; pad = NP // 2; i0 = int(T_A * sr) - pad; i1 = int(T_B * sr) + pad
    P = 0
    for ch in range(x.shape[1]):
        f, t, Z = sg.stft(x[i0:i1, ch], sr, nperseg=NP, noverlap=NP - HOP, window='hann', boundary=None, padded=False); P = P + np.abs(Z) ** 2 / x.shape[1]
    return f, T_A + t - pad / sr, P                                    # Zeit der Fenstermitte
def to_log(f, P, rows=900):
    edges = np.geomspace(F_LO, F_HI, rows + 1); out = np.empty((rows, P.shape[1]))
    for r in range(rows):
        a, b = edges[r], edges[r + 1]; sel = np.where((f >= a) & (f < b))[0]
        if len(sel) >= 1: out[r] = P[sel].mean(axis=0)
        else:
            c = math.sqrt(a * b); j = np.searchsorted(f, c); w = (c - f[j - 1]) / (f[j] - f[j - 1]); out[r] = (1 - w) * P[j - 1] + w * P[j]
    return edges, out
# OKLCH → sRGB
def oklch_to_rgb(L, C, h):
    a = C * np.cos(h); b = C * np.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b; m_ = L - 0.1055613458 * a - 0.0638541728 * b; s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s; g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s; bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return np.stack([r, g, bb], axis=-1)
def lin_to_srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
def hue_of(hexc):
    c = np.array([int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]); c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[0] + 0.5363325363 * c[1] + 0.0514459929 * c[2]; m = 0.2119034982 * c[0] + 0.6806995451 * c[1] + 0.1073969566 * c[2]; s = 0.0883024619 * c[0] + 0.2817188376 * c[1] + 0.6299787005 * c[2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s); a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s; b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s; return math.atan2(b, a)
H_BLUE, H_RED = hue_of(BLUE), hue_of(RED)
def colour(v, s, cmax=0.19):
    """v: Lautstärke 0…1 (→ Helligkeit), s: Unterschied −1…+1 (→ Farbton und Sättigung; 0 = neutral grau)"""
    L = 0.985 - 0.70 * v ** 0.9; h = np.where(s < 0, H_BLUE, H_RED); C = np.abs(s) * cmax; lo = np.zeros_like(C); hi = C.copy()
    for _ in range(14):                                               # Sättigung so weit zurück, bis die Farbe darstellbar ist
        mid = (lo + hi) / 2; rgb = oklch_to_rgb(L, mid, h); ok = (rgb.min(axis=-1) >= -1e-4) & (rgb.max(axis=-1) <= 1 + 1e-4); lo = np.where(ok, mid, lo); hi = np.where(ok, hi, mid)
    full = oklch_to_rgb(L, C, h); okf = (full.min(axis=-1) >= -1e-4) & (full.max(axis=-1) <= 1 + 1e-4); Cuse = np.where(okf, C, lo)
    return lin_to_srgb(oklch_to_rgb(L, Cuse, h))
if __name__ == '__main__':
    src9, src10 = sys.argv[1], sys.argv[2]; out = sys.argv[3]; NA, NB = (sys.argv[4], sys.argv[5]) if len(sys.argv) > 5 else ('Film 9', 'Film 10'); VAR = sys.argv[6] if len(sys.argv) > 6 else 'beide'
    x9, sr = load(src9); x10, _ = load(src10); f, t, P9 = power(x9, sr); _, _, P10 = power(x10, sr)
    S9 = ndi.uniform_filter(P9, size=(3, 5)); S10 = ndi.uniform_filter(P10, size=(3, 5))
    edges, M = to_log(f, np.maximum(P9, P10)); _, L9 = to_log(f, S9); _, L10 = to_log(f, S10)
    MdB = 10 * np.log10(M + 1e-14); hi = np.percentile(MdB, 99.8); lo = hi - 58; v = np.clip((MdB - lo) / (hi - lo), 0, 1)
    D = 10 * np.log10((L10 + 1e-14) / (L9 + 1e-14)); s = np.clip(D / D_MAX, -1, 1) * np.clip((v - 0.10) / 0.22, 0, 1)
    img = colour(v, s)[::-1]                                          # oben = hohe Frequenz
    sel = t < IMPACT - 0.15; print('vor dem Einschlag: grösster Unterschied %.2f dB (soll ~0) | danach bis 15 s: Anteil der Bildpunkte mit mehr als 3 dB leiser %.1f %%, lauter %.1f %%' % (np.abs(D[:, sel][v[:, sel] > 0.3]).max(), 100 * ((D < -3) & (v > 0.3))[:, ~sel].mean() / max(1e-9, (v > 0.3)[:, ~sel].mean()), 100 * ((D > 3) & (v > 0.3))[:, ~sel].mean() / max(1e-9, (v > 0.3)[:, ~sel].mean())))
    np.save(out.replace('.png', '_D.npy'), D.astype(np.float32)); np.save(out.replace('.png', '_v.npy'), v.astype(np.float32))
    # ── Bild ──
    W, H, DPI = 1968, 1320, 200; plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8.6, 'axes.linewidth': 0.6})
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor='white'); ax = fig.add_axes([0.085, 0.105, 0.895, 0.665])
    ax.imshow(img, extent=[t[0], t[-1], math.log10(F_LO), math.log10(F_HI)], aspect='auto', interpolation='bilinear'); ax.set_xlim(T_A, T_B); ax.set_ylim(math.log10(F_LO), math.log10(F_HI))
    yt = [100, 200, 500, 1000, 2000, 5000, 10000]; ax.set_yticks([math.log10(q) for q in yt]); ax.set_yticklabels(['100 Hz', '200', '500', '1 kHz', '2', '5', '10 kHz'], color=INK2)
    ax.set_xticks(range(7, 16)); ax.set_xticklabels(['%d s' % q for q in range(7, 16)], color=INK2); ax.tick_params(length=3, width=0.6, color=AXIS)
    for sp in ax.spines.values(): sp.set_color(AXIS)
    ax.set_ylabel('Frequenz', color=INK2, labelpad=4); ax.set_xlabel('Zeit im Film', color=INK2, labelpad=3)
    if VAR == 'f13': ax.axvline(12.0, color=INK, lw=0.7, alpha=0.55, ls=(0, (3, 3)))
    ax.axvline(IMPACT, color=INK, lw=0.7, alpha=0.55, ymax=1.0); ax.annotate('Einschlag', xy=(IMPACT, 1.0), xycoords=('data', 'axes fraction'), xytext=(0, 3), textcoords='offset points', ha='center', va='bottom', color=INK, fontsize=8.2)
    box = dict(boxstyle='round,pad=0.28,rounding_size=0.6', fc='white', ec=AXIS, lw=0.5, alpha=0.93)
    LAB = {'beide': (('durchlaufende Sechzehntel-Linie', (7.08, 340), (8.72, 585)), ('Flöten-Gruppe', (7.08, 1500), (9.02, 1010)), ('Flöten-Gruppe', (11.25, 3050), (10.62, 1290))),
           'f13': (('Flöten setzen bei 11,97 s ein, mit dem Verdrehen', (8.9, 260), (12.05, 470)), ('Beginn des Verdrehens (12,0 s)', (12.2, 9000), (12.0, 6500))),
           'f11': (('durchlaufende Sechzehntel-Linie', (7.08, 340), (8.72, 585)), ('Flöten-Gruppe, jetzt ganz weg', (7.08, 1500), (9.0, 1010)), ('Flöten-Gruppe, jetzt ganz weg', (11.25, 3050), (10.62, 1290)), ('Flöten-Gruppe, jetzt ganz weg', (9.75, 250), (11.93, 505)), ('erste Flöten-Gruppe (13,2 s)', (13.05, 215), (13.42, 600))),
           'floete': (('Flöten-Gruppe, entfernt', (7.08, 1500), (9.0, 1010)), ('Flöten-Gruppe, entfernt', (11.25, 3050), (10.62, 1290)), ('Flöten-Gruppe, entfernt', (10.0, 260), (11.95, 500)), ('erste Flöten-Gruppe (13,2 s), unverändert', (12.55, 215), (13.42, 610)))}[VAR]
    NOTE = {'beide': 'Vor dem Einschlag sind beide Filme gleich, ab 15,4 s wieder. Unter 200 Hz (Bass, grosse Trommel) ändert sich fast nichts (weniger als 1 dB).',
            'f13': 'Gegenüber Film 12 kommt nur die Flöten-Gruppe ab 11,97 s dazu, ab ihrem dritten Ton und ohne Glockenschlag. Alles andere ist gleich.',
            'f11': 'Vor dem Einschlag sind beide Filme gleich, ab 15,4 s wieder. Die drei Flöten-Gruppen vor Sekunde 13 fehlen in %s ganz, alle 11 Töne samt Glockenschlag.' % NB,
            'floete': 'Geändert sind nur die drei Flöten-Gruppen vor Sekunde 13, samt ihren Glockenschlägen und deren Echos. Alles andere ist gleich.'}[VAR]
    for txt, (tx, tf), (ax_, af) in LAB:
        ax.annotate(txt, xy=(ax_, math.log10(af)), xytext=(tx, math.log10(tf)), color=INK, fontsize=8.0, ha='left', va='center', bbox=box, arrowprops=dict(arrowstyle='-', color=INK, lw=0.7, shrinkA=0, shrinkB=1.5))
    fig.text(0.085, 0.028, NOTE, color=INK2, fontsize=8.0, ha='left', va='center')
    # Titel, Lesehilfe, Farbskalen
    fig.text(0.085, 0.955, 'Musik von %s und %s übereinandergelegt' % (NA, NB), color=INK, fontsize=12.2, fontweight='bold', ha='left', va='center')
    fig.text(0.085, 0.912, 'Sekunde 7 bis 15. Grau ist in beiden Filmen gleich, Blau ist in %s leiser als in %s, Rot lauter.' % (NB, NA), color=INK2, fontsize=8.8, ha='left', va='center')
    cax = fig.add_axes([0.085, 0.835, 0.30, 0.022]); g = np.linspace(-1, 1, 400)[None, :]; cax.imshow(colour(np.full_like(g, 0.62), g), extent=[-D_MAX, D_MAX, 0, 1], aspect='auto')
    cax.set_yticks([]); cax.set_xticks([-12, -6, 0, 6, 12]); cax.set_xticklabels(['−12 dB', '−6', 'gleich', '+6', '+12 dB'], color=INK2, fontsize=7.8); cax.tick_params(length=2.5, width=0.6, color=AXIS, pad=2)
    for sp in cax.spines.values(): sp.set_color(AXIS)
    fig.text(0.085, 0.872, '%s gegenüber %s' % (NB, NA), color=INK, fontsize=8.2, ha='left', va='center')
    kax = fig.add_axes([0.46, 0.835, 0.16, 0.022]); g2 = np.linspace(0, 1, 300)[None, :]; kax.imshow(colour(g2, np.zeros_like(g2)), extent=[0, 1, 0, 1], aspect='auto'); kax.set_yticks([]); kax.set_xticks([0, 1]); kax.set_xticklabels(['leise', 'laut'], color=INK2, fontsize=7.8); kax.tick_params(length=2.5, width=0.6, color=AXIS, pad=2)
    for sp in kax.spines.values(): sp.set_color(AXIS)
    fig.text(0.46, 0.872, 'Lautstärke des Tons', color=INK, fontsize=8.2, ha='left', va='center')
    fig.savefig(out, dpi=DPI, facecolor='white'); print('gespeichert', out)
