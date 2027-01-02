# Release: Version 0.47 – Code-Prüfung Paket 2, Release 29

**Stand:** 02.01.2027 · Version 0.47 · freigegeben von Carsten 02.01.2027 („Bitte Punkte 1–9 beheben plus die hier
hochgeladenen Änderungen im Showcase“; Paket Release_29_Textaenderungen vom 02.01.2027)
(Einzelheiten: Website `docs/08_Website.md`, Abschnitte 3, 13.3 und 14; Alarme und Prognose `docs/09_Betrieb_EMail.md`,
Abschnitte 3.3 und 4.2; SEO-Seite `docs/10_SEO_Agent.md`, Abschnitt 9.3; Einspielen `docs/01_Technisches_Setup.md`,
Abschnitt 6.1; Codezeilen `01`, Abschnitt 8.1)

**Commit:** Version 0.47: Code-Prüfung Paket 2 (Befunde 1–9), Showcase-Texte Release 29, Codezeilen neu gezählt

## Was ändert sich?

**Code-Prüfung Paket 2 (Website, Betrieb, Werkzeuge), Befunde 1–9.** Sichtbar ändert sich dabei fast nichts; die
Plattform wird robuster:
1. **SEO-Seite:** Nur Adressen (`?url=…`) und Seitenzahlen, die es im Bericht gibt, erzeugen eigene Ansichten. Erfundene
   Adressen füllten bisher den Zwischenspeicher der Website. Eine unbekannte Adresse zeigt jetzt die Seite ohne
   Detailspalte, eine zu hohe Seitenzahl die letzte Seite.
2. **Einspielen:** Das Skript fragt auch nach, wenn sich die Module ändern, die die Server-Überwachung jede Minute als
   root lädt (`app/betrieb/alarme.py`, `mail.py`, `__init__.py`). Gilt ab dem nächsten Einspielen.
3. **Excel der Methodik:** wird nur noch einmal je Sprache und Stand der Schwellendatei erzeugt, nicht bei jedem Abruf.
4. **Alarm-Mail bei höherer Stufe** (Warnung → Kritisch): Scheitert der Versand, wird sie nachgeholt. Bisher kam erst
   die Erinnerung nach 24 Stunden.
5. **Entwarnung „BEHOBEN“:** Scheitert der Versand, wird sie nachgeholt (höchstens 7 Tage; entfällt, wenn der Alarm
   wiederkommt). Die Dauer in der Mail ist jetzt die echte Dauer bis zur Behebung.
6. **Marke eines abgebrochenen Einspielens** (`backup/EINSPIELEN_OFFEN`): Der Rückweg (`zurueck.sh`) entfernt sie, und
   eine veraltete Marke verschwindet beim nächsten „Nichts Neues“. Sonst verschob die Server-Überwachung den Neustart am
   Dienstag bis zum nächsten Release.
7. **Prognose-Controlling:** Wird die Rechnung hart beendet (z. B. Speicher voll), trägt der Import-Dienst einen Fehler
   ein und versucht es erst nach einer Stunde wieder, nicht jede Minute.
8. **Besuchermonitoring:** Der tägliche Abruf aus Google Analytics läuft als eigener Prozess wie das
   Prognose-Controlling. Eine langsame Antwort von Google hält den Import-Dienst nicht mehr auf.
9. **Zwischenspeicher der Website:** Eine langsame Seite hält keine andere mehr auf (Sperre je Seite statt für alle,
   höchstens vier Rechnungen zugleich). Ist der Speicher voll, fallen die am längsten nicht genutzten Seiten weg, statt
   dass er ganz geleert wird.

**Showcase-Texte nach Release_29** (Design-Chat, 02.01.2027, Teil B), Deutsch und Englisch:
- **Start und Projekt, Einleitung (B1):** „Soccer Intelligence nutzt historische Fussballdaten, um statistische
  Auffälligkeiten zu erkennen und daraus mögliche Spielverläufe zu prognostizieren.“
- **Projekt, Produkt (B2):** „Fussballspiele analysieren. Statistische Auffälligkeiten erkennen. Mögliche Spielverläufe
  prognostizieren.“ und der neue Absatz darunter.
- **Prognose-Controlling (B3):** neuer Untertitel unter „Der Stand in Kürze“; „Trefferquote der Prognosen je Liga“ statt
  „Ergebnisse je Liga“, mit neuer Einleitung. Die Saison darin kommt aus den Daten (heute 2026/27), nicht fest aus
  dem Text.
