# Karten an Stapel und Frage erkennen

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Der Lernstand liegt getrennt von den Karten (ADR 0004). Das Programm muss eine Karte nach
Änderungen an der Datei wiedererkennen.

**Entscheidung:** Eine Karte wird am Stapel und am Text ihrer Frage erkannt. Das braucht keine Zusätze in
der Kartendatei, und Antworten lassen sich ohne Verlust verbessern.

**Verworfen:** Eine sichtbare ID, die der Nutzer in jede Karte schreibt. Sie überstünde jede Änderung,
macht aber beim Schreiben Mühe und die Dateien unübersichtlicher.

**Folgen:** Eine Karte mit geänderter Frage oder in einer umbenannten Datei gilt als neu.
