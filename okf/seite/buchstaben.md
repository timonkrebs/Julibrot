---
type: Reference
title: "Buchstaben im 3D-Viewer"
description: "Die Buchstaben-Knöpfe des Viewers zeigen Schnitte, die wie Buchstaben aussehen. Hier steht, wie sie gesucht und vereinheitlicht wurden, welche Felder ein Buchstabe hat und was noch nicht stimmt."
resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
tags: [seite, viewer, buchstaben]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 9. und 10.12.2026"
  - id: seite
    resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
    title: "Quelltext der Seite (Block LETTERS im Hauptskript)"
---

# Stand

21 von 26 Buchstaben sind gefunden (Version 117): A C D E F H I J K L M N P R T U V W X Y Z. Nicht gefunden sind B, G, O, Q und S. Die Kandidaten dafür waren Ringe der Faden-Familie, die wie Augen oder Hufeisen aussehen, und für das S Bänderstapel.

Die Buchstaben stehen im Hauptskript im Block `LETTERS`. `letterShown()` meldet, ob gerade genau ein Buchstabe zu sehen ist.

# Felder eines Buchstabens

| Feld | Bedeutung |
|---|---|
| Morph, Sweep, Phase, Offset | der Schnitt im 4D-Raum |
| Bereich (`cx`, `cy`, `cz`, `bx`, `by`, `bz`) | Mitte und halbe Kanten der Box, die gerechnet wird |
| Staub | wie weit der Staub um den Körper reicht |
| `cap` | Versalhöhe in Fraktal-Einheiten. Mit `cap` wird der Buchstabe unabhängig vom Bildformat so gross gezeigt, dass seine Höhe 69 % der kürzeren Bildseite ist. |
| `ev` | Belichtungs-Ausgleich, wirkt nur auf das Fraktal, nicht auf den Hintergrund (`uLetterEv`) |
| `aim` | Blickziel |
| Zoom | gilt nur noch für Buchstaben ohne `cap`, also für eigene Funde |

`cap` und `ev` wirken nur, solange `letterShown()` den Buchstaben meldet. Im Video wird `ev` zwischen den Eckpunkten gemischt, damit es beim exakten Buchstaben-Bild nicht aufblitzt (seit Version 117).

# Wie sie gefunden wurden

1. **Nachbau des Viewers** ausserhalb des Browsers (C-Code für Volumen und Projektion), an echten Viewer-Bildern geeicht: Silhouetten deckungsgleich, der Nachbau etwas fetter.
2. **Wertung** gegen Vorlagen aus fetten Grotesk-Schriften: Deckung der unscharfen Masken, Löcher, Buchten, Anteil an der Hülle, Auswüchse, Streuteile. Ohne Buchten und Hüllen-Anteil wurden Kugeln als S oder G gewertet.
3. **Suche** über Morph, Sweep, Phase, Offset und 81 Blickrichtungen, danach lokale Verbesserung mit Strafen für angeschnittene Körper, Nebel und Blick von unten.
4. **Auswahl von Auge** im echten Viewer. Die Automatik verschlechterte D, N, T und W, weil der Nachbau das Material nicht sieht.
5. **Abgleich im Viewer:** `cap`, `aim` und `ev` in fünf Durchgängen eingestellt.

# Symmetrien des Schnitts

Geprüft und beim Suchen genutzt:

- (Morph, Sweep, Phase, Offset) und (Morph, 180 − Sweep, 180 − Phase, −Offset) ergeben dasselbe Bild, links und rechts gespiegelt.
- Sweep + 180 mit −Offset ergibt das Bild auf dem Kopf.
- Phase und Phase + 180 ergeben dasselbe.

# Warum manche dunkel waren

Die Lichter stehen fest im Raum und kommen von oben. Buchstaben mit Blick von unten (C, E, F, I, U in Version 115) waren deshalb dunkel. Abhilfe: denselben Buchstaben über eine Symmetrie von oben zeigen. Das U wurde so von Helligkeit 48 auf 125 gebracht.

# Ergebnis

| | Version 115 | Version 116 |
|---|---|---|
| Versalhöhe in % der kürzeren Bildseite | 56–98 | 68.9–69.5 |
| Helligkeit | 52–137 | 114–115 |
| Mitte neben der Bildmitte | bis 7.9 % | höchstens 0.2 % |

Im Querformat 1024 × 783 reichen A und M mit schwachen Spitzen bis nahe an den oberen Rand.

# Was noch nicht stimmt

- Es gibt zwei Materialien: Faden-Bündel mit Dunst (A D H I M N V W X Y) und breite Bänder (C J K R T U Z).
- E hat unten ein Knäuel, P ist klobig, W wird noch leicht von unten gesehen.
- Bei jedem Morph mit festen Bereichen schneidet die Box unterwegs manchmal einen Lappen flach an. Eine grössere Box hilft nicht.

# H für den FHNW-Film

Für die Videos wurde das H am Export abgeglichen, damit es so hoch und so hell ist wie F, N und W: Bereich Mitte (0.18, 0.05, 0.6), halbe Kanten (1.6, 2, 2.9), Staub 1.5, `cap` 5.421, `ev` −0.61. Siehe [Bild des FHNW-Films](../fhnw-film/bild.md).

# Skripte

Die Skripte der Suche liegen nicht im Repository, siehe [Offene Punkte](../offen.md).
