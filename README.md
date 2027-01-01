# Karteikarten-Trainer

Ein Terminalprogramm, das Lernkarten aus Markdown-Dateien abfragt und per Spaced Repetition
berechnet, wann welche Karte wieder an der Reihe ist.

Das Projekt steht am Anfang: Der Befehl `karten` lässt sich installieren, zeigt aber bisher nur seine
Hilfe an. Der geplante Ablauf steht in [docs/ablauf.md](docs/ablauf.md).

## Entwicklung

Nötig ist Python ab Version 3.14. Einrichten unter Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Unter Linux und macOS heißt der zweite Befehl `source .venv/bin/activate`.

Danach startet `karten` das Programm, und `python pruefen.py` führt alle Prüfungen aus: Linting,
Formatierung, Typprüfung und Tests. Dieselben Prüfungen laufen auf GitHub bei jedem Pull Request.
