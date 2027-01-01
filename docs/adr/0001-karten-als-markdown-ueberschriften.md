# Karten als Markdown-Überschriften

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Karten stehen in Markdown-Dateien. Es muss festgelegt sein, woran das Programm Frage und
Antwort erkennt.

**Entscheidung:** Eine Überschrift der Ebene `##` ist die Frage, der Text darunter die Antwort. `#` ist
der Titel der Datei, `###` und tiefer gehören zur Antwort. Text vor der ersten Karte wird ignoriert,
und `##` in einem Codeblock beginnt keine Karte. Die Datei bleibt so
normales, gut lesbares Markdown, und Antworten dürfen mehrere Zeilen, Listen und Code enthalten.

**Verworfen:** `Frage :: Antwort` in einer Zeile (kürzer, aber keine mehrzeiligen Antworten) und
Blöcke mit `F:` und `A:` (eigenes Format, das kein Markdown-Programm sinnvoll darstellt).

**Folgen:** Reine Vokabellisten brauchen mehr Zeilen als nötig.
