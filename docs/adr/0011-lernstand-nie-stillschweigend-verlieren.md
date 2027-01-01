# Lernstand nie stillschweigend verlieren

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Kartendateien und Lernstand können fehlerhaft sein, Karten verschwinden und Sitzungen
abbrechen.

**Entscheidung:** Der Lernstand ist nicht wiederherstellbar und wird deshalb vorsichtig behandelt:

- Jede Bewertung wird sofort gespeichert.
- Ist die Lernstand-Datei nicht lesbar, bricht das Programm mit einer Meldung ab und verändert sie nicht.
- Der Lernstand verschwundener Karten bleibt gespeichert und gilt wieder, sobald die Karte auftaucht.

Fehler in Kartendateien sind dagegen harmlos: Das Programm meldet Datei, Zeile und Grund, überspringt
das Fehlerhafte und macht weiter.

**Verworfen:** Bei beschädigtem Lernstand leer neu beginnen (das nächste Speichern würde ihn
überschreiben) und verwaiste Einträge automatisch löschen (ein versehentlich verschobener Stapel
verlöre alles).

**Folgen:** Die Lernstand-Datei kann Einträge zu Karten enthalten, die es nicht mehr gibt.
