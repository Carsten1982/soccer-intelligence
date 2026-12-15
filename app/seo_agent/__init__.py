"""SEO-Agent („SEO & Website Quality Agent“, seit 0.40; docs/10_SEO_Agent.md).

Prüft Soccer Intelligence regelmässig auf technische und inhaltliche SEO-Probleme und hält die Ergebnisse fest.
Der Agent ändert nie etwas an der Website; Änderungen entscheidet Carsten.

Teile (Etappe 1 „Messung“, 0.40):
- einstellungen  Konfiguration (app/config/seo.toml), Pfade unter /import/seo, Seitenarten, Zeitplan-Regeln
- crawler        eigener Crawler: robots.txt, Sitemap, Seiten der laufenden Saison, Links, HTTPS
- google         Search Console (Suchleistung, Sitemaps), URL Inspection, PageSpeed Insights
- speicher       Verlauf in SQLite (/import/seo/seo.sqlite)
- pruefungen     die 20 Prüfungen, Qualitätsscore, Bericht für die Anzeige (/import/seo/bericht.json)
- lauf           Aufträge ausführen (auch von Hand: python -m seo_agent.lauf …)
- zeitplan       vom Import-Dienst jede Minute aufgerufen: fällige Aufträge als eigener Prozess starten

Läuft im Container soccer-import (Dienstkonto, Zeitplan, Mail). Website und Dashboard lesen nur bericht.json.
"""
