# Soccer Intelligence – SEO & Website Quality Agent

**Stand:** 29.12.2026 · **Seit Version:** 0.40 (Etappe 1 „Messung“), 0.41 (Etappe 2 „Empfehlungen“), 0.42 (Showcase-Seite), 0.43 (hreflang, strukturierte Daten, lastmod), 0.44 (Code vereinfacht, kaufmännische Rundung der Anzeigen) · **Grundlage:** Release_25 des Design-Chats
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
  Hinweis „Formuliert mit OpenAI“. Umgesetzt mit 0.41 (Abschnitt 9.1).
- **Phase 2 freigegeben** (A9–A22 unten) und die Aufteilung in drei Releases (Abschnitt 3).

### 2.3 Vorschläge A9–A22 (freigegeben 15.12.2026)

| Nr. | Thema | Entscheid |
|---|---|---|
| A9 | Adresse | `/showcase/ki-automation/seo-agent` und `/en/showcase/ai-automation/seo-agent` |
| A10 | Karte 03 auf der KI-Seite | bleibt „In Entwicklung“ ohne Link bis 0.42; **seit 0.42 verlinkt, Chip „Im Betrieb“** (Entscheid Carsten 17.12.2026) |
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
| **0.41 Empfehlungen** | Regeln je Befund und Seitentyp, Formulierung mit OpenAI, Status bearbeiten im internen Reiter, Verlauf; Regel für veraltete Angaben von Google (B5), schnellere URL-Prüfung (B6), Kleinigkeiten im Reiter (B7); freigegeben von Carsten 17.12.2026 | nichts |
| **0.42 Showcase-Seite** | Seite nach dem Entwurf (Deutsch und Englisch, nur Desktop), Karte 03 verlinkt mit Chip „Im Betrieb“, Suchbegriffe öffentlich (Entscheide Carsten 17.12.2026); freigegeben von Carsten 17.12.2026 | ja |
| **0.43 Prüfungen 21–22, lastmod** | Prüfungen „hreflang“ und „Strukturierte Daten“ (mit Rich-Results-Ergebnis der URL-Prüfung), `lastmod` in „Sitemap-Inhalt“, „von Google zuletzt gelesen“; `lastmod` der Website (`08`, Abschnitt 10); freigegeben von Carsten 18.12.2026 (Abschnitt 14) | Prüfungen auf der Showcase-Seite |
| **0.44 Code-Prüfung** | Paket 1 der Code-Prüfung (Plan in `01`, Abschnitt 0): Code des Agenten, der Showcase-Seite und des Reiters mit dem code-simplifier vereinfacht, Verhalten unverändert (Vergleich vorher/nachher); alle Zahlen der Anzeigen kaufmännisch gerundet (`pruefungen.dezimal`), Klickrate genauer, Veränderung exakt; Spielseite der Website mit `WebPage` (Befund der Prüfung 22); freigegeben von Carsten 29.12.2026 | Rundung auf der Showcase-Seite |

## 4. Quellen und Kontingente

| Quelle | Was | Zugang | Kontingent / Last |
|---|---|---|---|
| Eigener Crawler | robots.txt, Sitemap (seit 0.43 mit `lastmod` und Sprachverweisen je Eintrag), alle Seiten im Umfang (Statuscodes, Weiterleitungen, Title, Description, H1, Bilder ohne Alt, Canonical, hreflang, robots, Links, Sprungmarken, seit 0.43 JSON-LD), externe Links, Zertifikat | keiner | 2 Seiten je Sekunde (Traefik erlaubt 30), höchstens 6’000 Seiten, 120 Minuten |
| Search Console – Suchanalyse | Klicks, Impressionen, CTR, Position je Tag, Seite, Suchbegriff | Dienstkonto `ga4-leser@…` (Bereich `webmasters.readonly`), in der Search Console als Nutzer „Eingeschränkt“ | täglich, 200 Tage zurück |
| Search Console – Sitemaps | Fehler und Warnungen der eingereichten Sitemaps | gleich | täglich |
| URL Inspection API | Indexierungsstatus je Adresse; seit 0.43 aus derselben Antwort das Ergebnis der Rich-Results-Prüfung | gleich | 2’000 je Tag und Property; der Agent nutzt 1’600 je Lauf (Reserve für Prüfungen von Hand), 2 je Sekunde |
| PageSpeed Insights API | Lighthouse (Leistung, SEO, Barrierefreiheit, Best Practices), LCP, CLS, TBT; INP aus Felddaten | API-Schlüssel `SI_PAGESPEED_KEY` (nur `.env`, im Kopf `X-goog-api-key`, nie in der Adresse) | ca. 36 Messungen je Woche |

**Umfang (A6):** feste Seiten (Start, Spieltag, Methodik, Glossar, Kontakt, Impressum, Datenschutz, Cookie, je
Sprache), das Archiv der **laufenden Saison** je Liga (Saison aus dem Sitemap-Teil mit der neuesten Saison) und
Spielseiten, die von Start, Spieltag oder Archiv verlinkt sind. Andere interne Ziele (z. B. ältere Saisons) werden nur
auf den Statuscode geprüft, nicht bewertet. `/vorschau` und `/dashboard` betritt der Crawler nie. Der Crawler meldet
sich mit `SoccerIntelligence-SEO-Agent/1.0` und folgt Weiterleitungen selbst (Ketten, Schleifen).

**Property:** URL-Präfix `https://soccer-intelligence.com/`, bestätigt über DNS-TXT, Sitemap eingereicht (Carsten
26.11.2026). Eine Domain-Property hiesse `sc-domain:soccer-intelligence.com` (nur in `seo.toml` ändern).

## 5. Die 22 Prüfungen (seit 0.43; bis 0.42: 20)

Status: **Fehler** (0 Punkte) · **Warnung** (50) · **Bestanden** (100) · **Nicht geprüft** (Quelle fehlt noch, zählt
nicht) · **Info** (nur Sichtbarkeit, zählt nie). Grenzwerte aus `seo.toml`, `[grenzwerte]`.

