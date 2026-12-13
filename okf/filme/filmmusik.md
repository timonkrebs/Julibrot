---
type: Reference
title: "Film-Musik"
description: "Wie die Musik der Filme aufgebaut ist, am genauesten für den Viewer-Film «Vom Schnitt zum Körper». Raster, Szenen, Tonart und die drei schnellen Stimmen, soweit sie aus dem fertigen Ton bestimmt wurden. Der Erzeuger selbst ist verloren."
tags: [filme, musik, analyse]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 10. bis 12.12.2026"
  - id: analyse
    resource: /references/fhnw-film/index.md
    title: "Skripte zur Analyse der Film-Musik (fhnw/an/)"
---

# Herkunft

Die Musik wurde für jeden Film eigens erzeugt, nichts ist von aussen geladen. Der Erzeuger hiess `ton/musik.py`; seine Endfassung («Bach», nach der Toccata BWV 565) ging am 29.11.2026 mit der Arbeitsumgebung verloren. Teile stehen noch im Gesprächsverlauf, siehe [Offene Punkte](../offen.md).

Alles Weitere auf dieser Seite ist aus dem fertigen Ton bestimmt und in den Skripten unter `fhnw/an/` nachgebaut. Angehört hat das niemand ausser dem Nutzer; es sind Messungen.

# Grundsätze

- Jeder Film hat eigene Musik. Die deutsche und die englische Fassung haben dieselbe Begleitung, aber andere Einsätze der Melodie.
- Unter der Stimme wird die Musik abgesenkt, im Viewer-Film um rund 9 dB, von 0.45 s vor bis 1.0 s nach dem Sprechen.
- Szenen haben eigenes Tempo. Alle Szenenwechsel liegen in Sprechpausen und haben Übergänge mit Riser, Wirbel und Einschlag.

# Viewer-Film im Einzelnen

- **Tonart:** h-Moll. Die Schluss-Szene steht einen Ganzton höher und endet auf einem Cis-Dur-Akkord (ab 345.86 s, danach 1.1 s Ausblenden).
- **Raster:** Die Szenen beginnen auf Vielfachen von 0.1 s: 9.7, 47.5, 86.8, 129.8, 233.0, 288.8, 305.9 und 327.5 s. Der Titel dauert 9.7 s (Takt 2.425 s).
- **Szene 4** (129.8 bis 233.0 s): 48 Takte zu 2.15 s, ein Sechzehntel dauert 0.134375 s. Taktstriche liegen bei 129.8 + n · 2.15 s. Die Musik ist dort eine Schleife von genau 17.2 s (8 Takte). Akkordfolge: iv iv i i VI III iv V.
- **Schlagzeug:** Kick auf den Sechzehnteln 0, 4, 8, 12; Hi-Hat auf 2, 6, 10, 14.

# Die drei schnellen Stimmen

## Glockenlauf («Klimpertöne»)

Sieben Töne, sehr hoch: fis, e, d, cis, h, ais, h. Das sind 7, 5, 3, 2, 0, −1 und 0 Halbtöne über dem Grundton h (MIDI-Nummer 95), im Abstand von 0.1008 s. Der Lauf erklingt 0.9 s nach Beginn jeder Sprechpause von mindestens 5 s. Er ist der Lauf vom Anfang der Toccata als Glockenspiel.

## Flöten-Melodie

Eine Zelle hat 11 Töne in Sechzehnteln: dreimal [T U L], dann [T U]. Die nächste Zelle schliesst ohne Pause an. T steigt von Zelle zu Zelle durch die Akkordtöne. Zu jeder Zelle gehört ein Glockenschlag eine Oktave über T am Zellbeginn, mit Echos nach 0.403 und 0.806 s.

Die deutsche und die englische Fassung haben dieselben Zellzeiten. Die englische beginnt mit dem Ton darunter ([L T U …]), und ihre Glocke schlägt sechs Sechzehntel später.

## Sequenzer

Durchlaufende Sechzehntel: eine Fugenfigur um einen liegenden Ton, der auf jedem ungeraden Sechzehntel steht. Er ist die lauteste Stimme der Musik. Sein Klang hat starke ungerade Teiltöne (1 : 0.32 : 0.54 : 0.21 : 0.27 …).

# Wie das bestimmt wurde

- **Unterschied der Sprachfassungen:** Zieht man den englischen Ton vom deutschen ab, hebt sich die Begleitung auf. Übrig bleiben die Melodien beider Fassungen.
- **Nachbau und Abziehen:** Jede Stimme wird mit den vermuteten Formeln nachgebaut, an den Film angepasst (Stärke und Phase je Teilton) und abgezogen. Wie viel danach übrig bleibt, zeigt, wie gut das Modell ist.

Zwei Irrtümer aus dieser Arbeit sind lehrreich und stehen in [Musik des FHNW-Films](../fhnw-film/musik.md): ein falsches Takt-Raster und ein Melodie-Modell, das die Glocke der anderen Sprachfassung enthielt.

# Wo es gebraucht wurde

Der [FHNW-Film](../fhnw-film/fhnw-film.md) nimmt seine Musik aus dem Viewer-Film und formt sie um.
