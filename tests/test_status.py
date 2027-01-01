"""Tests für ``karten status`` über die Nahtstelle „das ganze Programm“."""

from pathlib import Path

import pytest
from conftest import Ergebnis, Programm


def tabelle(ergebnis: Ergebnis) -> list[list[str]]:
    """Zerlegt die Übersicht in Zeilen und Spalten, damit Abstände keine Rolle spielen."""
    return [zeile.split() for zeile in ergebnis.ausgabe.splitlines()]


def test_status_zaehlt_karten_je_stapel_und_insgesamt(programm: Programm) -> None:
    """Ohne Lernstand sind alle Karten neu und keine ist fällig."""
    programm.schreibe("git.md", "## Was ist ein Commit?\nEin Stand.\n\n## Was ist HEAD?\nZeiger.\n")
    programm.schreibe("python.md", "## Was ist ein Tupel?\nEine feste Folge.\n")

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    assert tabelle(ergebnis) == [
        ["Stapel", "Fällig", "Neu", "Gesamt"],
        ["git", "0", "2", "2"],
        ["python", "0", "1", "1"],
        ["Summe", "0", "3", "3"],
    ]


def test_nur_markdown_dateien_direkt_im_ordner_sind_stapel(programm: Programm) -> None:
    """README.md, Unterordner und andere Dateitypen ergeben keinen Stapel."""
    karte = "## Frage?\nAntwort.\n"
    programm.schreibe("git.md", karte)
    programm.schreibe("README.md", karte)
    programm.schreibe("notizen.txt", karte)
    (programm.ordner / "unterordner").mkdir()
    programm.schreibe("unterordner/tief.md", karte)
    # Auch ein Ordner, dessen Name wie eine Kartendatei aussieht, ist keine.
    (programm.ordner / "archiv.md").mkdir()

    ergebnis = programm.starte("status")

    assert [zeile[0] for zeile in tabelle(ergebnis)] == ["Stapel", "git", "Summe"]


def test_nur_ueberschriften_der_ebene_zwei_sind_karten(programm: Programm) -> None:
    """Titel, Einleitung und tiefere Überschriften erzeugen keine Karten."""
    programm.schreibe(
        "git.md",
        "# Git-Begriffe\n"
        "Eine Einleitung.\n"
        "### Hinweis vor der ersten Karte\n"
        "## Was ist ein Commit?\n"
        "### Kurz\n"
        "Ein Stand.\n"
        "#### Noch tiefer\n"
        "##hashtag ohne Leerzeichen ist in Markdown keine Überschrift\n"
        "## Was ist HEAD?\n"
        "Ein Zeiger.\n",
    )

    ergebnis = programm.starte("status")

    assert tabelle(ergebnis)[1] == ["git", "0", "2", "2"]


def test_datei_mit_bom_verliert_ihre_erste_karte_nicht(programm: Programm) -> None:
    """Manche Windows-Programme stellen UTF-8-Dateien ein unsichtbares Zeichen (BOM) voran."""
    programm.schreibe("git.md", "\ufeff## Was ist ein Commit?\nEin Stand.\n")

    ergebnis = programm.starte("status")

    assert tabelle(ergebnis)[1] == ["git", "0", "1", "1"]


