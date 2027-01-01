"""Speichert den Lernstand als ``.lernstand.json`` im Kartenordner (ADR 0008).

Aufbau der Datei: außen die Stapel, darin die Fragen, darin der Stand der Karte. Stapel und Frage
zusammen sind das Erkennungsmerkmal einer Karte (ADR 0006)::

    {"git": {"Was ist ein Commit?": {
        "faellig_am": "2027-01-02", "abstand_in_tagen": 1, "faktor_in_hundertsteln": 250,
        "zuerst_bewertet_am": "2027-01-01"}}}
"""

import json
from datetime import date
from pathlib import Path

from karten.planung import Kartenstand
from karten.stapel import Karte

DATEINAME = ".lernstand.json"


class Lernstand:
    """Der Lernstand aller Karten eines Kartenordners. Jede Änderung wird sofort gespeichert."""

    def __init__(self, ordner: Path) -> None:
        """Liest den Lernstand des Ordners. Fehlt die Datei, sind alle Karten neu."""
        self._datei = ordner / DATEINAME
        # Äußerer Schlüssel: Name des Stapels, innerer: Frage.
        self._staende: dict[str, dict[str, Kartenstand]] = {}
        if self._datei.exists():
            self._staende = {
                stapel: {frage: _aus_json(werte) for frage, werte in fragen.items()}
                for stapel, fragen in json.loads(self._datei.read_text(encoding="utf-8")).items()
            }

    def hole(self, karte: Karte) -> Kartenstand | None:
        """Gibt den Stand der Karte zurück, bei einer neuen Karte ``None``."""
        return self._staende.get(karte.stapel, {}).get(karte.frage)

    def setze(self, karte: Karte, stand: Kartenstand) -> None:
        """Merkt sich den neuen Stand der Karte und speichert ihn sofort (ADR 0011)."""
        # setdefault legt für den ersten Eintrag eines Stapels ein leeres Verzeichnis an.
        self._staende.setdefault(karte.stapel, {})[karte.frage] = stand
        self._speichere()

    def zaehle_erstmals_bewertete(self, tag: date) -> int:
        """Zählt die Karten, die an diesem Tag ihre allererste Bewertung erhalten haben.

        Gezählt werden alle Einträge, auch die von Karten, deren Datei inzwischen fehlt.
        """
        # sum zählt hier, weil True als 1 und False als 0 gilt.
        return sum(
            stand.zuerst_bewertet_am == tag
            for fragen in self._staende.values()
            for stand in fragen.values()
        )

    def _speichere(self) -> None:
        """Schreibt den gesamten Lernstand in die Datei."""
        inhalt = {
            stapel: {frage: _zu_json(stand) for frage, stand in fragen.items()}
            for stapel, fragen in self._staende.items()
        }
        # ensure_ascii=False lässt Umlaute lesbar, statt sie als \u00fc zu schreiben.
        text = json.dumps(inhalt, ensure_ascii=False, indent=2)
        # Dateinamen können unter Linux Zeichen enthalten, die UTF-8 nicht kennt. "backslashreplace"
        # schreibt dafür z. B. \udce4. Das ist zugleich gültiges JSON und wird so zurückgelesen.
        self._datei.write_text(text + "\n", encoding="utf-8", errors="backslashreplace")


def _zu_json(stand: Kartenstand) -> dict[str, str | int]:
    """Wandelt einen Stand in Werte um, die JSON kennt. Ein Datum wird zu „2027-01-02“.

    Der Faktor bleibt eine ganze Zahl in Hundertsteln, damit er beim Speichern genau bleibt.
    """
    return {
        "faellig_am": stand.faellig_am.isoformat(),
        "abstand_in_tagen": stand.abstand,
        "faktor_in_hundertsteln": stand.faktor,
        "zuerst_bewertet_am": stand.zuerst_bewertet_am.isoformat(),
    }


def _aus_json(werte: dict[str, str | int]) -> Kartenstand:
    """Das Gegenstück zu ``_zu_json``."""
    # str() und int() ändern hier nichts. Sie sagen der Typprüfung, welcher Wert was ist.
    return Kartenstand(
        faellig_am=date.fromisoformat(str(werte["faellig_am"])),
        abstand=int(werte["abstand_in_tagen"]),
        faktor=int(werte["faktor_in_hundertsteln"]),
        zuerst_bewertet_am=date.fromisoformat(str(werte["zuerst_bewertet_am"])),
    )
