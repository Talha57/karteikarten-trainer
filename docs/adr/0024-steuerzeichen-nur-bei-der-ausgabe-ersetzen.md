# Steuerzeichen nur bei der Ausgabe ersetzen

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** Kartenordner lassen sich weitergeben. Steuerzeichen in Karten oder Dateinamen könnten im Terminal
die Anzeige verfälschen, in manchen Terminals auch die Zwischenablage ändern. Die Spec (#3) verlangt aber, dass
Antworten unverändert angezeigt werden.

**Entscheidung:** In jeder Ausgabe erscheint statt eines Steuerzeichens `�` (U+FFFD), auch auf der Fehlerausgabe.
Das ist eine bewusste Ausnahme von der Spec. Als Steuerzeichen gilt die Unicode-Kategorie `Cc`, also U+0000 bis
U+001F und U+007F bis U+009F, ausgenommen Zeilenumbruch und Tabulator. Eingelesene Karten behalten ihren
Originaltext, weil der Lernstand sie an Stapel und Frage erkennt (ADR 0006).

**Verworfen:** Steuerzeichen zu entfernen (die Ausgabe sähe sauberer aus, aber niemand würde bemerken, dass in der
Datei etwas steht, das nicht angezeigt wird) und sie schon beim Einlesen zu ersetzen (nur eine Stelle im Code,
aber betroffene Karten verlören ihren Lernstand).

**Folgen:** Jede neue Ausgabe, die nicht nur festen Text enthält, muss über `gib_aus` laufen, nicht über `print`.
Andere unsichtbare Zeichen, zum Beispiel für die Schreibrichtung, werden weiterhin unverändert ausgegeben.
