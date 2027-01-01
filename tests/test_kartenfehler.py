"""Tests für Meldungen zu fehlerhaften Kartendateien (ADR 0011) am ganzen Programm.

Meldungen stehen auf stderr (``ergebnis.fehler``), damit sie sich nicht mit der Übersicht mischen.
"""

import errno
from pathlib import Path

import pytest
from conftest import Ergebnis, Programm


def tabelle(ergebnis: Ergebnis) -> list[list[str]]:
    """Gibt die Zeilen der Übersicht ohne Kopf und Summe zurück."""
    return [zeile.split() for zeile in ergebnis.ausgabe.splitlines()[1:-1]]


@pytest.mark.parametrize("befehl", ["status", "lernen"])
def test_ueberschrift_ohne_text_wird_gemeldet(programm: Programm, befehl: str) -> None:
    """Beide Befehle nennen Datei, Zeile und Grund."""
    programm.schreibe("git.md", "# Git\n\n##\nText ohne Frage.\n\n## Frage A?\nAntwort A.\n")

    ergebnis = programm.starte(befehl, eingabe="q\n")

    assert ergebnis.exit_code == 0
    assert len(ergebnis.fehler.splitlines()) == 1
    assert "git.md, Zeile 3: " in ergebnis.fehler
    assert "kein Text" in ergebnis.fehler


def test_text_unter_leerer_ueberschrift_gehoert_zu_keiner_karte(programm: Programm) -> None:
    """Er rutscht nicht in die Antwort der Karte davor, und die Karte danach bleibt erhalten."""
    programm.schreibe(
        "git.md", "## Frage A?\nAntwort A.\n##  \nVerwaister Text.\n## Frage B?\nAntwort B.\n"
    )

    ergebnis = programm.starte("lernen", eingabe="\n3\n\n3\n")

    assert "Antwort A." in ergebnis.ausgabe
    assert "Antwort B." in ergebnis.ausgabe
    assert "Verwaister Text." not in ergebnis.ausgabe
    assert tabelle(programm.starte("status")) == [["git", "0", "0", "2"]]


@pytest.mark.parametrize("darunter", ["", "\n  \n\t\n"], ids=["nichts", "leerzeilen"])
def test_karte_ohne_antwort_wird_gemeldet(programm: Programm, darunter: str) -> None:
    """Sie zählt nicht mit, die übrigen Karten schon."""
    programm.schreibe(
        "git.md", f"## Frage A?\nAntwort A.\n## Frage B?\n{darunter}## Frage C?\nAntwort C.\n"
    )

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    assert len(ergebnis.fehler.splitlines()) == 1
    assert "git.md, Zeile 3: " in ergebnis.fehler
    assert "keine Antwort" in ergebnis.fehler
    assert "Frage B?" in ergebnis.fehler
    assert tabelle(ergebnis) == [["git", "0", "2", "2"]]


def test_bei_doppelter_frage_zaehlt_die_erste_karte(programm: Programm) -> None:
    """Gemeldet wird die zweite, mit einem Hinweis auf die Zeile der ersten."""
    programm.schreibe("git.md", "## Frage A?\nErste Antwort.\n\n## Frage A?\nZweite Antwort.\n")

    lernen = programm.starte("lernen", eingabe="\n3\n")
    status = programm.starte("status")

    assert "Erste Antwort." in lernen.ausgabe
    assert "Zweite Antwort." not in lernen.ausgabe
    assert status.exit_code == 0
    assert len(status.fehler.splitlines()) == 1
    assert "git.md, Zeile 4: " in status.fehler
    assert "Zeile 1" in status.fehler
    assert tabelle(status) == [["git", "0", "0", "1"]]


def test_uebersprungene_karte_macht_keine_spaetere_doppelt(programm: Programm) -> None:
    """Ohne Antwort ist die erste keine Karte. Darum zählt die zweite, statt beide zu verlieren."""
    programm.schreibe("git.md", "## Frage A?\n## Frage A?\nAntwort A.\n")

    ergebnis = programm.starte("status")

    assert len(ergebnis.fehler.splitlines()) == 1
    assert "git.md, Zeile 1: " in ergebnis.fehler
    assert "keine Antwort" in ergebnis.fehler
    assert tabelle(ergebnis) == [["git", "0", "1", "1"]]


def test_gleiche_frage_in_zwei_stapeln_ist_kein_fehler(programm: Programm) -> None:
    """Doppelt ist eine Frage nur innerhalb eines Stapels (ADR 0006)."""
    programm.schreibe("a.md", "## Frage X?\nAntwort.\n")
    programm.schreibe("b.md", "## Frage X?\nAntwort.\n")

    ergebnis = programm.starte("status")

    assert ergebnis.fehler == ""
    assert tabelle(ergebnis) == [["a", "0", "1", "1"], ["b", "0", "1", "1"]]


