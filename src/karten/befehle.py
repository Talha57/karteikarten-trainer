"""Befehlszeile des Programms.

Ablauf: Der installierte Befehl ``karten`` ruft ``main`` auf. ``main`` lässt ``argparse`` die
Argumente auswerten und startet den gewählten Befehl. Ohne Befehl erscheint die Hilfe.
"""

import argparse
import io
import sys
import unicodedata
from collections.abc import Callable, Iterable, Sequence
from datetime import date
from pathlib import Path
from typing import Any, NoReturn

from karten.ausgabe import ersetze_steuerzeichen, gib_aus
from karten.lernstand import Lernstand, LernstandFehler
from karten.sitzung import TAGESGRENZE, fuehre_sitzung, waehle_karten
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


class SichererParser(argparse.ArgumentParser):
    """Parser, der auch in den Fehlermeldungen von argparse Steuerzeichen ersetzt (ADR 0024).

    Diese Meldungen zitieren die Befehlszeile und laufen nicht über ``gib_aus``. Die Parser der
    einzelnen Befehle übernehmen die Klasse von selbst.

    Manche Werte wandelt argparse mit ``repr`` um, bevor ``error`` die Meldung bekommt. Aus ESC sind
    dann die vier Zeichen ``\\x1b`` geworden. In der fertigen Meldung lässt sich das nicht sicher
    von einem wörtlich eingegebenen ``\\x1b`` unterscheiden. Deshalb wertet ``error`` die Angaben
    ein zweites Mal aus, diesmal mit ersetzten Steuerzeichen (ADR 0026).
    """

    # Die Angaben, die dieser Parser zuletzt ausgewertet hat.
    _angaben: tuple[str, ...] = ()

    # Any, weil argparse den Typ des Ergebnisses vom Typ von namespace abhängig macht. Hier wird
    # beides nur durchgereicht.
    def parse_known_args(
        self, args: Iterable[str] | None = None, namespace: Any = None
    ) -> tuple[Any, list[str]]:
        """Merkt sich die Angaben für ``error`` und wertet sie aus."""
        # Ohne args gilt wie bei argparse die Befehlszeile. sys.argv[0] ist der Programmname.
        angaben = sys.argv[1:] if args is None else args
        # Leerzeichen am Rand stammen meist vom Kopieren und gehören nicht zur Angabe.
        self._angaben = tuple(angabe.strip() for angabe in angaben)
        return super().parse_known_args(self._angaben, namespace)

    def error(self, message: str) -> NoReturn:
        """Gibt die Meldung aus und beendet das Programm mit Exit-Code 2."""
        ersetzt = tuple(ersetze_steuerzeichen(angabe) for angabe in self._angaben)
        if ersetzt != self._angaben:
            # Derselbe Fehler tritt erneut auf und führt wieder hierher, nun mit "�" in der Meldung.
            # Dann gibt es nichts mehr zu ersetzen, und das Programm endet unten.
            self.parse_known_args(ersetzt)
        # Ersetzt wird auch hier, falls die zweite Auswertung wider Erwarten ohne Fehler endet.
        super().error(ersetze_steuerzeichen(message))


def erstelle_parser() -> argparse.ArgumentParser:
    """Beschreibt, welche Argumente der Befehl ``karten`` versteht."""
    # Die Typangabe ist für mypy nötig. Ohne sie gälte der Typ SichererParser auch für das Ergebnis
    # von add_subparsers, und das passte nicht zu ergaenze_befehl.
    parser: argparse.ArgumentParser = SichererParser(
        # Ohne prog stünde in der Hilfe der Name der gestarteten Datei, z. B. "karten.exe".
        prog="karten",
        description="Fragt Karten aus Markdown-Dateien ab und plant ihre Wiederholung.",
        formatter_class=DeutscheHilfe,
        # Die eingebaute Hilfe-Option hat englische Texte. Sie wird unten selbst angelegt.
        add_help=False,
    )
    ergaenze_hilfe_option(parser)

    # dest="befehl" legt fest, unter welchem Namen der gewählte Befehl im Ergebnis steht.
    # metavar ersetzt in der Hilfe die Aufzählung {lernen,status} durch ein lesbares Wort.
    befehle = parser.add_subparsers(title="Befehle", dest="befehl", metavar="Befehl")

    lernen = ergaenze_befehl(
        befehle, "lernen", "Fragt fällige und neue Karten ab und speichert die Bewertungen."
    )
    # Ohne eigene Gruppe stünde in der Hilfe die englische Überschrift "positional arguments".
    lernen.add_argument_group("Argumente").add_argument(
        "stapel",
        # "?" macht die Angabe freiwillig. Fehlt sie, steht im Ergebnis None.
        nargs="?",
        metavar="Stapel",
        help="Name des Stapels, also der Dateiname ohne Endung. Enthält er Leerzeichen, gehört er "
        "in Anführungszeichen. Ohne Angabe werden alle Stapel gelernt.",
    )
    ergaenze_befehl(
        befehle, "status", "Zeigt je Stapel die Zahl der fälligen, neuen und aller Karten."
    )
    return parser


