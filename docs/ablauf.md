# Ablauf und Checkliste

Alle Schritte des Projekts in Reihenfolge. Erledigtes wird hier abgehakt.

**Wer startet was:** Mit (N) markierte Skills kann nur der Nutzer per Slash-Befehl starten.
Die übrigen kann auch Claude selbst aufrufen.

## Vorbereitung

- [x] Projektordner, Git und Grunddateien anlegen
- [x] GitHub-Noreply-Adresse für dieses Projekt einstellen
- [x] Erster Commit und öffentliches GitHub-Repository
- [x] Auf GitHub unter *Settings → Emails* „Keep my email addresses private“ aktivieren (Nutzer)
- [x] `/setup-matt-pocock-skills` (N): Issue-Tracker, Labels und Ablage der Dokumente festlegen

## Runde 1: gemeinsam, Claude läuft auf dem eigenen Rechner

### Planen (eine Sitzung, ohne `/clear` dazwischen)

- [ ] `/grill-with-docs` (N): Interview, daraus entstehen Glossar und ADRs
- [ ] `/to-spec` (N): Spec als GitHub-Issue
- [ ] `/to-tickets` (N): Spec in kleine, einzeln prüfbare Tickets aufteilen

### Automatische Prüfungen

- [ ] CI mit GitHub Actions: Tests, Linting und Typprüfung bei jedem Pull Request
- [ ] Branch-Schutz für `main`: Merge nur über Pull Request mit grüner CI

### Umsetzen (je Ticket wiederholen, jeweils in frischer Sitzung)

- [ ] Eigenen Branch anlegen, dann `/implement` (N): Umsetzung mit Tests zuerst (`tdd`)
- [ ] `/run`: Programm wirklich starten und gegen die Akzeptanzkriterien prüfen
- [ ] `/matt-code-review`: Abgleich mit Spec und Projektstandards
- [ ] `/code-review`: gezielte Fehlersuche
- [ ] Pull Request öffnen, Beschreibung mit `/pr`
- [ ] Bei Bedarf `/steward` (N): beobachtet den Pull Request, behebt CI-Fehler, mergt nicht
- [ ] Merge durch den Nutzer

### Abschließen

- [ ] `/security-review`: Sicherheitsprüfung vor dem Release, auf einem Branch mit offenen Änderungen
- [ ] Release mit GitHub Actions: Version, Changelog, fertiges Paket
- [ ] `/retro` (N): Was verbessern wir vor Runde 2?

## Runde 2: automatisiert, Claude läuft auf einem Server von GitHub

### Einrichten

- [ ] Claude-GitHub-App für dieses Repository installieren (Nutzer)
- [ ] `claude setup-token` ausführen und als Secret `CLAUDE_CODE_OAUTH_TOKEN` hinterlegen (Nutzer)
- [ ] Benötigte Skills ins Repository nach `.claude/skills/` kopieren, mindestens `tdd`, `codebase-design`,
      `matt-code-review` und `pr`: Der Runner kennt nur, was im Repository liegt. Lizenzhinweis von
      Matt Pocock mit ablegen, weil das Repository öffentlich ist
- [ ] Nötige Regeln aus der globalen `CLAUDE.md` in die `CLAUDE.md` des Projekts übernehmen, ohne
      Persönliches. Auch der Schutz-Hook fehlt auf dem Runner: entscheiden, ob er gebraucht wird
- [ ] Workflow „Umsetzen“: startet bei einem bestimmten Label am Issue und öffnet einen Pull Request
- [ ] Workflow „Review“: zweiter Agent vergleicht den Pull Request mit der Spec
- [ ] Grenzen setzen: Zeitlimit, Höchstzahl an Schritten und Nachbesserungen, minimale Rechte
- [ ] Sicherstellen, dass nur der Nutzer die Agents auslösen kann

### Durchführen

- [ ] Issue für eine kleine Erweiterung schreiben und mit dem Label versehen
- [ ] Agent setzt um, CI und Review-Agent prüfen, Agent bessert bei Fehlern nach
- [ ] Merge durch den Nutzer, danach automatisches Release
- [ ] `/retro` (N): Runde 1 und Runde 2 vergleichen