| Bereich | Prüfung | Fehler | Warnung |
|---|---|---|---|
| Indexierung | Indexierungsstatus (URL-Prüfung) | eine Kernseite (Start, Spieltag, Methodik, Glossar) nicht indexiert oder ein eigener Blocker (noindex, robots.txt, 4xx/5xx, Soft 404) | weniger als 80 % der geprüften indexierbaren Seiten indexiert; seit 0.41 auch: Google meldet eine Sperre, war aber zuletzt **vor** dem letzten eigenen Crawler-Lauf da, der die Seite indexierbar fand („wartet auf erneuten Besuch von Google“, Regel B5) |
| | Sitemap erreichbar | eine Sitemap-Datei im Umfang nicht lesbar oder Fehler in der Search Console | Warnungen in der Search Console |
| | Sitemap-Inhalt | Adresse in der Sitemap mit 4xx/5xx | in der Sitemap, aber Weiterleitung, noindex oder fremder Canonical; indexierbare Seite fehlt in der Sitemap; seit 0.43: `lastmod` in der Zukunft, nicht lesbar oder fehlend bei einer Adresse, die schon im vorigen Crawler-Lauf in der Sitemap stand |
| | robots.txt | nicht erreichbar (5xx/keine Antwort) oder sperrt Adressen aus der Sitemap | fehlt (404) oder ohne Verweis auf die Sitemap |
| | Canonical-Tags | Canonical zeigt auf eine kaputte Seite oder mehr als 5 % der Seiten weichen ab | Canonical fehlt, mehrfach, zeigt woanders hin; Google wählt eine andere kanonische Seite |
| | hreflang (seit 0.43) | Ziel mit 4xx/5xx oder ohne Antwort; Rückverweis fehlt | `de`, `en` oder `x-default` fehlt (`seo.toml`, `[hreflang]`); ungültiger Sprachcode; kein Verweis auf sich selbst; Ziel leitet weiter, ist noindex oder hat fremden Canonical; Kopf und Sitemap nennen verschiedene Ziele |
| Technische SEO | HTTP-Statuscodes | eine verlinkte Seite mit 4xx/5xx oder ohne Antwort | – |
| | Interne und externe Links | ein interner Link auf 4xx/5xx | externer Link kaputt; Sprungmarke `#…` fehlt auf der Zielseite |
| | Weiterleitungen | Kette (2 und mehr Sprünge) oder Schleife | einfache Weiterleitung, die intern verlinkt ist |
| | Verwaiste Seiten | – | Seite der Sitemap ohne internen Link |
| OnPage SEO | Title-Tags | Title fehlt | Länge ausserhalb 30–60 Zeichen |
| | Meta-Descriptions | Description fehlt | Länge ausserhalb 120–160 Zeichen |
| | Doppelte Titles und Descriptions | – | gleicher Title oder gleiche Description auf mehreren Seiten (je Sprache) |
| | H1-Überschriften | – | keine oder mehrere H1 |
| | Alt-Texte | – | `<img>` ohne `alt`-Attribut (`alt=""` gilt als Schmuckbild, eingebettete SVG-Grafiken zählen nicht) |
| | Strukturierte Daten (seit 0.43) | JSON-LD nicht lesbar; Google meldet einen Fehler (Rich Results) | erwarteter Typ fehlt (`seo.toml`, `[strukturierte_daten]`); Pflichtfeld fehlt; `url`/`item` nicht auf der eigenen Domain; letzter Navigationspunkt ≠ Seite; Google meldet eine Warnung |
| Performance | HTTPS und Zertifikat | Zertifikat ungültig/abgelaufen, `http://` leitet nicht dauerhaft (301/308) auf `https://`, gemischte Inhalte | Zertifikat weniger als 14 Tage gültig |
| | Mobile Darstellung | Seite ohne `viewport` | Lighthouse-Befunde für Mobil (viewport, Schriftgrösse, Tippflächen) |
| | PageSpeed mobil | Ø Leistung unter 50 | Ø Leistung 50–89 |
| | Core Web Vitals (mobil) | ein Wert schlecht: LCP > 4,0 s, CLS > 0,25, TBT > 600 ms, INP > 500 ms | ein Wert mittel: LCP > 2,5 s, CLS > 0,1, TBT > 200 ms, INP > 200 ms |
| Google-Suchleistung (Info) | Klicktrend (28 Tage gegen Vorzeitraum) | nur mit `bewerten = true`: unter −30 % | nur mit `bewerten = true`: unter −10 %; unter 50 Klicks „zu wenig Daten“ |
| | Klickrate (CTR) | – | nur mit `bewerten = true`: Seite mit ≥ 100 Impressionen, Position ≤ 10 und CTR unter 1 % |

**Regel B5 (seit 0.41, Befund 13 des ersten Laufs):** Meldet Google „noindex“, X-Robots-Tag oder robots.txt, liegt
Googles letzter Besuch (`lastCrawlTime`, in Schweizer Zeit umgerechnet) aber vor dem letzten eigenen Crawler-Lauf und
fand dieser die Seite indexierbar, ist der Stand bei Google veraltet: Warnung statt Fehler, Status „Wartet auf Google“
in der Liste. Ohne Besuchsdatum, bei gescheitertem Abruf oder bei einem Besuch nach dem Crawler bleibt es ein eigener
Blocker (Fehler). Eine Kernseite ohne Indexierung bleibt immer ein Fehler.

Nur indexierbare Seiten (Status 200, ohne noindex) zählen für OnPage und Canonical. Seiten mit `noindex` in der
Sitemap sind ein Befund; `noindex` selbst gilt als „beabsichtigt ausgeschlossen“ (z. B. Kontakt). INP gibt es nur aus
Felddaten der einzelnen Seite, nicht aus dem Mittel der ganzen Domain (A14).

## 6. Qualitätsscore

- Je Prüfung Bestanden 100, Warnung 50, Fehler 0. „Nicht geprüft“ und „Info“ zählen nicht.
- Teilwert = Mittel der Prüfungen eines Bereichs (Indexierung, Technische SEO, OnPage SEO, Performance). Ein Bereich
  ohne bewertete Prüfung bleibt leer und zählt nicht.
