# Release: Version 0.35 – Ganze Saison im Index, Betrieb

**Stand:** 01.12.2026 · Version 0.35 · Entscheide Carsten 01.12.2026

**Commit:** Version 0.35: Ganze Saison im Index, Container ohne root, Glossar, Showcase-Zahlen

## Was ändert sich?

- **Google:** Spielseiten der ganzen Saison 2026/27 dürfen in den Index, auch Spiele vor dem Livegang (26.11.).
  Bedingungen bleiben: mindestens 6 von 8 Kennzahlen, kein „Werte ab …“, kein Sonderstatus. Die Sitemap wächst entsprechend.
- **Container ohne root:** Alle eigenen Container laufen als Benutzer 10001. Das Einspiel-Skript ordnet die Ordner ab
  jetzt bei jedem Lauf selbst zu – **diesmal einmalig von Hand** (siehe unten), weil noch das alte Skript läuft.
- **Platzhalterseite** läuft nicht mehr mit; sie startet nur noch, wenn der Rückweg auf einen Stand vor dem Livegang geht.
- **Glossar:** „letzte 10 Ligaspiele jeder Mannschaft“ (wie Methodik).
- **Showcase „Projekt“:** 9’771 / 5’938 Codezeilen, „> 950 Testfälle“.
- Kleine Bereinigungen im Code (ohne sichtbare Wirkung).

## Vor dem Einspielen (einmalig)

```bash
cd /docker/football-dashboard && chown -R 10001:10001 data import backup geheim && chmod 700 geheim && chmod 600 geheim/* && chmod -R a+rX website-bilder
```

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

## Nach dem Einspielen (einmalig)

```bash
docker compose -f /docker/football-dashboard/docker-compose.yml stop soccer-placeholder
```

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.35 – Ganze Saison im Index, Betrieb“.
- Benutzer der Container (nur lesend):
  ```bash
  docker exec soccer-import id -u
  ```
  Erwartet: `10001`.
- Der nächste Lauf des Imports (spätestens 04:00) läuft ohne Fehler; im Dashboard „Datenimport/API“ steht „übernommen“.

## Im Browser prüfen

1. Dashboard → „Datenimport/API“: kein Fehler; nach dem nächsten Lauf Status „übernommen“.
2. Website, Showcase und Besuchermonitoring laden wie bisher; Kontaktformular einmal senden (Bestätigung erscheint).
3. `https://soccer-intelligence.com/showcase/project`: 9’771 / 5’938 Codezeilen, „> 950 Testfälle“.
4. `https://soccer-intelligence.com/de/glossar/`: „letzten 10 Ligaspielen jeder Mannschaft“.
5. Eine Spielseite vom 22./23.11. (z. B. aus dem Archiv): im Quelltext kein `noindex` mehr, sofern 6 von 8 Kennzahlen
   bewertet sind. Search Console: Die Zahl „durch noindex ausgeschlossen“ sinkt über die nächsten Tage.
