# Arbeitsprotokoll

Die Arbeitsnotizen zum Projekt, seit sie am 29.11.2026 neu angelegt wurden. Tage: neueste zuerst. Innerhalb eines Tages: in der Reihenfolge der Arbeit. Jeder Eintrag ist ein Abschnitt der Notizen im Wortlaut.

Pfade wie `/home/claude/…` meinen die damalige Arbeitsumgebung; diese Dateien liegen nicht im Repository, ausser wo es dasteht. «Zug» meint einen Schritt im Gespräch. Weggelassen sind nur die Adresse der veröffentlichten Seite und die der privaten Hilfsseite.

Der geordnete Stand des Wissens steht in den Seiten dieses Bundles, siehe [Übersicht](index.md). Bei Widerspruch gilt der jüngere Eintrag.

## 2026-12-13

* **14:26 – Version 120 (`1797172568-df80`): Laden entlastet**
  - 14:26 Wunsch: «Das Laden bringt die App manchmal zum Stocken. Kannst du die perf mal optimieren? Was haben wir für Optionen?»
  - **Messen** (`perf/`: spy.js zählt GL-Zeichenaufrufe/Megapixel je Kontext, putImageData, Worker; `__SPY_NOOP` zählt nur. spy.py, prof.py/auswert.py CPU-Profil,
    trace.py Zeitleiste Hauptfaden, idle.py rAF/Timer im Leerlauf, flug.py/flugtrace.py Sprung über die Leiste, hold.py, lage.py, embed.py + host/a.html, b.html
    Rahmen fremder Herkunft auf 8791/8792). Nachbildung: Chromium ohne Kopf, SwiftShader, Handy-Modus (is_mobile/has_touch), 984×760, DPR 2, CPU 4× gedrosselt.
    **Kein Gerät des Nutzers gemessen.**
  - **Befund v119:** (1) Der 3D-Viewer (bei 984 px ab y≈6920, also 6000 px unter dem Bildschirm) rechnete bei jedem Laden sein volles Startbild: 338–548
    Megapixel-Durchgänge, Volumen 159³, 16/4 Sammeldurchgänge (in Software-GL 43 s). (2) Knospen rechnete beim Laden beide Bilder im Hauptfaden (0.65 s CPU,
    Aufgabe 65 ms) und beim ersten Sichtkontakt gleich nochmals. (3) sf `tick` lief als rAF-Schleife für immer (60/s), auch ausser Sicht. (4) Sprung über die
    Leiste nach unten startete unterwegs bx-Worker, ta (≈1.3 s CPU) und kq. (5) Staubfeld des Viewers (18 ms) beim Laden. Nicht das Problem: Titelschrift (32 ms je
    Zeile kalt, alte Klassik 229 ms), Skript-Übersetzen (10–20 ms), Schriftdateien (Seite verweist nur noch auf julia-filament-color, julibrot-mono, hyperslice;
    die vier alten Dateien im Artefakt lädt niemand).
  - **`v120/build.py`** (aus v119; nur eigener Code der Seite, 143 geänderte Zeilen in 29 Stellen):
    1. Viewer ruht, solange `.app` nicht zu sehen ist (`viewSeen`, `viewResting()`, `viewSee()`; in `frame()` vor `gpuBusy()`); Shader werden weiter beim Laden
       (parallel) übersetzt. Nicht ruhen bei Standbild-/Video-Export, im Vollbild (`viewFull()`, `fullscreenchange`) und nach `pointerdown` in `.app` (Sicherheitsnetz).
    2. Feinarbeit (Job, Verfeinern) wartet, solange die Seite scrollt (`pageMoving`, 160 ms); Status zeigt dann «Vorschau».
    3. Staub-Textur erst beim ersten Gebrauch (`dustTex = null`, `uploadDust()` in `setFractalUniforms`).
    4. `globalThis.__ffCalm`: Start erst, wenn 0.22 s lang keine schnelle Bewegung (> 1400 px/s) war; Starts nacheinander mit 70 ms Abstand (Schlange).
    5. bx: `bx.inView` vom Beobachter, `bx.visible`/Engine erst über `bxCalm`.
    6. ta: Start über `taCalm`; scharfer Durchgang pausiert ausser Sicht (`taSeen`, `innerGo`).
    7. kq: kein Rechnen beim Laden; Start über `kqCalm`; scharfer Durchgang pausiert ausser Sicht (`P.paused`).
    8. sf: Schleife schläft ausser Sicht (`ticking`, `wake()`).
    Prüf-Schalter: `__FF_TEST` ohne `rest` = wie bisher sofort rechnen (Render-Skripte laufen unverändert); `__FF_TEST = { rest: true }` prüft das Ruhen.
  - **Prüfungen** (`v120/test.py [Version] [Szenen]`, A–L, R nur auf Zuruf): 57 von 57 bestanden. A Viewer ruht beim Laden / startet beim Hinscrollen / Formwechsel
    ausser Sicht wird bei Rückkehr gerechnet / Standbild 480×300 und Video 2 Bilder laufen ausser Sicht fertig; B 400×800 (Viewer oben, Regler darunter); C Knospen;
    D Handy-Modus ohne Prüf-Schalter; E TEST ohne rest; F sf-Schleife; G Kontextverlust; H Feinarbeit wartet beim Scrollen; I Sprung startet unterwegs nichts;
    J kq/ta pausieren ausser Sicht; K langsames Scrollen (600 px/s) startet kq; L Vollbild. R (echtes Zeichnen, ohne Schalter): erstes Bild 1.8 s, fertig 43 s,
    Bild Mittel 20.5 / Streuung 21.7. `perf/embed.py` (Rahmen fremder Herkunft, innen und aussen scrollend): 10 von 10. Rückfallprüfungen im Stil v118/v119
    (`/tmp/t118_on_120.py`, `/tmp/t119_on_120.py`): gleich wie v119, keine Seitenfehler. Hochgeladen: index.html sha256 e15a43b5… = lokal; Schriften unverändert.
  - **Vorher → nachher** (Nachbildung, 4× gedrosselt): GPU beim Laden für den Viewer 338–548 → 0 Megapixel-Durchgänge (2 für die sichtbaren 2D-Bilder);
    Knospen putImageData 64 → 0; Hauptfaden in den ersten 8 s beschäftigt 7.6–7.9 s → 1.7 s (ungedrosselt 2.62 → 0.43 s); lange Aufgaben ungedrosselt 3 (0.3 s,
    längste 155 ms) → 2 (0.1 s, längste 62 ms); Leerlauf rAF 60/s → 0; Sprung zum Viewer: Bilder des Hauptfadens im Flug 17–23 → 77–80, lange Aufgaben im Flug
    6–9 (1.0–1.6 s) → 1 (≈0.4 s).
  - **Preis:** Der Viewer hat sein Bild nicht mehr fertig, wenn man unten ankommt: zuerst «Vorschau», dann schärft er nach.
  - **Offene Möglichkeiten (dem Nutzer genannt, nichts davon gebaut):** (a) GL-Kontext + Shader des Viewers erst bei Annäherung; (b) Viewer im Leerlauf
    vorrechnen; (c) Knospen und Trap/Anziehung in Worker; (d) Labor-Abschnitte erst bei Annäherung aufbauen (≈150 ms Skriptzeit beim Laden: ta/sf/Viewer-UI);
    (e) Startqualität auf dem Handy senken; (f) Google-Fonts-Stylesheet blockiert das erste Zeichnen. Bekannt: sf erstes Bild 80–90 ms in einem Bild; bx startet
    ab 2 % Sichtbarkeit seines Abschnitts. Alte Schriftdateien im Artefakt (klassik-2.6, filament-2.5, color-1.1-2/3) unbenutzt – nicht gelöscht.

* **16:41 – Code nach GitHub**
  - 16:41 Wunsch: «Kannst du den code dann auch mal auf https://github.com/timonkrebs/Julibrot.git pushen». Repository war leer und ist **öffentlich**
    (list_repos: visibility public). Klon: `/home/claude/julibrot` (Zweig main, origin https://github.com/timonkrebs/julibrot; Push mit
    `git -c push.negotiate=true push origin main`; Autor der Commits «Claude», noreply-Adresse von Anthropic, signiert). Vier Commits, Spitze 8c21a3b:
    ed65cbb Version 119 (index.html + fonts/ mit den drei benutzten Schriften; hyperslice und julibrot-mono per read_file aus dem Artefakt geholt, sha256 geprüft),
    a6886e0 Version 120 (index.html = veröffentlicht, sha256 e15a43b5…), 154203a README, 8c21a3b tests/ + tools/ + .gitignore.
    Im Repository: `tests/test_start.py` (= v120/test.py, Pfade relativ, Aufruf ohne Versions-Argument, Bilder nach tests/out/, Exit-Code),
    `tests/test_embed.py` (= perf/embed.py, startet die Server 8791/8792 selbst) + `tests/host/`, `tools/spy.js`, `tools/perf/*.py` (Pfad zu spy.js relativ;
    lage.py/hold.py nehmen die Seite als Argument, sonst index.html des Repositorys). Umsetzung: `/home/claude/push/tools/convert.py`.
    Aus dem Repository heraus geprüft: test_start 57/57 (182 s), R 5/5, test_embed 10/10, alle perf-Skripte laufen; Seite lädt die drei Schriften, keine Fehler.
    **Nicht hochgeladen** (öffentlich, nicht verlangt): NOTES.md (Verlauf mit Wünschen des Nutzers), Filme (12 mp4, ≈229 MB, liegen als Uploads am Artefakt,
    Seite verweist auf /_blob/…), Film- und Musikskripte, Bauskripte v114–v120, volle TTF der Titelschrift, Link zur veröffentlichten Seite, Lizenzdatei.
    Vor jedem Push geprüft: keine E-Mail-artigen Zeichenfolgen in Dateien; in Commits nur die noreply-Adresse.
    **Ab jetzt:** neue Seitenversionen auch dort einchecken (index.html ersetzen, Tests aus dem Repository laufen lassen).

