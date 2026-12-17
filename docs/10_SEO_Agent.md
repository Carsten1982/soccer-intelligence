# Soccer Intelligence – SEO & Website Quality Agent

**Stand:** 15.12.2026 · **Seit Version:** 0.40 (Etappe 1 „Messung“) · **Grundlage:** Release_25 des Design-Chats
(Briefing „SEO & Website Quality Agent“, Entwurf der Showcase-Seite), Fragen und Entscheide mit Carsten 14./15.12.2026

Diese Datei ist die einzige Stelle für den SEO-Agenten: Entscheide, Quellen, Prüfungen und Grenzwerte, Score,
Zeitplan, Speicher und Anzeige. Zugänge einrichten und Befehle: `01_Technisches_Setup.md`, Abschnitt 6.10.
Grenzwerte, Mengen und Zeiten stehen in `app/config/seo.toml`, nicht im Code.

---

## 1. Zweck

Der Agent prüft jede Woche die öffentliche Website (`https://soccer-intelligence.com/`) auf Indexierung, technische
Fehler, OnPage-Qualität und Ladezeit, fasst alles in einem Qualitätsscore zusammen und zeigt die Ergebnisse intern im
Dashboard (ab 0.42 auch öffentlich im Showcase). Er **misst und meldet nur**; er ändert nie etwas an der Website.

## 2. Entscheide

### 2.1 Grundsatzfragen (Carsten 14.12.2026)

| Nr. | Frage | Entscheid |
|---|---|---|
| A1 | Öffentlich? | Ja, im Showcase mit **echten Daten**, nur lesend. Geschützte Adressen (`/vorschau`, `/dashboard`) und Server-Einzelheiten werden nicht gezeigt. |
| A2 | Technik der Showcase-Seite | Eigene Seite der Website (Jinja, wie das Besuchermonitoring), kein Streamlit. Filter und Detail über Links, ohne JavaScript. |
| A3 | Score | Aus den Prüfungen: Bestanden 100, Warnung 50, Fehler 0; Teilwert = Mittel je Bereich; Gesamt = Mittel der Teilwerte. |
| A4 | Sichtbarkeit (Search Console) im Score? | **Nein.** 18 Prüfungen in 4 Bereichen zählen; Klicktrend und Klickrate werden gezeigt, zählen nicht. |
| A5 | Empfehlungen | Regeln + KI-Formulierung. Siehe 2.2: **OpenAI** statt einer Gratis-KI. |
| A6 | Umfang | **Laufende Saison** und feste Seiten (ca. 3’200 Adressen, Deutsch und Englisch). |
| A7 | Sprachen der Showcase-Seite | Deutsch und Englisch. |
| A8 | Geräte / Suchmaschinen | Showcase-Seite **nur Desktop**; Bing später. |

### 2.2 Nachträge (Carsten 15.12.2026)

- **Sichtbarkeit nur Info:** Klicktrend und Klickrate erzeugen weder Warnung noch Fehler, keine Empfehlungen und keine
  Alarme (wenig Besuche, keine Steigerung erwartet). Die Grenzwerte bleiben in `seo.toml` (`[sichtbarkeit]`,
  `bewerten = false`); mit `bewerten = true` gelten sie ohne Codeänderung. Im Score zählen sie nie (A4).
- **KI-Dienst: OpenAI** (bestehendes Konto von Carsten mit Guthaben) statt Gemini/Mistral. Das ist eine **bewusste
  Abweichung** vom Briefing („keine kostenpflichtige KI-API“), Entscheid Carsten. Gründe: Die Gratis-Stufe von Gemini
  ist für Nutzer in EWR/Schweiz/UK nicht erlaubt; Kosten bei GPT-5.4 mini rund 1 $ im Monat (nano rund 0,25 $).
  Regeln: Die KI **formuliert nur** Texte; Status und Einstufung kommen immer aus den Regeln; fällt die KI aus, gelten
  die Regeltexte. Eigenes OpenAI-Projekt, Schlüssel nur in `.env`, automatisches Aufladen aus. Auf der Seite der
  Hinweis „Formuliert mit OpenAI“. Umsetzung mit 0.41.
- **Phase 2 freigegeben** (A9–A22 unten) und die Aufteilung in drei Releases (Abschnitt 3).

### 2.3 Vorschläge A9–A22 (freigegeben 15.12.2026)

