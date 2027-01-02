"""Tests dafür, dass Steuerzeichen nur als ``�`` ins Terminal gelangen (ADR 0024).

Geprüft wird am ganzen Programm, auf der normalen Ausgabe und auf der Fehlerausgabe.
"""

import sys

import pytest
from conftest import Programm
from test_lernen import GUT, TAG_1, TAG_2, karten, zaehle

# ESC leitet Befehle an das Terminal ein. ESC[31m schaltet auf rote Schrift um.
ESC = "\x1b"

# Windows erlaubt in Datei- und Ordnernamen keine Steuerzeichen bis U+001F.
nicht_unter_windows = pytest.mark.skipif(
    sys.platform == "win32", reason="Windows verbietet Steuerzeichen in Dateinamen"
)


def test_frage_und_antwort_zeigen_ersatzzeichen(programm: Programm) -> None:
    """Der Text um das Steuerzeichen herum bleibt stehen, nur wirkt er nicht mehr als Befehl."""
    programm.schreibe("git.md", f"## Was ist {ESC}[31mrot?\nEine {ESC}[32mFarbe.\n")

    ergebnis = programm.starte("lernen", eingabe=GUT)

    assert "\nWas ist �[31mrot?\n" in ergebnis.ausgabe
    assert "\nEine �[32mFarbe.\n" in ergebnis.ausgabe
    assert ESC not in ergebnis.ausgabe


# Je Bereich das erste und das letzte Zeichen, dazu die Nachbarn der beiden Ausnahmen. U+009B
# wirkt in manchen Terminals allein wie ESC gefolgt von "[".
@pytest.mark.parametrize(
    "zeichen",
    ["\x00", "\x08", "\x0b", "\x1f", "\x7f", "\x80", "\x9b", "\x9f"],
    ids=lambda zeichen: f"U+{ord(zeichen):04X}",
)
def test_jedes_steuerzeichen_wird_ersetzt(programm: Programm, zeichen: str) -> None:
    """Steuerzeichen sind U+0000 bis U+001F und U+007F bis U+009F."""
    programm.schreibe("git.md", f"## Frage A?\nvor{zeichen}nach\n")

    ergebnis = programm.starte("lernen", eingabe=GUT)

    assert "\nvor�nach\n" in ergebnis.ausgabe


# Zuerst die Ausnahmen Tabulator und Zeilenumbruch, dann die direkten Nachbarn der Bereiche, zuletzt
# Umlaute und Emojis, wie sie in Antworten üblich sind.
@pytest.mark.parametrize(
    "zeichen",
    ["\t", "\n", " ", "~", "\xa0", "ü", "🎉", "👩‍💻"],
    ids=[
        "tabulator",
        "zeilenumbruch",
        "leerzeichen",
        "tilde",
        "geschuetztes-leerzeichen",
        "umlaut",
        "emoji",
        "zusammengesetztes-emoji",
    ],
)
def test_andere_zeichen_bleiben_unveraendert(programm: Programm, zeichen: str) -> None:
    """Alles, was kein Steuerzeichen ist, erscheint wie in der Kartendatei."""
    programm.schreibe("git.md", f"## Frage A?\nvor{zeichen}nach\n")

    ergebnis = programm.starte("lernen", eingabe=GUT)

    assert f"\nvor{zeichen}nach\n" in ergebnis.ausgabe


def test_windows_zeilenenden_ergeben_keine_ersatzzeichen(programm: Programm) -> None:
    """Dort endet jede Zeile mit dem Steuerzeichen U+000D und einem Zeilenumbruch."""
    (programm.ordner / "git.md").write_bytes(b"## Frage A?\r\nEins\r\nZwei\r\n")

    ergebnis = programm.starte("lernen", eingabe=GUT)

    assert "\nEins\nZwei\n" in ergebnis.ausgabe
    assert "�" not in ergebnis.ausgabe


