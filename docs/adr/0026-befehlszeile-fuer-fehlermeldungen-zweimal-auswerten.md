# Befehlszeile für Fehlermeldungen zweimal auswerten

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** Steuerzeichen erscheinen in jeder Ausgabe als `�` (ADR 0024). Manche Werte aus der Befehlszeile
schreibt `argparse` aber schon um, bevor der Parser die fertige Meldung bekommt: Aus U+001B werden die vier
Zeichen `\x1b`. Andere Werte stehen unverändert in der Meldung.

**Entscheidung:** Bei einem Fehler wertet `SichererParser` dieselben Angaben noch einmal aus, nun mit ersetzten
Steuerzeichen. Derselbe Fehler tritt wieder auf, und die Meldung enthält `�`. Die erste Auswertung verwendet immer
den Originaltext, damit Stapel und Ordner gefunden werden.

**Verworfen:** `\x1b` in der fertigen Meldung zu suchen und zu ersetzen (ohne zweite Auswertung, aber dort lässt
sich nicht sicher erkennen, ob jemand die vier Zeichen wörtlich eingegeben hat) und die Methoden von `argparse` zu
überschreiben, die den Wert umschreiben (sie sind nicht öffentlich und können sich mit jeder Python-Version
ändern).

**Folgen:** Die Auswertung darf keine Nebenwirkungen haben, weil sie zweimal laufen kann. Ein Argument, dessen Wert
schon beim Auswerten etwas anlegt oder ausgibt, passt nicht dazu.
