# Karteikarten-Trainer

Ein Terminalprogramm, das Lernkarten aus Markdown-Dateien abfragt und per Spaced Repetition
berechnet, wann welche Karte wieder an der Reihe ist.

Das Projekt steht am Anfang: Bisher zählt `karten status` die Karten, das Lernen selbst folgt noch.
Der geplante Ablauf steht in [docs/ablauf.md](docs/ablauf.md).

## Benutzung

Karten stehen in gewöhnlichen Markdown-Dateien. Jede Überschrift der Ebene `##` ist eine Frage, der
Text darunter die Antwort:

```markdown
# Git-Begriffe

## Was ist ein Commit?

Ein gespeicherter Stand des Projekts.
```

Jede `.md`-Datei direkt im Kartenordner ergibt einen Stapel, ausgenommen `README.md`. Das Programm verändert
diese Dateien nie.

`karten status` zeigt je Stapel und insgesamt, wie viele Karten fällig, neu und vorhanden sind. Ohne
weitere Angabe gilt der aktuelle Ordner, mit `karten status --ordner PFAD` ein anderer.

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
