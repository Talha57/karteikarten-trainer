# Faktor als ganze Zahl in Hundertsteln

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** SM-2 (ADR 0003) multipliziert den Abstand mit einem Faktor wie 2,36 und rundet auf. Kommazahlen
sind im Computer nicht genau: Nach fünfmal Einfach ergäbe 6 × 3 dann 18,000000000000004 und
aufgerundet 19 statt 18 Tage.

**Entscheidung:** Das Programm rechnet und speichert den Faktor als ganze Zahl in Hundertsteln, also 250 für
2,5. Alle Änderungen des Faktors sind ganze Hundertstel, deshalb bleibt jede Rechnung genau.

**Verworfen:** Kommazahlen mit Runden vor dem Aufrunden (versteckt den Fehler nur) und `Decimal` (genau,
müsste in der JSON-Datei aber als Text stehen).

**Folgen:** Wer `.lernstand.json` von Hand liest, muss den Faktor durch 100 teilen.
