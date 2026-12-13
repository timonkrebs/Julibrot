Belegkopien der Skripte zum FHNW-Film: Bild, Musik und Analyse. Sie tragen die Pfade der damaligen Arbeitsumgebung und brauchen Clips, Zwischenstände und Modelle, die nicht hier liegen. Den Zusammenhang erklären [Bild](../../fhnw-film/bild.md) und [Musik](../../fhnw-film/musik.md).

# Bild und Musik

* [frames.py](fhnw/frames.py) - Die vier Clips einlesen (ffmpeg → rohes RGB) und als .npy ablegen, dazu ein Kontaktbogen.
* [analyse.py](fhnw/analyse.py) - Hintergrund und Tinte der Ruhebilder vermessen.
* [seams.py](fhnw/seams.py) - Nähte zwischen den vier Clips: Lage, Helligkeit und Rahmen von End- und Anfangsbild.
* [seams2.py](fhnw/seams2.py) - Helligkeits-Verhältnis an den Nähten nach Tonwert-Stufen, als Grundlage der Tonwert-Kurven.
* [t_lut.py](fhnw/t_lut.py) - Probe der Tonwert-Kurven für N und W.
* [t_f.py](fhnw/t_f.py) - Probe: Ausdehnung des F am Anfang von Clip 1 und am Ende von Clip 4.
* [check1.py](fhnw/check1.py) - Fertiges Video prüfen: Bild-zu-Bild-Differenzen, grösste Sprünge, Schleifen-Naht, Helligkeit der Tinte, Güte gegen die Vorlage.
* [fx.py](fhnw/fx.py) - Gemeinsame Bausteine: Clips laden, Helligkeits-Rampen (der Belichtungs-Ausgleich der Buchstaben wirkt nur im exakten Bild), Kodierung.
* [dev.py](fhnw/dev.py) - Eigene Export-Bilder an den Look der Clips vom Gerät angleichen: Tonwert-Kurve je Farbkanal.
* [cmp_dev.py](fhnw/cmp_dev.py) - Neu gerechnete Bilder mit den Clips vom Gerät vergleichen: Differenz, Versatz, Helligkeit, Ausdehnung.
* [h_cmp.py](fhnw/h_cmp.py) - Altes und neu gerechnetes H nebeneinander als Kachelbild.
* [mock.py](fhnw/mock.py) - Probe-Aufstellung der vier Buchstaben mit einem neuen H: Breiten, Höhen, Helligkeit.
* [ingest.py](fhnw/ingest.py) - Neu gerechnete Clips an den Look der Clips vom Gerät angleichen und als .npy ablegen.
* [v1.py](fhnw/v1.py) - Video 1 «FHNW Schleife»: Endlos-Schleife F → H → N → W → F aus den vier Morph-Clips.
* [v2.py](fhnw/v2.py) - Video 2 «FHNW Aufbau»: Das F steht, dann lösen sich H, N und W nacheinander nach rechts ab, bis FHNW dasteht.
* [axes.py](fhnw/axes.py) - Koordinatenachsen der Seite («Koordinatenachsen einblenden», updateCoords) für die Bilder der Videos nachgebaut.
* [t_axes.py](fhnw/t_axes.py) - Probe der Koordinatenachsen auf einzelnen Bildern, als Kachelbild.
* [v1a.py](fhnw/v1a.py) - Video 1 mit Koordinatenachsen über der Schleife.
* [stamp.py](fhnw/stamp.py) - Datenstempel der Seite («Datenstempel wie bei alten Kameras»): Zeilen je Bild, mit dem Code der Seite gezeichnet und eingebrannt.
* [stamp_check.py](fhnw/stamp_check.py) - Datenstempel gegen die Seite prüfen: die Zeilen aller 600 Stellen und ein Mini-Export, pixelgleich.
* [v1s.py](fhnw/v1s.py) - Video 1 mit Datenstempel unten rechts.
* [v3.py](fhnw/v3.py) - Video 3, der FHNW-Film (Film 1): Mandelbrot-Menge → Scheiben stapeln → Morph zum F → Schleife → Aufbau zu FHNW.
* [v4.py](fhnw/v4.py) - Film 2: wie v3, dazu eine Lichtfuge, wenn sich ein Buchstabe gelöst hat, und ein längeres Schlussbild.
* [v5.py](fhnw/v5.py) - Film 3: Der neue Buchstabe entsteht aus dem alten (der alte glüht, der neue kommt klein und dunkel aus der Mitte).
* [v6.py](fhnw/v6.py) - Film 4: Der neue Buchstabe leuchtet klein in der Mitte des alten auf, wächst und kommt aus ihm heraus.
* [v7.py](fhnw/v7.py) - Film 5 und 6: deckungsgleicher Beginn; der neue Buchstabe hebt sich ab, wird etwas grösser und federt leicht nach.
* [v8.py](fhnw/v8.py) - Film 7: wie v7, aber der neue Buchstabe springt gleich zu Beginn ein Stück nach rechts.
* [v9.py](fhnw/v9.py) - Film 8 bis 13 (Endfassung des Bildes): wie v8, dazu bekommt der Morph beim Abheben einen Schub; Zwischenbilder per Bewegungsschätzung.
* [musik.py](fhnw/musik.py) - Musik-Bett, Fassung 1: Stellen ohne Sprecherstimme im Ton des Films «Vom Schnitt zum Körper» finden.
* [musik2.py](fhnw/musik2.py) - Fassung 1: Bett aus dem Fenster 182.73–241.23 s des Films bauen; besprochene Stellen durch dieselbe Stelle eines anderen Durchlaufs ersetzen.
* [musik3.py](fhnw/musik3.py) - Fassung 1 fertig machen: Ein- und Ausblenden, Lautheit, Spitze; Gegenprobe, ob im Bett noch Sprache erkannt wird.
* [musik4.py](fhnw/musik4.py) - Fassung 2 (Film 2): Titel neu erzeugt (Orgel, langsame Toccata, verminderter Septakkord), Einsatz mit Einschlag, 22 Takte Film-Ton, Schlussakkord des Films.
* [musik5.py](fhnw/musik5.py) - Fassung 2 prüfen und auf −16 LUFS bringen: Akkorde je Takt, Schlussakkord, Töne der Orgel, Nähte, Gegenprobe.
* [musik6.py](fhnw/musik6.py) - Fassung 3 (Film 3): Orgel im Achtel-Raster des Betts, kein Einschlag, Schluss mit Orgel iv–V und synthetischem H-Dur-Akkord.
* [musik7.py](fhnw/musik7.py) - Fassung 4 (Film 4 und 5): Mittelteil beginnt leise und öffnet sich über vier Takte, vor dem Schluss zurückgenommen.
* [musik8a.py](fhnw/musik8a.py) - Grundlagen für Fassung 5: beide Sprachfassungen des Films laden, saubere Stellen und das Szenen-Raster bestimmen.
* [musik8.py](fhnw/musik8.py) - Fassung 5 (Film 6): Übergänge wie im Film und im richtigen Takt; Titel synthetisch, dann echter Film-Ton, Schlussakkord des Films.
* [musik9.py](fhnw/musik9.py) - Fassung 6 (Film 7): Toccata, dann Anstieg der Orgel Ton für Ton, phasengleich mit der Orgel des Films; Riser neu erzeugt.
* [musik9_chk.py](fhnw/musik9_chk.py) - Prüfung zu Fassung 6: Liegt die neue Orgel an der Naht phasengleich über der Orgel des Films? (Kreuzkorrelation 250–1400 Hz)
* [musik10.py](fhnw/musik10.py) - Fassung 7 (Film 8): exaktes Raster, Orgel bleibt bis zum Einschlag liegen, Ausschmückung des Übergangs, Klimpertöne bei jedem Loslösen.
* [musik11.py](fhnw/musik11.py) - Fassung 8 (Film 9): wie Fassung 7, aber die Glockenläufe erklingen nur noch beim Loslösen; die übrigen sind aus dem Bett abgezogen.
* [musik12.py](fhnw/musik12.py) - Fassung 9 (Zwischenstand): die schnelle Flöten-Melodie setzt am Anfang des Mittelteils leise ein.
* [musik13.py](fhnw/musik13.py) - Fassung 10 (Film 10): Sequenzer und Flöte setzen am Anfang des Mittelteils leise ein und wachsen bis 15.4 s. Enthält den Fehler, den musik13k.py berichtigt.
* [musik13k.py](fhnw/musik13k.py) - Berichtigte Fassung 10 («Film 10 korrigiert»): ohne die drei fremden Glockenschläge aus dem fehlerhaften Melodie-Modell.
* [musik14.py](fhnw/musik14.py) - Fassung 11 (Film 11): wie Fassung 10, aber die Flöten-Gruppen beginnen erst bei Sekunde 13.
* [musik15.py](fhnw/musik15.py) - Fassung 12 (Film 12): wie Fassung 11, aber jede Flöten-Gruppe mit allen 11 Tönen abgezogen.
* [musik16.py](fhnw/musik16.py) - Fassung 13 (Film 13, Endfassung): Die Flöten setzen genau mit dem Beginn des Verdrehens ein (Morph ab 12.00 s).

