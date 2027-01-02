# Soccer Intelligence – Öffentliche Website (Konzept und Protokoll)

**Version:** 1.1 · **Stand:** 17.11.2026 · **Umsetzung ab:** Version 0.17 (Grundgerüst, Spieltag), 0.18 (alle drei Seiten nach Entwurf)
**Grundlage:**
- Übergabe der Frontend-Entwürfe (Carsten, 16.11.2026, `Uebergabe_Frontend_Entwuerfe.md`)
- Entwürfe (Carsten, 17.11.2026, nochmals hochgeladen): Startseite „1d“ (`Main_P1`, ergänzend „1b“ `Main_C`), Spieltag „3d“ (`Spieltag_P1`), Matchdetail „2i“ (`Spiel_P1`, ergänzend „2c“ `Spiel_F`). Die älteren und neueren Entwürfe ergänzen sich (zeigen verschiedene Zustände)
- Entscheidungen Carsten vom 16.11.2026: T1–T5, F1–F8, Datenstand, Zeitreise; vom 17.11.2026: Q1–Q7

**Verlauf:** In 0.17 kamen die Entwürfe für Spieltag und Matchdetail nicht an (vom Upload entfernt); die Seite Spieltag entstand damals nach der Übergabe-Datei („Zu-Not-Weg“, Annahmen in Abschnitt 9). Seit **0.18** sind alle drei Seiten **genau nach den Entwürfen** gebaut; die damals nötigen Annahmen A1 und A2 sind damit ersetzt.

---

## 1. Ziel und Umfang

- Öffentliche, schnelle Website für Handy und Computer (Mobile first). Sie zeigt dieselben Auswertungen wie das Dashboard.
- **Das Dashboard ist der Datenlieferant (F6).** Die Website rechnet nichts Eigenes. Sie verwendet dieselben Funktionen wie das Dashboard: `core/anzeige.py` (welche Spiele wann erscheinen), `core/kpis.py` (Werte und Stufen), `core/top.py` (Ranking).
- **Umfang jetzt:** Startseite, Spieltag, Matchdetail. Methodik, Impressum, Datenschutz und Showcase folgen später.
- Bis zum Livegang nur als **Vorschau** unter `https://soccer-intelligence.com/vorschau`, mit Passwortabfrage (T3). Die Platzhalterseite unter `/` bleibt, bis Impressum und Datenschutz fertig und rechtlich geprüft sind.
- **Seit 0.27 (Livegang 26.11.2026) öffentlich** unter `https://soccer-intelligence.com/` (Container `soccer-website`, Abschnitt 3). Die Vorschau bleibt mit Passwort unter `/vorschau` (mit Zeitreise, immer `noindex`).

## 2. Entscheidungen (Carsten, 16.11.2026)

| Nr. | Entscheidung |
|---|---|
| T1 | Kein Streamlit. Statische, schnelle Seiten (Mobile first, Ladezeit wichtig) |
| T2 | Seiten neu erzeugen nach jeder Übernahme und alle 15 Minuten. Angepfiffene und beendete Spiele bleiben auf der Spieltag-Seite sichtbar, bis der Spieltag zu Ende ist (in der Regel Sonntag auf Montag); Ergebnisse kommen mit der Übernahme dazu |
| T3 | Vorschau mit Passwortschutz |
| T4 | Umsetzung genau nach Designvorgabe. Schriften Outfit und Inter, **selbst gehostet** (schneller, kein Datenschutz-Thema mit Google) |
| T5 | Die Website schreibt mit **ß** („Fußball“, „weißt“). Das Dashboard bleibt bei ss (CLAUDE.md) |
| F1 | KPI 03 „Über 2,5 Tore“ mit der Abweichung wie im Rechenkern. Text und Vergleichswert seit 0.18 nach Q2 (2,5-Tore-Marke statt Ligaschnitt) |
| F2 | „Nicht gewertet“ = „vorläufig“ nach Regelwerk (weniger als 10 Spiele, z. B. Aufsteiger) |
| F3 | Keine Sonderbehandlung „Werte ab“ auf der Spieltag-Seite: Es stehen die Werte, die gerade berechenbar sind |
| F4 | Nachhol- und vorgezogene Spiele wie im Entwurf: im Spieltag, in dessen Zeitraum sie fallen, sonst im ersten; mit Chip |
| F5 | Verschobene, abgesagte, abgebrochene, ausgesetzte und gewertete Spiele als graue Status-Kachel wie im Entwurf |
| F6 | Ranking der Startseite = Top Anomalien des Dashboards (Regelwerk 2.6) |
| F7 | Pausen und Datenstand wie im Dashboard (Pause über 14 Tage, Spieltag ab 14 Tagen vorher, Warnung bei Datenstand über 3 Tage) |
| F8 | Adressen `/spieltag/<liga>`, Standard Bundesliga; nur der anstehende Spieltag (bei englischer Woche Tabs), kein Blättern; gespielte Spiele verlinken zum Matchdetail, verschobene nicht. Liganame „La Liga“ mit Abstand |
| D1 | **„Aktueller Datenstand“** (Startseite bis 0.21.2; Spieltag bis 0.21.1) und **„Stand“** (Fusszeile) = Datum bzw. Datum und Uhrzeit des **letzten erfolgreichen Importlaufs** über die API |
| Z1 | **Zeitreise** nur in der Vorschau: `?datum=…` auf jeder Seite (Abschnitt 6) |

**Entscheidungen Carsten vom 17.11.2026 (Fragerunde vor 0.18, alle Empfehlungen angenommen):**

| Nr. | Entscheidung |
|---|---|
| Q1 | Matchdetail, „Zahlen im Detail“: Erwartungswert = Hauptwert der Kennzahl. Die zweiteilige Leiste „Heim + Gast“ nur bei **Gelben Karten** (Summe der Teamwerte); alle anderen Kennzahlen zeigen „Je Mannschaft · Mittelwert beider Teams“ |
| Q2 | KPI 03 „Über 2,5 Tore“: Vergleichswert ist die **Marke 2,5** (nicht der Ligaschnitt), Erwartungswert in Toren; Texte „Mehr als 2,5 Tore erwartet“ / „Weniger als 2,5 Tore erwartet“ |
| Q3 | Die Website verwendet die kurzen Texte des Entwurfs (Übergabe 4.4), nicht die Texte des Dashboards |
| Q4 | Eine einzelne vorläufige Kennzahl erscheint ohne Stufe, schraffiert, unter „Im Normalbereich“ mit dem Vermerk „nicht gewertet“. Das ganze Spiel ist nur dann „nicht gewertet“, wenn alle Kennzahlen vorläufig sind (F2) |
| Q5 | Gespieltes Spiel: „Endstand 2 : 1“ bzw. „Ergebnis folgt“ statt des Anstosses, dazu der Hinweis „Die Werte wurden vor dem Spiel berechnet.“ |
| Q6 | Foto der Startseite: nur auf dem Server (`/docker/football-dashboard/website-bilder/portrait.jpg`), nie in Git; fehlt es, steht ein neutraler Platzhalter |
| Q7 | Startseite in einer Pause: Tage-Zähler bis zum nächsten Spieltag bzw. Saisonstart |

## 3. Technik

| Teil | Umsetzung |
|---|---|
| Programmteil | `app/website/` im bestehenden Projekt (gleiche Datenbank, gleicher Rechenkern) |
| Seiten | HTML-Vorlagen (Jinja2, gemeinsame Bausteine in `vorlagen/teile.html`, Kachel in `kachel.html`, Methodik-Bausteine in `methodik_teile.html`, lange Texte je Sprache in `vorlagen/inhalt/<seite>.<sprache>.html`) + eine CSS-Datei mit den Farben und Massen der Entwürfe P1 (seit 0.21); wenig JavaScript (`statisch/site.js`: Tabs der englischen Woche und der Methodik-Tabellen, „Zuklappen“ auf der Spielseite, Sprachmenü schliesst mit Escape und Klick daneben), alles funktioniert auch ohne. Keine Inline-Stile (Content-Security-Policy), Balkenbreiten über Klassen `.w0`–`.w100`. Seit 0.19.1 hängt an CSS und JS eine Versionsnummer (`?v=` + Prüfsumme des Inhalts): Nach einem Release lädt der Browser geänderte Dateien neu, ohne Strg+F5 |
| Texte | Sprachdateien `app/website/texte/de.json` und (seit 0.21) `en.json` mit denselben Schlüsseln (Übergabe 9.1); Mehrzahl als eigene Varianten; Fallback Deutsch; ein Test prüft gleiche Schlüssel und Platzhalter in beiden Sprachen |
| Formate | `app/website/format.py`: Datum „Sa 21.11.“ / „Sat 21 Nov“, Prozent „+47,36 %“ / „+47.36%“ mit echtem Minus „−“, Ergebnis „2 : 1“ (Spielseite) bzw. „2:1“ (Chips), Zeitraum „20.11. – 22.11.2026“ / „20–22 Nov 2026“; je Sprache eine Tabelle |
| Adressen | `app/website/adressen.py` (seit 0.21): Pfadwörter je Sprache, Slugs, Erkennen einer Adresse mit 301/302/404 (Abschnitt 4.1) |
| Suchmaschinen | `app/website/seo.py` (Index-Regeln für Seite und Sitemap, Title, Description, JSON-LD), `sitemap.py` (robots.txt, Sitemap-Index mit Teilen je Liga und Saison), Konfiguration `app/config/website.toml` (`index_ab`, `seiten_ab_saison`) – Abschnitt 4.2 |
| Anzeigenamen | `app/website/namen.py` mit `app/config/teamnamen_anzeige.csv` (Liga; Name der Datenquelle; Deutsch; Englisch; Glossar Abschnitt 11). Fehlende Vereine zeigen den Namen der Datenquelle und stehen im Reiter Datenimport/API |
| Methodik | `app/website/methodik.py` (seit 0.21): Zahlen und Tabellen aus `schwellen.toml`, Excel-Download beim Aufruf erzeugt |
| Icons | `statisch/wurzel/`: `favicon.ico`, `favicon.svg`, `favicon-64.png`, `apple-touch-icon.png`, `og-image.png` (1200 × 630, sprachneutral), im Livebetrieb im Hauptverzeichnis der Domain |
| Schriften | Outfit und Inter als variable WOFF2-Dateien (SIL Open Font License 1.1, Lizenzdateien liegen bei), nur lateinische Zeichen; erweiterte Zeichen lädt der Browser nur bei Bedarf |
| Daten | `app/website/daten.py` lädt Datenbank, Spielplan, Schwellen und den Importstand, mit Zwischenspeicher je Dateistand |
| Datenschnittstelle | Je Seite ein Datensatz mit **Codes statt Texten** (Abschnitt 5), als JSON abrufbar (`/vorschau/daten/…`). Daraus entsteht beim Livegang der statische Export |
| Vorschau | Container `soccer-vorschau` (gleiches Programm-Abbild wie das Dashboard), kleiner Python-Webserver, erzeugt die Seiten bei jedem Aufruf neu (nötig für die Zeitreise). Nur lesend auf `data/`, `import/` und (seit 0.18) `website-bilder/` (Foto, Q6). Beim Start rechnet er Startseite und Spieltage einmal vor, damit schon der erste Aufruf schnell ist |
| Zugang | Traefik-Router `Host(soccer-intelligence.com) && PathPrefix(/vorschau)` mit Passwortabfrage (BasicAuth, Hash in `.env` als `SOCCER_VORSCHAU_AUTH`), Anfragebremse, „noindex“ |
| Livegang (seit 0.27) | derselbe Dienst unter der Domain (Beschluss 19.11.2026: kein statischer Export; HTML bei jedem Aufruf, Browser-Zwischenspeicher 5 Minuten, Abschnitt 4.2) als eigener Container `soccer-website`: gleiches Programm mit leerem Präfix (`SI_VORSCHAU_PREFIX=`), ohne Passwort, ohne Zeitreise (`?datum=` wird nicht beachtet), ohne Vorschau-Leiste und ohne `noindex`-Kopfzeile. Traefik-Router `Host(soccer-intelligence.com)` mit Priorität 40 und eigenen Middlewares (Anfragebremse, Komprimierung, HSTS; unabhängig von den Labels der anderen Container): gewinnt gegen die Platzhalterseite, `/dashboard` und `/vorschau` haben weiter eigene Router (höhere Priorität durch die längere Regel). Die Platzhalterseite läuft vorerst ungenutzt weiter (Rückweg: Website-Container stoppen, `01`, Abschnitt 6.7) |

## 4. Seiten und Adressen

Seit 0.21 gelten die Adressen aus Abschnitt 4.1 in beiden Sprachen; in der Vorschau steht `/vorschau` davor
(z. B. `/vorschau/de/spieltag/bundesliga/`). Alte Vorschau-Adressen (`/vorschau/spieltag/<liga>`, `/vorschau/spiel/<id>`,
`/vorschau/impressum` …) leiten dauerhaft (301) auf die neuen weiter.

| Adresse (ohne `/vorschau`) | Seite | Version |
|---|---|---|
| `/` | nach Browsersprache **302** auf `/de/` oder `/en/` (`Vary: Accept-Language`; bis 0.33: 301 auf `/de/`) | 0.21 / 0.34 |
| `/de/`, `/en/` | Startseite | 0.18 / 0.21 |
| `/de/spieltag/`, `/en/matchday/` | 302 auf die Standardliga (Bundesliga, F8) | 0.21 |
| `/de/spieltag/<liga>/`, `/en/matchday/<liga>/` | Spieltag | 0.17 / 0.21 |
| `/de/spieltag/<liga>/<2025-26>/<nr>/` | Archivseite je Spieltag (nur begonnene Spieltage, ab `seiten_ab_saison`) | 0.21 |
| `/de/spiel/<liga>/<heim>-<gast>-<id>/`, `/en/match/…` | Spielseite, **eine je Paarung**; unbekannte ID oder Saison vor `seiten_ab_saison`: 404; abweichender Slug, andere Liga, fehlender Schrägstrich: 301 | 0.18 / 0.21 |
| `/de/methodik/`, `/de/glossar/`, `/de/kontakt/`, `/de/impressum/`, `/de/datenschutz/` (englisch Abschnitt 4.1) | Inhaltsseiten (Abschnitt 7.3) | 0.21 |
| `/de/cookie-einstellungen/`, `/en/cookie-settings/` | Cookie-Einstellungen (Abschnitt 4.3; bis 0.27 Hinweis „folgt“) | 0.28 |
| `/de/methodik/soccer-intelligence-schwellen.xlsx`, `/en/methodology/soccer-intelligence-thresholds.xlsx` | Excel-Datei der Methodik | 0.21 |
| `/robots.txt`, `/sitemap.xml`, `/sitemaps/<teil>.xml` | Abschnitt 4.2 | 0.21 |
| `/favicon.ico`, `/favicon.svg`, `/apple-touch-icon.png`, `/og-image.png` | Icons, Vorschaubild für soziale Netzwerke | 0.21 |
| `/bilder/portrait.jpg` | Foto der Startseite aus `website-bilder/` (Q6); fehlt es: 404, die Startseite zeigt den Platzhalter | 0.18 |
| `/daten/start.json`, `/daten/spieltag/<liga>.json`, `/daten/spiel/<id>.json` | Datensätze der Seiten (Codes) | 0.17/0.18 |
| alles andere unter `/de/` bzw. `/en/` | „Seite nicht gefunden“ (404) in dieser Sprache, sonst deutsch | 0.21 |

Reihenfolge der Ligen auf der Website (Entwurf): Bundesliga, La Liga, Premier League, Serie A.

### 4.1 Adressschema ab 0.20 (Entscheidung Carsten 19.11.2026)

**Spiel-ID** = Fixture-ID von API-Football (z. B. `1550203`): bleibt bei Verschiebungen gleich und ist über alle Ligen und
Saisons eindeutig; Spiele des Altbestands (2018/19–2025/26) haben sie über `app/config/zuordnung_api.csv`. Bei einem
späteren Anbieterwechsel bleibt diese Nummer unsere feste ID (Zuordnung neuer Nummern).

| Adresse | Seite |
|---|---|
| `/de/` | Startseite |
| `/de/spieltag/<liga>/` | Spieltag (kommende Spiele) |
| `/de/spieltag/<liga>/<saison>/<nr>/` | Archivseite je Spieltag, `<saison>` z. B. `2025-26` |
| `/de/spiel/<liga>/<heim>-<gast>-<id>/` | Matchdetail, z. B. `/de/spiel/bundesliga/vfb-stuttgart-bayern-muenchen-1550203/` |
| `/de/methodik/`, `/de/glossar/`, `/de/impressum/`, `/de/datenschutz/`, `/de/kontakt/` | Inhaltsseiten |

Regeln:
- **Eindeutig ist nur die ID am Ende.** Liga und Teamnamen dienen der Lesbarkeit; der Slug entsteht aus den **API-Namen**.
  Angezeigt werden seit 0.21 die Anzeigenamen je Sprache (`teamnamen_anzeige.csv`, Glossar Abschnitt 11); sie ändern
  den Slug nie.
- **Namen in Adressen:** Kleinschreibung, ä → ae, ö → oe, ü → ue, ß → ss, übrige Akzente entfernt (Atlético → atletico),
  alles andere als ein Zeichen ausser a–z und 0–9 → Bindestrich, keine doppelten Bindestriche.
- **Liga-Teil:** `bundesliga`, `premier-league`, `serie-a`, `la-liga`.
- **Weicht eine Adresse mit gültiger ID ab** (andere Liga, alter Vereinsname, fehlender Schrägstrich am Ende,
  Grossbuchstaben): dauerhafte Weiterleitung **301** auf die richtige Adresse. Unbekannte ID: 404.
