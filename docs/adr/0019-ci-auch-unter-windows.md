# CI auch unter Windows

- Datum: 2027-01-01
- Status: Angenommen

**Kontext:** Das Programm läuft unter Windows und Linux, die CI prüfte nur unter Linux. Einige Fehler
traten nur unter Windows auf, zum Beispiel bei kurz gesperrten Dateien (ADR 0016). Auf dem Rechner des
Nutzers fielen sie auf. In Runde 2 arbeiten die Agents auf einem Linux-Server.

**Entscheidung:** Ein eigener Job `pruefen-windows` führt dieselben Prüfungen mit der ältesten
unterstützten Python-Version aus. Er ist Pflicht für den Merge, ebenso der Job `bauen`, der das Paket
baut und ausprobiert.

**Verworfen:** Das Betriebssystem als weitere Achse der Matrix. Das änderte die Namen der vorhandenen
Jobs, auf die der Branch-Schutz wartet, und prüfte jede Python-Version doppelt.

**Folgen:** Die Schritte stehen in `ci.yml` zweimal. Ein Merge wartet zusätzlich auf den Windows-Job.
