"""Speichert den Lernstand als ``.lernstand.json`` im Kartenordner (ADR 0008).

Aufbau der Datei: außen die Stapel, darin die Fragen, darin der Stand der Karte. Stapel und Frage
zusammen sind das Erkennungsmerkmal einer Karte (ADR 0006)::

    {"git": {"Was ist ein Commit?": {
        "faellig_am": "2027-01-02", "abstand_in_tagen": 1, "faktor_in_hundertsteln": 250,
        "zuerst_bewertet_am": "2027-01-01"}}}
"""

import json
import os
import time
from collections.abc import Callable
from contextlib import suppress
from datetime import date
from pathlib import Path
from typing import Any

from karten.planung import Kartenstand
from karten.stapel import Karte

DATEINAME = ".lernstand.json"

# Aufbau im Speicher: äußerer Schlüssel ist der Name des Stapels, innerer die Frage.
type Staende = dict[str, dict[str, Kartenstand]]

# So oft und mit so viel Pause in Sekunden wird eine gesperrte Datei erneut gelesen oder ersetzt.
VERSUCHE = 10
PAUSE = 0.1

# Ergäbe sich als nächster Abstand mehr als eine Million Tage, sind die Zahlen sicher falsch. Python
# kann nur bis zum Jahr 9999 rechnen und würde bei solchen Werten später abbrechen.
GROESSTER_FOLGEABSTAND = 1_000_000


class LernstandFehler(Exception):
    """Der Lernstand lässt sich nicht lesen oder speichern. Der Text ist die fertige Meldung."""


class Lernstand:
    """Der Lernstand aller Karten eines Kartenordners. Jede Änderung wird sofort gespeichert."""

    def __init__(self, ordner: Path) -> None:
        """Liest den Lernstand des Ordners. Fehlt die Datei, sind alle Karten neu.

        Ist sie nicht lesbar oder beschädigt, entsteht ein ``LernstandFehler``. Ein leerer Ersatz
        wäre gefährlich: Das nächste Speichern würde den alten Lernstand überschreiben (ADR 0011).
        """
        # resolve() ergibt den vollständigen Pfad für die Meldungen. Aufgelöst wird nur der Ordner:
        # Ist die Datei selbst ein Link, muss _lies das noch erkennen können.
        self._datei = ordner.resolve() / DATEINAME
        # Fehlt die Datei, liefert _lies None, und "or" setzt dafür ein leeres Verzeichnis ein.
        self._staende: Staende = self._lies() or {}

    def _lies(self) -> Staende | None:
        """Liest die Datei. Gibt ``None`` zurück, wenn es sie nicht gibt."""
        # Ein Kartenordner von Fremden könnte einen Link auf eine Datei an anderer Stelle enthalten.
        # Das Programm soll aber nur im Kartenordner schreiben (ADR 0018).
        if self._datei.is_symlink():
            raise LernstandFehler(
                f"Der Lernstand ist ein Link: {self._datei}\n"
                "Aus Sicherheitsgründen folgt das Programm ihm nicht. Lösche den Link oder ersetze "
                "ihn durch die Datei selbst."
            )
        try:
            # "utf-8-sig" überliest ein unsichtbares Zeichen (BOM) am Dateianfang, das manche
            # Windows-Programme beim Speichern voranstellen.
            text = _wiederhole_bei_sperre(lambda: self._datei.read_text(encoding="utf-8-sig"))
            daten = json.loads(text)
            return {
                stapel: {frage: _aus_json(werte) for frage, werte in fragen.items()}
                for stapel, fragen in daten.items()
            }
        except FileNotFoundError:
            # Nur dieser Fall bedeutet "noch kein Lernstand". Eine Abfrage mit exists() wäre
            # unsicher: Sie liefert auch dann False, wenn der Zugriff auf die Datei scheitert.
            return None
        except OSError as fehler:
            raise LernstandFehler(
                f"Der Lernstand ist nicht lesbar: {self._datei} ({fehler.strerror})"
            ) from fehler
        # Statt jeden Wert einzeln zu prüfen, gilt jeder Fehler beim Umwandeln als Schaden:
        #   ValueError      kein UTF-8, kein gültiges JSON oder ein unmöglicher Wert
        #   KeyError        ein Feld fehlt
        #   TypeError       ein Wert hat den falschen Typ, z. B. Zahl statt Text
        #   AttributeError  Liste oder Text statt eines Objekts, denn nur dicts haben items()
        #   RecursionError  zu tief verschachtelt
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as fehler:
            raise LernstandFehler(
                f"Der Lernstand ist beschädigt: {self._datei}\n"
                "Die Datei wurde nicht verändert. Repariere sie oder benenne sie um. "
                "Ohne sie gelten alle Karten als neu."
            ) from fehler

    def hole(self, karte: Karte) -> Kartenstand | None:
        """Gibt den Stand der Karte zurück, bei einer neuen Karte ``None``."""
        return self._staende.get(karte.stapel, {}).get(karte.frage)

    def setze(self, karte: Karte, stand: Kartenstand) -> None:
        """Merkt sich den neuen Stand der Karte und speichert ihn sofort (ADR 0011).

        Misslingt das Speichern, entsteht ein ``LernstandFehler``.
        """
        try:
            self._speichere(karte, stand)
        except KeyboardInterrupt:
            # Strg+C traf mitten ins Speichern. Die Bewertung ist aber schon abgegeben, deshalb ein
            # zweiter Versuch. Danach reicht raise das Strg+C weiter, damit die Sitzung endet.
            self._speichere(karte, stand)
            raise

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

    def _speichere(self, karte: Karte, stand: Kartenstand) -> None:
        """Trägt den Stand ein und schreibt den gesamten Lernstand, ganz oder gar nicht.

        Direktes Überschreiben würde die Datei zuerst leeren. Ein Abbruch danach hätte den Lernstand
        zerstört. Deshalb entsteht daneben eine temporäre Datei, und erst wenn sie vollständig ist,
        tritt sie in einem einzigen Schritt an die Stelle der alten.
        """
        # Eine zweite Sitzung kann inzwischen gespeichert haben. Deshalb die Datei neu lesen und nur
        # die eine Karte ändern. Wurde die Datei gelöscht, gilt weiter der Stand im Speicher.
        self._staende = self._lies() or self._staende
        # setdefault legt für den ersten Eintrag eines Stapels ein leeres Verzeichnis an.
        self._staende.setdefault(karte.stapel, {})[karte.frage] = stand
        inhalt = {
            stapel: {frage: _zu_json(eintrag) for frage, eintrag in fragen.items()}
            for stapel, fragen in self._staende.items()
        }
        # ensure_ascii=False lässt Umlaute lesbar, statt sie als \u00fc zu schreiben.
        text = json.dumps(inhalt, ensure_ascii=False, indent=2)
        # Derselbe Ordner ist nötig, weil das Ersetzen nur innerhalb eines Laufwerks unteilbar ist.
        # Der Name ist fest, damit das nächste Speichern einen Rest nach einem Absturz wegräumt.
        temporaer = self._datei.with_name(DATEINAME + ".tmp")
        try:
            # Erst löschen, dann mit "x" neu anlegen. "w" würde einem vorhandenen Link folgen und
            # dessen Ziel überschreiben, womöglich eine Datei außerhalb des Ordners (ADR 0018).
            # unlink() entfernt nur den Link selbst, und "x" scheitert, falls der Name belegt ist.
            temporaer.unlink(missing_ok=True)
            # Dateinamen können unter Linux Zeichen enthalten, die UTF-8 nicht kennt.
            # "backslashreplace" schreibt dafür z. B. \udce4. Das ist zugleich gültiges JSON und
            # wird so zurückgelesen.
            with temporaer.open("x", encoding="utf-8", errors="backslashreplace") as datei:
                datei.write(text + "\n")
                # Python und das Betriebssystem puffern Geschriebenes. flush() und fsync() bringen
                # es auf die Platte, damit auch ein Stromausfall nach dem Ersetzen nichts zerstört.
                datei.flush()
                os.fsync(datei.fileno())
            _wiederhole_bei_sperre(lambda: os.replace(temporaer, self._datei))
        except OSError as fehler:
            raise LernstandFehler(
                f"Der Lernstand konnte nicht gespeichert werden: {self._datei} "
                f"({fehler.strerror})\n"
                "Die letzte Bewertung fehlt, alle früheren sind erhalten."
            ) from fehler
        finally:
            # Räumt nach jedem Fehler auf, auch nach Strg+C. Nach dem Ersetzen gibt es die temporäre
            # Datei nicht mehr, dafür steht missing_ok. Scheitert auch das Löschen, zählt der
            # ursprüngliche Fehler, deshalb wird dieser hier mit suppress übergangen.
            with suppress(OSError):
                temporaer.unlink(missing_ok=True)