def test_meldung_zu_fehlerhafter_karte_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Die Meldung zitiert die Frage und geht auf die Fehlerausgabe."""
    programm.schreibe("git.md", f"## Was ist {ESC}[31mrot?\n")

    ergebnis = programm.starte("status")

    assert "keine Antwort zur Frage „Was ist �[31mrot?“" in ergebnis.fehler
    assert ESC not in ergebnis.fehler


@nicht_unter_windows
def test_stapelname_zeigt_ersatzzeichen_und_spalten_bleiben_ausgerichtet(
    programm: Programm,
) -> None:
    """Das Ersatzzeichen zählt als ein Zeichen, der längste Name bestimmt weiter die Breite."""
    # U+000D setzt den Cursor an den Zeilenanfang. Damit ließe sich die Zeile überschreiben.
    programm.schreibe(f"far\rbe{ESC}[31m.md", karten("A"))
    programm.schreibe("git.md", karten("B"))

    ergebnis = programm.starte("status")

    # split statt splitlines, denn das trennt auch an U+000D.
    assert ergebnis.ausgabe.split("\n") == [
        "Stapel       Fällig     Neu  Gesamt",
        "far�be�[31m       0       1       1",
        "git               0       1       1",
        "Summe             0       2       2",
        "",
    ]


@nicht_unter_windows
def test_stapelname_in_der_sitzung_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Er steht über jeder Frage und in der Meldung, dass nichts mehr ansteht."""
    programm.schreibe(f"{ESC}[31mrot.md", karten("A"))

    sitzung = programm.starte("lernen", eingabe=GUT)
    nichts_mehr = programm.starte("lernen", f"{ESC}[31mrot")

    assert "[�[31mrot] Noch 1 Karte" in sitzung.ausgabe
    assert "im Stapel „�[31mrot“ nichts an" in nichts_mehr.ausgabe
    assert ESC not in sitzung.ausgabe + nichts_mehr.ausgabe


@nicht_unter_windows
def test_stapelname_in_meldung_zur_tagesgrenze_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Nach 20 neuen Karten nennt die Meldung den gewählten Stapel."""
    programm.schreibe(f"{ESC}[31mrot.md", karten(*(f"N{nummer}" for nummer in range(21))))
    programm.starte("lernen", eingabe=GUT * 20)

    ergebnis = programm.starte("lernen", f"{ESC}[31mrot")

    assert "im Stapel „�[31mrot“ nichts mehr an: Die Tagesgrenze" in ergebnis.ausgabe
    assert ESC not in ergebnis.ausgabe


@nicht_unter_windows
def test_dateiname_in_meldung_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Auch eine nicht lesbare Datei wird mit ihrem Namen gemeldet."""
    (programm.ordner / f"{ESC}[31mrot.md").write_bytes(b"\xff\xfe")

    ergebnis = programm.starte("status")

    assert ergebnis.fehler.startswith("�[31mrot.md: Datei übersprungen")
    assert ESC not in ergebnis.fehler