def ergaenze_befehl(
    befehle: argparse._SubParsersAction[argparse.ArgumentParser], name: str, beschreibung: str
) -> argparse.ArgumentParser:
    """Legt einen Befehl mit ``--help`` und ``--ordner`` an und gibt seinen Parser zurück."""
    befehl = befehle.add_parser(
        name,
        help=beschreibung,
        description=beschreibung,
        formatter_class=DeutscheHilfe,
        add_help=False,
    )
    ergaenze_hilfe_option(befehl).add_argument(
        "--ordner",
        # argparse wandelt den Text damit gleich in einen Pfad um.
        type=Path,
        # Path() steht für den aktuellen Ordner.
        default=Path(),
        metavar="PFAD",
        help="Kartenordner mit den Stapeln. Ohne Angabe gilt der aktuelle Ordner.",
    )
    return befehl


def ergaenze_hilfe_option(parser: argparse.ArgumentParser) -> argparse._ArgumentGroup:
    """Legt die Gruppe „Optionen“ mit ``--help`` an und gibt sie für weitere Optionen zurück."""
    optionen = parser.add_argument_group("Optionen")
    # action="help" gibt die Hilfe aus und beendet das Programm mit Exit-Code 0.
    optionen.add_argument("-h", "--help", action="help", help="Zeigt diese Hilfe an.")
    return optionen


def fuehre_befehl_aus(
    befehl: str, ordner: Path, stapelname: str | None, heute: Callable[[], date]
) -> int:
    """Liest den Kartenordner ein, startet den Befehl und liefert den Exit-Code.

    Mit ``stapelname`` gilt der Befehl nur für diesen Stapel, mit ``None`` für alle.
    """
    if not ordner.is_dir():
        # Fehler gehen nach stderr, damit sie beim Umleiten der Ausgabe sichtbar bleiben.
        gib_aus(f"Kartenordner nicht gefunden: {ordner}", ziel=sys.stderr)
        return 1
    alle_stapel, meldungen = lies_stapel(ordner)
    for meldung in meldungen:
        # Fehler in Kartendateien sind harmlos: melden und mit den übrigen Karten weitermachen.
        gib_aus(meldung, ziel=sys.stderr)
    if stapelname is not None:
        gesucht = [
            stapel
            for stapel in alle_stapel
            if vereinheitliche(stapel.name) == vereinheitliche(stapelname)
        ]
        if not gesucht:
            melde_unbekannten_stapel(stapelname, ordner, alle_stapel)
            return 1
        alle_stapel = gesucht
    # Steht vor der Frage nach Stapeln, damit ein beschädigter Lernstand in jedem Fall auffällt.
    lernstand = Lernstand(ordner)
    if not alle_stapel:
        # resolve() macht aus "." den vollständigen Pfad, damit klar ist, wo gesucht wurde.
        gib_aus(f"Keine Stapel gefunden in: {ordner.resolve()}")
        return 0

    if befehl == "lernen":
        lerne(alle_stapel, stapelname, lernstand, heute)
    else:
        gib_aus(formatiere_uebersicht(alle_stapel, lernstand, heute()))
    return 0


def vereinheitliche(name: str) -> str:
    """Bringt einen Namen in eine einheitliche Zeichenform, damit gleich Aussehendes gleich ist.

    Ein „ü“ lässt sich als ein Zeichen speichern oder zerlegt als „u“ mit angehängten Punkten. Von
    macOS stammende Dateinamen sind oft zerlegt, die Tastatur liefert dagegen ein Zeichen. NFC ist
    die zusammengesetzte Form. Sie dient nur dem Vergleich, der Lernstand nutzt weiter den Namen
    der Datei.
    """
    return unicodedata.normalize("NFC", name)


def melde_unbekannten_stapel(stapelname: str, ordner: Path, vorhandene: list[Stapel]) -> None:
    """Meldet, dass es den Stapel nicht gibt, und zählt die vorhandenen auf."""
    # Je Stapel eine Zeile, weil Namen selbst Leerzeichen und Kommas enthalten können.
    namen = "\n".join(f"  {stapel.name}" for stapel in vorhandene) or "  (keine)"
    gib_aus(
        f"Stapel „{stapelname}“ nicht gefunden in: {ordner.resolve()}\nVorhandene Stapel:\n{namen}",
        ziel=sys.stderr,
    )


