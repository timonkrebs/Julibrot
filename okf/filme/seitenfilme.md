---
type: Film Collection
title: "Die fünf Filme der Seite"
description: "Zu fünf Teilen der Seite gehört ein Film, deutsch und englisch. Hier stehen Titel, Dateien, technische Form, die Zuordnung zu den Uploads der Seite und was von der Herstellung erhalten ist."
resource: https://github.com/timonkrebs/Julibrot/tree/main/filme
tags: [filme, uploads, seite]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: dateien
    resource: https://github.com/timonkrebs/Julibrot/tree/main/filme
    title: "Filmdateien im Repository"
  - id: seite
    resource: https://github.com/timonkrebs/Julibrot/blob/main/index.html
    title: "Quelltext der Seite (die fünf video-Elemente)"
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 29.11. und 13.12.2026"
---

# Die Filme

| Teil der Seite | Deutsch | Englisch | Dauer |
|---|---|---|---|
| 2D-Ebenen | 4D Julibrot: ein Objekt, viele Schnitte | 4D Julibrot: one object, many slices | 4:17 |
| Phasenraum | Eine Wolke aus Bahnen, drei Schatten | A cloud of orbits, three shadows | 5:23 |
| Trap und Anziehung | Trap, Anziehung, Buddhabrot | Trap, Attraction, Buddhabrot | 5:48 |
| Knospen und Speichen | Warum sind die Speichen verschieden lang? | Why are the spokes different lengths? | 5:58 |
| 3D-Viewer | Vom Schnitt zum Körper | From Slice to Solid | 5:48 |

Kurznamen in Dateien und Skripten: `ebenen`, `labor`, `trap`, `speichen`, `viewer`, davor `de-` oder `en-`.

Jeder Film hat Sprecherstimme, Musik und Text im Bild. Gesprochen wird, was im Bild steht; Formeln, Zahlen und Zeichen sind ausgeschrieben.

# Technische Form

- 1920 × 1080, 30 Bilder pro Sekunde, Bild in H.264, Ton in AAC, Lautheit −16 LUFS.
- Jede Datei bleibt unter 20 MiB, weil ein Upload der Seite nicht grösser sein darf. Das ergibt 420 bis 510 kbit/s im Ganzen.
- Der Viewer-Film liegt zusätzlich als AV1-Fassung gleicher Grösse vor. Die Seite nimmt die schärfere AV1-Fassung, wenn der Browser AV1 flüssig abspielen kann, sonst H.264. Gewählt wird beim Aufklappen des Films; scheitert AV1, geht es mit H.264 weiter.
- Zu jedem Film gehört ein Vorschaubild (JPEG, 1280 × 720).

# Wo sie liegen

- **Im Repository** unter `filme/`, als gewöhnliche Dateien ohne Git LFS, zusammen rund 230 MB.
- **Bei der veröffentlichten Seite** als Uploads. Von dort lädt die Seite sie, über `/_blob/<Kennung>`.

Die Dateien im Repository stimmen Byte für Byte mit den Uploads überein (geprüft am 13.12.2026 über sha256). Die Seite lädt die Filme nicht aus dem Repository, siehe [Offene Punkte](../offen.md).

# Zuordnung Datei und Upload

| Datei | Kennung des Uploads |
|---|---|
| `de-ebenen.mp4` | `d1afa62bec3805496e023a9d5cc7eb80` |
| `de-ebenen.jpg` | `b3cdfc4709241be2d1cf37ee3c91d013` |
| `de-labor.mp4` | `815e7050f3a62ddb4f0da25959b600b4` |
| `de-labor.jpg` | `5640d44cc53cefd6674fbfb05af2726c` |
| `de-trap.mp4` | `5b2ffc817e3decae11a24dbd66505bc0` |
| `de-trap.jpg` | `38f28042134cf47b03c86bdd669edfd6` |
| `de-speichen.mp4` | `b5c1205d4c91ab4f56a69e0ca044be28` |
| `de-speichen.jpg` | `52473ff93824ca98052660509362ebbd` |
| `de-viewer.mp4` | `54d1a6b79fdac672fcf91316aa710733` |
| `de-viewer-av1.mp4` | `c8ef1fdcd619d2a980df6411b0ba0e11` |
| `de-viewer.jpg` | `6a552d98d788edc0fc9c56eb16e48fbb` |
| `en-ebenen.mp4` | `27d11d07474944ca47ec208972f26b4c` |
| `en-ebenen.jpg` | `dec24f32dc51905722f91b837f07719a` |
| `en-labor.mp4` | `f022557a24551adb1de4682b53b803fd` |
| `en-labor.jpg` | `f2ce12116533971c9f9abed672f523e1` |
| `en-trap.mp4` | `3925bfbc093f626b481165b36e4b6670` |
| `en-trap.jpg` | `e06afa8f6c6840aed1b66a694838e72b` |
| `en-speichen.mp4` | `5a4f3f07b005013f6aecb733770deceb` |
| `en-speichen.jpg` | `5c32a70fedd6166ac91a47982db702df` |
| `en-viewer.mp4` | `ce19060c7df571494f022f419f9b8e7e` |
| `en-viewer-av1.mp4` | `38f6183dbabd0ab93020a3f94eeee4d0` |
| `en-viewer.jpg` | `c6eb313d089f74c4feb59cc710e587b2` |

# Was von der Herstellung erhalten ist

| Teil | Stand |
|---|---|
| Bild | Die Skripte, die die Bilder gerechnet haben, sind am 29.11.2026 mit der Arbeitsumgebung verloren gegangen. Bei der Neuvertonung wurde das Bild nicht neu kodiert; es ist Bild für Bild das der Fassung davor. |
| Sprechtexte | erhalten, siehe [Skripte](../references/seitenfilme/index.md) |
| Stimme | am 29.11.2026 neu gesprochen, siehe [Sprecherstimme](sprecherstimme.md) und [Neuvertonung](neuvertonung.md) |
| Musik | aus dem Ton der Fassung davor herausgelöst und unter die neue Stimme gemischt; der Erzeuger ist verloren, siehe [Film-Musik](filmmusik.md) |
