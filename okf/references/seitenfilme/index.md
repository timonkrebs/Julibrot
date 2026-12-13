Belegkopien der Skripte, mit denen die fünf Filme der Seite am 29.11.2026 neu vertont wurden. Sie tragen die Pfade der damaligen Arbeitsumgebung und brauchen Modelle und Zwischenstände, die nicht hier liegen. Was sie tun und in welcher Reihenfolge, steht in [Neuvertonung](../../filme/neuvertonung.md).

# Skripte der Neuvertonung

* [stimme.py](ton/src/stimme.py) - Deutsche Sprecherstimme «Thorsten» (Piper) mit den Aussprache-Korrekturen der ersten Vertonung: Stimmen, Tabellen und die Funktion say().
* [tonhoehe.py](ton/src/tonhoehe.py) - Tonhöhe und Tempo der Stimm-Varianten messen: Grundfrequenz mit Praat, Laute je Sekunde.
* [laute.py](ton/src/laute.py) - Lautumschrift (espeak) vieler Wörter aus den Filmen ausgeben, um falsch gelesene zu finden.
* [laute2.py](ton/src/laute2.py) - Lautumschrift von Vergleichswörtern zu «Kaninchen» und «Buddhabrot» ausgeben.
* [probe.py](ton/src/probe.py) - Hörprobe 1: dieselben Sätze in der lebhaften Variante (Thorsten emotional, «amused») und in der ruhigen (Thorsten high).
* [probe2.py](ton/src/probe2.py) - Hörprobe 2: zehn Sätze mit Wörtern, die die Lautumschrift falsch liest. Enthält die erweiterte Korrekturtabelle FIX_NEU.
* [gegenprobe.py](ton/src/gegenprobe.py) - Gegenprobe: jede Äusserung mit Whisper (small) zurück in Text wandeln und mit dem Sprechtext vergleichen.
* [hoeren.py](ton/src/hoeren.py) - Kleine Helfer: Whisper (small, sherpa-onnx) für Deutsch und Englisch, Pegel in dB.
* [varianten.py](ton/src/varianten.py) - Schreibweisen der Laute durchprobieren für Wörter, die die Gegenprobe trotz richtiger Lautschrift anders versteht.
* [varianten2.py](ton/src/varianten2.py) - «Kaninchen» und «Buddhabrot»: Schreibweisen mit der ruhigen Stimme, je fünf Durchgänge mit Rückerkennung.
* [varianten3.py](ton/src/varianten3.py) - «Kaninchen», zweite Runde: weitere Schreibweisen, dazu Tempo und Rauschanteil, je acht Durchgänge.
* [varianten4.py](ton/src/varianten4.py) - «Kaninchen», Fortsetzung von varianten3.py mit einer weiteren Liste von Schreibweisen (darunter die gewählte mit «sch»).
* [auswahl.py](ton/src/auswahl.py) - Auswahl-Hörprobe: je drei Schreibweisen für «Kaninchen» und «Buddhabrot», davor jeweils die Nummer gesprochen.
* [englisch.py](ton/src/englisch.py) - Englische Hörprobe: die bisherige Stimme (Piper, LibriTTS-R Sprecher 203) und Kokoro v1.0 über sherpa-onnx. Dieser Weg wurde verworfen, siehe englisch2.py.
* [englisch2.py](ton/src/englisch2.py) - Englische Hörprobe, Fassung 2: Kokoro v1.0 über kokoro-onnx, Text → Laute mit misaki. Enthält die Tabelle NAMEN für Eigennamen.
* [trennen.py](ton/src/trennen.py) - Stimme und Musik eines Filmtons trennen (Spleeter oder HQ5), erste Fassung.
* [trennen2.py](ton/src/trennen2.py) - Stimme und Musik trennen mit UVR-MDX-NET-Inst_HQ_5, in Stücken mit Überblendung, weil das ganze Stück den Speicher sprengt.
* [trenntest.py](ton/src/trenntest.py) - Wie sauber trennen die Modelle? Bekannte Stimme über reine Film-Musik mischen, trennen und die Fehler messen.
* [vorbereiten.sh](ton/src/vorbereiten.sh) - Je Film den Ton herausziehen und mit HQ5 in Stimme und Musik trennen, einen nach dem anderen.
* [aeusserungen.py](ton/src/aeusserungen.py) - Äusserungen der alten Stimme im abgetrennten Stimmanteil finden.
* [zuordnen.py](ton/src/zuordnen.py) - Alte Äusserungen den Sprechtexten zuordnen, erste Fassung (schreibt alt_plan.json).
* [ausrichten.py](ton/src/ausrichten.py) - Sätze der Sprechtexte den Stücken der alten Stimme zuordnen: monoton, dynamische Programmierung über die Ähnlichkeit zur Rückerkennung.
* [texte_setzen.py](ton/src/texte_setzen.py) - Sprechtexte in saetze.json durch die Fassung ersetzen, die im Film tatsächlich gesprochen wird.
* [vertonen.py](ton/src/vertonen.py) - Neue Sprecherspur zu einem Film und neue Mischung: neue Stimme an den alten Startzeiten, Musik darunter abgesenkt.
* [fertig.py](ton/src/fertig.py) - Neue Mischung auf die Lautheit des Originals bringen, als AAC kodieren und ohne Neukodierung des Bildes in die Filmdatei setzen.
* [pruefen.py](ton/src/pruefen.py) - Fertigen Film prüfen: jede neue Äusserung zurückhören und mit dem Text vergleichen, Reste der alten Stimme suchen.

# Sprechtexte und Zeitpläne je Film

* [de-ebenen](ton/film/de-ebenen/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `alt_plan.json`, `plan_neu.json`
* [de-labor](ton/film/de-labor/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [de-speichen](ton/film/de-speichen/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `alt_plan.json`, `plan_neu.json`, `texte.json`
* [de-trap](ton/film/de-trap/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [de-viewer](ton/film/de-viewer/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `alt_plan.json`, `plan_neu.json`, `texte.json`
* [en-ebenen](ton/film/en-ebenen/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [en-labor](ton/film/en-labor/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [en-speichen](ton/film/en-speichen/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [en-trap](ton/film/en-trap/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `plan_neu.json`
* [en-viewer](ton/film/en-viewer/saetze.json) - Sätze mit den Zeiten der alten Stimme; im selben Ordner auch `alt_plan.json`, `plan_neu.json`, `texte.json`

# Sprechtexte der ersten Vertonung

* [skripte_en_v1.py](hist/skripte_en_v1.py) - Englische Sprechtexte derselben vier Filme.
* [skripte_v1.py](hist/skripte_v1.py) - Deutsche Sprechtexte der ersten vier Filme (Trap, Speichen, Ebenen, Labor), Stand der ersten Vertonung.
