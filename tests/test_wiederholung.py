"""Tests für die Wiederholung nicht gewusster Karten über die Nahtstelle „das ganze Programm“."""

import re

from conftest import Programm
from test_lernen import GUT, TAG_1, TAG_2, karten, reihenfolge, zaehle

# Aufdecken und mit Nochmal oder Einfach bewerten.
NOCHMAL = "\n1\n"
EINFACH = "\n4\n"


def test_nochmal_karte_kommt_nach_allen_uebrigen_wieder(programm: Programm) -> None:
    """Sie erscheint nicht sofort, sondern erst am Ende der Sitzung."""
    programm.schreibe("git.md", karten("A", "B", "C"))

    ergebnis = programm.starte("lernen", eingabe=NOCHMAL + GUT * 3)

    assert ergebnis.exit_code == 0
    assert reihenfolge(ergebnis) == ["A", "B", "C", "A"]


def test_wiederholung_bis_die_karte_gewusst_wird(programm: Programm) -> None:
    """Erst Schwer, Gut oder Einfach beendet die Wiederholung."""
    programm.schreibe("git.md", karten("A", "B", "C"))

    ergebnis = programm.starte(
        "lernen", eingabe=NOCHMAL * 3 + NOCHMAL * 3 + "\n2\n" + GUT + EINFACH
    )

    assert reihenfolge(ergebnis) == ["A", "B", "C"] * 3
    assert "Geschafft" in ergebnis.ausgabe


def test_wiederholungen_in_der_reihenfolge_ihrer_bewertung(programm: Programm) -> None:
    """Wer zuletzt mit Nochmal bewertet wurde, kommt zuletzt, auch bei weiteren Wiederholungen."""
    programm.schreibe("git.md", karten("A", "B", "C", "D"))

    ergebnis = programm.starte(
        "lernen",
        # A und C nicht gewusst, B und D gewusst, dann A noch einmal nicht gewusst.
        eingabe=NOCHMAL + GUT + NOCHMAL + GUT + NOCHMAL + GUT * 2,
    )

    assert reihenfolge(ergebnis) == ["A", "B", "C", "D", "A", "C", "A"]


def test_fuer_die_planung_zaehlt_nur_die_erste_bewertung(programm: Programm) -> None:
    """Auch mit Einfach in der Wiederholung ist die Karte am nächsten Tag fällig."""
    programm.schreibe("git.md", karten("A"))

    programm.starte("lernen", eingabe=NOCHMAL + EINFACH, heute=TAG_1)

    assert zaehle(programm, TAG_1) == [["git", "0", "0", "1"]]
    assert zaehle(programm, TAG_2) == [["git", "1", "0", "1"]]


def test_ausstehende_wiederholungen_zaehlen_als_verbleibend(programm: Programm) -> None:
    """Nach Nochmal sinkt die Zahl nicht, weil die Karte noch einmal kommt."""
    programm.schreibe("git.md", karten("A", "B"))

    ergebnis = programm.starte("lernen", eingabe=NOCHMAL + GUT + NOCHMAL + GUT)

    assert re.findall(r"Noch \d+ Karten?", ergebnis.ausgabe) == [
        "Noch 2 Karten",
        "Noch 2 Karten",
        "Noch 1 Karte",
        "Noch 1 Karte",
    ]


def test_nach_q_entfallen_ausstehende_wiederholungen(programm: Programm) -> None:
    """Am selben Tag kommt die Karte nicht wieder, am nächsten ist sie fällig."""
    programm.schreibe("git.md", karten("A", "B"))

    # Abbruch mitten in der Wiederholung von A.
    abgebrochen = programm.starte("lernen", eingabe=NOCHMAL + GUT + "\nq\n", heute=TAG_1)

    assert abgebrochen.exit_code == 0
    assert reihenfolge(abgebrochen) == ["A", "B", "A"]
    assert "Heute steht nichts an" in programm.starte("lernen", heute=TAG_1).ausgabe
    assert reihenfolge(programm.starte("lernen", eingabe="q\n", heute=TAG_2)) == ["A"]


def test_wiederholung_nach_mitternacht_plant_nicht_neu(programm: Programm) -> None:
    """Auch ein erneutes Nochmal am nächsten Tag verschiebt die Fälligkeit nicht."""
    programm.schreibe("git.md", karten("A"))
    # Der erste Tag gilt beim Start und bei der ersten Bewertung, danach ist Mitternacht vorbei.
    tage = iter([TAG_1, TAG_1])

    programm.starte("lernen", eingabe="\n1\n\n1\n\n4\n", heute=lambda: next(tage, TAG_2))

    assert zaehle(programm, TAG_2) == [["git", "1", "0", "1"]]
