---
type: Convention
title: "Regeln für die Arbeit am Projekt"
description: "Sprache, Umgang mit Privatem und Öffentlichem, was nur auf Wunsch geschieht, und wie Änderungen an der Seite abgesichert werden."
tags: [regeln, privat, veroeffentlichen]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll"
---

# Sprache

- Antworten auf Deutsch, in der Du-Form, in Schweizer Schreibweise: «ss», nie «ß».
- Schreibt der Nutzer englisch, wird englisch geantwortet.
- Die Seite ist zweisprachig. Jeder neue Text braucht seine englische Fassung (`data-en`).

# Privat und öffentlich

- Die E-Mail-Adresse des Nutzers ist privat. Sie geht an keinen fremden Dienst, also auch in kein Repository, keinen Commit und keine Datei, die hochgeladen wird.
- Das Repository und die veröffentlichte Seite sind öffentlich. Vor jedem Push werden alle neuen Dateien nach E-Mail-artigen Zeichenfolgen, Schlüsseln und Namen durchsucht; Commits tragen eine Noreply-Adresse.
- Die Adresse der veröffentlichten Seite steht bewusst nicht im Repository. Sie kommt nur hinein, wenn der Nutzer es verlangt.
- Eine Lizenz hat das Repository nicht. Das entscheidet der Nutzer.

# Nur auf Wunsch

Diese Dinge geschehen nicht ungefragt, auch wenn sie naheliegen:

- die Seite ändern oder neu veröffentlichen, wenn es nicht verlangt ist
- Filme neu vertonen oder neu rechnen
- Uploads der Seite oder andere Dateien löschen
- etwas ins öffentliche Repository legen, das bisher nicht dort war

Was dabei auffällt, wird gemeldet und in [Offene Punkte](offen.md) festgehalten.

# Ehrlich über Grenzen

- Ton kann nicht angehört werden. Über Musik und Stimme gibt es nur Messungen: Pegel, Spektrum, Rückerkennung der Sprache. Das wird jedes Mal gesagt.
- Das Gerät des Nutzers ist nicht zu sehen. Zahlen zur Geschwindigkeit stammen aus einer Nachbildung, siehe [Werkzeuge](werkzeuge.md).
- Fehler in früheren Aussagen werden benannt, sobald sie gefunden sind. Zwei Beispiele stehen in [Musik des FHNW-Films](fhnw-film/musik.md).

# Zielgerät

Der Nutzer arbeitet auf einem Falt-Handy: Innenbildschirm 984 CSS-Pixel breit bei zweifacher Pixeldichte, Chrome auf Android, Bedienung mit dem Finger. Die Seite erkennt das an `(pointer: coarse)` und rechnet dann mit kleineren Budgets, siehe [3D-Viewer](seite/viewer.md).

# Änderungen an der Seite absichern

Der Ablauf steht in [Veröffentlichen](seite/veroeffentlichen.md). Die Grundsätze:

- Vor jeder Änderung prüfen, dass die lokale Kopie Byte für Byte der veröffentlichten Fassung entspricht.
- Änderungen als Skript mit gezählten Ersetzungen schreiben: Jede Ersetzung muss genau so oft treffen wie erwartet, sonst bricht der Bau ab.
- Erst prüfen, dann veröffentlichen, dann die hochgeladene Datei mit der lokalen vergleichen.
- Jede veröffentlichte Version auch ins Repository einchecken.
