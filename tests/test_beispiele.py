"""Tests für den mitgelieferten Beispielstapel über die Nahtstelle „das ganze Programm“.

Gearbeitet wird mit einer Kopie des Ordners ``beispiele``. Sonst läge nach jedem Testlauf ein
Lernstand im Projekt, und ein schon vorhandener würde das Ergebnis verfälschen.
"""

import shutil
from pathlib import Path

from conftest import Programm

# __file__ ist diese Testdatei. Ihr übernächster Oberordner ist der Hauptordner des Projekts.
BEISPIELE = Path(__file__).resolve().parent.parent / "beispiele"


def test_beispielstapel_laesst_sich_zaehlen_und_lernen(programm: Programm) -> None:
    """Übersicht und eine vollständige Sitzung laufen ohne Fehlermeldung."""
    # dirs_exist_ok: Den leeren Kartenordner hat die Fixture schon angelegt.
    # ignore_patterns lässt einen Lernstand weg, der beim eigenen Ausprobieren entstanden ist.
    shutil.copytree(
        BEISPIELE,
        programm.ordner,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".lernstand.json"),
    )

    vorher = programm.starte("status")
    # Die letzte Zeile ist die Summe: Name, fällige, neue und alle Karten.
    _, faellig, neu, gesamt = vorher.ausgabe.splitlines()[-1].split()
    # Jede Karte wird mit Enter aufgedeckt und mit 3 (Gut) bewertet.
    sitzung = programm.starte("lernen", eingabe="\n3\n" * int(gesamt))
    nachher = programm.starte("status")

    for ergebnis in (vorher, sitzung, nachher):
        assert ergebnis.exit_code == 0
        # Auf stderr stünden auch Hinweise auf fehlerhafte Karten.
        assert ergebnis.fehler == ""
    assert 10 <= int(gesamt) <= 15
    assert (faellig, neu) == ("0", gesamt)
    # Nach der Sitzung ist keine Karte mehr neu, also wurden wirklich alle abgefragt.
    assert nachher.ausgabe.splitlines()[-1].split() == ["Summe", "0", "0", gesamt]