def _wiederhole_bei_sperre[T](zugriff: Callable[[], T]) -> T:
    """Führt den Zugriff aus, bei einer gesperrten Datei nach kurzem Warten erneut.

    Windows verweigert das Ersetzen, solange ein anderes Programm die Datei offen hat, zum Beispiel
    ein Virenscanner oder ein zweites ``karten``. Auch das Lesen scheitert, während die Datei gerade
    ersetzt wird. Meist dauert das nur einen Augenblick. ``T`` steht für den Typ, den der Zugriff
    zurückgibt, beim Lesen also Text.
    """
    for _ in range(VERSUCHE - 1):
        try:
            return zugriff()
        except PermissionError:
            time.sleep(PAUSE)
    # Der letzte Versuch steht außerhalb, damit sein Fehler beim Aufrufer ankommt.
    return zugriff()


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


def _aus_json(werte: dict[str, Any]) -> Kartenstand:
    """Das Gegenstück zu ``_zu_json``. Unbrauchbare Werte müssen hier einen Fehler auslösen."""
    abstand = _pruefe_zahl(werte["abstand_in_tagen"])
    faktor = _pruefe_zahl(werte["faktor_in_hundertsteln"])
    if abstand * faktor // 100 > GROESSTER_FOLGEABSTAND:
        raise ValueError(f"Abstand oder Faktor zu groß: {abstand}, {faktor}")
    return Kartenstand(
        faellig_am=date.fromisoformat(werte["faellig_am"]),
        abstand=abstand,
        faktor=faktor,
        zuerst_bewertet_am=date.fromisoformat(werte["zuerst_bewertet_am"]),
    )


def _pruefe_zahl(wert: Any) -> int:
    """Gibt den Wert zurück, wenn er eine ganze Zahl ab 1 ist, sonst entsteht ein ``ValueError``.

    int(wert) wäre zu nachsichtig: Aus 2.7 würde stillschweigend 2. Der Vergleich mit type() statt
    isinstance() schließt auch true und false aus, die in Python als 1 und 0 gelten.
    """
    if type(wert) is not int or wert < 1:
        raise ValueError(f"Keine ganze Zahl ab 1: {wert!r}")
    return wert
