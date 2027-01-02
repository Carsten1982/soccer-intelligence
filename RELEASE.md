# Release: Version 0.48 – Robustheit und Effizienz

**Stand:** 02.01.2027 · Version 0.48 · freigegeben von Carsten 02.01.2027 („Bitte Teil A und B umsetzen“; Prio-Liste
aus dem Code-Review durch ChatGPT und den offenen Befunden der Code-Prüfung Paket 2)
(Einzelheiten: Alarme, Statusmail, Laufzeiten, Kontaktformular `docs/09_Betrieb_EMail.md`, Abschnitte 3.1, 4, 5, 6;
Laufplan `docs/06_Datenlieferung.md`, 10.2 B1; Website `docs/08_Website.md`, Abschnitte 3 und 12)

**Commit:** Version 0.48: Robustheit und Effizienz (Befunde 11–15, Code-Review B1/B2/A1, requests)

## Was ändert sich?

Keine neue Funktion und keine sichtbare Änderung im Normalfall. Die Plattform wird robuster gegen kaputte Eingaben und
rechnet sparsamer.

**Teil A – Fehler, die man bemerken würde** (Befunde 11–15 der Code-Prüfung Paket 2):
1. **Kontaktformular:** Eine Antwort wie „4²“ oder eine hochgestellte Ziffer in der Rechenaufgabe zeigt jetzt den
   Hinweis am Feld. Bisher kam eine Fehlerseite, und die Nachricht war weg.
2. **Daten-Alarme:** Eine Anfrage- oder Entscheid-Datei ohne lesbare Spiel-ID schaltet die Daten-Alarme nicht mehr
   stumm. Ein offener Punkt ohne ID bleibt gemeldet.
3. **Laufzeiten:** Ein Datum in Anführungszeichen in `app/config/laufzeiten.toml` wird gelesen. Ein unlesbarer
   Eintrag wird übersprungen und im Protokoll gemeldet, statt Alarme, Statusmail und den Dashboard-Block zu stoppen.
4. **Datenmonitoring (Showcase) und Statusmail:** Eine beschädigte Zeile im Ereignisprotokoll wird übergangen. Bisher
   zeigte die Seite nur noch den Hinweis „nicht verfügbar“.
5. **Statusmail:** Läuft der Import-Dienst am Montag nicht, kommt die Statusmail bei der nächsten Gelegenheit in
   derselben Woche (einmal je Woche). Bisher fiel sie aus.

**Teil B – Effizienz** (Code-Review durch ChatGPT, am Code geprüft):
6. **Spielplan im Import-Dienst:** Der Dienst fragt alle 30 Sekunden, ob ein Lauf fällig ist, und öffnete dafür jedes
   Mal die Spielplan-Excel zweimal. Jetzt liest er sie nur, wenn sich die Datei ändert. Gemessen (lokal, Spielplan aus
   den echten Spiellisten der vier Ligen, 1’445 Spiele): 214 ms → 0,05 ms je Prüfung. Ergebnis gleich: alte und neue
   Fassung über 300 Tage verglichen, 0 Abweichungen.
7. **Datenspeicher der Website:** Fragen mehrere Seiten gleichzeitig nach denselben Zwischenergebnissen (z. B. zwei
   Spiele desselben Spieltags nach einem neuen Datenstand), rechnet nur eine. Ist der Speicher voll, fallen die ältesten
   Einträge weg statt aller.
8. **Gemeinsame Lesehilfe für JSON** (`app/core/jsonio.py`) statt vier gleicher Kopien. Keine Wirkung auf die Zeit.
9. **requests 2.34.2** statt 2.32.5 (Sicherheitsmeldung von Dependabot, Stufe mittel; die betroffene Funktion nutzen
   wir nicht, behoben ab 2.33.0).

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`.) Keine neuen Schlüssel, keine Änderung an `.env`, `docker-compose.yml`,
`Dockerfile` oder `tools/`.

**Rückfrage „Übernehmen? (j/n)“ mit `j` beantworten.** Sie kommt, weil `requirements.txt` geändert ist (requests
2.34.2, Punkt 9); das ist hier angekündigt. Beim Neubau lädt Docker die neue Fassung von requests.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1’255 bestanden, 18 übersprungen, ganze Suite wie auf GitHub;
  auf dem Server wie gewohnt etwas weniger). Dashboard-Fusszeile: „Version 0.48 – Robustheit und Effizienz“.
- Zugangsprüfung wie bei 0.47: fünf Zeilen „… in Ordnung“ (Google-Zugriffe laufen über requests).
- Im Protokoll von `soccer-import` keine Zeile „Laufzeiten: … übersprungen“ (die Datei auf dem Server ist in Ordnung):

  ```bash
  docker logs soccer-import --since 15m 2>&1 | grep -i laufzeiten
  ```

  Keine Ausgabe ist das erwartete Ergebnis.

## Im Browser prüfen

1. Dashboard, Reiter Datenimport/API → „Läufe heute“, „Nächster Lauf“ und der Block „Laufzeiten“ wie vor dem
   Einspielen (VPS bis 22.06.2027, Domain bis 23.10.2027, Postfach bis 20.11.2028).
2. `https://soccer-intelligence.com/showcase/ki-automation/data` (Datenmonitoring) → letzte fünf Läufe und „Nächster
   Lauf“ wie bisher.
3. `https://soccer-intelligence.com/de/kontakt/` → Formular ausfüllen, bei der Rechenaufgabe „4²“ eingeben, senden →
   Hinweis am Feld „Das Ergebnis stimmt leider nicht …“, die Eingaben bleiben stehen (keine Fehlerseite). Nicht mit der
   richtigen Antwort absenden, sonst kommt eine echte Mail.
4. Startseite, ein Spieltag und eine Spielseite → wie bisher.
