# Der Agent startet per Label und liest nur Texte des Besitzers

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** In Runde 2 setzt Claude Issues auf einem GitHub-Runner um. Das Repository ist öffentlich: Jeder
kann Issues anlegen und kommentieren, und das Token der Claude-App darf Branches und Pull Requests
schreiben. Die Claude-Action prüft, wer einen Lauf auslöst, filtert fremde Kommentare aber nicht heraus.

**Entscheidung:**

- Das eigene Label `agent-umsetzen` startet den Workflow, und nur, wenn der Besitzer es setzt.
- Der Workflow gibt Claude nur die Texte des Besitzers aus dem Issue. Ohne „Agent Brief“ bricht er ab.
- Grenzen: 45 Minuten, 150 Schritte, zwei Durchgänge beim eigenen Review, ein Lauf gleichzeitig.
- Die Claude-Action ist auf einen Commit festgelegt, weil sie das Claude-Token bekommt.

**Verworfen:** Das vorhandene Label `ready-for-agent` als Auslöser (es heißt nur „fertig beschrieben“, das
Einordnen von Issues würde sofort Läufe starten), `@claude` in Kommentaren (leicht versehentlich ausgelöst)
und `@v1` statt eines Commits (fremde Änderungen kämen ungeprüft an).

**Folgen:** Neue Versionen der Action müssen von Hand eingetragen werden. Das Verbot zu mergen gilt für den
Befehl `gh pr merge` und steht im Auftrag. Technisch erzwungen ist es nicht, weil das Ruleset keine
Freigabe verlangt: Eine Freigabe-Pflicht würde auch eigene Pull Requests des Nutzers blockieren.
