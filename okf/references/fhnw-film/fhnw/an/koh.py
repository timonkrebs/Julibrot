# Deckung Ton für Ton: Wo (zeitlich) und wie stark steckt jeder Orgelton meiner Erzeugung im echten Übergang des Films?
import sys, pickle; sys.path.insert(0, '/home/claude/fhnw')
import numpy as np, scipy.signal as sg, musik, musik8a
from musik4 import organ, in_range
SR = musik.SR; P = pickle.load(open('/home/claude/fhnw/an/titel.pkl', 'rb')); D1, Dt, t4, TB, S1 = P['D1'], P['Dt'], P['t4'], P['TB'], P['S1']
xe, _ = musik8a.load('en'); x = xe.mean(axis=1)
fa = 8.50; seg = x[int(fa * SR):int((S1 - 0.02) * SR)].copy(); tt = fa + np.arange(len(seg)) / SR
seg *= 10 ** (9.0 * (0.5 + 0.5 * np.cos(np.pi * np.clip((tt - 8.12) / 1.0, 0, 1))) / 20)          # Absenkung unter der Stimme zurückgerechnet
hp = lambda z: sg.sosfiltfilt(sg.butter(3, 150, 'high', fs=SR, output='sos'), z)
w0 = 1.10; n = int((w0 - 0.05) * SR); i_f = int(round((S1 - w0 - fa) * SR)); F = hp(seg)[i_f:i_f + n] * np.hanning(n)
N_ = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']; KEY = 59; Td = in_range(KEY, 62, 73)
tones = [(58, t4, 'floete', 0.42), (61, t4, 'floete', 0.42), (66, t4, 'floete', 0.42)] + [(Td + st, t4 + k * TB / 9, 'plenum', 0.6 * (0.7 + 0.06 * k)) for k, st in enumerate((-1, 2, 5, 8, 11, 14))] + [(42, t4, 'pedal', 0.75)]
L = int(0.008 * SR); res = []
print('Ton | bester Versatz (ms) | Stärke im Film dort / bei 0 ms (bezogen auf meine Mischung, dB) | Schärfe')
for m, t_on, reg, gain in tones:
    y_full = organ(m, (D1 + 0.2) - t_on, reg) * gain                       # Ton ab t_on (Video-Zeit), wie in meiner Mischung
    t_win0 = D1 - w0; j = int(round((t_win0 - t_on) * SR)); pad = L
    y = hp(y_full)[j - pad:j + n + pad]
    xc = np.array([(F * y[pad - l:pad - l + n]).sum() for l in range(-L, L + 1)])          # Film(t) · Ton(t − l): l > 0 = Film später
    e = (y[pad:pad + n] ** 2 * np.hanning(n)).sum()
    k = int(np.argmax(xc)); g_best = xc[k] / e; g0 = xc[L] / e
    res.append((m, (k - L) / SR * 1000, g_best, g0))
    print('  %s%d %-6s | %+5.2f | %6.1f / %6.1f | %.2f' % (N_[m % 12], m // 12 - 1, reg, (k - L) / SR * 1000, 20 * np.log10(max(g_best, 1e-9)), 20 * np.log10(max(abs(g0), 1e-9)) if g0 > 0 else -99, xc[k] / (np.abs(xc).mean() + 1e-12)))
