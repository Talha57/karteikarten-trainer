# Ein Prüfskript für lokal und CI

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Linting, Formatierung, Typprüfung und Tests sollen lokal mit einem Befehl und bei jedem
Pull Request in der CI laufen.

**Entscheidung:** `pruefen.py` führt alle Prüfungen aus, und die CI ruft genau dieses Skript auf. Die
Liste der Prüfungen steht damit nur an einer Stelle. Python läuft auf jedem System, das das
Projekt ohnehin braucht.

**Verworfen:** Ein eigener CI-Schritt je Prüfung (auf GitHub übersichtlicher, aber die Liste stünde
doppelt da), `make` (fehlt unter Windows) sowie `nox` und `pre-commit` (weitere Abhängigkeiten).

**Folgen:** GitHub zeigt alle Prüfungen als einen Schritt. Welche fehlschlug, steht im Log.
