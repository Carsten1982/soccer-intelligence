# Soccer Intelligence – Technisches Setup und Betrieb

**Stand:** 28.11.2026 · **Verantwortlich:** Carsten Thiele · **Mitwirkende:** ChatGPT (Server-Setup, Review), Claude (Daten, Architektur, Code)

Diese Datei ist die **einzige Stelle** für Projektstand, Versionen, Server, Abläufe und Architektur. Fachliche Regeln stehen in `02`–`06`, Änderungen im `CHANGELOG.md`, das aktuelle Release in `RELEASE.md`.

---

## 0. Stand und Versionen

**In Betrieb:** Version 0.48 (seit 02.01.2027, `4784f95`; Robustheit und Effizienz: Befunde 11–15 der Code-Prüfung Paket 2, Vorschläge B1, B2, A1 aus dem Code-Review durch ChatGPT, requests 2.34.2). Davor 0.47 (`a8fce71`).

**Als Nächstes:** **Nächstes Release 0.49** (Punkte notiert auf Wunsch Carsten 02.01.2027, aus dem Abgleich vom 02.01.2027, Prio 2; Vorschlag und Freigabe vor der Umsetzung): (1) **Einspiel-Skripte:** Befund 10 (neuer Code der Server-Überwachung läuft schon vor den Tests), Befund 16 (Modus „zurücksetzen“ in `zurueck.sh` ohne Prüfung), dazu vor den Rückfragen von `einspielen.sh` liegengebliebene Tastendrücke verwerfen (beim Einspielen von 0.48 wurden Pfeiltasten aus Schritt 5 Teil der Antwort, darum „Nicht bestätigt“ trotz `j`; ohne Folgen, weil Schritt 6 nur bestätigt); (2) **Spam-Schutz des Kontaktformulars** vor dem Livegang: Befund 17 (gelöste Rechenaufgabe mehrfach verwendbar) zusammen mit Befund 7 aus dem UX-Review Release_27. Beide ändern Steuerdateien bzw. die Website; `tools/` löst beim Einspielen die Rückfrage aus. Am Frontend ist für die Ladezeit nichts nötig: Der SEO-Agent misst mobil und Desktop je Ø 100 von 100 (18 Seiten, Lauf 27.12.2026; Labor mobil LCP höchstens 0,9 s, CLS 0,00, TBT 0 ms; INP aus Felddaten 102 ms). **Prognose-Controlling:** Der Design-Chat hat auf die Umsetzung von 0.46 geantwortet (Release_29, 02.01.2027; Texte und Zurück-Link in 0.47). Karte 04 und Projekt-Kachel bleiben „Im Betrieb“ (Entscheid Carsten 31.12.2026, bestätigt 02.01.2027 gegen den Vorschlag «vorerst In Entwicklung» des Design-Chats). «Prognosen» bleibt auf der Seite (B5.1, Entscheid Carsten 02.01.2027). Offen: Wortlaut des Hinweises zur Zustimmung (B5.2), Prüfung der englischen Texte. Server-Pflege nach den Empfehlungen der Sicherheitsprüfung (mit Carsten besprochen 29.12.2026, Entscheid offen). **Code-Prüfung und Sicherheit** (Plan freigegeben von Carsten 29.12.2026, angepasst nach Paket 1): Paket 1 **SEO-Agent** in 0.44 (Vereinfachungen überwiegend Kosmetik, Nutzen aus den Nebenbefunden); danach *Phase 2 Sicherheit* vorgezogen – Prüfung als Angreifer (Code, Git-Historie, von aussen, Server), Ergebnis und Entscheide in `docs/tests/pruefprotokoll_sicherheit_0.45.md`; umgesetzt in 0.45: S1–S4; Server: fail2ban für SSH (Carsten 29.12.2026); bewusst offen: S5–S9 (klein), Firewall, ein Dienst eines anderen Projekts (Entscheid Carsten). Cloudflare-Plugin passt nicht (Anwendung auf Hostinger mit Traefik). Paket 2 **Website und Betrieb** als Fehlersuche mit `code-review`: 17 Befunde, 1–9 behoben in 0.47 (je ein Test in `tests/test_release_047.py`), 11–15 in 0.48 (`tests/test_release_048.py`), 10, 16, 17 offen (siehe „Als Nächstes“). Weiter offen: Paket 3 **Rechenkern, Import, Dashboard** nur gezielt (Bereinigungen B1 und B6, ohne Umbau der Berechnung) – Vorschlag Claude 29.12.2026. Noch offen aus dem UX-Review Release_27: Spam-Schutz des Kontaktformulars (Befund 7), kleine/blasse Texte (Befund 2); Cookie-Knöpfe bleiben wie bisher (Entscheid Carsten 29.12.2026) · **SEO-Agent** (Release_25, Phase 2 freigegeben von Carsten 15.12.2026, `10_SEO_Agent.md`): 0.40 Messung eingespielt 15.12.2026, Zugänge eingerichtet 17.12.2026, erste Befunde besprochen 17.12.2026 (`10`, Abschnitt 13) – 0.40.1 eingespielt 17.12.2026, 0.41 Empfehlungen eingespielt 17.12.2026 (OpenAI-Schlüssel eingerichtet, Zugangsprüfung in Ordnung); Laufzeit der parallelen URL-Prüfung bestätigt 27.12.2026: 1’242 Adressen in 27 min 42 s (vorher 2 h 17 min für 1’146); `WebPage` auf der Spielseite (vorgemerkt 28.12.2026) mit 0.44 umgesetzt; offen (optional, nicht entschieden): Befunde der Prüfung 22 in der Detailspalte der Showcase-Seite unter OnPage statt „Technische SEO“; 0.42 Showcase-Seite DE/EN und Methodik-Text (Release_26) eingespielt 18.12.2026; Freigabe der englischen Texte der Seite und der Regeltexte (A21) und Textentscheid Title/Description offen; Abweichungen vom Entwurf an den Design-Chat melden (`10`, Abschnitt 12); 0.43 `lastmod` in der Sitemap (Variante B, `08`, Abschnitt 10) und Prüfungen hreflang und strukturierte Daten (`10`, Abschnitt 14) freigegeben 18.12.2026, eingespielt 21.12.2026 – erster lastmod-Lauf 21.12.2026 12:00: 1’190 Adressen in 39,5 s; neue Prüfungen erst nach dem Crawl am 27.12., Rich-Results-Angaben von Google erst mit der Indexierungsprüfung am 27./28.12. (die vom 20./21.12. lief noch mit 0.42); Freigabe der englischen Regeltexte (A21); Datenrechte der Excel- und API-Dateien in `tests/referenz/` und in der Historie (Entscheid Carsten offen); **für später notiert (Entscheid Carsten 01.12.2026):** Kriterien für 1.0 festlegen; Rückmeldungen an den Design-Chat (0.31, Release_21; offene Frage Z16); Prozentwerte der Signalqualität schon in Ebene 1 der Methodik; Besuchermonitoring „Faktor 3“/Hochrechnung (nicht entschieden); Ziele der Karten 03–04 auf der KI-Seite; Modell: Poisson-Wahrscheinlichkeiten (Stufe 1), Heim/Auswärts und Angriff gegen Abwehr (Stufe 2), Quotenvergleich und Testliste im internen Dashboard; SPF-Eintrag (Carsten); Root-Dateisystem schreibgeschützt (`read_only`).

**Als Nächstes – Releaseplan bis zum Livegang (Freigabe Carsten 19.11.2026):**

| Release | Schwerpunkt | Inhalt (Details: `08_Website.md`, Abschnitt 10; Briefings des Design-Chats) | Voraussetzungen |
|---|---|---|---|
| **0.20 Fundament** | Rechenlogik, Datenregeln, Dashboard | Umbenennung Signalqualität stark/mittel/gering; Schnappschuss je Spiel (stündlich, versioniert, nachträglich für laufende Saison und Vorsaison); Statusmodell (Zu wenig Daten, AWD-Absicherung, Gespielt nach Anpfiff + 2 h, kein Nachrücken in den Top Anomalien, „Werte ab …“ auf allen Seiten, Sonderspiel-Nummer und Zählform); 48-Stunden-Grenze; Dashboard angepasst | keine |
| **0.21 Neue Website** | Templates, Sprachen, Adressen, SEO | Templates T1–T7, T9–T11 nach den Entwürfen; DE/EN mit Anzeigenamen je Sprache; Adressen `/de/`, `/en/`, 301, Canonical, hreflang, 404, 503; Indexierungsregeln, robots.txt, Sitemap; Titles/Descriptions/Social/JSON-LD; Tabs ohne JS, Fokus, Kontraste, axe-core; Caching; Excel-Download Methodik | Texte Archiv/Glossar, offene Glossar-Vorschläge |
| **0.22 Daten nach jedem Spiel** | Import ohne Freigabe | Lauf nach jedem Spiel (Anpfiff + 2¼ h) mit Wiederholung, Kontrolllauf 04:00, Backups gestaffelt, Ereignisprotokoll (`06`, 10.2; Zuschnitt Carsten 20.11.2026) | – |
| **0.23 E-Mail & Überwachung** | Alarme, Statusmail, Kontakt | Postfach `info@` mit Alias `alert@` (Hostinger), Alarme sofort (Import, Kontingent, Schnappschuss, Datei-Prüfung), Server-Überwachung (Festplatte, Arbeitsspeicher, CPU, eigene Container; Warnung/Kritisch), wöchentliche Statusmail, Kontaktformular-Versand | Postfächer und Zugangsdaten in `.env` |
| **0.24 Qualität** | Layout-Anpassungen, Qualitätsrunde Front- und Backend | Kleine Layout-Anpassungen aus der Prüfung von 0.23 (sonst 0.23.1); Review Frontend (SEO, Pagespeed, Ladezeiten, Technik; **Mobile first, app-nahes Erlebnis**) und Backend mit ChatGPT; Befunde nach Freigabe beheben; Gegenrechnung und Vollvergleich vorher/nachher (Entscheid Carsten 24.11.2026) | Review-Ergebnisse |
| **0.25 Einwilligung** | Cookies, Analytics | Cookie-Hinweis und Cookie-Einstellungen; Tag Manager und GA4 nach Zustimmung; Search Console | GA4-/GTM-IDs |
| **1.0 Qualität & Livegang** | Prüfung, Korrekturen, Umschalten | Qualitätschecks (Compound Engineering, Web Quality Skills, Lighthouse, axe mit echten Daten); Befunde beheben; Domain umschalten, `/` → `/de/`, Vorschau-Passwort weg, `index_ab` setzen, Sitemap einreichen | Impressum mit Projektadresse, juristische Prüfung DE/EN, Nutzungsrechte API-Football, Hosting-Angabe |

Danach: **Prognose gegen Ergebnis** auf der Spielseite (je Kennzahl Wert vor dem Spiel aus dem Schnappschuss und tatsächlicher Wert, „bestätigt / nicht bestätigt“; Wunsch Carsten 20.11.2026, nach Abschluss der Releases bis 1.0) · Rückblick für Fans (Version 2/3) · E-Mail-Benachrichtigung über den Alarm hinaus · Phase 2: Wettquoten, Verletzungen, Tabellenstände · Phase 3: primäre Auffälligkeit je Spiel, neue KPIs · Rundum-Prüfung des Codes.

