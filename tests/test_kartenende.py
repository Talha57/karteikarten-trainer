"""Tests dafür, dass eine Überschrift der Ebene ``#`` die Karte davor beendet (ADR 0022).

Geprüft wird am ganzen Programm: ``lernen`` zeigt, was zur Antwort gehört, und ``status`` zählt die
Karten und meldet Fehler.
"""

import pytest
from conftest import Ergebnis, Programm

# Zwei Karten aufdecken und mit Gut bewerten.
ZWEIMAL_GUT = "\n3\n" * 2


def stapelzeile(ergebnis: Ergebnis) -> list[str]:
    """Gibt die Zeile des einzigen Stapels zurück: Name, fällig, neu und gesamt."""
    return ergebnis.ausgabe.splitlines()[1].split()


def test_ueberschrift_der_ebene_eins_beendet_die_karte(programm: Programm) -> None:
    """Sie und der Text darunter gehören zu keiner Karte, und die nächste Karte bleibt erhalten."""
    programm.schreibe(
        "git.md", "## Eins?\nA\n\n# Kapitel 2\nEinleitung\n\n### Hinweis\n\n## Zwei?\nB\n"
    )

    ergebnis = programm.starte("lernen", eingabe=ZWEIMAL_GUT)

    assert "\nA\n" in ergebnis.ausgabe
    assert "\nZwei?\n" in ergebnis.ausgabe
    assert "\nB\n" in ergebnis.ausgabe
    for ignoriert in ("Kapitel 2", "Einleitung", "Hinweis"):
        assert ignoriert not in ergebnis.ausgabe
    assert ergebnis.fehler == ""


@pytest.mark.parametrize(
    "ueberschrift",
    ["# Kapitel", "#\tKapitel", "#", "   # Kapitel"],
    ids=["leerzeichen", "tabulator", "zeilenende", "drei-leerzeichen-davor"],
)
def test_jede_schreibweise_der_ueberschrift_beendet_die_karte(
    programm: Programm, ueberschrift: str
) -> None:
    """Es gelten dieselben Regeln wie für ``##``."""
    programm.schreibe("git.md", f"## Eins?\nA\n{ueberschrift}\nEinleitung\n## Zwei?\nB\n")

    ergebnis = programm.starte("lernen", eingabe=ZWEIMAL_GUT)

    assert "\nA\n\n1 = Nochmal" in ergebnis.ausgabe
    assert "Einleitung" not in ergebnis.ausgabe
    assert "\nB\n" in ergebnis.ausgabe


# Jeder Eintrag ist eine Antwort, in der keine Zeile eine Überschrift der Ebene "#" ist.
@pytest.mark.parametrize(
    "antwort",
    [
        "Davor.\n\n```bash\n# Kommentar\ngit log\n```\n\nDanach.",
        "Davor.\n\n- ```bash\n  # Kommentar\n  ```\n\nDanach.",
        "Davor.\n\n    # Kommentar\n\nDanach.",
        "Davor.\n#hashtag\nDanach.",
        "Davor.\n### Ebene drei\nDanach.\n###### Ebene sechs\nEnde.",
    ],
    ids=["codeblock", "codeblock-in-liste", "vier-leerzeichen-davor", "hashtag", "tiefere-ebenen"],
)
def test_andere_rauten_bleiben_teil_der_antwort(programm: Programm, antwort: str) -> None:
    """Die Antwort erscheint vollständig, auch der Text nach der Zeile mit der Raute."""
    programm.schreibe("git.md", f"## Eins?\n{antwort}\n## Zwei?\nB\n")

    ergebnis = programm.starte("lernen", eingabe=ZWEIMAL_GUT)

    assert f"\n{antwort}\n" in ergebnis.ausgabe
    assert "\nB\n" in ergebnis.ausgabe


def test_codeblock_im_ignorierten_text_beginnt_keine_karte(programm: Programm) -> None:
    """Codeblöcke gelten auch außerhalb von Karten. Die Karten danach werden wieder erkannt.

    Es sind absichtlich zwei: Bei nur einer könnten sich eine zu viel gezählte und eine verschluckte
    Karte ausgleichen.
    """
    programm.schreibe(
        "git.md",
        "## Eins?\nA\n# Kapitel 2\n```\n## Keine Karte\nCode\n```\n## Zwei?\nB\n## Drei?\nC\n",
    )

    ergebnis = programm.starte("status")

    assert stapelzeile(ergebnis) == ["git", "0", "3", "3"]
    assert ergebnis.fehler == ""


def test_frage_direkt_vor_der_ueberschrift_hat_keine_antwort(programm: Programm) -> None:
    """Der ignorierte Text zählt nicht als Antwort. Auch spätere Zeilennummern stimmen."""
    programm.schreibe(
        "git.md",
        "# Git\n\n## Eins?\n\n# Kapitel 2\nEinleitung\n\n## Zwei?\nB\n\n# Kapitel 3\n\n## Drei?\n",
    )

    ergebnis = programm.starte("status")

    assert ergebnis.exit_code == 0
    assert ergebnis.fehler.splitlines() == [
        "git.md, Zeile 3: Übersprungen, keine Antwort zur Frage „Eins?“.",
        "git.md, Zeile 13: Übersprungen, keine Antwort zur Frage „Drei?“.",
    ]
    assert stapelzeile(ergebnis) == ["git", "0", "1", "1"]
