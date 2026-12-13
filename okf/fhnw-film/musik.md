---
type: Reference
title: "Musik des FHNW-Films"
description: "Wie die Musik des FHNW-Films aus der Musik des Viewer-Films gebaut ist, was jede der dreizehn Fassungen änderte, und drei Irrtümer, die unterwegs gefunden und berichtigt wurden."
tags: [fhnw-film, musik, analyse, fehler]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 10. bis 12.12.2026"
  - id: skripte
    resource: /references/fhnw-film/index.md
    title: "Skripte zum FHNW-Film (fhnw/musik*.py, fhnw/an/)"
---

Niemand ausser dem Nutzer hat diese Musik angehört. Alles hier beruht auf Messungen: Pegel, Spektrum, Deckung mit dem Film, Rückerkennung von Sprache. Wie die Musik des Viewer-Films aufgebaut ist, steht in [Film-Musik](../filme/filmmusik.md).

# Bauweise der Endfassung

Die Musik ist ein «Bett» von 59.5 s bei −16 LUFS:

1. **Titel** (0 bis 8.2 s): neu erzeugt. Toccata auf der Orgel, dann steigt die Orgel Ton für Ton an (ab 3.46 s), jeder Ton schwillt bis 7.0 s. Die neuen Orgeltöne liegen phasengleich über denen des Films.
2. **Übergang** (7.1 bis 8.2 s): Der echte Übergang des Viewer-Films kommt als Schicht dazu. Ausgeschmückt mit einem Orgellauf aufwärts (7.28 bis 8.17 s) und einem Wirbel.
3. **Einschlag** bei 8.216 s.
4. **Mittelteil:** 22 Takte aus Szene 4 des Viewer-Films, ab dem Tonika-Takt. Stellen, an denen im Film gesprochen wird, sind durch dieselbe Stelle eines anderen Durchlaufs der Schleife ersetzt (die Schleife ist 17.2 s lang). Nähte liegen auf dem Sechzehntel-Raster.
5. **Schlussakkord** des Viewer-Films bei 55.5 s, zwei Halbtöne tiefer.

Der Spracherkenner findet im fertigen Bett nur «[Musik]».

# Was die späten Fassungen änderten

Ab Film 9 wurden einzelne Stimmen aus dem fertigen Ton herausgerechnet. Dazu wird die Stimme nachgebaut, an den Film angepasst und abgezogen.

| Film | Änderung | Messung |
|---|---|---|
| 9 | Glockenläufe nur noch beim Ablösen (39.5, 45.0, 50.5 s); die übrigen sechs abgezogen | an den Stellen von −26…−28 auf −33…−37 dB, das ist der Pegel der Umgebung |
| 10 | Sequenzer ab dem Einschlag 9 dB leiser, Flöte ab 8.8 s 12 dB leiser, beide bis 15.4 s auf vollen Pegel | Sequenzer je Sekunde −7.4, −6.1, −4.9, −3.7, −2.4, −1.1, −0.1 dB |
| 11 | Flöten-Gruppen bei 8.74, 10.22 und 11.70 s abgezogen; erste Gruppe bei 13.18 s | Flöten-Grundtöne 15 bis 20 dB tiefer als in Film 9 |
| 12 | dieselben Gruppen mit allen 11 Tönen abgezogen | alle 11 Schlitze auf Umgebungspegel |
| 13 | Gruppe 11.70 s erst ab ihrem dritten Ton (11.97 s), ohne Glocke | Töne 3 bis 11 um 6.2 bis 3.9 dB leiser als in Film 9, dann 13.18 s (−3.5 dB), 14.66 s (−0.8 dB) |

Zum Vergleich zweier Fassungen dient `vergleich/spektrum.py`: Frequenzen über die Zeit, die Helligkeit zeigt die Lautstärke, der Farbton den Unterschied (blau leiser, rot lauter).

# Drei Irrtümer

## Falsches Takt-Raster (Film 2 bis 5)

Angenommen waren Taktstriche auf Vielfachen von 2.15 s ab Film-Zeit 0. Richtig ist: Szene 4 des Viewer-Films beginnt bei 129.8 s, die Taktstriche liegen bei 129.8 + n · 2.15 s. Das alte Raster lag um sechs Sechzehntel daneben. Einsatz und Schlussakkord sassen deshalb mitten im Takt, und der Nutzer hörte die Übergänge als «holprig».

Später zeigte sich auch: Die Szenen liegen genau auf Vielfachen von 0.1 s (Titel 9.700 s, nicht 9.695 s). Erst damit lag die neue Orgel phasengleich über der des Films.

## Fremde Glocke im Melodie-Modell (Film 10)

Das Modell der deutschen Flöten-Melodie wurde am Unterschied der beiden Sprachfassungen angepasst, mit einem freien «zweiten Echo» bei +0.806 s. Genau dort schlägt aber die Glocke der englischen Fassung. Sie geriet mit umgekehrtem Vorzeichen ins Modell und beim Abziehen in die Musik. Film 10 hatte deshalb drei fremde Glockenschläge (9.55, 11.03 und 12.50 s). Im Vergleichsbild waren sie als rote Streifen zu sehen; die erste Erklärung dafür war falsch.

Berichtigt in `an/floete6.py`: Echos nach der Regel des Erzeugers, englische Ereignisse nur als Störgrössen. Daraus entstand «Film 10 korrigiert».

## Zelle mit 6 statt 11 Tönen (Film 10 und 11)

Notiert war: Eine Zelle hat 6 Töne und dann eine Pause. Richtig ist: 11 Töne, keine Pause. Am Unterschied der Sprachfassungen waren die Töne 7 bis 11 kaum zu sehen. In Film 10 und 11 blieben sie deshalb unverändert stehen. Der Nutzer kreiste die Stellen im Vergleichsbild ein.

Berichtigt in `an/floete7.py`. Daraus entstand Film 12.

# Lehren

- Ein Modell, das am Unterschied zweier Fassungen angepasst wird, kann Teile der anderen Fassung aufnehmen. Freie Grössen dort festhalten, wo die andere Fassung ein Ereignis hat.
- Raster und Phase am Film nachmessen, nicht annehmen.
- Das Vergleichsbild zeigt dem Nutzer, was sich geändert hat. Er findet darin auch, was übersehen wurde.

# Offen

Film 10 ist nie mit dem vollständigen Modell neu gemischt worden, siehe [Offene Punkte](../offen.md).
