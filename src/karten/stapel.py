"""Liest Stapel aus den Markdown-Dateien im Kartenordner.

Ablauf: ``lies_stapel`` sucht die Kartendateien und übergibt jeden Text an ``lies_karten``. Dort
wird Zeile für Zeile nach Überschriften gesucht: Jede der Ebene ``##`` beginnt eine Karte
(ADR 0001), jede der Ebene ``#`` beendet die Karte davor (ADR 0022). Codeblöcke werden dabei
übersprungen. Die Dateien werden nur gelesen, nie verändert (ADR 0004). Fehlerhaftes wird
übersprungen und als Meldung zurückgegeben (ADR 0011). Ausgegeben werden die Meldungen vom Aufrufer,
dieses Modul schreibt nichts ins Terminal.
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

# Erkennt eine Überschrift der Ebene "#" nach denselben Regeln, nur mit genau einer Raute. Nach ihr
# muss ein Leerzeichen, ein Tabulator oder das Zeilenende kommen. Deshalb passen weder "##" noch
# "#hashtag". Der Text der Überschrift wird nicht gebraucht und darum nicht gelesen.
KARTENENDE = re.compile(r"[ ]{0,3}#(?:[ \t]|$)")

# Markdown erlaubt Rauten auch am Ende einer Überschrift: "## Frage? ##". Sie sind nur Verzierung.
# Davor muss ein Leerzeichen stehen, damit "Was ist C#" vollständig bleibt. Mit "^" passt das Muster
# auch, wenn außer den Rauten gar nichts da ist.
SCHLIESSENDE_RAUTEN = re.compile(r"(?:^|[ \t]+)#+$")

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


def lies_stapel(ordner: Path) -> tuple[list[Stapel], list[str]]:
    """Liest alle Stapel im Kartenordner, nach Namen sortiert.

    Der zweite Rückgabewert enthält je Fehler eine Meldung mit Dateiname, Zeile und Grund.
    """
    alle_stapel: list[Stapel] = []
    meldungen: list[str] = []
    for datei in sorted(ordner.iterdir()):
        if not ist_kartendatei(datei):
            continue
        # "utf-8-sig" liest gewöhnliches UTF-8 und entfernt ein BOM am Dateianfang. Sonst stünde es
        # vor dem ersten "##", und die erste Karte würde nicht erkannt.
        try:
            text = datei.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            # Ohne lesbaren Text gibt es keine Zeilennummer und keinen Stapel.
            meldungen.append(f"{datei.name}: Datei übersprungen, sie ist nicht als UTF-8 lesbar.")
            continue
        except OSError as fehler:
            # Zum Beispiel von einem anderen Programm gesperrt oder ohne Leserecht.
            meldungen.append(
                f"{datei.name}: Datei übersprungen, sie ist nicht lesbar ({fehler.strerror})."
            )
            continue
        karten, kartenfehler = lies_karten(datei.stem, text)
        alle_stapel.append(Stapel(datei.stem, karten))
        meldungen += [f"{datei.name}, {meldung}" for meldung in kartenfehler]
    return alle_stapel, meldungen


def ist_kartendatei(pfad: Path) -> bool:
    """Prüft, ob der Pfad eine Kartendatei ist: eine ``.md``-Datei, aber nicht die ``README.md``.

    Groß- und Kleinschreibung spielt keine Rolle, damit sich das Programm unter Windows und Linux
    gleich verhält.
    """
    return pfad.is_file() and pfad.suffix.lower() == ".md" and pfad.name.lower() != "readme.md"


def lies_karten(stapel: str, text: str) -> tuple[list[Karte], list[str]]:
    """Findet alle Karten im Text einer Kartendatei. ``stapel`` ist der Name des Stapels.

    Der zweite Rückgabewert enthält die Meldungen zu übersprungenen Karten, noch ohne Dateinamen.
    """
    # Je Karte die Zeilennummer der Überschrift, die Frage und die Zeilen darunter. Auch ein "##"
    # ohne Text beginnt einen Abschnitt, sonst fiele sein Text an die Antwort der Karte davor.
    abschnitte: list[tuple[int, str, list[str]]] = []
    # Ob die aktuelle Zeile zur Antwort des letzten Abschnitts gehört. Vor der ersten Karte und
    # zwischen einem "#" und dem nächsten "##" ist das nicht so, dort entfallen die Zeilen.
    in_antwort = False
    # Der Codeblock, in dem die aktuelle Zeile steht, oder None außerhalb von Codeblöcken.
    codeblock: Codeblock | None = None
    # Nicht splitlines(): Das trennt auch an seltenen Zeichen wie dem Seitenvorschub, die in
    # Markdown keine neue Zeile beginnen. Gezählt wird ab 1 wie in einem Texteditor.
    for nummer, zeile in enumerate(text.split("\n"), start=1):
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
            frage = SCHLIESSENDE_RAUTEN.sub("", treffer["frage"].strip())
            abschnitte.append((nummer, frage, []))
            in_antwort = True
            # Die Überschrift selbst gehört nicht zur Antwort.
            continue
        elif KARTENENDE.match(zeile):
            in_antwort = False
        if in_antwort:
            abschnitte[-1][2].append(zeile)

    karten: list[Karte] = []
    meldungen: list[str] = []
    # Zu jeder Frage die Zeile ihrer Karte. Nur gültige Karten stehen darin: Fehlt der ersten die
    # Antwort, soll eine spätere mit derselben Frage zählen und nicht als doppelt gelten.
    zeile_der_frage: dict[str, int] = {}
    for nummer, frage, zeilen in abschnitte:
        antwort = verbinde_antwort(zeilen)
        if not frage:
            meldungen.append(f"Zeile {nummer}: Übersprungen, hinter „##“ steht kein Text.")
        elif not antwort:
            meldungen.append(f"Zeile {nummer}: Übersprungen, keine Antwort zur Frage „{frage}“.")
        elif frage in zeile_der_frage:
            # Der Lernstand könnte die beiden Karten nicht unterscheiden (ADR 0006).
            meldungen.append(
                f"Zeile {nummer}: Übersprungen, die Frage „{frage}“ steht schon in Zeile "
                f"{zeile_der_frage[frage]}."
            )
        else:
            zeile_der_frage[frage] = nummer
            karten.append(Karte(stapel, frage, antwort))
    return karten, meldungen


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
