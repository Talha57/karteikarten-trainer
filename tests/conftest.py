"""Gemeinsame Hilfen für die Tests. pytest lädt diese Datei von selbst.

Hier liegt die Nahtstelle „das ganze Programm“: Die Fixture ``programm`` startet ``karten`` mit
einem temporären Kartenordner, vorgegebener Eingabe und festem Datum. Die Tests sehen nur, was auch
der Lernende sieht: Ausgabe, Fehlermeldungen und Exit-Code.
"""

import io
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pytest

from karten.befehle import main


@dataclass
class Ergebnis:
    """Was ein Aufruf des Programms hinterlässt."""

    exit_code: int
    ausgabe: str
    fehler: str


class Programm:
    """Startet ``karten`` im selben Prozess, aber mit eigenem Ordner, Eingabe und Datum."""

    def __init__(
        self, ordner: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Merkt sich den Kartenordner und die pytest-Helfer für Eingaben und Ausgaben."""
        self.ordner = ordner
        self._monkeypatch = monkeypatch
        self._capsys = capsys

    def schreibe(self, name: str, inhalt: str) -> None:
        """Legt eine Datei im Kartenordner an."""
        (self.ordner / name).write_text(inhalt, encoding="utf-8")

    def starte(
        self,
        *argumente: str,
        eingabe: str = "",
        heute: date | Callable[[], date] = date(2027, 1, 1),
    ) -> Ergebnis:
        """Führt einen Befehl aus. Der aktuelle Ordner ist dabei der Kartenordner.

        ``heute`` ist ein festes Datum oder eine Funktion, falls das Datum unterwegs wechseln soll.
        """
        self._monkeypatch.chdir(self.ordner)
        # StringIO verhält sich wie eine Datei. So liest input() den Text statt der Tastatur.
        self._monkeypatch.setattr("sys.stdin", io.StringIO(eingabe))
        exit_code = main(argumente, heute=(lambda: heute) if isinstance(heute, date) else heute)
        # capsys fängt alles ab, was seit dem letzten Aufruf ausgegeben wurde.
        ausgabe, fehler = self._capsys.readouterr()
        return Ergebnis(exit_code, ausgabe, fehler)


@pytest.fixture
def programm(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Programm:
    """Ein Programm mit leerem Kartenordner. pytest legt ``tmp_path`` für jeden Test neu an."""
    ordner = tmp_path / "kartenordner"
    ordner.mkdir()
    return Programm(ordner, monkeypatch, capsys)
