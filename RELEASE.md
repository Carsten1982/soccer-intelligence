# Release: Version 0.39 – Glossar alphabetisch, Texte Release_24

**Stand:** 13.12.2026 · Version 0.39 · Auftrag Carsten 13.12.2026 · Release_24 des Design-Chats (Version 613)

**Commit:** Version 0.39: Glossar alphabetisch, Texte Release_24 (Startseite, Methodik, „flag“)

## Was ändert sich?

- **Glossar** (`/de/glossar/`, `/en/glossary/`): In allen vier Bereichen stehen die Begriffe alphabetisch, je Sprache
  nach dem angezeigten Namen. Umlaute zählen wie der Grundbuchstabe („Über 2,5 Tore“ steht unter U, nach „Letzte 5
  Spiele“). Die Texte selbst sind unverändert, es fehlt kein Begriff (14 / 8 / 11 / 4).
- **Startseite, Karte „Wir markieren“:** neuer Text „Wir markieren deutliche Abweichungen nur dann, wenn vergleichbare
  Auffälligkeiten durch historische Spieldaten bestätigt werden. Unsere Methodik im Detail.“ (Link am Ende). Englisch
  „We flag“ mit „Learn more about our methodology“.
- **Englisch „flag“ statt „highlight“** auf Startseite (SEO-Absatz), Spieltag (Description, SEO-Absatz) und Methodik
  („Putting it in context“).
- **Methodik, Ebene 1:** neue Einleitung, neuer Abschnitt „Wann gilt ein Wert als auffällig?“ (drei Absätze, Beispiel
  Bundesliga „mehr als 15 % über oder mehr als 10 % unter“), neue Texte der drei Schritte, „Abweichungen“ statt
  „Kombinationen“ (auch Ebene 3, „Nicht eingestuft“).
- **Methodik, Ebene 2:** Rechenbeispiel Abweichung +23,27 % (vorher +23,31 %).
- Die englischen Texte stammen vom Design-Chat und sind nicht durch die Übersetzungsprüfung gelaufen.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.39 – Glossar alphabetisch, Texte Release_24“.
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
4. Startseite `/de/` und `/en/`: Karte „Wir markieren“ / „We flag“ mit neuem Text, Link am Textende, der Punkt danach
   ist nicht unterstrichen. Auch auf dem Handy (320–412 px) ansehen: Umbruch in Ordnung.
5. Methodik `/de/methodik/` und `/en/methodology/`, Ebene 1: Überschrift „Wann gilt ein Wert als auffällig?“ mit drei
   Absätzen vor den drei Schritten; Karte „Die Abweichungen · 23 von 64 Abweichungen“; Handy-Ansicht prüfen.
6. Methodik Ebene 2: „Abweichung +23,27 %“ (EN „+23.27%“).
7. Spieltag-Seite Englisch: SEO-Absatz unten „… are flagged in the list.“
