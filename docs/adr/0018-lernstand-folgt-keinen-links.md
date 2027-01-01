# Der Lernstand folgt keinen Links

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Kartenordner lassen sich weitergeben. Ein fremder Ordner könnte unter `.lernstand.json` oder
`.lernstand.json.tmp` einen Link auf eine Datei an anderer Stelle enthalten, zum Beispiel auf
`~/.bashrc`. Beim Speichern würde das Programm sie überschreiben, mit teilweise fremdem Inhalt.

**Entscheidung:** Das Programm schreibt nur im Kartenordner. Eine vorhandene temporäre Datei wird gelöscht und neu
angelegt, statt sie zu öffnen. Ist `.lernstand.json` ein Link, bricht das Programm mit einer Meldung ab.

**Verworfen:** Links zu folgen (bequem, wenn der Lernstand in einem anderen Ordner liegen soll, aber unsicher) und
ein zufälliger Name für die temporäre Datei (ebenso sicher, aber Reste nach einem Absturz blieben liegen).

**Folgen:** Wer den Lernstand woanders haben will, muss den ganzen Kartenordner dorthin legen. Ein Link auf den
Ordner selbst funktioniert weiterhin.
