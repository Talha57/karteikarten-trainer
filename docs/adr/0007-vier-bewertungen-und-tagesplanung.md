# Vier Bewertungen und Planung in Kalendertagen

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** SM-2 (ADR 0003) sieht sechs Bewertungsstufen vor und wiederholt schwache Karten am selben
Tag. Für die Bedienung soll das einfacher werden.

**Entscheidung:** Es gibt vier Bewertungen: Nochmal, Schwer, Gut, Einfach. Die letzten drei entsprechen den
SM-2-Werten 3, 4 und 5. Nochmal setzt den Abstand auf einen Tag zurück, und die Karte kommt am Ende
der Sitzung wieder, bis sie gewusst wird. Für die Planung zählt nur die erste Bewertung, weil eine
eben gelesene Antwort sonst als gewusst gälte. Geplant wird in Kalendertagen nach Ortszeit. Neue
Karten sind auf 20 pro Tag über alle Stapel begrenzt, damit große Stapel keine Sitzung sprengen.

Eine Sitzung zeigt erst die fälligen Karten, die am längsten überfälligen zuerst, dann die neuen in
der Reihenfolge der Datei. Gemischt wird nicht, damit das Verhalten vorhersehbar und testbar bleibt.

**Verworfen:** Alle sechs Stufen (schwer voneinander zu unterscheiden) und Planung nach Uhrzeit (Karten
würden mitten am Tag fällig).

**Folgen:** Das Verhalten weicht bewusst vom ursprünglichen SM-2 ab. Die Grenze von 20 ist in der
ersten Version nicht einstellbar.
