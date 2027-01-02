"""Gibt Text im Terminal aus und macht Steuerzeichen darin unschädlich (ADR 0024).

Ablauf: Das Programm gibt Text über ``gib_aus`` aus. Dort ersetzt ``ersetze_steuerzeichen`` die
Steuerzeichen, erst danach geht der Text ans Terminal. Karten und Lernstand behalten ihren
Originaltext, weil eine Karte am Stapel und am Text ihrer Frage erkannt wird (ADR 0006).

Nicht über ``gib_aus`` laufen die Fehlermeldungen von argparse, die ``SichererParser`` in
``befehle.py`` behandelt. Auch die Hilfe und die Eingabeaufforderungen gehen direkt ans Terminal,
denn sie enthalten nur festen Text.
"""

from typing import TextIO

# Steuerzeichen sind unsichtbar und können Befehle an das Terminal sein. Zum Beispiel schaltet ESC
# (U+001B) gefolgt von "[31m" auf rote Schrift um. Unicode führt sie als Kategorie "Cc". Das sind
# genau diese zwei Bereiche. Die Endwerte 0x20 und 0xA0 gehören bei range nicht mehr dazu.
STEUERZEICHEN = (*range(0x20), *range(0x7F, 0xA0))

# str.translate erwartet ein Verzeichnis von Zeichennummern auf ihren Ersatz. "�" (U+FFFD) ist das
# Unicode-Zeichen für nicht Darstellbares.
ERSATZ = {nummer: "�" for nummer in STEUERZEICHEN if chr(nummer) not in "\n\t"}


def ersetze_steuerzeichen(text: str) -> str:
    """Ersetzt jedes Steuerzeichen durch ``�``, außer Zeilenumbruch und Tabulator."""
    return text.translate(ERSATZ)


def gib_aus(text: str, ziel: TextIO | None = None) -> None:
    """Gibt den Text mit ersetzten Steuerzeichen und einem Zeilenumbruch am Ende aus.

    ``ziel=sys.stderr`` schreibt auf die Fehlerausgabe, ohne Angabe gilt die normale Ausgabe.
    """
    # Bei file=None nimmt print von selbst sys.stdout.
    print(ersetze_steuerzeichen(text), file=ziel)
