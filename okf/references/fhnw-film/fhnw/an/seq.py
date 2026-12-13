# Der Sequenzer der Film-Musik (durchlaufende Sechzehntel: Fugenfigur um einen liegenden Ton). Seine Töne folgen aus Akkord und Takt (Formel des Erzeugers);
# sein Klang ist nicht überliefert und wird hier aus der Musik selbst bestimmt: gemeinsame Anpassung aller Töne in den sprechfreien Stellen von Szene 4.
import sys; sys.path.insert(0, '/home/claude/fhnw'); sys.path.insert(0, '/home/claude/fhnw/an')
import numpy as np, scipy.signal as sg, math, musik, musik8a, floete as F
SR = musik.SR; SRF = 48000; S16 = 6450; N4 = 6230400; KEY = 59; ECHO = 19350
DEG = {"i": (0, 3, 7), "I": (0, 4, 7), "III": (3, 7, 10), "iv": (5, 8, 12), "IV": (5, 9, 12), "v": (7, 10, 14), "V": (7, 11, 14), "VI": (8, 12, 15), "VII": (10, 14, 17)}
NAT = (0, 2, 3, 5, 7, 8, 10); PROG_B = ["iv", "iv", "i", "i", "VI", "III", "iv", "V"]
in_range = lambda pc, lo, hi: next(m for m in range(lo, hi + 1) if m % 12 == pc % 12)
def bach_cell(deg, head):
    r = DEG[deg][0] % 12; third = DEG[deg][1] - DEG[deg][0]; P = DEG[deg][2] - DEG[deg][0]; i = NAT.index(r)
    sec = (NAT[(i + 1) % 7] - r) % 12; fourth = (NAT[(i + 3) % 7] - r) % 12; tail = [0, P, -1, P, 0, P, sec, P]
    return ([None, P, fourth, P, third, P, sec, P] if head else [third, P, P - 12, P, P - 10, P, -1, P]) + tail
def notes(bar_a, bar_b):
    """Töne des Sequenzers in Szene 4, Takte bar_a … bar_b−1: (Abtastwert bei 48 kHz, MIDI, Gruppe, Verstärkung, links, rechts). Gruppen: 0 bewegte Stimme,
    1 ihr Echo, 2 liegender Ton auf Sechzehntel 1/5/9/13, 3 liegender Ton auf 3/7/11/15"""
    out = []; pl = lambda p: (math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4))
    for b in range(bar_a, bar_b):
        deg = PROG_B[b % 8]; base = in_range(KEY + DEG[deg][0], 62, 73)
        for i16, off in enumerate(bach_cell(deg, b % 2 == 0)):
            if off is None: continue
            i = N4 + (16 * b + i16) * S16; m = base + off
            if i16 % 2 == 0:
                g = 1.0 if i16 % 4 == 0 else 0.85; out.append((i, m, 0, g) + pl(-0.3)); out.append((i + ECHO, m, 1, g * 0.3) + pl(0.75))
            else: out.append((i, m, 2 if i16 % 4 == 1 else 3, 0.55) + pl(0.4))
    return out
if __name__ == '__main__':
    N_ = F.N_; nm = F.nm
    for b in (24, 25, 26): print('Takt', b, PROG_B[b % 8], ' '.join('·' if o is None else nm(in_range(KEY + DEG[PROG_B[b % 8]][0], 62, 73) + o) for o in bach_cell(PROG_B[b % 8], b % 2 == 0)))
    # Probe: Steckt zur vorhergesagten Zeit der vorhergesagte Ton in der Musik? Schmalband-Anstieg am Grundton, gegen denselben Ton einen Schlitz früher
    xd, cd = musik8a.load('de'); m_ = xd.mean(axis=1); hit = [0, 0, 0, 0]; tot = [0, 0, 0, 0]
    for (i, m, grp, g, l, r) in notes(24, 30):
        t = i / SRF
        if not (182.6 < t < 193.6): continue
        def e(t0):
            a = int(t0 * SR); L = int(0.06 * SR); tt = np.arange(L) / SR; return abs((m_[a:a + L] * np.hanning(L) * np.exp(-2j * np.pi * F.f_of(m) * tt)).sum())
        tot[grp] += 1; hit[grp] += e(t + 0.005) > 1.25 * e(t - 0.07)
    print('Anstieg am vorhergesagten Ton zur vorhergesagten Zeit: bewegte Stimme %d/%d, Echo %d/%d, liegender Ton (1,5,9,13) %d/%d, liegender Ton (3,7,11,15) %d/%d' % (hit[0], tot[0], hit[1], tot[1], hit[2], tot[2], hit[3], tot[3]))
