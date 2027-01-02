# Gedächtnis

## Aktueller Stand (2027-01-02)

Runde 1 ist abgeschlossen, Version 0.1.0 veröffentlicht. Runde 2 läuft, Schritte und Stand
stehen in `docs/ablauf.md`. #26 hat der Agent im ersten Lauf von „Umsetzen“ erledigt (4 Minuten, 22 Schritte).
#25 ist der erste Durchlauf mit dem Workflow „Review“, der Auftrag steht im Kommentar.
Die Spec der ersten Version ist Issue #3.

## Entscheidungen des Nutzers (2027-01-01)

- Das Programm dient vor allem dem Üben des Ablaufs, nicht dem Lernen mit Karten. Im Zweifel die
  kleinere Lösung wählen.
- Das Repository bleibt öffentlich, weil der Branch-Schutz im kostenlosen GitHub-Plan nur dort
  verfügbar ist. Folge: In Runde 2 müssen die Auslöser der Agents gegen Fremde abgesichert sein.
- Claude in GitHub Actions nutzt das Token aus dem Claude-Abo, einen API-Schlüssel gibt es nicht:
  `claude setup-token`, GitHub-Secret `CLAUDE_CODE_OAUTH_TOKEN` (Quelle: `docs/setup.md` in
  `anthropics/claude-code-action`).

## Erfahrungen

- Gleichzeitig umgesetzte Tickets, die dieselben Stellen ändern, ergeben beim Zusammenführen Konflikte
  (#8 bis #11). Solche Tickets besser nacheinander umsetzen.
