"""Tests für die Nahtstelle „die Planung“: bisheriger Stand, Bewertung und Datum ergeben den neuen.

Am Ende stehen Tests über das ganze Programm: Sie zeigen, dass der Stand zwischen zwei Aufrufen
vollständig erhalten bleibt. Geprüft wird überall nur, wann eine Karte wieder fällig ist. Wie der
Stand den Faktor speichert, bleibt der Planung überlassen. Die erwarteten Abstände stammen aus
Ticket #7 und ADR 0003.
"""

from datetime import date, timedelta

import pytest
from conftest import Programm

from karten.planung import Bewertung, Kartenstand, plane

TAG_1 = date(2027, 1, 1)

NOCHMAL = Bewertung.NOCHMAL
SCHWER = Bewertung.SCHWER
GUT = Bewertung.GUT
EINFACH = Bewertung.EINFACH


def abstaende(*bewertungen: Bewertung) -> list[int]:
    """Bewertet eine neue Karte immer am Fälligkeitstag und gibt alle Abstände in Tagen zurück."""
    stand: Kartenstand | None = None
    heute = TAG_1
    ergebnis = []
    for bewertung in bewertungen:
        stand = plane(stand, bewertung, heute)
        ergebnis.append((stand.faellig_am - heute).days)
        heute = stand.faellig_am
    return ergebnis


def lerne(programm: Programm, ziffer: str, heute: date) -> None:
    """Deckt die einzige Karte auf und bewertet sie. Das ``q`` beendet die Sitzung in jedem Fall."""
    ergebnis = programm.starte("lernen", eingabe=f"\n{ziffer}\nq\n", heute=heute)
    # Ohne diese Prüfung bliebe unbemerkt, wenn die Karte an diesem Tag gar nicht fällig war.
    assert "Was ist ein Commit?" in ergebnis.ausgabe


def ist_dran(programm: Programm, heute: date) -> bool:
    """Prüft, ob die Karte an diesem Tag abgefragt würde, ohne sie zu bewerten."""
    return "Was ist ein Commit?" in programm.starte("lernen", eingabe="q\n", heute=heute).ausgabe


@pytest.mark.parametrize(
    ("bewertungen", "erwartet"),
    [
        ([GUT] * 4, [1, 6, 15, 38]),
        # Die ersten drei Werte stehen im Ticket. Durch das Aufrunden passen sie aber auch zu leicht
        # falschen Faktoren, erst die beiden weiteren legen +0,10 und -0,14 eindeutig fest.
        ([EINFACH] * 5, [1, 6, 17, 50, 150]),
        ([SCHWER] * 5, [1, 6, 13, 26, 47]),
    ],
    ids=["gut", "einfach", "schwer"],
)
def test_abstaende_wachsen_je_nach_bewertung(
    bewertungen: list[Bewertung], erwartet: list[int]
) -> None:
    """Die ersten beiden Abstände sind fest, danach bestimmt der Faktor das Wachstum."""
    assert abstaende(*bewertungen) == erwartet


def test_nochmal_beginnt_wieder_mit_einem_tag_und_behaelt_den_faktor() -> None:
    """Nach 1 und 6 Tagen gilt wieder der alte Faktor: hier 2,5, also 6 × 2,5 = 15."""
    assert abstaende(GUT, GUT, GUT, NOCHMAL, GUT, GUT) == [1, 6, 15, 1, 6, 15]
    # Mit dem auf 2,6 gestiegenen Faktor: 6 × 2,6 = 15,6, aufgerundet 16.
    assert abstaende(EINFACH, NOCHMAL, GUT, GUT) == [1, 1, 6, 16]
    # Auch eine neue oder mehrfach vergessene Karte beginnt mit 1 und 6 Tagen.
    assert abstaende(NOCHMAL, NOCHMAL, GUT, GUT) == [1, 1, 6, 15]


def test_faktor_sinkt_nie_unter_den_mindestwert() -> None:
    """Nach vielen Bewertungen mit Schwer gilt der Faktor 1,3: 6 × 1,3 = 7,8, aufgerundet 8.

    Die Folge ist so lang, weil die 8 allein auch zu einem Faktor von 1,2 passen würde.

    Nochmal setzt den Abstand zurück, ohne den Faktor zu ändern. So lässt er sich an einem kleinen
    Abstand ablesen.
    """
    assert abstaende(*[SCHWER] * 20, NOCHMAL, *[GUT] * 6)[-7:] == [1, 6, 8, 11, 15, 20, 26]


def test_verspaetete_bewertung_aendert_den_abstand_nicht() -> None:
    """Gezählt wird ab dem Tag der Bewertung, nicht ab dem Tag, an dem die Karte fällig war."""
    stand = plane(plane(None, GUT, TAG_1), GUT, date(2027, 1, 2))
    assert stand.faellig_am == date(2027, 1, 8)

    # Pünktlich ergäbe 6 × 2,5 = 15 Tage, also den 23. Januar. Zehn Tage später sind es ebenso 15.
    assert plane(stand, GUT, date(2027, 1, 8)).faellig_am == date(2027, 1, 23)
    assert plane(stand, GUT, date(2027, 1, 18)).faellig_am == date(2027, 2, 2)


def test_programm_zeigt_zweimal_gewusste_karte_erst_nach_sechs_tagen(programm: Programm) -> None:
    """Der Lernende bewertet zweimal mit Gut, am 1. und am 2. Januar."""
    programm.schreibe("git.md", "## Was ist ein Commit?\nEin Stand.\n")
    lerne(programm, "3", date(2027, 1, 1))
    lerne(programm, "3", date(2027, 1, 2))

    assert not ist_dran(programm, date(2027, 1, 7))
    assert ist_dran(programm, date(2027, 1, 8))


def test_programm_rechnet_auch_nach_vielen_gespeicherten_bewertungen_genau(
    programm: Programm,
) -> None:
    """Fünfmal Einfach erhöht den Faktor von 2,5 auf genau 3, auf 6 Tage folgen also 18.

    Mit Kommazahlen wären es durch Rechenfehler 19. Nochmal dazwischen ändert den Faktor nicht und
    hält die Abstände kurz.
    """
    programm.schreibe("git.md", "## Was ist ein Commit?\nEin Stand.\n")
    heute = TAG_1
    for ziffer in ["4", "1"] * 5 + ["3"]:
        lerne(programm, ziffer, heute)
        # Nach sieben Tagen ist die Karte immer fällig, denn die Abstände sind hier 1 oder 6 Tage.
        heute += timedelta(days=7)
    lerne(programm, "3", heute)

    assert not ist_dran(programm, heute + timedelta(days=17))
    assert ist_dran(programm, heute + timedelta(days=18))
