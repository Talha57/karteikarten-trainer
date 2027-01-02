"""Tests für ``karten lernen <Stapel>`` über die Nahtstelle „das ganze Programm“."""

import unicodedata

import pytest
from conftest import Programm
from test_lernen import GUT, TAG_1, TAG_2, karten, reihenfolge, zaehle


def test_nur_der_genannte_stapel_wird_gelernt(programm: Programm) -> None:
    """Fällige Karten kommen vor neuen, der Lernstand des anderen Stapels bleibt unverändert."""
    programm.schreibe("git.md", karten("G2"))
    programm.schreibe("python.md", karten("P1"))
    programm.starte("lernen", eingabe=GUT * 2, heute=TAG_1)
    # G1 ist neu und steht in der Datei vor der fälligen Karte G2.
    programm.schreibe("git.md", karten("G1", "G2"))

    ergebnis = programm.starte("lernen", "git", eingabe=GUT * 2, heute=TAG_2)

    assert ergebnis.exit_code == 0
    assert reihenfolge(ergebnis) == ["G2", "G1"]
    assert zaehle(programm, TAG_2) == [["git", "0", "0", "2"], ["python", "1", "0", "1"]]


def test_unbekannter_name_zeigt_die_vorhandenen_stapel(programm: Programm) -> None:
    """Die Meldung geht an die Fehlerausgabe, der Exit-Code zeigt den Fehler an."""
    programm.schreibe("git.md", karten("A"))
    programm.schreibe("python.md", karten("B"))

    ergebnis = programm.starte("lernen", "gti", eingabe="q\n")

    assert ergebnis.exit_code == 1
    assert ergebnis.ausgabe == ""
    assert "Stapel „gti“ nicht gefunden" in ergebnis.fehler
    assert ergebnis.fehler.splitlines()[-3:] == ["Vorhandene Stapel:", "  git", "  python"]


def test_name_in_einem_ordner_ohne_stapel_ist_unbekannt(programm: Programm) -> None:
    """Ohne Namen ist ein leerer Ordner kein Fehler, ein verlangter Stapel fehlt dagegen."""
    ergebnis = programm.starte("lernen", "git")

    assert ergebnis.exit_code == 1
    assert ergebnis.ausgabe == ""
    assert "Stapel „git“ nicht gefunden" in ergebnis.fehler
    assert ergebnis.fehler.splitlines()[-1] == "  (keine)"


# Ein „Ü“ kann im Dateinamen ein Zeichen sein (NFC) oder aus „U“ und Punkten bestehen (NFD).
@pytest.mark.parametrize("dateiform", ["NFC", "NFD"])
@pytest.mark.parametrize("eingabeform", ["NFC", "NFD"])
def test_name_mit_leerzeichen_und_umlauten(
    programm: Programm, dateiform: str, eingabeform: str
) -> None:
    """Beide Schreibweisen sehen gleich aus und müssen denselben Stapel finden."""
    name = "Übungen für Git"
    # normalize erwartet die Form als festen Text, daher die Auswahl über ein Verzeichnis.
    formen = {"NFC": unicodedata.normalize("NFC", name), "NFD": unicodedata.normalize("NFD", name)}
    programm.schreibe(f"{formen[dateiform]}.md", karten("A"))
    programm.schreibe("python.md", karten("B"))

    ergebnis = programm.starte("lernen", formen[eingabeform], eingabe=GUT)

    assert ergebnis.exit_code == 0
    assert reihenfolge(ergebnis) == ["A"]
    # Die Bewertung gilt auch in einer Sitzung ohne Stapelnamen.
    assert reihenfolge(programm.starte("lernen", eingabe="q\n")) == ["B"]


def test_leerzeichen_am_rand_gehoeren_zum_namen(programm: Programm) -> None:
    """Stapel und Ordner werden genau so gesucht, wie sie angegeben sind (ADR 0026)."""
    # Windows lässt Leerzeichen am Ende eines Ordnernamens weg, am Anfang sind sie überall erlaubt.
    for ordner, frage in [("Karten", "Falsch"), (" Karten", "A")]:
        (programm.ordner / ordner).mkdir()
        programm.schreibe(f"{ordner}/git .md", karten(frage))
        programm.schreibe(f"{ordner}/git.md", karten("Falsch"))

    ergebnis = programm.starte("lernen", "git ", "--ordner", " Karten", eingabe=GUT)

    assert ergebnis.exit_code == 0
    assert reihenfolge(ergebnis) == ["A"]


@pytest.mark.parametrize(
    "argumente",
    [("git", "--ordner", "anderer"), ("--ordner", "anderer", "git")],
    ids=["name-zuerst", "ordner-zuerst"],
)
def test_stapelname_mit_anderem_ordner(programm: Programm, argumente: tuple[str, ...]) -> None:
    """Gesucht wird im angegebenen Ordner, nicht im aktuellen. Die Reihenfolge ist egal."""
    programm.schreibe("git.md", karten("Falsch"))
    (programm.ordner / "anderer").mkdir()
    programm.schreibe("anderer/git.md", karten("A"))
    programm.schreibe("anderer/python.md", karten("B"))

    ergebnis = programm.starte("lernen", *argumente, eingabe=GUT)

    assert ergebnis.exit_code == 0
    assert reihenfolge(ergebnis) == ["A"]


def test_hilfe_zum_stapelnamen_ist_deutsch(
    programm: Programm, capsys: pytest.CaptureFixture[str]
) -> None:
    """Die Hilfe nennt den freiwilligen Stapelnamen unter einer deutschen Überschrift."""
    # argparse beendet das Programm nach der Hilfe selbst, statt zu main zurückzukehren.
    with pytest.raises(SystemExit) as ende:
        programm.starte("lernen", "--help")

    hilfe = capsys.readouterr().out
    assert ende.value.code == 0
    assert "[Stapel]" in hilfe
    assert "Argumente:" in hilfe
    assert "positional arguments" not in hilfe


def test_meldungen_gelten_nur_fuer_den_gewaehlten_stapel(programm: Programm) -> None:
    """Steht in einem anderen Stapel noch etwas an, darf das Programm nichts anderes behaupten."""
    programm.schreibe("git.md", karten("G"))
    programm.schreibe("python.md", karten("P"))

    gelernt = programm.starte("lernen", "git", eingabe=GUT)
    nichts_mehr = programm.starte("lernen", "git")

    assert "Geschafft, alle Karten dieser Sitzung sind gelernt." in gelernt.ausgabe
    assert "Heute steht im Stapel „git“ nichts an." in nichts_mehr.ausgabe


def test_vergessene_anfuehrungszeichen_werden_erklaert(programm: Programm) -> None:
    """Ohne sie kommt ein Name mit Leerzeichen als mehrere Angaben an."""
    programm.schreibe("Mein Stapel.md", karten("A"))

    ergebnis = programm.starte("lernen", "Mein", "Stapel")

    assert ergebnis.exit_code == 2
    assert "Unbekannte Angabe: Stapel" in ergebnis.fehler
    assert "Anführungszeichen" in ergebnis.fehler
