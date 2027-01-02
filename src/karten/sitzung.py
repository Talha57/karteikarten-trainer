"""Führt eine Sitzung durch: wählt die Karten aus und fragt sie nacheinander ab.

Ablauf je Karte: Frage zeigen, auf Enter warten, Antwort zeigen, Bewertung einlesen, neuen Stand
planen und speichern. Nicht gewusste Karten kommen am Ende wieder, ohne neue Planung. An jeder
Eingabestelle beendet ``q`` die Sitzung (ADR 0007). Strg+C und das Ende der Eingabe wirken genauso.
"""

from collections import deque
from collections.abc import Callable, Collection, Iterable
from datetime import date

from karten.ausgabe import gib_aus
from karten.lernstand import Lernstand
from karten.planung import Bewertung, plane
from karten.stapel import Karte, Stapel

# Ergibt "1 = Nochmal, 2 = Schwer, 3 = Gut, 4 = Einfach".
ZIFFERN = ", ".join(f"{bewertung.value} = {bewertung.name.capitalize()}" for bewertung in Bewertung)

# So viele neue Karten kommen pro Kalendertag höchstens dran, über alle Stapel zusammen (ADR 0007).
TAGESGRENZE = 20


class SitzungBeendet(Exception):
    """Der Lernende möchte aufhören. So endet die Sitzung von jeder Eingabestelle aus."""


def waehle_karten(alle_stapel: Iterable[Stapel], lernstand: Lernstand, heute: date) -> list[Karte]:
    """Stellt die Karten einer Sitzung zusammen: erst die fälligen, dann die neuen.

    Die am längsten überfälligen stehen vorn, die neuen in der Reihenfolge der Datei. Neue Karten
    gibt es nur, bis die Tagesgrenze erreicht ist. Fällige sind nicht begrenzt.
    """
    faellige: list[tuple[date, Karte]] = []
    neue: list[Karte] = []
    for stapel in alle_stapel:
        for karte in stapel.karten:
            stand = lernstand.hole(karte)
            if stand is None:
                neue.append(karte)
            elif stand.ist_faellig(heute):
                faellige.append((stand.faellig_am, karte))
    # Sortiert nur nach dem Datum. Karten mit gleichem Datum behalten ihre Reihenfolge.
    faellige.sort(key=lambda eintrag: eintrag[0])
    # Der Lernstand zählt über alle Stapel, auch wenn hier nur ein Teil davon übergeben wurde.
    # max verhindert eine negative Zahl: neue[:-1] ließe sonst nur die letzte Karte weg.
    noch_erlaubt = max(0, TAGESGRENZE - lernstand.zaehle_erstmals_bewertete(heute))
    return [karte for _, karte in faellige] + neue[:noch_erlaubt]


def fuehre_sitzung(karten: list[Karte], lernstand: Lernstand, heute: Callable[[], date]) -> None:
    """Fragt die Karten ab und wiederholt nicht gewusste am Ende, bis sie gewusst werden.

    Nur die erste Bewertung einer Karte wird geplant und sofort gespeichert. Sonst gälte eine eben
    gelesene Antwort als gewusst (ADR 0007). ``heute`` wird je Bewertung neu abgefragt: Nach
    Mitternacht zählt schon der neue Tag.
    """
    # Eine Warteschlange: Vorn wird die nächste Karte entnommen, hinten kommen Wiederholungen dazu.
    # Der Wahrheitswert sagt, ob die Karte in dieser Sitzung schon einmal bewertet wurde.
    offen = deque((karte, False) for karte in karten)
    try:
        while offen:
            karte, ist_wiederholung = offen.popleft()
            # + 1, weil die gerade gezeigte Karte mitzählt, aber schon entnommen ist.
            bewertung = frage_ab(karte, verbleibend=len(offen) + 1)
            if not ist_wiederholung:
                lernstand.setze(karte, plane(lernstand.hole(karte), bewertung, heute()))
            if bewertung is Bewertung.NOCHMAL:
                offen.append((karte, True))
    # KeyboardInterrupt entsteht bei Strg+C, auch zwischen zwei Eingaben. EOFError löst input() aus,
    # wenn keine Eingabe mehr kommen kann, z. B. nach Strg+Z und Enter (Linux: Strg+D).
    except SitzungBeendet, KeyboardInterrupt, EOFError:
        gib_aus("\nSitzung beendet. Deine Bewertungen sind gespeichert.")
    else:
        gib_aus("\nGeschafft, alle Karten dieser Sitzung sind gelernt.")


def frage_ab(karte: Karte, verbleibend: int) -> Bewertung:
    """Zeigt eine Karte und gibt die Bewertung des Lernenden zurück."""
    anzahl = "1 Karte" if verbleibend == 1 else f"{verbleibend} Karten"
    gib_aus(f"\n[{karte.stapel}] Noch {anzahl}\n\n{karte.frage}\n")
    # Die leere Eingabe ist Enter allein.
    lies_eingabe("Enter = Aufdecken, q = Beenden: ", erlaubt=[""])
    gib_aus(f"\n{karte.antwort}\n")
    ziffer = lies_eingabe(
        f"{ZIFFERN}, q = Beenden: ", erlaubt=[str(bewertung.value) for bewertung in Bewertung]
    )
    return Bewertung(int(ziffer))


def lies_eingabe(aufforderung: str, erlaubt: Collection[str]) -> str:
    """Fragt so lange, bis eine erlaubte Eingabe kommt. ``q`` löst ``SitzungBeendet`` aus."""
    while True:
        eingabe = input(aufforderung).strip()
        if eingabe.lower() == "q":
            raise SitzungBeendet
        if eingabe in erlaubt:
            return eingabe
        gib_aus("Ungültige Eingabe.")
