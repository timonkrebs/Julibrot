---
type: Film
title: "FHNW-Film"
description: "Ein knapp einminütiger Film, in dem aus der Mandelbrot-Menge ein Körper wächst, der zum F wird, sich zu H, N und W verwandelt und am Schluss als FHNW dasteht. Aufbau, Zeiten und alle dreizehn Fassungen."
tags: [fhnw-film, film, fassungen]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 10. bis 12.12.2026"
  - id: skripte
    resource: /references/fhnw-film/index.md
    title: "Skripte zum FHNW-Film"
---

# Was der Film zeigt

Die Buchstaben F, H, N und W sind Schnitte durch den 4D-Raum, wie sie der [3D-Viewer](../seite/viewer.md) als [Buchstaben](../seite/buchstaben.md) zeigt. Der Film reiht sie auf:

1. **Vorspann** (17 s): Blick von oben auf die Mandelbrot-Menge. Scheiben stapeln sich zum Körper, die Kamera kreist. Ab 12.00 s verwandelt sich der Körper ins F.
2. **Schleife** (22 s): F → H → N → W → F, jede Verwandlung 5 s mit einer halben Sekunde Ruhe.
3. **Aufbau**: Das F bleibt stehen, H, N und W lösen sich nacheinander nach rechts ab. Am Schluss steht FHNW.

Der Film ist 1920 × 1080 bei 30 Bildern pro Sekunde und 59.5 s lang.

Vor dem Film entstanden zwei kürzere Videos aus denselben Teilen: «FHNW Schleife» (22 s, auch mit Koordinatenachsen und mit Datenstempel) und «FHNW Aufbau» (20.5 s).

# Zeiten im Film

| Zeit | Bild | Musik |
|---|---|---|
| 0 s | Mandelbrot-Menge von oben | Toccata auf der Orgel |
| ab etwa 3 s | Kamera kreist | ab 3.46 s steigt die Orgel Ton für Ton an |
| 4.2–4.5 s | die Kappe des Körpers schliesst sich | |
| 5–6.5 s | lange Fäden werden sichtbar | |
| 7.0–8.5 s | die rote Schnittebene blendet aus | 7.28–8.17 s Orgellauf aufwärts, Wirbel |
| 8.22 s | | Einschlag, der Mittelteil beginnt |
| 11.97 s | | erste Flöten-Gruppe (seit Film 13) |
| 12.00 s | Verwandlung ins F beginnt | |
| 17 s | F steht, die Schleife beginnt | |
| 39.5, 45.0, 50.5 s | H, N, W lösen sich ab | Klimpertöne |
| 55.5 s | FHNW steht | Schlussakkord |

Einzelheiten zum Bild stehen in [Bild](bild.md), zur Musik in [Musik](musik.md).

# Fassungen

Jede Fassung entstand aus einer Rückmeldung des Nutzers zur vorigen.

| Film | Datum | Bild | Musik | Was neu ist |
|---|---|---|---|---|
| 1 | 10.12. | `v3.py` | `musik.py`–`musik3.py` | erste Fassung, Musik aus dem Viewer-Film |
| 2 | 10.12. | `v4.py` | `musik4.py` | Titel und Schluss wie in den Filmen der Seite; Lichtfuge, wenn sich ein Buchstabe löst |
| 3 | 10.12. | `v5.py` | `musik6.py` | der neue Buchstabe entsteht aus dem alten; weichere Übergänge der Musik |
| 4 | 10.12. | `v6.py` | `musik7.py` | der neue Buchstabe leuchtet und wächst aus dem alten; Mittelteil beginnt leise |
| 5 | 10.12. | `v7.py` | wie Film 4 | deckungsgleicher Beginn, der neue Buchstabe hebt sich ab und federt nach |
| 6 | 10.12. | wie Film 5 | `musik8.py` | Übergänge der Musik im richtigen Takt |
| 7 | 10.12. | `v8.py` | `musik9.py` | der neue Buchstabe springt gleich nach rechts; Orgel steigt an und liegt phasengleich über der des Films |
| 8 | 10.12. | `v9.py` | `musik10.py` | die Verwandlung bekommt beim Ablösen einen Schub; Klimpertöne bei jedem Ablösen; Orgel früher; Übergang ausgeschmückt |
| 9 | 10.12. | wie Film 8 | `musik11.py` | Klimpertöne nur noch beim Ablösen |
| 10 | 11.12. | wie Film 8 | `musik13.py` | Sequenzer und Flöte setzen im Mittelteil leise ein |
| 10 korrigiert | 11.12. | wie Film 8 | `musik13k.py` | ohne drei fremde Glockenschläge, die ein Fehler im Modell hineingebracht hatte |
| 11 | 11.12. | wie Film 8 | `musik14.py` | Flöten-Gruppen erst ab Sekunde 13 |
| 12 | 12.12. | wie Film 8 | `musik15.py` | die frühen Flöten-Gruppen ganz weg, mit allen 11 Tönen |
| 13 | 12.12. | wie Film 8 | `musik16.py` | Flöten setzen genau mit dem Beginn der Verwandlung ein |

Zu Film 12 sagte der Nutzer «So ist super» und wünschte dazu den Einsatz der Flöten genau mit dem Verdrehen. Das ist Film 13. Zu Film 13 gibt es noch keine Rückmeldung.

# Was nicht im Repository liegt

Die Filmdateien selbst, die vier Ausgangs-Clips vom Gerät des Nutzers, die gerechneten Bilder und die Tonspuren. Im Repository liegen nur die Skripte, als Belegkopien unter [Skripte](../references/fhnw-film/index.md).

# Standbilder

Zu den vier Buchstaben gibt es Standbilder mit Datenstempel in A4 bei 600 dpi (7016 × 4960), quer und hoch, gerechnet über den Bild-Export der Seite mit 16 Durchgängen. Ein Bild braucht 25 bis 40 Minuten.
