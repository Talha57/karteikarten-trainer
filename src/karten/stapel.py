"""Liest Stapel aus den Markdown-Dateien im Kartenordner.

Ablauf: ``lies_stapel`` sucht die Kartendateien und übergibt jeden Text an ``lies_karten``. Dort
wird Zeile für Zeile nach Überschriften der Ebene ``##`` gesucht, denn jede beginnt eine Karte
(ADR 0001). Codeblöcke werden dabei übersprungen. Die Dateien werden nur gelesen, nie verändert
(ADR 0004).
"""

import re
from dataclasses import dataclass
from pathlib import Path

# Erkennt eine Überschrift der Ebene "##" nach den Regeln von Markdown:
#   [ ]{0,3}       höchstens drei Leerzeichen Einrückung, ab vier wäre es ein Codeblock
#   ##             genau zwei Rauten, denn danach muss einer der beiden folgenden Fälle kommen
#   (?:[ \t]|$)    Leerzeichen oder Tabulator, oder die Zeile ist zu Ende ("##" ohne Text)
#   (?P<frage>.*)  der Rest der Zeile ist die Frage
KARTENBEGINN = re.compile(r"[ ]{0,3}##(?:[ \t]|$)(?P<frage>.*)")

# Erkennt die Zeile, die einen Codeblock öffnet oder schließt:
#   [ ]*                   Einrückung, ihre erlaubte Tiefe prüfen die Funktionen unten
#   (?P<zaun>`{3,}|~{3,})  der "Zaun": mindestens drei Backticks oder drei Tilden
#   (?P<rest>.*)           was dahinter steht, beim Öffnen z. B. die Sprache "python"
CODEZAUN = re.compile(r"[ ]*(?P<zaun>`{3,}|~{3,})(?P<rest>.*)")

# Erkennt Listenzeichen am Zeilenanfang, auch mehrere hintereinander wie in "- 1. Text":
#   [ ]{0,3}               höchstens drei Leerzeichen Einrückung
#   [-*+]|[0-9]{1,9}[.)]   Aufzählungszeichen oder eine Nummer mit Punkt oder Klammer
#   [ ]{1,4}               Abstand zum Text, ab fünf Leerzeichen wäre der Text ein Codeblock
LISTENZEICHEN = re.compile(r"(?:[ ]{0,3}(?:[-*+]|[0-9]{1,9}[.)])[ ]{1,4})*")


# frozen=True: Eine eingelesene Karte kann nicht versehentlich geändert werden.
@dataclass(frozen=True)
class Karte:
    """Eine Karte. Stapel und Frage zusammen sind ihr Erkennungsmerkmal (ADR 0006)."""

    stapel: str
    frage: str
    antwort: str


@dataclass(frozen=True)
class Stapel:
    """Alle Karten aus einer Kartendatei. Der Name ist der Dateiname ohne Endung."""

    name: str
    karten: list[Karte]


@dataclass(frozen=True)
class Codeblock:
    """Ein geöffneter Codeblock: womit er begann und wie weit sein Listenpunkt eingerückt ist.

    Außerhalb von Listen ist die Einrückung 0.
    """

    zaun: str
    einrueckung: int


def lies_stapel(ordner: Path) -> list[Stapel]:
    """Liest alle Stapel im Kartenordner, nach Namen sortiert."""
    # "utf-8-sig" liest gewöhnliches UTF-8 und entfernt ein BOM am Dateianfang. Sonst stünde es vor
    # dem ersten "##", und die erste Karte würde nicht erkannt.
    return [
        Stapel(datei.stem, lies_karten(datei.stem, datei.read_text(encoding="utf-8-sig")))
        for datei in sorted(ordner.iterdir())
        if ist_kartendatei(datei)
    ]


def ist_kartendatei(pfad: Path) -> bool:
    """Prüft, ob der Pfad eine Kartendatei ist: eine ``.md``-Datei, aber nicht die ``README.md``.

    Groß- und Kleinschreibung spielt keine Rolle, damit sich das Programm unter Windows und Linux
    gleich verhält.
    """
    return pfad.is_file() and pfad.suffix.lower() == ".md" and pfad.name.lower() != "readme.md"


