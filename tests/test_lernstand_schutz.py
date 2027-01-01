"""Tests zum Schutz des Lernstands über die Nahtstelle „das ganze Programm“ (ADR 0011).

Der Lernstand lässt sich nicht wiederherstellen. Geprüft wird deshalb, dass ihn weder eine
beschädigte Datei noch ein Abbruch oder ein verschobener Stapel zerstört.
"""

import errno
import json
import os
from datetime import date
from pathlib import Path

import pytest
from conftest import Programm

ZWEI_KARTEN = "## Frage A?\nAntwort A.\n\n## Frage B?\nAntwort B.\n"

# Aufdecken und mit Gut bewerten.
GUT = "\n3\n"


def lernstand_datei(programm: Programm) -> Path:
    """Der Ort des Lernstands. Was darin steht, geht die meisten Tests nichts an."""
    return programm.ordner / ".lernstand.json"


def zeile(programm: Programm, stapel: str) -> list[str]:
    """Gibt die Zahlen eines Stapels aus der Übersicht zurück: fällig, neu, gesamt."""
    ausgabe = programm.starte("status").ausgabe
    return next(z.split()[1:] for z in ausgabe.splitlines() if z.startswith(stapel))


def eintrag(**aenderungen: object) -> bytes:
    """Baut einen Lernstand mit einer Karte, in dem nur die genannten Felder abweichen."""
    felder = {
        "faellig_am": "2027-01-02",
        "abstand_in_tagen": 1,
        "faktor_in_hundertsteln": 250,
        "zuerst_bewertet_am": "2027-01-01",
    }
    return json.dumps({"git": {"Frage A?": felder | aenderungen}}).encode()


def test_unveraenderter_eintrag_ist_gueltig(programm: Programm) -> None:
    """Gegenprobe: Ohne Abweichung nimmt das Programm den Eintrag aus ``eintrag`` an."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    lernstand_datei(programm).write_bytes(eintrag())

    assert zeile(programm, "git") == ["0", "1", "2"]


@pytest.mark.parametrize("befehl", ["lernen", "status"])
@pytest.mark.parametrize(
    "inhalt",
    [
        b"",
        b'{"git": {"Frage A?": {"faell',
        b"\xff\xfe\x00",
        # Gültiges JSON, aber so tief verschachtelt, dass Python beim Lesen aufgibt.
        b"[" * 200_000 + b"]" * 200_000,
        b"[]",
        b"null",
        b'{"git": []}',
        b'{"git": {"Frage A?": "morgen"}}',
        b'{"git": {"Frage A?": {}}}',
        eintrag(faellig_am=20270102),
        eintrag(faellig_am="morgen"),
        eintrag(zuerst_bewertet_am=None),
        eintrag(abstand_in_tagen="1"),
        eintrag(abstand_in_tagen=0),
        eintrag(abstand_in_tagen=True),
        eintrag(faktor_in_hundertsteln=2.5),
        # Der nächste Abstand läge weit hinter dem Jahr 9999, dem letzten, das Python kennt.
        eintrag(abstand_in_tagen=3_000_000),
        # json schreibt und liest dafür "Infinity", obwohl es kein gültiges JSON ist.
        eintrag(faktor_in_hundertsteln=float("inf")),
    ],
    ids=[
        "leer",
        "abgeschnitten",
        "kein-utf-8",
        "zu-tief",
        "liste",
        "null",
        "stapel-ist-liste",
        "karte-ist-text",
        "feld-fehlt",
        "datum-ist-zahl",
        "kein-datum",
        "datum-ist-null",
        "zahl-ist-text",
        "abstand-null",
        "zahl-ist-wahrheitswert",
        "zahl-mit-komma",
        "zahl-zu-gross",
        "zahl-unendlich",
    ],
)
def test_beschaedigter_lernstand_bricht_ab_und_bleibt_unveraendert(
    programm: Programm, inhalt: bytes, befehl: str
) -> None:
    """Die Meldung nennt die Datei, und der Lernende kann sie noch retten."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    lernstand_datei(programm).write_bytes(inhalt)

    ergebnis = programm.starte(befehl, eingabe=GUT * 2)

    assert ergebnis.exit_code == 1
    assert ergebnis.ausgabe == ""
    assert "Lernstand ist beschädigt" in ergebnis.fehler
    assert str(lernstand_datei(programm)) in ergebnis.fehler
    assert lernstand_datei(programm).read_bytes() == inhalt


