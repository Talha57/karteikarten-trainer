# Release beim Merge einer neuen Version

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Das Paket soll automatisch als GitHub-Release erscheinen (ADR 0010). Es muss festgelegt sein, was
ein Release auslöst, woher die Version kommt und wie der Changelog entsteht.

**Entscheidung:** Die Version steht nur in `pyproject.toml`. Gibt es nach einem Merge auf `main` zu ihr noch kein
Release, legt der Workflow Tag und Release an. Die Freigabe ist damit der Merge des Nutzers, auch in Runde 2.
Den Changelog erzeugt GitHub aus den Titeln der gemergten Pull Requests.

**Verworfen:** Ein von Hand gesetztes Tag (zusätzlicher Schritt, und Tag und Version könnten sich
widersprechen), ein Release bei jedem Merge (auch reine Dokumentation bekäme eine Version) und eine
gepflegte `CHANGELOG.md` (doppelte Arbeit neben den Pull Requests).

**Folgen:** Wer die Version erhöht, veröffentlicht mit dem Merge. Titel von Pull Requests müssen
verständlich sein, weil sie im Changelog stehen. Ein vergessenes Erhöhen fällt nicht auf.
