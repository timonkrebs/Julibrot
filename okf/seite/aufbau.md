---
type: Web Page
title: "Aufbau der Seite «4D Julia Morph»"
description: "Die Seite ist eine einzige HTML-Datei mit sechs Teilen. Hier steht, was die Teile zeigen, wo sie in der Datei liegen und was die Seite von aussen lädt."
resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
tags: [seite, aufbau, quelltext]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: seite
    resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
    title: "Quelltext der Seite, Version 120"
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll"
---

# Worum es geht

Startwert z₀ und Konstante c der Abbildung z ↦ z² + c sind beide komplex. Zusammen spannen sie einen vierdimensionalen Raum auf (Re c, Im c, Re z₀, Im z₀). Die Mandelbrot-Menge und alle Julia-Mengen sind Schnitte daraus. Die Seite zeigt diesen Raum in sechs Teilen, deutsch und englisch.

# Die sechs Teile

| Knopf in der Leiste | Titel | Anker | Was der Teil zeigt |
|---|---|---|---|
| 2D-Ebenen | 4D Julibrot Slice Explorer | `#jx` | ebene Schnitte durch den 4D-Raum |
| Phasenraum | 4D Julibrot × Buddhabrot Phase-Space Lab | `#bx` | alle Bahnen als Schatten auf einer Ebene, daneben der Schnitt derselben Ebene |
| Trap und Anziehung | Orbit Trap und Anziehung | `.ta-panels` in `#bx` | dieselben Bahnen als eine Zahl am Startpunkt |
| Knospen und Speichen | Knospen, Speichen und Farey-Brüche | `#kq` | Knospen an der Hauptkardioide, ihre Brüche p/q, Speichen der Antennen |
| Staubfäden | Staub und Faden | `#sf` | Körner des Julia-Staubs, die mit wanderndem c Fäden zeichnen, siehe [Staub und Faden](staub-und-faden.md) |
| 3D-Viewer | 4D Julia Morph | `#vx`, `.app` | räumliche Schnitte durch den 4D-Raum, siehe [3D-Viewer](viewer.md) |

Zu fünf Teilen gehört ein Film, siehe [Filme der Seite](../filme/seitenfilme.md).

# Wo was in der Datei liegt

Stand Version 120: 14 618 Zeilen, rund 1.1 MB. Es gibt keine Bau-Kette mehr; `index.html` ist die einzige Quelle.

| Zeile | Was |
|---|---|
| 3 | Skript «Sprache»: `#lang=…` vor gespeicherter Wahl (`ff-lang`) vor Browsersprache |
| 18 | Hauptstilblock (65 kB) |
| 783 | Leiste `nav.toc` |
| 795 | `#jx` |
| 834 | `#bx`, darin ab 942 `.ta-panels` |
| 978 | `#kq` |
| 1160 | `#sf`, darin ab 1195 der Zusatz `details#sf-far` |
| 1214 | Skript zum Zusatz «Wohin die Fäden im Unendlichen laufen» |
| 1362 | Kopf des Viewers `#vx`, darin ab 1372 der Film `details#vx-film` |
| 1376 | `.app`: Bühne `#stage` mit der Zeichenfläche `#view`, daneben die Regler `aside.panel` |
| 1757 | Skript, das die englischen Texte einsetzt, bevor die anderen laufen |
| 1781 | Hauptskript (523 kB): 3D-Viewer, 2D-Ebenen, Phasenraum-Labor, Bahndichte |
| 10315 | Skript «Orbit Trap und Anziehung» (74 kB) |
| 11502 | Skript «Knospen, Speichen und Farey-Brüche» (202 kB) |
| 13525 | Skript zum Lab «Staubfäden» (97 kB) |
| 14534 | Skript der Leiste: Sprünge zu den Teilen, Markierung des Teils im Blick |
| 14598 | Skript, das für den Viewer-Film die AV1-Fassung wählt |

Die Zeilennummern verschieben sich mit jeder Änderung. Verlässlicher sind die Anker und die Kommentare am Anfang der Skripte.

# Anordnung auf dem Bildschirm

Bei 984 CSS-Pixel Breite stehen die Teile untereinander. Gemessen in einem Fenster von 984 × 800:

| Teil | beginnt bei | Höhe |
|---|---|---|
| `#jx` | 38 px | 924 px |
| `#bx` | 962 px | 3468 px |
| `#kq` | 4430 px | 942 px |
| `#sf` | 5371 px | 1343 px |
| Kopf des Viewers `#vx` | 6715 px | 206 px |
| Bühne und Regler `.app` | 6920 px | 762 px |

Die ganze Seite ist 8489 Pixel hoch. Die Bühne ist dort 608 Pixel breit, die Regler daneben 376 Pixel. Ab 760 Pixel Breite abwärts steht die Bühne oben (60 % der Fensterhöhe) und die Regler laufen darunter im Seitenfluss.

# Was die Seite von aussen lädt

- **Eigene Schriften** aus `fonts/`: Julia Filament Color für die fünf grossen Titel (nur die Zeichen der Titel, in Versalien), Hyperslice für Zwischentitel, Julibrot Display Mono.
- **Textschriften** von Google Fonts: IBM Plex Sans, IBM Plex Mono, STIX Two Text.
- **Filme und Vorschaubilder** von den Uploads der veröffentlichten Seite, über Adressen der Form `/_blob/<Kennung>`.

Sonst nichts: keine Bibliotheken, kein Server.

# Laufen ausserhalb von Claude

Die Seite läuft als gewöhnliche statische Seite. Speichern geht dann über einen normalen Download statt über die Downloads-Fähigkeit von Claude. Die Filme fehlen dort, siehe [Offene Punkte](../offen.md).