| Version | Etappe | Inhalt | Eingespielt | Git | Tests |
|---|---|---|---|---|---|
| 0.23 | E-Mail und Überwachung | Mailversand über Hostinger (alert@, info@), Daten-Alarme (Import, Kontingent, Schnappschuss, Datei-Prüfung, Freigabe, Entscheid, Statistik, Laufzeiten), höchstens 3 Mails je Alarm, Statusmail Montag 06:00, Server-Prüfskript (cron, jede Minute), Laufzeiten VPS/Domain/Postfach, Kontaktformular aktiv, Testmails nach jedem Release, Läufe heute mit Partien | 24.11.2026 | `efcc976` | grün (GitHub), Server bestanden |
| 0.24 | Qualität und Sicherheit | Reviews Front-/Backend (Prüfprotokoll `docs/tests/pruefprotokoll_0.24_reviews.md`): Seitenspeicher je Minute, HTTP-Zeitlimit und Längenprüfung, Permissions-Policy, Dashboard-Adresse nicht fälschbar, Kontakt-Bremse atomar, kein gemischter Datenstand, ZIP-Weg entfernt, no-new-privileges, Speichergrenzen, Komprimierung und HSTS (Traefik-Label), requests 2.32.5; Manifest und Icons, theme-color, 44 px, Index ab 6 von 8 Kennzahlen, ohne SportsEvent; zwei Hinweistexte (Design 508) | 25.11.2026 | `acf1c60` | grün (GitHub), Server bestanden |
| 0.25 | Auswertung nach dem Spiel | Spielseite zeigt nach dem Endstand die Auswertung (Entwurf Auswertung_D): Ligadurchschnitt · Erwartungswert · Tatsächlich, „Bestätigt/Nicht bestätigt/Bewertung folgt“ nach Regelwerk 11.1 (Vergleich mit dem Ligadurchschnitt, `core/auswertung.py`), Halbzeit, Box „Statistisch auffällig ab“; neue gespielte Kachel mit Toren und Bilanz; Statistik-Korrektur erkannt (`*.ist.json`); Texte 25.11. (Spielseite vor dem Spiel, Startseite, Methodik, Glossar, Legende), „Beide Teams treffen“ ohne Nachkommastellen, Liga im Satz | 25.11.2026 | `9b84183` | grün (GitHub), Server bestanden (zweiter Anlauf nach Befund A7) |
| 0.48 | Robustheit und Effizienz | Befunde 11–15 der Code-Prüfung Paket 2: Antwort der Rechenaufgabe nur mit Ziffern (`09`, 6), Laufzeiten mit Datum in Anführungszeichen und ohne Abbruch bei unlesbaren Einträgen (`09`, 5), Daten-Alarme ohne Abbruch bei fehlender Spiel-ID (`09`, 3.1), Datenmonitoring und Statusmail übergehen beschädigte Zeilen im Ereignisprotokoll (`08`, 12), Statusmail wird in derselben Woche nachgeholt (`09`, 4); Code-Review durch ChatGPT (02.01.2027): Spielplan im Import-Dienst nur bei neuem Dateistand lesen (`faellig()` 214 ms → 0,05 ms, 300 Tage verglichen ohne Abweichung; `06`, 10.2 B1), Datenspeicher der Website mit einer Rechnung je Schlüssel und Verdrängung der ältesten (`08`, 3), gemeinsame Lesehilfe `core/jsonio.py`; requests 2.34.2 (Dependabot); Tests in `tests/test_release_048.py` | 02.01.2027 | `4784f95` | grün (GitHub, lokal 1’255), Server bestanden (1’226, 24 übersprungen) |
| 0.47 | Code-Prüfung Paket 2, Release 29 | Befunde 1–9 der Code-Prüfung von Website, Betrieb und Werkzeugen: SEO-Seite nur mit Adressen und Seitenzahlen aus dem Bericht (`10`, 9.3), Rückfrage beim Einspielen auch für die Module der Server-Überwachung, Excel der Methodik im Seitenspeicher, Alarm-Mail bei höherer Stufe und Entwarnung werden nachgeholt (`09`, 3.3), Marke `EINSPIELEN_OFFEN` nach Rückweg und veraltet entfernt (6.1), harter Abbruch des Prognose-Controllings als Fehler (`09`, 4.2), GA4-Abruf als eigener Prozess (`08`, 13.3), Seitenspeicher mit Sperre je Seite, höchstens 4 Rechnungen, Verdrängung der ältesten (`08`, 3); Showcase-Texte Release_29 B1–B4 (Saison im Prognose-Controlling aus den Daten), Zurück-Link „KI-Agenten & Automatisierung“; Codezeilen 13’925 / 7’678 und „> 1’200 Testfälle“ (8.1); Tests in `tests/test_release_047.py` | 02.01.2027 | `a8fce71` | grün (GitHub, lokal 1’224), Server bestanden (1’195, 24 übersprungen) |
| 0.46 | Prognose-Controlling, Release 27/28 | Rechnung nach Regelwerk 11.6 (`core/prognose.py`, R1, R2), `import/prognose.json` vom Import-Dienst als eigener Prozess bei neuem Dateistand (`betrieb/prognose.py`, `09`, Abschnitt 4.2), Showcase-Seite `/showcase/ki-automation/forecast` DE/EN (`08`, Abschnitt 14); KI-Seite: 01 Besucher, 02 Daten, Karte 04 verlinkt und im Betrieb; Projekt-Kachel; Zeitraum „Spiele je Liga“ aus den Daten; y-Achse „Besucher im Verlauf“; Rückbau U1 („Nicht eingestuft“ wieder hellgrün/hellrot); Tests in `tests/test_prognose_046.py`, `tests/test_release_046.py` | 31.12.2026 | `bf8f331` | grün (GitHub), Server bestanden; erste Berechnung 13:35, 23 Zeilen |
| 0.45.1 | Korrektur der Tests | Tests zu S3 (Rückfrage beim Einspielen) ohne git übersprungen wie `tests/test_einspielen.py` – 0.45 stoppte auf dem Server in Schritt 4 und ging nicht in Betrieb; Test dafür in `tests/test_release_045.py` | – | – | grün (lokal 1136) |
| 0.45 | Sicherheit, UX-Review Release_27 | Sicherheit (Phase 2, `docs/tests/pruefprotokoll_sicherheit_0.45.md`): Zwischenspeicher der Website nur nach genutzten Angaben, Anfragebremse 10/50, Datensätze `/daten/` nur in der Vorschau, Formulare nur von der eigenen Website, Rückfrage in `einspielen.sh` bei Steuerdateien; Website: „Nicht eingestuft“ grau und schraffiert, Legende „Nicht auffällig“ als Chip, Teamnamen nur an weichen Trennstellen (`website.toml`, `[trennstellen]`), Auswertung unter 1100 px untereinander; Tests in `tests/test_release_045.py` | – | – | nicht in Betrieb (Tests auf dem Server, siehe 0.45.1) |
| 0.44 | Code-Prüfung Paket 1 (SEO-Agent), WebPage auf der Spielseite | Code des SEO-Agenten, der Showcase-Seite und des Reiters mit dem code-simplifier vereinfacht (8 Dateien; Vergleich vorher/nachher mit 160 Ausgaben gleich); Spielseite mit `WebPage` im JSON-LD (fehlte seit 0.24, Befund der Prüfung 22); Zahlen der SEO-Anzeigen kaufmännisch gerundet (`pruefungen.dezimal`), Klickrate × 100 zuerst, Veränderung mit Brüchen; Text im Reiter, Übersicht des Moduls; Tests in `tests/test_release_044.py` | 29.12.2026 | `0f46735` | grün (GitHub, lokal 1105), Server bestanden |
| 0.43 | lastmod in der Sitemap, SEO-Agent: Prüfungen hreflang und strukturierte Daten | `lastmod` je Sitemap-Eintrag und im Index, gemessen über einen Fingerabdruck des Hauptinhalts (`website/lastmod.py`, eigener Prozess nach dem stündlichen Schnappschuss-Lauf, Datei `import/seo/lastmod.json`); SEO-Agent: Prüfung 21 „hreflang“ (Indexierung) und 22 „Strukturierte Daten“ (OnPage, mit Rich-Results-Ergebnis der URL-Prüfung, neue Spalte `rich`), `lastmod` in „Sitemap-Inhalt“, „von Google zuletzt gelesen“, 8 neue Empfehlungsregeln (DE/EN), Score mit 22 Prüfungen; Tests in `tests/test_release_043.py` | 21.12.2026 | `fde2c89` | grün (GitHub, lokal 1096), Server bestanden (1081) |
| 0.42 | SEO-Agent Teil 3 (Showcase-Seite), Methodik Release_26 | Öffentliche Seite `/showcase/ki-automation/seo-agent` (DE/EN) nach dem Entwurf Showcase_G_SEO_Agent: SEO-Control-Center mit 7 Bereichen, Score, 20 Prüfungen, Empfehlungen, Indexierung, Technik, OnPage, Google-Suchleistung, Performance, Detailspalte je URL; echte Daten aus `bericht.json`/`empfehlungen.json`, nur lesend, ohne JavaScript, 50 Zeilen je Seite; Karte 03 verlinkt, Chip „Im Betrieb“; Methodik: zweiter Satz unter „Wann gilt ein Wert als auffällig?“ gestrichen; Tests in `tests/test_release_042.py` | 18.12.2026 | `43eac09` | grün (GitHub, lokal 1075), Server bestanden |
| 0.41 | SEO-Agent Teil 2 (Empfehlungen) | Empfehlungen aus 34 Regeln je Befund und Seitentyp mit Dringlichkeit, Anzahl, Beispielen und „Was tun“ (DE/EN); OpenAI formuliert nur die Texte (`SI_OPENAI_KEY`, Modell `gpt-5.4-mini`, nur bei geänderten Fakten, sonst Regeltexte); Status Offen/In Arbeit/Erledigt/Bewusst belassen, „Erledigt (behoben erkannt am …)“ und Wiederöffnen durch den Agenten, Änderung im Reiter über `import/anfragen/` und den Import-Dienst; Verlauf (Score je Woche, Statusänderungen); Regel B5: veralteter Google-Stand → Warnung statt Fehler; URL-Prüfung mit 5 gleichzeitigen Anfragen, ohne zweiten Durchgang am Montag; Reiter: Aufteilung „Nicht indexiert“, Teilwerte ohne Umbruch, CSV; Zugangsprüfung mit OpenAI; Tests in `tests/test_release_041.py` | 17.12.2026 | `82b7c8c` | grün (GitHub, lokal 1058), Server bestanden |
| 0.40.1 | Befunde des SEO-Agenten | Archiv: Pfeil zurück führt auf die Spieltag-Seite, wenn der vorherige Spieltag noch nicht begonnen hat (vorgezogenes Spiel; vorher 404, LaLiga 22/23); Sitemap: Fenster der Spieltag-Seite je Liga und Tag einmal statt je Spiel (Serie A lokal 8,6 s → 2,1 s, Server vorher 15–24 s), fertige Sitemap im Speicher bis zur nächsten vollen Stunde; Vollvergleich 6’396 Datensätze gleich; Tests in `tests/test_release_0401.py` | 17.12.2026 | `17fa8f1` | grün (GitHub, lokal 1044), Server bestanden |
| 0.40 | SEO-Agent Teil 1 (Messung), Sitemap ganze Saison | SEO-Agent (`10_SEO_Agent.md`): eigener Crawler (laufende Saison und feste Seiten), Search Console (Suchanalyse, Sitemaps), URL-Prüfung (bis 1’600 Adressen je Lauf), PageSpeed Insights (typische Seite je Seitentyp); 20 Prüfungen, Qualitätsscore (A3, A11), Zeitplan im Import-Dienst als eigener Prozess, Speicher `import/seo/`, interner Reiter „SEO-Agent“, Zeile in Statusmail und Reiter Datenimport/API (kein Alarm), Zugangsprüfung beim Einspielen; Fehler F1: Sitemap ohne rund 1’000 indexierbare Spielseiten (seit 0.35); Tests in `tests/test_release_040.py` | 15.12.2026 | `868d1d4` | grün (GitHub, lokal 1022), Server bestanden |
| 0.39 | Glossar alphabetisch, Texte Release_24 | Glossar (DE/EN): Begriffe in den vier Bereichen alphabetisch nach dem angezeigten Namen der Sprache (Auftrag Carsten 13.12.2026); Release_24 des Design-Chats (Version 613): Startseite „Wir markieren“ / „We flag“, Englisch „flag“ statt „highlight“, Methodik Ebene 1 mit „Wann gilt ein Wert als auffällig?“, neuen Schritten und „Abweichungen“ statt „Kombinationen“, Rechenbeispiel +23,27 %; Tests R1–R4; `RELEASE.md` mit kurzem Blick auf Systemstatus und Alarme vor dem „j“; Test G1–G2 | 13.12.2026 | `98e8dd7` | grün (GitHub, lokal 1009), Server bestanden (994) |
| 0.38.1 | Lebenszeichen in Schweizer Zeit | Fehler aus 0.38 behoben: Das Prüfskript verglich das Alter des Lebenszeichens (`import/lebenszeichen`) mit der Uhr des Servers (UTC) und meldete es eine Stunde zu alt → Fehlalarm „Import-Dienst meldet sich nicht“ (kritisch) und „Systemstatus: Störung“ im Showcase; Test S5 | 10.12.2026 | `59d6b37` | grün (GitHub, lokal 1000), Server bestanden (Abschlussfrage versehentlich mit „n“ beantwortet, Stand läuft) |
| 0.38 | Befunde im Betrieb | Server-Überwachung in Schweizer Zeit (Dashboard meldete die Messung fälschlich als „älter als 5 Minuten“); vom Mailserver als Spam abgelehnte Kontaktnachrichten nur als Hinweis, ohne Alarm; Server-Updates sichtbar (bereit, davon Sicherheit, „Neustart nötig“ seit, Livepatch, Start des Servers) im Dashboard und in der Statusmail, Warnung erst nach 14 Tagen ohne Neustart; bedingter Neustart Dienstag 02:30 (`--neustart-wenn-noetig`); Anleitung 6.9; Tests S1–S4 | 10.12.2026 | `a71122f` | grün (GitHub, lokal 999), Server bestanden |
| 0.37 | Zurück-Link im Showcase, Korrekturfenster 14 Tage | Datenimport: Korrekturfenster R1 14 statt 7 Tage (Entscheid Carsten 09.12.2026); Showcase-Seiten KI und Projekt (DE/EN): Link „Zurück zur Übersichtsseite“ im Hero zur Showcase-Startseite (Release_23 des Design-Chats, Entwurf 598); Hero bleibt 470 px; Punkte A (Untertitel, 0.34) und C (Karte 02, 0.33) schon umgesetzt; Tests Z1–Z3 | 09.12.2026 | `9433f67` | grün (GitHub, lokal 984), Server bestanden (969) |
| 0.36 | Wetttyp-Mix der Top Anomalien | Top Anomalien und Startseite „Die auffälligsten Spiele“: höchstens zwei Einträge je Kennzahl (Wetttyp) zusätzlich zu höchstens zwei je Liga; ist der beste Wetttyp einer Begegnung vergeben, tritt sie mit dem nächstbesten an; nach einem Übersprung nur noch Ersatz mit Signalqualität „stark“, sonst Auffüllen ohne Grenzen (Regelwerk v2.9, 2.6); Testfälle P23 und W15 neu; Einspiel-Skript wartet auf die Startadresse; Tests M1–M3 | 01.12.2026 | `760a7d1` | grün (GitHub, lokal 975), Server bestanden (960; zweiter Lauf nach Verbindungsabbruch); danach Server-Updates und Neustart |
| 0.35 | Ganze Saison im Index, Betrieb | Spielseiten der Saison 2026/27 auch vor dem Livegang im Index (`spiele_index_saison`); Container ohne root (Benutzer 10001); Platzhalterseite nur noch für den Rückweg; Glossar „jeder Mannschaft“; Showcase-Zahlen 9’771 / 5’938 / > 950 Tests; Prüfung mit ruff (unbenutzte Importe, Datei-Handle); Tests S1, C1, C2 | 01.12.2026 | `b81fb31` | grün (GitHub), Server bestanden (955); Container als Benutzer 10001, Platzhalterseite gestoppt |
| 0.34 | Startseite nach Browsersprache, Partien im Importprotokoll | `/` leitet nach `Accept-Language` vorübergehend (302) auf `/de/` oder `/en/` weiter (Deutsch zuerst → DE, sonst EN, ohne Kopfzeile DE); Einspiel- und Rückweg-Skript akzeptieren 302; Dashboard „Datenimport/API“: Partien auch im Protokoll der letzten 14 Tage; Showcase KI-Seite ohne Untertitel der Gruppen (Release_22); Besuchermonitoring: „Kontaktformular-Conversion“, Hinweis zur Messdauer bis 26.01.2027 (Release_21 Nachtrag 2); Tests L1–L3, P1, K1, B1–B2 | 01.12.2026 | `5f87688` | grün (GitHub), Server bestanden (952; zweiter Lauf nach dem alten Skript, das 302 noch nicht kannte) |
| 0.33 | Besuchermonitoring, Teil 2 Dashboard | Täglicher Abruf aus GA4 (05:30, drei Zeiträume mit Vorzeitraum, `import/besucher/besucher.json`), Alarm bei gescheitertem Abruf, Dashboard `/showcase/ki-automation/visitors` (DE/EN, nur Desktop, ohne Datumsfelder und Demo, Regeln geringe Fallzahl), Karte 02 verlinkt; Entscheide V5, V6, V9, V10 | 01.12.2026 | `295b3de` | grün (GitHub), Server bestanden |
| 0.32 | Besuchermonitoring, Teil 1 Messung | GA4-Ereignisse `contact_form_success` (nur nach erfolgreichem Versand, signiertes Kennzeichen), `cta_click`, `methodik_read_half`; Server-Zähler der Kontaktanfragen (nur Zeit und Sprache); Zugriff auf die GA4 Data API mit Dienstkonto (Schlüssel nur in `geheim/`), Prüfung beim Einspielen; Entscheide V1–V8 (`08`, Abschnitt 13) | 28.11.2026 | `e496019` | grün (GitHub), Server 881 bestanden; GA4-Zugriff bestätigt (nach Aktivieren der Data API), drei Ereignisse in der Echtzeit-Ansicht und Zähler geprüft |
| 0.31 | Showcase Englisch | Showcase auf Englisch (`/en/showcase…`, Texte Release_16/18) mit Sprachauswahl im Kopf, kompakter Hero (Design 582), englisches Vorschaubild; Archiv ohne Legende und Zählung, wenn alle Partien gespielt sind (Release_17); „Wie lese ich das?“ nach dem Spiel mit fünf Einträgen (Release_19 mit Korrekturen) | 26.11.2026 (Donnerstag, Angabe Carsten 28.11.2026) | `685338b` | grün (GitHub), Server bestanden |
| 0.30.1 | Showcase Zeitzonen | Datenstand und Server-Werte im Showcase-Dashboard in Schweizer Zeit (Änderungszeit statt Feld „zeit“), Website-Symbol PNG 192 px | 26.11.2026 | `fa4221c` | grün (GitHub), Server bestanden |
| 0.30 | Showcase | Vier Showcase-Seiten nach Design 575 (noindex, nur Deutsch, nicht von der Plattform verlinkt), Dashboard „Datenmonitoring“ mit Live-Werten; Backend: Tagesverlauf der Datenprüfung, Verfügbarkeit je Tag, release.json; enthält 0.29 (englische Texte nach Release_14, D1/D2) | 26.11.2026 | `a38a0fb` | grün (GitHub), Server bestanden |
| 0.28 | Cookie-Hinweis und Google Analytics | Cookie-Hinweis und Cookie-Einstellungen nach den Entwürfen, GA4 (`G-9XH0LGQLQ7`) erst nach Zustimmung und nur öffentlich, Widerruf löscht `_ga`; Tests E1–E7 mit Browser-Test | 26.11.2026 | `4069af4` | grün (GitHub), Server bestanden; GA4-Echtzeit: 1 Nutzer (Schweiz) nach Zustimmung |
| 0.27.1 | www leitet weiter | Router `soccerwww` mit Zertifikat, dauerhafte Weiterleitung auf die Adresse ohne www | 26.11.2026 | `cacbb83` | grün (GitHub), Server bestanden; `https://www…/en/` → 308 auf `https://soccer-intelligence.com/en/` |
| 0.27 | Livegang | Website öffentlich unter `/` (Container `soccer-website`, Router-Priorität 40, eigene Middlewares), `index_ab` 26.11.2026, Archiv der laufenden Saison im Index und in der Sitemap, keine Zeitreise auf der öffentlichen Seite; Einspielen/Rückweg/Überwachung/Statusmail für die Website; Texte zu „bestätigt“; Fehler im Rückweg (301) behoben | 26.11.2026 | `d6f712f` | grün (GitHub), Server bestanden; Livegang-Befehl 301/200/200/200/401; PageSpeed mobil 100 |
| 0.26 | Frühere Spieltage und Feinschliff | Link „Frühere Spieltage ansehen“ (Spieltag − 1, am 1. Spieltag keiner), Archiv mit den neuen gespielten Kacheln, Auswertung: Hinweis nur bei Ausnahmen, zwei getrennte Tabellen, „Kein Ligadurchschnitt – feste Marke 2,5.“; Fall C „Hinweis für kommende Spiele“, Chips rechtsbündig, lange Teamnamen umbrechen; `tools/impressum_einrichten.sh` (Design 550, Beschlüsse 53–58) | 25.11.2026 | `94d32f7` | grün (GitHub), Server bestanden |
| 0.22 | Daten nach jedem Spiel | Lauf nach jedem Spiel (Anpfiff + 2¼ h) mit Wiederholung, Übernahme ohne Freigabe (kritische Spiele einzeln zurückgehalten), Kontrolllauf 04:00, Backups gestaffelt, Ereignisprotokoll; Reiter Datenimport/API mit „Läufe heute“; Aufsteiger-Namen, Athletic Bilbao, Glossar freigegeben, Startseite ohne Datenstand-Zeile | 20.11.2026 | `1701bc6` | 699 |
| 0.21.2 | Entwürfe 20.11., zweite Lieferung | Spielseite: grüne Schaltfläche „Alle Spiele des Spieltags“, Textlink zur Methodik, ohne Zeitzonen-Hinweis; Spieltag-Kopf ohne „Aktueller Datenstand“ und niedriger; Startseite: SEO-Box eigener Block, Chip neben der Kennzahl; Methodik-Schaltfläche mit Umbruch nur mobil | 20.11.2026 | `9efe682` | 664 |
| 0.21.1 | Entwürfe 20.11. | Kräftigere Grüntöne, Spielseite ohne „Weitere Spiele“, Methodik-Einstieg als Karten, mobil einzeilige Navigation und Tabellen ohne Scrollbalken; Vorschau weiterer Spieltage heute + 5 statt + 6; Entwurf Abfrageplan (`06`, 10.2) | 20.11.2026 | `273b969` | 697 |
| 0.21 | Neue Website | Website-Vorschau nach den Entwürfen P1, Deutsch/Englisch, Adressen `/de/` `/en/` mit 301/302/404, Archiv je Spieltag, Methodik mit Excel-Download, Glossar, Kontakt, Impressum, Datenschutz, 404; Index-Regeln, Sitemap, robots.txt, JSON-LD; Caching, 503; axe-core ohne Befund; Anzeigenamen je Sprache | 20.11.2026 | `006a150` | 696 |
| 0.20 | Fundament | Signalqualität stark/mittel/gering; Schnappschuss je Spiel; Statusmodell (gespielt ab Anpfiff + 2 h, kein Nachrücken, „Werte ab“ auf allen Seiten, Zu wenig Daten, AWD-Absicherung, Sonderspiel-Nummer, Zählform); 48-Stunden-Grenze; ein Importstand für Dashboard und Website | 20.11.2026 | `10fa028` | 645 |
| 0.19.1 | Nach Abnahme 0.19 | Texte Top Anomalien und Sensitivitätsanalyse, Reiter getauscht, Schwellen je Liga sichtbar, KPI 03 bei 0,00 %, Schusssumme als Hinweis, Cache-Versionsnummer der Website, Bereinigungen B1, B3–B6, Gegenrechnung Prognosewert | 19.11.2026 | `537b4a4` | 627 |
| 0.19 | Prognosewert | Auffälligkeit und Prognosewert statt leicht/stark: Schwellen je Liga, KPI und Richtung (23), Top Anomalien mit Liga-Mix, Sensitivitätsanalyse mit Prognosewert, Erklärfeld und Schwellenvorschlag | 18.11.2026 | `cd45076` | 619 |
| 0.18 | Website: drei Seiten | Startseite (1d), Spieltag (3d) und Matchdetail je Paarung (2i) genau nach den Entwürfen; Entscheidungen Q1–Q7; Foto nur auf dem Server (`website-bilder/`); Vorladen beim Start | 17.11.2026 | `fbdd5d9` | 617 |
| 0.17 | Website: Spieltag | Öffentliche Website als Vorschau unter `/vorschau` (Container `soccer-vorschau`, Passwortabfrage): Design-Grundlagen, Schriften selbst gehostet, Sprachdatei mit ß, Seite Spieltag mit Tabs, Kacheln, Pausen, Datenstand, Zeitreise | 17.11.2026 | `49c2056` | 600 |
| 0.16 | Kommende Spieltage | Ligaseiten mit Abschnitten je Spieltag, Spalte Datum, gespielte Spiele grau, „Werte ab“, Pausen-Boxen, Datenstand, Pfeile vorwärts 2; Top Anomalien je Liga der nächste Block vor dem Anpfiff; Vorschau im Reiter Datenimport/API | 16.11.2026 | `5b1e949` | 563 |
| 0.15.2 | Anmeldemaske | Anmeldemaske statt Browser-Passwortabfrage (Benutzername, Passwort-Hash in .env, 12 h, Sperre nach Fehlversuchen, Anfragebremse), Einspielen mit schnellen Tests; Nachtrag: Seitentest mit Anmeldung | 16.11.2026 | `47d54ca` | 479 |
| 0.15.1 | Code-Prüfung | Übergabe-Protokoll und Prüfsummen bei der Übernahme, eindeutige Backups, negative Werte, Vorladen im Hintergrund, schneller Testlauf, Bereinigungsliste | 16.11.2026 | `88a3066` | 470 |
| 0.15 | Datenimport nach Reviews | Spielplan v2.1 (Status nur aus der API, Nachholspiele mit KPIs, Termin, Vorsaison), Ergebnis-Import R1–R9 (Korrekturfenster, Entscheide, Endstand gegen Tor-Ereignisse, Plausibilität, Zuordnungsdatei), täglich, Reiter Blöcke A/B | 16.11.2026 | `a4367eb` | 459 |
| 0.14.1 | Datenimport, Nachtrag | Teamnamen mit ü und Akzenten (10 Teams), Einspiel-Skript macht nach Abbruch weiter, Statustext | 15.11.2026 | `1408c50` | 442 |
| 0.14 | Datenimport | Datenimport über API-Football: Container soccer-import, Reiter Datenimport/API mit Freigabe, Spielplan aus der API, Teamnamen der API, Status „abgebrochen“ | 15.11.2026 | `8260056` | 441 |
| 0.13 | Neue Schwellen | Gültige Schwellen positiv/negativ getrennt, KPI 03 je Liga; Sensitivitätsanalyse nach Entwurf C (vier Zeilen je KPI, Bewertung auch für stark) | 14.11.2026 | `89128e5` | 428 |
| 0.12 | Sensitivitätsanalyse | Spielwiese ersetzt: vier Schwellen je KPI, Häufigkeit mit Spieltagsabdeckung, Ergebnisqualität gegen Grundquote mit Wilson-Spanne und Empfehlung | 12.11.2026 | `1482bc3` | 398 |
| 0.11 | Neue Datenbank | Datenbank 2018/19–2026/27, Referenzsaison, neue Saisonauswahl, Warnung „Saison fehlt“ | 10.11.2026 | `034e57a` | 376 |
| 0.10.1 | GitHub | GitHub als einzige Quelle: einspielen.sh github, automatische Tests, robuster Rückweg | 10.11.2026 | `20275e9` | 350 |
| 0.10.1 | Skript | Einspiel-Skript `tools/einspielen.sh`, Rückweg `tools/zurueck.sh` | 09.11.2026 | `0dafea3` | 348 |
| 0.10.1 | Doku | Dokumentation zusammengeführt (nur Doku, kein Code) | 08.11.2026 | `0d4d856` | – |
| 0.10.1 | I.1 Nachtrag | Simulation: Info-Fenster, Schwellen in der Ergebnisqualität, neue Saisonauswahl | 08.11.2026 | `9684edb` | 345 |
| 0.10 | I.1 | Simulation – Spielwiese: Häufigkeit und Ergebnisqualität je KPI mit eigenen Schwellen (Regelwerk 11) | 08.11.2026 | `dbd90c5` | 345 |
| 0.9.2 | H.2 | Stabilität (zweite Code-Prüfung, S1–S6) | 08.11.2026 | `291eeac` | 319 |
| 0.9.1 | H.1 | Aufräumen und Tempo (erste Code-Prüfung) | 08.11.2026 | `b5a7ea8` | 287 |
| 0.9 | H | KPI 05–09, zwei Nachkommastellen, Top Anomalien über KPI 02–09, Schwellen-Datei | 08.11.2026 | `51e595b` | 260 |
| 0.8 | F | Vier Ligen (Serie A, LaLiga), unabhängige Gegenrechnung | 07.11.2026 | `cc00dd9` | 171 |
| 0.7 | E | Dashboard unter `/dashboard` mit Passwort, Platzhalter unter `/` | 31.10.2026 | `64a684b` | 152 |
| 0.6 | D | Top Anomalien | 31.10.2026 | `1a1c527` | 145 |
| – | C, Anpassungen | Spieltag-Pfeile, Navigation, Referenz-Datenbank für Tests | 31.10.2026 | `4c3be5c` | 140 |
| – | C | KPI 01–04, Häufigkeit der Anomalien | 31.10.2026 | `8cb5f0f` | 126 |
| – | B | Spielplan, aktueller Spieltag, Datenqualität | 31.10.2026 | `ff4fbe8` | 72 |
| – | A | Datenbank einlesen und prüfen (Schritt 1) | 31.10.2026 | `ffec276` | 26 |

