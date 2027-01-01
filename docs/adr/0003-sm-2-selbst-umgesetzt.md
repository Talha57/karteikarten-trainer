# Planung mit selbst umgesetztem SM-2

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Ein Verfahren muss bestimmen, wann eine Karte wieder fällig ist. Das Projekt dient vor
allem als Übung für den Entwicklungsablauf.

**Entscheidung:** SM-2, selbst geschrieben. Es besteht aus wenigen Formeln, ist vollständig
nachvollziehbar und eignet sich als reine Rechenlogik gut für testgetriebene Entwicklung.

SM-2 lässt Spielraum, der so festgelegt ist:

- Der Faktor beginnt bei 2,5 und sinkt nie unter 1,3.
- Die ersten beiden Abstände betragen 1 und 6 Tage, danach gilt: letzter Abstand × neuer Faktor,
  aufgerundet.
- Die Bewertung Nochmal lässt den Faktor unverändert und setzt den ersten Abstand von 1 Tag. Wird die
  Karte danach gewusst, folgt der zweite Abstand von 6 Tagen.
- Überfällige Tage verlängern den Abstand nicht, und vorzeitiges Lernen gibt es nicht.

**Verworfen:** Leitner (einfacher, aber nur grobe feste Abstände) und FSRS (genauer, aber kaum selbst
nachvollziehbar und daher nur als fertige Bibliothek sinnvoll).

**Folgen:** Die Abstände sind weniger genau als mit FSRS.
