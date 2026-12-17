# Release: Version 0.40.1 – Befunde des SEO-Agenten (Archiv-Pfeil, Sitemap)

**Stand:** 17.12.2026 · Version 0.40.1 · freigegeben von Carsten 17.12.2026 nach dem ersten Lauf des SEO-Agenten
(Befunde und Ursachen: `docs/10_SEO_Agent.md`, Abschnitt 13)

**Commit:** Version 0.40.1: Befunde des SEO-Agenten – Pfeil zurück im Archiv, Sitemap schneller und im Speicher

## Was ändert sich?

- **Fehler im Archiv behoben (404):** Hat ein Spieltag ein vorgezogenes Spiel, gibt es seine Archivseite schon, die des
  vorherigen Spieltags aber noch nicht. Der Pfeil zurück führte trotzdem dorthin und landete auf „Seite nicht gefunden“
  (gefunden vom SEO-Agenten: LaLiga Spieltag 23 → 22, Deutsch und Englisch). Jetzt führt er in diesem Fall wie der Pfeil
  nach vorn auf die Spieltag-Seite der Liga. Test F1.
- **Sitemap schneller:** Die Teile je Liga brauchten auf dem Server 15–24 Sekunden (deine Messung); der SEO-Agent wartet
  20 Sekunden, darum war die Sitemap von Serie A „nicht lesbar“ und 292 Seiten fehlten scheinbar. Ursache: Für jedes
  der bis zu 380 Spiele wurde die ganze Spieltag-Übersicht der Liga neu gerechnet. Jetzt einmal je Liga und Tag
  (lokal: Serie A 8,6 s → 2,1 s). Zusätzlich bleibt die fertige Sitemap im Speicher, bis sich die Daten ändern,
  höchstens bis zur nächsten vollen Stunde. Inhalt unverändert: Vollvergleich vorher/nachher mit 6’396 Datensätzen
  (alle Sitemap-Teile, Spiel- und Archivdaten zu vier Zeitpunkten) gleich. Tests F2, F3.
- Auch die Spielseiten werden dadurch etwas schneller (gleiche Rechnung); sichtbar ändert sich dort nichts.
- Die 647 Seiten „Durch noindex ausgeschlossen“ sind kein Fehler der Website (Google-Stand vom November, vor 0.35);
  sie bereinigen sich mit den nächsten Besuchen von Google. Die Regel des Agenten dafür kommt mit 0.41.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1044, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas weniger, weil Tests mit echten
  Daten dort mitlaufen und andere übersprungen werden). Dashboard-Fusszeile: „Version 0.40.1 – Befunde des SEO-Agenten
  (Archiv-Pfeil, Sitemap)“.
- **Neu beim Einspielen** (Schritt aus 0.40, läuft jetzt zum ersten Mal): Zugangsprüfung des SEO-Agenten mit vier
  Zeilen „… in Ordnung“ (Website, Search Console, URL-Prüfung, PageSpeed). Nur ein Hinweis, bricht nie ab.
- Keine neuen Alarme. Der SEO-Agent läuft wie bisher nach Zeitplan (nächster Crawler Sonntag 20.12. 01:00).

## Im Browser prüfen

1. **Archiv-Pfeil:** `https://soccer-intelligence.com/de/spieltag/la-liga/2026-27/23/` öffnen. Oben der Pfeil
   „← Spieltag 22“ führt auf die Spieltag-Seite `…/de/spieltag/la-liga/` (vorher: „Seite nicht gefunden“). Gleich auf
   Englisch: `…/en/matchday/la-liga/2026-27/23/`. Ein normaler Spieltag, z. B. `…/de/spieltag/bundesliga/2026-27/14/`:
   Pfeil zurück führt wie bisher auf das Archiv von Spieltag 13.
2. **Sitemap-Zeiten** auf dem Server, wieder zweimal hintereinander:
   ```bash
   for t in bundesliga premier-league serie-a la-liga; do curl -s -o /dev/null -w "$t: %{http_code} in %{time_total} s\n" https://soccer-intelligence.com/sitemaps/$t-2026-27.xml; done
   ```
   Erwartet: überall 200. Erster Durchlauf je Teil deutlich unter 10 s (vorher 15–24 s), zweiter Durchlauf jeweils
   unter 1 s (aus dem Speicher).
3. **Optional, Ergebnis sofort statt am Montag:** Crawler und Bericht von Hand (Crawler ca. 13 min):
   ```bash
   docker exec soccer-import python -m seo_agent.lauf crawler
   ```
   ```bash
   docker exec soccer-import python -m seo_agent.lauf bericht
   ```
   Danach im Dashboard → „SEO-Agent“: „HTTP-Statuscodes“, „Interne Links“ und „Sitemap erreichbar“ **Bestanden**,
   „Sitemap-Inhalt“ voraussichtlich Bestanden; Technische SEO 100, Indexierung 80, Score etwa **90** (vorher 70).
   „Indexierungsstatus“ bleibt Fehler, bis Google die Spielseiten wieder besucht hat (Regel dafür in 0.41).
   Ohne diesen Schritt kommt das Ergebnis mit dem Bericht am Montag 21.12. 05:45.