- Gesamt = Mittel der **ungerundeten** Teilwerte. Gerechnet wird mit Brüchen, gerundet erst am Schluss kaufmännisch
  auf eine ganze Zahl (Dezimalarithmetik).
- **Anzeigen (seit 0.44):** Alle Zahlen in Bericht, Reiter und Showcase-Seite werden kaufmännisch gerundet
  (`pruefungen.dezimal`: Brüche exakt, Kommazahlen so, wie sie im JSON stehen; 2,5 → 3, 0,125 → 0,13). Klickrate =
  Klicks × 100 ÷ Impressionen (eine Rundung weniger), Veränderung zum Vorzeitraum mit Brüchen.
- Einstufung (A11): Gut ≥ 80, Mit Handlungsbedarf 60–79, Kritisch < 60. Ziel 85.
- Veränderung zur Vorwoche aus den Wochenwerten (Lauf „SEO-Gesamtbericht“, Montag).

**Rechenbeispiel (Testfall P2, Attrappe der Website, seit 0.43):** Indexierung (100 + 50 + 100 + 100 + 100) / 5 = 90;
Technik (0 + 0 + 0 + 50) / 4 = 12,5 → 13; OnPage (50 + 0 + 50 + 50 + 50 + 100) / 6 = 50; Performance (100 + 100) / 2
= 100. Gesamt = (90 + 12,5 + 50 + 100) / 4 = 63,125 → **63** → „Mit Handlungsbedarf“, noch 22 bis zum Ziel (bis 0.42
mit 20 Prüfungen: 88/13/40/100, Gesamt 60).

**Sprung zur Vorwoche (Entscheid Carsten 18.12.2026):** Mit 0.43 kommen zwei Prüfungen dazu; die Veränderung zur
Vorwoche wird nicht neu gerechnet (die Rich-Results-Daten fehlen für alte Läufe), sondern ist in diesem Abschnitt und im
CHANGELOG vermerkt: Wochen bis 2026-W51 mit 20, ab der ersten Woche nach dem Einspielen mit 22 Prüfungen.

## 7. Zeitplan (Schweizer Zeit)

| Auftrag | Wann | Dauer (erster Lauf 17.12.2026, Saisonmitte) |
|---|---|---|
| Google Search Console (Suchanalyse, Sitemaps) | täglich 07:30 | < 1 min |
| Website-Crawler | Sonntag 01:00 | 13 min für 1’396 Seiten (2 je Sekunde); am Saisonende ca. 3’200 Seiten, ca. 30 min |
| PageSpeed Insights | Sonntag 02:00 | 5 min (36 Messungen) |
| Indexierungsprüfung (URL-Prüfung) | Sonntag und Montag 05:00, je bis 1’600 Adressen | 2 h 17 min für 1’146 Adressen (2 gescheitert): Google antwortet langsam, ca. 7 s je Adresse. **Seit 0.41** 5 Anfragen gleichzeitig (höchstens 5 Starts je Sekunde): erwartet ca. 30 min, gemessen 27.12.2026: 1’242 Adressen in 27 min 42 s (ca. 1,3 s je Adresse); der Montag prüft nur, was am Sonntag nicht drankam |
| SEO-Gesamtbericht (Wochenwert, Aufräumen) | Montag 05:45 | < 1 min |

Keine Überschneidung mit dem Kontrolllauf (täglich 04:00), dem bedingten Neustart (Dienstag 02:30) und der Statusmail
(Montag 06:00). **Reihenfolge der URL-Prüfung:** zuerst nie geprüfte Adressen (Kernseiten voran), dann Kernseiten, die
älter als 6 Tage sind, dann die älteste Prüfung zuerst. Seit 0.41 fallen Adressen weg, die vor weniger als 6 Tagen
geprüft wurden (`erneut_nach_tagen`; vorher prüfte der Montag dieselben Adressen ein zweites Mal). So ist jede Adresse
etwa einmal pro Woche geprüft. Gleichzeitig laufen `parallel` = 5 Anfragen mit je eigener Sitzung; gespeichert wird nur
im Hauptfaden. Die erste Anfrage läuft allein (scheitert sie, fehlt der Zugang); bei erschöpftem Kontingent beginnt
keine neue Anfrage mehr.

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
| `seo.sqlite` | Läufe, Crawls (komprimiert), Indexierungsprüfungen, PageSpeed-Messungen, Search Console je Tag/Seite/Suchbegriff, Sitemaps, Wochenwerte; seit 0.41 Empfehlungen, Statusänderungen, Texte von OpenAI (je Fakten-Kennung) |
| `bericht.json` | der fertige Bericht nach jedem Lauf (seit 0.41 mit den gebündelten Befunden und allen Wochenwerten) – Dashboard und Website lesen nur diese Datei und `empfehlungen.json` |
| `empfehlungen.json` | seit 0.41: alle Empfehlungen mit Status und Text, Stand von OpenAI, letzte 300 Statusänderungen; schreiben der Agent nach jedem Lauf und der Import-Dienst nach einer Statusänderung (unter einer Schreibsperre der Datenbank, nie gleichzeitig) |
| `zustand.json` | letzter Lauf je Auftrag (Beginn, Ende, in Ordnung, Meldung) |
| `zeitplan.json` | Versuche je Termin (schreibt der Import-Dienst) |
| `laeuft.json` | Sperre, solange ein Auftrag läuft |

Aufbewahrung (A19, `[aufbewahrung]`): Wochenwerte, Empfehlungen und Statusänderungen unbefristet; Crawls, PageSpeed-Messungen und Indexierungsprüfungen
12 Wochen (der letzte Crawl bleibt immer); Search Console 16 Monate. Aufgeräumt wird mit dem Gesamtbericht am Montag.

## 9. Empfehlungen (0.41) und Anzeige

### 9.1 Empfehlungen

Code: `app/seo_agent/empfehlungen.py` (Regeln, Status), `app/seo_agent/ki.py` (OpenAI). Nach **jedem** Auftrag:

