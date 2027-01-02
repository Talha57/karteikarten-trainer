"""Führt alle automatischen Prüfungen aus: ``python pruefen.py``.

Die CI ruft dasselbe Skript auf. So kann lokal nichts anderes geprüft werden als auf GitHub.

Ablauf: Zuerst sucht das Skript selbst nach doppelt vergebenen ADR-Nummern, dann startet es die
Werkzeuge aus ``PRUEFUNGEN``. Alle Prüfungen laufen nacheinander, auch wenn eine fehlschlägt. So
zeigt ein Durchlauf sämtliche Probleme. Der Exit-Code ist 1, sobald eine Prüfung fehlschlägt, sonst
0. Daran erkennt die CI, ob sie grün oder rot wird.
"""

import subprocess
import sys
from collections import Counter
from pathlib import Path

# Name der Prüfung und Argumente für "python -m ...".
PRUEFUNGEN = [
    ("Linting", ["ruff", "check", "."]),
    # --check meldet falsch formatierte Dateien nur, ohne sie zu ändern.
    ("Formatierung", ["ruff", "format", "--check", "."]),
    ("Typprüfung", ["mypy"]),
    ("Tests", ["pytest"]),
]


def finde_doppelte_adrs(ordner: Path) -> list[str]:
    """Gibt jede ADR-Nummer zurück, die mehr als eine Datei im Ordner trägt.

    Das passiert, wenn zwei Branches gleichzeitig ein ADR anlegen. Git meldet keinen Konflikt, weil
    sich die Dateinamen unterscheiden. Die CI prüft einen Pull Request zusammen mit main und bemerkt
    es so.
    """
    # Ein ADR heißt "0023-titel.md". Die Nummer steht vor dem ersten Bindestrich.
    anzahl = Counter(datei.name.split("-")[0] for datei in ordner.glob("*.md"))
    return sorted(nummer for nummer, dateien in anzahl.items() if dateien > 1)


def main() -> int:
    """Startet jede Prüfung und gibt den Exit-Code für das ganze Skript zurück."""
    fehlgeschlagen = []

    print("\n== ADR-Nummern ==", flush=True)
    # Der Pfad geht vom Skript aus, damit der aktuelle Ordner keine Rolle spielt.
    if doppelte := finde_doppelte_adrs(Path(__file__).parent / "docs" / "adr"):
        print(f"Mehrfach vergeben in docs/adr: {', '.join(doppelte)}")
        fehlgeschlagen.append("ADR-Nummern")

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
