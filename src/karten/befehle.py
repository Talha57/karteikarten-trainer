"""Befehlszeile des Programms.

Ablauf: Der installierte Befehl ``karten`` ruft ``main`` auf. ``main`` lässt ``argparse`` die
Argumente auswerten. Bisher gibt es noch keine Unterbefehle, deshalb erscheint immer die Hilfe.
"""

import argparse
from collections.abc import Iterable, Sequence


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
    optionen = parser.add_argument_group("Optionen")
    # action="help" gibt die Hilfe aus und beendet das Programm mit Exit-Code 0.
    optionen.add_argument("-h", "--help", action="help", help="Zeigt diese Hilfe an.")
    return parser


def main(argumente: Sequence[str] | None = None) -> int:
    """Startet das Programm und gibt den Exit-Code zurück (0 = Erfolg).

    Ohne ``argumente`` liest argparse die Angaben aus der Befehlszeile. Tests können stattdessen
    eine eigene Liste übergeben.
    """
    parser = erstelle_parser()
    parser.parse_args(argumente)
    parser.print_help()
    return 0
