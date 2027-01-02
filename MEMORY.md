# Gedächtnis

## Aktueller Stand (2027-01-02)

Runde 1 endete mit Version 0.1.0, Runde 2 mit 0.2.0. Darin sind #25 und #26, beide vom Agent auf GitHub
umgesetzt. Die Spec der ersten Version ist Issue #3. Die Schritte in
`docs/ablauf.md` sind erledigt, offen ist dort nur das Lernen mit eigenen Karten (Nutzer).

Dem Review-Agent werden je Lauf etwa 4 bis 8 Befehle verweigert, meist Python-Aufrufe zum Ausprobieren. Das ist
so gewollt: Er hat nur Leserechte, und die Tests laufen in der CI.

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
- Ein Review beweist keine Fehlerfreiheit: Bei #33 fand das zweite einen kleinen Fehler, den das erste am
  selben Code übersehen hatte. Rechnerische Kosten je Lauf: Umsetzen etwa 1 $, Review etwa 0,80 $.
