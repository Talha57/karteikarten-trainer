"""Befehlszeile des Programms.

Ablauf: Der installierte Befehl ``karten`` ruft ``main`` auf. ``main`` lässt ``argparse`` die
Argumente auswerten und startet den gewählten Befehl. Ohne Befehl erscheint die Hilfe.
"""

import argparse
import io
import sys
from collections.abc import Iterable, Sequence
from datetime import date
from pathlib import Path

from karten.stapel import Stapel, lies_stapel


class DeutscheHilfe(argparse.HelpFormatter):
    """Hilfetext mit „Aufruf:“ statt des englischen „usage:“, das argparse sonst voranstellt."""

    def add_usage(
        self,
        usage: str | None,
        actions: Iterable[argparse.Action],
        groups: Iterable[argparse._MutuallyExclusiveGroup],
        prefix: str | None = None,
    ) -> None:
        """Übergibt den deutschen Vorsatz, falls kein anderer verlangt ist."""
        super().add_usage(usage, actions, groups, "Aufruf: " if prefix is None else prefix)


def erstelle_parser() -> argparse.ArgumentParser:
    """Beschreibt, welche Argumente der Befehl ``karten`` versteht."""
    parser = argparse.ArgumentParser(
        # Ohne prog stünde in der Hilfe der Name der gestarteten Datei, z. B. "karten.exe".
        prog="karten",
        description="Fragt Karten aus Markdown-Dateien ab und plant ihre Wiederholung.",
        formatter_class=DeutscheHilfe,
        # Die eingebaute Hilfe-Option hat englische Texte. Sie wird unten selbst angelegt.
        add_help=False,
    )
    ergaenze_hilfe_option(parser)

    # dest="befehl" legt fest, unter welchem Namen der gewählte Befehl im Ergebnis steht.
    # metavar ersetzt in der Hilfe die Aufzählung {status} durch ein lesbares Wort.
    befehle = parser.add_subparsers(title="Befehle", dest="befehl", metavar="Befehl")

    beschreibung = "Zeigt je Stapel die Zahl der fälligen, neuen und aller Karten."
    status = befehle.add_parser(
        "status",
        help=beschreibung,
        description=beschreibung,
        formatter_class=DeutscheHilfe,
        add_help=False,
    )
    ergaenze_hilfe_option(status).add_argument(
        "--ordner",
        # argparse wandelt den Text damit gleich in einen Pfad um.
        type=Path,
        # Path() steht für den aktuellen Ordner.
        default=Path(),
        metavar="PFAD",
        help="Kartenordner mit den Stapeln. Ohne Angabe gilt der aktuelle Ordner.",
    )
    return parser


def ergaenze_hilfe_option(parser: argparse.ArgumentParser) -> argparse._ArgumentGroup:
    """Legt die Gruppe „Optionen“ mit ``--help`` an und gibt sie für weitere Optionen zurück."""
    optionen = parser.add_argument_group("Optionen")
    # action="help" gibt die Hilfe aus und beendet das Programm mit Exit-Code 0.
    optionen.add_argument("-h", "--help", action="help", help="Zeigt diese Hilfe an.")
    return optionen


def zeige_status(ordner: Path) -> int:
    """Gibt die Übersicht über alle Stapel aus und liefert den Exit-Code."""
    if not ordner.is_dir():
        # Fehler gehen nach stderr, damit sie beim Umleiten der Ausgabe sichtbar bleiben.
        print(f"Kartenordner nicht gefunden: {ordner}", file=sys.stderr)
        return 1
    alle_stapel = lies_stapel(ordner)
    if not alle_stapel:
        # resolve() macht aus "." den vollständigen Pfad, damit klar ist, wo gesucht wurde.
        print(f"Keine Stapel gefunden in: {ordner.resolve()}")
        return 0
    print(formatiere_uebersicht(alle_stapel))
    return 0


def formatiere_uebersicht(alle_stapel: list[Stapel]) -> str:
    """Baut die Tabelle mit einer Zeile je Stapel und der Summe darunter.

    Erwartet mindestens einen Stapel.
    """
    # Ohne Lernstand ist jede Karte neu und keine fällig. Das ändert sich mit "karten lernen".
    zeilen = [(stapel.name, 0, len(stapel.karten), len(stapel.karten)) for stapel in alle_stapel]
    # zip(*zeilen) macht aus Zeilen Spalten. Die erste Spalte enthält die Namen und entfällt.
    _, *zahlenspalten = zip(*zeilen, strict=True)
    faellig, neu, gesamt = (sum(spalte) for spalte in zahlenspalten)

    tabelle = [("Stapel", "Fällig", "Neu", "Gesamt"), *zeilen, ("Summe", faellig, neu, gesamt)]
    # Die Namensspalte richtet sich nach dem längsten Eintrag.
    breite = max(len(name) for name, *_ in tabelle)
    # :<{breite} füllt rechts mit Leerzeichen auf (linksbündig), :>6 links (rechtsbündig).
    return "\n".join(f"{name:<{breite}}  {f:>6}  {n:>6}  {g:>6}" for name, f, n, g in tabelle)


def main(argumente: Sequence[str] | None = None, heute: date | None = None) -> int:
    """Startet das Programm und gibt den Exit-Code zurück (0 = Erfolg).

    Ohne ``argumente`` liest argparse die Angaben aus der Befehlszeile. Tests können stattdessen
    eine eigene Liste übergeben und mit ``heute`` das Datum festlegen. Das Datum wird erst wirksam,
    sobald es einen Lernstand gibt, denn vorher kann keine Karte fällig sein.
    """
    # Umgeleitete Ausgaben nutzen unter Windows mit Python 3.14 eine Kodierung, die viele Zeichen
    # nicht kennt. errors="replace" gibt dafür "?" aus, statt das Programm abzubrechen. Die
    # Typprüfung von sys.stdout ist nötig, weil nur TextIOWrapper reconfigure() anbietet.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")

    parser = erstelle_parser()
    angaben = parser.parse_args(argumente)
    if angaben.befehl == "status":
        return zeige_status(angaben.ordner)
    parser.print_help()
    return 0
