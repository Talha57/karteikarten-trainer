# Paketbau mit setuptools, Code unter `src/`

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Der Befehl `karten` soll sich mit `pip` installieren lassen. Dafür braucht es ein
Werkzeug zum Paketbau, und die Entwicklungswerkzeuge müssen irgendwo stehen.

**Entscheidung:** `setuptools` baut das Paket, der Code liegt unter `src/karten`. So lässt sich das Paket
nicht versehentlich aus dem Hauptordner importieren, und die Tests prüfen das installierte Programm. Die
Entwicklungswerkzeuge stehen mit festen Versionen in `requirements.txt`, damit die CI nicht durch
neue Versionen von selbst rot wird.

**Verworfen:** `hatchling` (gleichwertig, hier ohne Vorteil) und `uv` (schneller, aber ein weiteres
Werkzeug, das zu lernen wäre).

**Folgen:** Das Projekt muss vor dem Testen installiert sein. Neue Versionen der Werkzeuge müssen von
Hand eingetragen werden.
