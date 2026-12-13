# Julibrot

«4D Julia Morph»: eine Webseite in einer einzigen Datei über das Julibrot.

Startwert z₀ und Konstante c der Abbildung z ↦ z² + c sind beide komplex. Zusammen spannen sie einen vierdimensionalen Raum auf; die Mandelbrot-Menge und alle Julia-Mengen sind Schnitte daraus. Die Seite zeigt diesen Raum in sechs Teilen, auf Deutsch und Englisch:

| Teil | Was er zeigt |
|---|---|
| **2D-Ebenen** («4D Julibrot Slice Explorer») | ebene Schnitte durch den 4D-Raum |
| **Phasenraum** («4D Julibrot × Buddhabrot Phase-Space Lab») | alle Bahnen als Schatten auf einer Ebene (wie ein Röntgenbild) neben dem Schnitt derselben Ebene (wie ein CT) |
| **Trap und Anziehung** | Orbit Trap und Anziehung: dieselben Bahnen, zusammengefasst in einer Zahl am Startpunkt |
| **Knospen und Speichen** («Knospen, Speichen und Farey-Brüche») | die Knospen an der Hauptkardioide, ihre Brüche p/q und die Speichen der Antennen |
| **Staubfäden** («Staub und Faden») | einzelne Körner des Julia-Staubs, die mit wanderndem c Fäden zeichnen |
| **3D-Viewer** («4D Julia Morph») | räumliche Schnitte durch den 4D-Raum, mit Einzelbild- und Video-Export |

## Inhalt

| Pfad | Inhalt |
|---|---|
| `index.html` | die ganze Seite: Markup, Stile und Skripte in einer Datei (rund 1.1 MB) |
| `fonts/` | die drei eigenen Schriften der Seite: Julia Filament Color (nur die Zeichen der Titel), Hyperslice, Julibrot Display Mono |
| `filme/` | die fünf Filme der Seite, je deutsch und englisch, mit Vorschaubildern (zusammen rund 230 MB) |
| `tests/` | automatische Prüfungen: wann welcher Abschnitt rechnet, auch eingebettet in einen fremden Rahmen |
| `tools/` | Messwerkzeuge für das Laden: `spy.js` zählt, was die Seite zeichnet, die Skripte in `perf/` messen damit |
| `okf/` | Wissen zum Projekt im Open Knowledge Format: Arbeitsprotokoll, Seiten zu Aufbau, Filmen und Musik, dazu die Film- und Musikskripte |

## Starten

Die Seite braucht keinen Build-Schritt. Den Ordner als statische Seite ausliefern, zum Beispiel:

```
python3 -m http.server 8000
```

Dann `http://localhost:8000/` öffnen. In Chromium läuft sie auch direkt als Datei geöffnet.

- **Sprache:** `#lang=de` oder `#lang=en` an die Adresse hängen. Ohne Angabe gilt die zuletzt gewählte Sprache; sonst Deutsch bei deutscher Browsersprache, andernfalls Englisch.
- **Grafik:** Die Seite braucht WebGL 2.
- **Speichern:** Bilder und Videos kommen als gewöhnlicher Download.

## Filme

Die fünf Filme der Seite liegen in `filme/`, je deutsch und englisch, mit ihren Vorschaubildern. Es sind gewöhnliche Dateien im Repository, ohne Git LFS: Die grösste hat rund 21 MB.

Die Seite selbst lädt die Filme nicht von dort. Sie holt sie von ihren Uploads bei der veröffentlichten Seite, über Adressen der Form `/_blob/…`. Aus diesem Ordner gestartet bleiben die Film-Felder deshalb leer. Welche Datei zu welchem Upload gehört, steht in [`filme/README.md`](filme/README.md).

## Was nicht hier liegt

Die Textschriften IBM Plex Sans, IBM Plex Mono und STIX Two Text. Die Seite lädt sie beim Öffnen von Google Fonts.

## Prüfen

Die Prüfungen brauchen Python 3 mit `playwright` (samt Chromium: `playwright install chromium`), `numpy` und `opencv-python`.

```
python3 tests/test_start.py        # alle Szenen A–L, einige Minuten
python3 tests/test_start.py A D    # einzelne Szenen
python3 tests/test_start.py R      # echtes Zeichnen bis zum fertigen Bild, rund eine Minute
python3 tests/test_embed.py        # die Seite in einem Rahmen fremder Herkunft (braucht die Ports 8791 und 8792)
```

Sie laufen in Chromium ohne Fenster mit Software-Grafik und prüfen das Verhalten: Jeder Abschnitt ruht, solange er nicht zu sehen ist, und rechnet, sobald man bei ihm ankommt. Bildschirmfotos landen in `tests/out/`.

## Messen

Die Skripte in `tools/perf/` laden die Seite 984 px breit, meist im Handy-Modus mit Touch, und geben ihre Messung als Text aus.

| Aufruf | Was gemessen wird |
|---|---|
| `python3 tools/perf/spy.py index.html 4 8 1` | Laden: Zeichenaufrufe und Megapixel je Sekunde, Shader, Worker, lange Aufgaben (hier Prozessor vierfach gebremst, 8 s, Zeichenaufrufe nur gezählt) |
| `python3 tools/perf/prof.py index.html 4 8 /tmp/profil.json` | CPU-Profil des Ladens; `python3 tools/perf/auswert.py /tmp/profil.json` wertet es aus |
| `python3 tools/perf/trace.py index.html 4 8` | Zeitleiste des Hauptfadens beim Laden: Skripte, Layout, Zeichnen |
| `python3 tools/perf/idle.py index.html` | was nach dem Laden im Leerlauf weiterläuft |
| `python3 tools/perf/flug.py index.html` | Sprung über die Leiste zum 3D-Viewer: Bilder, Pausen, lange Aufgaben; `python3 tools/perf/flugtrace.py index.html` zeigt, was in den Aufgaben steckt |
| `python3 tools/perf/hold.py` | ob die Feinarbeit des 3D-Viewers wartet, solange die Seite scrollt |
| `python3 tools/perf/lage.py` | wo die Abschnitte liegen und welche Dateien und Schriften geladen werden |

Die Zahlen stammen aus einer Nachbildung mit Software-Grafik. Sie taugen zum Vergleich zweier Stände, nicht als Messung eines echten Geräts.

## Wissen zum Projekt

Unter `okf/` liegt ein Bundle im [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (Version 0.3): Markdown-Dateien mit einem kurzen Kopf, lesbar für Menschen und für KI-Agenten.

- Einstieg: [`okf/index.md`](okf/index.md)
- Arbeitsprotokoll, neueste Tage zuerst: [`okf/log.md`](okf/log.md)
- Film- und Musikskripte als Belegkopien: [`okf/references/`](okf/references/index.md)

Das Bundle besteht das Prüfskript der Spezifikation ohne Fehler und Warnungen (`validate.py okf --strict`).

## Stand

`index.html` ist Version 120 der veröffentlichten Seite (13.12.2026). Der erste Commit enthält Version 119, der zweite die Änderungen für Version 120.
