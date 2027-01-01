# Gedächtnis

## Aktueller Stand (2027-01-01)

Projektgerüst und öffentliches GitHub-Repository existieren. Anforderungen sind noch nicht
erhoben, es gibt keinen Code. Alle Schritte und ihr Stand: `docs/ablauf.md`.

Der Nutzer hat ein Claude-Abo, aber keinen API-Schlüssel. Für Claude in GitHub Actions ist das
Abo-Token vorgesehen: `claude setup-token`, GitHub-Secret `CLAUDE_CODE_OAUTH_TOKEN`
(Quelle: `docs/setup.md` in `anthropics/claude-code-action`). Erst für die zweite Runde nötig.

Das Repository bleibt bewusst öffentlich (Nutzerentscheid 2027-01-01): Der Branch-Schutz für `main`
ist im kostenlosen GitHub-Plan nur bei öffentlichen Repositorys verfügbar. Für Actions und die
Claude-GitHub-App wäre es nicht nötig. Folge: In Runde 2 müssen die Auslöser der Agents gegen
Fremde abgesichert sein.
