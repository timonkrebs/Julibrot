---
type: Playbook
title: "Neuvertonung der Filme"
description: "Wie die zehn Filme am 29.11.2026 eine neue Sprecherstimme bekamen, ohne Bild und Musik neu zu rechnen. Schritte, Skripte, Grenzen und Fallen."
tags: [filme, stimme, ton, skripte]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 29.11.2026"
  - id: skripte
    resource: /references/seitenfilme/index.md
    title: "Skripte der Neuvertonung"
---

# Ausgangslage

Von den Filmen gab es nur die fertigen Dateien: Bild, Stimme und Musik fest gemischt. Die Skripte der ersten Fassung waren verloren. Ziel war eine neue Stimme an denselben Stellen, mit derselben Musik und demselben Bild. Welche Stimme, steht in [Sprecherstimme](sprecherstimme.md).

# Schritte

Alle Skripte liegen als Belegkopien unter [Skripte](../references/seitenfilme/index.md), in `ton/src/`.

| Schritt | Skript | Was geschieht |
|---|---|---|
| 1 | `vorbereiten.sh` mit `trennen2.py` | Ton aus dem Film ziehen und in Stimme und Musik trennen (Modell UVR-MDX-NET-Inst_HQ_5, in Stücken) |
| 2 | `ausrichten.py` | die alte Stimme Stück für Stück zurücklesen und die Sätze der Sprechtexte zuordnen |
| 3 | `texte_setzen.py` | wo der Film anders spricht als der Sprechtext, gilt der Film |
| 4 | `vertonen.py` | neue Stimme an den alten Startzeiten; die Musik wird dort zusätzlich gedämpft, wo nur die neue Stimme spricht |
| 5 | `fertig.py` | auf die Lautheit des Originals bringen (−16 LUFS, Spitze höchstens −1.5 dBTP), als AAC kodieren, Bild ohne Neukodierung übernehmen |
| 6 | `pruefen.py` | jede neue Äusserung zurücklesen; Stellen prüfen, an denen nur die alte Stimme sprach |

Danach: Filme hochladen, die zwölf Kennungen in `index.html` ersetzen, veröffentlichen. Das war Version 113, siehe [Veröffentlichen](../seite/veroeffentlichen.md).

# Zahlen

- Trennung: Fehler in der Musik −12.5 dB gegenüber der Musik, Rest der Stimme −23 dB gegenüber der Stimme (gemessen an einem eigenen Testgemisch, `trenntest.py`). Spleeter war unbrauchbar.
- Trennen dauert etwa das 1.25-fache der Filmlänge.
- Ton im fertigen Film: AAC mit 96 kbit/s; beim deutschen Viewer-Film 80 kbit/s, damit die Datei unter 20 MiB bleibt.

# Fallen

- **Speicher:** Das ganze Stück auf einmal zu trennen, sprengt den Speicher. Also in Stücken von 15 s, mit frischem Trenner je Stück. Nie zwei Trennungen oder Trennung und Spracherkenner gleichzeitig.
- **Überschwingen nach AAC:** Der Begrenzer braucht Abstand zur Spitze (Standard −2 dB, beim deutschen Viewer-Film −4 dB).
- **Texte:** Für `de-speichen` und die Viewer-Filme wurden die Sprechtexte aus der Rückerkennung und den Texten der Seite zusammengestellt (`texte.json`). Zum Viewer-Film gibt es keinen Sprechtext der ersten Vertonung; er kam später dazu.
- **Erster Versuch des Viewer-Films** hatte die Wörter «Julia Re» und «Julia Im» nicht und wurde ersetzt.

# Daten je Film

Unter `ton/film/<film>/` liegen je Film:

| Datei | Inhalt |
|---|---|
| `saetze.json` | die Sätze mit den Zeiten der alten Stimme |
| `plan_neu.json` | Zeitplan der neuen Stimme: Start, Ende, Tempo, wie gut der Satz zurückerkannt wurde |
| `texte.json` | nur wo nötig: die zusammengestellten Sprechtexte |
| `alt_plan.json` | wo vorhanden: die gefundenen Äusserungen der alten Stimme |

Die Sprechtexte der ersten Vertonung stehen in `hist/skripte_v1.py` und `hist/skripte_en_v1.py`.

# Übertragung der Filme

Am 29.11.2026 lagen die Filme nur als Uploads der Seite vor, und von dort liessen sich höchstens 4 MiB auf einmal holen. Der Ausweg war eine private Hilfsseite «Julibrot: Filme übertragen»: Sie lud im Browser des Nutzers jeden Film, schnitt ihn in Teile von 4 000 000 Bytes und lud die Teile wieder hoch; hier wurden sie zusammengesetzt und über die Prüfsumme bestätigt.

Heute ist das nicht mehr nötig: Die Filme liegen im Repository. Die Hilfsseite kann gelöscht werden, siehe [Offene Punkte](../offen.md).

# Was nicht geht

Die Musik allein neu zu mischen oder das Bild zu ändern, geht mit diesen Skripten nicht. Dazu fehlen die Skripte der ersten Fassung, siehe [Film-Musik](filmmusik.md).
