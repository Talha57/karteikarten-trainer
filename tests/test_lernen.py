"""Tests für ``karten lernen`` über die Nahtstelle „das ganze Programm“.

Die Eingaben stehen zeilenweise in ``eingabe``: Eine leere Zeile deckt auf, eine Ziffer bewertet.
``"\\n3\\n"`` bedeutet also: Enter, dann 3 und Enter.
"""

import re
from datetime import date

import pytest
from conftest import Ergebnis, Programm

TAG_1 = date(2027, 1, 1)
TAG_2 = date(2027, 1, 2)
TAG_3 = date(2027, 1, 3)

# Aufdecken und mit Gut bewerten.
GUT = "\n3\n"


def reihenfolge(ergebnis: Ergebnis) -> list[str]:
    """Gibt die gezeigten Fragen in ihrer Reihenfolge zurück.

    Die Testkarten heißen dafür „Frage A?“, „Frage B?“ und so weiter.
    """
    return re.findall(r"Frage (\w+)\?", ergebnis.ausgabe)


def karten(*namen: str) -> str:
    """Baut den Inhalt einer Kartendatei mit je einer Karte „Frage <Name>?“."""
    return "".join(f"## Frage {name}?\nAntwort {name}.\n\n" for name in namen)


def zaehle(programm: Programm, heute: date) -> list[list[str]]:
    """Gibt die Zeilen der Übersicht ohne Kopf und Summe zurück."""
    zeilen = programm.starte("status", heute=heute).ausgabe.splitlines()
    return [zeile.split() for zeile in zeilen[1:-1]]


def test_antwort_erscheint_erst_nach_dem_aufdecken(programm: Programm) -> None:
    """Vor Enter sind nur Stapel, Frage und Zahl der verbleibenden Karten zu sehen."""
    programm.schreibe("git.md", karten("A", "B"))

    vorher = programm.starte("lernen", eingabe="q\n")
    nachher = programm.starte("lernen", eingabe="\nq\n")

    assert vorher.exit_code == nachher.exit_code == 0
    assert "git" in vorher.ausgabe
    assert "Noch 2 Karten" in vorher.ausgabe
    assert reihenfolge(vorher) == ["A"]
    assert "Antwort A." not in vorher.ausgabe
    assert "Antwort A." in nachher.ausgabe


def test_zahl_der_verbleibenden_karten_sinkt(programm: Programm) -> None:
    """Die gerade gezeigte Karte zählt mit."""
    programm.schreibe("git.md", karten("A", "B"))

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert re.findall(r"Noch \d+ Karten?", ergebnis.ausgabe) == ["Noch 2 Karten", "Noch 1 Karte"]


def test_antwort_erscheint_unveraendert(programm: Programm) -> None:
    """Leerzeilen, Listen, Code und Unterüberschriften bleiben, wie sie in der Datei stehen."""
    antwort = (
        "    eingerückter Code\n\n"
        "- Punkt mit **Hervorhebung**\n"
        "  - Unterpunkt\n\n"
        "### Beispiel\n\n"
        "```bash\n## Kommentar\n\tgit log\n```"
    )
    programm.schreibe("git.md", f"Einleitung\n## Frage A?\n\n{antwort}\n\n{karten('B')}")

    ergebnis = programm.starte("lernen", eingabe="\nq\n")

    assert f"\n{antwort}\n" in ergebnis.ausgabe
    assert "Einleitung" not in ergebnis.ausgabe
    assert "Antwort B." not in ergebnis.ausgabe


def test_bedeutung_der_ziffern_ist_sichtbar(programm: Programm) -> None:
    """Beim Bewerten steht neben jeder Ziffer, was sie bedeutet."""
    programm.schreibe("git.md", karten("A"))

    ergebnis = programm.starte("lernen", eingabe="\nq\n")

    assert "1 = Nochmal, 2 = Schwer, 3 = Gut, 4 = Einfach" in ergebnis.ausgabe