1. **Ableiten:** Die Befunde der Prüfungen werden **je Regel und Seitentyp gebündelt** (A15), z. B. „Titles zu lang“
   für alle Spielseiten = eine Empfehlung mit Anzahl und bis zu 5 Beispielen. 42 Regeln (seit 0.43; bis 0.42: 34): Indexierung (eigener Blocker,
   Abruf gescheitert, Kernseite, wartet auf Google, von Google nicht indexiert – letzteres nur, wenn der Anteil unter
   80 % liegt), Sitemap (Fehler, Meldung der Search Console, fehlende Seiten, unpassende Einträge), robots.txt,
   Canonical (eigene Angabe, Google wählt anders), seit 0.43 `lastmod`, hreflang (Ziel, Rückverweis, unvollständig) und
   strukturierte Daten (nicht lesbar, Typ fehlt, Angaben, Meldung von Google), Technik (HTTP-Fehler, defekte interne/externe Links, Sprungmarken,
   Weiterleitungsketten, verlinkte Weiterleitungen, verwaiste Seiten), OnPage (je Kategorie), Performance (HTTPS,
   gemischte Inhalte, viewport, mobile Befunde, PageSpeed, Core Web Vitals). Ein verlinktes kaputtes Ziel gibt nur die
   Empfehlung „Interne Links“, nicht zusätzlich „HTTP-Fehler“. Sichtbarkeit (Search Console) gibt keine Empfehlungen.
2. **Dringlichkeit aus den Regeln:** hoch = Fehler (verhindert Erreichbarkeit oder Indexierung), mittel = Warnung,
   niedrig = Warnung mit geringer Wirkung (externe Links, Sprungmarken, verwaiste Seiten, verlinkte Weiterleitungen,
   robots.txt ohne Sitemap-Zeile, wartet auf Google).
3. **Text aus den Regeln** (Befund und „Was tun“, Deutsch und Englisch; englische Texte von Claude entworfen, Freigabe
   Carsten offen, A21). Deutsch steht mit „ß“ im Code (ab 0.42 öffentlich, T5); das Dashboard zeigt „ss“.
4. **Status:** Offen · In Arbeit · Erledigt · Bewusst belassen. Neu erkannt → Offen. Fehlt ein Befund in neuen
   vollständigen Daten seiner Quelle (Crawler, URL-Prüfung, PageSpeed; ein abgebrochener Crawl zählt nicht) →
   „Erledigt (behoben erkannt am …)“, vom Agenten. Kommt er in Daten zurück, die **neuer** sind als „Erledigt“ →
   wieder Offen (auch nach „Erledigt“ von Hand: so bleibt eine Korrektur bis zum nächsten Crawl erledigt und öffnet
   sich nur, wenn der Crawl den Befund noch findet). In Arbeit und Bewusst belassen bleiben, solange der Befund
   besteht. Jede Änderung steht unbefristet im Verlauf (Zeit, alt → neu, Agent oder Dashboard, Notiz).
5. **Status von Hand** (A16): Der Reiter schreibt nur eine Anfrage `…_seo_status.json` nach `import/anfragen/`
   (Empfehlung, Status, Notiz bis 300 Zeichen). Der Import-Dienst trägt sie innerhalb einer Minute ein und schreibt
   `empfehlungen.json` neu; ist die Datenbank gerade belegt, bleibt die Anfrage liegen und wird eine Minute später
   erneut versucht.

**OpenAI** (Entscheid 2.2): formuliert nur Befund und „Was tun“ neu, in beiden Sprachen; Status, Dringlichkeit, Anzahl
und Beispiele kommen nie von der KI. Neu formuliert wird nur, wenn sich die Fakten ändern (Kennung aus Regel,
Seitentyp, Dringlichkeit, Einzelheiten und Regeltext – nicht Anzahl und Beispiele, die sich jede Woche ändern),
höchstens 40 Anfragen je Lauf (`[ki]`). An OpenAI gehen nur Bereich, Seitentyp, Dringlichkeit, Einzelheiten (z. B.
Längen), bis zu 3 öffentliche Beispieladressen und der Regeltext. Schnittstelle Chat Completions mit JSON-Antwort,
ohne `temperature`; Modell `gpt-5.4-mini` (`[ki] modell`, überschreibbar mit `SI_OPENAI_MODELL` in `.env`). Fällt
OpenAI aus (kein Schlüssel, ungültig, Guthaben/Limit erschöpft, unbrauchbare Antwort), gelten die Regeltexte und der
Reiter nennt den Grund. Hinweis im Reiter: „Formuliert mit OpenAI (Modell)“.

### 9.2 Anzeige

- **Dashboard, Reiter „SEO-Agent“** (intern, ganz rechts, `app/views/seo_agent.py`): Stand des Berichts, Score mit
  Einstufung, Ziel, Vorwoche und Teilwerten, Kennzahlen (geprüfte Adressen, indexiert, nicht indexiert, technische
  Probleme, Seiten mit Meta-Problemen, PageSpeed mobil/Desktop), Tabelle der Prüfungen (seit 0.43: 22) mit Beispieladressen,
  Prüfläufe (Quelle, Häufigkeit, letzter Lauf, Status, Ergebnis, nächster Lauf), aufklappbar je Bereich: Indexierung
  (Gründe, Seiten ohne Indexierung), Technische SEO (Probleme nach Schwere), OnPage (Befund je Seitentyp mit
  Beispielen), Performance (Messungen mit Ampeln), Google-Suchleistung (7/28/90 Tage, Seiten, Suchbegriffe). Höchstens
  100 Zeilen je Liste; die Zahlen darüber sind immer vollständig.
- **Seit 0.41 im Reiter:** Block „Empfehlungen“ nach den Kennzahlen (offene und in Arbeit, nach Dringlichkeit und
  Anzahl: Dringlichkeit, Bereich, Seitentyp, Befund, Seiten, Was tun, Beispiele, Status), Hinweis zu OpenAI,
  aufklappbar „Status einer Empfehlung ändern“ (Auswahl, Status, Notiz; wartende Anfragen werden gezählt) und
  „Erledigt und bewusst belassen“; aufklappbar „Verlauf“ (Score und Teilwerte je Woche, Statusänderungen);
  vollständige Listen als CSV (Indexierung, Technik, OnPage, Empfehlungen; Semikolon, UTF-8 für Excel). Kennzahl
  „Nicht indexiert“ mit „davon … warten auf Google“, Überschrift „Seiten ohne Indexierung“ mit Aufteilung (vorher
  passten die beiden Zahlen scheinbar nicht zusammen); Teilwerte brechen nicht mehr mitten im Namen um.