| Nr. | Thema | Entscheid |
|---|---|---|
| A9 | Adresse | `/showcase/ki-automation/seo-agent` und `/en/showcase/ai-automation/seo-agent` |
| A10 | Karte 03 auf der KI-Seite | bleibt „In Entwicklung“ ohne Link bis 0.42 |
| A11 | Einstufung | Gut ≥ 80 · Mit Handlungsbedarf 60–79 · Kritisch < 60; Ziel 85 |
| A12 | Grenzwerte | nach der Prüftabelle (Abschnitt 5); Grundregel: Fehler = verhindert Erreichbarkeit oder Indexierung, Warnung = Qualitätsmangel |
| A13 | PageSpeed | je Seitenart eine typische Seite, Deutsch und Englisch, mobil und Desktop (ca. 36 Messungen je Woche); Lighthouse über die PageSpeed-Insights-API |
| A14 | INP | nur aus Felddaten echter Besucher; sonst „keine Felddaten“ und TBT als Ersatz aus dem Labor |
| A15 | Empfehlungen | je Befund und Seitentyp gebündelt; „Erledigt (behoben erkannt am …)“ setzt der Agent selbst |
| A16 | Status bearbeiten | interner Reiter „SEO-Agent“; schreibt nur Anfragen nach `import/anfragen/` (ab 0.41) |
| A17 | Öffentliche Seite | Status nur als Chips, ohne Bearbeitung |
| A18 | Listen | Probleme zuerst, 50 Zeilen je Seite |
| A19 | Aufbewahrung | Wochenwerte, Prüfungen und Statusänderungen unbefristet; Ergebnisse je Adresse 12 Wochen; Search Console 16 Monate |
| A20 | Alarme | **kein Alarm-Mail**; eine Zeile in der Statusmail und im Dashboard |
| A21 | Englische Texte | Claude entwirft, Carsten gibt frei |
| A22 | Dokumentation | diese Datei |

## 3. Etappen

| Version | Inhalt | Öffentlich |
|---|---|---|
| **0.40 Messung** | Quellen (Crawler, Search Console, URL-Prüfung, PageSpeed), 20 Prüfungen, Score, Speicher, Zeitplan, Zugriffsprüfung beim Einspielen, interner Reiter „SEO-Agent“, Zeile in Statusmail und Reiter „Datenimport/API“ | nichts |
| 0.41 Empfehlungen | Regeln je Befund, Formulierung mit OpenAI, Status bearbeiten im internen Reiter, Verlauf | nichts |
| 0.42 Showcase-Seite | Seite nach dem Entwurf (Deutsch und Englisch, nur Desktop), Karte 03 verlinkt | ja |

## 4. Quellen und Kontingente

| Quelle | Was | Zugang | Kontingent / Last |
|---|---|---|---|
| Eigener Crawler | robots.txt, Sitemap, alle Seiten im Umfang (Statuscodes, Weiterleitungen, Title, Description, H1, Bilder ohne Alt, Canonical, hreflang, robots, Links, Sprungmarken), externe Links, Zertifikat | keiner | 2 Seiten je Sekunde (Traefik erlaubt 30), höchstens 6’000 Seiten, 120 Minuten |
| Search Console – Suchanalyse | Klicks, Impressionen, CTR, Position je Tag, Seite, Suchbegriff | Dienstkonto `ga4-leser@…` (Bereich `webmasters.readonly`), in der Search Console als Nutzer „Eingeschränkt“ | täglich, 200 Tage zurück |
| Search Console – Sitemaps | Fehler und Warnungen der eingereichten Sitemaps | gleich | täglich |
| URL Inspection API | Indexierungsstatus je Adresse | gleich | 2’000 je Tag und Property; der Agent nutzt 1’600 je Lauf (Reserve für Prüfungen von Hand), 2 je Sekunde |
| PageSpeed Insights API | Lighthouse (Leistung, SEO, Barrierefreiheit, Best Practices), LCP, CLS, TBT; INP aus Felddaten | API-Schlüssel `SI_PAGESPEED_KEY` (nur `.env`, im Kopf `X-goog-api-key`, nie in der Adresse) | ca. 36 Messungen je Woche |

