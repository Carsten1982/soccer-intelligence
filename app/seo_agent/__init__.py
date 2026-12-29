"""SEO-Agent („SEO & Website Quality Agent“, seit 0.40; docs/10_SEO_Agent.md).

Prüft Soccer Intelligence regelmässig auf technische und inhaltliche SEO-Probleme und hält die Ergebnisse fest.
Der Agent ändert nie etwas an der Website; Änderungen entscheidet Carsten.

Teile (Etappe 1 „Messung“ seit 0.40, Etappe 2 „Empfehlungen“ seit 0.41):
- einstellungen  Konfiguration (app/config/seo.toml), Pfade unter /import/seo, Seitenarten, Zeitplan-Regeln
- crawler        eigener Crawler: robots.txt, Sitemap (mit lastmod und hreflang), Seiten der laufenden Saison, Links,
                 JSON-LD, HTTPS
- google         Search Console (Suchleistung, Sitemaps), URL Inspection (mit Rich Results), PageSpeed Insights
- speicher       Verlauf in SQLite (/import/seo/seo.sqlite)
- pruefungen     die 22 Prüfungen (seit 0.43; 20 davon im Score), Qualitätsscore, Bericht für die Anzeige
                 (/import/seo/bericht.json)
- empfehlungen   Empfehlungen aus Regeln je Befund und Seitenart, Status, Verlauf (/import/seo/empfehlungen.json)
- ki             Formulierung der Empfehlungstexte mit OpenAI (nur bei geänderten Fakten, sonst Regeltexte)
- stand          Zeilen für Statusmail und Reiter „Datenimport/API“
- lauf           Aufträge ausführen (auch von Hand: python -m seo_agent.lauf …)
- zeitplan       vom Import-Dienst jede Minute aufgerufen: fällige Aufträge als eigener Prozess starten

Die Showcase-Seite (seit 0.42) liegt in website/seoagent.py, der interne Reiter in views/seo_agent.py.

Läuft im Container soccer-import (Dienstkonto, Zeitplan, Mail). Website und Dashboard lesen nur bericht.json und
empfehlungen.json.
"""
