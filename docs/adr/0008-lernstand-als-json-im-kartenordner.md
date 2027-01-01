# Lernstand als JSON im Kartenordner

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Der Lernstand braucht ein Dateiformat und einen Speicherort.

**Entscheidung:** Er liegt als `.lernstand.json` im Kartenordner. JSON ist von Hand lesbar und bei einigen
tausend Karten schnell genug. Karten und Lernstand gehören sichtbar zusammen, und Tests können einen
temporären Ordner nutzen.

**Verworfen:** SQLite (lohnt sich erst bei größeren Mengen oder Auswertungen) und ein zentraler Ordner im
Benutzerprofil (der Lernstand wäre schwer auffindbar).

**Folgen:** Beim Weitergeben des Kartenordners muss der Nutzer die Datei weglassen.
