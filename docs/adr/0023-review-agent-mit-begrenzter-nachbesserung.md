# Ein Review-Agent mit Leserechten und begrenzter Nachbesserung

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** Der Agent aus ADR 0021 prüft seine Arbeit nur selbst. Ein zweiter Agent ohne dessen Vorwissen soll
den Pull Request mit dem Auftrag vergleichen, und wichtige Befunde sollen ohne den Nutzer behoben werden. Zwei
Agents, die sich gegenseitig auslösen, können endlos weiterlaufen.

**Entscheidung:** Ein eigener Workflow läuft bei jedem Push auf einen Pull Request des Agents, mit drei Jobs:

- `pruefen`: Claude liest Änderung und Auftrag und antwortet in fester Form (JSON). Der Job hat nur Leserechte.
- `melden`: schreibt den Kommentar und zählt die Runden, ohne Claude.
- `nachbessern`: behebt wichtige Befunde und eine rote CI. Der Push startet die nächste Runde.

Höchstens zwei Nachbesserungen. Bleibt danach etwas Wichtiges offen, wird der Workflow rot. Das Review ist kein
Pflicht-Check: Der Nutzer darf auch trotz Befunden mergen.

**Verworfen:** Review und Nachbesserung als weitere Schritte in „Umsetzen“ (die CI unter Windows wäre nicht
beteiligt, und am Pull Request stünde kein Ergebnis je Runde), ein Job für Review und Kommentar (Claude
bekäme Schreibrechte) und Nachbesserung ohne Grenze.

**Folgen:** Ein Ticket startet bis zu sechs Agents und verbraucht entsprechend viel vom Claude-Abo. Der Schritt
„Auftrag holen“ steht in beiden Workflows, damit der Agent ihn nicht ändern kann. Beim Nachbessern darf Claude
Code aus dem Pull Request ausführen, obwohl ein Bot ihn geöffnet hat. Die Bedingung am Job lässt dafür nur
Pull Requests des eigenen Agents zu.
