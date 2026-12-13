---
type: Reference
title: "Sprecherstimme der Filme"
description: "Welche Stimmen in den Filmen sprechen, mit welchen Einstellungen und Aussprache-Korrekturen, woher die Modelle kommen und unter welcher Lizenz sie stehen."
tags: [filme, stimme, aussprache, lizenzen]
generated: { by: claude/claude-fable-5-2, at: "2026-12-13T20:45:00Z" }
sources:
  - id: protokoll
    resource: /log.md
    title: "Arbeitsprotokoll, 29.11.2026"
  - id: stimme
    resource: /references/seitenfilme/ton/src/stimme.py
    title: "Stimmen und Korrekturtabellen der ersten Vertonung"
  - id: tabelle
    resource: /references/seitenfilme/ton/src/probe2.py
    title: "Erweiterte Korrekturtabelle FIX_NEU"
  - id: englisch
    resource: /references/seitenfilme/ton/src/englisch2.py
    title: "Englische Stimme und Tabelle NAMEN"
---

Die Stimmen sind künstlich erzeugt. Niemand hat die Filme angehört und beurteilt ausser dem Nutzer; alle Angaben zur Verständlichkeit stammen aus der Rückerkennung mit einem Spracherkenner.

# Stand seit 29.11.2026

| | Deutsch | Englisch |
|---|---|---|
| Modell | Piper `de_DE-thorsten-high` | Kokoro v1.0, Stimme `af_heart` |
| Aufruf über | `piper-tts` | `kokoro-onnx` |
| Text → Laute | espeak mit Korrekturtabelle | `misaki`, Eigennamen über Markup |
| Einstellungen | Tempo 1.10, Rauschen 0.55 / 0.75 | Standard |
| Lizenz | CC0 (Thorsten Müller) | Apache 2.0 |

Deutsch: Von bis zu drei Aufnahmen eines Satzes wird die genommen, die der Spracherkenner am besten versteht.

Englisch: Knackser der Stimme wurden beim Mischen weich abgerundet, nur extreme Spitzen.

# Aussprache-Korrekturen im Deutschen

espeak liest eine Reihe von Wörtern falsch. Die Tabelle `FIX_NEU` in `probe2.py` schreibt ihre Laute vor. Betroffen waren unter anderem:

- falsche Länge: solchen, Schubs, Stapelt, malnehmen
- falsche Betonung: woanders, Realteil, dazwischen, zufällig, zuläuft
- Namen: Kaninchen, Julia, Buddhabrot, Trap

Zwei Wörter hat der Nutzer aus Hörproben gewählt:

| Wort | Laute | Grund |
|---|---|---|
| Kaninchen | `kanˈiːnʃən` | Die Stimme verschluckt das «ch» nach langem i; mit «sch» wird das Wort verstanden (8 von 8). |
| Buddhabrot | `bˈuːdabrˌoːt` | klang vorher wie «Butterbrot» |

Die Skripte `varianten.py` bis `varianten4.py` und `auswahl.py` zeigen das Verfahren: Schreibweisen der Laute durchprobieren, mehrfach sprechen lassen, mit dem Spracherkenner zurücklesen.

# Eigennamen im Englischen

Die Tabelle `NAMEN` in `englisch2.py` gibt Laute für Namen vor. Beispiel: Feigenbaum wird sonst «Fay-jen-baum» gelesen.

Nicht verwenden: Kokoro über `sherpa-onnx`. Dieser Weg lässt Wörter, die im Wörterbuch fehlen, stillschweigend weg (zum Beispiel «orbits», «becomes») und kennt nur die betonten Formen von «the» und «a».

# Prüfung

Der Spracherkenner ist Whisper small. Er ist ein grober Richter: Ergebnisse schwanken von Lauf zu Lauf. Schlussprüfung aller zehn Filme: deutsch 15 bis 23 % der Wörter anders erkannt, englisch 2 bis 8 %, meist Ziffern und Namen. Reste der alten Stimme waren nirgends zu erkennen.

# Frühere Stimmen

| Zeit | Deutsch | Englisch |
|---|---|---|
| erste Vertonung | Piper `de_DE-thorsten-high` | Piper `en_US-libritts_r-medium`, Sprecher 203 (LibriTTS-R, CC BY 4.0) |
| ab Version 79 | Piper `de_DE-thorsten_emotional-medium`, sehr wahrscheinlich Stimmung «amused» | unverändert |
| seit 29.11.2026 | wie oben | wie oben |

Anlass für den Wechsel war die Rückmeldung des Nutzers, die Stimme spreche vieles nicht korrekt aus. Nach zwei Hörproben fiel die Wahl auf die ruhige Stimme mit erweiterter Korrekturtabelle. Bei Tempo 1.10 ist sie nicht länger als die lebhafte.

# Woher die Modelle kommen

- Piper-Stimmen und Whisper: Veröffentlichungen von `k2-fsa/sherpa-onnx` auf GitHub (`tts-models`, `asr-models`).
- Kokoro: Veröffentlichung `model-files-v1.0` von `thewh1teagle/kokoro-onnx` auf GitHub (`kokoro-v1.0.onnx`, `voices-v1.0.bin`).

Die Modelle liegen nicht im Repository.
