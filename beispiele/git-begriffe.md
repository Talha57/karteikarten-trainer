# Git-Begriffe

Ein Beispielstapel zum Ausprobieren. Dieser Text steht vor der ersten Karte und wird nicht abgefragt.

## Was ist ein Repository?

Die Ablage eines Projekts mit allen gespeicherten Ständen. Lokal liegt sie im Unterordner `.git`
des Projektordners.

## Was ist ein Commit?

Ein gespeicherter Stand des gesamten Projekts. Zu ihm gehören:

- eine Nachricht, die die Änderung beschreibt
- Autor und Zeitpunkt
- ein Verweis auf den vorherigen Commit (beim ersten fehlt er, bei einem Merge sind es mehrere)

Erkennbar ist er an einem Hash, der aus seinem Inhalt berechnet wird.

## Was ist der Staging-Bereich?

Die Zwischenstufe zwischen Arbeitsordner und Commit. `git add` merkt dort Änderungen vor, und
`git commit` speichert genau diese vorgemerkten Änderungen.

## Wie speicherst du nur eine bestimmte Datei in einem Commit?

Erst die Datei vormerken, dann den Commit anlegen:

```bash
## Nur diese Datei vormerken
git add notizen.md
git commit -m "Notizen ergänzen"
```

Das gilt, solange keine anderen Änderungen vorgemerkt sind. `git status` zeigt es an.

## Was ist ein Branch?

Ein beweglicher Zeiger auf einen Commit. Mit jedem neuen Commit auf dem Branch rückt er weiter. So
lassen sich Änderungen getrennt vom Hauptzweig entwickeln.

## Was ist HEAD?

Der Verweis auf den aktuell ausgecheckten Stand. Normalerweise zeigt er auf einen Branch. Zeigt er
direkt auf einen Commit, heißt das „detached HEAD“.

## Wie legst du einen neuen Branch an und wechselst sofort dorthin?

```bash
git switch -c mein-branch
```

Die ältere Schreibweise ist `git checkout -b mein-branch`.

## Was macht ein Merge?

Er führt die Änderungen eines anderen Branches in den aktuellen zusammen. Haben sich beide
weiterentwickelt, entsteht ein Merge-Commit mit zwei Vorgängern. Sonst genügt ein „Fast-Forward“:
Git rückt nur den Zeiger des Branches vor.

## Wann entsteht ein Merge-Konflikt?

Wenn Git zwei Änderungen nicht selbst zusammenführen kann, meist weil beide Seiten dieselben Zeilen
verschieden geändert haben. Du löst ihn in drei Schritten:

1. Die markierten Stellen in den Dateien bereinigen.
2. Die Dateien mit `git add` als gelöst vormerken.
3. Den Merge mit `git commit` abschließen.

## Was macht ein Rebase?

Er setzt die Commits eines Branches auf einen anderen Ausgangspunkt. Dabei entstehen neue Commits mit
neuen Hashes. Deshalb solltest du Commits, mit denen schon andere arbeiten, nicht per Rebase
verschieben.

## Was ist der Unterschied zwischen git fetch und git pull?

- `git fetch` lädt neue Commits vom entfernten Repository, ohne deinen Branch zu ändern.
- `git pull` führt erst `git fetch` aus und übernimmt die Änderungen dann in den aktuellen Branch, je
  nach Einstellung per Merge oder Rebase.

## Was ist ein Remote?

Ein unter einem kurzen Namen gespeichertes anderes Repository, meist auf einem Server wie GitHub.
Nach `git clone` heißt es `origin`.

## Was bewirkt die Datei .gitignore?

Sie nennt Muster für Dateien, die Git nicht zum Hinzufügen vorschlagen soll, zum Beispiel Caches. Auf
Dateien, die Git bereits verfolgt, hat sie keine Wirkung.
