# Klang des Sequenzers bestimmen: Jeder Ton = Teiltöne k·f mit festen (für alle Töne gleichen) Stärken, Phasen und Abklingkurven. Unbekannt sind je Teilton
# die Stärke/Phase für drei Abklingraten (ihre Summe bildet jede vernünftige Hüllkurve nach). Eine einzige Ausgleichsrechnung über alle sprechfreien Stellen.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, pickle, musik, musik8a, floete as F, seq as Q
SR = musik.SR; SRF = 48000; K = 14; DEC = (4.0, 12.0, 32.0); DUR = 0.26; f_of = F.f_of
WIN = [(182.6, 193.9), (197.3, 204.7), (210.5, 214.6), (218.5, 224.5), (163.6, 165.9), (150.6, 152.4)]
def note_env(L):
    e = np.ones(L); a = int(0.003 * SRF); e[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a)); r = int(0.03 * SRF); e[-r:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r)); return e
def basis(t_a, t_b, groups=(0, 1, 2), gscale=(1.0, 1.0, 1.0, 1.0)):
    """komplexe Basis (K × 3 Abklingraten) als Stereo-Signale im Fenster [t_a, t_b] bei 48 kHz, fertig geregelt (Klangregelung des Films)"""
    n = int(round((t_b - t_a) * SRF)); i_a = int(round(t_a * SRF)); L = int(DUR * SRF); u = np.arange(L) / SRF; env = note_env(L)
    B = np.zeros((K * len(DEC), n + L, 2), np.complex128); b0 = int((t_a - 0.5 - 129.8) / 2.15) - 1; b1 = int((t_b - 129.8) / 2.15) + 1
    dec = np.stack([np.exp(-d * u) for d in DEC])                                               # (3, L)
    for (i, m, grp, g, l, r) in Q.notes(max(0, b0), b1):
        if grp not in groups: continue
        j = i - i_a
        if j + L <= 0 or j >= n: continue
        f = f_of(m); ks = np.arange(1, K + 1); ok = ks * f < 0.40 * SRF
        car = np.exp(2j * np.pi * np.outer(ks * f, u)) * env[None, :]                            # (K, L)
        blk = (car[:, None, :] * dec[None, :, :]).reshape(K * len(DEC), L) * np.repeat(ok, len(DEC))[:, None] * (g * gscale[grp])
        a0 = max(0, j); a1 = min(n + L, j + L)
        B[:, a0:a1, 0] += l * blk[:, a0 - j:a1 - j]; B[:, a0:a1, 1] += r * blk[:, a0 - j:a1 - j]
    B = B[:, :n]
    R = np.stack([F.eq48(B.real[q]) for q in range(len(B))]); I = np.stack([F.eq48(B.imag[q]) for q in range(len(B))]); return R, I
BP = sg.butter(3, [250, 7500], 'band', fs=SRF, output='sos')
def prep(z): return sg.sosfiltfilt(BP, z, axis=-2 if z.ndim == 3 else 0)
if __name__ == '__main__':
    xd, cd = musik8a.load('de'); LEAD = np.load('/home/claude/fhnw/an/lead_de.npy'); xw = xd.astype(np.float64).copy(); iL = int(181.0 * SR); xw[iL:iL + len(LEAD)] -= LEAD
    GS = tuple(float(v) for v in sys.argv[1:5]) if len(sys.argv) >= 5 else (1.0, 1.0, 1.0, 1.0); print('Gruppen-Stärken:', GS)
    AtA = None; Aty = None; yy = 0.0; store = []
    for (t_a, t_b) in WIN:
        i0 = int(round(t_a * SR)); n44 = int(round((t_b - t_a) * SR)); x48 = sg.resample_poly(xw[i0 - 2000:i0 + n44 + 2000], 160, 147, axis=0); off = int(round(2000 * 160 / 147)); n = int(round((t_b - t_a) * SRF)); x48 = x48[off:off + n]
        R, I = basis(t_a, t_b, groups=(0, 1, 2, 3), gscale=GS); n = min(n, R.shape[1]); y = prep(x48[:n])[::2].reshape(-1)
        A = np.concatenate([prep(R[:, :n])[:, ::2].reshape(len(R), -1), prep(I[:, :n])[:, ::2].reshape(len(I), -1)], axis=0).T.astype(np.float32)
        AtA = A.T @ A if AtA is None else AtA + A.T @ A; Aty = A.T @ y if Aty is None else Aty + A.T @ y; yy += float(y @ y); store.append((t_a, t_b, A, y)); print('Fenster %.1f–%.1f s gerechnet' % (t_a, t_b), flush=True)
    reg = 1e-4 * np.trace(AtA) / len(AtA); g = np.linalg.solve(AtA + reg * np.eye(len(AtA)), Aty); expl = float(g @ Aty) / yy
    print('Der Sequenzer erklärt %.0f %% der Energie der Musik im Band 250–7500 Hz (sprechfreie Stellen der Szene 4)' % (100 * expl))
    nb = K * len(DEC); a = (g[:nb] - 1j * g[nb:]).reshape(K, len(DEC))                               # x ≈ Re(a·B) = Re(a)·R − Im(a)·I
    for k in range(K):
        u = np.array([0.0, 0.03, 0.08, 0.15]); envk = np.abs(sum(a[k, q] * np.exp(-DEC[q] * u) for q in range(len(DEC))))
        print('  Teilton %2d: Stärke zu Beginn %.4f, nach 30/80/150 ms %.4f %.4f %.4f, Phase zu Beginn %+4.0f°' % (k + 1, envk[0], envk[1], envk[2], envk[3], math.degrees(np.angle(a[k].sum()))))
    for (t_a, t_b, A, y) in store: print('  Fenster %.1f–%.1f: erklärt %.0f %%' % (t_a, t_b, 100 * (1 - float(((y - A @ g) ** 2).sum()) / float(y @ y))))
    pickle.dump(dict(a=a, K=K, DEC=DEC, DUR=DUR, GS=GS), open('/home/claude/fhnw/an/seq_fit.pkl', 'wb'))
