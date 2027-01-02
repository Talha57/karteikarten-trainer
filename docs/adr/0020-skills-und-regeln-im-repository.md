# Skills und Regeln für den Runner im Repository

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** In Runde 2 arbeitet Claude auf einem Server von GitHub (Runner). Dort fehlen die persönlichen
Skills, die globale `CLAUDE.md` und der Schutz-Hook vom Rechner des Nutzers. Vorhanden ist nur, was im
Repository liegt.

**Entscheidung:**

- Die Skills `tdd`, `codebase-design`, `matt-code-review` und `pr` liegen als Kopie in `.claude/skills/`,
  daneben die MIT-Lizenz von Matt Pocock. Die Texte bleiben unverändert, weggelassen sind nur die Dateien
  für Codex (`agents/openai.yaml`). Abweichungen für die Arbeit ohne Rückfragen stehen in der `CLAUDE.md`.
- Die nötigen globalen Regeln stehen in der `CLAUDE.md` des Projekts, ohne Persönliches.
- Der Schutz-Hook kommt nicht mit. Er schützt private Dateien, die es auf dem Runner nicht gibt, und fragt
  nach, wo niemand antworten kann. Auf dem Runner schützen stattdessen geringe Rechte, Zeitlimits und
  enge Auslöser in den Workflows.

**Verworfen:** Die Skills bei jedem Lauf aus dem Internet laden (fremde Änderungen kämen ungeprüft an)
und die Kopien anpassen (erschwert den Vergleich mit dem Original).

**Folgen:** Aktualisierte Skills müssen von Hand geprüft und neu kopiert werden. Auf dem Rechner des
Nutzers gibt es die vier Skills doppelt.
