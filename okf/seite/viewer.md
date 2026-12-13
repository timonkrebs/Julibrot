---
type: Component
title: "3D-Viewer"
description: "Wie der 3D-Viewer der Seite rechnet: Ablauf eines Bildes, Budgets auf dem Handy, Ruhen ausser Sicht, Bild- und Video-Export, und die Schalter und Haken für Prüfungen und Render-Skripte."
resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
tags: [seite, viewer, webgl, export, pruefen]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: seite
    resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
    title: "Quelltext der Seite, Version 120 (Hauptskript ab Zeile 1781)"
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll"
---

# Was er zeigt

Einen dreidimensionalen Schnitt durch den 4D-Raum (Re c, Im c, Re z₀, Im z₀). Die Regler Morph, Phase und Sweep drehen den Schnitt im 4D-Raum, Offset verschiebt ihn entlang der vierten Richtung. `mapping()` liefert, wohin die drei Raumachsen im 4D-Raum zeigen. Daneben gibt es einen zweiten Darstellungsweg, die Bahndichte (`state.holo`), mit eigenem Ablauf.

Der Viewer steht im Hauptskript von `index.html`, in `.app`: Bühne `#stage` mit der Zeichenfläche `#view` (WebGL 2), daneben die Regler `aside.panel`.

# Ablauf eines Bildes

`frame(t)` läuft über `requestAnimationFrame` und nur, wenn `requestFrame()` es verlangt. Die Reihenfolge:

1. **Ruhen:** Ist der Viewer nicht zu sehen (`viewResting()`), geschieht nichts. Siehe [Laden](laden.md).
2. **Grafikkarte beschäftigt:** Solange frühere Arbeit noch läuft (`gpuBusy()`, über Fences), wird nur neu angefragt.
3. **Shader bereit:** Die Shader werden beim Laden parallel übersetzt (`KHR_parallel_shader_compile`). Bis `programReady` für alle gilt, steht im Status «Shader werden vorbereitet …».
4. **Last anpassen:** Aus der Dauer des letzten Bildes regeln sich die Grösse der Vorschau (`previewPix`, `loRes`) und der Bänder (`bandPix`, `bandPixD`).
5. **Vorschau, dann Feinarbeit:** Während der Bedienung gibt es nur eine grobe Vorschau. Danach wird das Volumen in Bändern gerechnet und in mehreren Sammeldurchgängen verfeinert. Scrollt die Seite, wartet die Feinarbeit (`pageMoving`).

`window.__ffReady` ist `false`, sobald ein Bild verlangt ist, und `true`, wenn das Bild fertig ist. Darauf warten alle Skripte.

# Budgets

Die Seite erkennt die Bedienung mit dem Finger an `(pointer: coarse)` und rechnet dann sparsamer:

| Grösse | mit dem Finger | sonst |
|---|---|---|
| Bildpunkte (`maxPix`) | 1.2 Millionen | 2.2 Millionen |
| Voxel des Volumens (`maxVoxels`) | 4 Millionen, also 159³ | 16 Millionen |
| Sammeldurchgänge (`maxAccum`) | 16 | 24 |

# Export

- **Einzelbild:** zum Beispiel A4 quer bei 600 dpi (7016 × 4960). Das Bild wird in Bändern gerechnet. Vorsicht in Skripten: `exportInfo().done` kommt vor dem PNG; auf das Feld `png` warten.
- **Video:** über WebCodecs (`VideoEncoder`). Ein Video läuft zwischen Eckpunkten (`videoKey`); `previewAt` zeigt eine Stelle dazwischen. Der Bereich des Schnitts gehört zu den Eckpunkten, der Staub nicht.
- **Datenstempel** «wie bei alten Kameras» (`state.stamp`, `stampLines`, `burnStamp`): wird ins Bild eingebrannt, auch im Export.
- **Koordinatenachsen** (`#coords`, `updateCoords`): eine SVG-Überlagerung nur im Viewer. Der Video-Export enthält sie nicht.

Bild- und Video-Export laufen auch weiter, wenn der Viewer ausser Sicht ist.

# Schalter für Prüfungen

Vor dem Laden gesetzt, schaltet `window.__FF_TEST` den Prüfmodus ein:

| Schlüssel | Wirkung |
|---|---|
| `rest` | Ruhen ausser Sicht bleibt eingeschaltet. Ohne `rest` rechnet der Viewer im Prüfmodus sofort, damit Render-Skripte unverändert laufen. |
| `state`, `cam` | Startzustand vorgeben; mit `cam` wird die Kamera sofort eingepasst statt vom Startabstand her |
| `maxAccum` | Zahl der Sammeldurchgänge begrenzen |
| `exportBand` | feste Bandgrösse beim Export (sonst 15 000 Bildpunkte mit dem Finger, 60 000 sonst); 2.2e6 rechnet ein ganzes 1080p-Bild je Schritt |
| `noContext`, `noParallel`, `jxNoGL`, `holoNoWorker`, `bxNoWorker` | einzelne Wege abschalten, um die Ausweichwege zu prüfen: kein Grafik-Kontext, kein paralleles Übersetzen, 2D-Ebenen ohne WebGL, Rechnen ohne Worker |
| `bxSeed` | fester Zufallsstart für das Phasenraum-Labor |

Im Prüfmodus gibt es ausserdem `window.__ffDebug` (unter anderem `state`, `view`, `grid()`, `adaptGrid`, `exportStart({size: [w, h], samples})`, `exportInfo()`, `videoKey`, `videoStart`, `videoInfo`, `previewAt`, `letterShown()`) und `window.__ffGL()` für den Grafik-Kontext.

Wie die Prüfungen das nutzen, steht in [Werkzeuge](../werkzeuge.md).

# Übergaben zwischen den Teilen

| Funktion | Richtung | Zweck |
|---|---|---|
| `__ffShowSlice(o)` | Staub und Faden → Viewer | einen Schnitt zeigen: Preset, Achse, Lage, 4D Offset |
| `__ffShowStack(o)` | Staub und Faden → Viewer | den Stapel einer Strecke als 3D-Schnitt zeigen |
| `__ffShowRing(o)` | Staub und Faden → Viewer | die Julia-Mengen einer Schleife als Ring zeigen |
| `__ffView()` | Viewer → Staub und Faden | der aktuelle Schnitt: `M` (Zuordnung), Offset, Schnittebene |
| `__ffSyncToSf`, `__sfTake` | Viewer → Staub und Faden | Knopf «In Staub und Faden zeigen»: den Schnitt des Viewers ins Lab übernehmen, wenn das Lab ihn zeigen kann |
| `__ffJump` | Leiste | zu einem Teil springen |
| `__ffCalm()` | alle Teile | Start erst, wenn die Seite ruhig steht, siehe [Laden](laden.md) |

# Eigene Formen

Die Buchstaben-Knöpfe und eigene Funde beschreibt [Buchstaben](buchstaben.md). Eigene Funde liegen im Browser unter `fractal-forge-letters`.
