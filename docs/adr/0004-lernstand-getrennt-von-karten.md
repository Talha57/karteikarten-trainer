# Lernstand getrennt von den Kartendateien

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Das Programm muss sich je Karte merken, wann sie wieder fällig ist.

**Entscheidung:** Der Lernstand liegt in einer eigenen Datei. Das Programm verändert Kartendateien nie,
und sie lassen sich ohne den persönlichen Lernstand weitergeben.

**Verworfen:** Speichern in den Markdown-Dateien, etwa als versteckter Kommentar. Das würde die
Zuordnung sichern, aber Dateien des Nutzers verändern.

**Folgen:** Das Programm muss Karten nach Textänderungen selbst wiedererkennen.