- **Reiter „Datenimport/API“**, Block Server: eine Zeile „SEO-Agent: Qualitätsscore … · Fehler · Warnungen“, rot bei
  einem fehlgeschlagenen Lauf.
- **Statusmail** (Montag 06:00, Abschnitt „SEO-AGENT“): Score mit Veränderung zur Vorwoche, Zusammenfassung der
  Prüfungen, fehlgeschlagene Läufe mit Meldung. **Kein Alarm-Mail** (A20).

### 9.3 Öffentliche Showcase-Seite (seit 0.42)

Adressen `/showcase/ki-automation/seo-agent` und `/en/showcase/ai-automation/seo-agent` (A9), erreichbar über Karte 03
der Seite „KI & Automatisierung“. Code `app/website/seoagent.py`, Vorlage `vorlagen/showcase/seo.html`, Stile
`statisch/showcase-seo.css`. Wie alle Showcase-Seiten noindex, nicht in der Sitemap, ohne Messung, höchstens eine
Minute im Seitenspeicher.

- **Daten:** liest `bericht.json` und `empfehlungen.json` aus `/import/seo` (in den Website-Containern nur lesbar); kein
  Zugriff auf die Datenbank, nichts wird geschrieben (A1). Ohne Bericht steht ein Hinweis „Noch keine Ergebnisse“.
- **Nie öffentlich:** Notizen zu Empfehlungen, Fehlertexte fehlgeschlagener Läufe (nur „Fehlgeschlagen“), Pfade,
  Container- oder Servernamen. Adressen der eigenen Website erscheinen als Pfad.
- **Aufbau nach dem Entwurf:** Kopf mit Rückweg zur KI-Seite, Lead mit dem Hinweis „misst Fehlerfreiheit und
  Indexierung, nicht Rankings“; links „SEO-Control-Center“ mit 7 Bereichen und Zählern (nicht indexierte und nicht
  indexierbare Seiten, technische Fehler, Seiten mit OnPage-Problemen, Seiten unter PageSpeed 90, offene Empfehlungen),
  letzter Gesamtlauf und nächster Lauf; Mitte der Bereich; rechts die Detailspalte einer URL.
- **Bereiche:** Übersicht (Score-Ring, Zielbalken, vier Teilwerte und Sichtbarkeit „nicht im Score“, sechs Kennzahlen,
  fünf wichtigste Empfehlungen, alle Prüfungen (seit 0.43: 22), Klicks 28 Tage mit Vorzeitraum, Prüfläufe); Indexierung (gestapelter
  Balken, Gründe laut Google als Filter, Prüfstrategie, URL-Tabelle mit Filter nach Status); Technische SEO (Fehlerarten,
  Liste mit Schweregrad, Befund und Empfehlung der Regel); OnPage (Filter je Kategorie, Zeichen Title/Description);
  Google-Suchleistung (7/28/90 Tage, Kennzahlen mit Veränderung, Grafik, Seiten und Suchbegriffe der letzten 28 Tage);
  Performance (Durchschnitt mobil/Desktop, Ampeln je gemessener Seite); Empfehlungen (Filter nach Priorität und Status,
  Karten mit Befund, Maßnahme, betroffenen Seiten, „formuliert von KI“ oder „Regeltext“).
- **Detailspalte** (`?url=/de/…`, nur geprüfte Seiten der Sitemap): Indexierung, technische Befunde, OnPage-Probleme,
  PageSpeed (falls die Seite gemessen wurde), Google-Suche 28 Tage, Empfehlungen zu dieser Seite.
- **Ohne JavaScript (A2):** Bereich, Filter, Zeitraum, Seite und Detail sind Links mit Parametern (`bereich`, `filter`,
  `prio`, `status`, `grund`, `zeitraum`, `seite`, `bseite`, `url`). Nur erlaubte Werte zählen; alles andere fällt auf den
  Standard zurück (auch im Seitenspeicher). Seit 0.47 (Code-Prüfung Paket 2): `url` nur, wenn die Adresse im Bericht
  vorkommt (sonst ohne Detailspalte), `seite`/`bseite` höchstens bis zur letzten Seite der Liste; so gibt es je
  Datenstand nur endlich viele Ansichten. Höchstens 50 Zeilen je Liste mit „Zurück/Weiter“ (A18).
- **Sprache:** Deutsch mit „ß“ (T5; bekannte Wörter aus dem Bericht wie „ausserhalb“ werden umgestellt), Englisch
  britisch. Die genauen Befundsätze des Berichts gibt es nur auf Deutsch; Englisch zeigt dafür die Regeltexte der
  Empfehlungen, Prüfungsnamen und Gründe von Google (Begriffe der Search Console) auf Englisch und bei den Prüfungen
  die Anzahl betroffener Einträge. Englische Texte entworfen von Claude (A21), Freigabe durch Carsten offen.

## 10. Sicherheit und Datenschutz

- Schlüssel nur auf dem Server: Dienstkonto in `geheim/ga4-dienstkonto.json` (dasselbe wie das Besuchermonitoring,
  zusätzlicher Bereich `webmasters.readonly`, nur lesend), PageSpeed-Schlüssel in `.env` (`SI_PAGESPEED_KEY`),
  seit 0.41 OpenAI-Schlüssel in `.env` (`SI_OPENAI_KEY`, nur im Container `soccer-import`, nur im Kopf der Anfrage).
  Nie in Code, Konfiguration, Bericht, Protokoll oder Git (Tests S2, S).
