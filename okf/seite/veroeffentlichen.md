---
type: Playbook
title: "Eine neue Version der Seite veröffentlichen"
description: "Die Schritte von der Änderung bis zur veröffentlichten und eingecheckten Version, und was für die Uploads der Seite gilt."
tags: [seite, veroeffentlichen, uploads, repository]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll"
---

# Wo die Seite lebt

Die Seite ist ein Claude-Artefakt mit dem Titel «4D Julia Morph», öffentlich lesbar. Ihre Adresse steht bewusst nicht im Repository, siehe [Regeln](../regeln.md). Das Repository hält dieselbe Datei als `index.html`, dazu Schriften, Filme, Prüfungen und dieses Wissen.

Veröffentlicht wird nur auf Wunsch des Nutzers.

# Schritte

1. **Stand feststellen.** Die Kennung der veröffentlichten Version und die Prüfsumme (sha256) ihrer `index.html` holen. Die lokale Ausgangsdatei muss Byte für Byte dieselbe sein. Stimmt das nicht, zuerst die veröffentlichte Fassung holen.
2. **Ändern per Skript.** Die neue Fassung entsteht aus der vorigen durch ein Skript mit gezählten Ersetzungen: Jede Ersetzung muss genau so oft treffen wie erwartet, sonst bricht der Bau ab. Danach alle Skriptblöcke der Datei auf Syntax prüfen und den ganzen Unterschied zur vorigen Fassung einmal durchlesen.
3. **Prüfen.** Die Prüfungen aus [Werkzeuge](../werkzeuge.md) laufen lassen. Für die Änderung selbst eigene Prüfungen schreiben: deutsch und englisch, 984 Pixel und 400 Pixel Breite, hell und dunkel, keine Seitenfehler. Bildschirmfotos ansehen.
4. **Veröffentlichen.** Nur `index.html` ersetzen, die übrigen Dateien bleiben. Weil die Seite öffentlich ist, verlangen die Werkzeuge bei jeder Änderung die Angabe dieses Zustands und des Titels.
5. **Vergleichen.** Die Prüfsumme der hochgeladenen Datei mit der lokalen vergleichen.
6. **Einchecken.** `index.html` im Repository ersetzen, die Prüfungen aus dem Repository heraus laufen lassen, committen und pushen. Die Commit-Nachricht sagt, was sich für den Betrachter ändert.
7. **Festhalten.** Einen Eintrag ins [Arbeitsprotokoll](../log.md) schreiben, [Versionen](versionen.md) ergänzen und betroffene Seiten dieses Wissens nachführen.

Kleine Textänderungen lassen sich auch direkt als Ersetzung in der veröffentlichten Datei machen. Die Schritte 1 und 5 bis 7 gelten trotzdem.

# Vor jedem Push

Alle neuen Dateien nach E-Mail-artigen Zeichenfolgen, Schlüsseln, Namen und Pfaden zu Uploads durchsuchen. Commits tragen eine Noreply-Adresse. Das Repository ist öffentlich.

# Uploads der Seite

Filme und Vorschaubilder liegen nicht in der Seite, sondern als Uploads daneben. Die Seite lädt sie über `/_blob/<Kennung>`.

- Ein Upload darf höchstens 20 MiB gross sein, alle zusammen 1 GiB. Stand 13.12.2026: 24 Dateien, 231 MB.
- Ein neuer Film bekommt eine neue Kennung. Sie wird an allen Stellen in `index.html` eingetragen: `src`, `poster`, `data-av1` und in `data-en-attrs` für die englische Fassung.
- Beim Herunterladen kommen höchstens 4 MiB je Abruf zurück. Laut Beschreibung des Werkzeugs lassen sich grössere Dateien in Teilen holen und über die Prüfsumme bestätigen; ausprobiert ist das in diesem Projekt nicht. Die aktuellen Filme liegen ohnehin im Repository.
- Alte Uploads werden nur auf Wunsch gelöscht, und erst nach der Prüfung, dass die veröffentlichte Seite sie nirgends nennt. Löschen ist nicht umkehrbar und trifft auch ältere Versionen der Seite.

Welche Datei zu welchem Upload gehört, steht in [Filme der Seite](../filme/seitenfilme.md).

# Dateien neben der Seite

Neben `index.html` liegen bei der veröffentlichten Seite die Schriften. Drei werden gebraucht, vier alte liegen noch dort, siehe [Offene Punkte](../offen.md).