- **Rückweg** zu einer Version: Abschnitt 6.1.
- **Prüfprotokolle** grösserer Etappen: `docs/tests/pruefprotokoll_*.md`.
- **Frühere Anleitungen** (`ANLEITUNG_*.md`): seit 09.11.2026 durch `RELEASE.md` und Abschnitt 6.1 ersetzt. Sie bleiben im Git-Verlauf erhalten.
- **Daten:** Datenbank SHA-256 `3a258961…` (2018/19–2026/27, bereinigt mit API-Football und football-data.co.uk, aktiv seit 15.11.2026; vorher `451348b6…`), `02_Datenbasis.md` Abschnitt 4e; Prüfprotokolle `docs/tests/pruefprotokoll_api.md` und `pruefprotokoll_datenbank_2018-2027.md`. Spielplan mit vier Blättern (`04_Spielplan.md`).

---

## 1. Projektziel

Fussball-Analyseplattform auf Basis historischer Spieldaten (Bundesliga, Premier League, Serie A, LaLiga). Auffälligkeiten („Anomalien“) anstehender Partien werden erkannt und angezeigt. Lernprojekt, nicht kommerziell.

Ausbaustufen:
1. Excel-Datenbank, von Carsten gepflegt.
2. Internes Dashboard mit allen anstehenden Partien und Analysen.
3. Öffentliche Website (Mobile First), als eigenes Projekt, das einen Datenexport des Rechenkerns anzeigt.

---

## 2. Grundsatzentscheidungen

