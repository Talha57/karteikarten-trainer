"""Tests für die Tagesgrenze neuer Karten über die Nahtstelle „das ganze Programm“.

Die Zahlen stehen absichtlich ausgeschrieben da, statt die Konstante aus dem Programm zu nutzen:
Sonst bliebe jeder Test auch mit einer versehentlich geänderten Grenze grün.
"""

from datetime import date

from conftest import Programm
from test_lernen import GUT, TAG_1, TAG_2, karten, reihenfolge, zaehle


def namen(buchstabe: str, anzahl: int) -> list[str]:
    """Erzeugt Kartennamen: ``namen("A", 3)`` ergibt A1, A2 und A3."""
    return [f"{buchstabe}{nummer}" for nummer in range(1, anzahl + 1)]


def test_am_ersten_tag_kommen_genau_20_neue_karten(programm: Programm) -> None:
    """Gezeigt werden die ersten 20 in der Reihenfolge der Datei."""
    programm.schreibe("git.md", karten(*namen("A", 25)))

    ergebnis = programm.starte("lernen", eingabe=GUT * 20)

    assert "Noch 20 Karten" in ergebnis.ausgabe
    assert reihenfolge(ergebnis) == namen("A", 20)
    assert "Geschafft, alle Karten dieser Sitzung sind gelernt." in ergebnis.ausgabe


def test_zweiter_aufruf_am_selben_tag_zeigt_keine_neuen_karten(programm: Programm) -> None:
    """Die Grenze gilt für den Tag, nicht für die einzelne Sitzung."""
    programm.schreibe("git.md", karten(*namen("A", 25)))
    programm.starte("lernen", eingabe=GUT * 20)

    assert reihenfolge(programm.starte("lernen")) == []


def test_nach_einem_abbruch_bleibt_der_rest_der_tagesgrenze(programm: Programm) -> None:
    """Es zählen die bewerteten Karten, nicht die gezeigten: Nach 8 sind noch 12 möglich."""
    programm.schreibe("git.md", karten(*namen("A", 25)))
    programm.starte("lernen", eingabe=GUT * 8 + "\nq\n")

    ergebnis = programm.starte("lernen", eingabe=GUT * 12)

    assert reihenfolge(ergebnis) == namen("A", 20)[8:]


def test_am_naechsten_tag_folgt_der_rest_nach_den_faelligen(programm: Programm) -> None:
    """Mit einem neuen Kalendertag beginnt die Zählung von vorn."""
    programm.schreibe("git.md", karten(*namen("A", 25)))
    programm.starte("lernen", eingabe=GUT * 20, heute=TAG_1)

    ergebnis = programm.starte("lernen", eingabe=GUT * 25, heute=TAG_2)

    assert reihenfolge(ergebnis) == namen("A", 25)


def test_faellige_karten_sind_unbegrenzt_und_zaehlen_nicht_mit(programm: Programm) -> None:
    """Die Grenze betrifft nur neue Karten, egal wie viele fällige am selben Tag bewertet werden."""
    programm.schreibe("git.md", karten(*namen("A", 45)))
    programm.starte("lernen", eingabe=GUT * 20, heute=TAG_1)

    # Erst nur die 20 fälligen bewerten. Die neuen müssen danach noch alle möglich sein.
    programm.starte("lernen", eingabe=GUT * 20 + "q\n", heute=TAG_2)
    neue = programm.starte("lernen", eingabe=GUT * 20, heute=TAG_2)
    assert reihenfolge(neue) == namen("A", 40)[20:]

    # Alle 40 unterschiedlich alten Karten liegen nun weit zurück und sind zusammen fällig.
    viel_spaeter = date(2028, 1, 1)
    alle = programm.starte("lernen", eingabe=GUT * 45, heute=viel_spaeter)
    assert sorted(reihenfolge(alle)) == sorted(namen("A", 45))


def test_grenze_gilt_fuer_alle_stapel_zusammen(programm: Programm) -> None:
    """Auch bewertete Karten, deren Datei inzwischen fehlt, zählen am selben Tag noch mit."""
    programm.schreibe("a.md", karten(*namen("A", 15)))
    programm.schreibe("b.md", karten(*namen("B", 15)))

    erste = programm.starte("lernen", eingabe=GUT * 15 + "q\n")
    assert reihenfolge(erste) == [*namen("A", 15), "B1"]

    (programm.ordner / "a.md").unlink()
    zweite = programm.starte("lernen", eingabe=GUT * 5)
    assert reihenfolge(zweite) == namen("B", 5)


def test_status_zaehlt_neue_karten_unabhaengig_von_der_grenze(programm: Programm) -> None:
    """Die Übersicht zeigt auch die neuen Karten, die heute nicht mehr drankommen."""
    programm.schreibe("git.md", karten(*namen("A", 45)))
    assert zaehle(programm, TAG_1) == [["git", "0", "45", "45"]]

    programm.starte("lernen", eingabe=GUT * 20)

    assert zaehle(programm, TAG_1) == [["git", "0", "25", "45"]]


def test_meldung_nennt_die_tagesgrenze_als_grund(programm: Programm) -> None:
    """Ohne den Grund wirkte es wie ein Fehler, dass die Übersicht noch neue Karten zeigt."""
    programm.schreibe("git.md", karten(*namen("A", 21)))
    programm.starte("lernen", eingabe=GUT * 20)

    ergebnis = programm.starte("lernen")

    assert ergebnis.exit_code == 0
    assert "Heute steht nichts mehr an" in ergebnis.ausgabe
    assert "Tagesgrenze von 20 neuen Karten" in ergebnis.ausgabe


def test_meldung_ohne_zurueckgehaltene_karten_nennt_keine_grenze(programm: Programm) -> None:
    """Sind alle Karten bewertet, ist die Grenze nicht der Grund, auch wenn sie erreicht ist."""
    programm.schreibe("git.md", karten(*namen("A", 20)))
    programm.starte("lernen", eingabe=GUT * 20)

    ergebnis = programm.starte("lernen")

    assert "Heute steht nichts an." in ergebnis.ausgabe
    assert "Tagesgrenze" not in ergebnis.ausgabe


def test_mitternacht_zwischen_zwei_bewertungen(programm: Programm) -> None:
    """Jede Karte zählt zu dem Tag, an dem sie bewertet wurde, nicht zum Beginn der Sitzung."""
    programm.schreibe("git.md", karten(*(f"K{nummer}" for nummer in range(25))))
    # Der erste Tag gilt beim Start und bei der ersten Bewertung, danach ist Mitternacht vorbei.
    tage = iter([TAG_1, TAG_1])

    programm.starte("lernen", eingabe=GUT * 2 + "q\n", heute=lambda: next(tage, TAG_2))

    # Nur die erste Karte ist am zweiten Tag fällig. Die zweite verbraucht dort eine von 20 neuen.
    assert zaehle(programm, TAG_2) == [["git", "1", "23", "25"]]
    assert "Noch 20 Karten" in programm.starte("lernen", eingabe="q\n", heute=TAG_2).ausgabe
