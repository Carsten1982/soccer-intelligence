# Release: Version 0.39 – Glossar alphabetisch

**Stand:** 13.12.2026 · Version 0.39 · Auftrag Carsten 13.12.2026

**Commit:** Version 0.39: Glossar je Themenbereich alphabetisch (Deutsch und Englisch)

## Was ändert sich?

- **Glossar** (`/de/glossar/`, `/en/glossary/`): In allen vier Bereichen stehen die Begriffe alphabetisch, je Sprache
  nach dem angezeigten Namen. Umlaute zählen wie der Grundbuchstabe („Über 2,5 Tore“ steht unter U, nach „Letzte 5
  Spiele“). Die Texte selbst sind unverändert, es fehlt kein Begriff (14 / 8 / 11 / 4).
- Sonst keine Änderung.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.39 – Glossar alphabetisch“.
- **Vor dem „j“ ein bis zwei Minuten warten** und im Dashboard „Datenimport/API“ Systemstatus und Alarme ansehen: keine
  neuen Alarme (seit 0.39 fester Schritt, Lehre aus 0.38).

## Im Browser prüfen

1. `https://soccer-intelligence.com/de/glossar/`
   - Grundbegriffe: Abweichung, Auffälliges Spiel, Bestätigt / Nicht bestätigt, Erwartungswert, Ligadurchschnitt,
     Mehrwert, Richtung, Schwelle, Signalqualität, Spanne, Statistische Auffälligkeit, Trefferquote, Vergleichswert,
     Vorläufig (V)
   - Kennzahlen: Beide Teams treffen, Ecken, Erwartete Schüsse aufs Tor, Erwartete Tore, Erwartete Tore 1. Halbzeit /
     2. Halbzeit, Gelbe Karten, Letzte 5 Spiele, Über 2,5 Tore
   - Spielstatus: Abgebrochen, Abgesagt, Am grünen Tisch gewertet, Ausgesetzt, Endstand, Gespielt, Nachholspiel,
     Verschoben, Vorgezogen, Werte ab …, Zu wenig Daten
   - Datenstand und Zeiten: Anstoßzeiten, Datenstand, Spielpause …, Spielplan zuletzt aktualisiert
2. `https://soccer-intelligence.com/en/glossary/`
   - Key terms: Baseline, Confirmed / Not confirmed, Deviation, Direction, Expected value, League average,
     Provisional (P), Range, Signal quality, Standout match, Standout statistic, Success rate, Threshold, Uplift
   - Statistics: Both teams to score, Corners, Expected shots on target, Expected total goals, Expected total goals in
     the first half / …, Last 5 matches, Over 2.5 goals, Yellow cards
   - Match status: Abandoned, Brought forward, Cancelled, Final score, Not enough data, Played, Postponed, Rescheduled
     match, Result awarded, Suspended, Values from …
   - Data and times: Break, winter break, summer break, Data as of, Fixture list last updated, Kick-off times
3. Die Sprungmarken oben („Auf dieser Seite“) führen weiter zu den vier Bereichen.
