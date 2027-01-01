# Lernstand sicher speichern

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** ADR 0011 verlangt, dass der Lernstand nie stillschweigend verloren geht. Gefährlich sind ein
Abbruch beim Schreiben, zwei gleichzeitige Sitzungen und Programme, die die Datei kurz sperren.

**Entscheidung:**

- Geschrieben wird in `.lernstand.json.tmp`. Erst die vollständige Datei ersetzt den alten Lernstand.
- Vor jedem Speichern wird die Datei neu gelesen und nur die bewertete Karte geändert.
- Ist die Datei beim Lesen oder Ersetzen gesperrt, versucht es das Programm etwa eine Sekunde lang erneut. Danach endet die
  Sitzung mit einer Meldung, und nur die letzte Bewertung fehlt.
- Strg+C und das Ende der Eingabe beenden eine Sitzung wie `q` mit Exit-Code 0, denn die Bewertungen
  sind gespeichert. Außerhalb einer Sitzung ist der Exit-Code bei Strg+C 130.

**Verworfen:** Direktes Überschreiben (ein Abbruch hinterließe eine halbe Datei) und eine Sperrdatei für
genau eine Sitzung (bliebe nach einem Absturz liegen und müsste von Hand gelöscht werden).

**Folgen:** Es bleiben sehr unwahrscheinliche Lücken: Speichern zwei Sitzungen im selben Augenblick oder
trifft Strg+C genau zwischen Eingabe und Speichern, kann eine Bewertung fehlen.
