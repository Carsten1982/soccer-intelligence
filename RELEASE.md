# Release: Version 0.45 – Sicherheit und UX-Review Release_27

**Stand:** 29.12.2026 · Version 0.45 · freigegeben von Carsten 29.12.2026 („S1–S3 umsetzen. U1–U3“, „0.45 mit S4
starten“, Darstellung freigegeben nach Vergleich vorher/nachher)
(Einzelheiten: Sicherheit `docs/tests/pruefprotokoll_sicherheit_0.45.md`; Website `docs/08_Website.md`, Abschnitte 4
und 11; Einspielen `docs/01_Technisches_Setup.md`, Abschnitt 0)

**Commit:** Version 0.45: Sicherheit (Zwischenspeicher, Datensätze nur Vorschau, Rückfrage beim Einspielen, Formulare nur eigene Website) und UX-Review Release_27

## Was ändert sich?

**Website (UX-Review Release_27 des Design-Chats):**
- **Spielseite:** Bei „Nicht eingestuft“ sind Wert und Pfeil grau statt rot/grün, der Balken ist schraffiert wie bei
  „Zu wenig Daten“. „Keine Auffälligkeit“ und auffällige Werte bleiben unverändert.
- **Spieltag:** „Nicht auffällig“ in der Legende hat die Form der Chips stark/mittel/gering, ohne Quadrat.
- **Teamnamen:** keine automatische Silbentrennung mehr („Udi-/nese Calcio“). Getrennt wird nur an festen Stellen in
  langen Namen (Mönchen-gladbach, Wolver-hampton; Liste in `app/config/website.toml`). Die Auswertung zeigt auf Handy
  und Tablet (unter 1100 px) Heimteam, Ergebnis und Gastteam untereinander, wie die Spielseite.
- Cookie-Knöpfe bleiben wie bisher (Entscheid Carsten).

**Sicherheit (Phase 2):**
- Erfundene Angaben in der Adresse (`?x=1` …) rechnen keine Seite mehr neu; Traefik bremst die Website bei 10 statt
  30 Anfragen pro Sekunde je Adresse (kurzzeitig 50 statt 100).
- Die Datensätze `/daten/…` gibt es nur noch in der Vorschau.
- Formulare (Cookie-Wahl, Kontakt) werden nur noch von der eigenen Website angenommen.
- `einspielen.sh` fragt nach, bevor es Dateien übernimmt, die den Server steuern.
- Auf dem Server seit 29.12.2026 (von Carsten eingerichtet, nicht Teil des Codes): fail2ban für SSH.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`.) **Neu:** Dieses Release ändert `docker-compose.yml` (Anfragebremse) und
`tools/einspielen.sh`. Darum zeigt Schritt 1 noch mit dem alten Skript die Dateiliste, ab dem nächsten Release
zusätzlich „ACHTUNG … Übernehmen? (j/n)“. Keine neuen Schlüssel, keine Änderung an `.env`.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1135, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.45 – Sicherheit, UX-Review Release_27“.
- Zugangsprüfung wie bei 0.44: fünf Zeilen „… in Ordnung“.
- Die nächste Zeile „lastmod: …“ im Protokoll von `soccer-import` meldet einmalig mehr geänderte Adressen als sonst:
  die Spielseiten (neue Darstellung von „Nicht eingestuft“) und die Seiten mit Mönchengladbach und Wolverhampton.

## Im Browser prüfen

1. Eine Spielseite mit einer Karte „Nicht eingestuft“ → Prozentwert und Pfeil grau, Balken schraffiert.
2. Spieltag einer Liga → in der Legende „Nicht auffällig“ mit Rahmen wie die Chips daneben.
3. Auf dem Handy die Auswertung eines gespielten Spiels mit langen Namen (z. B. Serie A, „Udinese Calcio“) → Namen
   untereinander, nicht mitten im Wort getrennt.
4. `https://soccer-intelligence.com/daten/start.json` → Seite „nicht gefunden“ (404).
5. `https://soccer-intelligence.com/de/?test=1` → Startseite wie gewohnt.
6. Cookie-Einstellungen ändern und speichern → funktioniert wie bisher.
7. Optional Kontaktformular mit einer Testnachricht → kommt an wie bisher.