@pytest.mark.parametrize("befehl", ["lernen", "status"])
def test_nicht_lesbarer_lernstand_wird_gemeldet(programm: Programm, befehl: str) -> None:
    """Ein Ordner an dieser Stelle lässt sich auf keinem System als Datei lesen."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    lernstand_datei(programm).mkdir()

    ergebnis = programm.starte(befehl, eingabe=GUT * 2)

    assert ergebnis.exit_code == 1
    assert "Lernstand ist nicht lesbar" in ergebnis.fehler


def test_gescheitertes_schreiben_erhaelt_den_vorherigen_lernstand(programm: Programm) -> None:
    """Der Fehler ist hier echt: Wo die temporäre Datei entstehen soll, liegt schon ein Ordner."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    programm.starte("lernen", eingabe=GUT + "q\n")
    inhalt = lernstand_datei(programm).read_bytes()
    (programm.ordner / ".lernstand.json.tmp").mkdir()

    ergebnis = programm.starte("lernen", eingabe=GUT)

    assert ergebnis.exit_code == 1
    assert "konnte nicht gespeichert werden" in ergebnis.fehler
    assert lernstand_datei(programm).read_bytes() == inhalt


# fsync und replace sind die beiden Stellen, an denen das Betriebssystem den Schreibvorgang noch
# ablehnen kann: beim Übertragen auf die Platte und beim Ersetzen der alten Datei.
@pytest.mark.parametrize("funktion", ["fsync", "replace"])
def test_schreibfehler_des_systems_wird_gemeldet(
    programm: Programm, monkeypatch: pytest.MonkeyPatch, funktion: str
) -> None:
    """Die erste Bewertung bleibt erhalten, die zweite scheitert an der vollen Platte."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    programm.starte("lernen", eingabe=GUT + "q\n")

    def scheitere(*_: object) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    # Der Patch gilt nur in diesem Block, danach arbeitet das Betriebssystem wieder normal.
    with monkeypatch.context() as patch:
        patch.setattr(os, funktion, scheitere)
        ergebnis = programm.starte("lernen", eingabe=GUT)

    assert ergebnis.exit_code == 1
    assert "konnte nicht gespeichert werden" in ergebnis.fehler
    assert zeile(programm, "git") == ["0", "1", "2"]
    assert {datei.name for datei in programm.ordner.iterdir()} == {"git.md", ".lernstand.json"}


@pytest.fixture
def strg_c_per_eingabe(monkeypatch: pytest.MonkeyPatch) -> None:
    """Macht aus der Eingabezeile „STRG+C“ den Tastendruck: input() löst KeyboardInterrupt aus."""
    echtes_input = input

    def lies(aufforderung: str) -> str:
        eingabe = echtes_input(aufforderung)
        if eingabe == "STRG+C":
            raise KeyboardInterrupt
        return eingabe

    monkeypatch.setattr("builtins.input", lies)


@pytest.mark.usefixtures("strg_c_per_eingabe")
@pytest.mark.parametrize("aufdecken", ["", "\n"], ids=["vor-aufdecken", "nach-aufdecken"])
@pytest.mark.parametrize("abbruch", ["STRG+C\n", ""], ids=["strg-c", "eingabeende"])
def test_abbruch_beendet_die_sitzung_wie_q(
    programm: Programm, aufdecken: str, abbruch: str
) -> None:
    """Die erste Karte ist bewertet, die zweite bleibt neu. Ein Abbruch ist kein Fehler."""
    programm.schreibe("git.md", ZWEI_KARTEN)

    ergebnis = programm.starte("lernen", eingabe=GUT + aufdecken + abbruch)

    assert ergebnis.exit_code == 0
    assert ergebnis.fehler == ""
    assert "Sitzung beendet" in ergebnis.ausgabe
    assert zeile(programm, "git") == ["0", "1", "2"]


@pytest.mark.parametrize("funktion", ["fsync", "replace"])
def test_strg_c_beim_speichern_verliert_die_bewertung_nicht(
    programm: Programm, monkeypatch: pytest.MonkeyPatch, funktion: str
) -> None:
    """Die Bewertung ist schon abgegeben, also wird sie vor dem Beenden noch gespeichert."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    echte_funktion = getattr(os, funktion)
    aufrufe = 0

    def unterbrich_einmal(*argumente: object) -> None:
        nonlocal aufrufe
        aufrufe += 1
        if aufrufe == 1:
            raise KeyboardInterrupt
        echte_funktion(*argumente)

    monkeypatch.setattr(os, funktion, unterbrich_einmal)

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert ergebnis.exit_code == 0
    assert "Sitzung beendet" in ergebnis.ausgabe
    assert zeile(programm, "git") == ["0", "1", "2"]
    assert {datei.name for datei in programm.ordner.iterdir()} == {"git.md", ".lernstand.json"}


