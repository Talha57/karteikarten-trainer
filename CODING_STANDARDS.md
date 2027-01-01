# Code-Standards

Was das Review beurteilen muss. Alles, was ein Werkzeug erkennt, prüft `pruefen.py`.

## Kommentare

- Kommentare und Docstrings sind auf Deutsch und so ausführlich, dass ein Lernender den Code
  vollständig versteht: was ein Abschnitt tut und warum.
- Jedes Modul beginnt mit einem Docstring, der den Ablauf beschreibt. Auch private Funktionen haben
  einen Docstring.
- Erklärt werden vor allem Regex-Muster, Aufrufe von Bibliotheken, Dateiformate und Eigenheiten von
  Betriebssystemen.
- Begründungen verweisen auf das ADR, in dem die Entscheidung steht.
- Code und Kommentare verwenden die Begriffe aus `GLOSSARY.md`.

## Fehler

- Jeder Datei- und Eingabefehler, den ein Nutzer auslösen kann, ergibt eine deutsche Meldung mit Ort
  und Grund auf der Fehlerausgabe und einen passenden Exit-Code. Das gilt auch für gesperrte und
  nicht lesbare Dateien.

## Tests

- Tests prüfen das Verhalten an den zwei Nahtstellen: das ganze Programm über die Fixture `programm`
  und die Planung über `plane`.
- Zu jeder Grenze (Mindestwert, Höchstzahl, Datum) gibt es einen Test genau auf der Grenze und einen
  daneben. Der Test muss rot werden, wenn die Grenze im Code fehlt.
