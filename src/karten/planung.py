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


# frozen=True: Ein Stand wird nie geändert, sondern durch einen neuen ersetzt.
@dataclass(frozen=True)
class Kartenstand:
    """Was über den Lernverlauf einer einzelnen Karte bekannt ist."""

    faellig_am: date

    def ist_faellig(self, heute: date) -> bool:
        """Prüft, ob die geplante Wiederholung erreicht oder überschritten ist."""
        return self.faellig_am <= heute


def plane(bisher: Kartenstand | None, bewertung: Bewertung, heute: date) -> Kartenstand:
    """Berechnet den neuen Stand einer Karte. ``bisher`` ist bei einer neuen Karte ``None``.

    Vorläufig ist jede Karte am nächsten Tag wieder fällig, unabhängig von Stand und Bewertung.
    Die wachsenden Abstände nach SM-2 (ADR 0003) folgen mit Ticket #7.
    """
    return Kartenstand(faellig_am=heute + timedelta(days=1))