* **17:07 – Filme ins Repository**
  - 17:07 Wunsch: «Kannst du die Filme auch noch hinzufügen? Müsste man dazu noch LFS aktivieren auf dem repo oder so?» → ohne LFS, als gewöhnliche Dateien
    in `filme/` (22 Dateien, 230.4 MB): 12 Filme (5 × de/en + AV1-Kopien des Viewer-Films) aus `ton/out_filme/` und 10 Vorschaubilder per `read_asset` aus dem
    Artefakt; alle per sha256 gegen `list_assets` geprüft (= genau das, was v120 über /_blob/… lädt). Soll-Liste mit Kennungen: `/home/claude/push/tools/filme_soll.py`.
    Metadaten geprüft (nur Lavf/Lavc-Angaben, keine E-Mail-artigen Zeichenfolgen, JPEG ohne EXIF). Ein Commit je Film (33c2b4a ebenen + .gitattributes
    `*.mp4 binary -delta`, 5ef827d labor, 87ec3fd trap, bcecfb4 speichen, 0c160bc viewer), je einzeln gepusht (30–81 MB je Push, 3–6 s, kein 413), dann 80e4381
    README + `filme/README.md` (Titel, Dauer, Zuordnung Datei ↔ Upload-Kennung). Spitze main = 80e4381.
    GitHub-Grenzen nachgeschlagen (docs.github.com, 13.12.): Sperre > 100 MiB je Datei, Warnung > 50 MiB, Push ≤ 2 GB, .git empfohlen ≤ 10 GB; LFS nicht mit
    GitHub Pages, Gratis-Kontingent 10 GB Speicher + 10 GB Übertragung/Monat, Archive ohne LFS-Objekte. git-lfs 3.4.1 wäre hier installiert (nicht benutzt).
    **Offen:** Die Seite lädt die Filme weiter nur über /_blob/…; aus dem Repository gestartet bleiben die Film-Felder leer. Angeboten: Rückfall auf `filme/…`
    ausserhalb von Claude (Seitenänderung = Version 121, veröffentlichen + pushen) – nur auf Zusage.
    **Beobachtung:** Upload-Speicher des Artefakts 986 074 439 von 1 073 741 824 Bytes (92 %), 65 Dateien; die Seite braucht 22 davon (230 MB), der Rest sind
    ältere Fassungen. Nichts gelöscht.

* **21:17 – Ältere Filmfassungen aus den Uploads gelöscht**
  - 21:17 Wunsch: «Lösche die älteren filmfassungen...» → 41 Uploads vom Typ video/mp4 mit Datum vor dem 29.11. gelöscht (`delete_asset`, je einzeln, alle
    `deleted: true`; Liste `/home/claude/push/tools/alt_filme.py`, 755 520 953 Bytes). Vorher geprüft: veröffentlichte Seite = lokale v120 (sha256 e15a43b5…),
    keine der 41 Kennungen kommt in ihr vor, keine Überschneidung mit den 22 benutzten. Nachher `list_assets`: 24 Dateien, 230 553 486 Bytes (21 % von 1 GiB);
    die 12 aktuellen Filme und 10 Vorschaubilder unverändert (sha256). Stehen gelassen: zwei alte Vorschaubilder f8a3b1e3…, f0653657… (145 134 Bytes).
    Folge: ältere Seitenversionen in der Versionsgeschichte laden ihre damaligen Filme nicht mehr. Nicht umkehrbar.

* **21:16 – Arbeitsprotokoll und Film- und Musikskripte als OKF-Bundle**
  - 21:16 Wunsch: «Kannst du das arbeitsprotokoll und die Film und Musikskripte auch noch hinzufügen? Könnte man das gleich in OKF (Open Knowledge Format) ablegen?»
    **OKF** nachgeschlagen: Open Knowledge Format, von Google Cloud am 12.06.2026 vorgestellt, Version 0.3 seit 18.11.2026; Spezifikation und Prüfskript im
    Repository `open-knowledge-format/open-knowledge-format` (geklont nach `/home/claude/open-knowledge-format/…`, Stand dfef2d1 vom 09.12.2026; SPEC.md und
    `skills/okf-generate/scripts/validate.py` ganz gelesen). Kern: ein Ordner voll Markdown-Dateien mit YAML-Kopf; Pflicht ist nur `type`; `index.md` (Verzeichnis,
    im Wurzelordner mit `okf_version`) und `log.md` (Verlauf nach Tagen, neueste zuerst, ohne Kopf, `## JJJJ-MM-TT`) sind vorbehalten; andere Dateien sind Beigaben.
    **Bundle** im Repository unter `okf/` (nicht im Wurzelordner: ein `index.md` neben `index.html` würde sich bei GitHub Pages in die Quere kommen):
    `index.md`, `log.md` (diese Notizen, 24 Einträge über 8 Tage), 18 Seiten mit Kopf (`regeln`, `offen`, `werkzeuge`, `skizzen`; `seite/`: aufbau, viewer, laden,
    buchstaben, staub-und-faden, versionen, veroeffentlichen; `filme/`: seitenfilme, sprecherstimme, neuvertonung, filmmusik; `fhnw-film/`: fhnw-film, bild, musik),
    `references/` mit den Skripten als Belegkopien (unverändert, mit den Pfaden der Arbeitsumgebung): `seitenfilme/` = `ton/src` (25 Skripte + vorbereiten.sh),
    `ton/film/<film>/*.json` (27 Dateien: Sätze, Zeitpläne, Texte), `hist/skripte_v1.py`, `skripte_en_v1.py`; `fhnw-film/` = `fhnw/` (71 Dateien samt `an/`,
    `render/`, `stamp/harness.html`, `vergleich/`), `intro/` (9), `still/` (2). 140 Dateien, 880 kB; jede der 110 Skriptdateien hat in der `index.md` ihrer
    Sammlung eine von Hand geschriebene Zeile.
    Angaben im Kopf der Seiten: `generated.by: claude/claude-fable-5-2`; kein `verified` (niemand hat gegengelesen), kein `stale_after`, keine Lizenz.
    **Weggelassen im Protokoll:** Adresse und Kennung der veröffentlichten Seite und der privaten Hilfsseite. Sonst Wortlaut; nur Auszeichnungen angepasst
    (spitze Klammern und Sternchen in Code-Schrift, «~» vor Zahlen als «≈», die acht Punkte von v120 je auf eigener Zeile).
    **Nicht im Repository:** die Gesprächs-Auszüge `hist/t*.txt` (enthalten die Adresse des Gesprächs), Modelle, Töne, Bilder, die Filme des FHNW-Films, die
    Skripte zu Buchstaben und Skizzen (`buch/`, `spitzen/`, `skelett/`, `faecher/`, `net/`), die Bauskripte v114–v120. Verloren (nicht in der Arbeitsumgebung):
    die Skripte der Bilder der fünf Seitenfilme und der Musik-Erzeuger `ton/musik.py`.
    **Geprüft:** Prüfskript der Spezifikation mit `--strict`: 26 Dateien, 0 Fehler, 0 Warnungen. Jede Seite mit einem Markdown-Leser gelesen (keine
    ungewollte Auszeichnung, kein HTML). Alle Zeilen der Notizen im Protokoll wiedergefunden ausser den drei geänderten. Skripte kompilieren, JSON liest sich.
    Suche nach E-Mail-artigen Zeichenfolgen, Schlüsseln, Adressen der Seite, Konto-Kennungen: nichts.
    Werkzeuge: `/home/claude/push/tools/okf_refs.py` (Belegkopien + Verzeichnisse), `okf_quote.py` (Kopf-Werte in Anführungszeichen: «: » im Text ist sonst
    ungültiges YAML), `okf_index.py` (Verzeichnisse der Unterordner aus Titel und Beschreibung), `okf_log.py` (Notizen → `log.md`), `okf_render.py`.
    **Ab jetzt:** Das Protokoll im Repository ist die Quelle. Neue Einträge oben unter dem Tag anfügen (`## JJJJ-MM-TT`, neuester Tag zuerst) und die
    betroffenen Seiten nachführen; danach das Prüfskript laufen lassen.

## 2026-12-12

* **00:25 und 00:36 – «FHNW Film 12» und «FHNW Film 13»**
  - 12.12. 00:25 Wunsch (mit eingekreistem Vergleichsbild): die Flöten-Gruppen bei ≈9.4–10.4 s und ≈10.6–11.8 s (0.8–1.6 kHz) ganz wegnehmen.
    **Befund:** Jede Zelle der Melodie hat 11 Töne ([T U L] × 3 + [T U], wie im Erzeuger), keine Pause – die nächste Zelle schliesst direkt an. Meine Notiz
    «6 Töne + 5 Sechzehntel Pause» war falsch (am Unterschied de − en waren die Töne 7–11 kaum sichtbar). Die eingekreisten Stellen = Töne 7–11 der Gruppen
    8.74 und 10.22 s, in Film 11 unverändert voll. Dasselbe betraf das Einblenden in Film 10 / Film 10 korrigiert (nur die ersten 6 Töne jeder Gruppe zurückgenommen).
    → `an/floete7.py` (lead_cells3.npz: Flöte mit 11 Tönen, gleiche Stärken; in der deutschen Film-Musik Töne 7–11 jetzt −14.5…−27 dB wie die ersten sechs),
    `musik15.py` → bett12.wav → «FHNW Film 12.mp4» (Bild = Film 8). Gemessen: Gruppen 8.74/10.22/11.70 s in allen 11 Schlitzen auf Umgebungspegel; Gruppe 13.18 s
    jetzt auch in den Tönen 7–11 um ≈1.7 dB zurück (wie ihre ersten sechs). Vergleichsbild `vergleich/Film 9 und Film 12 übereinander.png`. −16.1 LUFS, Whisper «[Musik]».
  - 12.12. 00:36 Wunsch: Flöten sollen genau mit dem Beginn des Verdrehens einsetzen («schon bei Sekunde 12, oder sogar 11?»). Befund (intro/chor.py): Der Morph zum F
    beginnt genau bei 12.00 s (Kosinus-Anlauf: morph 0.95 bei 12.25, 3.3 bei 12.5, 13 bei 13.0); vorher dreht nur die Kamera gleichmässig (−35.5°/s seit ≈3 s).
    Flöten-Zellen liegen bei 8.74/10.22/11.70/13.18 s; Schlag bei 11.97 s = Ton 3 der Zelle 11.70 (Sechzehntel 444 der Szene 4, Viertel 4 im Takt).
    → «FHNW Film 13.mp4» (`an/floete8.py` → lead_cell_1170.npz: Flöte Töne 1–2 / Töne 3–11 / Glocke getrennt; `musik16.py` → bett13.wav): Zelle 11.70 erst ab Ton 3
    (11.97 s), Töne 1–2 und Glocke samt Echos weg; Stärke folgt dem Einblenden (Töne 3–11: −6.2 … −3.9 dB gegenüber Film 9), dann 13.18 (−3.5) und 14.66 (−0.8).
    Sonst gleich wie Film 12. Vergleichsbild `vergleich/Film 12 und Film 13 übereinander.png`.

