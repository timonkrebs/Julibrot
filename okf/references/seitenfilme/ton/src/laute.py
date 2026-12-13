import sys
sys.path.insert(0, "/home/claude/jb/ton/src")
from stimme import voice
v = voice("hoch")
W = ["solchen", "Schubs", "woanders", "Gegenpunkt", "Explorer", "Dazwischen", "dazwischen", "Realteil", "Imaginärteil", "malnehmen", "malgenommen", "Stapelt", "stapelt", "zufällig", "zuläuft", "dunkelblau", "Kaninchen", "Kanienchen",
     "Buddhabrot", "Nebulabrot", "Julibrot", "Mandelbrot", "Julia", "Julia-Menge", "Julia-Mengen", "Mandelbrot-Menge", "Zyklus", "Zyklen", "Phase", "Feigenbaum", "Träp", "Trap", "Orbit", "Antenne", "Labor", "Viewer", "Slice",
     "Koordinaten", "Konstante", "Startwert", "komplexe", "parallele", "dreidimensionaler", "vierdimensionale", "vierdimensionalen", "Periodenverdopplung", "Röntgenbild", "CT", "Versatz", "Nachbarpunkten", "Nachbarschnitt",
     "Hauptspeiche", "Uhrzeigersinn", "Fixpunkt", "Alpha", "Tan Lei", "Bulbe", "Basilika", "reellen", "Histogramm", "senkrecht", "waagrecht", "stufenlos", "Anziehung", "Langzeitbelichtung", "übereinander", "nebeneinander",
     "zusammenzählen", "umgekehrt", "darum", "dafür", "dorthin", "hierhin", "woher", "vorbeikommt", "vorbeikommen", "zusammen", "entlang", "heisst", "heißt", "grösser", "größer", "Massstab", "ausserhalb", "außerhalb", "weiss", "Fuss", "gross", "groß",
     "Bahndichten", "eingeschwungen", "aufrecht", "ausgebreitet", "verborgenen", "Körper", "Morph", "Julia Morph", "Auto-Orbit", "Drei-D-Viewer", "Vier-D", "c-Ebene", "z null", "Betrag von zwei z", "x, y", "z, w"]
for w in W:
    print(f"{w:22s} {' | '.join(''.join(s) for s in v.phonemize(w))}")