- Jede Seite trägt ein `canonical`-Tag mit ihrer richtigen Adresse.
- **`/de/` gilt ab dem Livegang für alle Seiten**; `/` leitet seit 0.34 nach der Browsersprache weiter (Entscheid
  Carsten 01.12.2026): Die erste von Deutsch oder Englisch in der Reihenfolge des Browsers gewinnt, steht keine der beiden
  darin (z. B. Französisch), Englisch; ohne Kopfzeile `Accept-Language` (Suchmaschinen, Prüfskripte) Deutsch wie
  x-default. Kein Cookie, die eigene Wahl im Sprachmenü wird nicht gespeichert. Unterseiten leiten nie nach Sprache um. Alte Adressen der Vorschau
  (`/spiel/<id>`, `/spieltag/<liga>`) leiten dauerhaft auf die neuen weiter.
- Ein Vereinsname ändert sich → neue lesbare Adresse, alte leitet per 301 weiter; die ID bleibt.

**Englisch zum Livegang (Entscheidung Carsten 19.11.2026):** Die Website erscheint deutsch und englisch.

| Deutsch | Englisch |
|---|---|
| `/de/` | `/en/` |
| `/de/spieltag/<liga>/` | `/en/matchday/<liga>/` |
| `/de/spieltag/<liga>/<saison>/<nr>/` | `/en/matchday/<liga>/<saison>/<nr>/` |
| `/de/spiel/<liga>/<slug>-<id>/` | `/en/match/<liga>/<slug>-<id>/` |
| `/de/methodik/` | `/en/methodology/` |
| `/de/glossar/` | `/en/glossary/` |
| `/de/impressum/` | `/en/legal-notice/` |
| `/de/datenschutz/` | `/en/privacy-policy/` |
| `/de/kontakt/` | `/en/contact/` |
| `/de/cookie-einstellungen/` | `/en/cookie-settings/` |

- **Slug in beiden Sprachen gleich** (aus den API-Namen, z. B. `vfb-stuttgart-bayern-muenchen-1550203`); nur die
  Pfadwörter werden übersetzt. So ergibt sich die Adresse der anderen Sprache mit einer Regel.
- **Liga-Teil in beiden Sprachen gleich:** `bundesliga`, `premier-league`, `serie-a`, `la-liga`.
- Jede Seite verweist mit `hreflang` (de, en, x-default = de) auf beide Fassungen; Sprachwechsel führt auf dieselbe Seite.
- **Ohne Liga:** `/de/spieltag/` bzw. `/en/matchday/` leiten auf die Standardliga weiter (Bundesliga, F8; 302, weil
  die Standardliga sich ändern kann).
- **Sonderzeichen in Namen:** Apostrophe werden ersatzlos entfernt; „&“, Punkte, Leerzeichen und alle übrigen Zeichen
  ausser a–z und 0–9 werden zu einem Bindestrich; keine doppelten Bindestriche, keine am Anfang oder Ende.
  Beispiele: „1. FC Köln“ → `1-fc-koeln`, „Brighton & Hove Albion“ → `brighton-hove-albion`, „Atlético Madrid“ →
  `atletico-madrid`.
- **Cookie-Einstellungen:** `noindex`, nicht in der Sitemap.
- **404 je Sprachverzeichnis:** unbekannte Adresse unter `/de/` → deutsche Seite „nicht gefunden“, unter `/en/` → englische; sonst deutsch.
- **Neue Mannschaft:** Der Slug entsteht immer automatisch aus dem API-Namen. Fehlt im Namenverzeichnis ein deutscher oder englischer Anzeigename, zeigt die Seite bis dahin den API-Namen und meldet das intern (Datenimport/API); die Veröffentlichung wird nicht blockiert. Ein späterer Anzeigename ändert den Slug nicht.
- **Wiederholungsspiel mit neuer ID:** eigene Seite; die alte Seite bleibt erreichbar und wird nie gelöscht (mit ihrem Status, z. B. „Abgebrochen“).
- **Fehlende Übersetzung:** kommt nicht vor, solange alle Seiten in beiden Sprachen existieren. Falls künftig (z. B. dritte Sprache): kein `hreflang`-Eintrag für diese Seite, der Sprachwechsel führt auf die Startseite der Zielsprache. Fehlt nur ein einzelner Text, gilt der deutsche (Fallback der Sprachdatei).
- **Texte:** alle Website-Texte zusätzlich englisch (`texte/en.json`), Inhalte (Methodik, Glossar, rechtliche Seiten)
  aus dem finalen Content in beiden Sprachen; Teamnamen bleiben die API-Namen.



### 4.2 Indexierung, Kopfbereich, Sitemap, Caching (seit 0.21, SEO-Briefing)

- **Index-Regeln** (`seo.py`, eine Funktion je Seitenart für Seite und Sitemap): Spielseite indexierbar, wenn `index_ab`
  gesetzt ist, der Anstoss ab `index_ab` liegt, das Spiel in einem Tab der Spieltag-Seite steht oder gespielt ist, kein
  ausschliessender Status und kein „Werte ab“ vorliegt und **mindestens 6 der 8 Kennzahlen** bewertet sind (seit 0.24,
  `index_min_kennzahlen` in `website.toml`, Entscheid Carsten 24.11.2026 nach dem Frontend-Review; bis 0.23 eine). Archivseite
  indexierbar, wenn der Spieltag ab dem Tag von `index_ab` begonnen hat. Inhaltsseiten, Startseite und Spieltag immer;
  Cookie-Einstellungen und 404 nie. Nicht indexierbar = `noindex,follow`.
- **Vor dem Livegang** ist `index_ab` in `app/config/website.toml` leer: nichts aus den Spiel- und Archivseiten ist
  indexierbar, die Teile der Sitemap je Liga und Saison sind leer. Die Vorschau sendet immer `noindex, nofollow`; die
  Vorschau-Leiste zeigt, ob die Seite nach dem Livegang in den Index käme.
- **Seit 0.27 (Livegang):** `index_ab = "2026-11-26T00:00"` (Entscheid Carsten 25.11.2026: Tag, an dem das Release
  angestossen wird). **Archivseiten der laufenden Saison** sind je Liga indexierbar und in der Sitemap, auch die
  Spieltage vor dem Livegang (Entscheid Carsten 25.11.2026, Punkt 1a); Archivseiten früherer Saisons bleiben
  `noindex,follow` und ausserhalb der Sitemap. Die laufende Saison ist die neueste Saison im Spielplan der Liga.
  Spielseiten folgen ihrer eigenen Regel (Anstoss ab `index_ab`); **seit 0.35** (Entscheid Carsten 01.12.2026) gilt
  diese Bedingung nicht für Spiele der Saison `spiele_index_saison` (2026/27) und späterer – die übrigen Bedingungen
  (Index-Fenster oder gespielt, kein ausschliessender Status, mindestens 6 von 8 Kennzahlen) bleiben. **Seit 0.40** gilt
  dieselbe Regel auch für die Sitemap (Fehler seit 0.35: die Sitemap filterte weiter nach Anstoss ab `index_ab`, rund
  1’000 indexierbare Spielseiten von August bis November fehlten; gefunden mit dem SEO-Agenten, `10_SEO_Agent.md`).
- **Kopfbereich:** Title und Description je Seite (Spielseite je Zustand, Description höchstens 155 Zeichen: zuerst auf
  eine Kennzahl, dann ohne Signalqualität kürzen, notfalls am Wortende), `canonical`, `hreflang` de/en/x-default (= de),
  Open Graph (`og:locale` de_CH/en_GB, Bild `og-image.png`), Twitter-Karte, JSON-LD: Startseite Organization + WebSite,
  sonst BreadcrumbList + WebPage bzw. ContactPage (Spielseite erst seit 0.44: `WebPage` fehlte seit 0.24, gefunden
  von Prüfung 22 des SEO-Agenten); **seit 0.24 kein `SportsEvent` mehr** (ohne Ort für Google ungültig,
  kein Nutzen; Entscheid Carsten 24.11.2026; bis 0.23 auf indexierbaren Spielseiten). 404: ohne canonical und hreflang.
- **robots.txt:** alles erlaubt (noindex-Seiten werden nicht gesperrt, sonst sähe Google das noindex nicht), Verweis auf
  die Sitemap. **Sitemap:** `/sitemap.xml` ist ein Index mit `/sitemaps/seiten.xml` (Startseite, Spieltag je Liga,
  Methodik, Glossar, Kontakt, Impressum, Datenschutz) und je Liga und Saison `/sitemaps/<liga>-<2026-27>.xml`; jeder
  Eintrag mit beiden Sprachfassungen und x-default. **Seit 0.40.1** (Befund des SEO-Agenten, 17.12.2026: 15–24 s je
  Teil auf dem Server, der Agent wartet 20 s): Das Fenster der Spieltag-Seite (`Daten.fenster`, Grundlage für „im
  Fenster“) rechnet der Dienst je Liga, Tag und Importstand einmal statt für jedes Spiel neu (Serie A lokal 8,6 s →
  2,1 s), und die fertige Sitemap bleibt im Speicher, bis sich die Daten ändern, höchstens bis zur nächsten vollen
  Stunde (eigener Speicher mit eigener Sperre, hält keine Seite auf). Vollvergleich vorher/nachher: 6’396 Datensätze
  gleich (alle Sitemap-Teile, Spiel- und Archivdaten zu vier Zeitpunkten). **Seit 0.43:** jeder Eintrag mit
  `lastmod` (gemessen: Zeitpunkt der letzten Änderung des Hauptinhalts, `website/lastmod.py`, Abschnitt 10), der Index
  je Teil mit dem spätesten `lastmod`; ohne Angabe in `import/seo/lastmod.json` bleibt der Eintrag ohne. Der
  Sitemap-Speicher erneuert sich auch, sobald die Datei neu geschrieben ist.
- **Caching:** HTML `Cache-Control: public, max-age=300` (Vorschau und Fehlerseiten `no-store`); CSS, JS, Schriften und
  Icons 30 Tage; Excel 1 Tag; Weiterleitungen `no-store`. **Dateifehler:** Start-, Spieltag-, Archiv- und Spielseiten
  antworten mit **503**, `Retry-After: 600` und `no-store`; Inhaltsseiten bleiben mit 200 erreichbar.
- **Seitenspeicher (seit 0.24, Frontend- und Backend-Review):** Der Dienst speichert jede fertige Seite (nur Status 200,
  nicht das Kontaktformular) je Adresse, Datenstand der Dateien, Importstand und **Minute**. Ein Statuswechsel (z. B.
  „Gespielt“ nach Anpfiff + 2 h) erscheint dadurch höchstens eine Minute später. Gleichzeitige Aufrufe derselben neuen
  Seite rechnen nur einmal. Startseite: 0,37 s → 0,001 s; 10 gleichzeitige 7,6 s → 0,01 s (lokal gemessen). Seit 0.47
  (Code-Prüfung Paket 2) gilt die Sperre je Seite statt für alle: Eine langsame Seite hält keine andere auf; höchstens
  vier Rechnungen laufen zugleich. Höchstens 500 Seiten; ist der Speicher voll, fallen die am längsten nicht genutzten
  weg (bis 0.46 wurde er ganz geleert). Die Excel-Datei der Methodik liegt seit 0.47 ebenfalls darin (je Sprache und
  Stand der Schwellendatei einmal erzeugt). Während des Datentauschs (`import/uebergabe.json`) bleibt der bisherige
  Datenstand. Darunter hält `website/daten.py` Zwischenergebnisse je Datenstand (Spielplan je Liga, KPIs je Spieltag,
  Ergebnisse); seit 0.48 rechnet auch dort jeder Schlüssel nur einmal, wenn mehrere Seiten gleichzeitig danach fragen,
  und bei 400 Einträgen fallen die ältesten weg statt aller (Code-Review 02.01.2027). Zusätzlich: `Permissions-Policy`, Zeitlimit 20 s
  je Verbindung, strenge Prüfung von `Content-Length`; Komprimierung und HSTS per Traefik-Label.
- **Web-App-Manifest und Browserfarbe (seit 0.24, Entscheide Carsten 24.11.2026):** `/manifest.webmanifest` mit Name
  „Soccer Intelligence“, Kurzname „Soccer Intel“, `display: browser` (Zurück-Knopf des Browsers bleibt), Start `/`,
  Icons 192 und 512 px sowie „maskable“ 512 px (aus `favicon.svg` abgeleitet); `<meta name="theme-color" content="#0B3D2E">`.
  „Zahlen im Detail“ auf der Spielseite mindestens 44 px hoch (Touch-Ziel).
- **Barrierefreiheit:** Sprunglink „Zum Inhalt springen“, sichtbarer Fokus (dunkelgrün mit weissem Abstand, auf dunklen
  Flächen in Akzentfarbe), Tabs und Aufklapper ohne JavaScript, Tabellen mit `caption` und `scope`, Kontraste nach
  WCAG AA (Statuskachel #5B6B61, Formkreis „U“ #487560, Eingabefelder #7A8A81). Geprüft mit axe-core (WCAG 2.1 AA und
  Best Practice) auf allen Seitenarten in beiden Sprachen, Desktop und Handy.

### 4.3 Einwilligung und Google Analytics 4 (seit 0.28)

Entwürfe Cookie_Hinweis und Cookie_Einstellungen (Design-Chat, Paket 25.11.2026); Entscheide Carsten 25./26.11.2026:
GA4 direkt ohne Tag Manager, Aufbewahrung 14 Monate (wie in der Datenschutzerklärung), keine Messung in der Vorschau,
Umsetzung genau nach den Entwürfen.

- **Grundsatz:** Vor der Zustimmung wird nichts von Google geladen und kein Analyse-Cookie gesetzt. Wer nicht antwortet,
  gilt als nicht zugestimmt; der Hinweis blockiert die Seite nicht.
- **Cookie-Hinweis:** in jeder Seite (ausser Cookie-Einstellungen) als verborgener Bereich (`role="region"`, Beschriftung
  „Cookie-Hinweis“ / „Cookie notice“) am unteren Rand, auf dem Handy volle Breite, sonst höchstens 560 px, links unten.
  Zwei gleich grosse Knöpfe „Ablehnen“ und „Zustimmen“ (48 px), kein Link. `site.js` zeigt ihn nur ohne gespeicherte
  Wahl; ohne Skript erscheint er nie (dann lädt auch nie etwas von Google). Solange er sichtbar ist, hat die Seite unten
  Platz, damit der Footer erreichbar bleibt.
- **Wahl:** eigenes Cookie `cookie_wahl` (`zugestimmt` / `abgelehnt`), 6 Monate (180 Tage), `SameSite=Lax`, `Secure`,
  Pfad `/` (Vorschau: `/vorschau/`). Danach wird erneut gefragt.
- **Cookie-Einstellungen** (`/de/cookie-einstellungen/`, `/en/cookie-settings/`): zeigt die gespeicherte Wahl (vom
  Server aus dem Cookie gelesen, nie zwischengespeichert), zwei Knöpfe mit `aria-pressed`, Meldung mit
  `aria-live="polite"`. Mit Skript gilt ein Klick sofort; ohne Skript schickt das Formular die Wahl an den Server
  (Set-Cookie, 303 zurück). `noindex,follow`, nicht in der Sitemap. Erreichbar über den Link in der
  Datenschutzerklärung (Abschnitt Google Analytics), nicht im Footer und nicht im Menü.
- **Google Analytics 4:** Mess-ID in `app/config/website.toml` (`ga4_mess_id`). Nur die öffentliche Website trägt sie
  (`data-ga` am `<body>`), die Vorschau nie. Nach Zustimmung lädt `site.js` `gtag.js` und sendet den Seitenaufruf.
  Ablehnen oder Widerruf: Messung sofort beendet (`ga-disable-…`), Cookies `_ga` und `_ga_*` gelöscht (im Browser und,
  ohne Skript, vom Server). Seit 0.32 drei eigene Ereignisse für das Besuchermonitoring (Abschnitt 13.2).
- **Sicherheitsrichtlinie (CSP):** nur mit Mess-ID zusätzlich `https://*.googletagmanager.com` (Skript, Bild) sowie
  `https://*.google-analytics.com` und `https://*.analytics.google.com` (Verbindung, Bild), wie von Google für GA4
  angegeben; kein `unsafe-inline`. Die Vorschau bleibt streng.
- **Einstellungen in GA4** (macht Carsten, passend zur Datenschutzerklärung): Aufbewahrung der Ereignisdaten 14 Monate,
  Google-Signale aus, personalisierte Werbung aus, Datenfreigabe an Google aus.
- **Tests:** `tests/test_einwilligung_028.py` (E1–E7), darunter ein Browser-Test mit Chromium (`tests/browser/
  einwilligung.js`): vor der Zustimmung keine Anfrage an Google, nach Zustimmung `gtag.js`, Widerruf löscht die
  Analyse-Cookies, ohne Skript kein Hinweis. Er läuft, wo Node mit Playwright vorhanden ist (auf GitHub übersprungen).

## 5. Seite Spieltag (Übergabe, Abschnitt 6)

### 5.1 Aufbau (seit 0.18 nach Entwurf 3d)
1. Kopf: Logo „Soccer Intelligence“, Navigation Spieltag · Methodik · Impressum.
2. Dunkler Kopfbereich: H1 „Alle Spiele im **Überblick**“ (Akzent), Text „Wähle deine Liga und sieh, bei welchen Partien die Zahlen aus der Reihe fallen.“, darunter die Liga-Auswahl: vier Kacheln mit „10. Spieltag“ bzw. Pausenname (A5); die gewählte in der Akzentfarbe. Seit 0.21.2 ohne „Aktueller Datenstand“ (steht in der Fusszeile) und mit niedrigerem Kopfbereich (bis 0.21.1: „Aktueller Datenstand: Mo 16.11.2026“, D1).
3. Titel = Liganame, Zusammenfassung „10. Spieltag · 20.11. – 22.11.2026 · 9 Partien · 2 mit Auffälligkeit · plus 1 Nachholspiel“ (je Tab eine eigene Zeile).
4. Bei englischer Woche Tabs „10. Spieltag · ab 20.11.“ / „11. Spieltag · ab 24.11.“ (Standard: der frühere; ohne JavaScript stehen beide untereinander).
5. Legende Stark · Leicht · Ohne Auffälligkeit, „Wie lese ich das?“ (aufklappbar, Texte Übergabe 6.3).
6. Ohne jede Abweichung der Hinweis „Bei diesem Spieltag weicht kein Wert deutlich vom Ligaschnitt ab.“
7. Partien als Kacheln im Raster (Computer zwei Spalten, Handy eine), Fusszeile.