@nicht_unter_windows
def test_kartenordner_in_meldungen_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Betroffen sind ein Ordner ohne Stapel und ein beschädigter Lernstand."""
    name = f"{ESC}[31mrot"
    (programm.ordner / name).mkdir()

    leer = programm.starte("status", "--ordner", name)
    programm.schreibe(f"{name}/.lernstand.json", "kaputt")
    beschaedigt = programm.starte("status", "--ordner", name)

    assert "Keine Stapel gefunden in: " in leer.ausgabe
    assert "�[31mrot" in leer.ausgabe
    assert ESC not in leer.ausgabe
    assert "Der Lernstand ist beschädigt: " in beschaedigt.fehler
    assert "�[31mrot" in beschaedigt.fehler
    assert ESC not in beschaedigt.fehler


@nicht_unter_windows
def test_liste_der_vorhandenen_stapel_zeigt_ersatzzeichen(programm: Programm) -> None:
    """Sie erscheint, wenn es den verlangten Stapel nicht gibt."""
    programm.schreibe(f"{ESC}[31mrot.md", karten("A"))

    ergebnis = programm.starte("lernen", "git")

    assert ergebnis.fehler.splitlines()[-1] == "  �[31mrot"


@pytest.mark.parametrize(
    ("argumente", "meldung"),
    [
        (["lernen", f"{ESC}[31mrot"], "Stapel „�[31mrot“ nicht gefunden"),
        (["status", "--ordner", f"{ESC}[31mrot"], "Kartenordner nicht gefunden: �[31mrot"),
        (["status", f"{ESC}[31mrot"], "Unbekannte Angabe: �[31mrot"),
    ],
    ids=["stapel", "ordner", "unbekannte-angabe"],
)
def test_angaben_in_meldungen_zeigen_ersatzzeichen(
    programm: Programm, argumente: list[str], meldung: str
) -> None:
    """Auch ein kopierter Befehl kann Steuerzeichen enthalten."""
    ergebnis = programm.starte(*argumente)

    assert meldung in ergebnis.fehler
    assert ESC not in ergebnis.fehler


def lies_argparse_fehler(
    programm: Programm, capsys: pytest.CaptureFixture[str], *argumente: str
) -> str:
    """Startet das Programm mit falschen Angaben und liefert die Fehlerausgabe von argparse."""
    # argparse beendet das Programm danach selbst, statt zu main zurückzukehren.
    with pytest.raises(SystemExit) as ende:
        programm.starte(*argumente)

    assert ende.value.code == 2
    return capsys.readouterr().err


@pytest.mark.parametrize(
    ("argumente", "meldung"),
    [
        # „--“ allein passt zu mehreren Optionen.
        (["status", f"--={ESC}[31mrot"], "ambiguous option: --=�[31mrot could match"),
        ([f"{ESC}[31mrot"], "invalid choice: '�[31mrot'"),
        (["status", f"--help={ESC}[31mrot"], "ignored explicit argument '�[31mrot'"),
    ],
    ids=["mehrdeutige-option", "unbekannter-befehl", "wert-zu-viel"],
)
def test_fehlermeldung_von_argparse_zeigt_ersatzzeichen(
    programm: Programm, capsys: pytest.CaptureFixture[str], argumente: list[str], meldung: str
) -> None:
    """Einen Teil der Werte zitiert argparse in Anführungszeichen und schreibt sie dabei um."""
    fehler = lies_argparse_fehler(programm, capsys, *argumente)

    assert meldung in fehler
    assert ESC not in fehler
    # So schreibt argparse das Zeichen, wenn es den Wert selbst umwandelt.
    assert r"\x1b" not in fehler


# Das erste und das letzte Zeichen beider Bereiche. U+0000 kann in keiner Befehlszeile stehen.
@pytest.mark.parametrize(
    "zeichen",
    ["\x01", "\x1f", "\x7f", "\x9f"],
    ids=lambda zeichen: f"U+{ord(zeichen):04X}",
)
def test_jedes_steuerzeichen_im_unbekannten_befehl_wird_ersetzt(
    programm: Programm, capsys: pytest.CaptureFixture[str], zeichen: str
) -> None:
    """Es gelten dieselben Bereiche wie in allen anderen Ausgaben."""
    fehler = lies_argparse_fehler(programm, capsys, f"vor{zeichen}nach")

    assert "invalid choice: 'vor�nach'" in fehler


def test_steuerzeichen_am_rand_einer_angabe_wird_ersetzt(
    programm: Programm, capsys: pytest.CaptureFixture[str]
) -> None:
    """U+001F zählt in Python auch als Leerraum, darf am Rand aber nicht verschwinden."""
    befehl = lies_argparse_fehler(programm, capsys, "\x1frot\x1f")
    stapel = programm.starte("lernen", "\x1frot\x1f")

    assert "invalid choice: '�rot�'" in befehl
    assert "Stapel „�rot�“ nicht gefunden" in stapel.fehler


# Tabulator und Zeilenumbruch sind vom Ersetzen ausgenommen, Leerzeichen, Tilde und geschütztes
# Leerzeichen sind die direkten Nachbarn der Bereiche. Was argparse davon umschreibt, steht hier in
# der umgeschriebenen Form. Der Backslash am Ende der Liste ist wörtlich eingegeben, argparse
# verdoppelt ihn.
@pytest.mark.parametrize(
    ("befehl", "anzeige"),
    [
        ("vor\tnach", r"vor\tnach"),
        ("vor\nnach", r"vor\nnach"),
        ("vor nach", "vor nach"),
        ("vor~nach", "vor~nach"),
        ("vor\xa0nach", r"vor\xa0nach"),
        ("prüfe", "prüfe"),
        (r"a\x1bb", r"a\\x1bb"),
    ],
    ids=[
        "tabulator",
        "zeilenumbruch",
        "leerzeichen",
        "tilde",
        "geschuetztes-leerzeichen",
        "umlaut",
        "woertlicher-backslash",
    ],
)
def test_andere_zeichen_im_unbekannten_befehl_werden_nicht_ersetzt(
    programm: Programm, capsys: pytest.CaptureFixture[str], befehl: str, anzeige: str
) -> None:
    """Die Meldung bleibt so, wie argparse sie schreibt."""
    fehler = lies_argparse_fehler(programm, capsys, befehl)

    assert f"invalid choice: '{anzeige}'" in fehler
    assert "�" not in fehler


def test_steuerzeichen_neben_woertlichem_backslash(
    programm: Programm, capsys: pytest.CaptureFixture[str]
) -> None:
    """Nur das echte Steuerzeichen wird ersetzt, auch wenn argparse den Wert nicht umschreibt."""
    umgeschrieben = lies_argparse_fehler(programm, capsys, rf"a\x1bb{ESC}c")
    unveraendert = lies_argparse_fehler(programm, capsys, "status", rf"--=a\x1bb{ESC}c")

    assert r"invalid choice: 'a\\x1bb�c'" in umgeschrieben
    assert r"ambiguous option: --=a\x1bb�c could match" in unveraendert


def test_lernstand_einer_frueheren_version_gilt_weiter(programm: Programm) -> None:
    """Ersetzt wird nur beim Ausgeben, sonst gälte die Karte als neu (ADR 0006).

    Auch der Stapelname gehört zum Erkennungsmerkmal. U+009B ist unter Windows darin erlaubt.
    """
    programm.schreibe("git\x9b.md", f"## Was ist {ESC}[31mrot?\nEine Farbe.\n")
    # So hat Version 0.1.0 die Karte gespeichert. JSON schreibt ESC als \u001b, U+009B bleibt.
    programm.schreibe(
        ".lernstand.json",
        '{"git\x9b": '
        r'{"Was ist \u001b[31mrot?": {"faellig_am": "2027-01-02", "abstand_in_tagen": 1, '
        r'"faktor_in_hundertsteln": 250, "zuerst_bewertet_am": "2027-01-01"}}}',
    )

    assert zaehle(programm, TAG_1) == [["git�", "0", "0", "1"]]
    assert zaehle(programm, TAG_2) == [["git�", "1", "0", "1"]]


def test_kartendatei_mit_steuerzeichen_bleibt_unveraendert(programm: Programm) -> None:
    """Nach dem Lernen steht in der Datei Byte für Byte dasselbe."""
    inhalt = b"## Was ist \x1b[31mrot?\r\nEine \x1b[32mFarbe.\r\n"
    (programm.ordner / "git.md").write_bytes(inhalt)

    programm.starte("lernen", eingabe=GUT)

    assert (programm.ordner / "git.md").read_bytes() == inhalt
