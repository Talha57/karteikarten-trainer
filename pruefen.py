"""Führt alle automatischen Prüfungen aus: ``python pruefen.py``.

Die CI ruft dasselbe Skript auf. So kann lokal nichts anderes geprüft werden als auf GitHub.

Ablauf: Alle Prüfungen laufen nacheinander, auch wenn eine fehlschlägt. So zeigt ein Durchlauf
sämtliche Probleme. Der Exit-Code ist 1, sobald eine Prüfung fehlschlägt, sonst 0. Daran erkennt
die CI, ob sie grün oder rot wird.
"""

import subprocess
import sys

# Name der Prüfung und Argumente für "python -m ...".
PRUEFUNGEN = [
    ("Linting", ["ruff", "check", "."]),
    # --check meldet falsch formatierte Dateien nur, ohne sie zu ändern.
    ("Formatierung", ["ruff", "format", "--check", "."]),
    ("Typprüfung", ["mypy"]),
    ("Tests", ["pytest"]),
]


def main() -> int:
    """Startet jede Prüfung und gibt den Exit-Code für das ganze Skript zurück."""
    fehlgeschlagen = []
    for name, argumente in PRUEFUNGEN:
        # flush=True: Die Überschrift soll vor der Ausgabe des gestarteten Werkzeugs erscheinen.
        print(f"\n== {name} ==", flush=True)
        # sys.executable ist das laufende Python. Damit stammen alle Werkzeuge aus derselben
        # virtuellen Umgebung.
        if subprocess.run([sys.executable, "-m", *argumente]).returncode != 0:
            fehlgeschlagen.append(name)

    if fehlgeschlagen:
        print(f"\nFehlgeschlagen: {', '.join(fehlgeschlagen)}")
        return 1
    print("\nAlle Prüfungen bestanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