**Umfang (A6):** feste Seiten (Start, Spieltag, Methodik, Glossar, Kontakt, Impressum, Datenschutz, Cookie, je
Sprache), das Archiv der **laufenden Saison** je Liga (Saison aus dem Sitemap-Teil mit der neuesten Saison) und
Spielseiten, die von Start, Spieltag oder Archiv verlinkt sind. Andere interne Ziele (z. B. ältere Saisons) werden nur
auf den Statuscode geprüft, nicht bewertet. `/vorschau` und `/dashboard` betritt der Crawler nie. Der Crawler meldet
sich mit `SoccerIntelligence-SEO-Agent/1.0` und folgt Weiterleitungen selbst (Ketten, Schleifen).

**Property:** URL-Präfix `https://soccer-intelligence.com/`, bestätigt über DNS-TXT, Sitemap eingereicht (Carsten
26.11.2026). Eine Domain-Property hiesse `sc-domain:soccer-intelligence.com` (nur in `seo.toml` ändern).

## 5. Die 20 Prüfungen

Status: **Fehler** (0 Punkte) · **Warnung** (50) · **Bestanden** (100) · **Nicht geprüft** (Quelle fehlt noch, zählt
nicht) · **Info** (nur Sichtbarkeit, zählt nie). Grenzwerte aus `seo.toml`, `[grenzwerte]`.

| Bereich | Prüfung | Fehler | Warnung |
|---|---|---|---|
| Indexierung | Indexierungsstatus (URL-Prüfung) | eine Kernseite (Start, Spieltag, Methodik, Glossar) nicht indexiert oder ein eigener Blocker (noindex, robots.txt, 4xx/5xx, Soft 404) | weniger als 80 % der geprüften indexierbaren Seiten indexiert |
| | Sitemap erreichbar | eine Sitemap-Datei im Umfang nicht lesbar oder Fehler in der Search Console | Warnungen in der Search Console |
| | Sitemap-Inhalt | Adresse in der Sitemap mit 4xx/5xx | in der Sitemap, aber Weiterleitung, noindex oder fremder Canonical; indexierbare Seite fehlt in der Sitemap |
| | robots.txt | nicht erreichbar (5xx/keine Antwort) oder sperrt Adressen aus der Sitemap | fehlt (404) oder ohne Verweis auf die Sitemap |
| | Canonical-Tags | Canonical zeigt auf eine kaputte Seite oder mehr als 5 % der Seiten weichen ab | Canonical fehlt, mehrfach, zeigt woanders hin; Google wählt eine andere kanonische Seite |
| Technische SEO | HTTP-Statuscodes | eine verlinkte Seite mit 4xx/5xx oder ohne Antwort | – |
| | Interne und externe Links | ein interner Link auf 4xx/5xx | externer Link kaputt; Sprungmarke `#…` fehlt auf der Zielseite |
| | Weiterleitungen | Kette (2 und mehr Sprünge) oder Schleife | einfache Weiterleitung, die intern verlinkt ist |
| | Verwaiste Seiten | – | Seite der Sitemap ohne internen Link |
| OnPage SEO | Title-Tags | Title fehlt | Länge ausserhalb 30–60 Zeichen |
| | Meta-Descriptions | Description fehlt | Länge ausserhalb 120–160 Zeichen |
| | Doppelte Titles und Descriptions | – | gleicher Title oder gleiche Description auf mehreren Seiten (je Sprache) |
| | H1-Überschriften | – | keine oder mehrere H1 |
| | Alt-Texte | – | `<img>` ohne `alt`-Attribut (`alt=""` gilt als Schmuckbild, eingebettete SVG-Grafiken zählen nicht) |
| Performance | HTTPS und Zertifikat | Zertifikat ungültig/abgelaufen, `http://` leitet nicht dauerhaft (301/308) auf `https://`, gemischte Inhalte | Zertifikat weniger als 14 Tage gültig |
| | Mobile Darstellung | Seite ohne `viewport` | Lighthouse-Befunde für Mobil (viewport, Schriftgrösse, Tippflächen) |
| | PageSpeed mobil | Ø Leistung unter 50 | Ø Leistung 50–89 |
| | Core Web Vitals (mobil) | ein Wert schlecht: LCP > 4,0 s, CLS > 0,25, TBT > 600 ms, INP > 500 ms | ein Wert mittel: LCP > 2,5 s, CLS > 0,1, TBT > 200 ms, INP > 200 ms |
| Google-Suchleistung (Info) | Klicktrend (28 Tage gegen Vorzeitraum) | nur mit `bewerten = true`: unter −30 % | nur mit `bewerten = true`: unter −10 %; unter 50 Klicks „zu wenig Daten“ |
| | Klickrate (CTR) | – | nur mit `bewerten = true`: Seite mit ≥ 100 Impressionen, Position ≤ 10 und CTR unter 1 % |