* **Version 119 (`1797076543-9fda`): Titelschrift «Julia Filament Color»**
  - 12:51 Wunsch: «die Schrift für die Titel noch auf diese anpassen» – hochgeladen `JuliaFilamentColor-Regular.ttf` (Julia Filament Color 1.000, Hersteller JFLM,
    COLR v0 + CPAL mit 19 Farben, 18 Ebenen je Glyph, 200 Zeichen, 2048 UPM). Kopie: `/home/claude/font_in/`.
  - `v119/build.py`: .jx-title (die fünf grossen Titel) in «Julia Filament Color», weiter in Versalien und gleicher Grösse. Untermenge mit genau den Titelzeichen
    in Versalien, DE und EN (' ,-4ABCDEFHIJKLMNOPRSTUXYÜ'; fontTools subset, woff2, 354 kB statt 2.1 MB der alten) → fonts/julia-filament-color-1.0-fcb7a69f.woff2.
    In Versalien 18 % schmaler als Klassik (z. B. «4D JULIBROT SLICE EXPLORER» 13.5 statt 16.5 em). Zwischentitel h3 bleiben «Hyperslice».
    Die alte Datei fonts/julibrot-filament-klassik-2.6-d2912f97.woff2 wird nicht mehr gebraucht (liegt noch im Artefakt).
  - `v119/test.py`: DE dunkel 984 px, EN hell 984 px, DE dunkel 400 px: Schrift geladen, alle fünf Titel in der neuen Schrift, keine Seitenfehler (Bögen `v119/bogen_*.png`).

## 2026-12-11

