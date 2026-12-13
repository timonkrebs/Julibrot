# Flöten-Melodie samt ihren Glockenschlägen (je Zelle eine Glocke eine Oktave über dem Akkordton, mit zwei Echos) – gemeinsame Anpassung am Unterschied de − en.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, pickle, floete as F, floete2 as F2, lauf
SRF, S16, N4, T0, T1 = F.SRF, F.S16, F.N4, F.T0, F.T1; ECHO = 19350                     # Echo: punktierte Achtel = 0.403125 s
def chime(cell_list, which, n_tot=int((T1 - T0) * SRF)):
    """drei Spuren (mono): Schlag, erstes Echo, zweites Echo – je mit Verstärkung 1"""
    out = [np.zeros(n_tot) for _ in range(3)]
    for n, Tde, Ten in cell_list:
        x = lauf.bell48((Tde if which == 'de' else Ten) + 12, 0.9)
        for k in range(3):
            i = N4 + (n + (0 if which == 'de' else 1)) * S16 - int(T0 * SRF) + k * ECHO          # en: die Glocke sitzt auf dem Akkordton, also einen Schlitz später
            if 0 <= i and i + len(x) <= n_tot: out[k][i:i + len(x)] += x
    return out
def components(C, which, dly=0.0):
    """Liste von (Name, Stereo-Signal bei 48 kHz, fertig geregelt) – die Summe mit den angepassten Stärken ist die Melodie dieser Fassung im Film"""
    ir = lauf.ir48(); y = F2.lead(C, which); n = len(y); z = np.zeros(n); comp = []
    st = lambda l, r: np.stack([l, r], axis=1); E = lambda s: lauf.shift(F.eq48(s), dly) if dly else F.eq48(s)
    comp.append(('Flöte links', E(st(y, z)))); comp.append(('Flöte rechts', E(st(z, y))))
    comp.append(('Flöte Hall', E(st(sg.fftconvolve(y, ir[:, 0])[:n], sg.fftconvolve(y, ir[:, 1])[:n]))))
    c0, c1, c2 = chime(C, which); pl = lambda p: (math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4))
    for nm_, cc in (('Glocke', c0), ('Echo 1', c1), ('Echo 2', c2)): comp.append((nm_ + ' links', E(st(cc, z)))); comp.append((nm_ + ' rechts', E(st(z, cc))))   # Seiten frei angepasst
    snd = c0 + 0.6 * 0.6 * (c1 + c2 * 0.7)                                                # Hall-Sendung der Glocken (Schlag voll, Echos schwächer), Seiten vereinfacht gleich
    comp.append(('Glocke Hall', E(st(sg.fftconvolve(snd, ir[:, 0])[:n], sg.fftconvolve(snd, ir[:, 1])[:n]))))
    return comp
if __name__ == '__main__':
    xd, xe, D, XD = F.lab(); det = F.detect(D.sum(axis=1)); C = F2.cells(det)
    bp = lambda z: sg.sosfiltfilt(sg.butter(3, [300, 9000], 'band', fs=SRF, output='sos'), z, axis=0)
    wa, wb = int((183.2 - T0) * SRF), int((193.0 - T0) * SRF); Db = bp(D); yv = Db[wa:wb].reshape(-1)
    cd_, ce_ = components(C, 'de'), components(C, 'en'); A = np.stack([bp(s)[wa:wb].reshape(-1) for _, s in cd_ + ce_], axis=1)
    g, *_ = np.linalg.lstsq(A, yv, rcond=None); res = float(((yv - A @ g) ** 2).sum() / (yv ** 2).sum()); k = len(cd_)
    print('de: ' + ' | '.join('%s %.4f' % (nm, v) for (nm, _), v in zip(cd_, g[:k]))); print('en: ' + ' | '.join('%s %.4f' % (nm, -v) for (nm, _), v in zip(ce_, g[k:])))
    R = D - sum(v * s for (_, s), v in zip(cd_ + ce_, g)); print('Rest des Unterschieds im Band: %.1f dB' % (10 * np.log10(res)))
    for lab_, (lo, hi) in (('300–1500 Hz (Flöte)', (300, 1500)), ('1500–9000 Hz (Glocken, Obertöne)', (1500, 9000))):
        b2 = lambda z: sg.sosfiltfilt(sg.butter(3, [lo, hi], 'band', fs=SRF, output='sos'), z, axis=0)
        q0 = 10 * np.log10((b2(D).mean(axis=1)[wa:wa + 24 * (SRF // 4)].reshape(-1, SRF // 4) ** 2).mean(axis=1) + 1e-12); q1 = 10 * np.log10((b2(R).mean(axis=1)[wa:wa + 24 * (SRF // 4)].reshape(-1, SRF // 4) ** 2).mean(axis=1) + 1e-12)
        print(lab_, 'je 0.25 s ab 183.2 s: vorher ', ' '.join('%.0f' % v for v in q0)); print(' ' * len(lab_), '                     nachher', ' '.join('%.0f' % v for v in q1))
    pickle.dump(dict(C=C, g_de=g[:k], names=[nm for nm, _ in cd_]), open('/home/claude/fhnw/an/floete_fit.pkl', 'wb'))
