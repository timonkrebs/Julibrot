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

## Starten

Die Seite braucht keinen Build-Schritt. Den Ordner als statische Seite ausliefern, zum Beispiel:

```
python3 -m http.server 8000
```

Dann `http://localhost:8000/` öffnen. In Chromium läuft sie auch direkt als Datei geöffnet.

- **Sprache:** `#lang=de` oder `#lang=en` an die Adresse hängen. Ohne Angabe gilt die zuletzt gewählte Sprache; sonst Deutsch bei deutscher Browsersprache, andernfalls Englisch.
- **Grafik:** Die Seite braucht WebGL 2.
- **Speichern:** Bilder und Videos kommen als gewöhnlicher Download.

## Was nicht hier liegt

- **Die Filme der Seite** (fünf Filme, je deutsch und englisch) und ihre Vorschaubilder. Sie sind bei der veröffentlichten Seite als Uploads abgelegt und werden über Adressen der Form `/_blob/…` geladen. Aus diesem Ordner gestartet bleiben die Film-Felder leer.
- **Die Textschriften** IBM Plex Sans, IBM Plex Mono und STIX Two Text. Die Seite lädt sie beim Öffnen von Google Fonts.

## Stand

`index.html` ist Version 120 der veröffentlichten Seite (13.12.2026). Der erste Commit enthält Version 119, der zweite die Änderungen für Version 120.
