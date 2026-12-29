# Release: Version 0.44 – Code-Prüfung Paket 1 (SEO-Agent), WebPage auf der Spielseite

**Stand:** 29.12.2026 · Version 0.44 · freigegeben von Carsten 29.12.2026 („Ich gebe 0.44 so frei“, mit den Punkten
1, 2 und 6 der Befunde; dazu der am 28.12. vorgemerkte SEO-Punkt `WebPage`)
(Einzelheiten: Plan der Code-Prüfung `docs/01_Technisches_Setup.md`, Abschnitt 0; SEO-Agent `docs/10_SEO_Agent.md`,
Abschnitte 3, 9 und 11; JSON-LD `docs/08_Website.md`, Abschnitt 4.2)

**Commit:** Version 0.44: Code-Prüfung Paket 1 (SEO-Agent vereinfacht), WebPage auf der Spielseite, kaufmännische Rundung der SEO-Anzeigen

## Was ändert sich?

- **Code-Prüfung, Paket 1 von 3 (SEO-Agent):** Der code-simplifier hat 8 Dateien vereinfacht (doppelter Code zu
  Hilfsfunktionen zusammengefasst, eine nie benutzte Funktion und ungenutzte Parameter entfernt, verschachtelte
  Bedingungen ausgeschrieben). **Das Verhalten ist unverändert:** Vergleich vorher/nachher mit 160 Ausgaben (Bericht,
  Empfehlungen, Datenbank, Statusmail, interner Reiter, Showcase DE/EN, lastmod, Sitemaps) gleich, alle Tests grün.
- **Spielseite mit `WebPage`:** Die strukturierten Daten jeder Spielseite enthalten jetzt neben dem Navigationspfad
  auch `WebPage` (Adresse, Titel, Sprache) – wie alle anderen Seiten. Fehlte seit 0.24 und wurde von Prüfung 22 des
  SEO-Agenten gefunden. Nur im Kopf der Seite: Die Seiten sehen gleich aus und bekommen **kein** neues `lastmod`.
- **Kaufmännische Rundung in allen Zahlen des SEO-Agenten** (Showcase, interner Reiter, Bericht): 2,5 → 3 statt 2,
  0,125 → 0,13 statt 0,12. Die Klickrate wird genauer gerechnet (29 Klicks bei 400 Impressionen: 7,3 % statt 7,2 %),
  die Veränderung zum Vorzeitraum exakt (1’025 statt 1’000 Klicks: +3 % statt +2 %). Betrifft nur Grenzfälle.
- **Text im internen Reiter:** statt „Die öffentliche Showcase-Seite folgt mit 0.42“ der Hinweis auf die Adresse der
  Showcase-Seite. Die Übersicht am Anfang des SEO-Moduls ist auf dem Stand von 0.43.
- **Für Phase 2 (Sicherheit) notiert:** Der Crawler begrenzt die Grösse einer Seite erst nach dem Herunterladen.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.) Keine neuen Schlüssel, keine Änderung an
`.env`, `docker-compose.yml` oder an der Datenbank des Agenten.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1105, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.44 – Code-Prüfung SEO-Agent, WebPage auf der Spielseite“.
- Zugangsprüfung wie bei 0.43: fünf Zeilen „… in Ordnung“.
- Die nächste Zeile „lastmod: …“ im Protokoll von `soccer-import` meldet nur wenige geänderte Adressen (wie sonst
  auch) – das neue `WebPage` steht im Kopf, nicht im Hauptinhalt.
- Nach dem Crawler-Lauf am Sonntag, 03.01.2027: Prüfung „Strukturierte Daten“ ohne die Warnung „erwarteter Typ fehlt:
  WebPage“ auf Spielseiten; die Empfehlung dazu wird vom Agenten als erledigt erkannt.

## Im Browser prüfen

1. Eine Spielseite öffnen, z. B. aus `https://soccer-intelligence.com/de/spieltag/bundesliga/`, Rechtsklick →
   „Seitenquelltext anzeigen“ → im Block `application/ld+json` stehen `"BreadcrumbList"` **und** `"WebPage"`.
2. Optional: dieselbe Adresse im Rich-Results-Test von Google (`https://search.google.com/test/rich-results`) →
   keine Fehler.
3. Dashboard, Reiter „SEO-Agent“ → unten der Hinweis „Öffentliche Showcase-Seite seit 0.42: …“.
4. Showcase-Seite `https://soccer-intelligence.com/showcase/ki-automation/seo-agent` → sieht aus wie vorher.