- An OpenAI gehen keine Personendaten und keine Server-Einzelheiten, nur öffentliche Adressen und Regeltexte (9.1).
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
| P1–P5 | alle 22 Prüfungen auf der Attrappe (seit 0.43), Score 63 mit Teilwerten 90/13/50/100 (kaufmännisch; bis 0.42: 20 Prüfungen, Score 60), Score-Regeln und Einstufung, Sichtbarkeit nur Info, Indexierungsstatus |
| Q1–Q8 | PageSpeed (Schlüssel im Kopf, INP nur aus Felddaten, Fehlermeldungen, Lauf mit Beispielseiten), Search Console (gewichtete Position, fehlender Zugang), URL-Prüfung (Deutsch, Kontingent, Reihenfolge), Zugangsprüfung |
| Z1–Z6 | Zeitplan (Regeln, Nachholen, Pause, drei Versuche, Lauf von Hand, Notaus), Start als eigener Prozess, Sperre (auch verwaist), Wochenwert und Vorwoche |
| M1–M2 | Statusmail und Zeile im Reiter Datenimport/API, interner Reiter |

**0.41** (`tests/test_release_041.py`, OpenAI als Attrappe):

| Test | Prüft |
|---|---|
| B5 | veralteter Stand bei Google: Warnung statt Fehler, Zeitzone (UTC → Schweizer Zeit), ohne Besuchsdatum oder bei gescheitertem Abruf weiter Fehler, Kernseite bleibt Fehler, Status „wartet“ in der Liste |
| A1 | 18 Empfehlungen auf der Attrappe (je Regel und Seitentyp, Dringlichkeit, Anzahl, Reihenfolge, Regeltexte mit gefundenen Längen); alle Regeln mit Texten DE/EN ohne offene Platzhalter |
| A3 | Lebenszyklus (neu, in Arbeit, behoben erkannt, wieder offen, „Erledigt“ von Hand bis zum nächsten Crawl, belassen, abgebrochener Crawl schliesst nichts) mit Verlauf; Anfrage über den Import-Dienst (auch bei belegter Datenbank); behoben nach Korrektur der Website |
| A2 | OpenAI: Schlüssel nur im Kopf, ohne temperature, Texte übernommen, Status aus den Regeln, keine neue Anfrage bei gleichen Fakten, Schlüssel in keiner Datei; Ausfall (ungültiger Schlüssel, unbrauchbare Antwort, Höchstzahl) → Regeltexte; Zugangsprüfung (fehlend = Hinweis, ungültig = FEHLER) |
| B6 | parallele URL-Prüfung (gleichzeitig, alle gespeichert), Montag ohne zweiten Durchgang, Kontingent stoppt neue Anfragen, fehlender Zugang, gemeinsamer Takt |
| B7, S | Reiter (Teilwerte, Empfehlungen in Schweizer Schreibweise, Aufteilung, CSV, Verlauf, nur Anfragen), Compose und Schlüssel |

Angepasst in `test_release_040.py`: Q6 (der Reihe nach, `parallel = 1`), Q7 (frisch geprüfte Methodik fällt weg), Q8
(fünfte Zeile OpenAI).

**0.42** (`tests/test_release_042.py`, Bericht aus einem Lauf gegen die Attrappe):

| Test | Prüft |
|---|---|
| S1 | Adressen DE/EN, noindex, Lead mit „nicht Rankings“, kein eigenes Skript, keine eingebetteten Stile, keine Beispielwerte oder Bedienelemente; Karte 03 verlinkt, Chip „Im Betrieb“ |
| S2 | Parameter: nur erlaubte Werte, Filter je Bereich, sichere Adressen; Links in fester Reihenfolge, Filter und Bereich beginnen von vorn; ungültige Parameter = Standardseite |
| S3 | alle 7 Bereiche in beiden Sprachen (Englisch ohne deutsche Wörter, Deutsch mit ß); Übersicht mit Score 60, Ring, Ziel, 20 Prüfungen, 5 Empfehlungen; Notizen und Fehlertexte nie öffentlich |
| S4 | 50 Zeilen je Seite, letzte Seite bei zu grosser Seitenzahl, Filter nach Status, Schweregrad und Priorität; eigene Adressen nur als Pfad |
| S5 | Detailspalte (Befunde, Schliessen, unbekannte Adresse, Englisch) |
| S6, S7 | ohne Bericht; Texte DE/EN vollständig und gleich, englische Prüfungsnamen und Gründe |
| M1 | Methodik: zweiter Satz unter „Wann gilt ein Wert als auffällig?“ entfernt (Release_26) |

Angepasst: `test_showcase_030.py` S2 (Karte 03 verlinkt, drei Chips „Im Betrieb“), `test_release_039.py` R3 (Absatz
endet nach „eigene Schwellen festgelegt.“).

**0.43** (`tests/test_release_043.py`; die Attrappe liefert seit 0.43 hreflang, JSON-LD und `lastmod` wie die Website):

| Test | Prüft |
|---|---|
| L1 | `lastmod` der Website: erster Lauf, gleicher Inhalt eine Stunde und einen Tag später ohne Änderung, neue Werte ändern nur die betroffenen Seiten, nur `<main>` zählt (ohne `?v=`), Kontaktformular ohne wechselnde Aufgabe, gesperrte Daten lassen die Datei unverändert |
| L2 | Sitemap mit und ohne Datei (sonst gleich), Reihenfolge loc–lastmod–Sprachverweise, Index = spätester Eintrag je Teil, Sitemap-Speicher neu bei neuer Datei, Import-Dienst startet den Messlauf nicht doppelt |
| C | Crawler liest `lastmod`, Sprachverweise der Sitemap und JSON-LD (Fehler beim Bau: überdeckte Variable, leere Angaben) |
| H | hreflang: bestanden auf der Attrappe; fehlender Rückverweis, Ziel 404 (Fehler); Code fehlt, ungültig, Ziel noindex, Sitemap ≠ Kopf (Warnung) |
| J | strukturierte Daten: bestanden; JSON kaputt (Fehler); Typ fehlt, Pflichtfeld, fremde Domain, letzter Navigationspunkt (Warnung); Rich Results von Google (Fehler → Fehler, Warnung → Warnung); alte Datenbank bekommt die Spalte `rich` |
| S | `lastmod` in der Zukunft; fehlend nur bei Adressen aus dem vorigen Lauf; „von Google zuletzt gelesen“ in Schweizer Zeit |
| E | neue Regeln mit Texten DE/EN, Namen der Prüfungen, Bericht mit 22 Prüfungen, Empfehlung „JSON-LD nicht lesbar“, Showcase-Seite mit 22 Prüfungen |

