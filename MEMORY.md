# Gedächtnis

## Aktueller Stand (2027-01-01)

Projektgerüst und öffentliches GitHub-Repository existieren. Die Anforderungen sind im
Interview (`/grill-with-docs`) geklärt, Ergebnisse stehen in `GLOSSARY.md` und `docs/adr/`. Als
Nächstes folgt die Spec (`/to-spec`). Es gibt noch keinen Code. Alle Schritte und ihr Stand: `docs/ablauf.md`.

Der Nutzer hat ein Claude-Abo, aber keinen API-Schlüssel. Für Claude in GitHub Actions ist das
Abo-Token vorgesehen: `claude setup-token`, GitHub-Secret `CLAUDE_CODE_OAUTH_TOKEN`
(Quelle: `docs/setup.md` in `anthropics/claude-code-action`). Erst für die zweite Runde nötig.

Das Repository bleibt bewusst öffentlich (Nutzerentscheid 2027-01-01): Der Branch-Schutz für `main`
ist im kostenlosen GitHub-Plan nur bei öffentlichen Repositorys verfügbar. Für Actions und die
Claude-GitHub-App wäre es nicht nötig. Folge: In Runde 2 müssen die Auslöser der Agents gegen
Fremde abgesichert sein.

Das Programm dient vor allem dem Üben des Ablaufs, nicht dem Lernen mit Karten (Nutzerentscheid
2027-01-01). Im Zweifel die kleinere Lösung wählen.

Umfang der ersten Version: fällige Karten lernen, Übersicht der fälligen Karten je Stapel,
verständliche Meldungen bei fehlerhaften Kartendateien. Ein Nutzer, ein Rechner, keine
Synchronisierung. Nicht dabei: Karten im Programm bearbeiten, Statistiken, Anki-Import, Bilder,
KI-generierte Karten, Tags, verschachtelte Stapel. Eine kleine Erweiterung wird Aufgabe für Runde 2.

Bedienung: Programmname `karten`, Befehle `karten lernen [Stapel]` und `karten status`. Ausgaben und
Namen im Code sind deutsch und folgen `GLOSSARY.md`.

Details für die Spec, nach deren Erstellung hier löschen:
- Kartenordner per `--ordner`, sonst aktueller Ordner. Stapel sind alle `.md`-Dateien direkt darin,
  ohne Unterordner und `README.md`. Der Stapel heißt wie die Datei ohne Endung. Bei unbekanntem
  Stapelnamen die vorhandenen auflisten.
- `karten lernen`: zeigt Stapel, Frage und verbleibende Karten. Enter deckt auf, `1` bis `4` plus Enter
  bewertet (Nochmal, Schwer, Gut, Einfach), `q` beendet jederzeit, ungültige Eingabe: erneut fragen.
  Markdown wird als reiner Text gezeigt. Beim Abbruch entfallen ausstehende Nochmal-Wiederholungen.
- `karten status`: je Stapel fällige, neue und alle Karten, darunter eine Summe. Neue ohne Tagesgrenze.
- Fehler in Kartendateien: `##` ohne Text, Karte ohne Antwort, doppelte Frage im selben Stapel (die
  erste zählt), Datei kein UTF-8.
- Ins Repository kommen ein Beispielstapel zu Git-Begriffen unter `beispiele/` und die `LICENSE` (MIT).
