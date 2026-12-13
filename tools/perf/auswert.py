# CPU-Profil auswerten: Eigenzeit und Gesamtzeit je Funktion, Auslastung über die Zeit, lange Aufgaben.
# Aufruf: python3 auswert.py <Ausgabe.json von prof.py> [Anzahl Zeilen]
import json, sys, collections
d = json.load(open(sys.argv[1])); p = d['profile']; TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 28
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
samples = p['samples']; deltas = p['timeDeltas']; t = 0; self_t = collections.Counter(); T0 = p['startTime']; times = []
for s, dt in zip(samples, deltas): t += dt; self_t[s] += dt; times.append(t)
total = t
def key(n): cf = n['callFrame']; return (cf['functionName'] or '(anonym)', cf['lineNumber'] + 1 if cf.get('url') else 0)
kinds = collections.Counter()
for nid, v in self_t.items():
    fn = nodes[nid]['callFrame']['functionName']; kinds[fn if fn in ('(idle)', '(program)', '(garbage collector)', '(root)') else 'Skript'] += v
print('Dauer %.1f s | ' % (total / 1e6) + ' | '.join('%s %.2f s' % (k, v / 1e6) for k, v in kinds.most_common()))
# Eigenzeit je Funktion
by = collections.Counter()
for nid, v in self_t.items(): by[key(nodes[nid])] += v
print('── Eigenzeit je Funktion (ohne Leerlauf) ──')
for (fn, ln), v in [x for x in by.most_common(TOP + 3) if x[0][0] != '(idle)'][:TOP]: print('  %7.0f ms  %s  (Zeile %d)' % (v / 1e3, fn, ln))
# Gesamtzeit je Funktion (einschliesslich Aufgerufener), jede Funktion je Stapel nur einmal
incl = collections.Counter()
for nid, v in self_t.items():
    seen = set(); k = nid
    while k is not None:
        kk = key(nodes[k])
        if kk not in seen: seen.add(kk); incl[kk] += v
        k = parent.get(k)
print('── Gesamtzeit je Funktion (mit allem, was sie aufruft) ──')
for (fn, ln), v in [x for x in incl.most_common(TOP + 6) if x[0][0] not in ('(idle)', '(root)')][:TOP]: print('  %7.0f ms  %s  (Zeile %d)' % (v / 1e3, fn, ln))
# Auslastung je 0.5 s
BIN = 500000; busy = collections.Counter(); 
tt = 0
for s, dt in zip(samples, deltas):
    tt += dt
    if nodes[s]['callFrame']['functionName'] != '(idle)': busy[int(tt // BIN)] += dt
nb = int(total // BIN) + 1; print('── Auslastung des Hauptfadens je 0.5 s (%) ──'); print(' '.join('%3d' % round(100 * busy[i] / BIN) for i in range(nb)))
lt = d['info']['lt']; print('── lange Aufgaben (> 50 ms): %d, zusammen %.1f s, längste %d ms ──' % (len(lt), sum(x[1] for x in lt) / 1000, max([x[1] for x in lt] or [0])))
print('   (Beginn ms: Dauer ms) ' + ' '.join('%d:%d' % (a, b) for a, b in lt if b >= 100)[:1500])
fr = d['info']['frames']; print('── Bilder: %d, davon > 50 ms: %d, > 200 ms: %d, längstes %d ms ──' % (len(fr), sum(1 for f in fr if f > 50), sum(1 for f in fr if f > 200), max(fr or [0])))