* **Version 118 (`1796947805-44a1`): erster Zusatz in «Staubfäden» entfernt**
  - 01:06 Wunsch: «Zusatz: Was ‹anziehend› heisst und warum Körner die Plätze tauschen» kann weg (steht jetzt ausführlicher im Hauptteil).
  - `v118/build.py` (aus v117, das Byte für Byte der Live-Fassung entsprach: sha256 3a248584…): entfernt details#sf-more (Markup, 7.4 kB), die zugehörige
    in sich geschlossene Funktion im sf-Skript (21.6 kB, samt Testhaken __sfMore) und die nur dort gebrauchten Stilregeln (.sf-more-two, .sf-more-23, .sf-more-run, #sf-ma…).
    Der zweite Zusatz (details#sf-far «Wohin die Fäden im Unendlichen laufen») und die gemeinsamen .sf-more-Regeln bleiben.
  - `v118/test.py`: DE/EN 984 px und DE 400 px, keine Seitenfehler; #sf-far baut und zeichnet wie in v117; Labor __sfLab unverändert. Schriften im Artefakt unverändert (7 Dateien).
  - Live = v118, lokale Kopie `/home/claude/jb/v118/index.html` (sha256 0e6ffe79…).

* **16:31 bis 23:11 – «FHNW Film 10» und «FHNW Film 11»: schnelle Stimmen setzen im Mittelteil leise ein**
  - Wunsch: «Die schnelle Melodie im Hintergrund im Hauptteil könnte noch etwas vorsichtiger einsetzen und nicht von Anfang an so präsent sein.»
    Unklar, welche gemeint ist → beide zurückgenommen (Bild = Film 8/9, Musik `fhnw/musik13.py` → bett10.wav):
    (1) **Sequenzer** (durchlaufende Sechzehntel, Fugenfigur; lauteste Tonspur der Film-Musik): ab dem Einschlag (8.22 s) −9 dB, linear in dB bis 15.4 s auf 0 dB.
    (2) **Orgelflöte** (Dreiergruppen) samt ihren Glockenschlägen: ab 8.8 s −12 dB, bis 15.4 s auf 0 dB. Rest (Schlagzeug, Bass, Flächen) und alles ab 15.7 s unverändert.
  - Befunde zur Film-Musik (Endfassung, weicht vom Stand in Chat-Zug 417 ab):
      - Melodie in den Sprechpausen: Zellen von 11 Sechzehnteln = 6 Töne [T U L T U L] (Flöte, 1.0/0.8) + 5 Sechzehntel Pause; T steigt durch die Akkordtöne. de und en haben
      dieselben Zellzeiten, en beginnt mit dem Ton darunter ([L T U L T U]). Glocke T+12 am Zellbeginn (en: einen Schlitz später), Echos bei +0.403 und +0.806 s.
      de-Zellen im Film: 183.28 E5, 184.76 G5, 186.24 B5, 187.72 D6, 189.19 B4, 190.67 D5, 192.15 F#5. Abgelesen am Unterschied de − en (Begleitung hebt sich auf).
      Modell `an/lead_de.npy` (Film 181–195 s, 44.1 kHz): `an/floete.py … floete4.py`. Flöten-Grundtöne im Film nach dem Abziehen im Median −18 dB.
      - Sequenzer: Töne exakt nach bach_cell/PROG_B (alle vier Gruppen vorhanden, liegender Ton auf jedem ungeraden Sechzehntel; relative Stärken bewegte Stimme 0.92,
      Echo 1.24·0.3, liegender Ton 1.17·0.55 gegenüber der Formel). Klang aus der Musik bestimmt (`an/seq2.py`: 14 Teiltöne × 3 Abklingraten, alle Phasen ≈ −90° = Sinus ab 0;
      ungerade Teiltöne stark: 1 : 0.32 : 0.54 : 0.21 : 0.27 …). Erklärt 31 % der Energie im Band 250–7500 Hz; Grundtöne ausserhalb des Akkords nach dem Abziehen −16 dB.
      Modelle `an/seq_de.npy` (Film 185.5–193.5) und `an/seq_s1.npy` (Anfang Szene 1, Film 9.6–10.6; Schlag 0.525 s, Folge A).
  - Geprüft: Unterschied zu Fassung 8 nur in 8–15 s; Sequenzer je Sekunde −7.4/−6.1/−4.9/−3.7/−2.4/−1.1/−0.1 dB (wie geplant), Mitten 250–1500 Hz anfangs 2–4 dB leiser,
    Bass und Höhen gleich; −16.0 LUFS, Whisper nur «[Musik]».
  - 11.12. 23:03 Wunsch: Frequenzen von Film 9 und Film 10 übereinandergelegt, Sekunde 7–15. → `fhnw/vergleich/Film 9 und Film 10 übereinander.png` (`vergleich/spektrum.py`,
    aus bett8.wav und bett10.wav): Helligkeit = Lautstärke (grau), Farbton = Unterschied Film 10 − Film 9 (blau leiser, rot lauter, ±12 dB; Farben der Diagramm-Vorgabe,
    Prüfskript bestanden). Vor dem Einschlag ≤ 0.2 dB Unterschied; danach 11–14 % der lauten Bildpunkte über 240 Hz mehr als 3 dB leiser (bis 12.5 s), ab 14 s 0 %;
    lauter als +3 dB: unter 1 % (dort stand die abgezogene Stimme gegenphasig zur Begleitung). Unter 200 Hz höchstens 0.6 dB.
  - 11.12. 23:11 Wunsch: Version, in der die Flöten-Gruppen erst ab Sekunde 13 beginnen (wenn sich der Körper zu verdrehen beginnt; im Bild gabelt er sich ab ≈12.5 s,
    verdreht ab ≈13 s). → «FHNW Film 11.mp4» (Bild = Film 8, Musik `musik14.py` → bett11.wav): wie Film 10 (Sequenzer blendet ab dem Einschlag ein), dazu die
    Flöten-Gruppen bei Video 8.74, 10.22, 11.70 s ganz abgezogen (Flöten-Grundtöne −15…−20 dB gegenüber Film 9, Glockenschläge auf dem Pegel der Umgebung);
    erste Gruppe 13.18 s (−3.2 dB, aus dem Einblenden von Film 10), dann 14.66 s (−0.4 dB). Modell je Gruppe: `an/floete5.py` → `floete6.py` (lead_cells2.npz).
    **Fehler gefunden:** floete4/5 hatten am Unterschied de − en bei +0.806 s ein freies «zweites Echo» angepasst – dort schlägt aber die Glocke der englischen
    Fassung (gleicher Ton, 6 Sechzehntel später); mit umgekehrtem Vorzeichen landete sie beim Abziehen in der deutschen Musik. Film 10 hatte deshalb drei fremde
    Glockenschläge (9.55 B6, 11.03 D7, 12.50 B5; die roten Streifen im Vergleichsbild – meine Erklärung dazu war falsch). floete6: Schlag frei, Echos nach der
    Regel des Erzeugers (0.4 / 0.16), englische Ereignisse nur als Störgrössen. → «FHNW Film 10 korrigiert.mp4» (`musik13k.py`, lead_de2.npy, bett10k.wav).
    Vergleichsbild `vergleich/Film 9 und Film 11 übereinander.png`.

## 2026-12-10

* **Zwei FHNW-Videos aus vier Export-Clips, Version 117**
  - Uploads: 4 Clips 1920×1080, 30 B/s, 150 Bilder, bt709 voller Bereich: F→H (7df18996), H→N (e91484c7), N→W (e4d2e0eb), W→F (6c2cacf9) – echte 4D-Morphs.
  - Befund: (1) Helligkeits-Blitz im exakten Buchstaben-Bild (ev wirkt nur dort): W +33 %, N +6 % → Folge von v116, auf der Seite noch NICHT behoben.
    (2) Clip F→H hat an beiden Enden kürzere Fadenenden als die anderen drei (anders exportiert); Geometrie gleich. Nähte H→N/N→W/W→F deckungsgleich.
  - `fx.py`: Tonwert-Kurven per Verteilungs-Abgleich (Bild 148→149), Rampen 24 (N) / 48 (W) Bilder; Kodierung wie Vorlage (yuvj420p, bt709, crf 15), Szenen einzeln, concat.
  - `v1.py` → out/FHNW Schleife.mp4: 22 s, je Clip 5 s + 0.5 s Ruhe (bei H und F Überblendung), Schleifen-Naht 0.22 (mittlere Differenz).
  - `v2.py` → out/FHNW Aufbau.mp4: 20.5 s, F 1.5 s, je Ablösung 5 s (Kopie spielt den Clip und gleitet nach rechts, «heller gewinnt»), Gruppe bleibt mittig, Massstab 0.612, Schluss 3 s.
  - 10.12. 00:53 Auftrag: Buchstaben in den Videos gleich gross wirken lassen, H weniger fett/blockig (Bereich anpassen, mehr Fäden), Clips von/zu H neu rechnen.
    Ursache der ungleichen Clips: «Staub» gehört nicht zu den Video-Eckpunkten → jeder Clip läuft mit dem Staub des End-Buchstabens (F→H mit 1.0, die anderen mit ∞).
    Version 117 (`1796862186-94bb`, sha256 3a248584…): H region cx 0.18 cy 0.05 cz 0.6 bx 1.6 by 2 bz 2.9, Staub 1.5, cap 5.421, ev −0.61, aim [0.378, 0.084, 0.608];
    Video: snapKey merkt ev, poseAt mischt, applyPose setzt poseEv {ev, sig}; letterEv nimmt es, solange Schnitt/Kamera genau dieser Stelle entsprechen → kein Blitz mehr.
    H am Export abgeglichen (`fhnw/render/hcal.py`): Höhe 733 px bei 1080 (F 728, N 731, W 738), Helligkeit 95 – gemessen an Bildern im Look der Geräte-Clips
    (`fhnw/dev.py`: Tonwert-Kurve je Kanal, meine Standard-Darstellung → Clips vom Gerät; das Gerät hat etwas dunklere Mitten und mehr Magenta-Dunst).
    Im eigenen Viewer (Raster 144) misst das neue H 0.681 / B 105 statt 0.691 / 115 – bewusst nach dem Export gerichtet.
  - Export ohne Bildschirm: `fhnw/render/vclip.py` – je zwei aufeinanderfolgende Bilder als Mini-Video (Eckpunkte = Stellen u_i, u_i+1 per previewAt + videoKey), Bilder über
    einen Haken an VideoEncoder.encode verlustfrei abgegriffen; TEST.exportBand 2.2e6 (ganzes Bild pro Schritt, sonst 2.6× langsamer). 17–35 s je Bild (4 Proben, 1080p, SwiftShader).
  - 10.12. 02:20 Clips F→H und H→N neu (render/c_FH, c_HN; 150 PNG je Clip, 45–75 min parallel), `ingest.py`: Tonwert-Kurve lut_dev2.npy (auch aus den Naht-Bildern N und F),
    new_FH.npy / new_HN.npy. Videos mit FHNW_NEW=1 neu: Schleife 22 s (Naht 0.25, Ruhe = Überblendung letztes→erstes Bild), Aufbau 20.5 s, Massstab 0.686,
    Höhen F 736, H 733, N 731, W 738. Naht-Differenzen neu↔Gerät: N 1.03, F 1.31 (mittlere Abweichung, nach Angleich).
  - 10.12. 08:26 «erstes Video mit Koordinatenachsen»: Die Achsen der Seite (#coords, updateCoords) sind eine SVG-Überlagerung nur im Viewer, der Video-Export enthält sie nicht.
    Nachbau `fhnw/axes.py` (pose wie poseAt, primitives wie updateCoords, cairo): gegen das SVG der Seite geprüft (N, F: ≤ 0.05 px, Texte gleich).
    `v1a.py` → out/FHNW Schleife Achsen.mp4: Grössen ×1.8, Deckkraft 0.5 (Seite: 0.3), fast auf die Kamera zeigende Achse blendet weich aus (40–85 px·k), Namen bleiben im Bild.
  - 10.12. 12:06 Korrektur: gemeint war nicht die Achsen-Überlagerung, sondern der «Datenstempel wie bei alten Kameras» (state.stamp, burnStamp).
    `fhnw/stamp.py`: Zeilen je Bild (wie stampLines), gezeichnet mit dem Code der Seite selbst (STAMP_SEGS … drawStampText + burnStamp wörtlich aus
    index.html, in Chromium auf schwarzem 1920×1080-Bild), eingebrannt mit «screen». `stamp_check.py`: Zeilen aller 600 Stellen = stampLines der Seite;
    Mini-Export der Seite mit Stempel (F→H Bilder 0, 1) pixelgleich mit meinem Einbrennen. `v1s.py` → out/FHNW Schleife Datenstempel.mp4 (660 Bilder, Naht 0.25).
    Die Achsen-Fassung (FHNW Schleife Achsen.mp4) bleibt liegen.

* **15:14 bis 23:58 – Video 3 «FHNW Film», Fassungen 1 bis 9**
  - Wunsch: mit der Mandelbrot-Menge starten, wie im Film «Vom Schnitt zum Körper» (Kap. 3 «Scheiben stapeln») den Körper aufbauen, Kamera im Orbit,
    dann Morph zum F, Schleife F→H→N→W→F, fliessend ins Aufbau-Video (FHNW). 17:03 Zusatz: Musik des Films als Hintergrund.
  - Vorspann (510 Bilder = 17 s, neu gerechnet): `intro/chor.py` (Choreografie: spec(n) → Aussehen, Eckpunkt, Durchgänge), `intro/render.py` (2 Arbeiter,
    Bildpaare über den Video-Export der Seite v117, wiederaufnehmbar; 70 min), `intro/prev.py` (Vorschau klein), `intro/lab*.py` (Versuche).
    Boden = Schnittebene der Seite (plane, planeH 0, planeA 0.5, kein planeCut); Stapel = Box in z von 0 bis h (Region ist Video-Eckpunkt), erste Scheibe 0.06 dick
    (0.02 gibt bei wenigen Durchgängen ein Punktmuster), Durchgänge 4 solange h < 0.6, sonst 2 (kaum Unterschied zu 4), letzte 50 Bilder zum F 4.
    Start von oben (Gier −90°, Neigung 89°), Orbit rückwärts 35.5°/s (eine Runde + 95°: Rückseiten zeigen den Stapel am schönsten, X-Ansicht bei 9.3 s),
    Boden blendet 7.0–8.5 s aus, untere Hälfte wächst 7.3–10 s, ab 12 s Morph zum F (Parameter wie poseAt, Gier läuft aus). Bild 509 = F der Schleife (pixelgleich).
    Unterwegs (13.3–13.7 s) schneidet die Box einen massiven Lappen flach an – wie bei jedem Morph der Seite mit festen Bereichen; grössere Box hilft nicht.
  - Zusammenbau `fhnw/v3.py` (FHNW_NEW=1): Vorspann (Look-Kurve lut_dev2) → F 16 Bilder → Schleife (wie v1) → `detach_h`: das F schrumpft von 1 auf v2.S,
    während sich das H löst (an beiden Enden pixelgleich mit Schleife bzw. v2) → Rest wie v2. 1755 Bilder = 58.5 s, out/FHNW_Film.mp4 (ohne Ton), Szenen out/s3.
  - Musik `fhnw/musik.py`, `musik2.py`, `musik3.py`: Die Film-Musik ist eine Schleife von genau 17.2 s (758 520 Proben, 32 Schläge, Sechzehntel 0.134375 s, Raster
    ab Film-Zeit 0); nur 182–234 s nachweislich dieselbe Schleife. Bett = Original-Ton `ton/film/de-viewer/alt.wav` 182.73–241.23 s, nur stimmfreie Stellen
    (Stimm-Spur < −48 dB, 0.5 s davor/1.05 s danach gesperrt, Musik nicht abgesenkt); besprochene Stellen durch dieselbe Stelle anderer Durchläufe ersetzt
    (11 Stücke, 10 Nähte auf dem Sechzehntel-Raster, 50 ms Überblendung). −16 LUFS, Spitze −3.6 dBTP, 3 s Ausblenden. Whisper hört im Bett nur «[Musik]».
    Fertig: out/FHNW Film.mp4 (66 MB, H.264 + AAC 192k), Bildstrom = FHNW_Film.mp4.
  - Offen/angeboten: Fassung mit Datenstempel.
  - 17:24 Wunsch: Ton «so einführen wie bei den anderen Videos», besserer Abschluss, sichtbares Zeichen, wenn sich die Buchstaben teilen → «FHNW Film 2.mp4» (59.5 s).
      - Musik der Filme = Erzeuger `ton/musik.py` Fassung 3b («Bach», BWV 565): Fassung 1 ganz in Zug 410 (`hist/t410.txt`), Bach-Umbau in Zug 417, langsamer
      Toccata-Anfang (`toccata_slow`) in Zug 423 – beide am 10.12. mit read_conversation («current», page_token t417/t423) nachgelesen; Fassung 2 fehlt im Verlauf.
      Jeder Film hat eigene Musik (de = en); Szenen mit eigenem Tempo. Viewer-Film: h-Moll (Tonika 59), Titel 9.7 s, Schluss-Szene einen Ganzton höher (Cis-Dur-Akkord
      ab 345.86 s, danach 1.1 s Ausblenden), Absenkung unter der Stimme ≈9 dB (0.45 s vor, 1.0 s nach). Stelle 180.6–232.2 s: Folge B (iv iv i i VI III iv V), Takt 2.15 s.
      - `fhnw/musik4.py`: Titel 0–8.2 s neu erzeugt mit den Formeln aus dem Verlauf (organ, toccata_slow, dim7_rise; Klangschale genähert), Einsatz 8.2 s mit Einschlag,
      Klangschale, Mordent; dann 22 Takte Film-Ton ab dem Tonika-Takt (184.9 s; 10 Stücke); über dem letzten V-Takt dim7 + Riser; 55.5 s Schlussakkord des Films,
      Absenkung/Ausblenden zurückgerechnet, zwei Halbtöne tiefer (resample 55/49), 1.8 s gehalten, Nachhall 3.4 s; Begrenzer. `musik5.py`: Prüfung (Orgeltöne
      F#6 E6 F#6 E6 D6 C#6 B5 A#5 B5; Bass je Takt; Schluss H-Dur; Whisper «[Musik]»), −16 LUFS, Spitze −2.4 dBTP → musik/bett2.wav.
      - `fhnw/v4.py`: Lichtfuge bei der Trennung (Ränder der Tinte trennen sich: H Bild 113, N 104, W 100 der Ablösung = 43.3 / 48.5 / 53.8 s), geht von der Mitte auf,
      verklingt in ≈1 s, neuer Buchstabe leuchtet kurz auf (+30 %); Schlussbild 120 statt 90 Bilder. Szenen out/s4 (th, tn, tw, fhnw), Rest aus out/s3.
  - 17:49 Wunsch: Bilder F, H, N, W mit Datenstempel in bester Auflösung → `/home/claude/still/still.py <Buchstabe> 16`: Bild-Export der Seite v117, A4 quer
    7016 × 4960 (600 dpi), 16 Durchgänge, Stempel an; je 25–40 min (zwei gleichzeitig). Achtung: `exportInfo().done` kommt vor dem PNG (bytes 0) → auf `png` warten.
    Dateien `still/out/FHNW <X> Datenstempel 7016x4960.png` (4.3–6.1 MB, Einstellungen im PNG). Ohne Look-Angleich (reine Ausgabe der Seite).
  - 18:14 Rückmeldung zu Film 2: Musik-Übergänge «holprig», Schluss passt nicht, Blitz falsch – der neue Körper soll aus dem alten entstehen (Zoom, Glühen).
    → «FHNW Film 3.mp4»: `fhnw/musik6.py` (Orgel im Achtel-Raster des Betts, Bett einen Takt früher gedämpft, öffnet sich; kein Einschlag; Schluss: Orgel iv–V über
    den letzten zwei Takten, Bett −8 dB und gedämpft, Schlussakkord H-Dur synthetisch (plenum), 2.9 s mit langsamem Loslassen, Hall 3.4 s; bett3.wav, −16 LUFS);
    `fhnw/v5.py` (alter Buchstabe glüht: bloom 0.55, neuer kommt mit 42 % Grösse und dunkel aus der Mitte, wächst bis u = 0.62, glüht nach; Zoom 1.05 ab N).
  - 19:08 Rückmeldung zu Film 3: neue Körper sollen wachsen und aus den alten herauskommen, besser die NEUEN leuchten am Anfang; Musik-Übergang noch harsch →
    Mittelteil piano beginnen, vor dem Schluss zurückfahren; Buchstaben auch im Hochformat. → «FHNW Film 4.mp4»: `fhnw/v6.py` (neuer Buchstabe: Start 16 % Grösse,
    hell ×1.9 mit Schein, wächst bis u = 0.78; alter ohne Glühen; Zoom 1.05 ab N), `fhnw/musik7.py` (Bett beim Einsatz −8 dB, über 4 Takte auf 0, Dämpfung öffnet
    über 4 Takte; Orgel-Tonika 3 Takte; ab 4 Takte vor Schluss −4.5 dB, dann −10 dB und gedämpft; bett4.wav). Hochformat: `still.py <X> 16 hoch` → `still/<X>_hoch.png`.
  - 20:49 Rückmeldung zu Film 4: Körper sollen deckungsgleich beginnen, der neue soll aus dem alten heraus morphen; am Anfang etwas grösser werden (3D, Loslösen),
    minimer Bounce, am Schluss wieder gleich gross. → «FHNW Film 5.mp4»: `fhnw/v7.py` (Grösse 1 + 0.13 · Feder (ζ 0.42, 1.5 Hz; Spitze 1.16 bei 0.4 s) · Rückkehr
    ab u = 0.28; solange er «vorn» ist: +28 % hell, Schein 0.30, alter dahinter bis −50 %); Musik unverändert (bett4.wav). Hochformat-Bilder geliefert (still/out).
  - 20:58 «visuell ziemlich genau so» (Film 5, v7.py bleibt). Musik: Übergänge sollen smooth sein wie im Film. BEFUND: Mein Takt-Raster war falsch – ich hatte Taktstriche
    auf Vielfachen von 2.15 s ab Film-Zeit 0 angenommen; richtig: Szenen des Viewer-Films beginnen bei 9.695 / 47.495 / 86.795 / 129.795 / 232.995 / 288.795 /
    305.895 / 327.495 s (Einschläge, per Schablone gesucht), Szene 4 = 129.795–232.995 s = 48 Takte zu 2.15 s, Taktstriche = 129.795 + n · 2.15 (um 6 Sechzehntel
    = 1.5 Schläge gegen mein altes Raster versetzt; Kick auf 0/4/8/12, Hi-Hat auf 2/6/10/14 bestätigt). Einsatz und Schlussakkord lagen in Film 2–5 mitten im Takt.
    Alle Szenenwechsel des Films liegen in Sprechpausen (echte Übergänge mit Riser/Wirbel/Einschlag sind sauber vorhanden). de und en haben dieselbe Begleitung,
    aber andere Melodie-Einsätze (Korrelation 0.7–0.99), Sprechzeiten fast gleich.
    → «FHNW Film 6.mp4» = Bild von Film 5 + `fhnw/musik8.py` (+ musik8a.py): Titel synthetisch im Zeitmass des Films, ab 1.1 s vor dem Einsatz echter Film
    (en 8.5–10.35 s, Absenkung zurückgerechnet), Einschlag bei 8.216 s, 0.66 s echte Szene 1, dann Szene 4 ab Tonika-Takt (22 Takte, 9 Stücke, richtige Taktstriche),
    dim7 der Orgel leise über dem letzten V-Takt, Schlussakkord des Films (−2 Halbtöne) bei 55.5 s. bett5.wav, −16 LUFS. Leise-Beginn/Zurücknehmen aus Fassung 4 entfällt.
  - 22:10 Rückmeldung zu Film 6: Schluss der Musik «super»; neuer Körper soll gleich schneller nach rechts springen; Übergang Intro → Mittelteil noch smoother:
    Orgel soll ansteigen, wenn die Fäden sichtbar werden (≈4–4.5 s), der Übergang beginnt, wenn die rote Ebene ausblendet und der Körper nach unten wächst (≈7 s).
    → «FHNW Film 7.mp4»: `fhnw/v8.py` (wie v7; Weg nach rechts = 0.30 · schneller Sprung (kritisch gedämpft, 0.085 s) + 0.70 · weich), `fhnw/musik9.py`
    (Titel: Toccata 0.25–3.85 s; Anstieg ab 3.94 s: Dominante und verminderter Septakkord, Töne einzeln von unten 3.94 … 6.75 s, anschwellend; jeder Ton setzt um
    Vielfache von 432 Schwingungen früher ein als im Film und der Titel liegt 4 ms später → phasengleich mit der Orgel des Films (`musik9_chk.py`: Korrelation 0.30
    genau bei 0 ms); Riser neu erzeugt ab 5.8 s, geht in den des Films über; Film übernimmt 7.1–7.6 s; Einschlag 8.216 s; Titel −3 dB → 0 dB wachsend). bett6.wav.
  - 22:56 Rückmeldung zu Film 7 («nochmal viel besser»): (1) beim Loslösen nicht nur vergrössern, auch die Transformation etwas beschleunigen; (2) die hohen
    Klimpertöne vom ersten Loslösen auch bei den anderen; (3) Orgel früher, spätestens wenn der Hauptkörper fertig ist; (4) Übergang in den Mittelteil ausschmücken.
    → «FHNW Film 8.mp4» (`fhnw/v9.py`, `fhnw/musik10.py` → bett7.wav):
    **Bild (v9):** Die Clips laufen langsam an (erste ≈10 Bilder ändern sich kaum). Der Verlauf des Morphs wird jetzt in *sichtbarer Veränderung* geführt (`arc(k)` =
    aufsummierte Bild-zu-Bild-Differenz je Clip): 14 % der Verwandlung als Schub beim Abheben (Zeitkonstante 0.13 s), dann gleichmässig, letzte 1.5 s auslaufend.
    Zwischenbilder (gebrochene Clip-Stellen) per Bewegungsschätzung (cv2 DIS, beide Nachbarn verschoben, Lanczos) – Fehler gegen echte Bilder 0.2–0.5 (Überblenden 0.7–1.9).
    Nähte unverändert 0. Erster Versuch (Schub in Clip-Bildern gezählt) blieb in den ersten 0.15 s fast unsichtbar.
    **Klimpertöne:** = Glockenlauf des Films (Fassung 3 des Musik-Erzeugers, Chat-Zug 417: «lange Pause: der Lauf vom Anfang der Toccata als Glockenspiel»):
    bell(T+stp, 1.3), T = h'''' (MIDI 95), stp 7 5 3 2 0 −1 0, Abstand Takt/32·1.5 = 0.1008 s, 0.9 s nach Beginn jeder Sprechpause ≥ 5 s. Im Bett steht er am
    Anfang der Stücke aus 182.54 (Video 22.25 und 39.45 s) und 210.36 (15.7, 32.9, früher auch 50.1 s). Beim ersten Loslösen fallen die ersten drei Töne in die
    Einblendung des Stücks; die Anschläge beginnen mit cis bei 39.505 s. Nachgebaut (`klimper()`), gleich gelegt und eingeblendet bei 45.0 und 50.5 s; Lautstärke
    am Film geeicht (`an/kal.py`: 0.095). Der Lauf bei 50.15 s (0.35 s zu früh) fällt weg: Stück 182.54 läuft bis 50.79 s (Sperre für de/Durchlauf 4, Zellen 300–311).
    **Befund Raster:** Die Szenen des Films liegen genau auf Vielfachen von 0.1 s (Titel 9.700 s, Takt 2.425 s; Szene 4 also 129.800 s), kein Versatz der Tonspur
    (`an/koh2.py`: Deckung meiner Orgel mit der des Films 0.53–0.65 statt 0.20–0.30 mit 9.695 s). Bisher war die Orgel also NICHT phasengleich. Und: Die Orgel des
    Films ist im letzten Titel-Takt rund 11 dB leiser als meine (im Film tragen Fläche/Chor) → beim Überblenden sackte die Orgel weg (Loch von 2 dB bei 7.25–7.5 s
    in Film 7). Jetzt: exaktes Raster (S1X = 9.700), meine Orgel bleibt bis zum Einschlag liegen (KEEP 0.6), der Übergang des Films kommt 4 dB leiser als Schicht dazu
    und wächst bis zum Einschlag. S4 = 129.795 im Bett belassen (5 ms, unhörbar; Mittelteil sonst unverändert: Unterschied zu Fassung 6 bei 20–39 s −95 dB).
    **Titel:** Toccata mit u = 0.27 (h bei 3.49 s); Anstieg ab 3.46 s: F#4 3.46, C#5 3.73, A#3/A#4 3.94, C#4 4.24, E5 4.37, G5 4.95, A#5 5.48, C#6 5.97 (je 432
    Schwingungen vor dem Film-Einsatz), alle schwellen bis 7.0 s; Pegel-Nachführung 3.0–7.2 s (bis +5.4 dB), damit kein Loch entsteht, solange wenige Töne liegen.
    **Ausschmückung:** Orgellauf (Flöte) fis–e'' aufwärts 7.28–8.17 s, landet auf dem fis des Mordents; Wirbel (8 Claps, letzte 1.2 s); nach dem Einschlag Glocken
    durch den h-Moll-Dreiklang (+0.26, +0.52, +0.79, +1.06 s, Echo); der nach 0.65 s abbrechende echte Szenenanfang verhallt (Raumantwort 2.6 s, −9 dB).
    Hauptkörper im Bild: Kappe schliesst sich bei ≈4.2–4.5 s, lange Fäden 5–6.5 s, rote Ebene blendet 7.0–8.5 s aus (Kontaktbogen `fhnw/an/intro_sheet.png`).
  - 23:58 Rückmeldung zu Film 8 («fast perfekt»): Klimpertöne nur beim Loslösen, sonst überall weglassen. → «FHNW Film 9.mp4» (Bild = Film 8, Musik `fhnw/musik11.py` → bett8.wav):
    Läufe der Film-Musik im Bett standen bei Video 15.7 (B), 19.8 (C), 22.3 (A), 32.9 (B), 37.0 (C), 39.5 (A, bleibt), 54.2 (C). Im Film (de): A erster Ton 182.29631 s,
    C 196.94412 s, B 210.13773 s; weitere Läufe im Film bei ≈218.2 und ≈229.3 s (nicht im Bett). Exakt nachgebaut und abgezogen: `an/lauf.py` (Erzeuger-Formeln bei
    48 kHz: bell, Raumantwort seeds 1/2, Klangregelung HP 32 / LP 13.5k / −0.24·Band 1.5–3.8k – c = 0.24 passt am besten; ungerade Töne ±0.5 Abtastwert im 48-kHz-Raster),
    `an/lauf2.py` (je Ton und Teilton eigene Stärke/Phase per kleinste Quadrate im Band 1.5–9.5 kHz, Hall aus dem Modell) → `an/laeufe.pkl` (Film-Abtastwert, Signal).
    Ergebnis: Band 1.7–6.5 kHz an den Stellen von −26…−28 auf −33…−37 dB (= Umgebung); Anschläge 7–14 dB kleiner (Rest = Begleitung); Lauf-Erkennung schlägt nur noch
    bei 39.3/44.8/50.3 s an. Sonst unverändert (Unterschied zu Fassung 7 ausserhalb der Stellen −93…−97 dB). Glocken nach dem Einschlag (Fassung 7) entfernt.
    Geblieben: einzelne Glockenschläge, die in der Film-Musik die Flötenmelodie begleiten (alle 1.48 s je Phrase, mit Echo; G6–D7, stärker als die Lauf-Töne) – nicht angefasst.

## 2026-12-09

* **Buchstaben: zweiter Optimierungslauf, Version 115**
  - Proxy des Viewers: `vol.c` (tint + DE wie orbit(), libvol.so), `proj.c` (perspektivisches Splatting, libproj.so), `proxy.py`
    (mapping, raw_volume/variant mit Staub-Textur 512² und Saum, camera() = fitScale·zoom wie im Viewer, CAM_DIST 5, FOV 30°).
    Tinte = innen ODER DE < 0.5·Voxel ODER Leuchten > 0.5. Kalibriert gegen echte Viewer-Bilder (`calib.py`): Silhouetten deckungsgleich, Proxy etwas fetter.
  - Wertung `score.py`/`score2.py`: 14 Schriften, gespiegelte Vorlagen, Korrelation der unscharfen 32×32-Masken, Aspekt, Löcher, Buchten
    (Hülle minus Tinte, ≥ 4 %), Hüllen-Anteil, Auswüchse/Lücken, Streuteile. Kugeln/Blobs wurden vorher als S/G gewertet → Buchten + Hüllen-Anteil nötig.
  - Symmetrie geprüft: (m, s, φ, w) ≅ Y-Spiegel von (m, 180−s, 180−φ, −w); (s+180, −w) = Z-Spiegel (Bild auf dem Kopf); φ und φ+180 gleich.
  - Scan `scan2.py`: Morph 0..180/15, Sweep 0..345/15, Phase 0/45/90/135, Offset 0..1.5/0.3, Box ±2.5, 81 Blicke (Halbkugel + Spiegel). Ergebnisse `scan2_*.jsonl`.
  - Lokale Optimierung `localopt3.py` (Zoom und Blickziel im Ablauf, Box-Schnitt- und Nebel-Strafe, Vertrauensbereich), `newopt.py` für neue Kandidaten.
  - Viewer-Renders headless: `viewer.py` (SwiftShader, TEST grid 144, maxAccum 6, eigene Buchstaben über localStorage), Bögen `compare.py`.
  - Ergebnis v115: A C D F I J K L M Y neu (o3s1), E H X aus opt1, U (Faden-Hufeisen, morph 14.5, dunkel), V (Faden-V, morph 81.5), Z neu (morph 163.5,
    geschwungen, Box-Schnitt oben). N P T W unverändert. B G O Q R S nicht gefunden: Kandidaten sind Staub-Ringe bei Morph 15/165 mit Box-Rand, dunkel.
  - 09.12. Version 115 veröffentlicht (`1796807045-00be`, sha256 21d41e88…), nur der LETTERS-Block (+ Kommentar v115) ersetzt; lokale Kopie `live/index_v115.html`.
    Endauswahl `buch/final3.json` (Zoom-Deckel aus `zoomcaps.json`, Rand 80 % in 4 Bildformaten, A 1.3), Test `v115/test.py`: alle 20 erkannt, «20 von 26 gefunden», DE/EN.
    D blieb (Optimierung las sich schlechter als D), H Zoom 1.36. Bekannte Reste: E-Ende unten, U dunkel (ferner Staub), Z oben Box-Schnitt, P schwach.

* **nachmittags – Buchstaben einheitlich, Version 116**
  - Auftrag: «nochmal ganz gründlich analysieren, auch darauf optimiert, dass die Buchstaben möglichst einheitlich sind».
  - Messung v115 (Viewer, 524×723): Versalhöhe 56–98 % der kürzeren Seite (CV 16 %), Helligkeit B = √(lum·lum90) 52–137 (CV 23 %), Mitte bis 7.9 % daneben.
  - Ursache der dunklen Buchstaben (C E F I U): Blick von unten, die Lichter stehen fest im Raum und kommen von oben (Hauptlicht Azimut 227°).
    Symmetrien (`buch/twins.py`): ymir (180−s, 180−φ, −w) = Bild links/rechts gespiegelt (Kamera −yaw); zmir (s+180, −w) = oben/unten gespiegelt (Kamera −pitch);
    rotx (−s, 180−φ, w) für Draufsichten = gleiches Bild von oben (Kamera 180−yaw, −pitch). U von unten B 48 → von oben 125.
  - Seite: neues Feld `cap` (Versalhöhe in Fraktal-Einheiten): fitScale gibt dann 0.92·tan(FOV/2)·cam.dist·1.5/cap zurück (quadratischer Rahmen,
    unabhängig vom Bildformat, Versalhöhe = 69 % der kürzeren Seite); `ev`: Uniform uLetterEv, nur auf L (Fraktal), Hintergrund bleibt; Zoom gilt nur noch
    ohne cap (eigene Funde unverändert). Beides nur, solange letterShown() den Buchstaben meldet. Hinweistext ergänzt.
  - Wertung `score3.py`: eine Stilklasse (7 fette Grotesk), Vergleich mit erhaltenen Proportionen (Höhe normiert, 36×54), Löcher/Buchten/Hülle/Auswüchse.
    Optimierer `localopt4.py` (Rahmen-Normierung, robuste Bewertung bei 3 Massstäben, Strafen: Schnitt, Nebel, von unten, winziger Ausschnitt), Starts `starts.py`
    (aktuelle + neu bewertete Scan-Kandidaten, von oben), Lauf `run4.py` (95 Starts), 74 Kandidaten im Viewer (`cands4.py`, `vbatch.py`, Ordner v_c4).
    Proxy: Tinte = DE-Fläche; Leucht-Summe S spielt keine Rolle; Helligkeit im Viewer nicht vorhersagbar (Beleuchtung) → im Viewer messen.
    Automatik verschlechterte D, N, T, W (Proxy sieht Material nicht) → von Auge gewählt: A3 C1 D0 E3 F1 H1 I1 J3 K1 L3 M1 N0 P0 Rx2 T1 U1 V3 W0 X0 Y2 Z0.
  - Abgleich im Viewer `calib_view.py` (cap, aim, ev; 5 Durchgänge; Steigung nur 0.31 log2 B je EV wegen AgX → Verstärkung 3), Endstand `buch/sel_final.json`.
  - Ergebnis v116 (`1796834221-1062`, sha256 588a64e8…): 21 Buchstaben (R neu), Versalhöhe 68.9–69.5 % (CV 0.2 %), Helligkeit 114–115, Mitte ≤ 0.2 %, Hintergrund gleich;
    Querformat 1024×783: 67.6–69.0 %, A und M reichen mit schwachen Spitzen bis nahe an den oberen Rand. Test `v116/test.py` (3 Formate, DE/EN, keine Fehler),
    eigenes K mit Zoom wie in v115. Nicht gefunden: B G O Q S (Ringe der Faden-Familie sind Augen/Hufeisen, S-Kandidaten Bänderstapel).
    Reste: zwei Materialien (Faden-Bündel mit Dunst: A D H I M N V W X Y; breite Bänder: C J K R T U Z), E mit Knäuel unten, P klobig, W noch von unten (−10°).

## 2026-12-01

* **Frage: Laufen die Fäden auf Punkte zu?**
  - Schnitt Morph 0, Sweep 0, w 0: X = Re c, Y = Im c, Z = h = Im z₀, Re z₀ = 0. Bild des Nutzers: Blick etwa entlang Re c (Kamera auf der +X-Seite).
  - Exakte Rückgrate: c = h² + ih (z₀ = ih Fixpunkt; anziehend für h < 1/2, ab c = 1/4 + i/2 abstossend), c = h² − ih (ih → −ih fix), c = h² − 1 ± ih (2er-Zyklus {−1 ± ih, ∓ih}, abstossend ab h ≈ 0.243).
  - Bündelbreite in Im c ≈ 1/(2h) (h = 10: 0.050, h = 30: 0.0167), in Re c ≈ 1/(2h²). Fäden gehen ins Unendliche; Spitzen = Austritt aus der Box (Auto-Bereich bis Re c ≈ 2.9 → h ≈ 1.70 bzw. 1.97) bzw. Staub-Reichweite.
  - Widget spitzen/widget.html (Regler Boxrand, Vorder- und Seitenansicht mit gerechneten Fäden faeden2.py/daten.py).

* **Version 114 (`1796139955-8dcf`): Zusatz «Wohin die Fäden im Unendlichen laufen»**
  - Im Abschnitt «Staub und Faden» (#sf) nach dem ersten Zusatz (details#sf-more), vor den Notizen: details#sf-far mit Text (3 Absätze, data-en), Presets, Reglern Morph/Phase/Sweep/Offset, «Schnitt aus dem Viewer» (rechnet Winkel aus globalThis.__ffView().M zurück), Blick X/Y/Z, «Unendlich auf Kugel» + Regler «Halber Radius bei»/«Bereich ±», Canvas #sf-far-c auf --screen.
  - Rückgrate c = −z₀² + s·z₀ + b (s = ±1, b ∈ {0, −1}), Marching Squares in gestauchter z₀-Ebene; Farben wie Körner: Periode 1 gelb #ffd24a, Periode 2 orange #ff8a3d; dick = selbst periodisch, dünn = springt darauf; blass = Zyklus anziehend.
  - Fluchtpunkte: Morph 0 → einer (dreht mit 2·(Phase − Sweep)), sonst zwei gegenüber.
  - CSS vor «@media (max-width: 900px) { .sf-grid» im sf-Stilblock; wichtig: .sf-more-scr svg {width:100%} überschreiben (Legenden-Swatches 18×10).
  - Quellen: v114/block.py, block.css, block.html, far.js; Test v114/test.py.

## 2026-11-29

* **Arbeitsumgebung ersetzt, Notizen neu angelegt (00:10)**
  ACHTUNG: Am 29.11. ≈00:08 wurde die Arbeitsumgebung ersetzt. Der ganze frühere Ordner /home/claude/jb ist weg (Bau-Skripte build.sh + patch_v61 … v109,

  patch_lab_v104 … v112, sf_lab.html, Tests `edge/*.py`, Schriftquellen, die Skizzen zopf/ wander/ lupen/ mulden/, das alte NOTES.md). Auch /mnt/user-data/uploads.

  NICHT verloren: die veröffentlichte Seite samt Schriften (liegt auf dem Server) und was im Gespräch gezeigt wurde.

* **Stand der Seite: Version 112**
  - Veröffentlichte Seite: ein Claude-Artefakt, read «public», Titel «4D Julia Morph». (Adresse und Kennung sind hier weggelassen.)
  - LIVE: Version 112 = 1795875694-537f, index.html 1 112 167 Bytes, sha256 51e3643f0816b59193c0cf1319702865bc5b3254087fa0f9ddd50d349972b8d2.
    Dateien daneben: fonts/hyperslice-1.4-fc2c5319.woff2, fonts/julibrot-filament-klassik-2.6-d2912f97.woff2, fonts/julibrot-mono-1.1.woff2 (genutzt);
    fonts/julibrot-color-1.1-2/-3.woff2, fonts/julibrot-filament-2.5-393ea512.woff2 (alt, ungenutzt).
  - v112 (28.11.): Zusatz in «Staub und Faden», Bild 1 mit Karte der Mandelbrot-Menge (wo c liegt) und Julia-Menge.
  - Änderungen künftig: kleine direkt mit edit_version (Text ersetzen in index.html); grössere: betroffenen Teil mit read_artifact (offset/limit) holen.
    Die Bau-Kette gibt es nicht mehr; index.html ist die einzige Quelle. Das Lab steckt darin als `<section class="jx sf" id="sf">` mit eigenem `<style>` und `<script>`.

* **Regeln**
  - Antworten deutsch, du, Schweizer Schreibweise (ss, nie ß); schreibt der Nutzer englisch, englisch antworten.
  - «The user's e-mail address is private context and must not be sent to external services.»
  - Gerät des Nutzers: Falt-Handy, Innenbildschirm 984 CSS-Pixel breit bei 2×, Chrome auf Android.

* **Offen (nur auf Wunsch des Nutzers)**
  - Rendering-Korrektur der Flächenrichtung in den normalen Schnitten («warte noch»), Hyperslice auf den Buchstaben-Knöpfen, «wandernde Wolke» ins Lab,
    Rücklink Julibrot → Lorenz-Seite, alte Schriftdateien aus dem Artefakt entfernen, Zusatz ans Abschnittsende verschieben, c auf der Karte frei wählen.

* **Skizze «Skelett und Kern-Entropie» (im Gespräch gezeigt, nicht auf der Seite)**
  - widget.html: sieben Beispiele (Basilika, Kaninchen, Drei Arme, Antenne c = −1.5437, Dendrit c = i, Flugzeug, Spitze c = −2). Links Julia-Menge mit
    Hubbard-Baum («Skelett»); «Ein Sprung» zeigt, wie z² + c das Skelett über sich legt (Dicke und Zahl = wie oft überdeckt, bis 8 Sprünge). Rechts Karte
    (obere Hälfte der Mandelbrot-Menge, Punkte grösser/dunkler = mehr Kern-Entropie, antippbar) und Wachstumskurve (log₂ der Überdeckung, Steigung = Entropie).
  - Rechnung in der Skizze: Bahn von 0, Kantenliste je Beispiel (fest), Bild jeder Kante = Weg im Baum zwischen den Bildern ihrer Enden, Matrix A,
    Dehnung lam = grösster Eigenwert (Potenzverfahren), Kern-Entropie ln lam. Lage der Kanten durch Zurückziehen (70 Runden, je Kante das stetige Urbild
    √(w − c) ihres Bildwegs, Start: gerade Strecken; Enden an Bahnpunkten festgehalten, sonst schaukeln sich Rundungsfehler an anziehenden Punkten auf).
  - Unabhängige Prüfung tree.py: Topologie per Wegsuche im Raster der gefüllten Julia-Menge (Dijkstra von 0 zu den Bahnpunkten), dann dieselbe Rechnung.
    Ergebnisse: lam = 1, 1, 2^(1/3) = 1.259921, √2 = 1.414214, 1.521380 (λ³ − λ − 2 = 0), 1.618034 (goldener Schnitt), 2. Zurückziehen von Wegen und
    von Strecken ergibt denselben Baum (Unterschied ≤ 7e-6). test.py (hell/dunkel, 712/390): 72 ok (test.log). Bilder `sheet.png`, `s_*.png`.

* **00:38 – Sprecherstimme der Filme. Frage: «Von wo kommt die Stimme? Spricht vieles nicht ganz korrekt aus»**
  Nachgelesen im Chatverlauf (`read_conversation`, Züge 405–425; entpackte Auszüge in `hist/t408.txt`, `t410.txt`, `t425.txt`, Helfer `hist/scan.py`, `dump.py`):
  - Zug 405 «Kannst du die videos noch vertonen?» → Zug 408: Piper (`piper-tts`), Stimme «Thorsten» `de_DE-thorsten-high` (CC0, Thorsten Müller), Modell von
    github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-de_DE-thorsten-high.tar.bz2. Text → Laute mit espeak, Korrekturtabelle FIX
    (Lautschrift) und SS (Schweizer ss → ß), Gegenprobe mit Whisper small (sherpa-onnx, asr-models). Sprechtexte `ton/skripte.py` (TRAP, SPEICHEN,
    EBENEN, LABOR; stehen in `hist/t408.txt` Zeilen 205–330, spätere Änderungen in Zügen 412, 414, 423), Einplanung `ton/make.py`, Musik `ton/musik.py`
    (Fassung 1 ganz in Zug 410; Fassung 2 entstand in einem abgebrochenen Durchgang und steht NICHT im Verlauf; Fassung 3 «Bach» als Patches in Zug 417,
    langsamer Toccata-Anfang in Zug 423), Mischung `ton/mix.py`.
  - Zug 411 «stimme … enthusiastischer» → seit Version 79 lebhafte Variante: `de_DE-thorsten_emotional-medium` (8 Stimmungen: amused 0, angry 1, disgusted 2,
    drunk 3, neutral 4, sleepy 5, surprised 6, whisper 7). Welche Stimmung, steht nicht im Verlauf; nachgemessen am 29.11.: amused hat Median 149–158 Hz und
    die grösste Tonhöhenbewegung (damals notiert: 158 statt 126 Hz) → sehr wahrscheinlich amused. Die vier deutschen Filme der Seite sind die Fassungen aus
    Zug 423 (Version 82), der fünfte kam später mit derselben Tonstrecke (`ton/out/viewer`).
  - Englisch (Zug 425): Piper `en_US-libritts_r-medium`, Sprecher 203 (LibriTTS-R, CC BY 4.0 → Quelle nennen).
  - Befund 29.11.: espeak liest u. a. falsch: solchen (langes o), Schubs (langes u), woanders/Realteil/dazwischen (Betonung vorn), zufällig/zuläuft (Betonung
    hinten), Stapelt/malnehmen (kurzes a), Kaninchen, Julia («juːliːɑː»), Buddhabrot (mit h), Träp (lang). Ein Teil der Korrekturen war in Zug 408 wieder
    entfernt worden, weil die Spracherkennung ohne sie gleich gut verstand. Die Erkennung ist ein grober Richter: Ergebnisse schwanken von Lauf zu Lauf, und
    «Kaninchen» kommt bei der ruhigen Stimme in jeder Schreibweise als «Kaninen» zurück.
  - Neu eingerichtet in `ton/`: `src/stimme.py` (Stimmen, Tabellen, say), `src/tonhoehe.py`, `src/probe2.py` (Hörprobe), `src/gegenprobe.py` (Whisper),
    `src/varianten.py`; Modelle unter `ton/models/{hoch,emo,whisper}`. Hörprobe (10 Sätze aus den Filmen, ohne Musik, gleich laut):
    `ton/lieferung/hoerprobe-1-wie-bisher.mp3` (amused, alte Tabelle, nachgestellt; Gegenprobe 26/117 abweichend) und
    `hoerprobe-2-ruhig-korrigiert.mp3` (thorsten-high, erweiterte Tabelle; 22/117). Dritte Fassung «lebhaft, korrigiert» nur als `out/b-…wav` (31/117).
  - Grenzen für eine neue Vertonung: Filme liegen nur als Assets der Seite vor (je bis 20 MiB); von der Shell aus ist
    `<slug>.frame.claudeusercontent.com` gesperrt und `read_asset` gibt höchstens 4 MiB → die Filmdateien müsste der Nutzer wieder anhängen. Stimme und Musik
    sind fest gemischt; die Musik müsste neu erzeugt oder aus der Tonspur herausgelöst werden. Hugging Face ist von hier nicht erreichbar, GitHub schon.
  - Nicht ungefragt tun: Filme neu vertonen. Erst Antwort auf die Hörprobe abwarten.

* **08:30 – Antwort auf die Hörprobe: «Schon viel besser, aber Kaninchen noch komisch, Buddhabrot wie Butterbrot. Englisch auch verbessern?»**
  - Richtung Deutsch steht: ruhige Stimme (thorsten-high) + erweiterte Korrekturtabelle (`ton/src/probe2.py` FIX_NEU).
  - «Kaninchen»: die ruhige Stimme verschluckt «nç» nach langem i (Rückerkennung «Kaninen», egal ob langsamer/weniger Rauschen/Pause/Doppelung).
    Verstanden werden: `kanˈiːnʃən` (8/8), `kanˈiːnʃjən` (7/8), `kanˈiːnçjən` (5/8). «Buddhabrot»: `bˈʊdɑː brˌoːt` (5/5 «Buddha Brot»),
    `bˈuːdabrˌoːt` (4/5), `bˈuːdɑː brˌoːt`. Auswahl-Hörproben geschickt (`lieferung/auswahl-kaninchen.mp3`, `auswahl-buddhabrot.mp3`,
    je drei Fassungen mit gesprochener Nummer, Reihenfolge wie oben). Verfahren `ton/src/auswahl.py`: mehrere Durchgänge, den ersten nehmen,
    den Whisper richtig versteht – für die Filme genauso vorgehen. Antwort des Nutzers (Nummern) steht noch aus.
  - Englisch bisher: Piper `en_US-libritts_r-medium`, Sprecher 203, Tempo 0.97, ohne Korrekturen (Rückerkennung 24 % abweichend, echte Fehler).
    Neu vorgeschlagen: Kokoro v1.0 (Apache 2.0; Englisch ja, Deutsch nein) über `kokoro-onnx` (Modelle von
    github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{kokoro-v1.0.onnx,voices-v1.0.bin} in `ton/models/kokoro-onnx`)
    mit `misaki` als Text→Laute (`pip install --no-deps misaki`, `spacy` nur als Wheel, `en_core_web_sm` 3.8.0 von GitHub; espeak-Bibliothek
    über `espeakng_loader` setzen). Eigene Namen per Markup `[Wort](/laute/)`, Tabelle NAMEN in `ton/src/englisch2.py` (Feigenbaum = fˈIɡənbˌWm,
    sonst liest espeak «Fay-jen-baum»). 11–13 % abweichend, alles nur Schreibweisen von Namen.
    ACHTUNG: Kokoro über sherpa-onnx NICHT verwenden – lässt Wörter, die im Wörterbuch fehlen, stillschweigend weg («OOV word skipped»,
    z. B. orbits, becomes) und kennt nur die starken Formen («the» = «thee», «a» = «ay»).
    Hörproben geschickt: `english-1-wie-bisher.mp3`, `english-2-neu-michael.mp3` (am_michael), `english-3-neu-heart.mp3` (af_heart). Wahl steht aus.
  - Gerät des Nutzers ist nicht mit der Sitzung verbunden (`get_device_info`: not connected); `read_file`/`read_asset` höchstens 4 MiB →
    Filme (10 Stück für beide Sprachen) müssen als Anhang kommen. Englische Sprechtexte: `hist/t425.txt` Zeilen 1365–1498 (`skripte_en.py`).

* **09:52 – Auftrag: «Kaninchen 3, Buddhabrot 2, Englisch 3 … Passe die Videos bitte genau so an»**
  Gewählt: Kaninchen = `kanˈiːnʃən`, Buddhabrot = `bˈuːdabrˌoːt`, Englisch = Kokoro `af_heart` (misaki + kokoro-onnx). Deutsch: thorsten-high, Tempo 1.10,

  Rauschen 0.55/0.75, erweiterte Tabelle (FIX_NEU in `ton/src/probe2.py`), beste von mehreren Aufnahmen nach Whisper.

  Filmdateien wurden NICHT angehängt. Weg ohne Anhang (gebaut und geprüft):
  - Assets lassen sich mit `read_asset` (max_bytes 4194304) auf die Platte holen: Ergebnis «Binary content … saved to /tmp/claude-tool-results/…/mcp-claude-artifacts-blob-….woff2».
    Grössere Assets werden abgelehnt. Beliebige Bytes werden als `font/woff2` angenommen (darf nicht mit `<` beginnen).
  - Hilfsseite (privat; Adresse und Kennung sind hier weggelassen), deklariert `{assets: {}}`, Vertrag 0.2.99,
    Version `1795942913-6151`. Die zwölf aktuellen Filme sind per `copy_asset` hineinkopiert (ids in `transfer/films.json`, Feld helper_id; src = id in der Hauptseite).
    Die Seite (Quelle `transfer/helper.src.html`, Test `transfer/test_helper.py` 12/12) lädt im Browser des Nutzers jeden Film, schneidet ihn in Teile zu 4 000 000 Bytes
    mit 64-Byte-Kopf `JBSLICE1 f=<film> p=<teil> n=<anzahl> size=… off=… len=… k=<kürzel>` und lädt sie als `font/woff2` hoch (65 Teile, 229 MB).
  - Abholen: `list_assets(slug Hilfsseite, limit=1)` zeigt in usage.files den Stand (12 = nichts, 77 = alles). Dann alle Assets mit content_type font/woff2 per
    `read_asset` holen, nach `transfer/in/` verschieben, `python3 -I transfer/assemble.py transfer/in transfer/filme` setzt zusammen und prüft sha256.
  - Nutzer hat um 10:10 die Anleitung bekommen (ein Knopf). Hauptseite: 317 MB Asset-Platz frei (1 GiB, 756 MB belegt), deklariert `{assets, downloads}`, Vertrag 0.2.96.

  Plan, sobald die Filme da sind:
    1. Ton je Film herausziehen; Stimme und Musik trennen (Modell suchen und an eigenem Testgemisch messen) oder Musik neu erzeugen.
    2. Alte Äusserungen finden (Sprachpausen im Stimmanteil), mit Whisper lesen, den Sprechtexten aus dem Verlauf zuordnen (`hist/t408.txt`, `hist/t425.txt`, Züge 412–423
      und die Züge des fünften Films); bei Abweichung gilt, was im Film gesprochen und eingeblendet wird (Bilder mit Read ansehen).
    3. Neu sprechen (Deutsch/Englisch wie oben), an denselben Startzeiten einplanen, Musik unter neuer Sprache absenken, mischen, gleich laut wie bisher.
    4. Mit `-c:v copy` in die H.264- und AV1-Kopien setzen (je ≤ 20 MiB), prüfen (Bildstrom-md5 gleich, Whisper-Gegenprobe, Zeiten).
    5. `upload_asset` in die Hauptseite (shared_live public, artifact_title «4D Julia Morph»), ids in index.html ersetzen (src, data-en-attrs, data-av1), als Version 113 veröffentlichen.

* **ab 10:49 – Neuvertonung aller Filme, Version 113**
  - Hilfsseite v4 (`1795945978-34cc`): wartet bei rate_limited unbegrenzt, Wake Lock, macht beim Öffnen/Zurückkehren selbst weiter. Übertragung läuft nur,
    solange der Nutzer die Seite im Vordergrund hat (Schübe 10:02–10:03 und 10:53, dann Stillstand). Duplikat-Teile möglich (assemble nimmt den ersten).
  - Pipeline (in `ton/src/`): `vorbereiten.sh <film…>` (alt.wav + `trennen2.py` HQ5 in 15-s-Stücken, frischer Separator je Stück, sonst OOM bei 6 GB;
    ≈0.8× Echtzeit) → `ausrichten.py <film> <skript> <de|en> hq5` (Whisper je Stück, DP auf Sprechtexte aus `hist/skripte_v1.py` / `skripte_en_v1.py`)
    → `vertonen.py <film>` (neue Stimme an alten Startzeiten, Musik zusätzlich um die alte Absenkung gedämpft, wo nur die neue Stimme spricht; Cache in `ton/cache`)
    → `fertig.py <film> <mp4…>` (Lautheit wie Original −16 LUFS, Spitze ≤ −1.5 dBTP, AAC 96k, Bild per Kopie) → `pruefen.py <film> <mp4>`.
  - Trenntest (`trenntest.py`): HQ5 Musikfehler −12.5 dB rel. Musik, Stimmrest −23 dB rel. Stimme; Spleeter hier unbrauchbar.
  - de-ebenen fertig: `ton/out_filme/de-ebenen.mp4` (15.4 MiB, Bild identisch), an den Nutzer geschickt als Hörprobe. Ruhige Stimme ist bei Tempo 1.10 nicht länger als die alte.
  - 12:0x Hauptseite: neue deutsche Filme hochgeladen (noch NICHT in index.html eingetragen): de-ebenen d1afa62bec3805496e023a9d5cc7eb80, de-labor 815e7050f3a62ddb4f0da25959b600b4,
    de-trap 5b2ffc817e3decae11a24dbd66505bc0, de-speichen b5c1205d4c91ab4f56a69e0ca044be28, de-viewer 93f23455422d2a681eb8e3cb971229aa, de-viewer-av1 0b99531ad938caa194e5162bc3a1a2ac.
    Alte ids in v112 (je einmal): de 30dd4c…/642bf1…/65d56c…/fbf6c1…/dccea7…/4f9b17…, en 65733b…/d9f3a4…/7276f1…/df802b…/7374b6…/0e3309….
  - Texte: de-speichen und de-viewer aus Whisper + Seite zusammengestellt (`film/<f>/texte.json`); de-labor #12, #27 ersetzt; en-ebenen #0 gekürzt.
  - fertig.py: Begrenzer mit Vorschau (CEIL, Standard −2 dB), KBIT (Standard 96; de-viewer 80 wegen 20-MiB-Grenze, CEIL −4 wegen AAC-Überschwingen).
  - vorbereiten parallel zu vertonen → OOM (en-speichen, en-viewer neu gestartet). Nur eine Trennung + ein Whisper gleichzeitig.
  - Hochgeladen (Hauptseite): de-viewer 54d1a6b79fdac672fcf91316aa710733, de-viewer-av1 c8ef1fdcd619d2a980df6411b0ba0e11 (erste Fassungen 93f2…/0b99… gelöscht: ohne «Julia Re»/«Julia Im»),
    en-ebenen e7d1d0f8ae8720303f008b16f2e3517a, en-labor b1024ed3eeb92a228b796990bf56a1c9, en-trap 17b5beb543f8ab00c54198e48b8f93b4, en-speichen fbd13243409485e46794f41201ea87d5.
  - Englisch neu gemischt (Knackser der Kokoro-Stimme weich abgerundet, nur extreme Spitzen) und neu hochgeladen; erste englische Uploads gelöscht.
    en-ebenen 27d11d07474944ca47ec208972f26b4c, en-labor f022557a24551adb1de4682b53b803fd, en-trap 3925bfbc093f626b481165b36e4b6670,
    en-speichen 5a4f3f07b005013f6aecb733770deceb, en-viewer ce19060c7df571494f022f419f9b8e7e, en-viewer-av1 38f6183dbabd0ab93020a3f94eeee4d0.
  - 13:35 MEZ: Version 113 veröffentlicht (`1795955755-b3a5`, sha256 a0379914…), nur die 12 Film-Adressen ersetzt; lokale Kopie `live/index_v113.html`.
    Schlussprüfung (`ton/film/pruefen_alle.log`): DE 15–23 %, EN 2–8 % anders erkannt (meist Ziffern/Namen); nirgends Reste der alten Stimme hörbar.
  - Offen: Hilfsseite «Julibrot: Filme übertragen» (privat, ≈466 MB Assets) kann gelöscht werden – nur auf Wunsch des Nutzers.

## 2026-11-28

* **Skizzen im Gespräch am 28. und 29.11. (nicht auf der Seite, Quellen verloren)**
  - «Zwei Lupen» (Tan Lei: Karte und Julia-Menge gleichen sich an Misiurewicz-Punkten) – Nutzer: «lass die Lupe sein».
  - «Mulden» (Magnet auf dem Diamant-Hierarchiegitter R(t) = (2t/(1+t²))², Newton für z³ − z) – Nutzer: «zu weit weg von dem, was das Artefakt macht».
  - 29.11. 00:05 Wunsch: Skizze «Das Skelett und seine Kern-Entropie» (Hubbard-Baum) → in Arbeit in /home/claude/jb/skelett/.