Nur indexierbare Seiten (Status 200, ohne noindex) zählen für OnPage und Canonical. Seiten mit `noindex` in der
Sitemap sind ein Befund; `noindex` selbst gilt als „beabsichtigt ausgeschlossen“ (z. B. Kontakt). INP gibt es nur aus
Felddaten der einzelnen Seite, nicht aus dem Mittel der ganzen Domain (A14).

## 6. Qualitätsscore

- Je Prüfung Bestanden 100, Warnung 50, Fehler 0. „Nicht geprüft“ und „Info“ zählen nicht.
- Teilwert = Mittel der Prüfungen eines Bereichs (Indexierung, Technische SEO, OnPage SEO, Performance). Ein Bereich
  ohne bewertete Prüfung bleibt leer und zählt nicht.
- Gesamt = Mittel der **ungerundeten** Teilwerte. Gerechnet wird mit Brüchen, gerundet erst am Schluss kaufmännisch
  auf eine ganze Zahl (Dezimalarithmetik).
- Einstufung (A11): Gut ≥ 80, Mit Handlungsbedarf 60–79, Kritisch < 60. Ziel 85.
- Veränderung zur Vorwoche aus den Wochenwerten (Lauf „SEO-Gesamtbericht“, Montag).

**Rechenbeispiel (Testfall P2, Attrappe der Website):** Indexierung (100 + 50 + 100 + 100) / 4 = 87,5 → 88; Technik
(0 + 0 + 0 + 50) / 4 = 12,5 → 13; OnPage (50 + 0 + 50 + 50 + 50) / 5 = 40; Performance (100 + 100) / 2 = 100.
Gesamt = (87,5 + 12,5 + 40 + 100) / 4 = **60** → „Mit Handlungsbedarf“, noch 25 bis zum Ziel.

## 7. Zeitplan (Schweizer Zeit)

| Auftrag | Wann | Dauer (erster Lauf 17.12.2026, Saisonmitte) |
|---|---|---|
| Google Search Console (Suchanalyse, Sitemaps) | täglich 07:30 | < 1 min |
| Website-Crawler | Sonntag 01:00 | 13 min für 1’396 Seiten (2 je Sekunde); am Saisonende ca. 3’200 Seiten, ca. 30 min |
| PageSpeed Insights | Sonntag 02:00 | 5 min (36 Messungen) |
| Indexierungsprüfung (URL-Prüfung) | Sonntag und Montag 05:00, je bis 1’600 Adressen | 2 h 17 min für 1’146 Adressen (2 gescheitert): Google antwortet langsam, ca. 7 s je Adresse – Verbesserung für 0.41 offen |
| SEO-Gesamtbericht (Wochenwert, Aufräumen) | Montag 05:45 | < 1 min |

Keine Überschneidung mit dem Kontrolllauf (täglich 04:00), dem bedingten Neustart (Dienstag 02:30) und der Statusmail
(Montag 06:00). **Reihenfolge der URL-Prüfung:** zuerst nie geprüfte Adressen (Kernseiten voran), dann Kernseiten, die
älter als 6 Tage sind, dann die älteste Prüfung zuerst. So ist jede Adresse etwa einmal pro Woche geprüft.

**Ablauf:** Der Import-Dienst (`soccer-import`) fragt jede Minute, ob ein Auftrag fällig ist, und startet ihn als
eigenen Prozess (`python -m seo_agent.lauf <auftrag> --geplant`); er wartet nie darauf. Es läuft immer nur ein Auftrag
(Sperre `import/seo/laeuft.json`, verwaist nach 4 Stunden oder wenn der Prozess nicht mehr lebt). Fällig ist ein
Auftrag, wenn sein letzter Termin noch nicht erfolgreich erledigt ist – auch ein Lauf von Hand nach dem Termin zählt.
Darum holt der Agent einen verpassten Termin einmal nach, und **direkt nach dem ersten Einspielen laufen alle Aufträge
einmal nacheinander** (rund eine Stunde). Nach einem Fehlschlag frühestens 60 Minuten später erneut, höchstens dreimal
je Termin. `SI_SEO_AGENT=0` in `.env` schaltet den Zeitplan ab (Notaus; die Tests setzen es immer).