Angepasst: `test_release_040.py` P1, P2, Z6, M1, M2, `test_release_041.py` A2, B7 und `test_release_042.py` S3, S7
(22 Prüfungen, Score 63).

**0.44** (`tests/test_release_044.py`; die Vereinfachung selbst sichern die Tests von 0.40–0.43 und ein Vergleich
vorher/nachher mit 160 Ausgaben):

| Test | Prüft |
|---|---|
| W1 | Spielseite DE/EN: JSON-LD `BreadcrumbList` und `WebPage` (Adresse = canonical, Name = Title, Sprache, isPartOf); nicht im Hauptinhalt (kein neues `lastmod`) |
| W2 | jede Adresse der Sitemap, wie die Website sie ausliefert, ohne Befund der Prüfung 22 (alle Seitenarten); Gegenprobe: nur `BreadcrumbList` → „erwarteter Typ fehlt: WebPage“ (Fehler bis 0.43) |
| R1 | kaufmännische Rundung: `dezimal`, `zahl` (Bericht, Reiter), `zahl`/`prozent`/`veraenderung` (Showcase, DE/EN; 1’025 statt 1’000 = +3 %) |
| R2 | Klickrate 29 / 400 = 7,25 % → „7,3“ (bis 0.43: 7,2499…) |
| T1 | kein „folgt mit 0.42“ im Reiter; Übersicht des Moduls mit 22 Prüfungen und Empfehlungen |

## 12. Abweichungen vom Entwurf des Design-Chats (Rückmeldung offen)

Umgesetzt in der Showcase-Seite (0.42), dem Design-Chat noch zu melden:
- Status als **Chips** statt Schaltflächen (öffentlich nur lesend, A17); kein „Zur Freigabe vormerken“, keine
  Textvorschläge der KI je URL (der Agent formuliert Befund und Maßnahme je Empfehlung, keine Titles).
- Zusätzliche Zustände „Nicht geprüft“, „Wartet auf Google“, „Nicht indexierbar“, „Bewusst belassen“ und „Info“.
- Balken „Sichtbarkeit“ ohne Zahl, mit dem Vermerk „nicht im Score“ (A4); Score aus vier statt fünf Bereichen.
- Listen mit Seitenwechsel (50 Zeilen, A18); Filter, Bereiche und Detail als Links (A2, ohne JavaScript).
- PageSpeed nur für eine typische Seite je Seitentyp (A13), nicht für alle Adressen; INP meist ohne Wert (nur
  Felddaten, A14).
- Kein Band „Prototyp – Beispielwerte“; stattdessen „Echte Daten, nur lesend“. Kein Block „Info-Kacheln“ (Sitemap,
  Canonical, Noindex) in der Indexierung – diese Angaben stehen bei den Prüfungen.
- Englisch: Befundsätze nur aus den Regeln (der Bericht schreibt sie Deutsch).

## 13. Befunde des ersten Laufs (17.12.2026, Woche 2026-W51, Score 70)

Teilwerte: Indexierung 50, Technische SEO 50, OnPage SEO 80, Performance 100. Ursachen mit Carsten besprochen am
17.12.2026; Abfragen auf dem Server (nur lesend) bestätigten sie.

| Befund | Ursache | Massnahme |
|---|---|---|
| 2× 404 (HTTP-Statuscodes, Interne Links): LaLiga Spieltag 22 DE/EN | Spieltag 23 hat ein vorgezogenes Spiel und darum schon eine Archivseite, Spieltag 22 hat noch nicht begonnen; der Pfeil zurück führte trotzdem ins Archiv | **0.40.1:** Pfeil zurück wie der nach vorn auf die Spieltag-Seite (`08`, Abschnitt 10) |
| Sitemap `serie-a-2026-27.xml` „nicht lesbar: Zeitüberschreitung“, dadurch 292 Seiten „fehlen in der Sitemap“ (Folgefehler) | Teile je Liga brauchten auf dem Server 15–24 s (Messung Carsten); der Agent wartet 20 s. Das Fenster der Spieltag-Seite wurde für jedes Spiel neu gerechnet | **0.40.1:** Fenster einmal je Liga und Tag, Sitemap im Speicher (`08`, Abschnitt 4.2) |
| Indexierungsstatus: 647 Spielseiten „Durch noindex ausgeschlossen“ (Fehler „eigener Blocker“) | Google-Stand veraltet: 630 zuletzt im November besucht (vor 0.35 waren Spiele vor dem Livegang noindex), 17 im Dezember, als das Spiel noch nicht im Tab stand. Heute sind alle indexierbar | Bereinigt sich mit dem nächsten Besuch von Google. **0.41:** Regel B5 (Abschnitt 5): Warnung „wartet auf erneuten Besuch“ statt Fehler |
| Title-Länge (1’136 Seiten): Spiel, Archiv, Spieltag zu lang (bis 85 Zeichen), Kontakt 29 Zeichen | Textvorlagen (Beschluss 19.11.2026) | Textentscheid Carsten offen; erscheint seit 0.41 als Empfehlung je Seitentyp (kann „Bewusst belassen“ werden) |
| Description-Länge (137 Seiten): Archiv, Spieltag, Kontakt, Impressum unter 120; Methodik 168/162 | Textvorlagen | wie oben |

Erwartung nach 0.40.1: Technische SEO 100, Indexierung 80 → Score etwa 90 (mit der Regel aus 0.41 etwa 93).

## 14. Version 0.43: Prüfungen hreflang und strukturierte Daten, `lastmod`

Ausgearbeitet 18.12.2026 (Entscheid Carsten 18.12.2026: `lastmod` zusammen mit diesen Prüfungen in 0.43), **freigegeben
von Carsten 18.12.2026 („0.43 freigeben“) mit den drei Empfehlungen unten**, umgesetzt in 0.43 (Tabelle in Abschnitt 5,
Tests in Abschnitt 11). Der Teil `lastmod` (Website, Schnappschuss-Lauf) steht in `08_Website.md`, Abschnitt 4.2 und
10; hier nur, was der Agent daran prüft.