### 5.2 Welche Spiele (gleiche Regeln wie Dashboard, `07`, Abschnitt 4)
- Tabs = die Spieltage, die das Dashboard ohne Auswahl als Abschnitte zeigt (anstehender Spieltag, weitere Spieltage, die heute bis heute + 5 beginnen; bis 0.21 heute + 6).
- Je Tab: alle Spiele des Spieltags (auch gespielte und solche mit Status, F5), dazu Nachhol- und vorgezogene Spiele der nächsten 7 Tage, die in den Zeitraum des Tabs fallen (sonst im ersten Tab, F4).
- Pausen (F7): Ist kein Spieltag in höchstens 14 Tagen, ersetzt eine Pausen-Karte die Liste (Spielpause, Winterpause, Sommerpause, Saisonstart). Datenstand über 48 Stunden (seit 0.20; bis 0.19.1: 3 Tage): gelbe Warnbox, Liste bleibt.

### 5.3 Einstufung je Partie (Codes in Klammern)
Reihenfolge der Prüfung (seit 0.20, Entscheidungsprotokoll 19.11.2026 Nr. 1): **Status > gespielt > Werte ab > zu wenig Daten > Stufe** (bis 0.19.1: Status > gespielt > nicht gewertet > Stufe).

| Art | Wann |
|---|---|
| Status (`status`) | Spielplan-Status verschoben, abgesagt, abgebrochen, ausgesetzt, gewertet (gewertet nur für nie gespielte Spiele, `07`, 4.9) |
| Gespielt (`gespielt`) | Ergebnis in der Datenbank, oder ab Anpfiff + 2 Stunden (ohne Anstosszeit ab Mitternacht) mit Chip „Gespielt“ (seit 0.20; bis 0.19.1 ab dem Anstoss „Ergebnis folgt“) |
| Werte ab (`werte_ab`, seit 0.20) | vor dem Anstoss, ein Team hat sein vorheriges Ligaspiel noch nicht gespielt bzw. das Ergebnis fehlt: Chip „Werte ab 5.12.“ bzw. „Werte folgen“ |
| Zu wenig Daten (`zu_wenig_daten`, bis 0.19.1 `nicht_gewertet`) | alle 8 Kennzahlen vorläufig (F2) oder keine Werte |
| Stark / Mittel / Gering (`stark`, `mittel`, `gering`, seit 0.20; 0.19: `hoch`/`mittel`/`gering`) | mindestens eine nicht vorläufige Kennzahl ist auffällig; Art = höchste Signalqualität (Regelwerk 2.2). Bis 0.18: Stark (`stark`) / Leicht (`leicht`) als Grösse der Abweichung |
| Ohne Auffälligkeit (`ohne`) | sonst |

Stufen kommen aus `schwellen.toml` über den Rechenkern (Übergabe 4.1, keine festen 20/35). Vorläufige Kennzahlen zählen für die Stufe nicht.

### 5.4 Sortierung und Zählung
- Seit 0.18 wie im Entwurf 3d (Skript `renderVals`): Stark (nach grösster Abweichung) → Leicht (nach grösster Abweichung) → Ohne Auffälligkeit → alle übrigen (Nicht gewertet, Status, Gespielt) als **eine** Gruppe nach Anstoss.
- Nachhol- und vorgezogene Spiele werden mitsortiert (wie im Entwurf); in 0.17 standen sie als Gruppe am Ende (Annahme A2, ersetzt).
- Zählform seit 0.20 (Template-Briefing 3.3): „9 Spiele“, „9 Spiele + 1 Nachholspiel“, „8 Spiele + 2 Nachholspiele“, nur Sonderspiele „1 Nachholspiel“ bzw. „1 Spiel vorgezogen“, danach „· 4 auffällige Spiele“ (Sonderspiele eingeschlossen). Chips der Sonderspiele mit Nummer: „Nachholspiel · Spieltag 13“, „Vorgezogen · Spieltag 23“ (auch im Scoreboard und in der Kopfzeile des Rankings). Bis 0.19.1: „Partien“, „mit Auffälligkeit“, „plus n Nachholspiel(e)“.

### 5.5 Kachel
Heim, „gegen“, Gast, Termin („Sa 14.11. · 15:30“, „Sa 14.11. · Zeit offen“, „Wochenende 06./07.02. · Termin offen“, bei Status „Termin offen“ bzw. Datum), bei gespielten Spielen das Ergebnis. Chips (Stufe, Nachholspiel/vorgezogen, Status, Ergebnis folgt), runder Pfeil zur Seite des Spiels. Farben, Ränder und Masse nach Entwurf 3d. Verschobene und abgesagte Spiele sind nicht verlinkt (F8).

### 5.6 Datensatz (Codes, Auszug)
```json
{"seite": "spieltag", "liga": "bundesliga", "jetzt": "2026-11-16T14:00", "stand": "2026-11-16T04:05", "veraltet": false,
 "zustand": "liste", "pause": null,
 "ligen": [{"liga": "bundesliga", "spieltag": 10, "pause": null}],
 "tabs": [{"saison": "2026/2027", "spieltag": 10, "von": "2026-11-20", "bis": "2026-11-22", "partien": 9,
           "auffaellig": 2, "sonderspiele": {"nachholspiel": 1, "vorgezogen": 0},
           "spiele": [{"id": 1388512, "heim": "Bayern München", "gast": "1. FC Köln", "datum": "2026-11-20",
                       "anstoss": "20:30", "termin": "bestaetigt", "art": "hoch", "status": null,
                       "ergebnis": null, "sonderspiel": null, "link": true,
                       "staerkste": {"kpi": "kpi03", "abweichung": 44.0}}]}]}
```

## 6. Zeitreise (nur Vorschau)

- `?datum=2026-10-03` oder `?datum=2026-10-03T16:00` auf jeder Seite der Vorschau; ohne Uhrzeit gilt 08:00. Alle Links tragen das Datum weiter. Eine Leiste oben zeigt den Zeitpunkt und erlaubt die Eingabe.
- Annahmen (Carsten, 16.11.2026): Der Import ist an diesem Tag um 04:00 gelaufen (kein „veraltet“, Datenstand = dieser Tag, vor 04:00 der Vortag). Ergebnisse gelten nur für Spiele **vor** dem Importtag; die KPI-Werte werden mit genau diesem Datenstand berechnet.
- Grenzen: Spielplan = der heutige (spätere Verschiebungen sind schon eingetragen). Zeitraum = laufende Saison und Vorsaison.
- Auf der öffentlichen Seite gibt es keine Zeitreise (seit 0.27 geprüft, Test W33: `?datum=` wird ohne Vorschau-Präfix nicht beachtet).

## 7. Matchdetail und Startseite (seit 0.18)

**Seit 0.20 Signalqualität `stark`/`mittel`/`gering`** (Chips „Signalqualität stark“ usw.; Werte unverändert). **Seit 0.19 (Prognosewert, Regelwerk 2.2):** Website-Daten tragen statt „stark/leicht“ den Prognosewert `hoch`/`mittel`/`gering` (Kacheln, Karten, Ranking, Chips „Prognosewert hoch“ usw.). Gestaltung bis zum Designentwurf der Website unverändert: hoch wie bisher „stark“ (dunkel), mittel und gering wie bisher „leicht“ (hell). Neuer Entwurf und Release B folgen.

### 7.1 Matchdetail (Entwurf 2i, ergänzend 2c; Übergabe Abschnitt 7)
**Jede Paarung des Spielplans hat eine eigene Seite** unter `/spiel/<Spiel-ID von API-Football>` – auch gespielte, Nachhol- und vorgezogene Spiele. Verlinkt sind sie von der Spieltag-Seite und vom Ranking der Startseite. Verschobene und abgesagte Spiele haben ebenfalls eine Seite (über die Adresse erreichbar), werden aber nicht verlinkt (F8). Programm: `app/website/spiel.py` (Datensatz), `vorlagen/spiel.html`.

1. Kopf rechts „Zurück zum Spieltag“ (statt Navigation).
2. Scoreboard: Liga · Spieltag, Termin (bzw. „Endstand 2 : 1“ / „Ergebnis folgt“, Q5) mit Chips Nachholspiel/vorgezogen/Status, beide Teams mit Formkurve „Letzte 5 Spiele“ (S/U/N, „–“ = noch kein Spiel, KPI 01) und Legende.
3. Kernaussage: grösste Auffälligkeit („+44,00 % · Über 2,5 Tore · Mehr als 2,5 Tore erwartet“); ohne Auffälligkeit „Keine statistischen Auffälligkeiten – Alle 8 Kennzahlen liegen im Normalbereich. Die größte Abweichung: …“; nicht gewertet „Nicht gewertet“; Status „Für dieses Spiel gibt es keine Werte.“
4. Hinweise: Nachholspiel („… wird am So 22.11. um 17:30 Uhr nachgeholt“), vorgezogen, gespielt („Die Werte wurden mit den Daten vor dem Spiel berechnet.“, Q5). Seit 0.20 mit dem Schnappschuss (`07`, 4.9): gespielte Spiele zeigen seine Werte; fehlt er „Werte nachträglich mit den Daten vor dem Spiel berechnet.“; weicht das Ergebnis vom zuerst übernommenen ab „Endstand: Ergebnis nachträglich korrigiert“. Bis Anpfiff + 2 Stunden steht der Termin (kein Live-Status), danach „Gespielt“ bzw. „Endstand 2 : 1“. Vor dem Anstoss ohne Werte: Scoreboard bleibt, statt der Kennzahlen „Werte ab Sa 05.12. – sobald beide Teams ihr vorheriges Ligaspiel gespielt haben.“ bzw. „Werte folgen, sobald das Ergebnis vom 28.11. übernommen ist.“ Ohne Auffälligkeit „Keine der {n} Kennzahlen überschreitet ihre Schwelle.“ mit n = bewertete Kennzahlen (n = 1: „Die einzige gewertete Kennzahl …“).
5. „Auffälligkeiten“: Karten je Kennzahl mit Stufe, nach Betrag der Abweichung sortiert; Balken (Länge = Betrag/2 % der Breite, höchstens 50 %, über 100 % gekappt mit Streifen, Übergabe 4.2); aufklappbar „Zahlen im Detail“: Erwartungswert, „Je Mannschaft · Mittelwert beider Teams“ (bei Gelben Karten „Heim + Gast“ mit zweiteiliger Leiste, Q1), Ligaschnitt bzw. „Vergleichswert (Marke)“ 2,50 bei KPI 03 (Q2), Abweichung mit Stufe, „Zuklappen“.
6. „Im Normalbereich“: übrige Kennzahlen als aufklappbare Zeilen, nach Betrag; eine einzelne vorläufige Kennzahl dort schraffiert mit „· nicht gewertet“ (Q4). Ist das ganze Spiel nicht gewertet: Hinweisbox und Überschrift „Kennzahlen“ (ohne Werte: eigener Text „Für dieses Spiel liegen noch keine Werte vor …“).
7. Status-Spiele (verschoben, abgesagt …): nur Scoreboard und Kernaussage, keine Kennzahlen (wie die graue Kachel, F5).
8. Seit 0.21.2: grüne Schaltfläche „Alle Spiele des Spieltags“, darunter der unterstrichene Textlink „Wie entstehen diese Werte?“ (Methodik); kein Zeitzonen-Hinweis auf der Spielseite.

**Seit 0.23 (Entwurf Spiel_P1 „2k final“, Beschlüsse Carsten 24.11.2026):** einheitliche Karten in vier Fällen –
**A** auffällig (Chip Signalqualität), **B** „Keine Auffälligkeit“, **C** „Nicht eingestuft ⓘ“ (Schaltfläche klappt
eine kurze Erklärung auf, ohne JavaScript immer sichtbar), **D** „Zu wenig Daten“ mit „Keine Bewertung möglich.“.
Gruppen „Auffälligkeiten“ und „Ohne Auffälligkeit“ (bei zu wenig Daten „Kennzahlen“; der Hinweis nennt die neue
Mannschaft). „Zahlen im Detail“ in vier Blöcken: letzte 10 Ligaspiele je Team (Gelbe Karten: Summe beider Teams, sonst
Mittelwert), Ligadurchschnitt pro Spiel bzw. Marke 2,5, Abweichung, **Grenzwert** = Vergleichswert × (1 ± Schwelle/100),
exakt gerechnet und kaufmännisch auf zwei Stellen, in der Richtung der Abweichung; ohne Schwelle in dieser Richtung
„in dieser Richtung keine Schwelle in der Liga“. Satz zur Schwelle mit ganzer Zahl („mehr als 35 % unter dem
Ligadurchschnitt“). Kurzaussagen je Kennzahl „Mehr/Weniger … erwartet“. Bei „Beide Teams treffen“ steht „(in %)“ in der
Kernaussage, bis 520 px ausgeblendet. Rechenlogik unverändert (Regelwerk, Abschnitt 8).

**Seit 0.25 – Auswertung nach dem Spiel** (Entwurf `Auswertung_D`, Design-Spezifikation Release_08 vom 25.11.2026,
Beschlüsse 35–52, Entscheide Carsten 25.11.2026): Sobald der **Endstand** vorliegt, zeigt dieselbe Adresse die Auswertung
statt der Erwartungsansicht. Scoreboard mit grossem Spielstand und „Halbzeit 1 : 0“ (ohne Formkurve und Kernaussage),
ein Hinweisfeld (gespielt, nachträglich berechnet, korrigiert, Statistik fehlt, ohne Erwartungswerte, zu wenig Daten,
Nachholspiel), Tabelle „Erwartet und tatsächlich“ (echte `<table>` mit Rollen; Gruppen „Auffälligkeiten“ und „Ohne
Auffälligkeit“ bzw. „Kennzahlen“; Spalten Ligadurchschnitt · Erwartungswert · Tatsächlich; ab 700 px Chips, darunter
Symbol + Text und graue Zeile; bis 360 px kleinere Spaltenköpfe), Box „Statistisch auffällig ab“ (Knopf mit
`aria-expanded`, geschlossen; Grenzwert in Richtung der Abweichung, „nicht definiert“, bei „Über 2,5 Tore“ ohne Schwelle
„keine Schwelle“). **Bestätigt** nach Regelwerk 11.1 (Vergleich mit dem Ligadurchschnitt vor dem Spiel, strikt;
„Über 2,5 Tore“ mindestens 3 / höchstens 2; „Beide Teams treffen“ Ja/Nein; fehlt der Wert: „Bewertung folgt“), nur Fall A.
Erwartungswerte aus dem Schnappschuss, tatsächliche Werte immer aktuell; der Import hält die zuerst bekannten Ist-Werte
fest (`<API-ID>.ist.json`), weicht ein Wert später ab, steht „Ergebnis oder Statistik nachträglich korrigiert“.
Description „{Heim} – {Gast} ({Liga}, {Spieltag}, {Datum}): Endstand 2 : 1. Unsere Erwartungswerte im Vergleich …“.
Spielseite vor dem Spiel (Release_08, Abschnitt 9): „Statistisch auffällig ab“, „nicht definiert“, graue Regelzeile statt
Erklärsätzen, Fall C ohne ⓘ mit Satz „Diese Abweichung ist in der {Liga} kein verlässlicher Hinweis …“ (Liga als Feld je
Liga und Sprache, DE „in der La Liga“), Legende „Keine Auffälligkeit / Nicht eingestuft“, „Erwarteter Anteil“,
„Beide Teams treffen“ ohne Nachkommastellen (Grenzwert weiter zwei Stellen). **Spieltag-Seite** (Release_08, 16): gespielte
Kachel mit Meta-Zeile, Toren je Team, Bilanz („2 von 3 bestätigt“, alle bestätigt grün mit ✓, „Keine Auffälligkeiten“,
fehlt ein Wert „Bewertung folgt“, ohne Endstand „Endstand folgt“), gespielte Spiele am Ende; die Kopfzeile zählt alle Spiele
mit Auffälligkeit, auch gespielte; Legende „Gespielte Spiele“. Archiv unverändert (nächstes Release).

**Seit 0.26 (Design 550, Beschlüsse 53–58, Entscheide Carsten 25.11.2026):** Spieltag-Seite mit Link „Frühere Spieltage
ansehen“ zur Archivseite des Spieltags vor dem ersten Tab (am 1. Spieltag kein Link); Archivseiten zeigen gespielte Spiele
mit der neuen Kachel (Tore, Bilanz), nur Pfeile zum Blättern. Auswertung: Hinweisfeld nur bei Ausnahmen („Hinweis:“,
„Nachholspiel:“), zwei getrennte Tabellen, Zeile „Kein Ligadurchschnitt – feste Marke 2,5.“, Regelzeile „… über der Marke
2,5“. Spielseite: „kein verlässlicher Hinweis für kommende Spiele“, Chips immer rechtsbündig, lange Teamnamen umbrechen
nur zwischen Wörtern bzw. mit Trennstrich. Betreiberangaben mit `tools/impressum_einrichten.sh` (nur `.env`).