def test_strg_c_ausserhalb_der_sitzung_bricht_ohne_traceback_ab(
    programm: Programm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Der Befehl hat sein Ergebnis nicht geliefert, deshalb ist der Exit-Code nicht 0."""
    programm.schreibe("git.md", ZWEI_KARTEN)

    def unterbrich(_: Path) -> None:
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        # Das Programm wird unterbrochen, während es den Kartenordner durchsucht.
        patch.setattr(Path, "iterdir", unterbrich)
        ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 130
    assert ergebnis.fehler.strip() == "Abgebrochen."


def test_lernstand_eines_entfernten_stapels_bleibt_erhalten(programm: Programm) -> None:
    """Solange der Stapel fehlt, taucht er nirgends auf. Danach gilt sein Lernstand wieder."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    programm.starte("lernen", eingabe=GUT * 2)
    (programm.ordner / "git.md").rename(programm.ordner / "git.weg")
    programm.schreibe("python.md", "## Frage C?\nAntwort C.\n")
    morgen = date(2027, 1, 2)

    uebersicht = programm.starte("status", heute=morgen)
    sitzung = programm.starte("lernen", eingabe=GUT, heute=morgen)
    (programm.ordner / "git.weg").rename(programm.ordner / "git.md")
    danach = programm.starte("status", heute=morgen)

    assert "git" not in uebersicht.ausgabe
    assert uebersicht.ausgabe.splitlines()[-1].split() == ["Summe", "0", "1", "1"]
    assert "[git]" not in sitzung.ausgabe
    assert "Noch 1 Karte\n" in sitzung.ausgabe
    assert [z.split() for z in danach.ausgabe.splitlines()[1:3]] == [
        ["git", "2", "0", "2"],
        ["python", "0", "0", "1"],
    ]


def test_entfernte_karte_zaehlt_nicht_und_behaelt_ihren_lernstand(programm: Programm) -> None:
    """Dasselbe gilt für eine einzelne Karte in einem Stapel, den es noch gibt."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    programm.starte("lernen", eingabe=GUT * 2)

    programm.schreibe("git.md", "## Frage A?\nAntwort A.\n\n## Frage C?\nAntwort C.\n")
    assert zeile(programm, "git") == ["0", "1", "2"]
    assert "Frage B?" not in programm.starte("lernen", eingabe=GUT).ausgabe

    programm.schreibe("git.md", ZWEI_KARTEN)
    assert zeile(programm, "git") == ["0", "0", "2"]


def test_gleichzeitige_sitzung_verliert_keine_bewertung(programm: Programm) -> None:
    """Was eine zweite Sitzung inzwischen gespeichert hat, bleibt beim Speichern erhalten."""
    # Der Lernstand, den die andere Sitzung hinterlässt: Darin ist nur Karte B bewertet.
    programm.schreibe("git.md", "## Frage B?\nAntwort B.\n")
    programm.starte("lernen", eingabe=GUT)
    von_der_anderen = lernstand_datei(programm).read_bytes()
    lernstand_datei(programm).unlink()
    programm.schreibe("git.md", ZWEI_KARTEN)
    aufrufe = 0

    def heute() -> date:
        # Das Programm fragt das Datum beim Start und bei jeder Bewertung ab. Beim zweiten Mal ist
        # der Lernstand also längst eingelesen, und die andere Sitzung speichert dazwischen.
        nonlocal aufrufe
        aufrufe += 1
        if aufrufe == 2:
            lernstand_datei(programm).write_bytes(von_der_anderen)
        return date(2027, 1, 1)

    programm.starte("lernen", eingabe=GUT + "q\n", heute=heute)

    assert zeile(programm, "git") == ["0", "0", "2"]


def test_kurz_gesperrte_datei_beendet_die_sitzung_nicht(
    programm: Programm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows verweigert das Ersetzen, während ein anderes Programm die Datei liest."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    echtes_replace = os.replace
    aufrufe = 0

    def zweimal_gesperrt(*argumente: Path) -> None:
        nonlocal aufrufe
        aufrufe += 1
        if aufrufe <= 2:
            raise PermissionError(errno.EACCES, "Zugriff verweigert")
        echtes_replace(*argumente)

    monkeypatch.setattr(os, "replace", zweimal_gesperrt)

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert ergebnis.exit_code == 0
    assert zeile(programm, "git") == ["0", "0", "2"]


def test_lernstand_mit_bom_ist_lesbar(programm: Programm) -> None:
    """Manche Windows-Programme stellen beim Speichern ein unsichtbares Zeichen (BOM) voran."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    lernstand_datei(programm).write_bytes(b"\xef\xbb\xbf" + eintrag())

    assert zeile(programm, "git") == ["0", "1", "2"]


def test_beschaedigter_lernstand_faellt_auch_ohne_stapel_auf(programm: Programm) -> None:
    """Der Hinweis auf fehlende Stapel soll den wichtigeren Schaden nicht verdecken."""
    lernstand_datei(programm).write_bytes(b"{")

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 1
    assert "Lernstand ist beschädigt" in ergebnis.fehler


def test_kurz_gesperrte_datei_laesst_sich_lesen(
    programm: Programm, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Auch das Lesen scheitert unter Windows kurz, während eine Sitzung die Datei ersetzt."""
    programm.schreibe("git.md", ZWEI_KARTEN)
    programm.starte("lernen", eingabe=GUT + "q\n")
    echtes_lesen = Path.read_text
    aufrufe = 0

    def einmal_gesperrt(pfad: Path, *, encoding: str) -> str:
        nonlocal aufrufe
        if pfad.name == ".lernstand.json":
            aufrufe += 1
            if aufrufe == 1:
                raise PermissionError(errno.EACCES, "Zugriff verweigert")
        return echtes_lesen(pfad, encoding=encoding)

    monkeypatch.setattr(Path, "read_text", einmal_gesperrt)

    assert zeile(programm, "git") == ["0", "1", "2"]


def test_mitgelieferter_link_ueberschreibt_keine_fremde_datei(programm: Programm) -> None:
    """Ein Kartenordner von Fremden darf beim Speichern keine Datei außerhalb verändern.

    Der Name der temporären Datei ist bekannt. Liegt dort schon ein Link, würde ein einfaches
    Öffnen zum Schreiben dessen Ziel leeren. Hier steht ein harter Link dafür: Er ist ein zweiter
    Name derselben Datei und lässt sich auch unter Windows ohne besondere Rechte anlegen.
    """
    fremd = programm.ordner.parent / "fremd.txt"
    fremd.write_text("wichtig", encoding="utf-8")
    os.link(fremd, programm.ordner / ".lernstand.json.tmp")
    programm.schreibe("git.md", ZWEI_KARTEN)

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert ergebnis.exit_code == 0
    assert fremd.read_text(encoding="utf-8") == "wichtig"
    assert zeile(programm, "git") == ["0", "0", "2"]


@pytest.mark.parametrize("name", [".lernstand.json", ".lernstand.json.tmp"])
@pytest.mark.parametrize("ziel_vorhanden", [True, False])
def test_symbolischer_link_fuehrt_nicht_aus_dem_ordner(
    programm: Programm, name: str, ziel_vorhanden: bool
) -> None:
    """Das Ziel eines Links wird weder verändert noch neu angelegt."""
    fremd = programm.ordner.parent / "fremd.txt"
    if ziel_vorhanden:
        fremd.write_text("{}", encoding="utf-8")
    try:
        (programm.ordner / name).symlink_to(fremd)
    except OSError:
        pytest.skip("Windows erlaubt symbolische Links nur mit besonderen Rechten.")
    programm.schreibe("git.md", ZWEI_KARTEN)

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert fremd.exists() == ziel_vorhanden
    if ziel_vorhanden:
        assert fremd.read_text(encoding="utf-8") == "{}"
    if name == ".lernstand.json":
        assert ergebnis.exit_code == 1
        assert "ist ein Link" in ergebnis.fehler
    else:
        assert ergebnis.exit_code == 0