# Jeder Eintrag ist der Inhalt einer Antwort, in der "## Kommentar" nur Code ist.
@pytest.mark.parametrize(
    "codeblock",
    [
        "```\n## Kommentar\n```",
        "```python\n## Kommentar\n```",
        "~~~\n## Kommentar\n~~~",
        # Ein Block endet nur mit demselben Zeichen in mindestens derselben Länge.
        "````\n```\n## Kommentar\n```\n## Kommentar\n````",
        "```\n~~~\n## Kommentar\n```",
        # Eine Zeile mit Text hinter den Zeichen beendet den Block nicht.
        "```\n```python\n## Kommentar\n```",
        "    ## Kommentar",
        # Der Block beginnt direkt hinter einem Listenzeichen.
        "- ```bash\n  ## Kommentar\n  ```",
        "10. ```\n    ## Kommentar\n    ```",
        "- 1. ```\n     ## Kommentar\n     ```",
        "-\t```\n\t## Kommentar\n\t```",
        # Ohne schließenden Zaun endet der Block mit dem Listenpunkt.
        "- ```\n  ## Kommentar",
    ],
    ids=[
        "backticks",
        "sprache",
        "tilden",
        "laenger",
        "gemischt",
        "text-dahinter",
        "eingerueckt",
        "liste",
        "nummerierte-liste",
        "verschachtelte-liste",
        "liste-mit-tabulator",
        "liste-ohne-ende",
    ],
)
def test_rauten_im_codeblock_beginnen_keine_karte(programm: Programm, codeblock: str) -> None:
    """Die Karten nach dem Codeblock zählen wieder, der Code selbst nicht.

    Danach folgen absichtlich zwei Karten: Bei nur einer könnten sich eine zu viel gezählte und eine
    verschluckte Karte ausgleichen, und der Test bliebe trotz Fehler grün.
    """
    programm.schreibe(
        "git.md", f"## Erste?\n\n{codeblock}\n\n## Zweite?\nAntwort.\n\n## Dritte?\nAntwort.\n"
    )

    ergebnis = programm.starte("status")

    assert tabelle(ergebnis)[1] == ["git", "0", "3", "3"]


def test_code_innerhalb_einer_zeile_oeffnet_keinen_codeblock(programm: Programm) -> None:
    """Drei Backticks am Zeilenanfang, die in derselben Zeile enden, sind nur Code im Text."""
    programm.schreibe("git.md", "## Erste?\n```git log``` zeigt Commits.\n## Zweite?\nAntwort.\n")

    ergebnis = programm.starte("status")

    assert tabelle(ergebnis)[1] == ["git", "0", "2", "2"]


def test_ordner_option_bestimmt_den_kartenordner(programm: Programm, tmp_path: Path) -> None:
    """Mit ``--ordner`` zählt der angegebene Ordner statt des aktuellen."""
    programm.schreibe("git.md", "## Frage?\nAntwort.\n")
    anderer_ordner = tmp_path / "anderer"
    anderer_ordner.mkdir()
    (anderer_ordner / "python.md").write_text("## Frage?\nAntwort.\n", encoding="utf-8")

    ergebnis = programm.starte("status", "--ordner", str(anderer_ordner))

    assert [zeile[0] for zeile in tabelle(ergebnis)] == ["Stapel", "python", "Summe"]


def test_fehlender_ordner_wird_verstaendlich_gemeldet(programm: Programm) -> None:
    """Die Meldung nennt den Ordner, und der Exit-Code zeigt den Fehler an."""
    ergebnis = programm.starte("status", "--ordner", "gibt-es-nicht")

    assert ergebnis.exit_code != 0
    assert ergebnis.ausgabe == ""
    assert "Kartenordner nicht gefunden: gibt-es-nicht" in ergebnis.fehler


def test_ordner_ohne_stapel_ist_kein_fehler(programm: Programm) -> None:
    """Statt einer leeren Tabelle erscheint ein Hinweis, der Exit-Code bleibt 0."""
    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    assert "Keine Stapel gefunden" in ergebnis.ausgabe


def test_status_veraendert_keine_dateien(programm: Programm) -> None:
    """Inhalt und Dateiliste sind nach dem Aufruf dieselben, auch mit Windows-Zeilenenden."""
    inhalt = b"# Titel\r\n\r\n## Frage?\r\nAntwort ohne Zeilenende"
    (programm.ordner / "git.md").write_bytes(inhalt)

    ergebnis = programm.starte("status")

    assert tabelle(ergebnis)[1] == ["git", "0", "1", "1"]
    assert [datei.name for datei in programm.ordner.iterdir()] == ["git.md"]
    assert (programm.ordner / "git.md").read_bytes() == inhalt
