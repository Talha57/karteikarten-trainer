# Karteikarten-Trainer

Ein Terminalprogramm, das Karten aus Markdown-Dateien abfragt und per Spaced Repetition berechnet,
wann welche Karte wieder an der Reihe ist.

## Installation

Nötig ist Python ab Version 3.14. Auf der Seite des
[neuesten Releases](https://github.com/Talha57/karteikarten-trainer/releases/latest) steht der passende
Befehl `python -m pip install …`. Er installiert das fertige Paket.

Mit dem Repository kommt auch der Beispielstapel. Dafür ist zusätzlich Git nötig. Unter Windows (PowerShell):

```powershell
git clone https://github.com/Talha57/karteikarten-trainer.git
cd karteikarten-trainer
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install .
```

Unter Linux und macOS heißt der vorletzte Befehl `source .venv/bin/activate`.

Meldet PowerShell, dass die Ausführung von Skripts deaktiviert ist, erlaubt dieser Befehl sie nur für das
offene Fenster. Danach das Aktivieren wiederholen:

```powershell
Set-ExecutionPolicy -Scope Process RemoteSigned
```

Der Befehl `karten` steht zur Verfügung, solange die virtuelle Umgebung aktiviert ist. In einem neuen
Terminal muss sie erneut aktiviert werden.

## Ausprobieren

Im Ordner [beispiele](beispiele) liegt ein [Stapel mit Git-Begriffen](beispiele/git-begriffe.md). Im
Hauptordner des Repositorys:

```powershell
karten status --ordner beispiele
karten lernen --ordner beispiele
```

## Karten schreiben

Karten stehen in gewöhnlichen Markdown-Dateien. Jede Überschrift der Ebene `##` ist eine Frage, der
Text darunter die Antwort:

```markdown
# Git-Begriffe

Dieser Text steht vor der ersten Karte und wird ignoriert.

## Was ist ein Commit?

Ein gespeicherter Stand des Projekts.

## Was ist HEAD?

Der Verweis auf den aktuell ausgecheckten Stand.
```

- Antworten dürfen mehrere Zeilen, Listen, Codeblöcke und Überschriften ab Ebene `###` enthalten. Ein
  `##` in einem Codeblock beginnt keine Karte.
- Mit Überschriften der Ebene `#` lässt sich eine Datei in Kapitel gliedern. Eine solche Überschrift
  beendet die Karte davor, und der Text bis zum nächsten `##` wird ignoriert.
- Zeilen wie `# Kommentar` gehören deshalb in einen Codeblock. Sonst gelten sie als Überschrift, und der
  Rest der Antwort fehlt ohne Meldung.
- Jede `.md`-Datei direkt im Kartenordner ist ein Stapel und heißt wie die Datei ohne Endung.
  `README.md` und Unterordner zählen nicht.
- Steuerzeichen in Karten und Dateinamen, zum Beispiel für farbige Schrift, zeigt das Programm als `�` an.
  Zeilenumbrüche und Tabulatoren bleiben erhalten.
- Das Programm verändert die Kartendateien nie.

Fehlerhafte Karten meldet das Programm mit Datei, Zeile und Grund und überspringt sie, die übrigen
lassen sich lernen. Als Fehler gelten eine leere Frage, eine fehlende Antwort und eine doppelte Frage im
selben Stapel (die erste zählt). Auch eine Datei, die nicht lesbar oder kein UTF-8 ist, wird gemeldet
und übersprungen.

## Benutzung

Beide Befehle verwenden den aktuellen Ordner als Kartenordner, mit `--ordner PFAD` einen anderen.

### `karten lernen [Stapel]`

Fragt erst die fälligen, dann die neuen Karten ab, ohne Angabe aus allen Stapeln. Ein Name beschränkt
die Sitzung auf einen Stapel, zum Beispiel `karten lernen git-begriffe --ordner beispiele`. Namen mit
Leerzeichen gehören in Anführungszeichen.

Frage lesen, mit Enter aufdecken, dann mit einer Ziffer und Enter bewerten:

| Ziffer | Bewertung | Bedeutung |
|---|---|---|
| `1` | Nochmal | nicht gewusst |
| `2` | Schwer | mit Mühe gewusst |
| `3` | Gut | gewusst |
| `4` | Einfach | mühelos gewusst |

`q` oder Strg+C beendet die Sitzung an jeder Stelle, die abgegebenen Bewertungen bleiben gespeichert.

- **Nochmal:** Die Karte kommt am Ende der Sitzung wieder, bis du sie weißt. Für die Planung zählt nur
  die erste Bewertung, die Karte ist also am nächsten Tag fällig.
- **Wachsende Abstände:** Gewusste Karten kommen immer seltener, schwere häufiger als einfache. Wer
  eine Karte jedes Mal mit Gut bewertet, sieht sie in Abständen von 1, 6, 15 und 38 Tagen. Die
  Berechnung folgt dem Verfahren SM-2.
- **Neue Karten:** Pro Tag kommen höchstens 20 dran, über alle Stapel zusammen. Fällige Karten sind
  nicht begrenzt.

### `karten status`

Zeigt je Stapel und insgesamt, wie viele Karten fällig, neu und vorhanden sind.

### Lernstand

Der Lernstand liegt in der Datei `.lernstand.json` im Kartenordner. Lass sie weg, wenn du den Ordner
weitergibst. Ohne sie sind alle Karten neu. Ist sie beschädigt, bricht das Programm mit einer Meldung
ab und lässt sie unverändert.

Eine Karte wird an Stapel und Frage erkannt. Die Antwort darfst du jederzeit verbessern, mit geänderter
Frage oder umbenannter Datei gilt die Karte als neu.

## Entwicklung

Statt `python -m pip install .` diesen Befehl verwenden. Er installiert auch die Prüfwerkzeuge, und
Änderungen am Code wirken sofort:

```powershell
python -m pip install -r requirements.txt
```

`python pruefen.py` führt alle Prüfungen aus: Linting, Formatierung, Typprüfung und Tests. Dieselben
Prüfungen laufen auf GitHub bei jedem Pull Request.

Für ein neues Release in einem Pull Request `version` in `pyproject.toml` erhöhen. Nach dem Merge
veröffentlicht GitHub das Paket automatisch. Den Ablauf des Projekts beschreibt
[docs/ablauf.md](docs/ablauf.md).

## Lizenz

[MIT](LICENSE): Nutzen, Ändern und Weitergeben sind erlaubt, solange Urheberhinweis und Lizenztext
erhalten bleiben.

Die Skills in `.claude/skills/` stammen von [Matt Pocock](https://github.com/mattpocock/skills) und stehen
unter seiner [MIT-Lizenz](.claude/skills/LICENSE-mattpocock-skills).