**Seit 0.31 (Release_17 und Release_19, Design 582, Entscheide Carsten 26.11.2026):** Archivseite eines Spieltags, auf der
**alle Partien gespielt** sind: ohne Legende der Signalqualität, ohne „Wie lese ich das?“ und ohne „· n auffällig“ in der
Zeile unter dem Kopf (`abgeschlossen` in `archiv_daten`). Steht noch eine Partie aus (laufender Spieltag unter der
Archivadresse, verschobenes Spiel), bleibt die Seite wie bisher; die aktuelle Spieltag-Seite ist nicht betroffen. Titel,
Description und Sitemap unverändert. Spielseite nach dem Spiel, „Wie lese ich das?“: fünf Einträge (Ligadurchschnitt /
Vergleichswert, Erwartungswert, Tatsächlich, Signalqualität, Bestätigt) und ein Schlusssatz zu „Über 2,5 Tore“ und „Beide
Teams treffen“, mit drei Korrekturen gegenüber Release_19: „letzten 10 Ligaspielen jeder Mannschaft“ (wie Methodik D1),
englisch „similar standout statistics … (high, medium or low)“ (Release_14), „in die erwartete Richtung vom
Ligadurchschnitt aus“. Die Regel „Bestätigt“ (Regelwerk 11.1) ändert sich nicht. Tests D und E in
`tests/test_release_031.py`.

Werte unverändert aus dem Rechenkern (F6): Erwartungswert = `hauptwert`, Teamwerte = `heim`/`auswaerts`, Ligaschnitt = `referenz`, Abweichung = `abweichung` (gerundet), Stufe aus `schwellen.toml`; KPI 08 in Prozent.

### 7.2 Startseite (Entwurf 1d, ergänzend 1b; Übergabe Abschnitt 5)
Programm: `app/website/start.py` (Datensatz), `vorlagen/start.html`.

1. Kopfbereich „Fußballspiele **durchleuchtet.**“ mit Knöpfen „Auffällige Spiele“ und „So funktioniert’s“.
2. **„Die auffälligsten Spiele“** = genau die Top Anomalien des Dashboards (F6): je Liga der zeitlich nächste Block (`core/anzeige.top_block`), nur Spiele mit Werten (`values_from`, nie „Werte ab“); seit 0.20 bleiben gespielte Spiele mit den Werten ihres Schnappschusses auf ihrem Platz, ausgegraut mit „Gespielt“ bzw. „Endstand 2 : 1“, es rückt keines nach (bis 0.19.1: nur Spiele vor dem Anpfiff); Auswahl und Rangfolge nach Regelwerk 2.6 (`core/top.select_top`, seit 0.19: Prognosewert hoch vor mittel vor gering, dann grösster Betrag, früheres Datum, Ligareihenfolge; Liga-Mix höchstens 2 je Liga, seit 0.36 auch höchstens 2 je Kennzahl mit Ersatz nur „stark“; höchstens 4, einer je Spiel; vorläufige Werte und verschobene Spiele nie). Je Zeile: Rang, „Bundesliga · Spieltag 10“, Paarung, Termin, Pfeil, Abweichung, Stufe, Kennzahl, Balken; Link zum Matchdetail.
3. Zustände statt der Liste (Pausenkarte): **Keine Abweichungen** (eine Liga spielt, aber ohne Auffälligkeit) · **Spielpause** / **Winterpause** (keine Liga in den nächsten 14 Tagen; Winterpause, wenn Weihnachten in der Lücke liegt) · **Saisonstart** (alle nächsten Spieltage gehören zu einer neuen Saison) · **Sommerpause** („Die Saison ist beendet“, kein angesetztes Spiel) · **Nächster Spieltag** ohne Pausennamen bei veraltetem Datenstand (S9). Massgebend ist der früheste nächste Spieltag aller Ligen; der Knopf führt zu dessen Liga. Tage-Zähler (Q7) bei Spiel-, Winterpause, Saisonstart und veraltetem Stand. Fehler in den Daten: Hinweis „Daten werden geprüft“.
4. Warnbox bei veraltetem Datenstand (über 48 Stunden seit 0.20, bis 0.19.1 über 3 Tage, F7); bis 0.21.2 darunter „Aktueller Datenstand: …“ (D1), seit 0.22 nur noch in der Fusszeile (Wunsch Carsten 20.11.2026).
5. „Deine Liga. Dein Spieltag.“ (vier Liga-Knöpfe), „So funktioniert’s“ (drei Spalten), Band „Bereit für den Spieltag?“, Block „Von einem Fußballfan gebaut“ mit Foto (Q6) oder Platzhalter, SEO-Text „Was ist Soccer Intelligence?“.

**Foto (Q6):** Datei `portrait.jpg` im Ordner `/docker/football-dashboard/website-bilder/` auf dem Server (quadratisch, mindestens 230 × 230 Pixel, JPEG). Der Ordner ist nur lesend im Container `soccer-vorschau` eingebunden (`/bilder`), steht in `.gitignore` und kommt nie ins Programm-Abbild (Dockerfile kopiert nur `app/`). Ein neues Foto wirkt sofort (kein Neustart nötig; Browser-Zwischenspeicher bis 1 Stunde).

### 7.3 Inhaltsseiten, Archiv und Fehlerseite (seit 0.21)