@pytest.mark.parametrize("befehl", ["status", "lernen"])
def test_nicht_lesbare_datei_wird_gemeldet(programm: Programm, befehl: str) -> None:
    """Die Datei ergibt keinen Stapel, die übrigen funktionieren."""
    # "ü" ist in der alten Windows-Kodierung das einzelne Byte FC, das in UTF-8 nicht vorkommt.
    (programm.ordner / "alt.md").write_bytes("## Frage für A?\nAntwort.\n".encode("cp1252"))
    programm.schreibe("git.md", "## Frage B?\nAntwort B.\n")

    ergebnis = programm.starte(befehl, eingabe="\n3\n")

    assert ergebnis.exit_code == 0
    assert len(ergebnis.fehler.splitlines()) == 1
    assert "alt.md: " in ergebnis.fehler
    assert "UTF-8" in ergebnis.fehler
    assert "git" in ergebnis.ausgabe
    assert "alt" not in ergebnis.ausgabe


@pytest.mark.parametrize("befehl", ["status", "lernen"])
def test_nur_nicht_lesbare_dateien(programm: Programm, befehl: str) -> None:
    """Auch wenn kein Stapel übrig bleibt, endet das Programm ordentlich."""
    (programm.ordner / "alt.md").write_bytes(b"\xff\xfe")

    ergebnis = programm.starte(befehl)

    assert ergebnis.exit_code == 0
    assert "alt.md: " in ergebnis.fehler
    assert "Keine Stapel gefunden" in ergebnis.ausgabe


def test_alle_fehler_werden_gemeldet(programm: Programm) -> None:
    """Die Meldungen folgen den Dateien und darin den Zeilen. Gültige Karten bleiben übrig."""
    programm.schreibe(
        "a.md", "##\n## Frage A?\nAntwort.\n## Frage B?\n## Frage A?\nAntwort.\n##\nText.\n"
    )
    (programm.ordner / "b.md").write_bytes(b"\xff\xfe")
    programm.schreibe("c.md", "## Frage C?\n")

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    # Vor dem ersten ": " steht, wo der Fehler liegt.
    assert [zeile.split(": ")[0] for zeile in ergebnis.fehler.splitlines()] == [
        "a.md, Zeile 1",
        "a.md, Zeile 4",
        "a.md, Zeile 5",
        "a.md, Zeile 7",
        "b.md",
        "c.md, Zeile 1",
    ]
    assert tabelle(ergebnis) == [["a", "0", "1", "1"], ["c", "0", "0", "0"]]


def test_nicht_zu_oeffnende_datei_wird_gemeldet(
    programm: Programm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ist eine Datei gesperrt oder fehlt das Leserecht, funktionieren die übrigen Stapel.

    Echte Sperren gibt es nicht auf jedem System, deshalb lehnt hier ein Ersatz das Lesen ab.
    """
    programm.schreibe("gesperrt.md", "## Frage?\nAntwort.\n")
    programm.schreibe("git.md", "## Frage?\nAntwort.\n")
    echtes_lesen = Path.read_text

    def lies(pfad: Path, *, encoding: str) -> str:
        if pfad.name == "gesperrt.md":
            raise PermissionError(errno.EACCES, "Zugriff verweigert")
        return echtes_lesen(pfad, encoding=encoding)

    monkeypatch.setattr(Path, "read_text", lies)

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    assert "gesperrt.md" in ergebnis.fehler
    assert "Zugriff verweigert" in ergebnis.fehler
    assert [zeile.split()[0] for zeile in ergebnis.ausgabe.splitlines()] == [
        "Stapel",
        "git",
        "Summe",
    ]


def test_rauten_am_ende_gehoeren_nicht_zur_frage(programm: Programm) -> None:
    """„## Frage? ##“ ist in Markdown dieselbe Überschrift wie „## Frage?“."""
    programm.schreibe(
        "git.md",
        "## Frage? ##\nAntwort.\n## Frage?\nDoppelt.\n## ##\nOhne Frage.\n"
        "## Was ist C#\nSprache.\n",
    )

    ergebnis = programm.starte("lernen", eingabe="\n3\nq\n")

    assert "\nFrage?\n" in ergebnis.ausgabe
    assert "\nWas ist C#\n" in ergebnis.ausgabe
    assert "git.md, Zeile 3" in ergebnis.fehler
    assert "git.md, Zeile 5" in ergebnis.fehler