| Datum | Entscheidung |
|---|---|
| 18.11.2026 | **Begriff „Prognosewert“ wird „Signalqualität“** (Carsten): Stufen **stark / mittel / gering** statt hoch / mittel / gering, im Dashboard und auf der Website, in Code, Schwellendatei, Doku und Designs. Umgesetzt in 0.20 (Vollvergleich: Werte gleich, nur „hoch“ → „stark“). Achtung: „stark“ meinte bis 0.18 die Grösse der Abweichung (leicht/stark); ab der Umsetzung nur noch die Signalqualität. |
| 18.11.2026 | **Nach Abnahme 0.19 (Carsten):** Text unter den Top Anomalien mit Zwischentiteln (Wortlaut Carsten mit zwei Präzisierungen), Reiter Sensitivitätsanalyse vor Datenqualität, Erklärtexte der Sensitivitätsanalyse überarbeitet, Schwellen je Liga unter dem Feld, Zeilen ohne Schwelle bleiben leer (keine Vorbelegung), KPI 03 bei genau 0,00 % mit eigenem Satz, Aufsteiger-Anzeige bestätigt, „Schüsse < aufs Tor + daneben“ nur noch Hinweis, Cache-Versionsnummer der Website, Bereinigungen B1, B3–B6 in 0.19.1. |
| 18.11.2026 | **Auffälligkeit und Prognosewert** statt leicht/stark (Carsten, nach Gegenprüfung durch ChatGPT und Prüfrunde): Schwellen je Liga, KPI und Richtung nach fester Regel aus der Sensitivitätsanalyse (Funktioniert mit Rand > +2 Pp., stabil in zwei Dritteln der Saisons, Prognosewert hoch/mittel/gering), keine Handanpassung, Top Anomalien nach Prognosewert mit Liga-Mix, Neuberechnung einmal pro Saison mit Freigabe über GitHub. Details: KPI-Regelwerk 2.2, 2.6, 11; `docs/tests/pruefprotokoll_prognosewert.md`. |
| 09.11.2026 | **GitHub ist die einzige Quelle** (Carsten): Änderungen entstehen nur noch auf GitHub (Claude Code mit dem Repository verbunden, Pull Request mit automatischen Tests, Freigabe durch Carsten mit „Squash and merge“). Der Server holt mit `tools/einspielen.sh github` ab und ändert selbst nichts mehr. Das Paket `release.zip` bleibt als Ersatz (Abschnitt 6.1). *Seit 0.24 entfernt (Entscheid Carsten 24.11.2026).* |
| 08.11.2026 | **Neue KPIs:** 5 Frontend-KPIs (05 Ecken, 06 Tore 1. HZ, 07 Tore 2. HZ, 08 Beide Teams treffen, 09 Schüsse aufs Tor) und 4 Simulations-KPIs nur im Backend (10/11 Angriff gegen Abwehr HZ 1/2, 12 Offensivdruck, 13 Abschluss-Effizienz). Schwellen pro Liga und KPI einstellbar (Datei `app/config/schwellen.toml`, Standard ±20/±35 %, kein eigener Tab). Kompakte Liga-Tabelle mit Details per Aufklappen. Reihenfolge: Spezifikation + Testfälle → Etappe H (KPI 05–09) → Etappe I (Simulations-Tab). Details: KPI-Regelwerk v2.0, CHANGELOG. |
| 08.11.2026 | **Etappe H freigegeben (Carsten):** Testfälle KPI 05–09 bestätigt; **alle KPIs mit zwei Nachkommastellen** (auch Abweichung, Einstufung nach gerundetem Wert); **Top Anomalien über KPI 02–09** (bisherige Rangfolge, Gewichtung später); kompaktere Liga-Tabelle mit Aufklappen, Design-Vorschlag vor der Umsetzung. Danach Etappe I: interner Tab zur Schwellen-Analyse je KPI und Liga, Feintuning, Gewichtung der Top Anomalien. Ablauf: md-Dateien → Backup → Design-Vorschlag → Programmieren und Einspielen. |
| 07.11.2026 | **Spieltage mit verlegten Spielen:** Die bestehende Logik für den aktuellen Spieltag bleibt. Spiele, die mehr als 3 Tage ausserhalb des Hauptzeitraums ihres Spieltags liegen, werden im Spielplan als `verschoben` gepflegt (keine KPIs, keine Top Anomalie). Keine Pflege auf Tagesebene, keine Mehrheitsregel. Grundlage: Auswertung 2022/23–2025/26, betroffen unter 2 % der Spiele (`04_Spielplan.md`, Abschnitt 6). |
| 07.11.2026 | Blatt für Italien heisst in Datenbank und Spielplan **`Serie A`** (bisher `Seria A`); der Code wird in Etappe F angepasst. Blattnamen ohne Leerzeichen: `LaLiga`. |
| 06.11.2026 | **Erweiterung auf vier Ligen** (Serie A, LaLiga) als nächster Schritt (Etappe F), vor der Datenlieferung (Etappe G). Reihenfolge: Daten auf den Server → Sicherung in GitHub → Etappe F → Etappe G → neue KPIs → öffentliche Website. |
| 02.11.2026 | **Reihenfolge nach Phase 1:** zuerst die Datenquelle klären, die neuen KPIs können parallel laufen, danach die öffentliche Website. Grund: Teamnamen, IDs, Nutzungsrechte und Spielplan-Pflege beeinflussen die Website. *(Präzisiert am 06.11.2026, siehe oben.)* |
| 31.10.2026 | **Die md-Dateien in `docs/` sind die einzige massgebliche Quelle.** Die Word-Dokumente (`word/`) sind Archiv und werden nicht mehr gepflegt. Änderungen nur noch in den md-Dateien, mit Eintrag im CHANGELOG. |
| 31.10.2026 | **Etappe E:** öffentliche Platzhalterseite unter `/` (Variante b), ein gemeinsamer Zugang zum Dashboard (Benutzername und Passwort nur in `.env`), Hinweis `noindex` für Suchmaschinen. |
| 31.10.2026 | Spieltag-Pfeile in den Liga-Bereichen (je Liga, nicht in die Zukunft, Auswahl in der Adresse); Top Anomalien immer aktueller Spieltag. |
| 30.10.2026 | **Dashboard mit Passwortschutz** unter `https://soccer-intelligence.com/dashboard`. Schutz serverseitig über Traefik für alle Adressen unter `/dashboard`. Zugangsdaten nur als Hash in einer Konfigurationsdatei auf dem Server. Ersetzt die Entscheidung vom 25.10.2026. |
| 30.10.2026 | Startseite `https://soccer-intelligence.com` zeigt bis zur öffentlichen Website weiterhin die **Platzhalterseite** (öffentlich). |
| 30.10.2026 | Bereiche des Dashboards: `/dashboard` = Top Anomalien, `/dashboard/bundesliga`, `/dashboard/premier-league`. Jede weitere aktivierte Liga erhält automatisch einen eigenen Bereich nach demselben Muster (z. B. `/dashboard/laliga`). |
| 30.10.2026 | Das Dashboard bleibt ein reines Ansichts-Werkzeug: keine Funktionen zum Importieren, Bearbeiten oder Verwalten in der App. |
| 30.10.2026 | **Keine Vereinslogos**, weder im Dashboard noch auf der öffentlichen Website (rechtliche Gründe). |
| 30.10.2026 | **Ein KPI-Regelwerk:** gültig ist nur `docs/03_KPI_Regelwerk.md`. `03_KPI_Grundregeln.md` und `docs/kpis/` sind gelöscht. ~~Massgebliche Quelle bleibt das Word-Dokument „Definition der Dashboard-KPIs“.~~ (ersetzt am 31.10.2026, siehe oben) |
| 30.10.2026 | Im Text „Keine Anomalie“ (KPI 02 und 04) steht die Abweichung immer mit Vorzeichen, bei 0,0 % ohne. |
| 28.10.2026 | Ligareferenz über die Spalte `Gameday` (letzte 20 Spieltage). Spalte in der Datenbank ergänzt. |
| 25.10.2026 | Daten werden **nur über die Datei auf dem Server** geändert, nie über die App. |
| 25.10.2026 | **Einzige gültige Datenquelle:** `data/Database-Soccer-Intelligence.xlsx` |
| 25.10.2026 | Spielplan (anstehende Partien) kommt als **eigene Datei** `data/Spielplan.xlsx`, getrennt von den historischen Daten. Aufbau: `04_Spielplan.md` (Datum von / Datum bis, beschlossen 30.10.2026). |
| 25.10.2026 | Start mit abgeschlossenen Saisons 2020/21–2025/26. Die laufende Saison 2026/27 wird nach dem Prototyp ergänzt. |
| 25.10.2026 | Keine externe Fussball-API vorerst. *(Stand 02.11.2026: Eine regelmässige Datenlieferung wird geprüft, siehe `06_Datenlieferung.md`. Noch keine Entscheidung.)* |
| 25.10.2026 | KPIs werden von Carsten definiert, bevor Analysen gebaut werden. Keine KPIs ohne Abstimmung. |

---

## 3. Server

| | |
|---|---|
| Anbieter / Host | Hostinger VPS, `srv1774622.hstgr.cloud` |
| IP | 72.60.132.157 |
| Betriebssystem | Ubuntu 24.04.4 LTS |
| Ressourcen | 48 GB Speicher (16 % belegt), 3,8 GB RAM |
| Domain | https://soccer-intelligence.com |

### Container auf dem Server

| Container | Zweck | Gehört zu uns? |
|---|---|---|
| `football-dashboard` | Soccer Intelligence (Streamlit), unter `/dashboard` | **ja** |
| `soccer-placeholder` | Platzhalterseite unter `/` (nginx, statisch), seit Etappe E; seit 0.27 ungenutzt (Rückweg, Abschnitt 6.7) | **ja** |
| `soccer-import` | Datenimport über API-Football (täglich 04:00, bis 0.14 Montag bis Freitag), seit Version 0.14; kein Zugang von aussen | **ja** |
| `soccer-vorschau` | Vorschau der öffentlichen Website unter `/vorschau` mit Passwortabfrage, seit Version 0.17 (`08_Website.md`) | **ja** |
| `soccer-website` | Öffentliche Website unter `/` (gleiches Programm wie die Vorschau, ohne Passwort und Zeitreise), seit Version 0.27; seit 0.30 auch der Showcase unter `/showcase…` (noindex, nicht von der Plattform verlinkt) | **ja** |
| `article-generator` | Artikeltext-Generator | nein – nicht anfassen |
| `n8n-wxit-n8n-1` | n8n Automatisierung | nein – nicht anfassen |
| `traefik-traefik-1` | Webserver / HTTPS für alle Anwendungen | nein – nicht anfassen |
| Chatbot | Ort unklar (kein eigener Container gefunden) | nein – offen |

### So kommt die Website ins Internet

```
Besucher → https://soccer-intelligence.com/            → Traefik (Anfragebremse, Komprimierung, HSTS, seit 0.27)
                                                                  → soccer-website (Python, Port 8080, nur intern)
           (bis 0.26 und als Rückweg: soccer-placeholder, nginx)
Besucher → https://soccer-intelligence.com/dashboard…  → Traefik (Anfragebremse je Adresse)
                                                                  → football-dashboard (Streamlit, Port 8501, Anmeldemaske)
Besucher → https://soccer-intelligence.com/vorschau…   → Traefik (Passwortabfrage, Anfragebremse, seit 0.17)
                                                                  → soccer-vorschau (Python, Port 8080, nur intern)
```

- Traefik läuft im Host-Netzwerk, erledigt HTTPS/Zertifikat und findet beide Container automatisch über ihre Docker-Labels.
- `www.soccer-intelligence.com` (seit 0.27.1): eigener Router im Container `soccer-website` mit Zertifikat; leitet
  jede Adresse dauerhaft (301) auf dieselbe Adresse ohne www weiter. `http://` leitet Traefik selbst auf `https://` um
  (Grundkonfiguration, Einstiegspunkt `web`), Zertifikate holt Traefik über Port 80 (HTTP-Challenge).
- Bei gleicher Domain gewinnt die längere Regel: Alles unter `/dashboard` geht zum Dashboard, alles unter `/vorschau` zur Vorschau, alles andere zur Platzhalterseite. **Seit 0.27** hat der Router der Website die feste Priorität 40: Sie gewinnt gegen die Platzhalterseite (Priorität = Länge der Regel, rund 30), verliert aber gegen `/dashboard` und `/vorschau` (längere Regeln, über 50). Läuft `soccer-website` nicht, antwortet wieder die Platzhalterseite.
- Antworten des Dashboards und der Vorschau tragen den Hinweis `X-Robots-Tag: noindex, nofollow` (Suchmaschinen sollen nichts aufnehmen). `robots.txt` der Platzhalterseite sperrt `/dashboard` und `/vorschau` zusätzlich. Die Website (seit 0.27) sendet kein `noindex`-Label; welche Seiten in den Index dürfen, steht je Seite (`08_Website.md`, Abschnitt 4.2), ihre `robots.txt` verweist auf die Sitemap.
- Die Vorschau (seit 0.17) ist nur mit der Passwortabfrage des Browsers erreichbar (Traefik BasicAuth, bcrypt-Hash in `.env` als `SOCCER_VORSCHAU_AUTH`, setzen: Abschnitt 6.3). Fehlt der Eintrag, ist `/vorschau` nicht erreichbar.

- Port 8501 ist nur lokal gebunden (`127.0.0.1`), also von aussen nicht direkt erreichbar.
- Traefik liest die Container-Adresse selbständig aus Docker. Ein Neubau des Containers bricht das Routing nicht.

### Zugang (seit Version 0.15.2, 16.11.2026; vorher Etappe E)

- Streamlit läuft unter dem Pfad `/dashboard` (Umgebungsvariable `STREAMLIT_SERVER_BASE_URL_PATH=dashboard` in `docker-compose.yml`).
- **Anmeldemaske im Dashboard** (`app/anmeldung.py`) statt der Passwortabfrage des Browsers (Traefik BasicAuth bis
  0.15.1; auf manchen Arbeitsrechnern gesperrt). Ohne gültige Anmeldung zeigt jede Adresse unter `/dashboard` nur die
  Maske; Navigation, Seiten und die Buttons im Reiter Datenimport/API erscheinen erst danach.
