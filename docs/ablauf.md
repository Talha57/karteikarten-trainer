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
- [x] Übung GitHub Issues (Nutzer): auf der Webseite ein Übungs-Issue anlegen, Label setzen,
      kommentieren, schließen

## Runde 1: gemeinsam, Claude läuft auf dem eigenen Rechner

### Planen (eine Sitzung, ohne `/clear` dazwischen)

- [x] `/grill-with-docs` (N): Interview, daraus entstehen Glossar und ADRs
- [x] `/to-spec` (N): Spec als GitHub-Issue (#3)
- [x] `/to-tickets` (N): Spec in kleine, einzeln prüfbare Tickets aufteilen (#4 bis #12)
- [x] Übung: Spec und Tickets auf GitHub ansehen, mit Labels, Unter-Issues und Blockierungen

### Automatische Prüfungen

- [x] Minimalgerüst anlegen: installierbares `karten`, das nur seine Hilfe anzeigt, und ein Test dazu.
      Ohne Code hätte die CI nichts zu prüfen
- [x] CI mit GitHub Actions: Tests, Linting und Typprüfung bei jedem Pull Request
- [x] Dieselben Prüfungen lokal mit einem Befehl ausführbar machen und ihn in die `CLAUDE.md` eintragen
- [x] Übung: Workflow-Datei gemeinsam Zeile für Zeile durchgehen
- [x] Branch-Schutz für `main`: Merge nur über Pull Request mit grüner CI
- [x] Übung: Pull Request mit absichtlich fehlerhaftem Test öffnen, rote CI und gesperrten Merge
      ansehen, Log lesen, Fehler beheben, grüne CI abwarten

### Umsetzen (je Ticket wiederholen, jeweils in frischer Sitzung)

Nach #6 liefen die übrigen Tickets auf Wunsch des Nutzers gleichzeitig, je Ticket ein Agent. Den
Ablauf von `/implement` und die beiden Reviews bekamen die Agents als Auftrag. Statt `/code-review`
suchten die Review-Agents selbst nach Fehlern.

- [x] Eigenen Branch anlegen, dann `/implement` (N): Umsetzung mit Tests zuerst (`tdd`)
- [x] `/run`: Programm wirklich starten und gegen die Akzeptanzkriterien prüfen
- [x] `/matt-code-review`: Abgleich mit Spec und Projektstandards
- [x] `/code-review`: gezielte Fehlersuche
- [x] Befunde beheben und die Prüfungen wiederholen, bis nichts Wichtiges mehr offen ist
- [x] Pull Request öffnen, Beschreibung mit `/pr` und `Closes #<Ticket>`, damit der Merge das Ticket schließt
- [ ] Bei Bedarf `/steward` (N): beobachtet den Pull Request, behebt CI-Fehler, mergt nicht
- [x] Merge durch den Nutzer

### Abschließen

- [x] `/security-review`: Sicherheitsprüfung vor dem Release, auf einem Branch mit offenen Änderungen
- [x] Release mit GitHub Actions: Version, Changelog, fertiges Paket
- [ ] Programm selbst mit echten Karten benutzen, Fehler und Ideen als Issues notieren (Nutzer)
- [x] `/triage` (N): diese Issues prüfen und einordnen
- [x] `/retro` (N): Was verbessern wir vor Runde 2?

## Runde 2: automatisiert, Claude läuft auf einem Server von GitHub

### Einrichten

- [x] Claude-GitHub-App für dieses Repository installieren (Nutzer)
- [x] `claude setup-token` ausführen und als Secret `CLAUDE_CODE_OAUTH_TOKEN` hinterlegen (Nutzer)
- [x] Benötigte Skills ins Repository nach `.claude/skills/` kopieren, mindestens `tdd`, `codebase-design`,
      `matt-code-review` und `pr`: Der Runner kennt nur, was im Repository liegt. Lizenzhinweis von
      Matt Pocock mit ablegen, weil das Repository öffentlich ist
- [x] Nötige Regeln aus der globalen `CLAUDE.md` in die `CLAUDE.md` des Projekts übernehmen, ohne
      Persönliches. Auch der Schutz-Hook fehlt auf dem Runner: entscheiden, ob er gebraucht wird (nein, ADR 0020)
- [x] Workflow „Umsetzen“: startet bei einem bestimmten Label am Issue und öffnet einen Pull Request
- [x] Workflow „Review“: zweiter Agent vergleicht den Pull Request mit der Spec
- [x] Grenzen setzen: Zeitlimit, Höchstzahl an Schritten und Nachbesserungen, minimale Rechte
- [x] Sicherstellen, dass nur der Nutzer die Agents auslösen kann

### Durchführen

- [x] Issue für eine kleine Erweiterung schreiben und mit dem Label versehen
- [x] Agent setzt um, CI und Review-Agent prüfen, Agent bessert bei Fehlern nach (Nachbessern war nicht
      nötig und ist noch nicht erprobt)
- [x] Merge durch den Nutzer, danach automatisches Release
- [x] `/retro` (N): Runde 1 und Runde 2 vergleichen
- [x] Übung: im nächsten Pull Request des Agents absichtlich einen Fehler einbauen und dem Job
      `nachbessern` zusehen (#37: Review fand ihn, der Agent behob ihn mit zwei neuen Tests)