**Seit 0.21.1 (Entwurfsrunde 20.11.2026, Entwürfe vom 20.11.):** Signalqualität in kräftigeren Grüntönen (Chip stark
#C8DECE/#2F4A3C/#8FB59D, Balken #3E6B53/#A3BFAD; mittel #DAEADF/#3E5247/#A9C8B3, #5F8C72/#B5CFBE; gering
#EAF2EC/#5B6B61/#BFD5C6, #7BA38A/#C8DACE; Kacheln stark #D6E8DB mit Streifen #4F8268, mittel #E5F0E7/#7BA38A,
gering #F3F8F4/#A3BFAD). Spielseite ohne „Weitere Spiele dieses Spieltags“; „Alle Spiele des Spieltags“ ist Textlink,
„Wie entstehen diese Werte?“ die Schaltfläche. Spieltag: SEO-Satz „Wir bieten transparente …“ entfällt. Methodik:
Einstieg als drei Karten (Ebene, Titel, eine Zeile); mit Skript blendet die Wahl tiefere Ebenen aus (Start: Ebene aus
der Adresse, sonst 1), ohne Skript ist alles sichtbar; Weiter-Schaltflächen je Ebene (höchstens 300 px, Rundung 28 px);
Ligen-Tabellen bis 520 px ohne Mindestbreite (kein Scrollbalken von 320 bis 412 px, bis 340 px ohne Balkensymbol).
Mobil bis 520 px: Navigation und Sprachmenü einzeilig, bis 440 px Sprachknopf „DE“/„EN“; Footer bis 640 px mit 14 px
Abstand; SEO-Box der Startseite höchstens 816 px breit.

**Seit 0.21.2 (zweite Lieferung der Entwürfe vom 20.11., Entscheidungsprotokoll Beschluss 13):** Spielseite mit
grüner Schaltfläche „Alle Spiele des Spieltags“ und darunter dem Textlink „Wie entstehen diese Werte?“ (Rollen
gegenüber 0.21.1 wieder getauscht), ohne Zeitzonen-Hinweis. Spieltag: Kopfbereich ohne „Aktueller Datenstand“ und
niedriger (oben 12–24 px, unten 18–28 px). Startseite: SEO-Box als eigener Block nach „Von einem Fußballfan gebaut“;
in der Ranking-Karte bleibt der Signalqualität-Chip neben der Kennzahl, ein langer Name bricht um. Methodik:
Schaltfläche „Weiter mit Zahlen: Ein Spiel durchgerechnet“ (EN „Continue with numbers: a worked example“) auf dem
Computer einzeilig, bis 520 px höchstens 300 px breit mit festem Umbruch nach dem Doppelpunkt.

- **Startseite, Spieltag, Spielseite** nach den Entwürfen P1 vom 19.11.2026 (Main_P1, Spieltag_P1, Spiel_P1): Ranking als
  Karten mit Signalqualität (drei Balken), Kacheln je Stufe (stark/mittel/gering mit farbigem Streifen), Legende mit
  „Wie lese ich das?“, Zeitzonen-Hinweis, „Weitere Spiele dieses Spieltags“ auf der Spielseite; Endstand auf Kacheln und
  im Ranking kompakt „Gespielt · 2:1“, auf der Spielseite „Endstand 2 : 1“. Seit 0.23 im Ranking der Startseite „Endstand“ mit weisser Marke „2 : 1“ (vor dem Ergebnis weiter „Gespielt“), Karte hellgrau; auf der Spieltag-Seite steht die Legende in jedem Reiter nach der Zusammenfassung, vor den Kacheln; Methodik-Spalte „Schwelle (vom Ligadurchschnitt)“; Kopf bis 520 px mit der Sprachwahl rechts (Entscheide Carsten 24.11.2026).
- **Methodik** (Entwurf Methodik_10): drei Ebenen mit Sprungmarken (`#ebene1` bis `#ebene3`), ohne JavaScript alle
  sichtbar. Zahlen aus `schwellen.toml`: Saisons, bewährte Kombinationen (von 8 Kennzahlen × 4 Ligen × 2 Richtungen),
  Aufteilung stark/mittel/gering, Tabelle je Liga (Kennzahl, Richtung, Schwelle, Signalqualität) und Übersicht. Das
  Rechenbeispiel (Bayern – Stuttgart, 30. Spieltag 2025/26) ist fester Text; ein Test prüft seine Zahlen gegen die
  Schwellendatei. Excel-Datei mit allen Zahlen je Liga, Kennzahl und Richtung (Spiele, Trefferquote, Vergleichswert,
  Mehrwert, Spanne, Saisons mit Vorteil) und einem Blatt „Grundlage“, beim Aufruf aus der Schwellendatei erzeugt.
- **Glossar** (ohne Entwurf, im Stil der Methodik): Grundbegriffe, Kennzahlen, Spielstatus, Datenstand und Zeiten;
  Begriffe nach dem Glossar (Release-Fassung 19.11.2026). Text freigegeben von Carsten am 20.11.2026. Seit 0.39
  (Auftrag Carsten 13.12.2026) stehen die Begriffe je Bereich alphabetisch, je Sprache nach dem angezeigten Namen
  (Umlaute wie der Grundbuchstabe, Ä = A, Ü = U; Test G1 prüft das auch für neue Begriffe).
- **Release_24 (0.39, Entscheide Carsten 13.12.2026):** Englisch „flag“ statt „highlight“ für markierte
  Auffälligkeiten (bleibt: „Highlighted tiles“ und markierte Formularfelder); Methodik spricht von „Abweichungen“ statt
  „Kombinationen“; Beispiel der Schwellen mit „mehr als“ (auffällig erst strikt über der Schwelle).
- **Release_26 (0.42, Auftrag Carsten 17.12.2026):** Methodik, Ebene 1, „Wann gilt ein Wert als auffällig?“: der
  zweite Satz des ersten Absatzes entfällt (DE „Diese hängen davon ab, …“, EN „They depend on …“). Der Absatz endet mit
  „… eigene Schwellen festgelegt.“ bzw. „… separate thresholds for each statistic.“ Damit entfällt auch der offene
  Punkt aus Release_24 zum Zusatz „in welcher Liga“ (er stand bereits im entfernten Satz).
- **Kontakt** (Entwurf Kontakt): Formular mit Pflichtfeldern, Sicherheitsfrage und verstecktem Feld. **Seit 0.23 aktiv** (Versand über `info@`, Prüfung auf dem Server mit Fehlern je Feld, wechselnde Rechenaufgabe mit Prüfsumme, höchstens 3 Nachrichten pro Stunde, keine Speicherung; Spezifikation `09_Betrieb_EMail.md`, Abschnitt 6). Ohne eingerichteten Versand bleibt die Schaltfläche gesperrt.
- **Impressum, Datenschutz** (Entwürfe): Betreiberangaben nur aus `.env` auf dem Server (`SI_IMPRESSUM_NAME`,
  `SI_IMPRESSUM_ADRESSE` mit „|“ getrennt, `SI_KONTAKT_EMAIL`); fehlen sie, steht ein Platzhalter. Juristische Prüfung
  vor dem Livegang offen.
- **Archivseite je Spieltag** (ohne Entwurf, aus der Spieltag-Seite abgeleitet): Kopf „<Liga> · Spieltag <nr> · Saison
  <saison>“, Pfeile zum vorherigen und nächsten Spieltag (der aktuelle führt auf die Spieltag-Seite; seit 0.40.1 auch
  der Pfeil zurück, wenn der vorherige Spieltag noch nicht begonnen hat – dieser hat dann ein vorgezogenes Spiel, und die
  Archivseite des vorherigen gäbe 404; Befund des SEO-Agenten, LaLiga Spieltag 22/23), Kacheln mit
  Endstand und Signalqualität der Werte vor dem Spiel; „Zurück“ der Spielseite führt bei gespielten Spielen hierher.
- **Seite nicht gefunden** (Entwurf Fehler_404): drei Schaltflächen (Startseite, Spieltag, Methodik), 404, noindex.

## 8. Testfälle (seit Version 0.17, `tests/test_website.py`)

| Nr. | Situation | Erwartet |
|---|---|---|
| W1 | Formate | „Sa 21.11.“, „+47,36 %“, „−22,07 %“ (U+2212), „0,00 %“ ohne Vorzeichen, „2 : 1“, Zeitraum über den Jahreswechsel |
| W2 | Einstufung | Status vor gespielt vor nicht gewertet vor Stufe; vorläufige Kennzahlen zählen nicht; seit 0.19 Prognosewert hoch vor mittel vor gering; seit 0.20 Status vor gespielt (ab Anpfiff + 2 h) vor Werte ab vor zu wenig Daten vor Signalqualität stark/mittel/gering |
| W3 | Sortierung | seit 0.18: Stark → Leicht → Ohne → übrige (Nicht gewertet, Status, Gespielt) nach Anstoss; innerhalb Stark/Leicht nach Betrag; Sonderspiele mitsortiert |
| W4 | Zählung | Partien ohne Sonderspiele; „mit Auffälligkeit“ mit Sonderspielen; „keine mit Auffälligkeit“ |
| W5 | Nachholspiel | im Tab, in dessen Zeitraum es fällt, sonst im ersten; mitsortiert (seit 0.18); Chip |
| W6 | Englische Woche | zwei Tabs mit eigener Zählung; Standard der frühere |
| W7 | Pausen | Spielpause, Winterpause, Sommerpause, Saisonstart als Karte statt Liste; ab 14 Tagen Liste |
| W8 | Datenstand | Warnbox ab 4 Tagen, Liste bleibt; Datum = letzter erfolgreicher Lauf |
| W9 | Zeitreise | Datum aus der Adresse, Ergebnisse und Werte nur vor dem Importtag, Links tragen das Datum |
| W10 | Texte | jeder Schlüssel der Vorlagen in `de.json`; ß-Schreibweise; alle Texte maskiert |
| W11 | Vorschau-Dienst | Adressen (Startseite, Matchdetail, JSON), Weiterleitung, 404, ungültiges Datum, Dateien nur aus dem eigenen Ordner, Kopfzeilen; Foto nur aus `website-bilder/`, sonst Platzhalter; Vorladen bricht nie ab |
| W12 | Container | Router nur unter `/vorschau`, mit Passwortabfrage, noindex, Anfragebremse; nur lesend |
| W13 | Echte Daten | alle vier Ligen an mehreren Tagen (wie A27) ohne Fehler; mit echten Dateien auch Startseite und Matchdetail jeder verlinkten Paarung |
| W14 | Matchdetail | Q1 (Summe nur Gelbe Karten, sonst Mittelwert), Q2 (Marke 2,50), Q4 (einzelne vorläufige Kennzahl unter Normalbereich), Q5 (Endstand, Ergebnis folgt, Hinweis), nicht gewertet mit/ohne Werte, Status ohne Kennzahlen, Nachholspiel-Hinweis, Formkurve, Balken und Zahlen; **jede Paarung eines Spieltags und der ganzen Saison hat eine eigene Seite** (echte Saisonlisten); seit 0.20: Schnappschuss, nachträglich, korrigiert, „Werte ab“ auf der Seite, bis Anpfiff + 2 h normal |
| W15 | Startseite | Ranking wie Dashboard (Prognosewert, Betrag, Liga-Mix, seit 0.36 Wetttyp-Mix, höchstens 4, einer je Spiel, ohne vorläufige und verschobene, nur vor dem Anpfiff); Zustände Spielpause, Winterpause, Sommerpause, Saisonstart, unbekannt (veraltet), keine, gesperrt; Tage-Zähler; seit 0.20 gespielte bleiben ausgegraut (kein Nachrücken), Endstand |
| W16 | Sicherheit | keine Inline-Stile und -Skripte (Content-Security-Policy; JSON-LD ist Daten), jede Balkenbreite hat eine CSS-Klasse |
| W17 | Adressen (0.21, `tests/test_website_021.py`) | Slugs, Pfade je Sprache, Erkennen mit 200/301/302/404, Sprachwechsel auf dieselbe Seite, alte Saisons 404 |
| W18 | Archiv | Kopf, Endstand „Gespielt · 2:1“, Pfeile, nicht begonnener Spieltag 404, „Zurück“ der Spielseite ins Archiv; seit 0.40.1 Pfeil zurück bei vorgezogenem Spiel auf die Spieltag-Seite (`tests/test_release_0401.py`, F1–F3 mit Fenster und Sitemap-Speicher) |
| W19 | Indexierung, Sitemap | Index-Regeln (Livegang, Fenster, Status, Werte ab, bewertete Kennzahl, Saison), robots.txt, Sitemap-Index, hreflang je Eintrag, vor dem Livegang leer |
| W20 | Kopfbereich | canonical, hreflang, og:locale, Title; JSON-LD lesbar; 404 ohne canonical; Description höchstens 155 Zeichen ohne Wett-Wörter (Fehler gefunden: „Zu wenig Daten“ und Status wurden nicht gekürzt) |
| W21 | Englisch | gleiche Schlüssel und Platzhalter in `de.json` und `en.json`, Formate, Anzeigenamen mit Rückfall auf die Datenquelle |
| W22 | Caching, 503 | Kopfzeilen je Antwort, Icons, 503 mit Retry-After, Vorschaubild 1200 × 630 |
| W23 | Ohne JavaScript | Sprungliste, Tab-Überschriften, Tab-Leiste versteckt; Kachelklassen und Signalqualität-Chips |
| W24 | Methodik | Zahlen aus der Schwellendatei, Rechenbeispiel passt zur Schwellendatei, Excel-Download (Spalten, Zeilen, Zahlen) |
| W25 | Inhaltsseiten | je Seite ein H1, Sprache, keine Inline-Stile, eindeutige IDs, Sprungmarken vorhanden; Betreiberangaben nur aus der Server-Konfiguration; keine privaten E-Mail-Adressen im Code |
| W26 | Endstand | kompakt auf Kacheln, lang auf der Spielseite |
| W27 | Entwurfsrunde 20.11. (0.21.1) | Spielseite ohne „Weitere Spiele“, Spieltag ohne SEO-Satz, Methodik mit drei Karten und Ebenen, Farben, Sprachknopf mobil |
| W28 | Entwürfe 20.11., zweite Lieferung (0.21.2) | Spielseite Schaltfläche/Textlink und kein Zeitzonen-Hinweis; Spieltag-Kopf ohne Datenstand; SEO-Box eigener Block; Chip neben Kennzahl; Weiter-Schaltfläche mit Umbruch nur mobil |
| W29 | Wünsche 20.11. (0.22) | Startseite ohne „Aktueller Datenstand“; Athletic Club heisst „Athletic Bilbao“ (DE/EN), Adresse bleibt `athletic-club` |
| W33 | Livegang (0.27) | ohne Präfix: `/` leitet auf `/de/`, Seiten ohne `noindex`, Browser-Zwischenspeicher 5 Minuten, keine Zeitreise; W19 mit `index_ab` 26.11.2026 und Archiv der laufenden Saison |
| – | Browser (vor dem Release, nicht automatisch) | axe-core 4.10 auf allen Seitenarten DE/EN, 1280 und 390 px: keine Verstösse; 360 px ohne Querscrollen; Sprachmenü (Escape, Klick daneben), Tabs mit und ohne JavaScript, Download |

## 9. Annahmen (bitte in der Vorschau prüfen)

| Nr. | Annahme | Grund |
|---|---|---|
| A1 | ~~Spieltag-Kachel und Liste im Stil der Startseite~~ – **erledigt mit 0.18**: genau nach Entwurf 3d | Entwurf `Spieltag_P1` war in 0.17 nicht angekommen |
| A2 | ~~Nachhol- und vorgezogene Spiele als eigene Gruppe am Ende~~ – **ersetzt mit 0.18**: mitsortiert wie im Entwurf 3d (Abschnitt 5.4) | Entwurf 3d sortiert alle Spiele gemeinsam |
| A3 | Status „gewertet“ (am grünen Tisch) bekommt den Chip „Am grünen Tisch gewertet“, damit er nicht mit „Nicht gewertet“ verwechselt wird | Begriffe sonst gleich |
| A4 | ~~„Ergebnis folgt“ als Chip, solange das Ergebnis nach dem Anstoss noch nicht übernommen ist~~ – entfällt seit 0.20 (Entscheidung Carsten 19.11.2026): ab Anpfiff + 2 Stunden „Gespielt“ | Übergabe nennt nur „Ergebnis“ |
| A5 | Liga-Kachel zeigt in einer Pause den Pausennamen statt der Spieltagsnummer | Übergabe nennt nur „24. Spieltag“ |
| A6 | Bei veraltetem Datenstand ohne anstehenden Spieltag: Warnbox und Karte „Nächster Spieltag am …“ ohne Pausennamen | S9: keine Pausenhinweise bei veraltetem Stand |
| A7 | Die Pausen-Karte der Spieltag-Seite hat keinen Tage-Zähler (nur die Startseite, Q7) | Übergabe 6.4; Entwurf 3d bestätigt |
| A8 | Navigation zu Methodik und Impressum zeigt bis zur Umsetzung „Diese Seite folgt später.“ | Seiten noch nicht im Umfang |
| A9 | Vorschau-Leiste oben (Zeitpunkt, Eingabe, seit 0.21 Index-Status) nur in der Vorschau, nicht Teil der Website | wie die Prototyp-Leiste des Entwurfs |
| A10 | Methodik: Die Angabe „Auffällige Spiele je Spieltag“ (Entwurf: z. B. Bundesliga stark 1,4 · mittel 1,9 · gering 1,4) fehlt vorerst; die Übersicht zeigt Anzahl der Schwellen je Stufe | Zahlen stehen nicht in `schwellen.toml`; **Entscheid Carsten 20.11.2026: weglassen** |
| A11 | Methodik: Ebenen als Sprungmarken, alle Ebenen immer sichtbar (der Entwurf blendet tiefere Ebenen erst nach Wahl ein) | alles im HTML (Beschluss Thema 4), ohne JavaScript nutzbar |
| A12 | Vorschaubild `og-image.png` sprachneutral: Logo, „Soccer Intelligence“ und die vier Ligen | ein Bild für beide Sprachen |
| A13 | Glossar und Archivseite: Texte von Claude vorgeschlagen, **freigegeben von Carsten am 20.11.2026** | Beschluss 19.11.2026: ohne Entwurf |
| A14 | Ranking der Startseite: gespieltes Spiel zeigt „Gespielt · 2:1“ wie die Kachel | Glossar Abschnitt 19 |
| A15 | Methodik Ebene 3: Chip DE „Ebene 3 · Für Statistik-Fans“ (EN „Level 3 · Full details“); Auswahlkarte „Alles im Detail“ | Beschluss Carsten 20.11.2026 |
| A16 | Glossar-Link im Footer als fünfter Link nach „Methodik“ | Beschluss Carsten 20.11.2026 |

## 10. Offene Punkte

- **Beschluss Carsten 19.11.2026, bestätigt 20.11.2026: Englischer Match-Title mit „vs“** (Glossar): „{Home} vs {Away} · {League}, Matchday {n} {Season} | Soccer Intelligence“; Deutsch mit Gedankenstrich. Anzeigenamen je Sprache aus einer Namenstabelle (Glossar Abschnitt 11), Slug weiter aus dem Namen der Datenquelle (0.21). **Releaseplan** 0.20 / 0.21 / 0.22 / 1.0 freigegeben (`01`, Abschnitt 0); Spezifikation der E-Mail-Alarme offen, vor Beginn von 0.22.
- **SEO-Check, Beschlüsse Carsten 19.11.2026:**
  - *0.21* Kein `eventStatus` (z. B. verschoben): solche Seiten sind `noindex` und haben kein `SportsEvent`; Nachholspiele
    mit Werten tragen nur das neue `startDate`.
  - *0.21* Keine Event-Rich-Results angestrebt: `SportsEvent` als reine Auszeichnung, ohne Ort.
  - *0.20* Impressum und Datenschutz `index` und in der Sitemap (Cookie-Einstellungen bleiben `noindex`).
  - *0.20* H1 der Spielseite visuell versteckt („nur für Screenreader und Suchmaschinen“, gleicher Text wie das
    Scoreboard; CSS-Klasse für Screenreader, nicht `display:none`).
  - *0.20* Benannte Stufen in SEO-Texten gross wie im Glossar („High signal quality“ bzw. „Signalqualität stark“).
  - *0.20* Startseiten-Text „Die interessantesten Abweichungen und Prognosen des kommenden Spieltags.“ bleibt (Carsten).
  - *0.20* **Title der Spielseite mit Spieltag und Saison** (eindeutig auch über Saisons und Wiederholungsspiele):
    „{Heim} – {Gast} · {Liga}, {n}. Spieltag {Saison} | Soccer Intelligence“ bzw. „{Home} – {Away} · {League}, Matchday {n}
    {Season} | Soccer Intelligence“, z. B. „VfB Stuttgart – Bayern München · Bundesliga, 13. Spieltag 2025/26 | Soccer
    Intelligence“.
- **Beschlüsse Carsten 19.11.2026 (Themen 1–7, neun Fragen):**
  - *0.20* **Kachel Sonderspiel:** „Nachholspiel · Spieltag 13“ / „Rescheduled · Matchday 13“, „Vorgezogen · Spieltag 23“ /
    „Brought forward · Matchday 23“.
  - *0.20* **Zählform** im Tab nur mit Sonderspielen: „1 Nachholspiel“ / „1 rescheduled match“ (Mehrzahl entsprechend).
  - *0.20* **Am grünen Tisch:** Status nur bei nie gespielten Spielen; gespielte, später umgewertete Spiele bleiben normal
    gespielt mit Ergebnis auf dem Platz. Absicherung: Meldet die API für ein Spiel mit Ergebnis in der Datenbank `AWD`,
    wird „gewertet“ für die Anzeige ignoriert und intern gemeldet.
  - *0.20* **Tabs ohne JavaScript:** alle Tabs untereinander mit Überschrift und Sprungliste (Anker); das Skript schaltet
    die Tab-Ansicht erst ein, wenn es läuft. Aufklapper mit `<details>`.
  - *0.20* **Caching:** Daten und Berechnungen im Speicher bis zur nächsten Dateiänderung; HTML bei jedem Aufruf gebaut, mit
    `Cache-Control: max-age=300`; 503 mit `no-store`; CSS, JS, Schriften 30 Tage (Versionsnummer `?v=`). Kein statischer
    Export.
  - *bereits umgesetzt (0.17)* **Schriften** selbst gehostet (Outfit, Inter, variable WOFF2, `font-display: swap`, OFL);
    keine Google-Fonts-Links aus den Entwürfen.
  - *0.21* **Kontaktformular:** Versand per E-Mail über das Hostinger-Postfach (Zugang in `.env`), `Reply-To` = Absender,
    keine Speicherung; Pflichtfelder E-Mail, Nachricht, Einverständnis, Sicherheitsfrage; Prüfung auf dem Server;
    verstecktes Feld; höchstens 3 Nachrichten pro Stunde und Besucher (IP nur kurz im Speicher); Inhalt nie in Protokollen;
    funktioniert ohne JavaScript; Fehlertext „Deine Nachricht konnte nicht gesendet werden. Bitte versuche es in ein paar
    Minuten noch einmal.“ / „Your message could not be sent. Please try again in a few minutes.“ plus Feldfehler;
    Abschnitt Kontaktformular in der Datenschutzerklärung.
  - *0.21* **Cookie-Wahl:** eigenes Cookie `cookie_wahl` (`zugestimmt`/`abgelehnt`), 6 Monate, `SameSite=Lax`, `Secure`;
    vor Zustimmung nichts von Google (auch kein Tag Manager); Cookie-Einstellungen funktionieren ohne JavaScript;
    automatischer Browser-Test: keine Anfrage an Google vor der Zustimmung.
  - *0.20* **Barrierefreiheit:** WCAG AA auch für ausgegraute Kacheln (Text mindestens 4,5:1, „Gespielt“ als Text);
    Kontrast-Check der Entwurfsfarben im Design-Chat; automatische Prüfung mit axe-core; Lighthouse vor 1.0.
  - *Entwicklung:* Frist veralteter Spielplan 48 Stunden ab letztem erfolgreichem Lauf (0.20); Prüfung fehlender
    englischer Schlüssel vor jedem Release als Warnung (0.20); Anstosszeiten bereits in Europe/Zurich (seit 0.14),
    Zeitzonenangabe in strukturierten Daten (0.21); Wiederholungsspiel wie beschlossen (0.20).
- **Lücke gefunden (19.11.2026), Behebung in 0.20: „Werte ab …“ auf der Website.** Das Dashboard zeigt Werte erst,
  wenn beide Teams ihr vorheriges Ligaspiel gespielt haben und das Ergebnis übernommen ist (`core/anzeige.values_gate`,
  `07`, 4.5); vorher steht „Werte ab …“. Die Website wendet diese Regel bisher nur im Ranking der Startseite an: Kacheln
  der Spieltag-Seite und Matchdetail zeigen auch für weit entfernte Spiele Werte und Auffälligkeiten (geprüft:
  Dortmund – Gladbach am 20.03.2027 zeigte am 21.11.2026 „auffällig · gering“). Ab 0.20 gilt die Regel auf allen Seiten:
  Scoreboard und „Zurück zum Spieltag“ bleiben, statt der Kennzahlen steht der „Werte ab“-Hinweis (Wortlaut DE/EN nach
  Freigabe Carsten), keine Bewertung, damit `noindex` (0.21).
  Wortlaut (Freigabe Carsten 19.11.2026): Vorspiel steht aus – „Werte ab Sa 05.12. – sobald beide Teams ihr vorheriges
  Ligaspiel gespielt haben.“ / „Values from Sat 5 Dec – once both teams have played their previous league match.“;
  Ergebnis noch nicht übernommen – „Werte folgen, sobald das Ergebnis vom 28.11. übernommen ist.“ / „Values will follow
  once the result from 28 Nov has been processed.“; Kachel – „Werte ab 5.12.“ / „Values from 5 Dec“.
  Regeln: vorheriges Spiel = zeitlich letztes angesetztes Ligaspiel vor dem Anpfiff (über die Saisongrenze; verschobene
  usw. zählen nicht, Nachholspiele schon); Aufsteiger ohne vorheriges Spiel: keine Sperre („Zu wenig Daten“); „Werte ab“ =
  Tag nach dem späteren ausstehenden Vorspiel (erwartetes Datum), „Ergebnis vom“ = späteres fehlendes Vorspiel.
  **Anpfiff ohne Werte:** Der Schnappschuss wartet, bis die Vorspiel-Ergebnisse übernommen sind, und rechnet dann mit den
  Daten vor dem Spiel (Vermerk „Werte nachträglich mit den Daten vor dem Spiel berechnet.“); bis dahin ab Anpfiff + 2 h
  ausgegraut mit „Gespielt“, ohne Werte; „Werte ab …“ erscheint nach dem Anpfiff nie.
  SEO/Social: Description „{Heimteam} – {Auswärtsteam} ({Liga}, {n}. Spieltag, {Datum}): Die Werte folgen, sobald beide
  Teams ihr vorheriges Ligaspiel gespielt haben.“ / „{Home} – {Away} ({League}, Matchday {n}, {date}): Values will follow
  once both teams have played their previous league match.“; og:title „{Heimteam} – {Auswärtsteam}“; kein SportsEvent.
- **Für 0.20 beschlossen (Carsten 19.11.2026): Archivseite und Glossar ohne eigenen Entwurf.** Archivseite aus der
  Spieltag-Seite abgeleitet (gleiche Kacheln mit Endstand, Kopf „<Liga> · Spieltag <nr> · Saison <saison>“, Pfeile zum
  vorherigen und nächsten Spieltag, keine Tabs, nicht in der Navigation). Glossar als Textseite im Stil der Methodik,
  verlinkt im Footer und von der Methodik. Texte DE/EN sowie SEO-Title und -Description liefert Carsten
  (Vorschlag von Claude für die Archivseite).
- **Für 0.21 beschlossen (Carsten 19.11.2026):**
  - **Zeitzone:** alle Anstosszeiten in mitteleuropäischer Zeit; Hinweis „Alle Anstoßzeiten in mitteleuropäischer Zeit
    (MEZ/MESZ).“ bzw. „All kick-off times in Central European Time (CET/CEST).“
  - **Archivseiten im Index:** indexierbar, wenn der Spieltag nach dem Livegang begonnen hat (Index-Fenster),
    unabhängig vom Status einzelner Spiele; davor begonnene Spieltage `noindex,follow`; nur indexierbare Archivseiten in
    der Sitemap; Spielseiten folgen ihrer eigenen Regel. *Seit 0.27 (Carsten 25.11.2026): alle Spieltage der laufenden
    Saison, auch vor dem Livegang (Abschnitt 4.2).*
  - **Navigation:** verlinkt direkt auf `/de/spieltag/bundesliga/` bzw. `/en/matchday/bundesliga/`; die Weiterleitung
    `/de/spieltag/` (302) bleibt für eingetippte Adressen, ohne `hreflang` und Canonical.
  - **Index-Fenster kommender Spiele:** indexierbar, sobald das Spiel in einem Tab der Spieltag-Seite erscheint
    (anstehender Spieltag und Spieltage mit erstem Spiel bis heute + 6; Sonderspiele ab 7 Tagen vorher). *Seit 0.21.1 (Carsten 20.11.2026): heute + 5, Sonderspiele ab 5 Tagen vorher.*
  - **Strukturierte Daten:** `SportsEvent` (mit `startDate` inkl. Zeitzone) nur auf indexierbaren Spielseiten; auf
    `noindex`-Seiten nur `BreadcrumbList`. *Seit 0.24 entfällt `SportsEvent` (Entscheid Carsten 24.11.2026).*
- **Für 0.21 beschlossen (Carsten 19.11.2026): Spielseiten ohne Werte.** Eine Spielseite ist indexierbar und in der
  Sitemap, wenn sie im Index-Fenster liegt (Thema 4), keinen der fünf ausschliessenden Status hat und **mindestens eine
  bewertete Kennzahl** zeigt; sonst `noindex,follow` und nicht in der Sitemap (Seite bleibt erreichbar). Eine Funktion
  entscheidet für Seite und Sitemap. Teilweise vorläufige Spiele sind indexierbar; gespielte Spiele behalten den Stand
  ihres Schnappschusses; abgebrochene oder ausgesetzte Spiele sind `noindex`, bis sie als beendet Werte zeigen; ein
  verschobenes Spiel wird mit neuem Termin und Werten indexierbar (Adresse unverändert).
- **Release-Zuschnitt (Carsten 19.11.2026):** Der Umfang von 0.20 ist mit den bis hier beschlossenen Punkten abgeschlossen. Weitere Beschlüsse aus der Abstimmung mit dem Design- und Content-Chat kommen in **0.21** (zusammen mit E-Mail, Cookie-Banner, GA4, Search Console, robots.txt und Sitemap); danach 1.0 (Qualität und Livegang).
- **Für 0.20 beschlossen (Carsten 19.11.2026): Technik, SEO und Indexierung (Thema 4).**
  - Alle Texte, Zahlen und Zustände stehen im ausgelieferten HTML, auch alle Tabs der Spieltag-Seite und alle Ebenen
    und Tabellen der Methodik; JavaScript blendet nur ein und aus.
  - Bei Dateifehlern („Die Daten werden gerade geprüft.“) Status **503 mit `Retry-After`**; Impressum, Datenschutz,
    Kontakt und Cookie-Einstellungen bleiben mit 200 erreichbar.
  - **Indexierung:** kommende Spiele und Spiele ab dem Livegang (mit Schnappschuss) indexierbar und in der Sitemap;
    laufende Saison vor dem Livegang und Vorsaison 2025/26 erreichbar, aber `noindex` und nicht in der Sitemap;
    Saisons 2018/19–2024/25 zunächst ohne Seiten (404).
  - **Nichts verbauen für den Rückblick (Version 2/3):** Adressschema gilt für alle Saisons, einmal veröffentlichte
    Adressen werden nie gelöscht (sonst 301); Schnappschüsse ab 0.20 vor jedem Anpfiff und einmalig nachträglich für
    laufende Saison und Vorsaison (gekennzeichnet); Schnappschuss-Format mit Versionsnummer; Indexierung zentral in der
    Konfiguration (`index_ab`, `seiten_ab_saison`); Sitemap als Index mit Teilen je Liga und Saison; Archivseiten je
    Spieltag ohne Eintrag in der Navigation (nur von Spielseiten verlinkt); Ergebnis und Schnappschuss je Spiel als
    Grundlage der späteren Bilanz.
- **Für 0.20 beschlossen (Carsten 19.11.2026): Englisch zum Livegang** mit gleichem Slug in beiden Sprachen, übersetzten Pfadwörtern, `hreflang` und Regeln für Sonderzeichen (Abschnitt 4.1).
- **Für 0.20 beschlossen (Carsten 19.11.2026): Adressschema** nach Abschnitt 4.1 (ID am Ende, API-Namen, 301-Weiterleitungen, `/de/` für alle Seiten ab dem Livegang).
- **Für 0.20 beschlossen (Carsten 19.11.2026): kein Live-Status.** Ab dem Anpfiff gilt ein Spiel als gespielt: ausgegraut, markiert mit „Gespielt“, sobald importiert mit dem Endstand. Es bleibt an seinem Platz in den Top Anomalien (Startseite) und auf der Spieltag-Seite, bis der Spieltag endet; die Werte vor dem Spiel (Schnappschuss) bleiben sichtbar. Der Chip „Ergebnis folgt“ und der Glossar-Begriff entfallen, auch auf der Spielseite (`07`, 4.7). Präzisierung (Carsten 19.11.2026): **bis Anpfiff + 2 Stunden** normal ohne Beschriftung (während des Spiels nichts), **ab Anpfiff + 2 Stunden** ausgegraut mit „Gespielt“, **ab Import des Endstands** ausgegraut mit Endstand. Sichtbarkeit: reguläre Spiele bis zum Ende ihres Spieltags (Abend des letzten regulären Spiels), Sonderspiele bis zu ihrem eigenen Tagesende, Top Anomalien bis zum Ende des Blocks (4.2, 4.7).
- **Für 0.20 beschlossen (Carsten 19.11.2026): Datenstand 48 Stunden.** Daten bis 48 Stunden alt sind normal, die Website schlägt keinen Alarm. Erst wenn der letzte erfolgreiche Import mehr als 48 Stunden zurückliegt, erscheint der Hinweis „Spielplan zuletzt aktualisiert am …“ (bisher ab mehr als 3 Tagen; `07`, 4.3, S9). Intern meldet der E-Mail-Alarm (0.21) schon den ersten Ausfall.
- **Für 0.20 beschlossen (Carsten 19.11.2026): fehlender Schnappschuss.** Der Schnappschuss läuft stündlich als eigener Schritt (unabhängig von API und Freigabe) mit den Daten, die die Website gerade zeigt, für alle Spiele mit Anpfiff in der nächsten Stunde. Fehlt er trotzdem (Container-Ausfall), wird er beim nächsten Lauf aus den Daten vor dem Spiel nachträglich erstellt, gekennzeichnet („Werte nachträglich mit den Daten vor dem Spiel berechnet“) und in einer späteren Bilanz gesondert ausweisbar; Meldung im Reiter Datenimport/API, ab 0.21 per E-Mail.
- **Für 0.20 beschlossen (Carsten 19.11.2026): Werte eines Spiels einfrieren.** Bisher werden Kennzahlen und Einstufung bei jedem Laden neu berechnet. Die Regeln (Stichtag = Termin des Spiels, nur Daten davor) liefern dieselben Zahlen wie vor dem Spiel, ausser bei Korrekturen früherer Spiele, neuen Schwellen (einmal pro Saison) oder Regeländerungen. Neu: **Schnappschuss je Spiel** (Werte, Einstufung, Signalqualität, Stand der Schwellendatei), angelegt am Spieltag vor dem Anpfiff durch den Import-Container und danach nie mehr verändert; gespielte Spiele zeigen den Schnappschuss. Satz auf der Spielseite präzisiert: „Die Werte wurden mit den Daten vor dem Spiel berechnet.“
- **Für 0.20 beschlossen (Carsten 19.11.2026): Korrekturen.** Bei einer nachträglichen Änderung des **Ergebnisses** (Import, Korrekturfenster oder späte Korrektur) zeigt die Spielseite beim Endstand den Hinweis „Ergebnis nachträglich korrigiert“; bei Statistik-Korrekturen kein Hinweis. Der Schnappschuss eines Spiels wird **nie** geändert, auch nicht bei späteren Korrekturen früherer Spiele: Er zeigt, was vor dem Spiel bekannt war.
- **Später (Wunsch Carsten 19.11.2026): Rückblick für Fans.** Besucher sollen vergangene Spiele und deren Signale ansehen können (auf Basis der Schnappschüsse und Archivseiten), z. B. mit Bilanz „Was hat sich bestätigt?“.
- **Für 0.20 beschlossen (Carsten 19.11.2026): Links auf alte Spieltage.** „Zurück zum Spieltag“ und „Alle Spiele des Spieltags“ führen heute auf `/spieltag/<liga>`, also auf den **aktuellen** Spieltag, nicht auf den Spieltag des Spiels. Umsetzung: Archivseite je Spieltag (`/spieltag/<liga>/<saison>/<nr>`) mit allen Spielen, Ergebnissen und Schnappschüssen; „Zurück zum Spieltag“, „Alle Spiele des Spieltags“ und „Weitere Spiele dieses Spieltags“ zeigen bei gespielten Spielen dorthin, bei kommenden wie bisher auf den aktuellen Spieltag.
- **Für 0.20 beschlossen (Carsten 19.11.2026):** Fehlen für ein Spiel die Daten für eine Bewertung (zu wenig Spiele, z. B. Aufsteiger, oder technische Lücke), lautet der Text neutral **„Für dieses Spiel liegen nicht genug Daten für eine Bewertung vor.“** statt „Die statistische Datengrundlage ist zu schwach.“ Der Begriff „Nicht gewertet“ wird dabei durch einen eindeutigen Begriff ersetzt (Vorschlag „Zu wenig Daten“; Wortlaut mit dem finalen Content). Hero bei keiner Auffälligkeit mit dynamischer Zahl: „Keine der {n} Kennzahlen überschreitet ihre Schwelle.“ (n = gewertete Kennzahlen).
- Startseite: maximale Anzahl im Ranking (vorerst 4, wie Dashboard).
- Methodik-Seite mit den besprochenen Änderungen (Mehrwert = Trefferquote − Grundquote aller Spiele, Prozentpunkte statt Prozent).
- Methodik-Seite: eine oder zwei (Übergabe 10, Punkt 9).
- Livegang: Impressum, Datenschutz, rechtliche Prüfung „keine Wettberatung“, statischer Export und nginx, Weiterleitung `/` statt Platzhalter.
- Mehrsprachigkeit: Englisch zum Livegang (Abschnitt 4.1); IT und ES später.
- **Seit 0.43 umgesetzt: `lastmod` in der Sitemap** (ausgearbeitet 18.12.2026, freigegeben mit „0.43 freigeben“; Auftrag Carsten 18.12.2026: „den
  lastmod ausarbeiten und fürs Release 0.43 vormerken“; **Entscheide Carsten 18.12.2026:** Variante B „Fingerabdruck“,
  Startseite und Spieltag-Seite mit `lastmod`, zusammen mit den Prüfungen hreflang und JSON-LD in 0.43,
  `10_SEO_Agent.md`, Abschnitt 14).
  - *Ziel:* Google schneller zu neuen und geänderten Seiten führen. Stand Bericht SEO-Agent 18.12.2026: 70 Adressen
    „Google unbekannt“, 38 „Gefunden – zurzeit nicht indexiert“, 647 „wartet auf erneuten Besuch“. Google nutzt
    `lastmod`, wenn die Angaben nachweislich stimmen; falsche Angaben (z. B. immer „heute“) ignoriert Google für die
    ganze Website. `priority` und `changefreq` wertet Google nicht aus, sie kommen nicht dazu. Eine Garantie gibt es
    nicht: Google entscheidet weiter selbst, wann es eine Seite besucht.
  - *Bedeutung:* `lastmod` = Zeitpunkt, an dem sich der **sichtbare Hauptinhalt** der Adresse zuletzt geändert hat (je
    Sprachfassung). Nicht: Neustart, Release ohne Textänderung, Kopf/Fuss, Cookie-Hinweis, Uhrzeit-abhängige Angaben.
  - *Verfahren (Variante B „Fingerabdruck“, beschlossen):* Der stündliche Schnappschuss-Lauf in `soccer-import` (`06`,
    Abschnitt 10) startet danach `python -m website.lastmod` (eigener Prozess). Er rechnet für jede Adresse der
    Sitemap einen Fingerabdruck (SHA-256) des Hauptinhalts – die Seite wird mit denselben Funktionen wie auf der
    Website erzeugt, gezählt wird nur `<main id="inhalt">` ohne Versionsnummern der Dateien (`?v=…`); beim Kontakt
    ohne die wechselnde Rechenaufgabe. *Beim Bau präzisiert:* für alle Seitenarten der gerenderte Hauptinhalt (statt
    der Datensätze für Spiel und Archiv), damit auch Textänderungen der Vorlagen zählen. Weicht er vom gespeicherten
    ab, gilt der Zeitpunkt des Laufs (auf die Minute) als neuer `lastmod`. Speicher `import/seo/lastmod.json` (Adresse → Fingerabdruck, Zeitpunkt); nur `soccer-import`
    schreibt, die Website liest (`/import` ist dort schon nur lesend eingebunden, keine Änderung an Compose). Fehlt
    eine Adresse in der Datei oder ist die Datei nicht lesbar, steht der Eintrag **ohne** `lastmod` (nie geraten).
    Erster Lauf: alle Adressen mit dem Zeitpunkt des ersten Laufs (Google besucht dann einmal alles, unschädlich).
    Aufwand je Lauf: alle Seiten der Sitemap einmal erzeugen (Testdaten: 26 Adressen in 0,5 s; Server, erster Lauf
    21.12.2026 12:00: 1’190 Adressen in 39,5 s, Zeile „lastmod: …“ im Protokoll von `soccer-import`). Gesperrte Daten: Datei bleibt.
  - *Was das abdeckt:* neue Spiele im Fenster, Werte vor dem Anstoss (neue Ergebnisse vor dem Stichtag), „Gespielt“,
    Endstand und Auswertung, Korrekturen im Korrekturfenster, Archiv mit neuen Endständen, täglich wechselnde Startseite
    und Spieltag-Seite, Textänderungen eines Releases (z. B. Methodik) – ohne Pflege von Hand.
  - *Variante A „Regeln“ (verworfen):* `lastmod` aus den Daten ableiten (z. B. Spielseite = spätester Import
    eines Ergebnisses vor dem Stichtag, Anstoss, Endstand; Inhaltsseiten = Datum von Hand in `website.toml`). Kein
    Speicher, aber viele Einzelregeln, und jede vergessene Ursache (Korrektur, Text, Namenstabelle) ergibt ein falsches
    Datum.
  - *Form:* W3C-Datum mit Uhrzeit und Zeitzone (`2026-12-18T14:00:00+01:00`); im Sitemap-Index je Teil der späteste
    `lastmod` seiner Einträge.
  - *SEO-Agent:* Prüfung „Sitemap-Inhalt“ meldet zusätzlich `lastmod` in der Zukunft oder fehlend als Warnung (keine
    neue Prüfung, Score-Regeln unverändert); Bericht zeigt, wann Google die Sitemap zuletzt gelesen hat (liegt aus der
    Search Console schon vor, `lastDownloaded`). Wirkung messen: „Google unbekannt“ und „wartet auf erneuten Besuch“
    im Wochenverlauf.
  - *Tests (Entwurf):* gleicher Inhalt zu zwei Uhrzeiten → gleicher Fingerabdruck; neues Ergebnis vor dem Stichtag,
    Endstand, Textänderung → neuer `lastmod`, andere Adressen unverändert; Datei fehlt → Sitemap ohne `lastmod`, sonst
    gleich wie heute; kein `lastmod` in der Zukunft; Index = Maximum der Teile.

## 11. Versionen

| Version | Inhalt |
|---|---|
| 0.17 | Grundgerüst (Design, Schriften, Texte, Formate, Daten, Vorschau-Container mit Passwort, Zeitreise) und Seite **Spieltag** |
| 0.18 | Alle drei Seiten **nach den Entwürfen**: Startseite (1d), Spieltag (3d), Matchdetail (2i) mit eigener Seite je Paarung; Entscheidungen Q1–Q7 |
| 0.19 | Prognosewert statt stark/leicht in den Daten und Texten (Gestaltung unverändert bis zum neuen Entwurf); Ranking mit Liga-Mix |
| 0.19.1 | CSS und JS mit Versionsnummer (`?v=`), damit nach einem Release kein Strg+F5 nötig ist |
| 0.20 | Nur nötige Textanpassungen im heutigen Aussehen: Signalqualität stark/mittel/gering; Statusmodell (gespielt ab Anpfiff + 2 h, „Werte ab …“ auf Spieltag-Seite und Matchdetail, „Zu wenig Daten“); Werte gespielter Spiele aus dem Schnappschuss mit Hinweisen; Ranking ohne Nachrücken; Sonderspiele mit Nummer, neue Zählform; 48-Stunden-Grenze |
| 0.21 | **Neue Website** nach den Entwürfen P1: Deutsch und Englisch mit Adressen `/de/` und `/en/`, 301/302/404, Archiv je Spieltag; Methodik mit Excel-Download, Glossar, Kontakt (ohne Versand), Impressum, Datenschutz, Seite nicht gefunden; Index-Regeln, robots.txt, Sitemap, Title/Description/Open Graph/JSON-LD; Caching und 503; Tabs ohne JavaScript, Fokus, Kontraste, axe-core; Anzeigenamen je Sprache |
| 0.21.1 | Entwürfe 20.11. (Farben, Spielseite, Methodik-Karten, Handy) und Vorschau 5 Tage |
| 0.21.2 | Zweite Lieferung der Entwürfe 20.11.: Spielseite, Spieltag-Kopf, Startseite (SEO-Box, Ranking-Karte), Methodik-Schaltfläche |
| 0.22 | Startseite ohne Datenstand-Zeile; Anzeigenamen der 12 Aufsteiger und Athletic Bilbao; Glossar und Archivtexte freigegeben |
| 0.23 | Kontaktformular aktiv; Spielseite nach Entwurf 2k final (Karten A–D, Grenzwert im Detail), Endstand-Marke im Ranking, Legende je Reiter, Glossartexte zu den Läufen nach jedem Spiel freigegeben |
| 0.24 | Qualität: Seitenspeicher, Manifest und Icons, Index ab 6 von 8 Kennzahlen, ohne `SportsEvent`, Komprimierung und HSTS |
| 0.25 | Auswertung nach dem Spiel (Spielseite und gespielte Kachel) |
| 0.26 | Frühere Spieltage, Archiv mit Bilanz-Kacheln, Feinschliff, Impressum-Skript |
| 0.27 | **Livegang** 26.11.2026: Website unter `/` (Container `soccer-website`), `index_ab` gesetzt, Archiv der laufenden Saison im Index, Texte zu „bestätigt“ (Methodik, Startseite, Glossar) |
| 0.27.1 | `www.soccer-intelligence.com` leitet dauerhaft auf die Adresse ohne www weiter (Zertifikat für www) |
| 0.28 | Cookie-Hinweis, Cookie-Einstellungen und Google Analytics 4 erst nach Zustimmung (Abschnitt 4.3) |
| 0.29 | Englische Texte nach Release_14 (Design 571): «standout statistic(s)» statt «anomaly», Standard-Sätze S1–S3; Methodik DE: D1, D2 |
| 0.30 | **Showcase** (Abschnitt 12): vier Seiten unter `/showcase…`, Dashboard „Datenmonitoring“ mit Live-Werten aus dem Backend |
| 0.30.1 | Showcase-Dashboard in Schweizer Zeit, Website-Symbol 192 px für Google |
| 0.34 | Startadresse `/` nach Browsersprache (302 auf `/de/` oder `/en/`) |
| 0.31 | Showcase auf Englisch mit Sprachauswahl, kompakter Hero (Design 582); Archiv ohne Legende, wenn alle Partien gespielt sind; neue Texte „Wie lese ich das?“ nach dem Spiel |
| 0.32 | Besuchermonitoring, Teil 1 Messung (Abschnitt 13): drei eigene GA4-Ereignisse, Server-Zähler der Kontaktanfragen, Zugriff auf die GA4 Data API |
| 0.33 | Besuchermonitoring, Teil 2 (Abschnitt 13.3): täglicher Abruf aus GA4, Dashboard `/showcase/ki-automation/visitors` (DE/EN), Karte 02 verlinkt |
| 0.36 | „Die auffälligsten Spiele“ mit Wetttyp-Mix: höchstens zwei je Kennzahl, Ersatz nur „stark“ (Regelwerk 2.6) |
| 0.37 | Showcase KI und Projekt: Zurück-Link zur Übersichtsseite (Release_23) |
| 0.42 | Showcase-Seite „SEO-Agent“ (DE/EN, `10_SEO_Agent.md`, Abschnitt 9.3), Karte 03 verlinkt; Methodik: zweiter Satz unter „Wann gilt ein Wert als auffällig?“ entfernt (Release_26) |
| 0.45 | UX-Review Release_27: „Nicht eingestuft“ auf der Spielseite grau (`#6B7B71`) mit schraffiertem Balken; Legende „Nicht auffällig“ in Chip-Form; Teamnamen `hyphens: manual`, weiche Trennstellen nur aus `website.toml` (`[trennstellen]`, nur sichtbarer Text, nie Title/JSON-LD/Adresse); Auswertung unter 1100 px untereinander. Sicherheit: Datensätze `/daten/` nur in der Vorschau, Zwischenspeicher nur nach genutzten Angaben, POST nur von der eigenen Website (403), Anfragebremse 10/50 |
| 0.47 | Showcase-Texte nach Release_29 (Einleitung Start und Projekt, Produkt, Prognose-Controlling mit Saison aus den Daten, Einwilligungssatz), Zurück-Link des Prognose-Controllings zur KI-Seite, Codezeilen und Testfälle neu gezählt; Seitenspeicher mit Sperre je Seite und Verdrängung der ältesten Seiten, Excel der Methodik im Speicher; SEO-Seite nur mit Adressen und Seitenzahlen aus dem Bericht; Besucher-Abruf als eigener Prozess (Abschnitte 3, 12–14) |
| 0.44 | Spielseite mit `WebPage` im JSON-LD (Abschnitt 4.2); Code des SEO-Agenten und der Showcase-Seite vereinfacht, Zahlen der Showcase-Seite kaufmännisch gerundet (`10_SEO_Agent.md`, Abschnitt 3) |
| 0.43 | `lastmod` in der Sitemap, gemessen über einen Fingerabdruck des Hauptinhalts im stündlichen Lauf von `soccer-import` (Abschnitte 4.2 und 10); Prüfungen hreflang und strukturierte Daten im SEO-Agenten (`10_SEO_Agent.md`, Abschnitt 14) |
| später | Besuchermonitoring Teil 2 (Abruf und Dashboard), Rückblick für Fans |

## 12. Showcase-Seiten (seit 0.30)

Grundlage: Release_15 und Release_11 des Design-Chats, Entwürfe `Showcase_G`, `_Projekt`, `_KI`, `_Datenmonitoring`
(Design 575, seit 0.31 Design 582 mit kompaktem Hero und Sprachauswahl, Release_15 §9 und Release_20); Entscheide
Carsten 26.11.2026. **Kein Teil der Spiel-Plattform**, sondern ein Projekt-Showcase von Carsten
Thiele für Bewerbungen. Code: `app/website/showcase.py`, Vorlagen `vorlagen/showcase/`, Stile `statisch/showcase.css`
(Rahmen, von Hand) und `statisch/showcase-entwurf.css` (aus den eingebetteten Stilen der Entwürfe übernommen, eine Klasse
je Stil – die Sicherheitsrichtlinie erlaubt keine eingebetteten Stile).

| Seite | Adresse (DE) | Adresse (EN, seit 0.31) |
|---|---|---|
| Showcase | `/showcase` | `/en/showcase` |
| Projekt | `/showcase/project` | `/en/showcase/project` |
| KI-Agenten & Automatisierung | `/showcase/ki-automation` | `/en/showcase/ai-automation` |
| Datenmonitoring (Dashboard) | `/showcase/ki-automation/data` | `/en/showcase/ai-automation/data` |
| Besuchermonitoring (Dashboard, seit 0.33, Abschnitt 13) | `/showcase/ki-automation/visitors` | `/en/showcase/ai-automation/visitors` |
| SEO-Agent (seit 0.42, `10_SEO_Agent.md`, Abschnitt 9.3) | `/showcase/ki-automation/seo-agent` | `/en/showcase/ai-automation/seo-agent` |
| Prognose-Controlling (seit 0.46, Abschnitt 14) | `/showcase/ki-automation/forecast` | `/en/showcase/ai-automation/forecast` |

- **Sichtbarkeit:** `noindex, nofollow` im HTML und im Kopf `X-Robots-Tag`; nicht in der Sitemap, nicht in robots.txt
  gesperrt; **keine Verlinkung von der Plattform** (Test S3) – nur der Showcase verlinkt auf die Plattform. Kein
  Cookie-Hinweis, keine Messung. Linkvorschau mit `og:title`, `og:description`, `og:image` (Banner mit Foto, 1200 × 630).
- **Sprache (seit 0.31):** Deutsch und Englisch (`SPRACHEN_FREI` in `showcase.py`). Englische Texte nach Release_16
  (Spalte Englisch) mit den Entscheiden aus Release_18; Zustandstexte des Dashboards ebenso („Imported“, „Control run“,
  „System status: Warning / Critical issue“, Uhrzeiten mit „at“). Sprachauswahl im Kopf zwischen «KI & Automatisierung»
  und «Kontakt» (Globus, «Deutsch / English», Screenreader «Sprache wählen» / «Choose language»), wechselt auf dieselbe
  Seite; ohne Skript über `<details>`, `site.js` setzt `aria-expanded` und schliesst per Esc oder Klick daneben (ohne
  `data-ga` misst es nie). `hreflang` zwischen DE und EN, `og:locale` und Beschreibung je Sprache. Auch die englischen
  Seiten sind noindex, nicht in der Sitemap und nicht von der Plattform verlinkt. Die Begriffe „Notices“, „Control run“,
  „Imported“, „Availability“ sind nur Anzeigetexte; das Backend arbeitet mit eigenen Codes.
- **Nur Desktop:** Mindestbreite 1280 px, schmalere Fenster scrollen waagerecht; kein Handy-Layout.
- **Bilder nur auf dem Server** (`website-bilder/`, nie in Git): `showcase-portrait.webp` (Foto im Hero, aus dem Entwurf,
  grün eingefärbt), `showcase-vorschau.jpg` (Linkvorschau Deutsch) und seit 0.31 `showcase-vorschau-en.jpg` (Englisch,
  Entscheid Carsten 26.11.2026). Fehlt das Foto, steht ein neutraler Platzhalter; fehlt das Vorschaubild einer Sprache,
  gibt es dort kein `og:image`.
- **Kompakter Hero (seit 0.31, Design 581):** Hero 470 px, Titel 72 px (KI-Seite 56 px), Untertitel 32 px, Einleitung
  18 px, Foto unten bündig, Tablet kleiner; Kacheln der Startseite ca. 190 px; Startseite 987 px hoch (Entwurf 990 px),
  Header, Hero und Kacheln ohne Scrollen bei 1680 × 950 px. Unter 1500 px Breite sind die Abstände der Navigation 20 statt
  40 px, damit der Kopf mit der Sprachauswahl bei 1280 px passt. Das Dashboard hat keinen Foto-Hero und bleibt gleich.
- **Navigation:** Showcase · Projekt · Plattform (Startseite der Plattform) · KI & Automatisierung · Kontakt; aktiver
  Reiter mit `aria-current`. KI-Seite: Karte 01 → Datenmonitoring, seit 0.33 Karte 02 → Besuchermonitoring (beide
  „Im Betrieb“); Karten 03–04 ohne Link, Status „In Entwicklung“. Seit 0.42 Karte 03 → SEO-Agent. **Seit 0.46**
  (Release 28 §10): Reihenfolge 01 Besuchermonitoring, 02 Datenmonitoring (Kategorie A „Monitoring“), 03 SEO-Agent,
  04 Prognose-Controlling (Kategorie B „KI-Agenten“); Karte 04 ersetzt den „Competitor Intelligence Agent“, verlinkt
  und „Im Betrieb“ (Entscheid Carsten 31.12.2026; Entwurf: „In Entwicklung“; Symbol Säulen mit Haken, Text Release 28 §7). Alle vier Karten sind verlinkt.
- **Zurück-Link (seit 0.37, Release_23, Entwurf 598):** Seiten KI und Projekt haben im Hero über der kleinen Überschrift
  „Zurück zur Übersichtsseite“ / „Back to overview page“ (Schlüssel `showcase.kopf.back_ov`) zur Showcase-Startseite der
  Sprache (`/showcase`, `/en/showcase`); Darstellung wie der Zurück-Link der Dashboards (17 px, 600, #E3EEE6, Pfeil 22 px),
  Fokusrahmen hellgrün auf Dunkelgrün. Der Link nutzt den oberen Innenabstand, der Hero bleibt 470 px hoch. Nicht auf der
  Showcase-Startseite und den Dashboards (dort Link zur KI-Seite).
- **Seite „Projekt“:** Version aus `APP_VERSION` (eine Quelle), Spiele live aus der Datenbank (gleiche Zahl wie im
  Dashboard), 23 Kombinationen live aus der Schwellendatei (wie die Methodik), Ligen 4. Feste Zahlen nach Entscheid
  Carsten 26.11.2026 (damals 7’524 Codezeilen Backend, 4’621 Frontend, „> 800 Testfälle“); der aktuelle Stand und wie
  gezählt wird, steht in `01`, Abschnitt 8.1 („Showcase-Zahlen nachführen“). Karte „Wettbewerbsmonitoring“ mit
  Chip „In Entwicklung“; n8n bleibt. Seit 0.46 heisst die Agenten-Kachel „Prognose-Controlling (Qualität der
  Voraussagen)“ / „Forecast controlling (Forecast quality)“, mit dem Symbol der Karte 04 und demselben Status wie dort
  („Im Betrieb“).
- **Dashboard „Datenmonitoring“** – Werte serverseitig aus dem Backend (keine öffentliche Schnittstelle), Seite höchstens
  1 Minute alt, nur zusammengefasste Werte (nie Container- oder Servernamen, Pfade, Fehlertexte):

| Anzeige | Quelle |
|---|---|
| Spiele in der Datenbank, je Liga (Ring), Ligen; Datenprüfung (Fehler, Warnungen, Hinweise in Datenbank und Spielplan); letzter Datenstand (Änderung der Datenbank) | geladener Bestand der Website |
| Zeitraum unter „Spiele je Liga“ (seit 0.46): „Saison {älteste} bis heute“ / „Season … to date“ | älteste Saison der gezählten Spiele (alle Ligen, Referenzsaison eingeschlossen; heute 2018/19) |
| Letzter Import | letzter erfolgreicher Lauf (Importstand) |
| Letzte Importe (Tabelle, fünf Läufe), „Diese Woche: …“ | `import/ereignisse.jsonl` (seit 0.48: unlesbare Zeilen werden übersprungen, statt die Seite lahmzulegen) |
| Nächster geplanter Lauf | Spielplan (Anpfiff + 2¼ h), Wiederholung aus dem Zustand, sonst Kontrolllauf 04:00 |
| Hinweise im Verlauf (7 Tage), Datensicherung | `import/kennzahlen.json` (Import-Dienst, täglich, ab 0.30) |
| Systemstatus, offene Alarme, Alarme der Woche | `import/alarme.json`, `import/ueberwachung.json` |
| Website, Sitemap, Server-Auslastung, Dienste, Verfügbarkeit (30 Tage) | `import/server.json` (Prüfskript jede Minute; Verfügbarkeit je Tag ab 0.30) |
| Abfragen heute (Anteil der eigenen Tagesgrenze) | Rohdaten des Imports |
| Automatische Tests, letzte Version | `import/release.json` (Einspiel-Skript, ab dem Einspielen mit der Fassung 0.30 des Skripts) |

- **Leere Zustände** (Entscheid Carsten 26.11.2026, Texte vorläufig, Design-Chat kann verfeinern): „Wird beim nächsten
  Release erfasst“, „Noch keine Läufe im Protokoll.“, „Verlauf ab … (tägliche Aufzeichnung)“, „Messung ab diesem
  Release“, „Werte vorübergehend nicht verfügbar“ (Prüfskript meldet sich länger als 10 Minuten nicht), „Keine“ (Alarme).
- **Tests:** `tests/test_showcase_030.py` (S1–S9), `tests/test_release_031.py` (A1, A2, B, C). axe-core 4.10 (WCAG 2 A/AA
  mit Kontrast, Best Practices) auf allen acht Seiten (DE und EN) bei 1280 und 1680 px ohne Befund; kein Querscrollen ab
  1280 px; keine Meldung der Sicherheitsrichtlinie.


## 13. Besuchermonitoring (seit 0.32)

Grundlage: Release_21 des Design-Chats (Briefing Besuchermonitoring, Entwurf `Showcase_G_Besuchermonitoring`, Stand
28.11.2026) und das Briefing „Visitor Intelligence Dashboard“; Entscheide Carsten 28./29.11.2026 (V1–V10). Ein weiteres
Showcase-Dashboard (Karte 02 auf der KI-Seite), das die Nutzung der Website mit echten Zahlen aus Google Analytics 4
zeigt. Umsetzung in zwei Teilen: **Teil 1 (0.32) Messung**, **Teil 2 Abruf und Dashboard**.

### 13.1 Entscheide (Carsten 28.11.2026)

| Nr. | Frage | Entscheid |
|---|---|---|
| V1 | KPI-Reihe | Reihe des Entwurfs, **Absprungrate ersetzt durch Conversion-Rate**: Besucher, Sitzungen, Seitenaufrufe, Ø Verweildauer, Interaktionsrate, Conversion-Rate, Wiederkehrende. Kontaktanfragen im Block „Nutzung der Plattform“ |
| V2 | Zeitraum | Nur die Schnellwahl **30 Tage / 90 Tage / 12 Monate** (bis gestern), jeweils mit Vorzeitraum; **keine Datumsfelder** (aus dem Entwurf entfernt, ohne neuen Entwurf). Begründung: Besucher und Wiederkehrende lassen sich nicht aus Tageswerten summieren; die festen Zeiträume werden täglich exakt bei GA4 abgefragt |
| V3 | Kontaktanfragen | **Der Server zählt** jeden erfolgreichen Versand (vollständig, auch ohne Zustimmung) |
| V4 | Conversion-Rate | **Option 2:** Rate aus dem GA4-Ereignis `contact_form_success` ÷ Sitzungen (beides nur Besucher mit Zustimmung, methodisch sauber); die Kachel „Kontaktanfragen“ zeigt die Server-Zählung. Der Unterschied wird in „Was wird gemessen?“ erklärt |
| V5 | Adresse | `/showcase/ki-automation/visitors`, englisch `/en/showcase/ai-automation/visitors`. Karte 02 auf der KI-Seite wird mit dem Release des Dashboards (Teil 2) klickbar (Entscheid 29.11.2026) |
| V6 | Mobil | ~~Umsetzung nach Release_21 §11~~ – geändert 29.11.2026: **vorerst nur Desktop** wie die übrigen Showcase-Seiten (mindestens 1280 px). Mobil später für den ganzen Showcase gemeinsam, mit Entwurf des Design-Chats |
| V7 | Eigene Besuche | Vorerst **nicht** ausgeschlossen (offener Punkt, `01`, Abschnitt 8) |
| V8 | Chat | Das Besuchermonitoring läuft in einem eigenen Chat; es ist immer nur ein Release gleichzeitig offen |
| V9 | Methodik im Dashboard | Nur „Methodik gelesen (mindestens halbe Seite)“ aus `methodik_read_half`; keine zusätzliche Zahl „bis zum Ende“ aus dem GA4-Ereignis `scroll` (90 %) |
| V10 | Demo-Ansicht | **Keine Demo-Ansicht** (Entscheid 29.11.2026): Das Dashboard geht mit echten Zahlen live. Demo-Band, gelbes Entwurfsband und Chips „Beispielwerte“ aus dem Entwurf entfallen |

**Texte (freigegeben 28.11.2026, Website mit ß):**

| Fall | Deutsch | Englisch |
|---|---|---|
| Geringe Fallzahl (Basis unter 50) | Geringe Fallzahl – Veränderung als absolute Zahl. | Small sample – change shown as an absolute number. |
| Vorzeitraum unvollständig | Kein Vergleich: Für den Vorzeitraum liegen nicht genügend Daten vor. | No comparison: not enough data for the previous period. |
| Leerzustand | Für diesen Zeitraum liegen noch keine Daten vor. Die Messung läuft seit dem 26.11.2026. | No data available for this period yet. Measurement started on 26 Nov 2026. |
| Einwilligung (unter den KPIs; seit 0.47 nach Release_29 B4) | Gezählt werden nur Besucher, die der Verwendung von Analyse-Cookies zugestimmt haben. Kontaktanfragen zählt der Server vollständig. | Only visitors who have agreed to the use of analytics cookies are counted. Contact requests are counted in full by the server. |

Regel geringe Fallzahl: Prozentveränderung nur, wenn die Basis im Vorzeitraum mindestens 50 beträgt; sonst absolute
Veränderung mit dem Text oben. Anteile (Herkunft, Geräte …) bei einer Gesamtbasis unter 50 als absolute Zahlen.

### 13.2 Messung (Teil 1, 0.32)

Gemessen wird weiterhin **nur nach Zustimmung** und nur auf der öffentlichen Website (Abschnitt 4.3). `site.js` sendet
zusätzlich zum Seitenaufruf drei eigene Ereignisse über `ereignis()`; ohne geladenes GA (keine Zustimmung, Widerruf,
Vorschau, Showcase) passiert nichts. Keine Eingaben, keine Inhalte.

| Ereignis | Wann | Parameter |
|---|---|---|
| `contact_form_success` | Bestätigungsseite direkt nach einem **erfolgreichen** Versand. Der Server leitet mit einem signierten Kennzeichen weiter (`?gesendet=<zeit>.<signatur>`, 2 Minuten gültig); nur dann trägt die Bestätigung das Merkmal `data-ereignis`. `site.js` kürzt die Adresse danach auf `?gesendet=1`: Neuladen zeigt die Bestätigung weiter, zählt aber nicht noch einmal. Eingabefehler, Bremse und gescheiterter Versand erreichen die Seite nie | – |
| `cta_click` | Klick auf ein Element mit `data-cta` | `cta`: `kontakt_kopf`, `kontakt_fuss`, `excel_download` (Methodik), `email` (Impressum); in GA4 als benutzerdefinierte Dimension `cta` angelegt (`01`, Abschnitt 6.8) |
| `methodik_read_half` | Methodik: einmal je Seitenaufruf, sobald beim Scrollen der untere Fensterrand die halbe Seitenhöhe erreicht (die automatische Scroll-Messung von GA4 zählt erst ab 90 %) | – |

Ohne eigenes Ereignis, aus Standarddaten von GA4: Spielseiten geöffnet und beliebteste Ligen aus `pagePath`
(`/de/spiel/<liga>/…`, `/en/match/<liga>/…`), Glossar-Besuche aus der Methodik über `pageReferrer`.

Bekannte Grenze: Das versteckte Feld gegen Bots antwortet absichtlich wie ein Erfolg (auch mit Kennzeichen). Ein Bot,
der Skripte ausführt und der Analyse zustimmt, könnte `contact_form_success` auslösen; vom Server wird er nicht gezählt.

**Server-Zähler:** Die öffentliche Website (`soccer-website`, Variable `SI_KONTAKT_ZAEHLER`) hängt bei jedem
erfolgreichen Versand eine Zeile an `import/besucher/kontaktanfragen.jsonl` an: `{"zeit": "JJJJ-MM-TTTHH:MM:SS",
"sprache": "de"}`. Nie Name, Adresse, Inhalt oder IP. Bots, Fehler, Bremse, gescheiterter Versand und die Vorschau
zählen nicht. Ein Schreibfehler stört das Formular nicht (Protokollzeile „Zähler nicht geschrieben“).

**Zugriff auf GA4 (Data API):** Dienstkonto `ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com` mit der Rolle
„Betrachter“ in der Property `565372051` (`app/config/website.toml`, `ga4_property`). Schlüssel nur auf dem Server
(`geheim/`, nur lesend im Container `soccer-import`). Einrichtung, Prüfung und Schlüsselwechsel: `01`, Abschnitt 6.8.
Code: `app/betrieb/besucher.py` (in 0.32 nur der Verbindungstest; Anmeldung mit `google-auth`, Abfrage über REST mit
`requests`, nur lesender Bereich `analytics.readonly`).

### 13.3 Abruf und Dashboard (Teil 2, seit 0.33)

**Abruf** (`app/betrieb/besucher.py`, `aktualisieren`): Der Import-Dienst prüft jede Minute, ob er fällig ist, und
startet ihn seit 0.47 als eigenen Prozess (`python -m betrieb.besucher taeglich`, `starten`; vorher lief er im Dienst mit
und konnte ihn bei langsamer Antwort von Google aufhalten); fällig einmal am Tag ab 05:30 (nach dem Kontrolllauf 04:00),
nach einem Fehlversuch frühestens eine Stunde später (auch wenn der Prozess hart beendet wurde). `SI_BESUCHER=0` schaltet
ihn ab (Tests). Für jeden Zeitraum
(30 Tage, 90 Tage, 12 Monate bis gestern) zehn Abfragen `runReport` (30 je Tag, Kontingent unkritisch):

| Bereich | GA4 | Hinweis |
|---|---|---|
| Summen (Zeitraum und Vorzeitraum) | `activeUsers`, `sessions`, `screenPageViews`, `userEngagementDuration`, `engagedSessions` | je Zeitraum direkt abgefragt, daher exakt (Besucher lassen sich nicht aus Tageswerten addieren) |
| Wiederkehrende | `activeUsers` mit `newVsReturning` = returning | |
| Ereignisse | `eventCount` für `contact_form_success`, `methodik_read_half` | |
| Herkunft | `sessions` je `sessionDefaultChannelGroup` | Organic Search → Organische Suche, Direct → Direkt, Referral → Verweise, Organic/Paid Social → Soziale Netzwerke, Rest → Sonstige |
| Geräte | `activeUsers` je `deviceCategory` | mobile, desktop, tablet |
| Länder | `activeUsers` je `countryId`, `country` | vier grösste + Sonstige; deutsche Namen für die häufigen Länder |
| Sprache | `activeUsers` je `languageCode` | Deutsch, Englisch, Sonstige (Browsersprache) |
| Seiten, Ligen | `screenPageViews`, `userEngagementDuration` je `pagePath` | Gruppen Startseite, Spieltag, Spielseiten, Methodik, Glossar, Archiv (andere Seiten zählen nicht); Ligen aus dem Pfad der Spielseiten |
| Nutzung | `screenPageViews` je `pagePath` und `pageReferrer` | Spielseiten mit dem Spieltag als vorheriger Seite; Glossar mit der Methodik als vorheriger Seite |
| Verlauf | `activeUsers` je `date` (30 Tage), `isoYearIsoWeek` (90 Tage), `yearMonth` (12 Monate) | erst ab Messbeginn; fehlende Tage sind echte Nullen (GA4 lässt sie weg) |

Ergebnis in `import/besucher/besucher.json` – nur zusammengefasste Werte, keine einzelnen Seitenpfade oder Verweise.
Scheitert der Abruf, bleibt der letzte Stand mit `fehler` und `versuch`; sind die letzten gültigen Werte älter als ein
Tag, meldet sich der Alarm „Besuchermonitoring: Abruf aus Google Analytics gescheitert“ (`09`, 3.1). Messbeginn
`ga4_messbeginn = "2026-11-26"` in `app/config/website.toml`.

**Dashboard** (`app/website/besucher.py`, Vorlage `vorlagen/showcase/besucher.html`, Stile
`statisch/showcase-besucher.css`): Aufbau des Entwurfs ohne Datumsfelder und ohne Demo-Elemente; Schnellwahl als Links
`?zeitraum=90` bzw. `?zeitraum=365` (30 Tage ohne Zusatz), funktioniert ohne Skript; der Sprachwechsel behält den
Zeitraum. Seite höchstens 1 Minute im Speicher, liest nur `besucher.json` und den Server-Zähler.

| Karte | Wert | Veränderung zum Vorzeitraum |
|---|---|---|
| Besucher, Sitzungen, Seitenaufrufe | Anzahl | Prozent ab Basis 50 im Vorzeitraum, sonst absolut |
| Ø Verweildauer | `userEngagementDuration` ÷ Besucher, „m:ss Min.“ | Prozent ab 50 Besuchern im Vorzeitraum, sonst in Sekunden |
| Interaktionsrate | interaktive Sitzungen ÷ Sitzungen | in Prozentpunkten |
| Conversion-Rate | `contact_form_success` ÷ Sitzungen, eine Nachkommastelle | in Prozentpunkten |
| Wiederkehrende | Anteil an den Besuchern ab 50 Besuchern, sonst Anzahl | Prozentpunkte bzw. absolut |

- Beginnt der Vorzeitraum vor dem Messbeginn: „–“ auf allen Karten und der Hinweis „Kein Vergleich …“.
- Greift die Regel der geringen Fallzahl auf einer Karte: Hinweis „Geringe Fallzahl …“ unter den Karten.
- Herkunft, Geräte, Ligen, Länder, Sprache: Prozent ab Gesamtbasis 50, sonst Anzahl; Balkenbreite immer als Anteil.
- „Nutzung der Plattform“: Spielseiten vom Spieltag aus, Methodik gelesen (`methodik_read_half`), Glossar aus der
  Methodik, Kontaktanfragen aus dem Server-Zähler (Tage des Zeitraums, bis gestern).
- Ohne Daten (noch kein Abruf oder leerer Bereich): Leerzustand „Für diesen Zeitraum liegen noch keine Daten vor …“.
- **Neue Texte (vorläufig, von Carsten zu prüfen):** Titel und Beschreibung der Seite; „Stand: {Datum} · {Uhrzeit} Uhr ·
  Werte bis gestern“ / „Noch keine Werte abgerufen“; „Conversion-Rate“; Einheit „Pp.“ (Prozentpunkte, EN „pp“);
  „Besucher pro Woche.“ / „Besucher pro Monat.“; Beschriftungen „KW 48“ (EN „Wk 48“) und Monat „Nov 26“; Bildtexte der
  Diagramme.
- Karte 02 auf der KI-Seite verlinkt, Status „Im Betrieb“ (V5). Nur Desktop (V6), keine Demo-Ansicht (V10).
- Tests `tests/test_besucher_033.py` (W1–W6) mit der nachgebauten Data API `tests/ga4_attrappe.py`. axe-core 4.10
  (WCAG 2 A/AA, Best Practices) bei 1280 und 1680 px ohne Befund, kein Querscrollen.

**Seit 0.34 (Release_21 Nachtrag 2, Entwurf v590, Entscheide Carsten 01.12.2026):**
- Kennzahl „Conversion-Rate“ heisst **„Kontaktformular-Conversion“** (EN „Contact form conversion“), Definition
  unverändert; alle sieben Beschriftungen gleich hoch (zwei Zeilen, `min-height` 2.5em), die Zahlen stehen auf einer Linie.
- **Hinweis zur Messdauer** unter der Zeitraum-Leiste bis zum Datum `ga4_vergleich_ab` in `app/config/website.toml`
  (26.01.2027, Carsten schrieb 26.01.2026, gemeint 2027): „Analytics ist noch neu – Vergleiche folgen“, „Gemessen seit
  {Messbeginn} ({X} Tage). Vergleich mit dem Vorzeitraum ab 26.01.2027.“ (X = Messtage bis gestern einschliesslich
  Starttag, „1 Tag“ in der Einzahl), Fortschrittsbalken Messtage ÷ Tage bis zum Vergleichsdatum. Solange er steht: alle
  Veränderungen „–“ (grau), Zeile „Vergleich mit Vorzeitraum: noch nicht möglich“, keine Hinweise „Geringe Fallzahl“ /
  „Kein Vergleich“. Im Leerzustand kein Hinweis. Ab dem 26.01.2027 gelten wieder die Regeln oben (Vorzeitraum
  unvollständig → „–“ und „Kein Vergleich“, bei 90 Tagen und 12 Monaten noch länger).
- Datumsangaben im Dashboard Deutsch mit führenden Nullen (`01.11.2026`).
- Tests B1, B2 in `tests/test_release_034.py`; axe-core DE/EN bei 1280 und 1680 px ohne Befund, kein Querscrollen.

### 13.4 Offen

- **Idee Carsten (29.11.2026, nicht entschieden):** In einem zweiten Schritt die angezeigten Zahlen mit Faktor 3
  multiplizieren, damit das Dashboard bei sehr kleinen Zahlen ein realistisches Grundrauschen zeigt. Das widerspricht
  der Leitplanke im Briefing (Release_21 §8: „Keine künstliche Erhöhung“) und müsste dort geändert werden.
  Einwand Claude: ohne Kennzeichnung irreführend für die Zielgruppe (Recruiter aus Analytics/E-Commerce) und im
  Widerspruch zur Aussage des Dashboards. Ehrliche Alternative: **Hochrechnung mit gemessener Zustimmungsquote** – der
  Server zählt, wie viele Besucher zustimmen bzw. ablehnen, und zeigt „geschätzte Besucher insgesamt“ klar als
  Hochrechnung gekennzeichnet neben den gemessenen Zahlen. Vor einer Umsetzung mit Carsten und dem Design-Chat klären.

## 14. Prognose-Controlling (seit 0.46)

Grundlage: Release_28 des Design-Chats (Briefing und Entwurf `Showcase_G_Prognose_Controlling`, Stand 31.12.2026) mit
den Entscheiden Carsten 31.12.2026 (E1 „über den Vorjahren“ spiegelbildlich, E2 Ø gepoolt, E3 y-Achse beim
Besuchermonitoring bis zum Doppelten, E4 regelbasierte Empfehlungen, dargestellt als KI-Agent); Regeln im KPI-Regelwerk, Abschnitt 11.6 (R1, R2 bestätigt 31.12.2026), Testfälle
`docs/tests/test_prognose_controlling.md`. Code: Rechnung `app/core/prognose.py`, Betrieb `app/betrieb/prognose.py`
(`09_Betrieb_EMail.md`, Abschnitt 4.2), Anzeige `app/website/prognose.py`, Vorlage `vorlagen/showcase/prognose.html`,
Stile `statisch/showcase-prognose.css` (Klassen `pc-…`, nur auf dieser Seite geladen). Tests `tests/test_prognose_046.py`
(Rechnung) und `tests/test_release_046.py` (Betrieb, Seite, übrige Showcase-Änderungen).

- **Was die Seite zeigt:** Wie oft die Voraussagen der Plattform (Spiele mit Signal stark/mittel/gering, Regelwerk 11.6)
  in der laufenden Saison eingetroffen sind, je Liga, Kennzahl und Richtung, im Vergleich zu den Vorjahren der
  Schwellendatei (`[grundlage] saisons`, heute 2019/20 bis 2025/26). Nur abgeschlossene Spieltage zählen.
- **Aufbau (wie der Entwurf):** Kopf mit Statuspille („Letzte Berechnung: …“) und Datenstand; zwei Kacheln
  (Trefferquote der Saison mit Abweichung in Pp., Durchschnitt der Vorjahre); „Der Stand in Kürze“ (eine Zeile je Status
  mit Treffern, Reihenfolge Handlungsbedarf, beobachten, über den Vorjahren, im Rahmen, zu wenige Daten); Warnhinweis je
  Liga unter 12 Spieltagen; „Trefferquote der Prognosen je Liga“ (bis 0.46 „Ergebnisse je Liga“; Einleitung mit der
  laufenden Saison aus der Datei, Release_29 B3) mit Reitern, Tabelle (Kennzahl/Richtung, Stufe, Voraussagen,
  Trefferquote mit einer Nachkommastelle, Ø Vorjahre, schwächstes Vorjahr, Abweichung, Status, Vergleichsstreifen),
  Satz zur Spanne und zwei Diagrammen der gewählten Zeile (Trefferquote je Saison, Verlauf der laufenden Saison), Liste
  „Kein Signal“; Handlungsempfehlungen (Handlungsbedarf mit Vorschlag nach R2, beobachten mit Hinweis, „Läuft gut“,
  Meldungen „Alles im Rahmen“ / „Noch zu früh“); Auswertung je Signalstufe; „Wie lese ich das?“ (bleibt auch ohne Daten).
- **Status immer mit Symbol und Wort**, nie nur Farbe (Farben Release 28 §4).
- **Ohne Skript:** Liga und Zeile über die Adresse (`?liga=bundesliga|premier-league|serie-a|laliga&zeile=kpi05-mehr`,
  Sprung zu `#ergebnisse`); nur geprüfte Werte, alles andere fällt auf die erste Liga bzw. die erste Zeile zurück und
  erzeugt keine neuen Einträge im Seitenspeicher. Der Sprachwechsel behält Liga und Zeile. „Was bedeutet «Spanne»?“
  als `<details>`.
- **Zahlen:** Deutsch „57 %“ (geschütztes Leerzeichen, Komma), Englisch „57%“; Abweichung „+6,7 Pp.“ / „+6.7 pp“;
  kaufmännisch gerundet aus den Werten der Datei (keine eigene Rechnung auf der Seite).
- **Leerzustand:** ohne `prognose.json` Karte „Noch keine Auswertung“, Statuspille „Noch nicht berechnet“; ist die letzte
  Berechnung gescheitert, steht der Stand davor mit Hinweis.
- **Abweichungen vom Entwurf (bewusst):** keine Prototyp-Leiste, kein Entwurfsband; Statuspille mit der Zeit der
  Berechnung statt „nach Spieltag …“ (je Liga verschieden, Briefing §11 Punkt 7); Vorjahre unter 20 Voraussagen im
  Diagramm hell und gestrichelt, im Streifen ohne Punkt (R1); Saisons aus den Daten; Reiter und Zeilen als Links statt
  Schaltflächen, Info als `<details>`; Tabelle als `<table>` statt Gitter mit Rollen; unter 1340 px Tabellenbreite
  scrollt nur die Tabelle waagerecht.
- **Texte nach Release_29 (seit 0.47, Design-Chat 02.01.2027, Teil B3):** Untertitel „Der Stand in Kürze“ und
  Einleitung der Liga-Auswertung neu; Zurück-Link oben „KI-Agenten & Automatisierung“ / „AI agents & automation“ (wie
  die übrigen Dashboards, Ziel KI-Seite). Der Untertitel nennt die laufende Saison aus `prognose.json` (Platzhalter
  `{saison}` im Schlüssel `showcase.prognose.dSub`), nie eine feste Saison.
- **Sichtbarkeit wie die übrigen Showcase-Seiten:** noindex, nicht in der Sitemap, nicht von der Plattform verlinkt.
