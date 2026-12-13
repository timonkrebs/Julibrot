---
type: Reference
title: "Skizzen ausserhalb der Seite"
description: "Skizzen und Rechnungen, die im Gespräch entstanden und nicht auf der Seite sind – das Skelett mit seiner Kern-Entropie und zwei verworfene Ideen."
tags: [skizzen, mathematik, hubbard-baum]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 28. und 29.11.2026"
---

Keine dieser Skizzen ist auf der Seite, und ihre Dateien liegen nicht im Repository. Die Frage nach den Fäden im Unendlichen wurde dagegen zu einem Zusatz der Seite, siehe [Staub und Faden](seite/staub-und-faden.md).

# Skelett und Kern-Entropie

Eine Skizze zum Hubbard-Baum, im Gespräch am 29.11.2026 gezeigt.

**Was sie zeigt:** Sieben Beispiele (Basilika, Kaninchen, Drei Arme, Antenne c = −1.5437, Dendrit c = i, Flugzeug, Spitze c = −2). Links die Julia-Menge mit ihrem Skelett; ein Knopf zeigt, wie z² + c das Skelett über sich selbst legt. Rechts eine Karte der oberen Hälfte der Mandelbrot-Menge und eine Wachstumskurve, deren Steigung die Entropie ist.

**Rechnung:** Aus der Bahn von 0 und einer festen Kantenliste je Beispiel entsteht eine Matrix: Das Bild jeder Kante ist der Weg im Baum zwischen den Bildern ihrer Enden. Die Dehnung λ ist der grösste Eigenwert, die Kern-Entropie ln λ.

**Ergebnisse** für die sieben Beispiele, in dieser Reihenfolge:

| Beispiel | λ |
|---|---|
| Basilika | 1 |
| Kaninchen | 1 |
| Drei Arme | 2^(1/3) = 1.259921 |
| Antenne | √2 = 1.414214 |
| Dendrit | 1.521380 (Lösung von λ³ − λ − 2 = 0) |
| Flugzeug | 1.618034 (goldener Schnitt) |
| Spitze | 2 |

**Unabhängig geprüft:** Die Gestalt des Baums wurde ein zweites Mal durch Wegsuche im Raster der gefüllten Julia-Menge bestimmt; beide Wege ergeben denselben Baum (Unterschied höchstens 7e-6).

**Eine Falle:** Beim Zurückziehen der Kanten müssen die Enden an den Bahnpunkten festgehalten werden. Sonst schaukeln sich Rundungsfehler an anziehenden Punkten auf.

# Verworfen

- **Zwei Lupen:** Karte und Julia-Menge gleichen sich an Misiurewicz-Punkten (nach Tan Lei). Der Nutzer: «lass die Lupe sein».
- **Mulden:** ein Magnet auf dem Diamant-Hierarchiegitter und das Newton-Verfahren für z³ − z. Der Nutzer: «zu weit weg von dem, was das Artefakt macht».
