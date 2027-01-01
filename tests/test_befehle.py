"""Tests des ganzen Programms über den installierten Befehl ``karten``."""

import subprocess
import sysconfig
from pathlib import Path

import pytest


# parametrize führt den Test einmal je Eintrag aus: ohne Argumente und mit --help.
@pytest.mark.parametrize("argumente", [[], ["--help"]])
def test_karten_zeigt_hilfe(argumente: list[str]) -> None:
    """Der installierte Befehl startet, zeigt die Hilfe und endet mit Exit-Code 0."""
    # In diesem Ordner legt pip Befehle ab (Scripts unter Windows, sonst bin). Der volle Pfad
    # stellt sicher, dass der Befehl aus der Umgebung stammt, in der die Tests laufen.
    befehl = Path(sysconfig.get_path("scripts")) / "karten"

    ergebnis = subprocess.run([befehl, *argumente], capture_output=True, text=True, timeout=30)

    assert ergebnis.returncode == 0, ergebnis.stderr
    assert "Benutzung: karten" in ergebnis.stdout
