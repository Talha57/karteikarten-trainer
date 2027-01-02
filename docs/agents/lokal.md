# Arbeit auf dem Rechner des Nutzers

Stolperfallen, die auf dem GitHub-Runner nicht vorkommen.

- Jeder Git-Worktree braucht eine eigene `.venv`. Mit der aus dem Hauptordner prüfen die Tests den Code
  von dort, weil das Projekt „editable“ installiert ist.
- Windows kann die `karten.exe` in einer neuen `.venv` sperren („WinError 4551“). Dann scheitern die
  Tests in `tests/test_befehle.py`. Die Sperre nicht umgehen, sondern im Hauptordner oder in der CI prüfen.
- Aufeinander aufbauende Pull Requests einzeln von unten nach oben mergen, mit Merge-Commit statt Squash.
  GitHub löscht den Branch nach dem Merge selbst (Repository-Einstellung). Vor dem nächsten Merge prüfen,
  dass dessen Ziel auf `main` umgestellt ist.
- Matts Review-Skill heißt auf diesem Rechner `matt-code-review`. Seine Skills `implement` und
  `implement-spec` rufen `code-review` auf und landen damit beim eingebauten Skill. Der prüft auf
  Fehler, aber nicht gezielt gegen die Spec. Deshalb zusätzlich `matt-code-review` ausführen.
