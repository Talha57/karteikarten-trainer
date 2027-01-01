"""Plant, wann eine Karte wiederholt wird.

Reine Rechenlogik: Hinein gehen der bisherige Stand, die Bewertung und das Datum, heraus kommt der
neue Stand. Auf Dateien, Uhr und Terminal greift dieses Modul nicht zu.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import IntEnum


class Bewertung(IntEnum):
    """Die vier Bewertungen. Der Wert ist zugleich die Ziffer, die der Lernende eintippt."""

    NOCHMAL = 1
    SCHWER = 2
    GUT = 3
    EINFACH = 4


# Der Faktor gibt an, wie stark der Abstand einer Karte wächst. Er wird in Hundertsteln gerechnet,
# 250 steht also für 2,5. Mit Kommazahlen käme es zu winzigen Rechenfehlern, weil der Computer
# Werte wie 0,1 nicht genau darstellen kann: Nach fünfmal Einfach wäre 6 × 3 dann
# 18,000000000000004, und das Aufrunden ergäbe 19. Ganze Zahlen bleiben immer genau.
STARTFAKTOR = 250
MINDESTFAKTOR = 130

# Um wie viele Hundertstel jede Bewertung den Faktor ändert. Schwer, Gut und Einfach entsprechen den
# SM-2-Werten 3, 4 und 5. Dass Nochmal den Faktor nicht senkt, ist in ADR 0003 festgelegt.
FAKTORAENDERUNG = {
    Bewertung.NOCHMAL: 0,
    Bewertung.SCHWER: -14,
    Bewertung.GUT: 0,
    Bewertung.EINFACH: 10,
}

# Die beiden festen Abstände in Tagen, bevor der Faktor gilt.
ERSTER_ABSTAND = 1
ZWEITER_ABSTAND = 6


# frozen=True: Ein Stand wird nie geändert, sondern durch einen neuen ersetzt.
@dataclass(frozen=True)
class Kartenstand:
    """Was über den Lernverlauf einer einzelnen Karte bekannt ist."""

    faellig_am: date
    # Der zuletzt geplante Abstand in Tagen.
    abstand: int
    # Der Faktor in Hundertsteln, siehe STARTFAKTOR.
    faktor: int
    # Der Tag der allerersten Bewertung. Er ändert sich nie und dient der Tagesgrenze neuer Karten.
    zuerst_bewertet_am: date

    def ist_faellig(self, heute: date) -> bool:
        """Prüft, ob die geplante Wiederholung erreicht oder überschritten ist."""
        return self.faellig_am <= heute


def plane(bisher: Kartenstand | None, bewertung: Bewertung, heute: date) -> Kartenstand:
    """Berechnet den neuen Stand nach SM-2 (ADR 0003). ``bisher`` ist bei neuen Karten ``None``.

    Der neue Abstand zählt ab ``heute``. Ob die Karte pünktlich oder verspätet bewertet wurde,
    spielt deshalb keine Rolle.
    """
    faktor = STARTFAKTOR if bisher is None else bisher.faktor
    # max() nimmt den größeren Wert und hält den Faktor so mindestens auf dem Mindestfaktor.
    faktor = max(MINDESTFAKTOR, faktor + FAKTORAENDERUNG[bewertung])
    if bisher is None or bewertung is Bewertung.NOCHMAL:
        abstand = ERSTER_ABSTAND
    else:
        abstand = berechne_folgeabstand(bisher.abstand, faktor)
    return Kartenstand(
        faellig_am=heute + timedelta(days=abstand),
        abstand=abstand,
        faktor=faktor,
        zuerst_bewertet_am=heute if bisher is None else bisher.zuerst_bewertet_am,
    )


def berechne_folgeabstand(abstand: int, faktor: int) -> int:
    """Berechnet den Abstand, der bei einer gewussten Karte auf ``abstand`` folgt."""
    # Ein Abstand von 1 Tag kommt nur als erster vor, auch nach Nochmal: Ab 6 Tagen wächst er mit
    # jeder gewussten Wiederholung. Ein eigener Zähler der Wiederholungen ist deshalb unnötig.
    if abstand == ERSTER_ABSTAND:
        return ZWEITER_ABSTAND
    # Teilt durch 100, weil der Faktor in Hundertsteln vorliegt, und rundet dabei auf. // rundet
    # immer ab, bei negativen Zahlen also von der Null weg: -1250 // 100 ergibt -13. Das doppelte
    # Minus macht daraus ein Aufrunden, ganz ohne Kommazahlen.
    return -(-abstand * faktor // 100)
