# Python ab 3.14, nur Standardbibliothek

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Sprachversion und Pakete müssen festgelegt sein.

**Entscheidung:** Das Programm läuft ab Python 3.14 und nutzt nur die Standardbibliothek, für die Befehle
`argparse`. Für die Entwicklung kommen `pytest`, `ruff` und `mypy` dazu. Die CI testet auf 3.14 und 3.15.

**Verworfen:** Fremde Pakete für Befehle, Farben oder Markdown. Der kleine Umfang rechtfertigt keine
Abhängigkeiten.

**Folgen:** Das Programm muss das Markdown-Format aus ADR 0001 selbst einlesen.
