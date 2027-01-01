# Gedächtnis

## Aktueller Stand (2027-01-01)

Projektgerüst und öffentliches GitHub-Repository existieren. Die Anforderungen sind im
Interview (`/grill-with-docs`) geklärt, Ergebnisse stehen in `GLOSSARY.md` und `docs/adr/`. Die
Spec ist Issue #3, die Tickets sind #4 bis #12. #4 und #6 sind umgesetzt:
Lernen und Lernstand funktionieren, der Abstand ist noch fest ein Tag. Alle Schritte und ihr Stand: `docs/ablauf.md`.

Tickets der Nummer nach umsetzen, obwohl #7 bis #12 nur von #6 abhängen: Sie ändern ähnliche
Stellen im Code, parallele Branches kämen sich in die Quere.

Der Nutzer hat ein Claude-Abo, aber keinen API-Schlüssel. Für Claude in GitHub Actions ist das
Abo-Token vorgesehen: `claude setup-token`, GitHub-Secret `CLAUDE_CODE_OAUTH_TOKEN`
(Quelle: `docs/setup.md` in `anthropics/claude-code-action`). Erst für die zweite Runde nötig.

Das Repository bleibt bewusst öffentlich (Nutzerentscheid 2027-01-01): Der Branch-Schutz für `main`
ist im kostenlosen GitHub-Plan nur bei öffentlichen Repositorys verfügbar. Für Actions und die
Claude-GitHub-App wäre es nicht nötig. Folge: In Runde 2 müssen die Auslöser der Agents gegen
Fremde abgesichert sein.

Das Programm dient vor allem dem Üben des Ablaufs, nicht dem Lernen mit Karten (Nutzerentscheid
2027-01-01). Im Zweifel die kleinere Lösung wählen.

Umfang, Bedienung und Nahtstellen für die Tests stehen in der Spec. Eine kleine Erweiterung aus deren
Liste „Out of Scope“ wird Aufgabe für Runde 2.
