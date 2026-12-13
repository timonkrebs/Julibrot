---
type: Design Decision
title: "Laden – jeder Teil rechnet erst, wenn er zu sehen ist"
description: "Seit Version 120 ruht jeder Teil der Seite, solange er nicht auf dem Bildschirm steht, und startet erst, wenn die Seite ruhig steht. Mit Befund, Umsetzung, Messwerten, Preis und den offenen Möglichkeiten."
resource: https://github.com/timonkrebs/Julibrot/commit/a6886e0
tags: [seite, laden, geschwindigkeit, viewer]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 13.12.2026"
  - id: commit
    resource: https://github.com/timonkrebs/Julibrot/commit/a6886e0
    title: "Commit «Version 120», der Unterschied zu Version 119"
---

# Anlass

Der Nutzer meldete am 13.12.2026: «Das Laden bringt die App manchmal zum Stocken.»

# Befund in Version 119

1. Der [3D-Viewer](viewer.md) liegt rund 6000 Pixel unter dem Bildschirm und rechnete trotzdem bei jedem Laden sein volles Startbild: 338 bis 548 Megapixel, ein Volumen von 159³, 16 Sammeldurchgänge.
2. Die Knospen rechneten beim Laden beide Bilder im Hauptfaden und beim ersten Sichtkontakt gleich nochmals.
3. Die Bildschleife von «Staub und Faden» lief 60-mal pro Sekunde, auch ausser Sicht.
4. Ein Sprung über die Leiste nach unten warf unterwegs jeden Teil an, an dem er vorbeikam.
5. Das Staubfeld des Viewers wurde beim Laden gerechnet.

Nicht die Ursache: die Titelschrift, das Einlesen der Skripte (10 bis 20 ms), die Schriftdateien.

# Entscheid

Jeder Teil rechnet nur, wenn er zu sehen ist und die Seite ruhig steht. Ausser Sicht pausiert er. An den Bildern selbst ändert sich nichts, nur der Zeitpunkt des Rechnens.

# Umsetzung

- **Viewer ruht** (`viewSeen`, `viewResting()`, `viewSee()`): `frame()` kehrt sofort zurück, solange `.app` nicht zu sehen ist. Ausnahmen: Standbild- und Video-Export, Vollbild (`viewFull()`), und ein Fingerdruck in `.app` weckt immer.
- **Feinarbeit wartet beim Scrollen** (`pageMoving`, 160 ms nach dem letzten Scroll-Ereignis). Der Status zeigt dann «Vorschau».
- **Staub-Textur** entsteht erst beim ersten Gebrauch (`uploadDust()`).
- **Ruhiger Start** (`globalThis.__ffCalm()`): Ein Teil startet erst, wenn 0.22 s lang nicht schneller als 1400 Pixel pro Sekunde gescrollt wurde. Mehrere Starts laufen nacheinander mit 70 ms Abstand.
- **Phasenraum, Orbit Trap, Knospen:** Start über diese Ruhe-Prüfung (`bxCalm`, `taCalm`, `kqCalm`); die scharfen Durchgänge pausieren ausser Sicht.
- **Knospen:** kein Rechnen mehr beim Laden.
- **Staub und Faden:** die Bildschleife schläft ausser Sicht (`ticking`, `wake()`).

Die Shader des Viewers werden weiterhin beim Laden übersetzt.

# Messwerte

Gemessen in einer Nachbildung, nicht auf einem Gerät: Chromium ohne Fenster, Handy-Modus 984 × 760, Prozessor vierfach gebremst, Grafik in Software. Was diese Zahlen taugen, steht in [Werkzeuge](../werkzeuge.md).

| Messung | Version 119 | Version 120 |
|---|---|---|
| vom Viewer beim Laden gezeichnet | 338–548 Megapixel | 0 |
| Seite beschäftigt in den ersten 8 s | 7.6–7.9 s | 1.7 s |
| dasselbe ohne Bremse | 2.62 s | 0.43 s |
| gezeichnete Bilder während des Sprungs zum Viewer | 17–23 | 77–80 |
| lange Aufgaben während des Sprungs | 6–9, zusammen 1.0–1.6 s | 1, rund 0.4 s |
| Aufrufe der Bildschleife im Leerlauf | 60 pro Sekunde | 0 |

# Preis

Wer beim Viewer ankommt, findet das Bild nicht mehr fertig vor. Zuerst erscheint die Vorschau, dann schärft der Viewer nach.

# Offene Möglichkeiten

Dem Nutzer genannt, nichts davon gebaut:

| Möglichkeit | Gewinn | Preis |
|---|---|---|
| Shader und Grafik-Kontext des Viewers erst bei Annäherung | Laden noch leichter; auf Handys kann das Übersetzen die ganze Grafik kurz anhalten (in der Nachbildung nicht messbar) | erstes Bild im Viewer später, ein möglicher Ruck wandert dorthin |
| Viewer im Leerlauf vorrechnen | Bild beim Ankommen meist wieder fertig | Grafiklast und Akku, während man oben ist |
| Knospen und Orbit Trap in Hintergrund-Fäden | Scrollen bleibt flüssig, während sie rechnen | grösserer Umbau |
| Teile erst aufbauen, wenn man sich nähert | rund 0.15 s Skriptzeit beim Start | tiefer Eingriff für wenig Gewinn |
| Startqualität auf dem Handy senken | Bild schneller fertig | sichtbar gröber |
| Stylesheet von Google Fonts nicht blockierend laden | erstes Zeichnen früher bei langsamem Netz | kein Ruckeln dadurch behoben |

Bekannt ist ausserdem: Das erste Bild von «Staub und Faden» braucht beim Ankommen 80 bis 90 ms in einem Stück, und das Phasenraum-Labor startet, sobald 2 % seines Abschnitts zu sehen sind.

# Geprüft

Die Prüfungen in `tests/` decken dieses Verhalten ab, siehe [Werkzeuge](../werkzeuge.md).
