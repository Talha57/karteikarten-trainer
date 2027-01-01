# karteikarten-trainer

Terminalprogramm in Python, das Lernkarten aus Markdown-Dateien abfragt und per Spaced
Repetition plant. Zugleich Übungsprojekt für einen vollständigen Agentic-Engineering-Ablauf.

@MEMORY.md

## Befehle

Alle mit dem Python aus `.venv` ausführen (`.venv\Scripts\python`).

- Einrichten: `python -m pip install -r requirements.txt`
- Alle Prüfungen: `python pruefen.py`. Vor jedem Commit ausführen, die CI nutzt dasselbe Skript.
- Formatierung und einfache Linting-Fehler beheben: `python -m ruff format .` und
  `python -m ruff check --fix .`

## Regeln

- Das GitHub-Repository ist öffentlich: nichts Vertrauliches oder Persönliches einchecken.
- Commits nur mit der GitHub-Noreply-Adresse. Sie steht in der lokalen Git-Konfiguration und muss
  nach einem neuen Klonen wieder gesetzt werden (`git config user.email`).
- Den Merge nach `main` gibt immer der Nutzer frei, nie ein Agent.
- `main` ist durch das GitHub-Ruleset „Protection“ geschützt: Änderungen nur über einen Branch und
  Pull Request mit grüner CI, auch reine Dokumentation.
- Alle Schritte stehen als Checkliste in `docs/ablauf.md`: vor der Arbeit den nächsten offenen
  Schritt nachlesen, Erledigtes dort abhaken.

## Stolperfallen

- Die Pflicht-Checks im Ruleset heißen wie die CI-Jobs, z. B. `pruefen (3.14)`. Wer den Job oder die
  Python-Versionen in `ci.yml` ändert, muss das Ruleset anpassen. Sonst wartet jeder Pull Request
  auf einen Check, der nie kommt, oder ein neuer Job ist keine Pflicht.
- Matts Review-Skill heißt auf diesem Rechner `matt-code-review`. Seine Skills `implement` und
  `implement-spec` rufen `code-review` auf und landen damit beim eingebauten Skill. Der prüft auf
  Fehler, aber nicht gezielt gegen die Spec. Deshalb zusätzlich `matt-code-review` ausführen.

## Agent skills

### Issue tracker

Spec und Tickets liegen als GitHub Issues in `Talha57/karteikarten-trainer`, Zugriff über `gh`.
Siehe `docs/agents/issue-tracker.md`.

### Triage labels

Die fünf Standard-Labels mit unveränderten Namen. Siehe `docs/agents/triage-labels.md`.

### Domain docs

Single-context: ein `GLOSSARY.md` im Hauptordner und ADRs in `docs/adr/`.
Siehe `docs/agents/domain.md`.