@pytest.mark.parametrize("ziffer", ["1", "2", "3", "4"])
def test_bewertete_karte_ist_am_naechsten_tag_faellig(programm: Programm, ziffer: str) -> None:
    """Am selben Tag erscheint sie nicht erneut, am nächsten Kalendertag schon."""
    programm.schreibe("git.md", karten("A"))

    # Nach Nochmal käme die Karte in derselben Sitzung wieder, deshalb endet sie hier mit q.
    programm.starte("lernen", eingabe=f"\n{ziffer}\nq\n", heute=TAG_1)

    assert reihenfolge(programm.starte("lernen", heute=TAG_1)) == []
    assert reihenfolge(programm.starte("lernen", eingabe="q\n", heute=TAG_2)) == ["A"]


def test_nach_mitternacht_zaehlt_der_tag_der_bewertung(programm: Programm) -> None:
    """Wird eine Karte erst nach Mitternacht bewertet, ist sie am Tag darauf fällig."""
    programm.schreibe("git.md", karten("A"))
    # Beim Start der Sitzung gilt noch der erste Tag, bei jeder späteren Abfrage der zweite.
    tage = iter([TAG_1])

    programm.starte("lernen", eingabe=GUT, heute=lambda: next(tage, TAG_2))

    assert zaehle(programm, TAG_2) == [["git", "0", "0", "1"]]
    assert zaehle(programm, TAG_3) == [["git", "1", "0", "1"]]


def test_nicht_darstellbarer_dateiname_zerstoert_den_lernstand_nicht(programm: Programm) -> None:
    """Unter Linux kann ein Dateiname Bytes enthalten, die kein UTF-8 sind.

    Python stellt sie als einzelne „Surrogate“ dar, die sich nicht als UTF-8 speichern lassen.
    """
    programm.schreibe("a.md", karten("A"))
    try:
        programm.schreibe("b\udce4.md", karten("B"))
    except OSError, UnicodeError:
        pytest.skip("Dieses Dateisystem erlaubt solche Namen nicht.")

    ergebnis = programm.starte("lernen", eingabe=GUT * 2)

    assert ergebnis.exit_code == 0
    assert [zeile[1:] for zeile in zaehle(programm, TAG_1)] == [["0", "0", "1"]] * 2


@pytest.mark.parametrize("ungueltig", ["5", "0", "x", "", "33", "²"])
def test_ungueltige_bewertung_fragt_erneut(programm: Programm, ungueltig: str) -> None:
    """Gespeichert wird nichts, bis eine gültige Bewertung kommt."""
    programm.schreibe("git.md", karten("A"))

    abgebrochen = programm.starte("lernen", eingabe=f"\n{ungueltig}\nq\n")
    assert abgebrochen.exit_code == 0
    assert zaehle(programm, TAG_1) == [["git", "0", "1", "1"]]

    programm.starte("lernen", eingabe=f"\n{ungueltig}\n3\n")
    assert zaehle(programm, TAG_1) == [["git", "0", "0", "1"]]


def test_eingabe_vor_dem_aufdecken_bewertet_nicht(programm: Programm) -> None:
    """Eine zu früh getippte Ziffer deckt weder auf, noch bewertet sie."""
    programm.schreibe("git.md", karten("A"))

    ergebnis = programm.starte("lernen", eingabe="3\nq\n")

    assert "Antwort A." not in ergebnis.ausgabe
    assert zaehle(programm, TAG_1) == [["git", "0", "1", "1"]]


@pytest.mark.parametrize("abbruch", ["q\n", "\nq\n"], ids=["vor-aufdecken", "nach-aufdecken"])
def test_q_beendet_und_behaelt_bewertungen(programm: Programm, abbruch: str) -> None:
    """Die erste Karte ist bewertet, die zweite bleibt neu."""
    programm.schreibe("git.md", karten("A", "B"))

    ergebnis = programm.starte("lernen", eingabe=GUT + abbruch)

    assert ergebnis.exit_code == 0
    assert zaehle(programm, TAG_1) == [["git", "0", "1", "2"]]
    assert reihenfolge(programm.starte("lernen", eingabe="q\n")) == ["B"]


def test_faellige_vor_neuen_und_laengste_ueberfaellige_zuerst(programm: Programm) -> None:
    """Die Fälligkeit entscheidet, nicht die Reihenfolge der Stapel oder Karten."""
    programm.schreibe("b.md", karten("B1"))
    programm.starte("lernen", eingabe=GUT, heute=TAG_1)
    programm.schreibe("a.md", karten("A1"))
    # Am ersten Tag wurde nur B1 gelernt. Am zweiten kommt es zuerst und bleibt unbewertet,
    # deshalb wird die Datei kurz geleert, um nur A1 zu bewerten.
    programm.schreibe("b.md", "")
    programm.starte("lernen", eingabe=GUT, heute=TAG_2)
    programm.schreibe("a.md", karten("A0", "A1", "A2"))
    programm.schreibe("b.md", karten("B1", "B2"))

    ergebnis = programm.starte("lernen", eingabe=GUT * 5, heute=TAG_3)

    assert reihenfolge(ergebnis) == ["B1", "A1", "A0", "A2", "B2"]