- Ein Zugang (Benutzername und Passwort). Beides steht nur in `.env` auf dem Server: `SI_LOGIN_USER` im Klartext,
  `SI_LOGIN_HASH` als PBKDF2-SHA256-Hash (600'000 Durchläufe, Zufallssalz). Nicht in Git, nicht in der Dokumentation.
  Setzen oder ändern: Abschnitt 6.3. Fehlen die Zeilen, bleibt das Dashboard gesperrt (Hinweis statt Inhalt).
- Nach der Anmeldung bleibt man **12 Stunden** angemeldet (signiertes Cookie, nur über HTTPS, Pfad `/dashboard`).
  „Abmelden“ unten auf jeder Seite. Ein neues Passwort meldet alle Browser ab.
- Schutz vor Durchprobieren: je Adresse nach 5 Fehlversuchen 15 Minuten Sperre, jede falsche Eingabe wartet 1 Sekunde;
  dazu begrenzt Traefik die Anfragen je Adresse (Label `soccerintel-ratelimit` des eigenen Containers).
- Betroffen sind nur die Labels des eigenen Containers `football-dashboard`. Die Traefik-Grundkonfiguration, n8n und alle
  anderen Anwendungen bleiben unverändert. `SOCCER_DASHBOARD_AUTH` bleibt in `.env`, damit ein Rückweg auf 0.15.1 geht.

---

## 4. Projektordner `/docker/football-dashboard/`

```
/docker/football-dashboard/
├── .github/workflows/tests.yml automatische Tests auf GitHub (bei Push und Pull Request)
├── Dockerfile                  Bauplan des Containers (Python 3.12, Streamlit)
├── docker-compose.yml          Container-Konfiguration inkl. Traefik-Labels (Dashboard + Platzhalter + Import)
├── .env                        Zugang zum Dashboard (Benutzername + Passwort-Hash), zur Vorschau (SOCCER_VORSCHAU_AUTH), API-Schlüssel (API_FOOTBALL_KEY) und seit 0.21 Betreiberangaben für Impressum/Kontakt (SI_IMPRESSUM_NAME, SI_IMPRESSUM_ADRESSE, SI_KONTAKT_EMAIL), seit 0.40 Schlüssel für PageSpeed Insights (SI_PAGESPEED_KEY) und Notaus des SEO-Agenten (SI_SEO_AGENT=0, sonst weglassen), nicht in Git
├── requirements.txt            Python-Pakete (Versionen fest); requirements-dev.txt zusätzlich pytest
├── app/                        Anwendung (Aufbau Abschnitt 7)
├── tests/                      automatische Tests; tests/referenz/ = feste Datenbank-Stände für die Testfälle
├── placeholder/                Platzhalterseite unter / (index.html, robots.txt)
├── tools/                      einspielen.sh (Release), zurueck.sh (Rückweg), dashboard_passwort.sh (Zugang), vorschau_passwort.sh (Vorschau, seit 0.17)
├── data/                       nicht in Git: Database-Soccer-Intelligence.xlsx, Spielplan.xlsx (GÜLTIG)
├── import/                     nicht in Git: Datenimport (laeufe/ mit Berichten und neuen Fassungen, roh/ mit API-Antworten, anfragen/, zustand.json); seit 0.32 besucher/ (Zähler der Kontaktanfragen); seit 0.40 seo/ (SEO-Agent: seo.sqlite, bericht.json, zustand.json, zeitplan.json, `10`, Abschnitt 8)
├── website-bilder/             nicht in Git: Foto der Startseite portrait.jpg (seit 0.18, nur lesend in soccer-vorschau)
├── geheim/                     nicht in Git (seit 0.32): ga4-dienstkonto.json, Schlüssel des GA4-Dienstkontos (nur lesend in soccer-import, Abschnitt 6.8; seit 0.40 auch für die Search Console, Abschnitt 6.10)
├── backup/                     Sicherungen, nicht in Git (auch die vor einem Import ersetzten Fassungen, die letzten 30)
├── docs/                       Dokumentation, massgebliche Quelle (md)
├── word/                       Archiv der Word-Dokumente (nicht mehr gepflegt)
├── CLAUDE.md                   Einstieg und Regeln für Claude
├── CHANGELOG.md                Änderungsprotokoll
└── RELEASE.md                  das aktuelle Release (wird mit jeder Änderung ersetzt)
```

**docker-compose.yml:** Die Datei selbst ist massgeblich und wird hier nicht kopiert. Sie enthält vier eigene Container:
- **`football-dashboard`:**
  - `./data:/data:ro`: Die Excel-Dateien sind nur lesbar.
  - Port nur lokal (`127.0.0.1:8501`), Pfad `/dashboard` (`STREAMLIT_SERVER_BASE_URL_PATH`).
  - Traefik-Labels: Anfragebremse und `noindex` (seit 0.15.2 ohne BasicAuth); Anmeldedaten `SI_LOGIN_USER`, `SI_LOGIN_HASH` aus `.env`.
  - Kopfzeile `X-Robots-Tag: noindex, nofollow`.
  - `./import:/import:ro` und `./import/anfragen` (schreibbar, nur für Freigabe-Anfragen) seit Version 0.14.
- **`soccer-placeholder`:** nginx 1.27, nur lesend.
- **`soccer-import`** (seit 0.14): gleiches Image, Befehl `python -m importer.dienst`; schreibt `./data` (nur beim Tausch nach Freigabe), `./import`, `./backup`; keine Labels, kein Port; Schlüssel aus `.env` (`API_FOOTBALL_KEY`, fehlt er, meldet der Reiter „API-Schlüssel fehlt“). Seit 0.32 `./geheim:/geheim:ro` (Schlüssel des GA4-Dienstkontos, `SI_GA4_SCHLUESSEL`). Seit 0.40 startet er die Läufe des SEO-Agenten als eigene Prozesse (`SI_PAGESPEED_KEY`, `SI_SEO_AGENT` aus `.env`, Abschnitt 6.10); seit 0.41 auch `SI_OPENAI_KEY` und optional `SI_OPENAI_MODELL`, und er trägt Statusänderungen der Empfehlungen aus dem Dashboard ein. Seit 0.43 startet er nach jedem stündlichen Schnappschuss-Lauf `python -m website.lastmod` (eigener Prozess, schreibt `import/seo/lastmod.json`, `08`, Abschnitt 10).
- **`soccer-vorschau`** (seit 0.17): gleiches Image, Befehl `python -m website.vorschau`; liest `./data`, `./import` und `./website-bilder` (Foto, seit 0.18) nur; kein Port nach aussen (Traefik intern auf 8080); Traefik-Labels: Pfad `/vorschau`, Passwortabfrage (`SOCCER_VORSCHAU_AUTH` aus `.env`), Anfragebremse, `noindex`; seit 0.21 Betreiberangaben aus `.env` (`SI_IMPRESSUM_NAME`, `SI_IMPRESSUM_ADRESSE` mit „|“ zwischen Strasse, PLZ Ort und Land, `SI_KONTAKT_EMAIL`; fehlen sie, zeigen Impressum und Datenschutz einen Platzhalter).

Die Tests in `tests/test_deploy.py` prüfen diese Punkte automatisch.

### Installierte Versionen im Container

| Paket | Version |
|---|---|
| Python | 3.12.15 |
| streamlit | 1.66.1 |
| pandas | 3.1.0 |
| openpyxl | 3.1.5 |
| google-auth | 2.62.2 (seit 0.32, Anmeldung bei der GA4 Data API) |

Seit Etappe A (31.10.2026) legt `requirements.txt` genau diese Versionen fest (`streamlit==1.66.1`, `pandas==3.1.0`, `openpyxl==3.1.5`).

Kontrolle nach jedem Neubau:

```bash
docker exec football-dashboard pip freeze | grep -iE "^(streamlit|pandas|openpyxl)=="
```

Erwartet: genau die drei Versionen oben. Weicht etwas ab → Ursache klären, bevor weitergearbeitet wird.

---

## 5. Schutzregeln (verbindlich)

1. Nur im Ordner `/docker/football-dashboard/` arbeiten. Ausnahmen: eine Zeile im Zeitplan (`crontab`) von root für das Prüfskript `tools/ueberwachen.py` (seit 0.23, Entscheid Carsten 20.11.2026, F1; Abschnitt 6.6) und eine zweite Zeile für den bedingten Neustart des Servers am Dienstag früh (seit 0.38, Entscheid Carsten 10.12.2026; Abschnitt 6.9). Der Neustart betrifft alle Container des Servers; er geschieht nur, wenn Ubuntu ihn verlangt.
2. `article-generator`, Chatbot, n8n und Traefik nicht verändern oder neu starten.
3. Kein `docker compose down`, keine globalen Docker-Befehle, keine Änderungen an gemeinsamen Netzwerken.
4. Traefik-Labels und Ports nicht ändern (nur mit eigener Freigabe). Letzte Freigabe: Etappe E, 31.10.2026.
5. Vor jeder Änderung: Backup der betroffenen Dateien.
6. Neu bauen nur die eigenen Services: `docker compose up -d --build football-dashboard soccer-import` (seit 0.14 mit dem Datenimport; die Platzhalterseite `soccer-placeholder` gehört ebenfalls zu uns und muss bei Code-Änderungen nicht neu gestartet werden)
7. Danach immer prüfen: `docker ps` → alle Container laufen weiter.
8. Keine Passwörter, Tokens oder Schlüssel in Code oder Dokumentation. Die Zugangsdaten für den Dashboard-Passwortschutz liegen nur als Hash in einer Konfigurationsdatei auf dem Server (z. B. `.env`, nicht in Git); ebenso der API-Schlüssel von API-Football (`API_FOOTBALL_KEY` in `.env`).
9. Fehlende Statistikwerte nie durch 0 oder Schätzungen ersetzen.
10. Änderungen erst nach Freigabe durch Carsten.
11. **Seit 0.22 (Beschluss Carsten 20.11.2026):** Der Import-Dienst `soccer-import` schreibt nach bestandenen Prüfungen **ohne Freigabe** nach `data/` (nach jedem Spiel und beim Kontrolllauf um 04:00), immer mit Backup vorher und Tausch in einem Schritt (`06`, 10.2). Sonst schreibt niemand in die Excel-Dateien; Fassungen mit Fehlern oder neuen Warnungen warten auf die Freigabe.

---

## 6. Abläufe

### 6.1 Release einspielen

**GitHub ist die einzige Quelle** (seit 09.11.2026). Jede Änderung entsteht auf GitHub, der Server holt nur ab.

1. **Claude arbeitet auf GitHub.** In einer Sitzung von Claude Code (claude.ai/code, mit dem Repository `Carsten1982/soccer-intelligence` verbunden). Claude legt die Änderung auf einem eigenen Zweig ab (`claude/…`), mit neuer `RELEASE.md` (Inhalt, Erwartungswerte, was im Browser zu prüfen ist).
2. **Carsten prüft auf GitHub.** „Create PR“ (Pull Request) öffnen. Dort stehen alle Änderungen Zeile für Zeile, und die **automatischen Tests** laufen (`.github/workflows/tests.yml`, rund 3 Minuten). Erst bei grünem Haken: „Squash and merge“ (ein Commit je Änderung, gut lesbarer Verlauf).
3. **Server holt ab** – immer in einer `tmux`-Sitzung, damit ein Verbindungsabbruch der Browser-Konsole den Lauf nicht stoppt (seit 15.11.2026):
   ```bash
   tmux new -s einspielen
   ```
   ```bash
   bash /docker/football-dashboard/tools/einspielen.sh github
   ```
   Nach einem Verbindungsabbruch: neu anmelden und `tmux attach -t einspielen` (der Lauf geht dort weiter); fertig: `exit`.
   Wurde der Lauf trotzdem nach dem Holen abgebrochen, merkt sich das Skript das (`backup/EINSPIELEN_OFFEN`) und macht beim nächsten Aufruf mit Tests und Neubau weiter, statt „Nichts Neues“ zu melden. Passt die Marke nicht mehr zum Stand (verworfen, z. B. nach dem Rückweg), entfernt das Skript sie beim nächsten „Nichts Neues“ (seit 0.47; sonst verschob die Server-Überwachung den Neustart am Dienstag bis zum nächsten Release).
   Bringt ein Release eine neue Fassung von `einspielen.sh` selbst mit, gilt sie erst ab dem **nächsten** Aufruf: Der laufende Aufruf arbeitet mit der Fassung zu Ende, mit der er gestartet wurde (so liefen beim ersten Einspielen von 0.15.2 noch alle Tests).
   Das Skript zeigt, was neu ist, macht ein Backup, übernimmt genau den Stand von GitHub (nur „fast-forward“, kein eigener Commit), testet mit den echten Excel-Dateien (seit 0.15.2 nur die schnellen Tests, rund 8 Minuten; die langsamen laufen bei jedem Pull Request auf GitHub), baut nur die eigenen Container neu (`football-dashboard`, `soccer-import`, `soccer-vorschau`, seit 0.27 `soccer-website`) und prüft die Adressen (seit 0.27: `/` = Weiterleitung, `/de/` = 200, Anmeldemaske = 200). Danach im Browser prüfen, was in `RELEASE.md` steht, und mit `j` bestätigen. Ändert ein Stand Dateien, die den Server steuern, fragt das Skript vor der Übernahme nach (`Übernehmen? (j/n)`, seit 0.45): `docker-compose.yml`, `Dockerfile`, `tools/`, `requirements*.txt`, `.github/` und seit 0.47 die Module, die die Server-Überwachung als root lädt (`app/betrieb/__init__.py`, `alarme.py`, `mail.py`). Nur mit `j` antworten, wenn die Änderung in `RELEASE.md` angekündigt ist.

Das Skript stoppt, wenn auf dem Server etwas geändert wurde, das nicht auf GitHub ist (`git status` nicht leer oder eigene Commits). Bei einem Fehler hält es an, setzt nichts selbst zurück und nennt den Rückweg. Protokolle (Tests, Neubau) liegen im Backup-Ordner. Die automatischen Tests auf GitHub laufen ohne die Excel-Dateien aus `data/` (die liegen nur auf dem Server); dafür prüfen sie auch die Einspiel-Skripte in einem Probelauf (`tests/test_einspielen.py`, im Test-Container auf dem Server übersprungen, weil dort `git` fehlt).

**Rückweg zum Stand vor dem letzten Release:**

```bash
bash /docker/football-dashboard/tools/zurueck.sh
```

Fragt vorher nach. Schon übernommen oder committet: Ein Gegen-Commit stellt genau den alten Stand wieder her und wird gepusht (nichts geht verloren, Server und GitHub bleiben gleich). Danach Neubau und Prüfung; seit 0.47 entfernt es am Ende die Marke eines abgebrochenen Einspielens (`backup/EINSPIELEN_OFFEN`). Die Excel-Dateien bleiben unberührt.

**Kein Ersatzweg über ein Paket mehr** (seit 0.24, Backend-Review B, Entscheid Carsten 24.11.2026): Der frühere Weg mit
`release.zip` ist entfernt. Er wurde seit dem 09.11.2026 nicht mehr gebraucht, und ein Paket hätte `.env` überschreiben
können. Ist GitHub nicht erreichbar, wird gewartet.

**Ohne Skript** (Notfall, GitHub erreichbar, Skript defekt):

1. **Backup.** `git status` muss leer sein. Am Schluss steht der Git-Stand vorher.
   ```bash
   cd /docker/football-dashboard && git status --short && B=backup/$(date +%F_%H%M)_vor_release && mkdir -p "$B" && git rev-parse --short HEAD > "$B/git_stand.txt" && tar czf "$B/code_docs.tgz" app tests docs *.md && ls -la "$B" && cat "$B/git_stand.txt"
   ```
2. **Stand von GitHub holen** (nur „fast-forward“):
   ```bash
   cd /docker/football-dashboard && git fetch -q && git merge --ff-only origin/main && git log -1 --oneline
   ```
3. **Tests** im Wegwerf-Container (Projekt nur lesend eingebunden). `tests` am Ende ist wichtig, sonst sammelt pytest auch
   `backup/`; `SI_DATA_DIR=/src/data` ist wichtig, sonst finden die Seitentests die Excel-Dateien nicht. Bei Fehlern:
   **Stopp**, Ausgabe an Claude.
   ```bash
   cd /docker/football-dashboard && docker run --rm -v "$PWD":/src:ro -e SI_DATA_DIR=/src/data -e PYTHONDONTWRITEBYTECODE=1 -w /src python:3.12-slim sh -c "pip install -q --root-user-action=ignore -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider -m 'not langsam' tests" 2>&1 | tail -15
   ```
4. **Aktivieren** (nur unsere Container) und **prüfen**:
   ```bash
   cd /docker/football-dashboard && docker compose up -d --build football-dashboard soccer-import soccer-vorschau soccer-website && sleep 5 && docker ps --format "table {{.Names}}\t{{.Status}}" && curl -s -o /dev/null -w "%{http_code}\n" https://soccer-intelligence.com/dashboard/
   ```
5. **Im Browser** prüfen, was in `RELEASE.md` steht, und die Git-Nummer an Claude schicken.

Rückweg ohne Skript: `cd /docker/football-dashboard && git reset --hard <Git-Stand vorher> && docker compose up -d --build football-dashboard soccer-import soccer-vorschau` (danach ist der Server hinter GitHub; mit Claude klären). Zurück vor 0.27: vorher `docker compose stop soccer-website` (Abschnitt 6.7).

### 6.2 Neue Excel-Datei aufspielen

Grundsatz: Die neue Datei wird **erst geprüft und dann** zur gültigen Datenquelle. Die App liest nur `Database-Soccer-Intelligence.xlsx`. Eine Datei mit anderem Namen in `data/` wird ignoriert.

1. **Hochladen unter Zwischennamen:** `data/upload.xlsx` (WinSCP).
2. **Prüfen** mit allen Prüfregeln aus `02_Datenbasis.md`:
   ```bash
   docker exec football-dashboard python -c "
   from pathlib import Path
   from core.loader import load_database
   db = load_database(Path('/data/upload.xlsx'))
   print('Fehler:', db.count('Fehler'), '| Warnungen:', db.count('Warnung'), '| Hinweise:', db.count('Hinweis'))
   for i in db.issues:
       if i.level != 'Hinweis': print(i.level, i.sheet, i.check, i.match_id, i.message)
   "
   ```
   Erwartet: `Fehler: 0`. Neue Warnungen vor dem Austausch klären. **Bei Fehlern: Stopp**, Datei korrigieren und erneut hochladen.
3. **Sichern und austauschen.** `mv` im selben Ordner ist sofort komplett, die App liest nie eine halbe Datei.
   ```bash
   cd /docker/football-dashboard && cp -p data/Database-Soccer-Intelligence.xlsx backup/Database-Soccer-Intelligence_$(date +%F_%H%M).xlsx && mv data/upload.xlsx data/Database-Soccer-Intelligence.xlsx && sha256sum data/Database-Soccer-Intelligence.xlsx
   ```
4. **Kontrolle:** Die App liest die neue Datei beim nächsten Seitenaufruf automatisch, ohne Neustart. Bereich Datenqualität ansehen und die Prüfsumme in `02_Datenbasis.md` und im CHANGELOG eintragen.
5. **Rückweg:** letzte Sicherung zurückkopieren.
   ```bash
   cd /docker/football-dashboard && ls -t backup/Database-Soccer-Intelligence_*.xlsx | head -3
   cp -p backup/Database-Soccer-Intelligence_<DATUM_ZEIT>.xlsx data/restore.xlsx && mv data/restore.xlsx data/Database-Soccer-Intelligence.xlsx
   ```

Für `Spielplan.xlsx` gilt derselbe Ablauf. Die Prüfregeln stehen in `04_Spielplan.md`.

**Saisonwechsel (seit Version 0.11, KPI-Regelwerk 1.2):** Die älteste Saison der Datenbank ist die Referenzsaison: Sie liefert nur die Vorsaison und wird nie ausgewertet. Beginnt eine neue Saison (z. B. 2027/28):

1. In der Excel-Datei in allen vier Ligablättern die Zeilen der ältesten Saison löschen (z. B. 2018/19). Nur ganze Zeilen löschen, nie einzelne Zellen, sonst verrutschen die Spalten (Fehler vom 10.11.2026, `02_Datenbasis.md`, Abschnitt 4d). Einträge im Blatt *Datenhinweise* zu gelöschten Spielen ebenfalls löschen.
2. Die neue Saison wie gewohnt ergänzen und die Datei nach den Schritten 1–4 oben aufspielen.
3. Kontrolle im Bereich Datenqualität: je Liga „Referenzsaison: 2019/20 (nur Vorsaison, nicht ausgewertet)“, keine Warnung „Saison fehlt“. Im Code ist nichts zu ändern.

### 6.3 Dashboard-Zugang setzen oder Passwort ändern (seit 0.15.2: Anmeldemaske)

```bash
bash /docker/football-dashboard/tools/dashboard_passwort.sh
```
```bash
cd /docker/football-dashboard && docker compose up -d football-dashboard
```

- Fragt Benutzername und Passwort (verdeckt, zweimal, mindestens 10 Zeichen). Gespeichert werden nur `SI_LOGIN_USER`
  und der Hash `SI_LOGIN_HASH` in `.env`. Das Passwort erscheint weder auf dem Bildschirm noch im Befehlsverlauf.
- Die alte `.env` wird vorher nach `backup/env_<Datum>` gesichert. Andere Zeilen in `.env` bleiben unverändert.
- Bei verschiedenen Eingaben oder einem Fehler bricht das Skript ab und ändert nichts.
- **Vor dem ersten Einspielen von 0.15.2** (das Skript liegt dann erst auf GitHub, noch nicht auf dem Server):
  ```bash
  cd /docker/football-dashboard && git fetch -q && bash <(git show origin/main:tools/dashboard_passwort.sh)
  ```

**Passwort der Website-Vorschau** (seit 0.17, Passwortabfrage des Browsers unter `/vorschau`):

```bash
bash /docker/football-dashboard/tools/vorschau_passwort.sh
```
```bash
cd /docker/football-dashboard && docker compose up -d --build soccer-vorschau
```

- Gleiche Bedienung wie oben (Benutzername, Passwort verdeckt und zweimal, mindestens 10 Zeichen, Sicherung von `.env`).
  Gespeichert wird nur der bcrypt-Hash als `SOCCER_VORSCHAU_AUTH`. Benutzername und Passwort dürfen andere sein als
  beim Dashboard.

**Foto der Startseite** (seit 0.18, Entscheidung Q6 in `08_Website.md`): nur auf dem Server, nie in Git.

1. Foto vorbereiten: JPEG, quadratisch, mindestens 230 × 230 Pixel (angezeigt 115 × 115, doppelt für scharfe
   Handy-Bildschirme), Dateiname genau `portrait.jpg`.
2. Mit WinSCP nach `/docker/football-dashboard/website-bilder/` hochladen (Ordner entsteht beim Einspielen von 0.18;
   fehlt er: `mkdir -p /docker/football-dashboard/website-bilder`). Den Ordner selbst nicht löschen oder umbenennen,
   sonst sieht der Container ihn erst nach einem Neustart wieder.
3. Prüfen (erwartet `-rw-r--r--` und die Grösse in Bytes):
   ```bash
   ls -l /docker/football-dashboard/website-bilder/portrait.jpg
   ```
4. Die Startseite der Vorschau neu laden: Das Foto erscheint sofort (kein Neustart nötig; der Browser behält ein altes
   Foto bis zu einer Stunde, dann Strg+F5). Ohne Datei steht ein neutraler Platzhalter.

### 6.4 Zustand prüfen (nur lesend)

```bash
cd /docker/football-dashboard && git log -1 --oneline && docker ps --format "table {{.Names}}\t{{.Status}}" && docker logs football-dashboard --tail 20 && docker logs soccer-import --tail 10 && docker logs soccer-vorschau --tail 5 && sha256sum data/*.xlsx
```

### 6.5 Datenimport über API-Football (seit Version 0.14)

Regeln und Ablauf: `06_Datenlieferung.md`; Bereich im Dashboard: Dashboard-Briefing 6.5.

**Schlüssel eintragen** (einmalig, vor dem ersten Einspielen von 0.14; der Schlüssel steht nur in `.env`):
```bash
( umask 077 && cd /docker/football-dashboard && cp -p .env backup/env_$(date +%F_%H%M) && read -rsp "API-Schlüssel: " K && echo && [ -n "$K" ] && { grep -v "^API_FOOTBALL_KEY=" .env || true; } > .env.neu && printf 'API_FOOTBALL_KEY=%s\n' "$K" >> .env.neu && cat .env.neu > .env && rm .env.neu && grep -c "^API_FOOTBALL_KEY=" .env )
```
Erwartet: `1` (der Schlüssel erscheint nicht auf dem Bildschirm; vorher kommt eine Kopie von `.env` nach `backup/`). Ein vorhandener Eintrag wird ersetzt, eine leere Eingabe ändert nichts. Neuer Schlüssel: denselben Befehl ausführen, danach `cd /docker/football-dashboard && docker compose up -d soccer-import`.

**Seit 0.22 ohne Freigabe** (`06`, 10.2): Nach jedem Spiel (Anpfiff + 2¼ Stunden, Wiederholung nach 1 Stunde) und
täglich um 04:00 (Kontrolllauf) holt `soccer-import` die Daten; eine fehlerfreie Fassung wird sofort übernommen. Nur
eine Fassung mit Fehlern oder neuen Warnungen wartet im Reiter „Datenimport/API“ auf **Übernehmen** oder **Verwerfen**.
Der Reiter zeigt die Läufe des Tages und das Protokoll. Bis 0.21.2: jeder Lauf mit Freigabe. Der Tausch geschieht innerhalb einer Minute; die
bisherigen Dateien kommen nach `backup/` (`…_vor_import.xlsx`, dazu `entscheidungen_…json`). Erscheint „Ihre
Entscheidung“, im Reiter einen der beiden Buttons wählen; der Entscheid wirkt ab dem nächsten Lauf (`06`, Abschnitt
10.1). Ab dem Datum `automatisch_ab` in `app/config/import.toml` wird eine **unkritische** Fassung sofort übernommen.

**Lauf sofort starten** (z. B. nach dem Einspielen oder wenn ein Lauf fehlgeschlagen ist):
```bash
docker exec soccer-import python -m importer.dienst --jetzt
```

**Import anhalten und wieder starten** (nur unser Container):
```bash
cd /docker/football-dashboard && docker compose stop soccer-import
```
```bash
cd /docker/football-dashboard && docker compose up -d soccer-import
```

**Backups** (seit 0.22 gestaffelt): alle der letzten 14 Tage, je Woche das letzte (8 Wochen), je Monat das letzte
(12 Monate), je Saison das letzte vor dem 1. Juli (dauerhaft). **Einmal im Monat eine Kopie auf den Laptop** (falls der
Server ausfällt). Auf dem Laptop im Terminal (PowerShell oder Mac-Terminal), `<server>` durch die Adresse des VPS ersetzen:
```bash
scp "root@<server>:/docker/football-dashboard/backup/Database-Soccer-Intelligence_$(date +%Y-%m)-*_vor_import.xlsx" .
```
Lädt alle Datenbank-Backups des laufenden Monats in den aktuellen Ordner; die neueste Datei genügt zur Aufbewahrung.

**Rückweg nach einer übernommenen Fassung:** wie Abschnitt 6.2, Schritt 5, mit den Dateien `backup/*_vor_import.xlsx`
(Datenbank und Spielplan gemeinsam zurückkopieren).

---

### 6.6 Mailversand und Server-Überwachung (seit Version 0.23)

Regeln und Inhalte: `09_Betrieb_EMail.md`. Bei Hostinger: ein Postfach `info@soccer-intelligence.com` (Kontaktformular,
Impressum, Versand aller Mails) und `alert@soccer-intelligence.com` als Alias darauf (Empfänger der Alarme); das
Postfach leitet an die private Adresse weiter, die nur bei Hostinger steht.

**Einrichten** (einmalig nach dem Einspielen von 0.23; ebenso zum Ändern eines Passworts):
```bash
bash /docker/football-dashboard/tools/mail_einrichten.sh
```
Fragt das Passwort des Postfachs `info@` verdeckt ab (leer = bisheriges behalten; `alert@` ist ein Alias und braucht
keins), schreibt es mit Server, Port, den Adressen und `SI_KONTAKT_EMAIL=info@…` (Impressum) nach `.env` (vorher Kopie nach `backup/`), startet
`soccer-import` und `soccer-vorschau` neu, fragt nach dem Eintrag des Prüfskripts in den Zeitplan (`j`) und schickt drei
Testmails.

**Ab dann automatisch:** Alarme sofort (höchstens 3 Mails je Alarm), Statusmail jeden Montag um 06:00, nach jedem
Release drei Testmails (Einspiel-Skript, Schritt 5). Der Reiter Datenimport/API zeigt Alarme, Server und Laufzeiten.

**Testmail von Hand:**
```bash
docker exec soccer-import python -m betrieb.mail --test alert
```
```bash
python3 /docker/football-dashboard/tools/ueberwachen.py --test
```

**Prüfskript aus dem Zeitplan nehmen** (nur diese eine Zeile):
```bash
crontab -l | grep -v "tools/ueberwachen.py" | crontab -
```

**Laufzeiten nachtragen** (nach einer Verlängerung bei Hostinger): Datum in `app/config/laufzeiten.toml` ändern
(über GitHub wie Code).

### 6.7 Livegang und Rückweg (seit Version 0.27)

**Livegang** (26.11.2026, Entscheid Carsten 25.11.2026) in drei Schritten:

1. **Betreiberangaben** eintragen (sonst steht im Impressum ein Platzhalter):
   ```bash
   bash /docker/football-dashboard/tools/impressum_einrichten.sh
   ```
2. **0.27 einspielen** wie immer (Abschnitt 6.1). Dabei läuft noch das Einspiel-Skript von 0.26 (eine neue Fassung gilt
   erst ab dem nächsten Aufruf); es kennt den neuen Container nicht. Die Website ist danach noch nicht live, `/` zeigt
   weiter die Platzhalterseite. Die Überwachung prüft so lange wie bisher (der Container `soccer-website` fehlt noch).
3. **Livegang-Befehl** (einmalig; ab dem nächsten Release baut `einspielen.sh` den Container selbst mit):
   ```bash
   cd /docker/football-dashboard && docker compose up -d --build soccer-website
   ```
   Sobald der Container läuft (rund 1 Minute, er rechnet beim Start die Seiten vor), beantwortet er
   `https://soccer-intelligence.com/` (dauerhafte Weiterleitung auf `/de/`). Die Platzhalterseite bekommt keine
   Anfragen mehr, läuft aber weiter. Dashboard und Vorschau bleiben, wo sie sind.

**Prüfen nach dem Livegang** (nur lesend; erwartet `301`, `200`, `200`, `200`, `401`):
```bash
for u in / /de/ /sitemap.xml /dashboard/ /vorschau/; do printf "%-14s %s
" "$u" "$(curl -s -o /dev/null -w "%{http_code}" "https://soccer-intelligence.com$u")"; done
```

**Rückweg** (Website ist fehlerhaft, Platzhalterseite soll wieder antworten; nur unser Container):
```bash
cd /docker/football-dashboard && docker compose stop soccer-website
```
Nach wenigen Sekunden zeigt `/` wieder die Platzhalterseite. Wieder einschalten: `docker compose up -d soccer-website`.
Solange der Container gestoppt ist, meldet die Überwachung nach 5 Minuten „Container soccer-website nicht verfügbar“
und „Website nicht erreichbar“ (gewollt: die Website ist nicht live; höchstens 3 Mails je Alarm).
`tools/zurueck.sh` macht das beim Rückweg vor 0.27 selbst.

**Platzhalterseite stoppen** (später, wenn die Website einige Tage stabil läuft; Entscheid Carsten):
```bash
cd /docker/football-dashboard && docker compose stop soccer-placeholder
```
Danach gibt es keinen Rückweg auf die Platzhalterseite mehr ohne sie wieder zu starten (`docker compose up -d soccer-placeholder`).

### 6.8 Google Analytics: Zugang zur Data API (seit Version 0.32)

Für das Besuchermonitoring (`08_Website.md`, Abschnitt 13) liest der Import-Dienst die zusammengefassten Zahlen aus
GA4. Eingerichtet von Carsten am 28.11.2026:

| | |
|---|---|
| GA4-Property | Property-ID `565372051` (in `app/config/website.toml`, `ga4_property`); Mess-ID `G-9XH0LGQLQ7` |
| Google-Cloud-Projekt | `soccer-intelligence-ga`, „Google Analytics Data API“ aktiviert (28.11.2026 nach dem Einspielen von 0.32; vorher Meldung „nicht aktiviert“), kein Zahlungskonto |
| Dienstkonto | `ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com`, ohne Rollen in Google Cloud; in GA4 unter Property-Zugriffsverwaltung als **Betrachter** |
| Schlüssel | JSON-Datei nur auf dem Server: `/docker/football-dashboard/geheim/ga4-dienstkonto.json` (mit WinSCP hochgeladen), nie in Git, nie per Mail oder Chat |
| GA4-Einstellungen | Aufbewahrung der Ereignisdaten 14 Monate, Google-Signale aus, User-ID aus |
| Benutzerdefinierte Dimension | `cta` (Bereich Ereignis, Parameter `cta`) – nach dem Einspielen von 0.32 anlegen (Verwaltung → Datenanzeige → Benutzerdefinierte Definitionen → „Benutzerdefinierte Dimension erstellen“). Ohne sie zählt GA4 die Klicks nur gesamt, nicht je Schaltfläche; sie wirkt nicht rückwirkend |

**Einmalig vor dem Einspielen von 0.32:** Das Einspiel-Skript bricht ab, wenn im Projektordner Dateien liegen, die Git
nicht kennt. Bis 0.32 auf dem Server ist (ab dann steht `geheim/` in `.gitignore`), in WinSCP die Datei
`/docker/football-dashboard/.git/info/exclude` öffnen (versteckte Dateien mit Strg + Alt + H einblenden) und unten die
Zeile `geheim/` anfügen.

**Zugriff prüfen** (nur lesend; läuft ab dem Einspielen von 0.33 auch in Schritt 5 mit – beim Einspielen gilt jeweils noch die bisherige Fassung des Skripts, darum fehlte die Zeile bei 0.32):
```bash
docker exec soccer-import python -m betrieb.besucher pruefen
```
Erwartet: „GA4-Zugriff in Ordnung: Property 565372051, …“ mit den Summen der letzten 7 Tage und den gemessenen
Ereignissen. Sonst nennt die Zeile „FEHLER: …“ die Ursache (Schlüsseldatei fehlt, API nicht aktiviert, Dienstkonto
nicht in GA4 eingetragen, Property-ID falsch). Der Schlüssel wird nie ausgegeben.

**Sofort abrufen** (seit 0.33; sonst täglich ab 05:30 von selbst, z. B. direkt nach dem Einspielen):
```bash
docker exec soccer-import python -m betrieb.besucher abrufen
```
Erwartet: „Abruf in Ordnung: Werte bis <gestern>.“ Danach zeigt `/showcase/ki-automation/visitors` die Werte (nach
höchstens einer Minute).

**Schlüssel erneuern** (verloren, vermutlich bekannt geworden oder jährlich): In der Google Cloud Console unter IAM &
Verwaltung → Dienstkonten → `ga4-leser` → Schlüssel einen neuen JSON-Schlüssel erstellen, mit WinSCP als
`geheim/ga4-dienstkonto.json` ersetzen, Zugriff prüfen (oben), dann den alten Schlüssel in der Console löschen.
Neustart nicht nötig (die Datei wird bei jedem Abruf gelesen).

### 6.9 Server-Updates und Neustart (seit Version 0.38)

Ubuntu spielt Sicherheitsupdates nachts selbst ein (`unattended-upgrades`). Manche wirken erst nach einem Neustart;
dann legt Ubuntu die Datei `/var/run/reboot-required` an (Hinweis „System restart required“ beim Anmelden). Das
Prüfskript liest einmal pro Stunde, was bereitliegt, und zeigt es im Dashboard „Datenimport/API“ (Block Server) und in
der Statusmail: Updates bereit (davon Sicherheit), „Neustart nötig seit …“, Livepatch, Start des Servers, letzter
bedingter Neustart. Steht ein Neustart länger als 14 Tage aus, kommt eine Warnung (`09`, 3.2).

**Bedingter Neustart (Dienstag 02:30 Schweizer Zeit, Entscheid Carsten 10.12.2026):** Das Prüfskript startet den Server
nur neu, wenn Ubuntu es verlangt und kein Einspielen läuft oder offen ist (`backup/EINSPIELEN_OFFEN`); sonst
verschiebt es auf die nächste Woche. Jeder Versuch steht in `import/neustart.json` und im Ereignisprotokoll. Es
installiert selbst nichts. Dienstag 02:30, weil dann keine Spiele laufen und der Kontrolllauf (04:00) erst danach kommt;
die Container starten von selbst wieder (`restart: unless-stopped`), nach etwa 2 Minuten ist alles da.

Vorher prüfen, ob `article-generator`, Chatbot oder n8n nachts um diese Zeit Aufgaben haben (sie starten mit dem
Server neu, eine laufende Aufgabe bräche ab):
```bash
crontab -l; ls /etc/cron.d
```

**Zeitplan-Eintrag einrichten** (einmalig nach dem Einspielen von 0.38; der Zeitplan läuft in UTC, `30 1` = 02:30
Winterzeit, 03:30 Sommerzeit; fügt die Zeile nur an, wenn sie fehlt):
```bash
( crontab -l 2>/dev/null | grep -v -- "--neustart-wenn-noetig"; echo "30 1 * * 2 /usr/bin/env python3 /docker/football-dashboard/tools/ueberwachen.py --neustart-wenn-noetig >/dev/null 2>&1" ) | crontab -
```
Kontrolle: `crontab -l` zeigt zwei Zeilen mit `tools/ueberwachen.py` (jede Minute und Dienstag). Eingerichtet von Carsten am 10.12.2026 (vorher geprüft: keine Aufgaben von n8n oder article-generator im Zeitplan; `docker image prune` aus `/etc/cron.d` läuft zu zufälliger Zeit zwischen 00:00 und 06:00 UTC und wird bei einem Neustart nur übersprungen). Von Hand prüfen
(startet nur neu, wenn nötig und kein Einspielen läuft – also nur zu ruhiger Zeit):
```bash
python3 /docker/football-dashboard/tools/ueberwachen.py --neustart-wenn-noetig
```
Wieder entfernen (nur diese Zeile):
```bash
crontab -l | grep -v -- "--neustart-wenn-noetig" | crontab -
```

**Updates von Hand einspielen** (wenn das Dashboard Updates zeigt; zu ruhiger Zeit, nicht während eines Einspielens):
```bash
apt update && apt upgrade -y
```
Danach nur falls nötig neu starten (`cat /var/run/reboot-required` zeigt den Hinweis):
```bash
reboot
```
Nach dem Neustart (etwa 2 Minuten) prüfen: `docker ps` (alle Container „Up“) und
`ls /var/run/reboot-required` (Datei fehlt = kein Neustart nötig). `cloud-init` bleibt zurückgehalten (von Hostinger
gesperrt, bewusst nicht installieren).

**Ubuntu Pro mit Livepatch** (für eine Person kostenlos, bis 5 Rechner): Livepatch spielt Sicherheitskorrekturen des
Kernels ohne Neustart ein; Neustarts werden dadurch seltener. Einmalig:
1. Auf `ubuntu.com/pro` mit einem Ubuntu-Konto anmelden und den persönlichen Token kopieren. Der Token ist geheim: nur
   im Terminal eingeben, nie in Git, Doku, Mail oder Chat.
2. Auf dem Server (Platzhalter durch den Token ersetzen):
   ```bash
   pro attach <TOKEN>
   ```
3. Livepatch einschalten und prüfen:
   ```bash
   pro enable livepatch
   ```
   ```bash
   pro status
   ```
   Erwartet: `livepatch` mit „enabled“. Spätestens nach einer Stunde zeigt das Dashboard „Livepatch aktiv“.

Eingerichtet von Carsten am 10.12.2026 (kostenloses persönliches Abo; ESM Apps, ESM Infra und Livepatch „enabled“).
Ist ein Token bekannt geworden: im Ubuntu-Pro-Dashboard „Reset token“; der Server bleibt angehängt (Kontrolle mit `pro status`).

### 6.10 SEO-Agent: Zugänge und Betrieb (seit Version 0.40)

Der SEO-Agent (`10_SEO_Agent.md`) läuft im Container `soccer-import` und startet nach dem Einspielen von selbst
(innerhalb einer Minute; beim ersten Mal laufen alle Aufträge einmal nacheinander, rund eine Stunde). Der Crawler
braucht keinen Zugang. Für die übrigen Quellen einmalig (Reihenfolge egal, vor oder nach dem Einspielen; was fehlt,
erscheint im Reiter „SEO-Agent“ als „Nicht geprüft“ bzw. als fehlgeschlagener Lauf mit dieser Anleitung):

| | |
|---|---|
| Search-Console-Property | URL-Präfix `https://soccer-intelligence.com/`, bestätigt über DNS-TXT, Sitemap eingereicht (Carsten 26.11.2026); in `app/config/seo.toml` (`search_console_property`) |
| Google-Cloud-Projekt | `soccer-intelligence-ga` (dasselbe wie GA4, Abschnitt 6.8), kein Zahlungskonto |
| Dienstkonto | `ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com`, derselbe Schlüssel in `geheim/` |
| PageSpeed-Schlüssel | API-Schlüssel `seo-agent-pagespeed` nur in `.env` (`SI_PAGESPEED_KEY`), eingeschränkt auf die PageSpeed Insights API, ohne Anwendungseinschränkung, nicht an ein Dienstkonto gebunden |
| Eingerichtet | von Carsten am 17.12.2026 (Schritte 1–4); Zugangsprüfung: Website, Search Console (Berechtigung `siteRestrictedUser`), URL-Prüfung (Startseite /de/ „Eingereicht und indexiert“) und PageSpeed (/de/ Desktop 100/100) in Ordnung |

1. **Dienstkonto in der Search Console eintragen:** `search.google.com/search-console` → Property
   `https://soccer-intelligence.com/` → Einstellungen → Nutzer und Berechtigungen → „Nutzer hinzufügen“ → E-Mail
   `ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com`, Berechtigung **Eingeschränkt** → Hinzufügen.
2. **Zwei APIs aktivieren:** `console.cloud.google.com` → oben Projekt `soccer-intelligence-ga` wählen → APIs und
   Dienste → Bibliothek → „Google Search Console API“ suchen → Aktivieren; ebenso „PageSpeed Insights API“ → Aktivieren.
3. **API-Schlüssel für PageSpeed erstellen:** APIs und Dienste → Anmeldedaten → „Anmeldedaten erstellen“ →
   API-Schlüssel. Danach den Schlüssel bearbeiten: Name z. B. `seo-agent-pagespeed`, unter „API-Einschränkungen“
   „Schlüssel einschränken“ → nur **PageSpeed Insights API** → Speichern. Den Schlüssel kopieren (nicht in Mail oder Chat).
4. **Schlüssel in `.env` eintragen** (Schlüssel erscheint nicht auf dem Bildschirm; vorher Kopie von `.env` nach
   `backup/`; ein vorhandener Eintrag wird ersetzt):
   ```bash
   ( umask 077 && cd /docker/football-dashboard && cp -p .env backup/env_$(date +%F_%H%M) && read -rsp "PageSpeed-Schlüssel: " K && echo && [ -n "$K" ] && { grep -v "^SI_PAGESPEED_KEY=" .env || true; } > .env.neu && printf 'SI_PAGESPEED_KEY=%s\n' "$K" >> .env.neu && cat .env.neu > .env && rm .env.neu && grep -c "^SI_PAGESPEED_KEY=" .env )
   ```
   Erwartet: `1`. Wirkt beim nächsten Einspielen; sofort (nur wenn 0.40 schon läuft):
   ```bash
   cd /docker/football-dashboard && docker compose up -d soccer-import
   ```
5. **OpenAI** (seit 0.41, formuliert die Texte der Empfehlungen; ohne Schlüssel gelten die Regeltexte):
   `platform.openai.com` → oben links Projekt-Auswahl → „Create project“, Name z. B. `soccer-intelligence`. Im
   Projekt: Settings → **Limits** → Monatsbudget z. B. 5 $ (erwartet rund 1 $ im Monat); unter Billing das
   **automatische Aufladen ausschalten**. Dann API keys → „Create new secret key“, Projekt `soccer-intelligence`,
   Name z. B. `seo-agent`, Berechtigung „All“ (ein Projektschlüssel gilt nur für dieses Projekt und sein Budget).
   Schlüssel kopieren (nicht in Mail oder Chat) und eintragen:
   ```bash
   ( umask 077 && cd /docker/football-dashboard && cp -p .env backup/env_$(date +%F_%H%M) && read -rsp "OpenAI-Schlüssel: " K && echo && [ -n "$K" ] && { grep -v "^SI_OPENAI_KEY=" .env || true; } > .env.neu && printf 'SI_OPENAI_KEY=%s\n' "$K" >> .env.neu && cat .env.neu > .env && rm .env.neu && grep -c "^SI_OPENAI_KEY=" .env )
   ```
   Erwartet: `1`. Wirkt beim nächsten Einspielen (oder sofort mit `docker compose up -d soccer-import`, wenn 0.41
   schon läuft). Anderes Modell (nur bei Bedarf): Zeile `SI_OPENAI_MODELL=…` in `.env`, sonst gilt `[ki] modell`
   in `app/config/seo.toml`.

**Zugänge prüfen** (nur lesend; läuft auch in Schritt 5 des Einspielens mit):
```bash
docker exec soccer-import python -m seo_agent.lauf pruefen
```
Erwartet vier Zeilen „Website: in Ordnung …“, „Search Console: in Ordnung – Property …, Berechtigung
siteRestrictedUser …“, „URL-Prüfung: in Ordnung – Startseite /de/: …“, „PageSpeed: in Ordnung …“ und seit 0.41
„OpenAI: in Ordnung – Modell gpt-5.4-mini verfügbar.“ (ohne Schlüssel nur der Hinweis „OpenAI: nicht eingerichtet …“;
die Prüfung fragt nur das Modell ab und kostet nichts). Sonst nennt eine Zeile „FEHLER …“ die Ursache und den Schritt
oben (API nicht aktiviert, Dienstkonto nicht eingetragen, Schlüssel fehlt, ist ungültig oder nicht freigegeben, Modell
unbekannt). Kein Schlüssel wird ausgegeben.

**Alle Läufe sofort** (sonst nach Zeitplan, `10`, Abschnitt 7; dauert rund eine Stunde, darum in `screen`):
```bash
docker exec soccer-import python -m seo_agent.lauf alles
```
Einzeln: `… python -m seo_agent.lauf crawler` (bzw. `pagespeed`, `inspektion`, `search_console`, `bericht`). Läuft
schon ein Auftrag, kommt „Es läuft bereits ein Auftrag: …“. Ergebnis im Dashboard, Reiter „SEO-Agent“.

**Abschalten** (Notaus, z. B. bei Last auf dem Server): in `.env` die Zeile `SI_SEO_AGENT=0` ergänzen, dann
`cd /docker/football-dashboard && docker compose up -d soccer-import`. Wieder einschalten: Zeile entfernen, gleicher
Befehl. Daten bleiben in `import/seo/`.

---

## 7. Architektur

Grundsatz (freigegeben 25.10.2026): Die Rechenlogik steht in `app/core`, ohne Oberfläche und testbar. `app/views` zeigt nur an. Dieselbe Logik soll später die öffentliche Website über einen Datenexport bedienen.

```
app/
├── app.py                Navigation; prüft beim Start ligen.toml, teams.toml und schwellen.toml
├── state.py              Laden mit Cache (neu laden bei geänderter Datei), KPI-Ergebnisse je Spieltag (H.1)
├── config/               Konfiguration, mit dem Code versioniert (Änderung -> Container neu bauen)
│   ├── ligen.toml        aktive Ligen, Adresse, Anzahl Teams (Etappe B)
│   ├── teams.toml        Teamliste: bekannte Teams ohne Datenbankeinträge, z. B. Aufsteiger (Etappe B)
│   ├── teamnamen.toml    Teamnamen von API-Football je Team-ID, mit bisheriger Schreibweise (0.14)
│   ├── zuordnung_api.csv feste Zuordnung eigene Spiel-ID ↔ API-ID, 11'978 Spiele (0.15)
│   ├── import.toml       Datenimport: Datum für den automatischen Tausch (0.14)
│   ├── schwellen.toml    Schwellen und Signalqualität je Liga, KPI und Richtung (seit 0.19, Feld `signalqualitaet` seit 0.20)
│   ├── teamnamen_anzeige.csv  Anzeigenamen der Vereine Deutsch/Englisch für die Website (0.21; Slug bleibt API-Name)
│   ├── website.toml      Website: `index_ab` (Livegang, leer = nichts indexierbar), `seiten_ab_saison` (0.21)
│   ├── seo.toml          SEO-Agent: Umfang, Mengen, Zeitplan, Grenzwerte, Score, Aufbewahrung (0.40, `10_SEO_Agent.md`)
│   └── archiv/           frühere Fassungen, z. B. schwellen_2026-11-14.toml (leicht/stark bis 0.18)
├── core/                 Kernlogik ohne Oberfläche (testbar)
│   ├── settings.py       Pfade, Pflichtblätter, Version
│   ├── schema.py         erwartete Struktur der Excel-Datei
│   ├── files.py          Prüfsumme einer Datei (H.1)
│   ├── loader.py         Einlesen + Strukturprüfung
│   ├── validation.py     Plausibilitätsprüfungen
│   ├── rows.py, issues.py  Prüfmeldungen (Fehler, Warnung, Hinweis)
│   ├── config.py         Einlesen der Konfiguration (Etappe B)
│   ├── fixtures.py       Spielplan einlesen und prüfen (Etappe B)
│   ├── matchday.py       aktueller Spieltag, Spieltagsübersicht (Etappe B)
│   ├── anzeige.py        kommende Spieltage: Abschnitte, Pausen, Navigation, „Werte ab“, Top-Block, Vorschau (0.16);
│   │                     seit 0.20 gespielt ab Anpfiff + 2 h, 48-Stunden-Grenze, values_from
│   ├── schnappschuss.py  Schnappschuss je Spiel: genau speichern/lesen, nie überschreiben, was die Seiten zeigen (0.20)
│   ├── importstand.py    Beginn des letzten erfolgreichen Importlaufs, für Dashboard und Website (0.20)
│   ├── overview.py       Übersicht der Datenbank (Spiele je Saison)
│   ├── kpis.py           KPI 01–09 gemäss Regelwerk (Etappen C und H)
│   ├── thresholds.py     Schwellen und Signalqualität aus schwellen.toml (seit 0.19 je Liga, KPI und Richtung)
│   ├── results.py        KPI-Ergebnisse aller Begegnungen eines Spieltags (H.1)
│   ├── top.py            Auswahl der Top Anomalien (seit 0.19 nach Signalqualität mit Liga-Mix, seit 0.36 Wetttyp-Mix)
│   ├── simulation.py     Ergebniskontrolle und Simulation der Schwellen (Etappe I.1)
│   └── frequency.py      Häufigkeit der Anomalien (Etappe C)
├── website/              öffentliche Website (0.17, 08_Website.md): daten (Laden, Zeitreise), start, spieltag, spiel
│                         (Datensätze mit Codes, 0.18), seiten + vorlagen/ (HTML, teile.html = Bausteine, inhalt/ = lange
│                         Texte je Sprache), texte/de.json + en.json (Sprachdateien), format (DE/EN), statisch/ (CSS,
│                         Schriften, site.js, wurzel/ = Icons), vorschau (Webserver unter /vorschau); seit 0.21 adressen
│                         (Pfade, 301/302/404), seo (Index-Regeln, Title, JSON-LD), sitemap (robots.txt, Sitemap), namen
│                         (Anzeigenamen je Sprache), methodik (Zahlen aus schwellen.toml, Excel-Download); seit 0.43
│                         lastmod (Fingerabdruck je Adresse der Sitemap, Lauf aus dem Import-Dienst)
├── importer/             Datenimport über API-Football (0.14): client (Abfragen, Obergrenze, Rohdaten), convert (58
│                         Spalten, Tor-Ereignisse), spielplan, teams, erzeugen (neue Fassung + Bericht), dienst (Zeitplan,
│                         Freigabe), entscheide (Entscheide aus dem Reiter, 0.15), schnappschuss (stündlicher Lauf, 0.20);
│                         core/zuordnung.py = eigene ID ↔ API-ID
├── seo_agent/            SEO-Agent (0.40, `10_SEO_Agent.md`): einstellungen (seo.toml, Seitenarten, Termine), crawler,
│                         google (Search Console, URL-Prüfung, PageSpeed), speicher (SQLite), pruefungen (22 Prüfungen,
│                         Score, Bericht), lauf (Aufträge, Sperre, Zugänge prüfen), zeitplan (Start aus dem Import-Dienst),
│                         stand (Zeilen für Statusmail und Datenimport/API)
└── views/                Bereiche: Top Anomalien, je Liga, Datenqualität, Datenimport/API (datenimport.py, 0.14), SEO-Agent (seo_agent.py, 0.40); components.py = Stil, Kopfbereich,
                          Sperrhinweis; kpi_table.py = kompakte Liga-Tabelle mit Aufklappen (Etappe H);
                          simulation.py = Bereich Simulation – Spielwiese (Etappe I.1)
tests/                    automatische Tests; gegenrechnung.py = unabhängige zweite KPI-Berechnung (Etappe F)
data/Spielplan.xlsx       anstehende Partien
docs/                     Dokumentation (01–06, tests/)
CLAUDE.md                 Projektübersicht für Claude Code
CHANGELOG.md              Änderungsprotokoll
```

---

## 8. Offene Punkte

- [ ] Ablauf: Knopf „Run workflow“ auf GitHub zum Einspielen (GitHub als einzige Quelle und automatische Tests erledigt 09.11.2026)
- [ ] Spielplan Premier League, Spieltag 1 (16.–20.08. statt gespielt 21.–24.08.): prüft Carsten
- [ ] Name des bisherigen Datenanbieters dokumentieren (`02_Datenbasis.md`, Regelwerk Abschnitt 8, Punkt 7)
- [x] Öffentliche Website: Impressum und Datenschutz – juristische Prüfung erledigt (Carsten 24.11.2026); Impressum mit den Kontaktdaten von Carsten (aus `.env`)
- [x] Server: **Updates und Neustart erledigt 01.12.2026** (nach 0.36: `apt upgrade` mit 20 Paketen, Neustart ca. 11:50, alle Container nach 2 Minuten wieder da, Adressen 302/200/307→200/401, „kein Neustart nötig“; 1 Paket zurückgehalten: `cloud-init` ist auf dem Server gesperrt (held back, vermutlich durch Hostinger, weil es Netzwerk und SSH des VPS einrichtet) – bewusst nicht installieren; daher bleibt auch die Meldung „1 updates could not be installed automatically“). Kein Upgrade auf Ubuntu 26.04 vorerst. Seit 24.11.2026 zusätzlich „System restart required“: Neustart zu ruhiger Zeit (betrifft den ganzen Server), Entscheid Carsten.
- [x] **Nach dem Livegang (0.27): Google Search Console** – Domain bestätigen (TXT-Eintrag im DNS bei Hostinger), Sitemap `https://soccer-intelligence.com/sitemap.xml` einreichen; danach **einmal pro Woche** robots.txt und Sitemap prüfen (Statusmail meldet die Sitemap seit 0.27; Wunsch Carsten 25.11.2026). *Erledigt:* Property (URL-Präfix) über DNS-TXT bestätigt und Sitemap eingereicht (Carsten 26.11.2026); die wöchentliche Prüfung macht seit 0.40 der SEO-Agent (Abschnitt 6.10).
- [x] **Nach dem Livegang: Container ohne root** (erledigt mit 0.35: Benutzer 10001, Einspiel-Skript ordnet die Ordner zu; `read_only` noch offen) (Backend-Review C, Entscheid Carsten 24.11.2026). Eigener Benutzer im
  `Dockerfile`; dafür auf dem Server einmalig die Besitzer von `data/`, `import/`, `backup/` (und `website-bilder/`) ändern.
  Bewusst nicht vor dem Livegang: ein Fehler bei den Schreibrechten würde den Import stoppen. Danach prüfen, ob das
  Root-Dateisystem schreibgeschützt laufen kann (`read_only` mit `tmpfs` für Zwischendateien).
- [x] **Showcase Englisch** (0.30, erledigt mit 0.31): Texte des Design-Chats (an Release_14 angepasst) prüfen lassen, dann in `app/website/showcase.py` `SPRACHEN_FREI = ("de", "en")` setzen und eine Sprachauswahl in den Kopf. Entscheid Carsten 26.11.2026.
- [ ] **Showcase-Zahlen nachführen**: Codezeilen (seit 0.47: 13’925 / 7’678, gezählt am 02.01.2027; vorher 9’771 / 5’938 vom 01.12.2026) und „> 1’200 Testfälle“ (1’242 gesammelt; vorher „> 950“) stehen fest in den Texten (Entscheid Carsten 26.11.2026); bei grösseren Releases prüfen. Gezählt werden Zeilen ohne Leerzeilen und ohne Zeilen, die nur Kommentar sind, in den Dateien von Git: Backend = `app/` ohne `app/website/` (Python, TOML, auch `app/.streamlit/`) und `tools/` (Python, Shell); Frontend = `app/website/` (Python, HTML, CSS, JavaScript) ohne `showcase-entwurf.css`. Texte (JSON), Tabellen, Bilder und Tests zählen nicht. Aufteilung 02.01.2027: Rechenkern 3’411, internes Dashboard 2’376 (+ 439 Einstieg), Import 1’628, Betrieb 1’116, SEO-Agent 3’071, Schwellen und Einstellungen 1’137, Werkzeuge 747; Website Python 4’301, Vorlagen 1’766, Stile 1’436, Skript 175. Version, Spiele und Kombinationen kommen live.
- [ ] **Besuchermonitoring: eigene Besuche** zählen in GA4 vorerst mit (Entscheid Carsten 28.11.2026). Ausschliessen
  mit „Ablehnen“ in den Cookie-Einstellungen auf allen eigenen Geräten (nicht rückwirkend) oder mit einem IP-Filter in
  GA4 (nur bei fester IP). Vor dem Livegang des Dashboards entscheiden (`08_Website.md`, Abschnitt 13).
- [x] **Container ohne root** betrifft seit 0.32 auch `geheim/ga4-dienstkonto.json`: Der neue Benutzer muss die Datei
  lesen können (Besitzer ändern, Rechte 600 bzw. Ordner 700).
- [ ] Wo läuft der Chatbot? (nur zur Dokumentation)
- [ ] Aufräumen in `backup/` nach einigen Wochen stabilen Betriebs
- [ ] Offene KPI-Punkte im Regelwerk, Abschnitt 8 (nicht blockierend)

Erledigte Punkte stehen im CHANGELOG.

### 8.1 Offene Bereinigungen im Code (seit 16.11.2026)

Regel (CLAUDE.md, Arbeitsweise): Vor jeder Änderung diese Liste prüfen. Betrifft ein Punkt eine Datei, die ohnehin
geändert wird, die Bereinigung mit erledigen und hier abhaken (mit Version). Spätestens bei der Rundum-Prüfung des Codes
werden alle offenen Punkte abgearbeitet. Bedingung jeder Bereinigung: KPI-Ergebnisse und Meldungen bleiben gleich
(Vollvergleich bzw. bestehende Tests).

| Nr. | Datei, Stelle | Bereinigung | Herkunft | Status |
|---|---|---|---|---|
| B1 | `app/core/simulation.py` `build_cases()`, `app/core/kpis.py` `team_games()`/`reference_games()` | Sensitivitätsanalyse beschleunigen: Teamspiele und Referenzspiele über vorbereitete Indizes statt wiederholter Filter über die ganze Liga. Vorher Benchmark aller vier Ligen, nachher Vollvergleich aller Fälle | Code-Prüfung 16.11.2026, P2 | **erledigt 0.19.1:** Index je vorbereiteter Liga (`league_index`, `team_rows`, `reference_rows`); Fälle aller vier Ligen 52,8 s → 5,2 s, alle 77'354 Fälle und alle 95'824 KPI-Werte identisch (Vollvergleich, `tests/test_kpis.py`) |
| B2 | `app/core/loader.py` `_read_notes()` | IDs je Liga einmal als Menge bilden statt für jeden Datenhinweis neu zu suchen | Code-Prüfung 16.11.2026, P3a | **erledigt 0.15.1** |
| B3 | `app/importer/spielplan.py` `main_period()` | Gleitendes Fenster statt Neufiltern je Starttag; Regel „früheres Fenster gewinnt“ ist durch Tests abgesichert | Code-Prüfung 16.11.2026, P3b | **erledigt 0.19.1:** gleitendes Fenster, Vergleich mit der bisherigen Umsetzung an 3'000 Zufallsfällen |
| B4 | `app/core/validation.py`, Prüfung „Team mehrfach im Spieltag“ | `groupby`/`duplicated` statt zeilenweiser Prüfung, Meldungen unverändert | Code-Prüfung 16.11.2026, P3c | **erledigt 0.19.1:** war bereits mit `duplicated()` umgesetzt; letzte Zeilenschleife durch `itertuples()` ersetzt |
| B5 | `app/core/fixtures.py` `_parse_sheet()`, `_plausibility()` | `itertuples()` statt `iterrows()` (nur mit Messung) | Code-Prüfung 16.11.2026, P3d | **erledigt 0.19.1:** Zeilen als `dict` statt `iterrows()`; Spielplan einlesen 0,75 s → 0,53 s, Ergebnis und alle 156 Meldungen identisch |
| B6 | `app/anmeldung.py` `_set_cookie()` | `st.components.v1.html` durch `st.iframe` ersetzen (Streamlit meldet im Protokoll: „will be removed after 2026-06-01“). Mit streamlit 1.66.1 noch lauffähig; spätestens vor einem Streamlit-Update, mit Browser-Test der Anmeldung | Umsetzung 0.16 (Protokoll der Probe) | **erledigt 0.19.1:** `st.iframe` statt `components.html`; im Browser geprüft (Cookie gesetzt, 12 Stunden, zweiter Tab angemeldet); auf dem Server mit HTTPS prüfen |
| B7 | `app/state.py` `last_import_day()`, `app/website/daten.py` `letzter_import()` | Gleiche Funktion doppelt (Liste der Fehlstatus zweimal) – eine Fassung für Dashboard und Website, mit Uhrzeit | Umsetzung 0.20 (48-Stunden-Grenze) | **erledigt 0.20:** `core/importstand.last_successful_run` |

---

## 9. Ideen für später (erst nach stabiler erster Version)

| Idee | Notiz |
|---|---|
| ~~Spieltage im Dashboard vor- und zurückblättern~~ | umgesetzt am 31.10.2026 (Briefing 3.2) |
| Mehrheitsregel für den aktuellen Spieltag (07.11.2026 zurückgestellt) | Aktuell = Spieltag mit den meisten Spielen der nächsten 7 Tage; offene Spiele früherer Spieltage in einem Bereich „Nachholspiele“ mit KPIs. Nur nötig, falls verzerrte Spieltage deutlich häufiger werden als heute. |
| Internes Test-Datum (`testdatum` in der Konfiguration) | Dashboard verhält sich wie an einem anderen Tag; praktisch zum Durchspielen vergangener Spieltage |