- **Prognose-Controlling, Zurück-Link oben (Teil A):** „KI-Agenten & Automatisierung“ statt „Zurück zur Übersichtsseite“,
  wie auf den übrigen Dashboards. Das Ziel bleibt die KI-Seite.
- **Besuchermonitoring (B4):** „Gezählt werden nur Besucher, die der Verwendung von Analyse-Cookies zugestimmt haben.“
- Übrige Punkte des Pakets waren schon so umgesetzt (Datenmonitoring „Saison 2018/19 bis heute“ aus den Daten,
  y-Achse beim Besuchermonitoring).

**Projekt in Zahlen neu gezählt** (02.01.2027, gleiche Regeln wie am 01.12.2026; ohne Leerzeilen und reine
Kommentarzeilen, nur Dateien in Git): **13’925 Codezeilen Backend** (vorher 9’771), **7’678 Frontend** (vorher 5’938),
**„> 1’200 Testfälle“** (1’242 gesammelt; vorher „> 950“). Aufteilung in `01`, Abschnitt 8.1.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`.) Keine neuen Schlüssel, keine Änderung an `.env`, `docker-compose.yml` oder
`Dockerfile`.

**Rückfrage „Übernehmen? (j/n)“ mit `j` beantworten.** Dieses Release ändert Dateien, die den Server steuern, und
ist darum hier angekündigt: `tools/einspielen.sh` (Befunde 2 und 6), `tools/zurueck.sh` (Befund 6) und
`app/betrieb/alarme.py` (Befunde 4 und 5; die Server-Überwachung nutzt die neue Fassung ab der nächsten Minute nach
der Übernahme). Die neue Fassung von `einspielen.sh` gilt erst ab dem nächsten Aufruf.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1’224 bestanden, 18 übersprungen, ganze Suite wie auf GitHub;
  auf dem Server wie gewohnt etwas weniger). Dashboard-Fusszeile: „Version 0.47 – Code-Prüfung Paket 2, Release 29“.
- Zugangsprüfung wie bei 0.46: fünf Zeilen „… in Ordnung“.
- Spätestens eine Minute nach dem Neustart von `soccer-import` rechnet das Prognose-Controlling wie gewohnt, wenn sich
  der Datenstand geändert hat; sonst bleibt die Datei, wie sie ist.
- Besuchermonitoring: am nächsten Morgen ab 05:30 im Protokoll wie bisher „Besuchermonitoring: Werte bis … gespeichert“
  (jetzt aus dem eigenen Prozess):

  ```bash
  docker logs soccer-import --since 24h 2>&1 | grep Besuchermonitoring
  ```

- Keine Alarm-Mail wegen des Einspielens. Die Testmails nach dem Einspielen kommen wie gewohnt.

## Im Browser prüfen

1. `https://soccer-intelligence.com/showcase` → Einleitung „… um statistische Auffälligkeiten zu erkennen und daraus
   mögliche Spielverläufe zu prognostizieren.“
2. `https://soccer-intelligence.com/showcase/project` → gleiche Einleitung; Produkt „Fussballspiele analysieren.
   Statistische Auffälligkeiten erkennen. Mögliche Spielverläufe prognostizieren.“; in „Projekt in Zahlen“ 13’925 und
   7’678 Codezeilen und „> 1’200“ Testfälle.
3. `https://soccer-intelligence.com/showcase/ki-automation/forecast` → oben der Link „KI-Agenten & Automatisierung“
   (führt zur KI-Seite); unter „Der Stand in Kürze“ der neue Untertitel; „Trefferquote der Prognosen je Liga“ mit
   „… in der laufenden Saison 2026/27 eingetroffen sind …“.
4. Dieselbe Seite auf Englisch → „AI agents & automation“, „Success rate of the forecasts by league“, „… in the current
   2026/27 season …“.
5. Besuchermonitoring → unter den Kennzahlen „Gezählt werden nur Besucher, die der Verwendung von Analyse-Cookies
   zugestimmt haben. …“
6. SEO-Seite mit erfundener Adresse:
   `https://soccer-intelligence.com/showcase/ki-automation/seo-agent?url=/de/gibt-es-nicht/` → Seite ohne Detailspalte
   rechts (vorher der Hinweis „Diese Adresse gehört nicht zu den geprüften Seiten.“). Ein Klick auf eine Adresse in
   einer Liste zeigt die Detailspalte wie bisher.
7. Methodik → Excel-Datei herunterladen → öffnet sich wie bisher.