def test_nichts_zu_lernen_wird_gesagt(programm: Programm) -> None:
    """Ohne anstehende Karten erscheint eine klare Meldung."""
    programm.schreibe("git.md", karten("A"))
    programm.starte("lernen", eingabe=GUT)

    ergebnis = programm.starte("lernen")

    assert ergebnis.exit_code == 0
    assert "Heute steht nichts an" in ergebnis.ausgabe


def test_status_unterscheidet_faellige_und_neue_karten(programm: Programm) -> None:
    """Bewertete Karten sind nicht mehr neu und ab dem nächsten Tag fällig."""
    programm.schreibe("git.md", karten("A", "B", "C"))

    programm.starte("lernen", eingabe=GUT * 2 + "q\n", heute=TAG_1)

    assert zaehle(programm, TAG_1) == [["git", "0", "1", "3"]]
    assert zaehle(programm, TAG_2) == [["git", "2", "1", "3"]]


def test_geaenderte_antwort_behaelt_den_lernstand(programm: Programm) -> None:
    """Erkannt wird die Karte an der Frage. Mit geänderter Frage gilt sie als neu."""
    programm.schreibe("git.md", karten("A"))
    programm.starte("lernen", eingabe=GUT)

    programm.schreibe("git.md", "## Frage A?\nEine bessere Antwort.\n")
    assert zaehle(programm, TAG_1) == [["git", "0", "0", "1"]]

    programm.schreibe("git.md", "## Frage A, anders?\nEine bessere Antwort.\n")
    assert zaehle(programm, TAG_1) == [["git", "0", "1", "1"]]


def test_gleiche_frage_in_zwei_stapeln_sind_zwei_karten(programm: Programm) -> None:
    """Zur Karte gehört auch ihr Stapel."""
    programm.schreibe("a.md", karten("X"))
    programm.schreibe("b.md", karten("X"))

    programm.starte("lernen", eingabe=GUT + "q\n")

    assert zaehle(programm, TAG_1) == [["a", "0", "0", "1"], ["b", "0", "1", "1"]]


def test_nur_die_lernstand_datei_kommt_hinzu(programm: Programm) -> None:
    """Die Kartendatei bleibt Byte für Byte gleich, auch mit Windows-Zeilenenden."""
    inhalt = b"# Titel\r\n\r\n## Frage?\r\nAntwort ohne Zeilenende"
    (programm.ordner / "git.md").write_bytes(inhalt)

    programm.starte("lernen", eingabe=GUT)

    assert {datei.name for datei in programm.ordner.iterdir()} == {"git.md", ".lernstand.json"}
    assert (programm.ordner / "git.md").read_bytes() == inhalt


def test_lernen_mit_anderem_ordner(programm: Programm) -> None:
    """``--ordner`` bestimmt, wo Karten gesucht werden und der Lernstand liegt."""
    anderer = programm.ordner / "anderer"
    anderer.mkdir()
    (anderer / "git.md").write_text(karten("A"), encoding="utf-8")

    ergebnis = programm.starte("lernen", "--ordner", "anderer", eingabe=GUT)

    assert reihenfolge(ergebnis) == ["A"]
    assert (anderer / ".lernstand.json").exists()


def test_lernen_meldet_fehlenden_ordner_und_fehlende_stapel(programm: Programm) -> None:
    """Es gelten dieselben Meldungen wie bei der Übersicht."""
    ohne_ordner = programm.starte("lernen", "--ordner", "gibt-es-nicht")
    ohne_stapel = programm.starte("lernen")

    assert ohne_ordner.exit_code != 0
    assert "Kartenordner nicht gefunden: gibt-es-nicht" in ohne_ordner.fehler
    assert ohne_stapel.exit_code == 0
    assert "Keine Stapel gefunden" in ohne_stapel.ausgabe
