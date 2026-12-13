---
type: Playbook
title: "Prüfen und Messen"
description: "Die automatischen Prüfungen und die Messwerkzeuge im Repository – was sie prüfen, wie man sie startet und was ihre Zahlen aussagen und was nicht."
resource: https://github.com/timonkrebs/Julibrot/tree/main/tests
tags: [werkzeuge, pruefen, messen, geschwindigkeit]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: tests
    resource: https://github.com/timonkrebs/Julibrot/tree/main/tests
    title: "Prüfungen im Repository"
  - id: tools
    resource: https://github.com/timonkrebs/Julibrot/tree/main/tools
    title: "Messwerkzeuge im Repository"
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 13.12.2026"
---

# Voraussetzungen

Python 3 mit `playwright` (samt Chromium), `numpy` und `opencv-python`. Alles läuft in Chromium ohne Fenster mit Software-Grafik (SwiftShader).

# Prüfungen

Im Ordner `tests/` des Repositorys, aufzurufen aus dem Wurzelordner.

| Aufruf | Was geprüft wird |
|---|---|
| `python3 tests/test_start.py` | Szenen A bis L: Jeder Teil ruht, solange er nicht zu sehen ist, und rechnet, sobald man ankommt |
| `python3 tests/test_start.py A D` | einzelne Szenen |
| `python3 tests/test_start.py R` | echtes Zeichnen bis zum fertigen Bild, ohne Prüf-Schalter |
| `python3 tests/test_embed.py` | dasselbe, wenn die Seite in einem Rahmen fremder Herkunft steckt; braucht die Ports 8791 und 8792 |

Die Szenen von `test_start.py`:

| Szene | Inhalt |
|---|---|
| A | Viewer ruht beim Laden, startet beim Hinscrollen; Formwechsel ausser Sicht wird bei der Rückkehr gerechnet; Standbild und Video laufen ausser Sicht fertig |
| B | schmales Fenster 400 × 800: Viewer oben, Regler darunter |
| C | Knospen rechnen nicht beim Laden, sondern beim Erscheinen |
| D | Handy-Modus ohne Prüf-Schalter |
| E | Prüfmodus ohne `rest` rechnet sofort |
| F | die Bildschleife von «Staub und Faden» schläft und wacht auf |
| G | Verlust und Wiederherstellung des Grafik-Kontexts geben dasselbe Bild |
| H | Feinarbeit wartet beim Scrollen |
| I | ein Sprung über die Leiste startet unterwegs nichts |
| J | Knospen und Orbit Trap pausieren ausser Sicht |
| K | langsames Scrollen startet die Knospen noch während des Scrollens |
| L | Vollbild des Viewers rechnet weiter |

Stand beim Einchecken (13.12.2026): 57 von 57 in A bis L, 5 von 5 in R, 10 von 10 in `test_embed.py`.

# Wie die Prüfungen in die Seite schauen

- `tools/spy.js` wird vor der Seite geladen. Es zählt Zeichenaufrufe und Megapixel je Grafik-Kontext, `putImageData` und gestartete Worker. Mit `__SPY_NOOP` werden die Zeichenaufrufe nur gezählt, nicht ausgeführt.
- `window.__FF_TEST` schaltet den Prüfmodus der Seite ein, siehe [3D-Viewer](seite/viewer.md). Mit `{ rest: true }` bleibt das Ruhen ausser Sicht an.
- `window.__ffReady` meldet, dass das Bild fertig ist.

# Messwerkzeuge

Im Ordner `tools/perf/`. Sie laden die Seite 984 Pixel breit, meist im Handy-Modus mit Touch.

| Skript | Was gemessen wird |
|---|---|
| `spy.py` | Laden: Zeichenaufrufe und Megapixel je Sekunde, Shader, Worker, lange Aufgaben |
| `prof.py`, `auswert.py` | CPU-Profil des Ladens und seine Auswertung je Funktion |
| `trace.py` | Zeitleiste des Hauptfadens: Skripte, Layout, Zeichnen |
| `idle.py` | was nach dem Laden im Leerlauf weiterläuft |
| `flug.py`, `flugtrace.py` | Sprung über die Leiste zum Viewer: Bilder, Pausen, lange Aufgaben und was in ihnen steckt |
| `hold.py` | ob die Feinarbeit wartet, solange die Seite scrollt |
| `lage.py` | wo die Teile liegen, welche Dateien und Schriften geladen werden |

Die Aufrufe stehen im README des Repositorys.

# Was die Zahlen aussagen

Gemessen wird in einer Nachbildung: Chromium ohne Fenster, Handy-Modus, Prozessor auf Wunsch gebremst, Grafik in Software. Kein Gerät des Nutzers wurde je gemessen.

- **Verlässlich:** was gerechnet wird und wann. Ob ein Teil ausser Sicht zeichnet, wie viele Megapixel, welche Aufgaben den Hauptfaden blockieren.
- **Nur zum Vergleich zweier Stände:** Zeiten. Die Software-Grafik ist viel langsamer als eine echte Grafikkarte.
- **Nicht messbar:** wie lange ein echter Grafik-Treiber zum Übersetzen der Shader braucht und ob das die Grafik des Geräts anhält.

Die Messungen von Version 120 stehen in [Laden](seite/laden.md).
