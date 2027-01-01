# karteikarten-trainer

Terminalprogramm in Python, das Lernkarten aus Markdown-Dateien abfragt und per Spaced
Repetition plant. Zugleich Übungsprojekt für einen vollständigen Agentic-Engineering-Ablauf.

@MEMORY.md

## Regeln

- Das GitHub-Repository ist öffentlich: nichts Vertrauliches oder Persönliches einchecken.
- Commits nur mit der GitHub-Noreply-Adresse. Sie steht in der lokalen Git-Konfiguration und muss
  nach einem neuen Klonen wieder gesetzt werden (`git config user.email`).
- Den Merge nach `main` gibt immer der Nutzer frei, nie ein Agent.
- Alle Schritte stehen als Checkliste in `docs/ablauf.md`: vor der Arbeit den nächsten offenen
  Schritt nachlesen, Erledigtes dort abhaken.

## Stolperfallen

- Matts Review-Skill heißt auf diesem Rechner `matt-code-review`. Seine Skills `implement` und
  `implement-spec` rufen `code-review` auf und landen damit beim eingebauten Skill. Der prüft auf
  Fehler, aber nicht gezielt gegen die Spec. Deshalb zusätzlich `matt-code-review` ausführen.