**Neue Prüfung 21 „hreflang“ (Bereich Indexierung)** – der Crawler liest hreflang schon heute (Abschnitt 4), bewertet
es aber nicht. Bewertet werden indexierbare Seiten im Umfang, je Seite die Angaben im Kopf und in der Sitemap:

| Fehler | Warnung |
|---|---|
| ein Ziel antwortet mit 4xx/5xx oder gar nicht; Rückverweis fehlt (DE nennt EN, EN nennt DE nicht – Google verwirft dann beide Angaben) | `de`, `en` oder `x-default` fehlt; kein Verweis auf sich selbst; Ziel leitet weiter, ist noindex oder hat einen fremden Canonical; Kopf und Sitemap nennen verschiedene Ziele; ungültiger Sprachcode |

Ziele, die der Crawler nicht besucht hat (Laufzeit), werden nicht bewertet. Kein neuer Abruf: beide Sprachfassungen
sind schon im Umfang.

**Neue Prüfung 22 „Strukturierte Daten“ (Bereich OnPage SEO)** – zwei Quellen ohne zusätzliches Kontingent:

- *Eigener Crawler:* liest jeden `<script type="application/ld+json">`. Erwartete Typen je Seitentyp in `seo.toml`
  (heute so ausgeliefert, `08`, Abschnitt 4.2): Startseite `Organization` und `WebSite`; Kontakt `BreadcrumbList` und
  `ContactPage`; alle übrigen indexierbaren Seiten `BreadcrumbList` und `WebPage`.
- *URL-Prüfung (Google):* dieselbe Antwort, die der Agent schon für die Indexierung abholt, enthält das Ergebnis der
  Rich-Results-Prüfung (`richResultsResult`: erkannte Elemente, Fehler, Warnungen). Neu gespeichert; kein zusätzlicher
  Aufruf.

| Fehler | Warnung |
|---|---|
| JSON nicht lesbar; Google meldet einen Fehler in einem erkannten Element (z. B. „Navigationspfade“) | erwarteter Typ fehlt; Pflichtfelder fehlen (BreadcrumbList: `position`, `name`, `item`; Organization, WebSite, WebPage: `name`, `url`); Adresse in `url`/`item` nicht auf der eigenen Domain; letzter Navigationspunkt ≠ Canonical; Google meldet eine Warnung |

**`lastmod` in „Sitemap-Inhalt“ (Prüfung 3, keine neue Prüfung):** Warnung, wenn ein `lastmod` in der Zukunft liegt
oder bei einer Seite fehlt, die schon länger als einen Tag in der Sitemap steht. Der Bericht zeigt zusätzlich, wann
Google die Sitemap zuletzt gelesen hat (`lastDownloaded`, liegt schon vor).

**Folgen:**
- 22 statt 20 Prüfungen; Teilwerte Indexierung (6 statt 5) und OnPage SEO (6 statt 5) ändern sich. Der Verlauf
  vermerkt „ab 0.43: 22 Prüfungen“, damit der Sprung zur Vorwoche erklärt ist. Erwartung: beide neuen Prüfungen
  bestehen (die Website liefert hreflang und JSON-LD seit 0.20/0.21) – der Score steigt leicht oder bleibt.
- Empfehlungen (Abschnitt 9.1): neue Regeln `hreflang_ziel`, `hreflang_rueckverweis`, `hreflang_unvollstaendig`,
  `jsonld_ungueltig`, `jsonld_typ`, `jsonld_angaben` (Pflichtfelder, Domain, letzter Navigationspunkt; beim Bau von
  `jsonld_typ` getrennt), `jsonld_google`, `sitemap_lastmod` mit Texten Deutsch und Englisch (Englisch zur Freigabe,
  A21).
- Interner Reiter und Showcase-Seite: die zwei Prüfungen erscheinen in den Listen (Namen `pr_hreflang`,
  `pr_strukturierte_daten` in `texte/de.json` und `en.json`); kein neuer Bereich, kein neues Layout.
- Doku: Abschnitte 4, 5 (Tabelle), 6 (Rechenbeispiel P2 neu), 9.1, 11; „20 Prüfungen“ in `CLAUDE.md`, `01`
  und auf der Showcase-Seite auf 22.

**Tests (Entwurf, `tests/test_release_043.py`, Attrappe `tests/seo_attrappe.py` erweitert):** hreflang vollständig und
gegenseitig → bestanden; fehlender Rückverweis → Fehler; Ziel 404 → Fehler; `x-default` fehlt, Ziel noindex,
Sitemap ≠ Kopf → Warnung; JSON-LD kaputt → Fehler; Typ fehlt, `item` fremde Domain → Warnung; Google-Rich-Result mit
Fehler → Fehler (Antwort der URL-Prüfung als Beispiel-JSON); Score mit 22 Prüfungen (neues Rechenbeispiel);
`lastmod` in der Zukunft → Warnung; Website: die Tests aus `08`, Abschnitt 10 (Fingerabdruck, fehlende Datei, Index =
Maximum).

**Entscheide (Carsten 18.12.2026, Empfehlungen übernommen):**
1. Prüfung 21 hreflang im Bereich Indexierung.
2. Google-Meldungen zu Rich Results mit Schweregrad „Fehler“ sind Fehler, Warnungen bleiben Warnungen.
3. Den Sprung im Score zur Vorwoche nur vermerken (Abschnitt 6), nicht neu rechnen.

**Beim Bau präzisiert:** Ein fehlendes `lastmod` zählt nur bei Adressen, die schon im vorigen Crawler-Lauf in der
Sitemap standen (statt „länger als einen Tag“: der Crawler läuft wöchentlich). Sprachverweise ohne Angabe in der
Sitemap gelten nicht als Abweichung vom Kopf. Die Rich-Results-Angaben kommen mit der nächsten Indexierungsprüfung je
Adresse (alle 6 Tage); bis dahin meldet die Prüfung „Google: noch keine Angaben“.

