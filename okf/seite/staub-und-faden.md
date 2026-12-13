---
type: Component
title: "Staub und Faden"
description: "Der Teil «Staub und Faden» der Seite und sein Zusatz «Wohin die Fäden im Unendlichen laufen», mit der Rechnung dahinter."
resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
tags: [seite, staub, faeden, mathematik]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 1. und 11.12.2026"
  - id: seite
    resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
    title: "Quelltext der Seite (Abschnitt sf, Skripte ab Zeile 1214 und 13525)"
---

# Der Teil

`section#sf` ist ein Lab in sechs Ebenen. Eine Ebene nimmt zwei der vier Koordinaten (Re c, Im c, Re z₀, Im z₀). Der Teil zeigt einzelne Körner des Julia-Staubs und die Fäden, die sie zeichnen, wenn c wandert. Er bringt eigenen Stil und eigenes Skript mit (ab Zeile 13525) und tauscht Schnitte mit dem [3D-Viewer](viewer.md) aus.

Seit Version 118 hat der Teil nur noch einen Zusatz. Der frühere erste Zusatz «Was ‹anziehend› heisst und warum Körner die Plätze tauschen» ist entfernt, weil der Hauptteil das ausführlicher erklärt.

# Zusatz «Wohin die Fäden im Unendlichen laufen»

`details#sf-far`, seit Version 114, mit eigenem Skript (ab Zeile 1214). Er enthält Presets, die Regler Morph, Phase, Sweep und Offset, den Knopf «Schnitt aus dem Viewer», Blick entlang X, Y oder Z und die Ansicht «Unendlich auf Kugel».

Die Frage dahinter kam vom Nutzer: Laufen die Fäden auf Punkte zu?

# Rechnung

Weit draussen liegt der Staub dicht an vier exakten Flächen, den Rückgraten:

c = −z₀² + s·z₀ + b, mit s = ±1 und b ∈ {0, −1}

- b = 0: z₀ ist ein Fixpunkt (s = 1) oder springt auf einen (s = −1).
- b = −1: z₀ gehört zu einem Zyklus der Periode 2 oder springt darauf.

Für den Schnitt mit Morph 0, Sweep 0, Offset 0 (X = Re c, Y = Im c, Z = h = Im z₀, Re z₀ = 0) heisst das:

- c = h² + i·h: z₀ = i·h ist Fixpunkt, anziehend für h < 1/2, abstossend ab c = 1/4 + i/2.
- c = h² − i·h: i·h springt auf den Fixpunkt −i·h.
- c = h² − 1 ± i·h: Zyklus der Periode 2, abstossend ab h ≈ 0.243.

Die Bündel werden nach aussen schmaler: in Im c etwa 1/(2h) breit (bei h = 10 also 0.050), in Re c etwa 1/(2h²). Die Fäden laufen ins Unendliche. Die Spitzen, die man im Viewer sieht, sind der Austritt aus der gerechneten Box oder das Ende der Staub-Reichweite.

# Darstellung im Zusatz

- Die Rückgrate werden als Höhenlinien in der gestauchten z₀-Ebene gezeichnet.
- Farben wie bei den Körnern: Periode 1 gelb `#ffd24a`, Periode 2 orange `#ff8a3d`. Dick heisst selbst periodisch, dünn heisst springt darauf, blass heisst der Zyklus ist anziehend.
- Fluchtpunkte: bei Morph 0 einer, der sich mit 2·(Phase − Sweep) dreht; sonst zwei gegenüber.
- «Schnitt aus dem Viewer» rechnet die Winkel aus `__ffView().M` zurück.

# Beim Ändern beachten

Die Stilregeln des Zusatzes stehen im Stilblock des Teils vor der Regel `@media (max-width: 900px) { .sf-grid`. Die Regel `.sf-more-scr svg { width: 100% }` muss für die kleinen Farbmuster der Legende überschrieben werden.
