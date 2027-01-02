# Gedächtnis

## Aktueller Stand (2027-01-02)

Runde 1 endete mit Version 0.1.0, Runde 2 mit 0.2.0. Darin sind #25 und #26, beide vom Agent auf GitHub
umgesetzt. Offen ist `/retro` zum Vergleich der Runden. Die Spec der ersten Version ist Issue #3.

Themen für die Retro:

- Der Job `nachbessern` in `review.yml` ist noch nie gelaufen, weil kein Review etwas Wichtiges fand.
- Dem Review-Agent wurden im ersten Lauf 8 Befehle verweigert. Welche, zeigt das Log nicht.
- Das zweite Review fand einen kleinen Fehler, den das erste am selben Code übersehen hatte.
- Rechnerische Kosten je Lauf: Umsetzen 0,88 $ (#26) und 1,17 $ (#25), Review 0,85 $.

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
- Das Label `agent-umsetzen` erst setzen, wenn alles andere gemergt ist. Der Agent arbeitet mit dem Stand
  von `main` beim Setzen. Bei #25 vergab er deshalb eine ADR-Nummer doppelt, und das Review bemerkte es nicht.
