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
#   (?P<zaun>`{3,}|~{3,})  mindestens drei Backticks oder drei Tilden
#   (?P<rest>.*)           was dahinter steht, beim Öffnen z. B. die Sprache "python"
CODEZAUN = re.compile(r"[ ]{0,3}(?P<zaun>`{3,}|~{3,})(?P<rest>.*)")


# frozen=True: Eine eingelesene Karte kann nicht versehentlich geändert werden.
@dataclass(frozen=True)
class Karte:
    """Eine Karte. Die Antwort kommt hinzu, sobald das Programm sie anzeigt."""

    frage: str


@dataclass(frozen=True)
class Stapel:
    """Alle Karten aus einer Kartendatei. Der Name ist der Dateiname ohne Endung."""

    name: str
    karten: list[Karte]


def lies_stapel(ordner: Path) -> list[Stapel]:
    """Liest alle Stapel im Kartenordner, nach Namen sortiert."""
    # "utf-8-sig" liest gewöhnliches UTF-8 und entfernt ein BOM am Dateianfang. Sonst stünde es vor
    # dem ersten "##", und die erste Karte würde nicht erkannt.
    return [
        Stapel(datei.stem, lies_karten(datei.read_text(encoding="utf-8-sig")))
        for datei in sorted(ordner.iterdir())
        if ist_kartendatei(datei)
    ]


def ist_kartendatei(pfad: Path) -> bool:
    """Prüft, ob der Pfad ein Stapel ist: eine ``.md``-Datei, aber nicht die ``README.md``.

    Groß- und Kleinschreibung spielt keine Rolle, damit sich das Programm unter Windows und Linux
    gleich verhält.
    """
    return pfad.is_file() and pfad.suffix.lower() == ".md" and pfad.name.lower() != "readme.md"


def lies_karten(text: str) -> list[Karte]:
    """Findet alle Karten im Text einer Kartendatei."""
    karten = []
    # Der Zaun, der den aktuellen Codeblock geöffnet hat, oder None außerhalb von Codeblöcken.
    offener_zaun: str | None = None
    for zeile in text.split("\n"):
        if offener_zaun is not None:
            if schliesst_codeblock(zeile, offener_zaun):
                offener_zaun = None
        elif zaun := oeffnet_codeblock(zeile):
            offener_zaun = zaun
        elif treffer := KARTENBEGINN.match(zeile):
            karten.append(Karte(treffer["frage"].strip()))
    return karten


def oeffnet_codeblock(zeile: str) -> str | None:
    """Gibt den Zaun zurück, falls die Zeile einen Codeblock öffnet, sonst ``None``."""
    treffer = CODEZAUN.match(zeile)
    if treffer is None:
        return None
    # Folgen auf Backticks weitere Backticks, ist es Code innerhalb einer Zeile: ```git log```
    if treffer["zaun"].startswith("`") and "`" in treffer["rest"]:
        return None
    return treffer["zaun"]


def schliesst_codeblock(zeile: str, offener_zaun: str) -> bool:
    """Prüft, ob die Zeile den Codeblock beendet, den ``offener_zaun`` geöffnet hat."""
    treffer = CODEZAUN.match(zeile)
    return (
        treffer is not None
        # Der Zaun besteht nur aus einem Zeichen. Beginnt der neue mit dem ganzen alten, sind
        # Zeichen und Mindestlänge richtig.
        and treffer["zaun"].startswith(offener_zaun)
        and not treffer["rest"].strip()
    )