## 8. Speicher und Aufbewahrung

Alles in `import/seo/` (nur der Container `soccer-import` schreibt):

| Datei | Inhalt |
|---|---|
| `seo.sqlite` | Läufe, Crawls (komprimiert), Indexierungsprüfungen, PageSpeed-Messungen, Search Console je Tag/Seite/Suchbegriff, Sitemaps, Wochenwerte |
| `bericht.json` | der fertige Bericht nach jedem Lauf – **das Einzige, was Dashboard und Website lesen** |
| `zustand.json` | letzter Lauf je Auftrag (Beginn, Ende, in Ordnung, Meldung) |
| `zeitplan.json` | Versuche je Termin (schreibt der Import-Dienst) |
| `laeuft.json` | Sperre, solange ein Auftrag läuft |

Aufbewahrung (A19, `[aufbewahrung]`): Wochenwerte unbefristet; Crawls, PageSpeed-Messungen und Indexierungsprüfungen
12 Wochen (der letzte Crawl bleibt immer); Search Console 16 Monate. Aufgeräumt wird mit dem Gesamtbericht am Montag.

## 9. Anzeige (0.40)

- **Dashboard, Reiter „SEO-Agent“** (intern, ganz rechts, `app/views/seo_agent.py`): Stand des Berichts, Score mit
  Einstufung, Ziel, Vorwoche und Teilwerten, Kennzahlen (geprüfte Adressen, indexiert, nicht indexiert, technische
  Probleme, Seiten mit Meta-Problemen, PageSpeed mobil/Desktop), Tabelle der 20 Prüfungen mit Beispieladressen,
  Prüfläufe (Quelle, Häufigkeit, letzter Lauf, Status, Ergebnis, nächster Lauf), aufklappbar je Bereich: Indexierung
  (Gründe, Seiten ohne Indexierung), Technische SEO (Probleme nach Schwere), OnPage (Befund je Seitentyp mit
  Beispielen), Performance (Messungen mit Ampeln), Google-Suchleistung (7/28/90 Tage, Seiten, Suchbegriffe). Höchstens
  100 Zeilen je Liste; die Zahlen darüber sind immer vollständig.
- **Reiter „Datenimport/API“**, Block Server: eine Zeile „SEO-Agent: Qualitätsscore … · Fehler · Warnungen“, rot bei
  einem fehlgeschlagenen Lauf.
- **Statusmail** (Montag 06:00, Abschnitt „SEO-AGENT“): Score mit Veränderung zur Vorwoche, Zusammenfassung der
  Prüfungen, fehlgeschlagene Läufe mit Meldung. **Kein Alarm-Mail** (A20).

## 10. Sicherheit und Datenschutz

- Schlüssel nur auf dem Server: Dienstkonto in `geheim/ga4-dienstkonto.json` (dasselbe wie das Besuchermonitoring,
  zusätzlicher Bereich `webmasters.readonly`, nur lesend), PageSpeed-Schlüssel in `.env` (`SI_PAGESPEED_KEY`),
  ab 0.41 OpenAI-Schlüssel in `.env`. Nie in Code, Konfiguration, Bericht, Protokoll oder Git (Test S2).
- Fehlermeldungen nennen nie die angefragte Adresse einer API (sie könnte einen Schlüssel enthalten).
- Der Bericht enthält nur öffentliche Adressen der Website; geschützte Bereiche werden nie gelesen (A1).

## 11. Testfälle (`tests/test_release_040.py`, Attrappe `tests/seo_attrappe.py`)

Die Attrappe ist eine kleine Website mit absichtlichen Fehlern: Link auf `/de/kaputt/` (404), Kette
`/de/weiter/` → `/de/weiter2/` → `/de/methodik/`, verwaiste Seite in der Sitemap, `noindex`-Seite in der Sitemap,
indexierbare Seite ausserhalb der Sitemap, leere Description, zwei H1 und ein Bild ohne Alt, fehlende Sprungmarke,
externer Link mit 404, Sitemap-Teil einer alten Saison, Titel in einer SVG-Grafik.

