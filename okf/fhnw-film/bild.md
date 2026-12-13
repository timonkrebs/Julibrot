---
type: Reference
title: "Bild des FHNW-Films"
description: "Woraus die Bilder des FHNW-Films bestehen und wie sie zusammengesetzt sind – Clips vom Gerät, neu gerechnete Clips, Angleich des Aussehens, Vorspann, Ablösung der Buchstaben, Zwischenbilder, Datenstempel und Achsen."
tags: [fhnw-film, bild, video, skripte]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 10.12.2026"
  - id: skripte
    resource: /references/fhnw-film/index.md
    title: "Skripte zum FHNW-Film"
---

Alle Skripte liegen als Belegkopien unter [Skripte](../references/fhnw-film/index.md).

# Ausgangsmaterial

Vier Clips, die der Nutzer auf seinem Gerät mit dem Video-Export der Seite gemacht hat: F→H, H→N, N→W, W→F. Je 1920 × 1080, 30 Bilder pro Sekunde, 150 Bilder. Es sind echte Verwandlungen im 4D-Raum, keine Überblendungen.

Zwei Befunde an den Clips führten zu Änderungen an der Seite (Version 117):

- **Helligkeits-Blitz** im exakten Buchstaben-Bild, weil der Belichtungs-Ausgleich nur dort wirkte (W +33 %, N +6 %). In den Videos zuerst mit Rampen ausgeglichen (`fx.py`), dann auf der Seite behoben.
- **Ungleiche Clips:** Der Staub gehört nicht zu den Eckpunkten eines Videos. Jeder Clip lief deshalb mit dem Staub seines End-Buchstabens.

# Neu gerechnete Clips

F→H und H→N wurden mit dem neuen H neu gerechnet, ohne Bildschirm, über den Video-Export der Seite:

- `render/vclip.py` rechnet je zwei aufeinanderfolgende Bilder als Mini-Video und greift die Bilder verlustfrei ab, bevor sie kodiert werden.
- Mit `exportBand` 2.2e6 entsteht ein ganzes Bild je Schritt; sonst dauert es 2.6-mal länger.
- Ein Bild braucht 17 bis 35 s in Software-Grafik, ein Clip von 150 Bildern 45 bis 75 Minuten.

# Angleich des Aussehens

Die Clips vom Gerät haben etwas dunklere Mitten und mehr Magenta-Dunst als die hier gerechneten Bilder. `dev.py` und `ingest.py` gleichen die eigenen Bilder mit einer Tonwert-Kurve je Farbkanal an. Nach dem Angleich weichen die Naht-Bilder im Mittel um 1.0 bis 1.3 Stufen ab.

Das H wurde am Export abgeglichen (`render/hcal.py`): Höhen bei 1080 Zeilen F 736, H 733, N 731, W 738 Bildpunkte.

# Vorspann

`intro/chor.py` beschreibt je Bild Aussehen, Eckpunkt und Durchgänge; `intro/render.py` rechnet die 510 Bilder (70 Minuten mit zwei Arbeitern).

- Der Boden ist die Schnittebene der Seite, der Stapel eine Box, die in der Höhe von 0 bis h wächst.
- Die erste Scheibe ist 0.06 dick. Dünner (0.02) ergibt bei wenigen Durchgängen ein Punktmuster.
- Start von oben, dann kreist die Kamera rückwärts mit 35.5° pro Sekunde, eine Runde und 95°. Die Rückseiten zeigen den Stapel am schönsten.
- Der Boden blendet von 7.0 bis 8.5 s aus, die untere Hälfte wächst von 7.3 bis 10 s, ab 12.00 s beginnt die Verwandlung ins F.
- Das letzte Bild ist pixelgleich mit dem F der Schleife.
- Zwischen 13.3 und 13.7 s schneidet die Box einen massiven Lappen flach an. Das geschieht bei jedem Morph mit festen Bereichen; eine grössere Box hilft nicht.

# Zusammenbau

`v3.py` setzt zusammen: Vorspann, 16 Bilder F, Schleife, dann der Aufbau. Beim Übergang schrumpft das F vom vollen Bild auf die Grösse in der Reihe, während sich das H löst. Kodiert wird Szene für Szene (H.264 wie die Vorlage), dann aneinandergehängt; der Ton kommt ohne Neukodierung des Bildes dazu (AAC 192 kbit/s).

# Ablösung der Buchstaben

Die Endfassung (`v9.py`, Film 8 bis 13):

- Alter und neuer Buchstabe beginnen deckungsgleich.
- Der neue hebt sich ab: Er wird bis zu 16 % grösser, federt leicht nach und kehrt zur gleichen Grösse zurück. Solange er vorn ist, ist er heller und hat einen Schein; der alte dahinter wird dunkler.
- Der Weg nach rechts beginnt mit einem kurzen Sprung und läuft dann weich aus.
- Die Verwandlung bekommt beim Abheben einen Schub: 14 % der sichtbaren Veränderung gleich zu Beginn (Zeitkonstante 0.13 s), dann gleichmässig, die letzten 1.5 s auslaufend.

Der Schub wird in sichtbarer Veränderung gemessen (`arc(k)`, die aufsummierte Differenz von Bild zu Bild), nicht in Clip-Bildern: Die Clips laufen langsam an, und ein Schub in Bildern gezählt blieb fast unsichtbar.

Dafür braucht es Bilder zwischen den Clip-Bildern. Sie entstehen durch Bewegungsschätzung aus beiden Nachbarn. Der Fehler gegen echte Bilder ist 0.2 bis 0.5 Stufen; blosses Überblenden gäbe 0.7 bis 1.9.

Die Wege dahin (`v4.py` bis `v8.py`) stehen in der Tabelle der Fassungen im [FHNW-Film](fhnw-film.md).

# Datenstempel und Achsen

- **Datenstempel** (`stamp.py`): Die Zeilen werden mit dem Code der Seite selbst gezeichnet und eingebrannt. Geprüft gegen die Seite: Zeilen an allen 600 Stellen gleich, ein Mini-Export der Seite pixelgleich.
- **Koordinatenachsen** (`axes.py`): Nachbau der Überlagerung der Seite, weil der Video-Export sie nicht enthält. Gegen das SVG der Seite geprüft, Abweichung höchstens 0.05 Bildpunkte.

# Standbilder

`still/still.py` rechnet einen Buchstaben über den Bild-Export der Seite. In Skripten auf das Feld `png` warten, nicht auf `done`.
