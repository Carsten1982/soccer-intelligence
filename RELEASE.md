# Release: Version 0.40 – SEO-Agent Teil 1 (Messung)

**Stand:** 15.12.2026 · Version 0.40 · Release_25 des Design-Chats (SEO & Website Quality Agent) · Phase 2 freigegeben
von Carsten 15.12.2026 (Entscheide A1–A22, OpenAI, Sichtbarkeit nur Info; `docs/10_SEO_Agent.md`)

**Commit:** Version 0.40: SEO-Agent Teil 1 (Messung), Sitemap mit der ganzen Saison

## Was ändert sich?

- **SEO-Agent, Etappe 1 „Messung“** (`docs/10_SEO_Agent.md`). Öffentlich ändert sich nichts; die Showcase-Seite folgt
  mit 0.42, die Empfehlungen mit OpenAI mit 0.41.
  - Eigener **Crawler** (Sonntag 01:00): robots.txt, Sitemap, alle Seiten der laufenden Saison und die festen Seiten
    (ca. 3’300 Adressen, 2 je Sekunde, `/vorschau` und `/dashboard` nie).
  - **Google Search Console** (täglich 07:30), **URL-Prüfung** (Sonntag und Montag 05:00, je bis 1’600 Adressen),
    **PageSpeed Insights** (Sonntag 02:00, eine typische Seite je Seitentyp, DE/EN, mobil/Desktop),
    **Gesamtbericht** mit Wochenwert (Montag 05:45).
  - **20 Prüfungen** in fünf Bereichen, **Qualitätsscore** 0–100 aus 18 davon (Bestanden 100, Warnung 50, Fehler 0;
    Gut ≥ 80, Mit Handlungsbedarf 60–79, Kritisch < 60, Ziel 85). Klicktrend und Klickrate nur zur Information.
  - Läuft im Container `soccer-import` als eigener Prozess, immer nur ein Auftrag; Daten in `import/seo/`.
  - **Dashboard:** neuer Reiter **„SEO-Agent“** (ganz rechts, intern) mit Score, Kennzahlen, allen Prüfungen, den
    Prüfläufen und Einzelheiten je Bereich. Im Reiter „Datenimport/API“ (Block Server) eine Zeile „SEO-Agent: …“.
  - **Statusmail:** neuer Abschnitt „SEO-AGENT“. **Keine Alarm-Mails** (Entscheid A20).
  - Einspiel-Skript prüft ab dem nächsten Release die Zugänge (`seo_agent.lauf pruefen`, nur Hinweis).
- **Fehler F1 behoben (Sitemap, seit 0.35):** Seit 0.35 sind die Spielseiten der Saison 2026/27 auch mit Anstoss vor
  dem Livegang indexierbar, die Sitemap filterte aber weiter nach „Anstoss ab 26.11.2026“. Dadurch fehlten die
  indexierbaren Spielseiten von August bis November (mehrere Hundert je Sprache) in der Sitemap. Jetzt nutzen Seite und
  Sitemap dieselbe Regel. Gefunden beim Bau des Crawlers; Test F1.
- Kleiner Fehler im neuen Code vor dem Einspielen gefunden und behoben (Sperre mit Prozessnummer 0 galt als „läuft“); die Sicherheitsprüfung (CodeQL) fand zwei Stellen, beide behoben
  (Zertifikatsprüfung jetzt mindestens TLS 1.2).

## Vorher (empfohlen, geht auch danach) – Zugänge einrichten

Anleitung mit allen Klicks: `docs/01_Technisches_Setup.md`, **Abschnitt 6.10**, Schritte 1–4:
1. Dienstkonto `ga4-leser@…` in der Search Console als Nutzer **„Eingeschränkt“** eintragen.
2. Im Cloud-Projekt `soccer-intelligence-ga` die **Google Search Console API** und die **PageSpeed Insights API**
   aktivieren.
3. API-Schlüssel erstellen, eingeschränkt auf die PageSpeed Insights API.
4. Schlüssel mit dem Befehl aus 6.10 als `SI_PAGESPEED_KEY` in `.env` eintragen (erscheint nicht auf dem Bildschirm).

Ohne diese Schritte läuft der Crawler trotzdem; Search Console, URL-Prüfung und PageSpeed erscheinen dann als
„Fehlgeschlagen“ mit dem Hinweis auf 6.10, die zugehörigen Prüfungen als „Nicht geprüft“.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1022; auf dem Server wie gewohnt etwas weniger, weil Tests mit echten
  Daten dort mitlaufen und andere übersprungen werden). Dashboard-Fusszeile: „Version 0.40 – SEO-Agent Teil 1 (Messung)“.
- Die Zugangsprüfung des SEO-Agenten erscheint beim Einspielen von 0.40 **noch nicht** (das Skript läuft in der
  bisherigen Fassung). Nach dem Einspielen von Hand:
  ```bash
  docker exec soccer-import python -m seo_agent.lauf pruefen
  ```
  Erwartet vier Zeilen „… in Ordnung“ (Website, Search Console, URL-Prüfung, PageSpeed). Fehlt ein Zugang: Zeile
  „FEHLER …“ mit dem Schritt aus 6.10.
- **Der Agent startet innerhalb einer Minute von selbst** und holt die verpassten Termine nach: zuerst der Crawler
  (ca. 30–40 Minuten), dann PageSpeed, URL-Prüfung, Search Console und Gesamtbericht – zusammen rund eine Stunde. In
  dieser Zeit etwas mehr Last auf `soccer-website` (2 Seiten je Sekunde); keine Alarme erwartet.
- **Vor dem „j“ ein bis zwei Minuten warten** und im Dashboard „Datenimport/API“ Systemstatus und Alarme ansehen: keine
  neuen Alarme.

## Im Browser prüfen

1. **Dashboard → Reiter „SEO-Agent“** (ganz rechts, neben „Datenimport/API“):
   - Direkt nach dem Einspielen: „Noch keine Ergebnisse …“ (der Crawler läuft). Nach etwa 30–40 Minuten neu laden.
   - Danach: Score-Karte (Zahl, Einstufung, Ziel 85, „noch kein Wert der Vorwoche“), Teilwerte der vier Bereiche,
     Kennzahlen, Tabelle mit **20 Prüfungen** (Google-Suchleistung mit „nicht im Score“), Tabelle „Prüfläufe“ mit
     fünf Quellen, darunter fünf aufklappbare Bereiche.
   - Bei „Weiterleitungen“, „Verwaiste Seiten“, „Title-Tags“ usw. sind echte Befunde möglich – das ist der Zweck. Bitte
     einen Blick darauf werfen; wir besprechen sie vor 0.41.
   - Ohne Zugänge: Prüfläufe „Fehlgeschlagen“ mit Hinweis auf 01, Abschnitt 6.10 (erwartet).
2. **Reiter „Datenimport/API“**, Block Server: unten die Zeile „SEO-Agent: Qualitätsscore … · … Fehler · …“ (rot,
   solange ein Lauf fehlgeschlagen ist).
3. **Sitemap:** `https://soccer-intelligence.com/sitemaps/bundesliga-2026-27.xml` öffnen – jetzt stehen auch Spielseiten
   vom August 2026 darin (`/de/spiel/bundesliga/…` des 1. Spieltags). Die Statusmail zählt entsprechend mehr Seiten.
4. **Statusmail am Montag 21.12.:** neuer Abschnitt „SEO-AGENT“ mit Score und Zusammenfassung.
5. Optional, nach dem Einrichten der Zugänge: Search Console → Einstellungen → Nutzer und Berechtigungen zeigt das
   Dienstkonto als „Eingeschränkt“.