| Test | Prüft |
|---|---|
| S1–S5 | Konfiguration, keine Geheimnisse (Schlüssel nur im Kopf), Compose und Einspiel-Skript, Seitenarten, Zertifikatsprüfung mindestens TLS 1.2 |
| C1–C2 | Crawler: Umfang (alte Saison nicht, `/vorschau` nie, `mailto:` nicht), Ketten, Sprungmarken, externe Links, Abbruch bei der Höchstzahl |
| P1–P5 | alle 20 Prüfungen auf der Attrappe, Score 60 mit Teilwerten 88/13/40/100 (kaufmännisch), Score-Regeln und Einstufung, Sichtbarkeit nur Info, Indexierungsstatus |
| Q1–Q8 | PageSpeed (Schlüssel im Kopf, INP nur aus Felddaten, Fehlermeldungen, Lauf mit Beispielseiten), Search Console (gewichtete Position, fehlender Zugang), URL-Prüfung (Deutsch, Kontingent, Reihenfolge), Zugangsprüfung |
| Z1–Z6 | Zeitplan (Regeln, Nachholen, Pause, drei Versuche, Lauf von Hand, Notaus), Start als eigener Prozess, Sperre (auch verwaist), Wochenwert und Vorwoche |
| M1–M2 | Statusmail und Zeile im Reiter Datenimport/API, interner Reiter |

## 12. Abweichungen vom Entwurf des Design-Chats (Rückmeldung offen)

Für die Showcase-Seite (0.42) vorgesehen, dem Design-Chat noch zu melden:
- Status als **Chips** statt Schaltflächen (öffentlich nur lesend, A17).
- Zusätzliche Zustände „Nicht geprüft“, „Zu wenig Daten“ und „Info“.
- Balken „Google-Suchleistung“ mit dem Vermerk „nicht im Score“ (A4).
- Listen mit Seitenwechsel (50 Zeilen, A18).
- PageSpeed nur für eine typische Seite je Seitentyp (A13), nicht für alle Adressen.

## 13. Befunde des ersten Laufs (17.12.2026, Woche 2026-W51, Score 70)

Teilwerte: Indexierung 50, Technische SEO 50, OnPage SEO 80, Performance 100. Ursachen mit Carsten besprochen am
17.12.2026; Abfragen auf dem Server (nur lesend) bestätigten sie.

| Befund | Ursache | Massnahme |
|---|---|---|
| 2× 404 (HTTP-Statuscodes, Interne Links): LaLiga Spieltag 22 DE/EN | Spieltag 23 hat ein vorgezogenes Spiel und darum schon eine Archivseite, Spieltag 22 hat noch nicht begonnen; der Pfeil zurück führte trotzdem ins Archiv | **0.40.1:** Pfeil zurück wie der nach vorn auf die Spieltag-Seite (`08`, Abschnitt 10) |
| Sitemap `serie-a-2026-27.xml` „nicht lesbar: Zeitüberschreitung“, dadurch 292 Seiten „fehlen in der Sitemap“ (Folgefehler) | Teile je Liga brauchten auf dem Server 15–24 s (Messung Carsten); der Agent wartet 20 s. Das Fenster der Spieltag-Seite wurde für jedes Spiel neu gerechnet | **0.40.1:** Fenster einmal je Liga und Tag, Sitemap im Speicher (`08`, Abschnitt 4.2) |
| Indexierungsstatus: 647 Spielseiten „Durch noindex ausgeschlossen“ (Fehler „eigener Blocker“) | Google-Stand veraltet: 630 zuletzt im November besucht (vor 0.35 waren Spiele vor dem Livegang noindex), 17 im Dezember, als das Spiel noch nicht im Tab stand. Heute sind alle indexierbar | Bereinigt sich mit dem nächsten Besuch von Google. **Vorschlag 0.41:** Google-Besuch älter als der eigene Crawl → Warnung „wartet auf erneuten Besuch“ statt Fehler |
| Title-Länge (1’136 Seiten): Spiel, Archiv, Spieltag zu lang (bis 85 Zeichen), Kontakt 29 Zeichen | Textvorlagen (Beschluss 19.11.2026) | Textentscheid Carsten, mit den Empfehlungen in 0.41 |
| Description-Länge (137 Seiten): Archiv, Spieltag, Kontakt, Impressum unter 120; Methodik 168/162 | Textvorlagen | wie oben |

Erwartung nach 0.40.1: Technische SEO 100, Indexierung 80 → Score etwa 90 (mit der Regel aus 0.41 etwa 93).