def lies_karten(stapel: str, text: str) -> list[Karte]:
    """Findet alle Karten im Text einer Kartendatei. ``stapel`` ist der Name des Stapels."""
    # Je Karte die Frage und die Zeilen darunter. Zeilen vor der ersten Karte entfallen.
    abschnitte: list[tuple[str, list[str]]] = []
    # Der Codeblock, in dem die aktuelle Zeile steht, oder None außerhalb von Codeblöcken.
    codeblock: Codeblock | None = None
    # Nicht splitlines(): Das trennt auch an seltenen Zeichen wie dem Seitenvorschub, die in
    # Markdown keine neue Zeile beginnen.
    for zeile in text.split("\n"):
        # Markdown zählt Einrückungen in Leerzeichen und einen Tabulator bis zur nächsten
        # Viererspalte. Die Umwandlung dient nur dem Erkennen, die Frage bleibt unverändert.
        ohne_tabs = zeile.expandtabs(4)
        if codeblock is not None and verlaesst_listenpunkt(ohne_tabs, codeblock):
            # Kein "continue": Diese Zeile gehört nicht mehr zum Block und kann eine Karte beginnen.
            codeblock = None

        if codeblock is not None:
            if schliesst_codeblock(ohne_tabs, codeblock):
                codeblock = None
        elif neuer_block := oeffnet_codeblock(ohne_tabs):
            codeblock = neuer_block
        elif treffer := KARTENBEGINN.match(zeile):
            abschnitte.append((treffer["frage"].strip(), []))
            # Die Überschrift selbst gehört nicht zur Antwort.
            continue
        if abschnitte:
            abschnitte[-1][1].append(zeile)
    return [Karte(stapel, frage, verbinde_antwort(zeilen)) for frage, zeilen in abschnitte]


def verbinde_antwort(zeilen: list[str]) -> str:
    """Fügt die Zeilen einer Antwort zusammen, ohne Leerzeilen am Anfang und am Ende.

    Alles andere bleibt unverändert, auch die Einrückung der ersten Zeile.
    """
    # Die Nummern aller Zeilen mit sichtbarem Inhalt.
    gefuellt = [nummer for nummer, zeile in enumerate(zeilen) if zeile.strip()]
    if not gefuellt:
        return ""
    return "\n".join(zeilen[gefuellt[0] : gefuellt[-1] + 1])


def zaehle_einrueckung(zeile: str) -> int:
    """Zählt die Leerzeichen am Zeilenanfang."""
    return len(zeile) - len(zeile.lstrip(" "))


def oeffnet_codeblock(zeile: str) -> Codeblock | None:
    """Gibt den Codeblock zurück, den die Zeile öffnet, sonst ``None``."""
    # Das Muster passt immer, notfalls auf null Listenzeichen. Dann ist die Einrückung 0.
    listenzeichen = LISTENZEICHEN.match(zeile)
    einrueckung = listenzeichen.end() if listenzeichen else 0
    inhalt = zeile[einrueckung:]

    treffer = CODEZAUN.match(inhalt)
    # Ab vier Leerzeichen ist die Zeile selbst eingerückter Code und öffnet nichts.
    if treffer is None or zaehle_einrueckung(inhalt) > 3:
        return None
    # Folgen auf Backticks weitere Backticks, ist es Code innerhalb einer Zeile: ```git log```
    if treffer["zaun"].startswith("`") and "`" in treffer["rest"]:
        return None
    return Codeblock(treffer["zaun"], einrueckung)


def schliesst_codeblock(zeile: str, codeblock: Codeblock) -> bool:
    """Prüft, ob die Zeile der schließende Zaun des Codeblocks ist."""
    treffer = CODEZAUN.match(zeile)
    return (
        treffer is not None
        # Der Zaun besteht nur aus einem Zeichen. Beginnt der neue mit dem ganzen alten, sind
        # Zeichen und Mindestlänge richtig.
        and treffer["zaun"].startswith(codeblock.zaun)
        and not treffer["rest"].strip()
        and zaehle_einrueckung(zeile) <= codeblock.einrueckung + 3
    )


def verlaesst_listenpunkt(zeile: str, codeblock: Codeblock) -> bool:
    """Prüft, ob die Zeile weniger eingerückt ist als der Listenpunkt des Codeblocks.

    Damit endet der Listenpunkt und mit ihm der Codeblock, auch ohne schließenden Zaun. Leere
    Zeilen beenden ihn nicht.
    """
    return bool(zeile.strip()) and zaehle_einrueckung(zeile) < codeblock.einrueckung
