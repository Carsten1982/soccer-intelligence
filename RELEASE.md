# Release: Version 0.46 – Prognose-Controlling und Release 27/28

**Stand:** 31.12.2026 · Version 0.46 · freigegeben von Carsten 31.12.2026 (Entwürfe Release_27_28_Final, Entscheide
E1–E4, Testfälle bestätigt mit „R1 Vorschlag passt, R2 passt“)
(Einzelheiten: Regeln `docs/03_KPI_Regelwerk.md`, Abschnitt 11.6, Testfälle `docs/tests/test_prognose_controlling.md`;
Seite `docs/08_Website.md`, Abschnitt 14; Betrieb `docs/09_Betrieb_EMail.md`, Abschnitt 4.2)

**Commit:** Version 0.46: Prognose-Controlling und Release 27/28

## Was ändert sich?

**Neue Showcase-Seite „Prognose-Controlling“** unter `/showcase/ki-automation/forecast` (Englisch
`/en/showcase/ai-automation/forecast`), nach dem Entwurf des Design-Chats (Release_28). Sie zeigt, wie oft die
Voraussagen der Plattform (Spiele mit Signal stark/mittel/gering) in der laufenden Saison eingetroffen sind, je Liga und
Kennzahl, verglichen mit den Vorjahren 2019/20 bis 2025/26. Status, Empfehlungen und Vorschläge folgen festen Regeln
(Regelwerk 11.6). Die Plattform ändert nie selbst Schwellen oder Stufen.
- **Rechnung im Hintergrund:** Der Import-Dienst rechnet neu, sobald sich Datenbank, Schwellen- oder Ligendatei ändern
  (also nach jedem Spiel), in einem eigenen Prozess, und schreibt `import/prognose.json`. Die Website liest nur diese
  Datei. Scheitert die Rechnung, bleibt der letzte Stand stehen (Hinweis auf der Seite, kein Alarm-Mail).

**Weitere Änderungen am Showcase (Release 27/28):**
- **KI-Seite:** neue Reihenfolge: 01 Besuchermonitoring, 02 Datenmonitoring, 03 SEO-Agent, 04 Prognose-Controlling.
  Karte 04 ersetzt den „Competitor Intelligence Agent“, ist verlinkt und steht auf **„Im Betrieb“** (im Entwurf noch „In
  Entwicklung“ als Annahme; die Seite läuft mit echten Daten. Zurücknehmen ginge mit einer Zeile in `showcase.py`).
- **Projekt:** Die Agenten-Kachel heisst „Prognose-Controlling (Qualität der Voraussagen)“, mit neuem Symbol und „Im Betrieb“.
- **Datenmonitoring:** Unter „Spiele je Liga“ steht der Zeitraum, aus den Daten gelesen: „Saison 2018/19 bis heute“
  (nicht 2019/20 wie im Entwurf: die Karte zählt auch die Referenzsaison).
- **Besuchermonitoring:** Die y-Achse von „Besucher im Verlauf“ ist beschriftet. Sie reicht bis zum Doppelten des
  höchsten Werts, in runden Schritten und nur mit ganzen Besuchern. **Abweichung vom Entwurf:** Der Titel heisst bei 90
  Tagen „Besucher pro Woche“ und bei 12 Monaten „Besucher pro Monat“, nicht „Besucher pro Tag (Ø)“, denn GA4 liefert dort
  eindeutige Besucher je Woche bzw. Monat. Diese lassen sich nicht in Tageswerte umrechnen.
- **Spielseite, Rückbau aus 0.45:** Bei „Nicht eingestuft“ sind Wert, Pfeil und Balken wieder hellgrün/hellrot wie
  „Keine Auffälligkeit“. Chip „Nicht eingestuft“ und der Hinweis darunter bleiben.

**Abweichungen der neuen Seite vom Entwurf** (`08`, Abschnitt 14; gehen als Rückmeldung an den Design-Chat): keine
Prototyp-Leiste und kein Entwurfsband; die Statuspille zeigt die Zeit der Berechnung statt „nach Spieltag …“; Vorjahre
mit weniger als 20 Voraussagen sind im Diagramm hell und gestrichelt und im Streifen ohne Punkt; Reiter und Zeilen sind
Links (ohne Skript), „Was bedeutet «Spanne»?“ klappt ohne Skript auf; ist das Fenster schmaler als die Tabelle, scrollt
nur die Tabelle seitlich.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`.) Keine neuen Schlüssel, keine Änderung an `.env`, `docker-compose.yml` oder
`tools/einspielen.sh`.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1191 bestanden, 18 übersprungen, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.46 – Prognose-Controlling, Release 27/28“.
- Zugangsprüfung wie bei 0.45: fünf Zeilen „… in Ordnung“.
- Spätestens eine Minute nach dem Neustart von `soccer-import` startet die Rechnung des Prognose-Controllings. Etwa
  eine Minute später steht im Protokoll „Prognose-Controlling: berechnet“:

  ```bash
  docker logs soccer-import --since 15m 2>&1 | grep Prognose
  ```

- Auf der Seite: **23 Kennzahlen** mit Signal (Summe der Zahlen in „Der Stand in Kürze“), 41 ohne Signal. Die Kachel
  „Durchschnitt der Vorjahre (Saison 2019/20 bis 2025/26)“ zeigt voraussichtlich **60 %** mit „4’749 von 7’882
  Voraussagen eingetroffen“ wie im bestätigten Testfall, denn die Vorjahre ändern sich nicht. Weicht das ab, bitte
  melden. Die laufende Saison hat auf dem Server mehr Spieltage als die Referenz-Datenbank, darum andere Zahlen.
- Die nächste Zeile „lastmod: …“ im Protokoll meldet einmalig mehr geänderte Adressen als sonst: die Spielseiten mit
  „Nicht eingestuft“ (Rückbau).

## Im Browser prüfen

1. `https://soccer-intelligence.com/showcase/ki-automation` → Reihenfolge 01 Besuchermonitoring, 02 Datenmonitoring,
   03 SEO, 04 Prognose-Controlling. Alle vier „Im Betrieb“, Karte 04 führt auf die neue Seite.
2. Neue Seite `https://soccer-intelligence.com/showcase/ki-automation/forecast`:
   - oben „Letzte Berechnung: … Uhr“;
   - zwei Kacheln und „Der Stand in Kürze“;
   - Reiter der vier Ligen. Ein Klick auf eine Zeile zeigt darunter den Satz zur Spanne und die zwei Diagramme;
   - Handlungsempfehlungen und Auswertung je Signalstufe;
   - ein gelber Warnhinweis nur bei Ligen mit weniger als 12 Spieltagen.
3. Dieselbe Seite auf Englisch (Sprachauswahl oben) → gewählte Liga bleibt, Zahlen mit Punkt und „pp“.
4. `https://soccer-intelligence.com/showcase/project` → Kachel „Prognose-Controlling (Qualität der Voraussagen)“, „Im Betrieb“.
5. Datenmonitoring → unter „Spiele je Liga“ „Saison 2018/19 bis heute“.
6. Besuchermonitoring → links am Diagramm Zahlen und oben „Besucher pro Tag“. Bei „90 Tage“ steht „Besucher pro Woche“.
7. Eine Spielseite mit einer Karte „Nicht eingestuft“ → Wert und Balken wieder hellgrün/hellrot, Chip und Hinweis bleiben.