def lerne(
    alle_stapel: list[Stapel],
    stapelname: str | None,
    lernstand: Lernstand,
    heute: Callable[[], date],
) -> None:
    """Startet eine Sitzung oder meldet, dass nichts ansteht."""
    karten = waehle_karten(alle_stapel, lernstand, heute())
    # In anderen Stapeln kann noch etwas anstehen, deshalb nennt die Meldung den gewählten.
    wo = "" if stapelname is None else f" im Stapel „{stapelname}“"
    if karten:
        fuehre_sitzung(karten, lernstand, heute)
    # Gibt es trotz leerer Auswahl noch neue Karten, kann nur die Tagesgrenze sie zurückhalten.
    elif any(lernstand.hole(karte) is None for stapel in alle_stapel for karte in stapel.karten):
        gib_aus(
            f"Heute steht{wo} nichts mehr an: Die Tagesgrenze von {TAGESGRENZE} neuen Karten "
            "ist erreicht. Weitere neue Karten folgen morgen."
        )
    else:
        gib_aus(f"Heute steht{wo} nichts an.")


def zaehle_karten(stapel: Stapel, lernstand: Lernstand, heute: date) -> tuple[int, int, int]:
    """Zählt die fälligen, neuen und alle Karten eines Stapels."""
    staende = [lernstand.hole(karte) for karte in stapel.karten]
    faellig = sum(stand is not None and stand.ist_faellig(heute) for stand in staende)
    return faellig, staende.count(None), len(staende)


def formatiere_uebersicht(alle_stapel: list[Stapel], lernstand: Lernstand, heute: date) -> str:
    """Baut die Tabelle mit einer Zeile je Stapel und der Summe darunter.

    Erwartet mindestens einen Stapel.
    """
    zeilen = [(stapel.name, *zaehle_karten(stapel, lernstand, heute)) for stapel in alle_stapel]
    # zip(*zeilen) macht aus Zeilen Spalten. Die erste Spalte enthält die Namen und entfällt.
    _, *zahlenspalten = zip(*zeilen, strict=True)
    faellig, neu, gesamt = (sum(spalte) for spalte in zahlenspalten)

    tabelle = [("Stapel", "Fällig", "Neu", "Gesamt"), *zeilen, ("Summe", faellig, neu, gesamt)]
    # Die Namensspalte richtet sich nach dem längsten Eintrag.
    breite = max(len(name) for name, *_ in tabelle)
    # :<{breite} füllt rechts mit Leerzeichen auf (linksbündig), :>6 links (rechtsbündig).
    return "\n".join(f"{name:<{breite}}  {f:>6}  {n:>6}  {g:>6}" for name, f, n, g in tabelle)


def main(argumente: Sequence[str] | None = None, heute: Callable[[], date] = date.today) -> int:
    """Startet das Programm und gibt den Exit-Code zurück (0 = Erfolg).

    Ohne ``argumente`` liest der Parser die Angaben aus der Befehlszeile. Tests können stattdessen
    eine eigene Liste übergeben und mit ``heute`` das Datum festlegen. ``heute`` ist eine
    Funktion, weil eine Sitzung über Mitternacht gehen kann. Ohne Angabe gilt das heutige Datum
    nach Ortszeit.
    """
    # Umgeleitete Ausgaben nutzen unter Windows mit Python 3.14 eine Kodierung, die viele Zeichen
    # nicht kennt. errors="replace" gibt dafür "?" aus, statt das Programm abzubrechen. Die
    # Typprüfung von sys.stdout ist nötig, weil nur TextIOWrapper reconfigure() anbietet.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")

    parser = erstelle_parser()
    # parse_known_args gibt Überzähliges als Liste zurück. parse_args würde stattdessen mit einer
    # englischen Meldung abbrechen, die den wahrscheinlichsten Grund nicht nennt.
    angaben, ueberzaehlig = parser.parse_known_args(argumente)
    if ueberzaehlig:
        gib_aus(
            f"Unbekannte Angabe: {' '.join(ueberzaehlig)}\n"
            "Ein Stapelname mit Leerzeichen gehört in Anführungszeichen.",
            ziel=sys.stderr,
        )
        # 2 ist auch bei argparse der Exit-Code für falsche Angaben.
        return 2
    if angaben.befehl is None:
        parser.print_help()
        return 0
    # Nur "lernen" kennt die Angabe "stapel". Bei anderen Befehlen liefert getattr deshalb None.
    stapelname = getattr(angaben, "stapel", None)
    try:
        return fuehre_befehl_aus(angaben.befehl, angaben.ordner, stapelname, heute)
    except LernstandFehler as fehler:
        gib_aus(str(fehler), ziel=sys.stderr)
        return 1
    except KeyboardInterrupt:
        # Strg+C außerhalb einer Sitzung, z. B. beim Einlesen. 130 ist dafür der übliche Exit-Code.
        gib_aus("\nAbgebrochen.", ziel=sys.stderr)
        return 130
