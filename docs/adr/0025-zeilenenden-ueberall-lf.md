# Zeilenenden sind überall LF

- Datum: 2027-01-02
- Status: Angenommen

**Kontext:** Im Repository stehen Textdateien mit LF. Unter Windows wandelt Git sie beim Auschecken in CRLF um,
Agents und Werkzeuge schreiben aber neue Dateien mit LF. So mischten sich beide im Arbeitsordner, und fast jeder
Commit gab Warnungen aus.

**Entscheidung:** Eine `.gitattributes` legt LF für alle Textdateien fest, auch unter Windows.

**Verworfen:** `core.autocrlf` in der Git-Konfiguration ausschalten (gilt nur auf einem Rechner und geht beim
Einrichten eines neuen leicht vergessen) und CRLF unter Windows beibehalten (die Warnungen blieben).

**Folgen:** Das Programm muss Kartendateien weiterhin mit beiden Zeilenenden lesen, denn sie kommen vom Nutzer.
Tests, die CRLF brauchen, schreiben die Bytes selbst.
