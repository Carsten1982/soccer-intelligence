# Release: Version 0.43 – lastmod in der Sitemap, Prüfungen hreflang und strukturierte Daten

**Stand:** 18.12.2026 · Version 0.43 · freigegeben von Carsten 18.12.2026 („Variante B freigeben“, „0.43 freigeben“
mit den drei Empfehlungen)
(Einzelheiten: lastmod `docs/08_Website.md`, Abschnitte 4.2 und 10; Prüfungen `docs/10_SEO_Agent.md`, Abschnitte 5, 6
und 14)

**Commit:** Version 0.43: lastmod in der Sitemap (Fingerabdruck), SEO-Agent mit Prüfungen hreflang und strukturierte Daten

## Was ändert sich?

- **`lastmod` in der Sitemap:** Jede Stunde, nach dem Schnappschuss-Lauf, erzeugt `soccer-import` alle Seiten der
  Sitemap einmal und vergleicht einen Fingerabdruck ihres Hauptinhalts mit dem letzten Lauf. Hat sich etwas geändert
  (neue Werte, „Gespielt“, Endstand, Korrektur, neuer Text), bekommt die Seite in der Sitemap das neue Datum. Reiner
  Zeitablauf, Neustarts oder Releases ohne Textänderung ändern nichts. Speicher: `import/seo/lastmod.json`.
- **Erster Lauf:** In der ersten vollen Stunde nach dem Einspielen bekommen alle Seiten dieses Datum (einmalig, danach
  nur noch echte Änderungen). Bis dahin ist die Sitemap wie bisher, nur ohne `lastmod`.
- **SEO-Agent – zwei neue Prüfungen** (22 statt 20):
  - **21 „hreflang“** (Indexierung): verweisen deutsche und englische Fassung gegenseitig aufeinander, mit de, en und
    x-default, auf erreichbare, indexierbare Ziele, gleich in Seite und Sitemap?
  - **22 „Strukturierte Daten“** (OnPage): JSON-LD lesbar, erwartete Typen und Pflichtfelder da; dazu das Urteil von
    Google (Rich Results) aus der Indexierungsprüfung – ohne zusätzliches Kontingent.
  - **„Sitemap-Inhalt“** prüft zusätzlich `lastmod`; **„Sitemap erreichbar“** zeigt, wann Google die Sitemap zuletzt
    gelesen hat.
- **Score:** Der Sprung zur Vorwoche durch die zwei neuen Prüfungen wird nur vermerkt, nicht neu gerechnet (dein
  Entscheid). Erwartet: beide bestehen, der Score steigt leicht oder bleibt.
- **Zur Freigabe (A21):** englische Texte der 8 neuen Empfehlungsregeln (`app/seo_agent/empfehlungen.py`).

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.) Keine neuen Schlüssel, keine Änderung an
`.env` oder `docker-compose.yml`. Die Datenbank des Agenten bekommt beim ersten Zugriff die Spalte `rich` (automatisch).

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1096, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.43 – lastmod in der Sitemap, Prüfungen hreflang und strukturierte Daten“.
- Zugangsprüfung wie bei 0.42: fünf Zeilen „… in Ordnung“.
- Nach der nächsten vollen Stunde im Protokoll von `soccer-import` eine Zeile
  „lastmod: … Adressen, … geändert, 0 entfernt (… s)“ – beim ersten Lauf „geändert“ = Anzahl Adressen. Die Dauer bitte
  notieren (Schätzung: unter einer Minute).
- Bis zum Crawler-Lauf am Sonntag zeigt der Reiter „SEO-Agent“ die neuen Prüfungen als „Nicht geprüft“ bzw. mit dem
  alten Crawl; die Rich-Results-Angaben von Google kommen erst mit der Indexierungsprüfung am 27./28.12. (die vom 20./21.12. lief vor dem Einspielen).

## Im Browser prüfen

1. Nach der nächsten vollen Stunde: `https://soccer-intelligence.com/sitemaps/seiten.xml` → jeder Eintrag hat
   `<lastmod>2026-12-…T…+01:00</lastmod>` direkt nach `<loc>`.
2. `https://soccer-intelligence.com/sitemap.xml` → jeder Teil hat ein `<lastmod>`.
3. Eine Stunde später nochmals `seiten.xml` öffnen: Methodik, Glossar, Impressum behalten ihr Datum (keine Änderung).
4. Auf dem Server (nur lesend): Laufzeit und Zahlen des Messlaufs
   ```bash
   docker logs soccer-import --since 2h 2>&1 | grep lastmod
   ```
5. Dashboard, Reiter „SEO-Agent“ → Tabelle der Prüfungen enthält „hreflang“ (Indexierung) und „Strukturierte Daten“
   (OnPage); nach dem Crawler-Lauf am Sonntag mit Ergebnis.
6. Showcase-Seite `https://soccer-intelligence.com/showcase/ki-automation/seo-agent` → „Prüfungen des Agenten“ zeigt
   22 Prüfungen; Englisch „hreflang“ und „Structured data“.
