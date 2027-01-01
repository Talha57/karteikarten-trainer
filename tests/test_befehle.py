"""Tests des ganzen Programms über den installierten Befehl ``karten``."""

import os
import subprocess
import sysconfig
from pathlib import Path

import pytest

# In diesem Ordner legt pip Befehle ab (Scripts unter Windows, sonst bin). Der volle Pfad stellt
# sicher, dass der Befehl aus der Umgebung stammt, in der die Tests laufen.
BEFEHL = Path(sysconfig.get_path("scripts")) / "karten"


# parametrize führt den Test einmal je Eintrag aus: ohne Argumente und mit --help.
@pytest.mark.parametrize("argumente", [[], ["--help"]])
def test_karten_zeigt_hilfe(argumente: list[str]) -> None:
    """Der installierte Befehl startet, zeigt die Hilfe und endet mit Exit-Code 0."""
    ergebnis = subprocess.run([BEFEHL, *argumente], capture_output=True, text=True, timeout=30)

    assert ergebnis.returncode == 0, ergebnis.stderr
    assert "Aufruf: karten" in ergebnis.stdout


def test_nicht_darstellbare_zeichen_brechen_die_ausgabe_nicht_ab(tmp_path: Path) -> None:
    """Kennt die Zeichenkodierung der Ausgabe ein Zeichen nicht, erscheint ein Ersatzzeichen.

    Das betrifft umgeleitete Ausgaben unter Windows mit Python 3.14. Nur ein eigener Prozess hat
    eine echte Ausgabe mit eigener Kodierung, deshalb läuft hier der installierte Befehl.
    """
    (tmp_path / "日本.md").write_text("## Frage?\nAntwort.\n", encoding="utf-8")
    # Erzwingt auf jedem System die westeuropäische Windows-Kodierung, die kein 日 kennt.
    umgebung = os.environ | {"PYTHONIOENCODING": "cp1252"}

    ergebnis = subprocess.run(
        [BEFEHL, "status", "--ordner", tmp_path],
        capture_output=True,
        encoding="cp1252",
        env=umgebung,
        timeout=30,
    )

    assert ergebnis.returncode == 0, ergebnis.stderr
    assert "??" in ergebnis.stdout