# Analyse der Film-Musik

* [leads.py](fhnw/an/leads.py) - Melodietöne der Film-Musik finden: Im Unterschied der deutschen und der englischen Fassung stehen nur die Melodien.
* [kal.py](fhnw/an/kal.py) - Eichung: Lautstärke und Hallanteil des Glockenlaufs im Film, Lautstärke der Claps im Bett.
* [koh.py](fhnw/an/koh.py) - Deckung Ton für Ton: wo und wie stark steckt jeder neu erzeugte Orgelton im echten Übergang des Films?
* [koh2.py](fhnw/an/koh2.py) - Raster prüfen: Szenen des Films auf Vielfachen von 0.1 s (Titel 9.700 s, Takt 2.425 s), Versatz der Tonspur.
* [lauf.py](fhnw/an/lauf.py) - Glockenläufe der Film-Musik exakt nachbauen (Formeln des Erzeugers, 48 kHz, Hall, Klangregelung) und an den Film anpassen, zum Abziehen.
* [lauf2.py](fhnw/an/lauf2.py) - Zweite Stufe: jeder Teilton jedes Glockentons bekommt eigene Stärke und Phase; der Hall kommt aus dem Modell.
* [lauf_fit.py](fhnw/an/lauf_fit.py) - Die drei Glockenläufe A, B und C an den Film anpassen und als laeufe.pkl speichern.
* [floete.py](fhnw/an/floete.py) - Die schnelle Melodie der Film-Musik (Orgelflöte, Dreiergruppen in Sechzehnteln) am Unterschied der beiden Sprachfassungen ablesen.
* [floete2.py](fhnw/an/floete2.py) - Nachbau der Flöten-Melodie beider Fassungen aus den abgelesenen Zellen; Güte = was vom Unterschied übrig bleibt.
* [floete3.py](fhnw/an/floete3.py) - Flöten-Melodie samt ihren Glockenschlägen (je Zelle eine Glocke mit zwei Echos), gemeinsam angepasst.
* [floete4.py](fhnw/an/floete4.py) - Modell der deutschen Melodie (Flöte und Glockenschläge) bei 44.1 kHz. Enthält den Fehler, den floete6.py berichtigt.
* [floete5.py](fhnw/an/floete5.py) - Wie floete4.py, aber Zelle für Zelle gespeichert. Enthält denselben Fehler.
* [floete6.py](fhnw/an/floete6.py) - Berichtigtes Zellen-Modell: Die Glocke der englischen Fassung war als «zweites Echo» in die deutsche Melodie geraten.
* [floete7.py](fhnw/an/floete7.py) - Berichtigung 2: Jede Zelle der Melodie hat 11 Töne, [T U L] × 3 + [T U], und keine Pause.
* [floete8.py](fhnw/an/floete8.py) - Die Zelle bei Video 11.70 s in Teile zerlegt: Flöte Töne 1–2, Flöte Töne 3–11, Glocke mit Echos.
* [seq.py](fhnw/an/seq.py) - Der Sequenzer der Film-Musik (durchlaufende Sechzehntel): Töne aus Akkord und Takt nach der Formel des Erzeugers.
* [seq2.py](fhnw/an/seq2.py) - Klang des Sequenzers bestimmen: Teiltöne mit festen Stärken, Phasen und Abklingkurven.
* [seq3.py](fhnw/an/seq3.py) - Sequenzer-Modell prüfen und für den Anfang des Mittelteils speichern.

