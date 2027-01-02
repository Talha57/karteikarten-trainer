# Eine Überschrift der Ebene `#` beendet die Karte davor

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** Ergänzt ADR 0001. Dort ist `#` der Titel der Datei. Wer eine Datei in Kapitel gliedert, schreibt
weitere `#` zwischen die Karten. Bisher landeten sie samt dem Text darunter in der Antwort der Karte davor.

**Entscheidung:** Jede Überschrift der Ebene `#` außerhalb eines Codeblocks beendet die Karte davor. Sie und
aller Text bis zum nächsten `##` werden ohne Meldung ignoriert, wie der Text vor der ersten Karte. Erkannt wird
sie nach denselben Regeln wie `##`. Auch im ignorierten Text beginnt ein `##` in einem Codeblock keine Karte.

**Verworfen:** Das bisherige Verhalten beizubehalten und zu dokumentieren (keine Antwort verlöre Text, aber
jedes Kapitel erschiene in der Antwort davor) und eine Meldung über ignorierten Text (sie käme auch bei jeder
absichtlich gegliederten Datei).

**Folgen:** Steht eine Zeile wie `# Kommentar` ohne Codeblock in einer Antwort, fehlt der Rest der Antwort, und das
Programm meldet es nicht. Die README weist darauf hin. Bleibt gar keine Antwort übrig, wird die Karte als
fehlerhaft gemeldet. Der Lernstand bleibt erhalten, weil er an Stapel und Frage hängt (ADR 0006).
