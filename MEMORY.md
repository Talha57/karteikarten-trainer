# Gedächtnis

## Aktueller Stand (2027-01-01)

Runde 1 ist abgeschlossen, Version 0.1.0 veröffentlicht. Als Nächstes folgt Runde 2, Schritte und Stand
stehen in `docs/ablauf.md`. Ihre Aufgaben sind #25 und #26, beide mit fertigem Auftrag für einen Agent
im Kommentar. Die Spec der ersten Version ist Issue #3.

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