# Rechnen über die Seite

* [vexp.py](fhnw/render/vexp.py) - Den Video-Export der Seite ohne Bildschirm antreiben: Eckpunkte = zwei Buchstaben, Fortschritt melden, MP4 holen.
* [vclip.py](fhnw/render/vclip.py) - Einen Clip Bild für Bild über den Video-Export der Seite rechnen: je zwei Bilder als Mini-Video, verlustfrei abgegriffen.
* [vcoords.py](fhnw/render/vcoords.py) - Probe: das Achsen-SVG der Seite für einen Buchstaben abgreifen, zum Vergleich mit dem Nachbau.
* [hcal.py](fhnw/render/hcal.py) - Das H am Video-Export abgleichen: Versalhöhe, Mitte und Helligkeit wie bei F, N und W in den Clips vom Gerät.

# Datenstempel

* [harness.html](fhnw/stamp/harness.html) - Zeichencode des Datenstempels, wörtlich aus der Seite, als kleine Prüfseite für stamp.py.

# Vergleichsbilder

* [spektrum.py](fhnw/vergleich/spektrum.py) - Zwei Fassungen der Musik übereinandergelegt: Frequenzen über die Zeit, der Unterschied als Farbe.

# Vorspann

* [chor.py](intro/chor.py) - Choreografie des Vorspanns: Mandelbrot-Menge → Scheiben stapeln → ganzer Körper → Morph zum F. Je Bild Aussehen, Eckpunkt und Durchgänge.
* [render.py](intro/render.py) - Vorspann in voller Grösse rechnen: Bildpaare über den Video-Export der Seite, verlustfrei abgegriffen, wiederaufnehmbar.
* [prev.py](intro/prev.py) - Vorschau des Vorspanns: jedes n-te Bild klein, als Übersichtsblätter.
* [lab.py](intro/lab.py) - Labor: einzelne Stellen des Vorspanns klein über den Video-Export der Seite rechnen, Aussehen frei setzbar.
* [lab1.py](intro/lab1.py) - Versuch: Stapel-Box in verschiedenen Höhen mit der Schnittebene als Boden.
* [lab2.py](intro/lab2.py) - Versuch: das F mit und ohne Schnittebene.
* [lab3.py](intro/lab3.py) - Versuch: Blickwinkel rund um den Körper.
* [lab4.py](intro/lab4.py) - Versuch: einzelne Stellen der Choreografie im Vergleich.
* [lab5.py](intro/lab5.py) - Versuch: Zahl der Durchgänge und Dicke der ersten Scheibe.

# Standbilder

* [probe.py](still/probe.py) - Probe: wie lange rechnet die Seite ein A4-Bild (7016 × 4960) eines Buchstabens?
* [still.py](still/still.py) - Standbild eines Buchstabens über den Bild-Export der Seite: A4 quer, 7016 × 4960, mit Datenstempel.
