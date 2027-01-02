# Soccer Intelligence – Änderungsprotokoll

Neueste Einträge oben. Format: Datum · Wer · Was.
Wer: **Carsten**, **ChatGPT**, **Claude**

---

## 02.01.2027 – Version 0.48 eingespielt

- **Carsten** · Eingespielt `4784f95` (Rückfrage zu `requirements.txt` mit `j` bestätigt): Tests auf dem Server bestanden (1’226, 24 übersprungen); Container, Adressen, Testmails, GA4 und alle Zugänge des SEO-Agenten in Ordnung; Browser-Prüfung mit `j` bestätigt. Das Skript meldete trotzdem „Nicht bestätigt“, weil während Schritt 5 gedrückte Pfeiltasten Teil der Antwort wurden; ohne Folgen (die Marke `EINSPIELEN_OFFEN` ist nach Schritt 5 entfernt, Schritt 6 bestätigt nur). Server und GitHub gleich.
- **Claude** · PageSpeed-Werte aus dem SEO-Agenten nachgetragen (mobil und Desktop je Ø 100, Lauf 27.12.2026).

## 02.01.2027 – Version 0.48: Robustheit und Effizienz

- **ChatGPT** · Code-Review zu doppeltem Code, Effizienz und Ladezeit (Paket mit Prompt und Briefing von Claude): Gesamturteil solide (Doppelter Code 8/10, Backend-Effizienz 7/10, Ladezeit 8/10); drei Vorschläge B1 (Spielplan im Import-Dienst zwischenspeichern), B2 (eine Rechnung je Schlüssel im Datenspeicher der Website), A1 (gemeinsame JSON-Lesehilfe); ausdrücklich nicht empfohlen: Rechenkern vektorisieren, CSS aufteilen, Schriften ersetzen, Formatierer und Prozess-Starter zusammenlegen.
- **Claude** · Vorschläge am Code geprüft (alle drei zutreffend; bei B2 zusätzlich: Speicher wurde bei 400 Einträgen ganz geleert) und mit den offenen Listen zu einer Prio-Liste abgeglichen.
- **Carsten** · Freigabe Teil A (Befunde 11–15 der Code-Prüfung Paket 2) und Teil B (B1, B2, A1, requests).
- **Claude** · Teil A: Antwort der Rechenaufgabe nur mit Ziffern (`4²` führte zu einer Fehlerseite), Laufzeiten mit Datum in Anführungszeichen und ohne Abbruch bei unlesbaren Einträgen, Daten-Alarme ohne Abbruch bei fehlender Spiel-ID oder beschädigter Datei, Datenmonitoring und Statusmail übergehen beschädigte Zeilen im Ereignisprotokoll, Statusmail wird in derselben Woche nachgeholt. Teil B: Spielplan in `importer/laufplan.py` nur bei neuem Dateistand gelesen (Vergleich alte/neue Fassung über 300 Tage aus den echten Spiellisten der vier Ligen: 0 Abweichungen; `faellig()` lokal 214 ms → 0,05 ms, bei zwei Aufrufen pro Minute); `website/daten.py` rechnet jeden Schlüssel nur einmal und verdrängt die ältesten Einträge; `core/jsonio.py` ersetzt vier gleiche Lesehilfen (Website Besucher, Showcase, SEO-Seite, Daten-Prüfungen; die Varianten in `alarme.py`, `seo_agent/lauf.py`, `betrieb/prognose.py`, `betrieb/besucher.py` bleiben vorerst: anderer Ersatzwert, und `alarme.py` lädt die Server-Überwachung als root, darum nur mit Anlass ändern); requests 2.34.2 (Dependabot, behoben ab 2.33.0). Tests `tests/test_release_048.py`; angepasst `test_betrieb_023.py` B5 (Statusmail am Dienstag nachgeholt), `test_release_0401.py` (Nachbau der Datenklasse).

## 02.01.2027 – Version 0.47 eingespielt

- **Carsten** · Eingespielt `a8fce71` (Rückfrage zu den Steuerdateien mit `j` bestätigt): Tests auf dem Server bestanden (1’195, 24 übersprungen); Container, Adressen, Testmails, GA4 und alle Zugänge des SEO-Agenten in Ordnung; Browser-Prüfung bestätigt. Server und GitHub gleich.
- **Claude** · Paket für ein Code-Review durch ChatGPT erstellt (Prompt mit Rolle und Prüf-Checklisten, Briefing, Code und Tests ohne Daten, Namen und Zugangsdaten).

## 02.01.2027 – Entscheid Karte 04

- **Carsten** · Karte 04 „Prognose-Controlling“ und die Projekt-Kachel bleiben „Im Betrieb“ (Release_29 schlug «vorerst In Entwicklung» vor).
- **Carsten** · Auf der Seite Prognose-Controlling bleibt «Prognosen» (Release_29, B5.1; der Design-Chat empfahl «Voraussagen»).

## 02.01.2027 – Version 0.47: Code-Prüfung Paket 2, Release 29

- **Carsten** · Code-Prüfung Paket 2 (Website, Betrieb, Werkzeuge) aus Sicht eines externen Experten beauftragt; Befunde 1–9 zur Behebung freigegeben, zusammen mit dem Paket „Release_29_Textaenderungen“ des Design-Chats (Antwort auf die Umsetzung von 0.46) und einer neuen Zählung der Codezeilen.
- **Claude** · Befunde 1–9 behoben, je mit Test (`tests/test_release_047.py`): SEO-Seite nur mit Adressen und Seitenzahlen aus dem Bericht (`website/seoagent.py` `eingrenzen`), Rückfrage in `einspielen.sh` auch für `app/betrieb/__init__.py`, `alarme.py`, `mail.py`, Excel der Methodik im Seitenspeicher, Alarm-Mail bei höherer Stufe und Entwarnung werden nachgeholt (Entwarnung höchstens 7 Tage, Dauer bis zur Behebung), Marke `backup/EINSPIELEN_OFFEN` nach `zurueck.sh` und veraltet entfernt, harter Abbruch des Prognose-Controllings als Fehler mit neuem Versuch nach einer Stunde, GA4-Abruf als eigener Prozess (`betrieb.besucher starten`, `SI_BESUCHER=0` in den Tests), Seitenspeicher mit Sperre je Seite, höchstens 4 Rechnungen zugleich und Verdrängung der ältesten Seiten (höchstens 500). Angepasst: `test_release_042.py` S5 (unbekannte Adresse ohne Detailspalte), `test_besucher_033.py`, `test_release_0401.py` F3 (eigene Sperre der Sitemap unter neuem Namen), `test_release_031.py` und `test_showcase_030.py` (neue Texte und Zahlen).
- **Claude** · Showcase-Texte nach Release_29 B1–B4 (Einleitung Start und Projekt, Produkt, Prognose-Controlling mit der laufenden Saison aus `prognose.json`, Einwilligungssatz) in Deutsch und Englisch; Zurück-Link des Prognose-Controllings „KI-Agenten & Automatisierung“. Übrige Punkte des Pakets waren schon umgesetzt. Nicht übernommen, bis Carsten entscheidet: Karte 04 «vorerst In Entwicklung» (bleibt „Im Betrieb“ nach Entscheid 31.12.2026), «Voraussagen» statt «Prognosen» (B5.1), neuer Wortlaut zur Zustimmung (B5.2).
- **Claude** · Codezeilen neu gezählt (02.01.2027, Regeln wie 01.12.2026, jetzt genau beschrieben in `01`, Abschnitt 8.1): Backend 13’925 (vorher 9’771), Frontend 7’678 (vorher 5’938); Testfälle „> 1’200“ (1’242 gesammelt, vorher „> 950“).

## 31.12.2026 – Version 0.46 eingespielt

- **Carsten** · Eingespielt `bf8f331`: Tests bestanden; Container, Testmails, GA4 und alle Zugänge des SEO-Agenten in Ordnung; Browser-Prüfung bestätigt. Server und GitHub gleich. Prognose-Controlling auf dem Server berechnet (13:35, Saison 2026/27, 23 Zeilen, kein Fehler).
- **Carsten** · Entscheid: Karte 04 „Prognose-Controlling“ und die Projekt-Kachel bleiben „Im Betrieb“ (Entwurf: „In Entwicklung“). Ergebnisqualität der laufenden Saison zufriedenstellend (8 von 9 bewerteten Kennzahlen im Rahmen oder darüber, 14 noch mit zu wenigen Daten).
- **Claude** · Rückmeldung an den Design-Chat erstellt (Antworten auf Briefing Release 28 §11, Abweichungen, geänderte und neue Texte, Fragen); Kontrast der neuen Seite mit axe-core geprüft (DE/EN, 1280 und 1680 px, mit und ohne Daten): kein Befund, Status-Chips 5,1–8,6 : 1. Text „Vorjahre“ präzisiert (R1 gilt nur für das schwächste Vorjahr).

## 31.12.2026 – Version 0.46: Prognose-Controlling und Release 27/28

- **Carsten** · Testfälle des Prognose-Controllings bestätigt, R1 („Es zählen nur Saisons mit mindestens 20 Voraussagen“) und R2 (Vorschläge bei Handlungsbedarf) freigegeben („R1 Vorschlag passt, R2 passt“).
- **Claude** · Rechnung `app/core/prognose.py` nach Regelwerk 11.6 (0 Abweichungen gegen den bestätigten Testfall, 23 Zeilen und 41 ohne Signal), Betrieb `app/betrieb/prognose.py`: der Import-Dienst rechnet bei neuem Dateistand als eigener Prozess und schreibt `import/prognose.json` (Fehler behalten den letzten Stand, neuer Versuch nach einer Stunde, kein Alarm). Showcase-Seite `/showcase/ki-automation/forecast` (DE/EN) nach dem Entwurf Release_28, ohne Skript und eingebettete Stile; Abweichungen vom Entwurf in `08`, Abschnitt 14. KI-Seite: Reihenfolge 01 Besucher, 02 Daten, Karte 04 Prognose-Controlling verlinkt und „Im Betrieb“; Projekt-Kachel umbenannt; Datenmonitoring mit Zeitraum „Saison 2018/19 bis heute“ aus den Daten; Besuchermonitoring mit beschrifteter y-Achse bis zum Doppelten des höchsten Werts (Titel „Besucher pro Tag/Woche/Monat“, denn Wochen- und Monatswerte sind eindeutige Besucher, keine Tagesdurchschnitte); Rückbau U1 aus 0.45 („Nicht eingestuft“ wieder hellgrün/hellrot, Chip und Hinweis bleiben). Tests `tests/test_prognose_046.py` (26) und `tests/test_release_046.py` (29); Doku `03` 11.6, `08` Abschnitte 12 und 14, `09` Abschnitt 4.2.

## 31.12.2026 – Release 27/28 (Design-Chat), Gegenprüfung, Regelwerk 11.6 (Entwurf)

- **Carsten** · Paket „Release_27_28_Final“ hochgeladen: Entwurf Prognose-Controlling, Karte 04, Projekt-Kachel, Reihenfolge der KI-Seite, Zeitraum bei „Spiele je Liga“, y-Achse „Besucher im Verlauf“; Release 27 Punkt 1 („Nicht eingestuft“ grau) **zurückgenommen** – Darstellung wieder hellgrün/hellrot, wird zurückgebaut. Entscheide zur Gegenprüfung: E1 „über den Vorjahren“ spiegelbildlich (über dem besten Vorjahr und mindestens +5 Pp.); E2 Ø der Vorjahre gepoolt; E3 y-Achse bleibt beim doppelten Höchstwert; E4 Empfehlungen regelbasiert, Darstellung als KI-Agent.
- **Claude** · Gegenprüfung: „Saison 2019/20 bis heute“ falsch (Karte zählt ab Referenzsaison 2018/19; künftig aus der Datei gelesen); echte Vorjahreszahlen statt Beispielwerte (23 Kombinationen mit Signal). Regelwerk 11.6 als Entwurf, Testfälle `docs/tests/test_prognose_controlling.md` mit der Referenz-Datenbank 451348b6 zur Bestätigung; offen: R1 (schwächstes/bestes Vorjahr nur aus Saisons mit mindestens 20 Voraussagen), R2 (Regeln der Empfehlungen).

## 30.12.2026 – Prognose-Controlling: Entscheide und Briefing

- **Carsten** · Karte 04 im Showcase („Competitor Intelligence Agent“) wird durch ein Prognose-Controlling ersetzt. Entscheide: Voraussage = Spiel der laufenden Saison mit Signalqualität stark, mittel oder gering; Vergleich der Trefferquote mit den Vorjahren 2019/20–2025/26, gerechnet mit den heutigen Schwellen; Status „im Rahmen“ / „beobachten“ (schlechter als das schwächste Vorjahr und mindestens 5 Pp. unter dem Durchschnitt) / „Handlungsbedarf“ (zusätzlich ganze Spanne unter dem Durchschnitt), positiv nur ausweisen; unter 20 Voraussagen „zu wenige Daten“; Warnhinweis unter 12 Spieltagen; zuerst nur im Showcase, später eine Unterseite der Plattform.
- **Claude** · Vorschlag und Briefing für den Design-Chat. Nächste Schritte: Regeln ins Regelwerk (11.6), Testfälle mit echten Zahlen zur Bestätigung, Entwurf des Design-Chats, Umsetzung.

## 30.12.2026 – Zugänge gehärtet

- **Carsten** · Zwei-Faktor-Anmeldung bei Hostinger und GitHub eingeschaltet (GitHub zusätzlich mit Passkey); Anmeldung am Server eingeschränkt, nach Prüfung der Einstellungen vor dem Aktivieren; Zugang über die Webkonsole getestet.
- **Claude** · Anleitung Schritt für Schritt mit Sicherung und Rückweg; Wirkung von innen und von aussen geprüft.

## 29.12.2026 – Server-Pflege

- **Carsten** · Snapshot bei Hostinger, Ubuntu-Updates eingespielt, Neustart mit neuem Kernel; alle Container danach von selbst wieder gestartet, Dienste aktiv.
- **Claude** · Anleitung Schritt für Schritt; Website, Dashboard und Vorschau vor und nach dem Neustart von aussen geprüft. Kein Wechsel auf eine neue Ubuntu-Version (bewusst, eigenes Vorhaben).

## 29.12.2026 – Version 0.45.1 eingespielt

- **Carsten** · Eingespielt `690ba4c`: Tests 1115 bestanden, 21 übersprungen; Container, Testmails, GA4 und alle Zugänge des SEO-Agenten in Ordnung; Browser-Prüfung bestätigt. Server und GitHub gleich.
- **Claude** · Von aussen geprüft: Datensätze nur in der Vorschau, Startseite mit erfundener Angabe normal, Legende als Chip, Formular fremder Herkunft abgewiesen.

## 29.12.2026 – Version 0.45.1: Tests der Rückfrage beim Einspielen ohne git überspringen

- **Carsten** · 0.45 eingespielt; Schritt 4 stoppte mit 6 Fehlern in `tests/test_release_045.py`, nichts übernommen.
- **Claude** · Ursache: Die Tests zu S3 stellen `einspielen.sh` mit git nach; im Test-Container des Servers fehlt git (dort werden die Tests in `tests/test_einspielen.py` darum übersprungen, den neuen fehlte diese Weiche). Fehler ohne git nachgestellt, Weiche ergänzt, neuer Test: jede Testdatei, die das Skript mit git nachstellt, überspringt sich ohne git. Sonst unverändert gegenüber 0.45.

## 29.12.2026 – Version 0.45: Sicherheit (Phase 2) und UX-Review Release_27

- **Carsten** · Sicherheitsprüfung „aus Sicht eines Angreifers“ beauftragt; Server-Befehle ausgeführt; fail2ban für SSH eingerichtet (5 Fehlversuche in 15 Minuten → 15 Minuten Sperre); Dienst eines anderen Projekts auf dem Server bewusst nicht angefasst. Freigabe „S1–S3 umsetzen. U1–U3“, dann „0.45 mit S4 starten“; Cookie-Knöpfe bleiben wie bisher; UX-Paket Release_27 (Design-Chat) hochgeladen; Darstellung nach Vergleich vorher/nachher freigegeben.
- **Claude** · Prüfung von Code, Git-Historie (keine Geheimnisse), Website von aussen und Server; Befunde, Schwere und Entscheide in `docs/tests/pruefprotokoll_sicherheit_0.45.md`. Umgesetzt: S1 Zwischenspeicher nach genutzten Angaben statt ganzer Adresszeile, Anfragebremse der Website 10/50; S2 `/daten/` nur in der Vorschau; S3 Rückfrage in `einspielen.sh` bei `docker-compose.yml`, `Dockerfile`, `tools/`, `requirements*.txt`, `.github/` (Test des Skripts angepasst: zwei Antworten); S4 POST fremder Herkunft (Sec-Fetch-Site/Origin) → 403.
- **Claude** · UX-Review Release_27: U1 „Nicht eingestuft“ grau, Balken schraffiert (eine Detailzeile „Abweichung“ gibt es auf unserer Spielseite nicht); U2 Legende „Nicht auffällig“ als Chip; U3 `hyphens: manual`, weiche Trennstellen über `website.toml` nur im sichtbaren Text (Mönchengladbach, Wolverhampton – die einzigen Wörter ab 12 Buchstaben in der Namenstabelle), Auswertung unter 1100 px untereinander wie im Design. Vergleich vorher/nachher mit Testdaten (Fehler „Udi-/nese“ nachgestellt und behoben). Tests `tests/test_release_045.py` (30), Gegenprobe am Stand 0.44.

## 29.12.2026 – Version 0.44 eingespielt

- **Carsten** · `einspielen.sh github`, Stand `0f46735` (Pull Request #51); „Server und GitHub sind gleich“.
- **Claude** · Rückblick auf Paket 1 auf Frage von Carsten: Vereinfachungen überwiegend Kosmetik, Nutzen vor allem aus den Nebenbefunden. Vorschlag: Phase 2 Sicherheit vorziehen, Paket 2 als Fehlersuche (`code-review`), Paket 3 nur B1 und B6 (Entscheid offen; `01`, Abschnitt 0).

## 29.12.2026 – Version 0.44: Code-Prüfung Paket 1 (SEO-Agent), WebPage auf der Spielseite

- **Carsten** · Code mit dem code-simplifier prüfen, danach die Sicherheit; Plan in drei Paketen freigegeben (SEO-Agent 0.44, Website und Betrieb 0.45, Rechenkern/Import/Dashboard 0.46; je Prüfung, dann Release, dann das nächste Paket). „Ich gebe 0.44 so frei“ mit den Punkten 1, 2 und 6 der Befunde; dazu den vorgemerkten SEO-Punkt `WebPage`.
- **Claude** · Vergleich vorher/nachher gebaut (160 Ausgaben: Bericht, Empfehlungen, Datenbank, Statusmail, interner Reiter mit CSV, Showcase DE/EN mit allen Bereichen und Filtern, lastmod, Sitemaps; zwei Läufe gleich). code-simplifier über `app/seo_agent/`, `website/seoagent.py`, `website/lastmod.py`, `views/seo_agent.py`: 8 Dateien vereinfacht (Hilfsfunktionen `_ohne_crawl`, `_stufe`, `_psi_mittel`, `_crawl_daten`, `_neueste`, `_psi_stufe`, `_lauf`, `_ctr`; Kopie von `_schweizer_zeit` in `google_besuch` entfernt; nie benutzte Funktion `speicher.schliessen` entfernt). Jede Änderung geprüft, nichts verworfen; Vergleich gleich, volle Testsuite grün.
- **Claude** · Befunde des code-simplifiers: (1) veralteter Text im Reiter → korrigiert; (2) SEO-Anzeigen runden nicht kaufmännisch (2,5 → 2, 0,125 → 0,12) → neu `pruefungen.dezimal` für alle Anzeigen, Klickrate Klicks × 100 ÷ Impressionen, Veränderung mit Brüchen; (3) „0 Teile im Umfang“ bei einfacher Sitemap und (4) Zwischendateien ohne Prozessnummer → belassen; (5) Seitengrösse im Crawler erst nach dem Herunterladen begrenzt → Phase 2 (Sicherheit); (6) Übersicht des Moduls → ergänzt.
- **Claude** · Spielseite mit `WebPage` im JSON-LD (`website/seiten.py`; `08`, Abschnitt 4.2); Test W2 prüft jede Adresse der Sitemap gegen Prüfung 22 (hätte den Fehler gefunden, Gegenprobe am alten Stand). Tests `tests/test_release_044.py` (W, R, T). Doku `10` (Abschnitte 3, 6, 11), `08` (4.2, Versionen), `01` Abschnitt 0 (Plan der Code-Prüfung, Versionszeile).

## 28.12.2026 – Erstes Wochenende mit 0.43

- **Carsten** · SEO-Läufe seit 26.12. aus `seo.sqlite`: Crawl 27.12. 1’522 Seiten in 13 min, PageSpeed 36 Messungen in 5 min, URL-Prüfung 27.12. **1’242 Adressen in 27 min 42 s** (parallel seit 0.41, erwartet ca. 30 min; vorher 2 h 17 min), 28.12. nichts fällig, Wochenbericht 2026-W53 Score 92 (−1, erstmals mit 22 Prüfungen: 0 Fehler, 4 Warnungen, 16 Bestanden; die 2 Prüfungen der Sichtbarkeit zählen nie). Search Console: 222 Klicks in 28 Tagen (Daten bis 26.12.; eine Woche vorher 27).
- **Carsten** · Dashboard meldet „Neustart nötig seit Do 24.12.2026, 07:35“ (Ubuntu-Updates); der bedingte Neustart am Dienstag 29.12., 02:30 übernimmt ihn (`01`, Abschnitt 6.9).
- **Claude** · Laufzeit in `10`, Abschnitt 7, und `01`, Abschnitt 0, nachgetragen.
- **Carsten** · Befund des SEO-Agenten auf Spielseiten „Strukturierte Daten – erwarteter Typ fehlt: WebPage“. **Claude** · Ursache: Die Spielseite liefert seit 0.24 (Entfernen von `SportsEvent`) nur `BreadcrumbList`; Soll laut `08`, Abschnitt 4.2, ist `BreadcrumbList` + `WebPage`. Vorschlag 0.43.1. **Carsten** · „Bitte merken. Das machen wir in einem grösseren Release.“ → vorgemerkt in `01`, Abschnitt 0.

## 21.12.2026 – Version 0.43 eingespielt

- **Carsten** · `einspielen.sh github`, Stand `fde2c89` (Pull Request #50). Tests auf dem Server bestanden (1081 passed, 15 skipped), Neubau und Prüfung in Ordnung, 3 Testmails gesendet, GA4 lesbar, SEO-Agent: alle Zugänge in Ordnung, Prüfung im Browser in Ordnung; „Server und GitHub sind gleich“.
- **Claude** · Doku: `01`, Abschnitt 0 (In Betrieb, Als Nächstes, Versionszeile). Korrektur: Die Indexierungsprüfung vom 20./21.12. lief vor dem Einspielen; die Rich-Results-Angaben von Google kommen erst am 27./28.12., die neuen Prüfungen nach dem Crawl am 27.12.
- **Carsten** · Erster lastmod-Lauf 12:00: „lastmod: 1190 Adressen, 1190 geändert, 0 entfernt (39.5 s)“ – wie erwartet alle Adressen beim ersten Lauf, unter einer Minute. Nachgetragen in `08`, Abschnitt 10, und `01`, Abschnitt 0.
- **Carsten** · SEO-Läufe seit 19.12. aus `seo.sqlite`: Crawl 20.12. 1’402 Seiten in 12 min, PageSpeed 36 Messungen in 5 min, URL-Prüfung 20.12. nur 10 Adressen (22 s; die übrigen wurden vor weniger als 6 Tagen geprüft), 21.12. „Alle Adressen sind aktuell geprüft“, Wochenbericht 2026-W52 Score 93 (noch mit 20 Prüfungen). Die Laufzeit der parallelen URL-Prüfung lässt sich darum erst am 27./28.12. beurteilen (`01`, Abschnitt 0).

## 18.12.2026 – Version 0.43: lastmod in der Sitemap, Prüfungen hreflang und strukturierte Daten

- **Carsten** · „Variante B freigeben“ (lastmod per Fingerabdruck), Startseite und Spieltag mit lastmod, zusammen mit den Prüfungen in 0.43; „0.43 freigeben“ mit den drei Empfehlungen (hreflang in der Indexierung, Google-Fehler zu Rich Results = Fehler, Sprung im Score nur vermerken).
- **Claude** · Website: `website/lastmod.py` (Fingerabdruck von `<main id="inhalt">` ohne `?v=`, Kontakt ohne wechselnde Aufgabe; Speicher `import/seo/lastmod.json`; gesperrte Daten lassen die Datei unverändert), `sitemap.py` mit `<lastmod>` je Eintrag und je Teil im Index (`ziele_je_teil`), Sitemap-Speicher neu bei neuer Datei; Import-Dienst startet `python -m website.lastmod` nach jedem stündlichen Schnappschuss-Lauf als eigenen Prozess (nie doppelt). SEO-Agent: Crawler liest JSON-LD sowie `lastmod` und Sprachverweise der Sitemap; URL-Prüfung speichert das Rich-Results-Ergebnis (neue Spalte `rich`, alte Datenbanken werden ergänzt); Prüfungen 21 „hreflang“ und 22 „Strukturierte Daten“, `lastmod` in „Sitemap-Inhalt“ (fehlend nur bei Adressen aus dem vorigen Lauf), „von Google zuletzt gelesen“ in „Sitemap erreichbar“ und im Bericht; 8 neue Empfehlungsregeln (DE/EN, Englisch zur Freigabe A21); `seo.toml` mit `[hreflang]` und `[strukturierte_daten]`; Namen der Prüfungen in `texte/de.json`/`en.json`. Score ab der ersten Woche nach dem Einspielen mit 22 statt 20 Prüfungen (Vorwoche nicht neu gerechnet). Beim Bau gefunden und mit Test belegt: überdeckte Variable im Crawler (leere Sitemap-Angaben). Attrappe mit hreflang, JSON-LD und lastmod wie die Website; Tests `tests/test_release_043.py` (21), angepasst 040 P1/P2/Z6/M1/M2, 041 A2/B7, 042 S3/S7; `08`, Abschnitte 4.2, 10, 11; `10`, Abschnitte 3–6, 9.1, 11, 14; `06`, Abschnitt 10; `01`, Abschnitte 0, 4 und 7; `CLAUDE.md`.

## 18.12.2026 – Vorschlag 0.43: lastmod in der Sitemap, Prüfungen hreflang und strukturierte Daten

- **Carsten** · Fragen zur Sitemap und zur Indexierung; Auftrag „den lastmod ausarbeiten und fürs Release 0.43 vormerken“.
- **Carsten** · Entscheide 18.12.2026: Variante B „Fingerabdruck“, Startseite und Spieltag-Seite mit `lastmod`, zusammen mit den Prüfungen hreflang und JSON-LD in 0.43.
- **Claude** · Vorschlag in `08`, Abschnitt 10 (Fingerabdruck des Hauptinhalts im stündlichen Schnappschuss-Lauf, Speicher `import/seo/lastmod.json`, Alternative Regeln, Tests, drei offene Entscheide); `01`, Abschnitt 0 „Als Nächstes“. Vorschlag der Prüfungen 21 „hreflang“ und 22 „Strukturierte Daten“ (Rich-Results-Ergebnis aus der URL-Prüfung, ohne zusätzliches Kontingent) und der `lastmod`-Prüfung in `10`, Abschnitt 14.

## 18.12.2026 – Version 0.42 eingespielt

- **Carsten** · `einspielen.sh github`, Stand `43eac09`. Alle Schritte bis zur Abschlussfrage durchgelaufen (SEO-Agent: alle Zugänge in Ordnung); die Abschlussfrage blieb unbeantwortet, weil die SSH-Verbindung mit „keepalive ping timeout“ trennte (der neue Stand lief bereits). Stand danach auf dem Server mit `git log -1` bestätigt; die 3 Testmails sind angekommen (Carsten 18.12.2026).

## 17.12.2026 – Version 0.42: Showcase-Seite „SEO-Agent“, Methodik-Text (Release_26)

- **Carsten** · Release_26 (Methodik, Satz streichen) geschickt und 0.42 mit Showcase-Seite in Auftrag gegeben; Vorschlag freigegeben („0.42 freigeben“, 17.12.2026) mit Chip „Im Betrieb“ für Karte 03 und öffentlichen Suchbegriffen.
- **Claude** · Showcase-Seite `/showcase/ki-automation/seo-agent` und `/en/showcase/ai-automation/seo-agent` nach dem Entwurf Showcase_G_SEO_Agent (Release_25): `app/website/seoagent.py`, Vorlagen `showcase/seo.html` und `seo_grafik.html`, Stile `showcase-seo.css`. Echte Daten aus `bericht.json` und `empfehlungen.json`, nur lesend; SEO-Control-Center mit 7 Bereichen, Score-Ring, 20 Prüfungen, Empfehlungen, Indexierung, Technik, OnPage, Google-Suchleistung (7/28/90 Tage), Performance und Detailspalte je URL – ohne JavaScript, alles über geprüfte Parameter, 50 Zeilen je Seite. Notizen und Fehlertexte nie öffentlich. Englische Texte entworfen (A21, Freigabe offen). Karte 03 auf der KI-Seite verlinkt, Chip „Im Betrieb“. Abweichungen vom Entwurf in `10_SEO_Agent.md`, Abschnitt 12 (an den Design-Chat zu melden).
- **Claude** · Methodik (Release_26): zweiter Satz unter „Wann gilt ein Wert als auffällig?“ gestrichen, Deutsch und Englisch; der offene Release_24-Punkt zum Zusatz „in welcher Liga“ ist damit hinfällig (`08_Website.md`).
- **Claude** · Tests `tests/test_release_042.py` (17); angepasst `test_showcase_030.py` S2 und `test_release_039.py` R3. Doku `10_SEO_Agent.md` (2.3 A10, 3, 9.3 neu, 11, 12), `08_Website.md` (Versionen, Showcase-Tabelle, Release_26), `01` Abschnitt 0.

## 17.12.2026 – Version 0.41 eingespielt

- **Carsten** · OpenAI-Projekt mit Schlüssel eingerichtet (`SI_OPENAI_KEY` in `.env`), `einspielen.sh github`, Stand `82b7c8c` (Pull Request #48), bestätigt mit „j“. Container laufen, Adressen 302/200/200/401, 3 Testmails, GA4 lesbar, Zugänge des SEO-Agenten alle fünf in Ordnung (OpenAI: Modell `gpt-5.4-mini` verfügbar).

## 17.12.2026 – Version 0.41: SEO-Agent Teil 2 (Empfehlungen)

- **Carsten** · Vorschlag für 0.41 freigegeben („0.41 freigeben“, 17.12.2026): Empfehlungen aus Regeln, OpenAI formuliert nur, Status im internen Reiter, Verlauf; Regel für veraltete Angaben von Google, schnellere URL-Prüfung, Kleinigkeiten im Reiter.
- **Claude** · `seo_agent/empfehlungen.py`: 34 Regeln, Befunde je Regel und Seitentyp gebündelt, Dringlichkeit hoch/mittel/niedrig aus den Regeln, Texte Deutsch und Englisch (englische Texte zur Freigabe, A21); Status Offen/In Arbeit/Erledigt/Bewusst belassen, „Erledigt (behoben erkannt am …)“ und Wiederöffnen nur mit neueren Daten, Verlauf unbefristet; `empfehlungen.json` unter einer Schreibsperre der Datenbank. `seo_agent/ki.py`: OpenAI (Chat Completions, JSON, ohne temperature, Modell `gpt-5.4-mini`) formuliert nur bei geänderten Fakten, höchstens 40 Anfragen je Lauf, sonst Regeltexte; Zugangsprüfung über die Modellabfrage (kostenlos). Import-Dienst: Anfrage `seo_status` (bei belegter Datenbank eine Minute später). Regel B5: Google-Besuch vor dem eigenen Crawl und Seite heute indexierbar → Warnung „wartet auf erneuten Besuch von Google“ statt Fehler. URL-Prüfung mit 5 gleichzeitigen Anfragen (gemeinsamer Takt, je Faden eigene Sitzung), Adressen jünger als 6 Tage übersprungen. Reiter: Empfehlungen mit Statusformular, Erledigt/Belassen, Verlauf, CSV, Aufteilung „Nicht indexiert“, Teilwerte ohne Umbruch. Compose: `SI_OPENAI_KEY`, `SI_OPENAI_MODELL` (nur `soccer-import`). Tests `tests/test_release_041.py` (14), angepasst Q6–Q8 in `test_release_040.py`; `10`, Abschnitte 2–3, 5, 7–11, 13; `01`, Abschnitte 0, 3 und 6.10.

## 17.12.2026 – Version 0.40.1 eingespielt

- **Carsten** · `einspielen.sh github`, Stand `17fa8f1`, bestätigt mit „j“. Erster Lauf brach in Schritt 4 ab (Hostinger-Terminal trennte die Verbindung während der Tests), der nächste Aufruf machte ab den Tests weiter; versehentlich liefen zwei Läufe in zwei `screen`-Sitzungen (gleicher Stand, unschädlich). Sitemap-Teile danach 2,1–2,8 s statt 15–24 s (Messung Carsten 17.12.2026, erster Aufruf).

## 17.12.2026 – Version 0.40.1: Befunde des SEO-Agenten (Archiv-Pfeil, Sitemap)

- **Carsten** · Screenshots des Reiters „SEO-Agent“, zwei Abfragen auf dem Server (Sitemap-Zeiten 15–24 s je Teil; Google sah 630 der 647 noindex-Seiten zuletzt im November), Freigabe 0.40.1.
- **Claude** · Befunde eingeordnet (`10_SEO_Agent.md`, Abschnitt 13). Archiv: Pfeil zurück auf die Spieltag-Seite, wenn der vorherige Spieltag noch nicht begonnen hat (vorher 404 bei vorgezogenen Spielen, LaLiga 22/23). Website: Fenster der Spieltag-Seite je Liga und Tag einmal statt je Spiel (`Daten.fenster`; Sitemap Serie A lokal 8,6 s → 2,1 s), fertige Sitemap im Speicher bis zur nächsten vollen Stunde (eigener Speicher mit eigener Sperre). Vollvergleich vorher/nachher: 6’396 Datensätze gleich. Tests F1–F3 (`tests/test_release_0401.py`); `08`, Abschnitte 4.2 und 10, W18.

## 17.12.2026 – SEO-Agent: erster vollständiger Lauf

- **Carsten** · `seo_agent.lauf alles` von Hand (05:43–08:18): Crawler 1’396 Seiten (13 min), PageSpeed 36 Messungen (5 min), Indexierungsprüfung 1’144 von 1’146 Adressen (2 gescheitert, 2 h 17 min), Search Console Daten bis 15.12.2026 (19 Klicks in 28 Tagen), Gesamtbericht Woche 2026-W51: **Score 70**.
- **Claude** · Laufzeiten in `10_SEO_Agent.md`, Abschnitt 7. Befund: Die URL-Prüfung braucht ca. 7 s je Adresse (Antwortzeit von Google, keine Zeitüberschreitungen); bei der heutigen Regel prüfen Sonntag und Montag je alle Adressen. Vorschlag für 0.41 offen.

## 17.12.2026 – SEO-Agent: Zugänge eingerichtet

- **Carsten** · Zugänge nach `01`, Abschnitt 6.10: Dienstkonto in der Search Console („Eingeschränkt“), Search Console API und PageSpeed Insights API aktiviert, API-Schlüssel `seo-agent-pagespeed` (nur PageSpeed Insights API) in `.env`, `soccer-import` neu gestartet. `seo_agent.lauf pruefen`: alle vier Zugänge in Ordnung (Startseite /de/ indexiert, PageSpeed Desktop 100/100).

## 15.12.2026 – Version 0.40 eingespielt

- **Carsten** · Version 0.40 eingespielt (`868d1d4`, Pull Request #46). Tests bestanden, alle Container laufen, Adressen 302/200/200/401, 3 Testmails, GA4 lesbar, Prüfung im Browser in Ordnung. Die Zugangsprüfung des SEO-Agenten lief wie erwartet noch nicht mit (bisherige Fassung des Skripts); offen: Zugänge nach `01`, Abschnitt 6.10.

## 15.12.2026 – Version 0.40: SEO-Agent Teil 1 (Messung), Sitemap mit der ganzen Saison

- **Carsten** · Release_25 des Design-Chats (SEO & Website Quality Agent) übergeben. Entscheide 14.12.: öffentlich im Showcase mit echten Daten (A1), eigene Seite der Website (A2), Score aus den Prüfungen (A3), Sichtbarkeit nicht im Score (A4), Regeln + KI (A5), laufende Saison (A6), Deutsch und Englisch (A7), nur Desktop, Bing später (A8).
- **Carsten** · 15.12.: Klicktrend und Klickrate nur zur Information (wenig Besuche, keine Alarme); **OpenAI** (eigenes Konto mit Guthaben) statt Gemini/Mistral für die Formulierung – bewusste Abweichung vom Briefing („keine kostenpflichtige KI-API“). Phase 2 freigegeben (Vorschläge A9–A22, Aufteilung 0.40/0.41/0.42).
- **Claude** · Recherche: Gemini-Gratisstufe für Nutzer in EWR/Schweiz/UK nicht zulässig; OpenAI GPT-5.4 mini rund 1 $ im Monat. Kontingente: URL-Prüfung 2’000 je Tag und Property, Suchanalyse ohne praktische Grenze, PageSpeed mit Schlüssel.
- **Claude** · SEO-Agent Etappe 1 (`app/seo_agent/`, `app/config/seo.toml`): Crawler (laufende Saison und feste Seiten, Ketten, Schleifen, Sprungmarken, externe Links, Zertifikat), Search Console (Suchanalyse je Tag/Seite/Suchbegriff, Sitemaps), URL-Prüfung (Reihenfolge: nie geprüft → Kernseiten älter als 6 Tage → älteste), PageSpeed (Schlüssel nur im Kopf, INP nur aus Felddaten), 20 Prüfungen, Qualitätsscore mit Brüchen und kaufmännischer Rundung, Speicher SQLite in `import/seo/`, Zeitplan aus dem Import-Dienst als eigener Prozess (Nachholen, drei Versuche, Sperre, Notaus `SI_SEO_AGENT=0`), Zugangsprüfung `python -m seo_agent.lauf pruefen` (ab dem nächsten Einspielen in Schritt 5). Dashboard: Reiter „SEO-Agent“, Zeile im Reiter Datenimport/API; Statusmail: Abschnitt „SEO-AGENT“; keine Alarm-Mails (A20). `betrieb/besucher.sitzung` mit wählbarem Bereich (gleiches Dienstkonto).
- **Claude** · Fehler F1 (seit 0.35) behoben: Die Sitemap filterte Spielseiten der Saison 2026/27 weiter nach Anstoss ab `index_ab`, obwohl die Seiten seit 0.35 indexierbar sind → die Spielseiten von August bis November fehlten in der Sitemap. `website/sitemap.py` nutzt jetzt dieselbe Regel wie `seo.py`; Test F1, Test W19 angepasst.
- **Claude** · Im neuen Code vor dem Einspielen gefunden: Eine Sperre mit Prozessnummer 0 (oder ohne) galt als „läuft“ (`os.kill(0, 0)` trifft die eigene Prozessgruppe) – behoben, Test Z4.
- **Claude** · CodeQL im Pull Request: Zertifikatsprüfung liess TLS 1.0/1.1 zu (jetzt mindestens TLS 1.2, Test S5); Attrappe der Website verglich Adressen als Textanfang (jetzt Host genau).
- **Claude** · Tests S1–S5, C1–C2, P1–P5, Q1–Q8, Z1–Z6, M1–M2 mit einer Attrappe der Website (`tests/seo_attrappe.py`); lokal 1022 bestanden. Neue Doku `docs/10_SEO_Agent.md`; `01` (Abschnitt 6.10 Zugänge, Ordner, Architektur, Search Console abgehakt), `08` (Sitemap), `09` (Statusmail), CLAUDE.md (Quellen).

## 13.12.2026 – Version 0.39 eingespielt

- **Carsten** · Version 0.39 eingespielt (`98e8dd7`, Pull Request #45). 994 Tests bestanden, alle Container laufen, Adressen 302/200/200/401, 3 Testmails, GA4 lesbar, Prüfung im Browser in Ordnung.

## 13.12.2026 – Version 0.39: Glossar alphabetisch

- **Carsten** · Auftrag: Die Begriffe des Glossars je Themenbereich alphabetisch sortieren, je Sprache.
- **Carsten** · Release_24 des Design-Chats (Version 613, nur Texte) für 0.39 übergeben. Entscheide zu den offenen Punkten: „mehr als 15 % über oder mehr als 10 % unter“ (passt zu „strikt grösser“), Liga im Satz zu den Schwellen nennen, „Abweichungen“ auch im Absatz „Nicht eingestuft“, Rechenbeispiel +23,27 % übernehmen.
- **Claude** · Release_24 umgesetzt: Startseite Karte „Wir markieren“ / „We flag“ (Link „Unsere Methodik im Detail“ / „Learn more about our methodology“ am Ende, Punkt ausserhalb); Englisch „flag“ statt „highlight“ (Startseite SEO, Spieltag Description und SEO, Methodik „Putting it in context“); Methodik Ebene 1 neue Einleitung, Abschnitt „Wann gilt ein Wert als auffällig?“ (drei Absätze), drei Schritte neu, „Abweichungen“ statt „Kombinationen“ (Ebene 1 und Ebene 3 „Nicht eingestuft“), „We analysed the … seasons“, „Even good results can happen by chance.“; Rechenbeispiel +23,27 % / +23.27%. Website mit „ß“ („Fußballspielen“, „Anschließend“). Tests R1–R4 (`tests/test_release_039.py`). Englische Texte vom Design-Chat übersetzt, nicht durch die Übersetzungsprüfung gelaufen.
- **Claude** · `vorlagen/inhalt/glossar.de.html` und `glossar.en.html`: Begriffe in Grundbegriffe, Kennzahlen, Spielstatus sowie Datenstand und Zeiten alphabetisch nach dem angezeigten Namen (Deutsch: Umlaute wie der Grundbuchstabe, „Über 2,5 Tore“ unter U); Texte unverändert. Test G1–G2 (`tests/test_release_039.py`) prüft die Reihenfolge auf der fertigen Seite, auch für künftige Begriffe. `RELEASE.md` neu mit einem kurzen Blick auf Systemstatus und Alarme vor dem „j“ (Lehre aus 0.38). `08`, Abschnitt Glossar.

## 10.12.2026 – Version 0.38.1 eingespielt

- **Carsten** · Version 0.38.1 eingespielt (`59d6b37`, Pull Request #44). Tests, Neubau, Testmails und GA4 in Ordnung; die Abschlussfrage wurde durch einen Tippfehler nicht mit „j“ beantwortet (nur Meldung, der Stand läuft, nichts offen).

## 10.12.2026 – Version 0.38.1: Lebenszeichen in Schweizer Zeit

- **Carsten** · Befund nach 0.38: Alarm „Import-Dienst meldet sich nicht“ (kritisch, seit 08:56), Showcase „Systemstatus: Störung“, obwohl `soccer-import` läuft.
- **Claude** · Ursache: Fehler aus 0.38. `tools/ueberwachen.py` rechnet seit 0.38 in Schweizer Zeit, das Alter des Lebenszeichens aber noch gegen die Uhr des Servers (UTC) → 60 Minuten zu alt, Grenze 30. Neu `lebenszeichen_min` (beide Zeiten in Schweizer Zeit). Test S5 (`tests/test_release_038.py`, auch mit Rechner in UTC); alter Code nachgestellt: frisches Lebenszeichen = 60,0 Minuten.

## 10.12.2026 – Version 0.38 eingespielt

- **Carsten** · Version 0.38 eingespielt (`a71122f`, Pull Request #43). Tests bestanden, alle Container laufen, Adressen 302/200/200/401, 3 Testmails, GA4 lesbar, Prüfung im Browser in Ordnung.
- **Carsten** · Zeitplan-Eintrag für den bedingten Neustart eingerichtet (`30 1 * * 2 … --neustart-wenn-noetig`); vorher geprüft: keine Aufgaben von n8n oder article-generator um diese Zeit, die Docker-Aufräumjobs in `/etc/cron.d` stören nicht.
- **Carsten** · Ubuntu Pro (kostenloses persönliches Abo) angehängt: ESM Apps, ESM Infra und Livepatch aktiv. Token danach erneuert empfohlen (stand kurz im Chat, nicht in Git).

## 10.12.2026 – Version 0.38: Befunde im Betrieb

- **Carsten** · Entscheide: Updates sichtbar machen (Hinweis, Warnung erst nach 14 Tagen ohne Neustart); bedingter Neustart jeden Dienstag 02:30, nur wenn Ubuntu ihn verlangt; Ubuntu Pro mit Livepatch einrichten; Spam-Ablehnungen nur als Hinweis.
- **Claude** · `tools/ueberwachen.py`: Schweizer Zeit (Zone Europe/Zurich, laufende Dauern beginnen beim Wechsel neu), Updates/Livepatch/„Neustart nötig“/Start stündlich in `server.json`, Warnung „Server-Neustart steht seit n Tagen aus“ ab 14 Tagen, neuer Aufruf `--neustart-wenn-noetig` (nicht bei laufendem oder offenem Einspielen; `import/neustart.json`). `betrieb/pruefungen.py`: Spam-Ablehnungen ohne Alarm, Hinweis im Dashboard. Dashboard „Datenimport/API“ und Statusmail mit Update-Zeilen. Doku `01` (5, 6.9), `09` (3.2, 4, 6). Tests S1–S4 (`tests/test_release_038.py`).

## 10.12.2026 – Befunde im Betrieb, für 0.38 vorgemerkt

- **Carsten** · Systemstatus „Warnung offen“: Alarm „Kontaktformular: Versand gescheitert“ (09.12.2026, 14:33). Ursache laut Meldung: Hostinger lehnte die Nachricht als Spam ab (`554 5.7.1 Spam message rejected`); eigener Test des Formulars funktioniert. Server neu gestartet (Hinweis „System restart required“ nach automatischen Updates).
- **Claude** · Befund: Das Dashboard „Datenimport/API“ vergleicht die Zeit der Servermessung (UTC) mit Schweizer Zeit und meldet fälschlich „älter als 5 Minuten“. Beides für 0.38 vorgemerkt (`01`, Abschnitt 0).

## 09.12.2026 – Version 0.37 eingespielt

- **Carsten** · Version 0.37 eingespielt (`9433f67`, Pull Request #42), nach einem Verbindungsabbruch in `screen` fortgesetzt. 969 Tests bestanden, Adressen 302/200/200/401, Testmails, GA4 lesbar.

## 09.12.2026 – Version 0.37: Korrekturfenster 14 Tage

- **Carsten** · Befund: Viele „späte Korrekturen“ (z. B. Ballbesitz je Halbzeit ±1) zum Freigeben von Hand, obwohl es normale Nachträge sind. Entscheid: Korrekturfenster R1 von 7 auf 14 Tage.
- **Claude** · `importer/einstellungen.py` (`CORRECTION_DAYS = 14`), Texte im Dashboard folgen der Einstellung; `06` (R1, Abschnitt 10), `05`, `07`. Test R1 in `tests/test_import_015.py` angepasst (Korrektur an Tag 10–12 wird selbst übernommen, erst danach Entscheid).

## 02.12.2026 – Version 0.37: Zurück-Link im Showcase

- **Carsten** · Release_23 des Design-Chats (Entwurf 598) fürs nächste Release übergeben.
- **Claude** · Showcase-Seiten KI und Projekt (DE/EN): Link „Zurück zur Übersichtsseite“ / „Back to overview page“ im Hero über der kleinen Überschrift, Ziel `/showcase` bzw. `/en/showcase` (`showcase.kopf.back_ov`, `.sx-ov` in `showcase-entwurf.css`, Fokusrahmen hellgrün). Hero bleibt 470 px hoch (gemessen bei 1280 und 1680 px). Release_23 Punkt A (Untertitel) ist seit 0.34, Punkt C (Karte 02 „Im Betrieb“ mit Link) seit 0.33 umgesetzt. Tests Z1–Z3 (`tests/test_release_037.py`). Bereinigungsliste (`01`, 8.1) geprüft: keine offenen Punkte.

## 01.12.2026 – Version 0.36 eingespielt, Server-Updates

- **Carsten** · Version 0.36 eingespielt (`760a7d1`, Pull Request #41). Erster Lauf durch Verbindungsabbruch gestoppt; zweiter Lauf in `screen` setzte bei den Tests fort und bestand (960 Tests, Testmails, GA4 lesbar).
- **Carsten** · Server-Updates (`apt upgrade`, 20 Pakete, u. a. Docker, containerd, systemd) und Neustart: alle Container nach 2 Minuten wieder da, Adressen 302 / 200 / 401 (`/dashboard` 307 auf `/dashboard/`), kein Neustart mehr nötig; zurückgehalten bleibt nur `cloud-init` (auf dem Server gesperrt, bewusst nicht installieren).

## 01.12.2026 – Version 0.36: Wetttyp-Mix der Top Anomalien

- **Carsten** · Befund: Auf der Startseite stehen nur Wetten „Über 2,5 Tore“. Entscheide: höchstens zwei Spiele je Liga
  und höchstens zwei gleiche Wetttypen; ist der beste Wetttyp einer Begegnung vergeben, zählt ihre nächstbeste
  Auffälligkeit („Ja, nächstbeste“); Ersatz für einen Übersprung nur mit Signalqualität „stark“, sonst Auffüllen
  ohne Grenzen („Nur stark“). Beim Einspielen auch die ausstehenden Server-Updates einspielen und neu starten.
- **Claude** · `core/top.py` (`select_top`, `MAX_PER_KPI = 2`): Wetttyp-Mix zusätzlich zum Liga-Mix; Auswahl über alle
  auffälligen Kennzahlen je Begegnung in der Rangfolge, danach Auffüllen. Gilt für Dashboard und Startseite. Tests M1–M3
  (`tests/test_release_036.py`). Bestätigte Testfälle **P23** und **W15** mit neuen Erwartungswerten (bisherige als
  Kommentar). Regelwerk v2.9 (2.6), Dashboard-Briefing (Kapitel 5 und Text unter der Liste), `08` (Ranking, W15).
  Text „Verteilung der Spiele“ im Dashboard ergänzt. Bereinigungsliste (`01`, 8.1) geprüft: keine offenen Punkte.

## 01.12.2026 – Version 0.34 eingespielt

- **Carsten** · Version 0.34 eingespielt (`5f87688`, Pull Request #39), davor 0.33 (`295b3de`). Erster Lauf stoppte mit „/ antwortet mit 302 statt 301“: Das laufende Skript war noch die alte Fassung (liest sich vor dem Start ganz ein). Zweiter Lauf mit der neuen Fassung bestanden (952 Tests, `release.json` 0.34).

## 01.12.2026 – Version 0.35 eingespielt

- **Carsten** · Version 0.35 eingespielt (`b81fb31`, Pull Request #40). Zwei Abbrüche: Verbindung zum Server; danach „/ antwortet mit 502“, weil die Website nach dem Neubau noch startete (Sekunden später 302). Dritter Lauf bestanden (955 Tests, Testmails, GA4 lesbar). Platzhalterseite vom Skript gestoppt.
- **Claude** · `tools/einspielen.sh`: wartet seit 0.36 auch auf die Startadresse (301/302), bevor es prüft.
- **Carsten** · Server neu gestartet (01.12.2026, ca. 09:12): alle Container nach 4 Minuten wieder da, Adressen 302/200/200/401, Hinweis „System restart required“ erledigt.

## 01.12.2026 – Version 0.35: Ganze Saison im Index, Betrieb

- **Carsten** · Entscheide: Spielseiten der ganzen Saison 2026/27 in den Index; Punkte 1 (Datenrechte), 2 (Server aufräumen), 4 (Rundum-Prüfung), 6 (Glossar), 7 (Showcase-Zahlen) jetzt, die übrigen für später notieren.
- **Claude** · `website/seo.py` und `config/website.toml` (`spiele_index_saison = "2026/2027"`): Spielseiten dieser und späterer Saisons auch mit Anstoss vor dem Livegang indexierbar, übrige Bedingungen unverändert. Test S1.
- **Claude** · Container ohne root: `Dockerfile` mit Benutzer 10001; `tools/einspielen.sh` ordnet `data/`, `import/`, `backup/`, `geheim/` diesem Benutzer zu (`geheim/` 700/600, `website-bilder/` lesbar) und stoppt die Platzhalterseite; diese startet nur noch im Rückweg (Profil `rueckweg`). Tests C1, C2; Schutz-Test der Skripte angepasst.
- **Claude** · Glossar DE: „letzte 10 Ligaspiele jeder Mannschaft“ (wie Methodik D1). Showcase „Projekt“: 9’771 / 5’938 Codezeilen, „> 950 Testfälle“ (gezählt am 01.12.2026).
- **Claude** · Rundum-Prüfung, Teil statische Prüfung: ruff (Fehler, Bugbear, Vereinfachungen) über `app/`, `tools/`, `tests/`; behoben: unbenutzte Importe in `tools/ueberwachen.py`, offener Datei-Handle in `website/seo.py`. Übrige Hinweise geprüft (u. a. Schleifenvariable in `core/fixtures.py` ohne Fehlerwirkung, Cache-Schlüssel in `state.py` gewollt).
- **Claude** · Datenrechte: football-data.co.uk erlaubt die Daten laut eigener Seite nur für private Personen; die Bedingungen von API-Football konnten nicht gelesen werden (Seite aus der Arbeitsumgebung gesperrt). Entscheid Carsten offen.

## 01.12.2026 – Version 0.34: Startseite nach Browsersprache, Partien im Importprotokoll

- **Carsten** · Befund: `soccer-intelligence.com` öffnet immer Deutsch, auch mit englischem Browser. Entscheide: Browser ohne Deutsch und Englisch (z. B. Französisch) erhalten Englisch; die eigene Wahl im Sprachmenü wird nicht gespeichert (kein Cookie).
- **Claude** · `website/adressen.py` (`browser_sprache`) und `website/vorschau.py`: `/` leitet nach `Accept-Language` auf `/de/` oder `/en/` weiter – vorübergehend (302, `Vary: Accept-Language`, kein Zwischenspeicher), weil das Ziel je Besucher verschieden ist; ohne Kopfzeile Deutsch (Suchmaschinen, Prüfskripte, x-default unverändert). `tools/einspielen.sh` und `tools/zurueck.sh` akzeptieren 302. Tests L1–L3 (`tests/test_release_034.py`), bestehende Tests von 301 auf 302 angepasst. Bereinigungsliste (`01`, 8.1) geprüft: keine offenen Punkte.
- **Carsten** · Wunsch: Im Dashboard („Datenimport/API“) soll auch das „Protokoll der letzten 14 Tage“ beim Anlass die Partie nennen, wie „Läufe heute“.
- **Claude** · `views/datenimport.py` (`partien_zum_lauf`, `anlass_text`): Partien aus dem Spielplan mit derselben Zuordnung wie „Läufe heute“ (spätester geplanter Lauf höchstens 6 Stunden vor dem Start), auch für Wiederholungen und ältere Einträge. Test P1.
- **Carsten** · Design-Anpassung Release_22 (Entwurf 588): Auf der KI-Seite des Showcase entfallen die Untertitel der Gruppen A und B (Prüfformular K6, K13).
- **Claude** · `vorlagen/showcase/ki.html`: beide Absätze entfernt, Textschlüssel `gA_s`/`gB_s` (DE/EN) und Stilklassen `sx-106`/`sx-117` gestrichen. Test K1; bei 1280 und 1920 px kein Querscrollen, Karten unverändert.
- **Carsten** · Besuchermonitoring Nachtrag 2 (Release_21, Entwurf v590): Karte „Kontaktformular-Conversion“, Hinweis zur Messdauer bis 26.01.2027 (Carsten schrieb 26.01.2026, gemeint 2027).
- **Claude** · `website/besucher.py` (`messdauer`), `vorlagen/showcase/besucher.html`, `statisch/showcase-besucher.css`, Texte DE/EN: Streifen mit Messtagen und Fortschritt, solange er steht alle Veränderungen „–“ (grau), Zeile „noch nicht möglich“, keine Hinweise „Geringe Fallzahl“ / „Kein Vergleich“; Datum `ga4_vergleich_ab` in `config/website.toml`; Beschriftungen zweizeilig gleich hoch; Datum DE mit führenden Nullen. Nach dem Zusammenführen mit 0.33: Test-Hilfen reichen `sprachen` weiter (`test_besucher_032`, `test_einwilligung_028`). Tests B1, B2; axe DE/EN bei 1280/1680 px ohne Befund.
## 01.12.2026 – Version 0.33: Besuchermonitoring, Teil 2 Dashboard (Release_21)

- **Claude** · Täglicher Abruf aus GA4 im Import-Dienst (`betrieb/besucher.py`, ab 05:30, drei Zeiträume mit Vorzeitraum je direkt abgefragt, Verlauf ab Messbeginn 26.11.2026, nur zusammengefasste Werte in `import/besucher/besucher.json`; bei Fehlern bleibt der letzte Stand, neuer Versuch nach einer Stunde); Befehl `python -m betrieb.besucher abrufen`; Alarm „Besuchermonitoring: Abruf gescheitert“ (`docs/09`, 3.1).
- **Claude** · Dashboard `/showcase/ki-automation/visitors` und `/en/showcase/ai-automation/visitors` nach dem Entwurf (Release_21), ohne Datumsfelder und Demo-Elemente, Conversion-Rate statt Absprungrate, Regeln geringe Fallzahl (Basis 50, Raten in Prozentpunkten), Leerzustände; Stile als Klassen (`showcase-besucher.css`); Karte 02 verlinkt und „Im Betrieb“. Neue Texte vorläufig (`docs/08`, 13.3).
- **Claude** · Tests W1–W6 (`tests/test_besucher_033.py`) mit nachgebauter Data API (`tests/ga4_attrappe.py`); `test_showcase_030.py` und `test_release_031.py` angepasst. axe-core ohne Befund (1280 und 1680 px). Bereinigungsliste (`01`, 8.1) geprüft: keine offenen Punkte.

## 29.11.2026 – Besuchermonitoring: Entscheide vor Teil 2

- **Carsten** · Benutzerdefinierte Dimension `cta` in GA4 angelegt. Entscheide: Karte 02 mit dem Release des Dashboards klickbar (V5); vorerst nur Desktop (V6 geändert); keine Demo-Ansicht, Start mit echten Zahlen (V10). Idee „Zahlen × 3“ für später festgehalten, nicht entschieden (`docs/08_Website.md`, 13.4).
- **Claude** · `08`, Abschnitt 13 nachgeführt; Rückmeldung an den Design-Chat zu Release_21 erstellt (nicht im Repository); Einwand zur Idee „× 3“ und Alternative Hochrechnung mit Zustimmungsquote festgehalten.

## 28.11.2026 – Version 0.32 eingespielt und geprüft

- **Carsten** · Version 0.32 eingespielt (`e496019`, Pull Request #37), 881 Tests bestanden. Die Prüfung von GA4 lief noch nicht mit (beim Einspielen gilt die bisherige Fassung von `einspielen.sh`); von Hand: zuerst „Data API nicht aktiviert“, nach dem Aktivieren im Cloud-Projekt „GA4-Zugriff in Ordnung“ (letzte 7 Tage: 15 Besucher, 42 Sitzungen, 169 Seitenaufrufe).
- **Carsten** · Im Browser geprüft: `cta_click`, `methodik_read_half` und `contact_form_success` in der Echtzeit-Ansicht, je einmal; Neuladen der Bestätigung und falsche Rechenaufgabe zählen nicht; Zähler mit genau einer Zeile (Zeit, Sprache).
- **Carsten** · 0.31 wurde am Donnerstag, 26.11.2026, eingespielt. Entscheid V9: Methodik im Dashboard nur „mindestens halbe Seite“.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und 6.8; 0.31 in der Versionstabelle; `08`, V9): Hinweis, dass die GA4-Prüfung beim Einspielen erst ab 0.33 erscheint.

## 28.11.2026 – Version 0.32: Besuchermonitoring, Teil 1 Messung (Release_21)

- **Carsten** · Paket Release_21 des Design-Chats (Entwurf Besuchermonitoring) und Briefing „Visitor Intelligence Dashboard“ übergeben. Entscheide V1–V8 (`docs/08_Website.md`, Abschnitt 13.1): Reihe des Entwurfs mit Conversion-Rate statt Absprungrate; nur Schnellwahl 30/90 Tage/12 Monate ohne Datumsfelder; Server zählt die Kontaktanfragen; Conversion-Rate aus dem GA4-Ereignis (Option 2); Adresse `/showcase/ki-automation/visitors`; Mobil nach Release_21 §11; eigene Besuche vorerst nicht ausgeschlossen; eigener Chat. Texte für geringe Fallzahl, Vorzeitraum, Leerzustand und Einwilligung freigegeben.
- **Carsten** · Google eingerichtet: Cloud-Projekt `soccer-intelligence-ga` mit Data API, Dienstkonto `ga4-leser` als Betrachter in der Property `565372051`, Schlüssel in `geheim/` auf dem Server, Aufbewahrung 14 Monate, Google-Signale aus.
- **Claude** · `site.js`: drei Ereignisse nur nach Zustimmung – `contact_form_success` (nur mit frischem, signiertem Kennzeichen aus der Weiterleitung nach einem erfolgreichen Versand; Adresse danach gekürzt, Neuladen zählt nicht), `cta_click` mit `cta` (Kontakt im Kopf/Footer, Excel-Download, E-Mail im Impressum), `methodik_read_half`. Vorlagen mit `data-cta` und `data-ereignis`.
- **Claude** · `website/kontakt.py`: Server-Zähler der erfolgreichen Kontaktanfragen (`import/besucher/kontaktanfragen.jsonl`, nur Zeit und Sprache, nur öffentliche Website); Weiterleitung `?gesendet=<zeit>.<signatur>` statt `?gesendet=1`.
- **Claude** · `betrieb/besucher.py`: Verbindungstest zur GA4 Data API (`google-auth` 2.62.2, REST, nur lesend), verständliche Fehlermeldungen, Schlüssel nie in der Ausgabe; Einspiel-Skript prüft den Zugriff in Schritt 5 (nur Hinweis). `docker-compose.yml`: `geheim/` nur lesend in `soccer-import`, `import/besucher` schreibbar in `soccer-website`; `.gitignore` mit `geheim/`. Doku `01` (Abschnitt 0, 4, 6.8, 8), `08` (Abschnitt 13), `09` (Abschnitt 6).
- **Claude** · Tests V1–V6 (`tests/test_besucher_032.py`) mit Browser-Test `tests/browser/ereignisse.js`; `test_betrieb_023.py` an das Kennzeichen angepasst. Bereinigungsliste (`01`, 8.1) geprüft: keine offenen Punkte.
## 26.11.2026 – Version 0.31 eingespielt, Repository öffentlich

- **Carsten** · Version 0.31 eingespielt (`685338b`, Pull Request #36); Prüfung im Browser und Testmails in Ordnung. Showcase-Foto und beide Vorschaubilder auf dem Server. Repository auf GitHub öffentlich geschaltet, README mit vier Screenshots (`docs/*.png`).
- **Claude** · Prüfung des öffentlichen Repositorys (79 Commits, 3 Zweige): keine Schlüssel, Tokens, Passwörter oder Hashes, `.env` nie committet, keine private E-Mail-Adresse. Offen: Datenrechte der Datenbank-Kopien und API-Rohdaten (`tests/referenz/`, frühere `data/` in der Historie), Schutz von `main`, Secret scanning; Vorschläge zu README, Topics und Social Preview an Carsten.

## 26.11.2026 – Version 0.31: Showcase Englisch, kompakter Hero, Archiv, „Wie lese ich das?“ (Release_20, Design 582)

- **Carsten** · Version 0.30.1 eingespielt (`fa4221c`, Pull Request #35); Server läuft in UTC, `server.json` aktuell.
- **Carsten** · Entscheide zu Release_20: Englisch für den Showcase freischalten (Texte Release_16/18), Adresse `/en/showcase/ai-automation`, eigenes englisches Vorschaubild, Texte „Wie lese ich das?“ mit den drei Korrekturen (a „jeder Mannschaft“, b „standout statistics … (high, medium or low)“, c „vom Ligadurchschnitt aus“), Archiv nur ohne Legende, wenn alle Partien gespielt sind, kompakter Hero nach den Vorlagen des Design-Chats statt „Header 10 % schmaler“.
- **Claude** · Showcase: Englisch freigeschaltet (`SPRACHEN_FREI`), Sprachauswahl im Kopf (`<details>`, `site.js` für `aria-expanded`, Esc, Klick daneben), `hreflang` DE/EN, Vorschaubild je Sprache (`showcase-vorschau-en.jpg`, nur auf dem Server). Kompakter Hero nach Design 581/582 (Stilklassen angepasst, Kacheln der Startseite mit eigenen Klassen), unter 1500 px kleinere Abstände in der Navigation, damit der Kopf bei 1280 px passt. Englische Texte nach Release_16 abgeglichen (u. a. „Imported“, „Control run“, „Server utilisation“, „System status: Warning / Critical issue“, Uhrzeiten mit „at“).
- **Claude** · Archiv (Release_17): Sind alle Partien gespielt, entfallen Legende, „Wie lese ich das?“ und „· n auffällig“; sonst unverändert. Spielseite nach dem Spiel (Release_19): fünf Einträge und Schlusssatz in DE und EN; Regel „Bestätigt“ unverändert.
- **Claude** · Tests A1–A2, B, C, D, E (`tests/test_release_031.py`); `test_showcase_030.py` an die Freischaltung angepasst. axe-core auf acht Showcase-Seiten (DE/EN, 1280 und 1680 px) ohne Befund, kein Querscrollen; Startseite 987 px hoch (Entwurf 990 px); „Wie lese ich das?“ bei 360 und 412 px ohne Überlauf.

## 26.11.2026 – Version 0.30.1: Showcase-Dashboard Zeitzonen

- **Carsten** · Prüfung 0.30 im Browser: Dashboard zeigt „Letzter Datenstand 03:01 Uhr“ und „Website & Server: Werte vorübergehend nicht verfügbar“. Foto folgt (wird heute Abend hochgeladen). KI-Karten ohne Link und englischer Footer korrekt.
- **Claude** · Zwei Fehler behoben (`website/showcase.py`): Die Änderungszeit der Datenbank kommt in UTC und wird jetzt in Schweizer Zeit angezeigt (04:01 statt 03:01). Die Aktualität der Server-Werte wird über die Änderungszeit von `server.json` geprüft statt über deren Feld „zeit“, das das Prüfskript in der Uhrzeit des Servers (UTC) schreibt – dadurch galten die Werte als eine Stunde alt. Test S9.
- **Carsten** · Die Website erscheint in Google (Startseite, Methodik); das Logo fehlt noch (graue Weltkugel).
- **Claude** · Website-Symbol geprüft: `favicon.ico` enthält 48 × 48 (Vorgabe Google: Vielfaches von 48 px), dazu SVG; neu zusätzlich PNG 192 × 192 im Kopf (`basis.html`), `sizes` der ICO-Datei korrigiert. Google holt das Symbol mit eigenem Crawler, das dauert erfahrungsgemäss Tage bis wenige Wochen. Test W34.

## 26.11.2026 – Version 0.30 eingespielt (mit 0.29)

- **Carsten** · Version 0.30 eingespielt (`a38a0fb`, Pull Request #34), enthält 0.29 (englische Texte). Prüfung im Browser folgt.
- **Claude** · Stand nachgetragen; Rückmeldung an den Design-Chat zu Release_14 und Release_15 erstellt (offene Fragen dort).

## 26.11.2026 – Version 0.30: Showcase (Release_15, Design 575)

- **Carsten** · Entscheide: Adressen `/showcase`, `/showcase/project`, `/showcase/ki-automation`, `/showcase/ki-automation/data` (Englisch `/en/showcase/…`, vorerst nicht freigeschaltet); noindex, keine Verlinkung von der Plattform; nur Desktop; kein Cookie-Hinweis; Foto und Linkvorschau mit Foto (Bilder nur auf dem Server); Codezeilen 7’524 / 4’621 und „> 800 Testfälle“ als feste Zahlen, Version und Spiele live, „23“ Kombinationen; gleicher Hero-Satz auf Showcase und Projekt; Chip „In Entwicklung“ beim Wettbewerbsmonitoring; n8n bleibt; Entwurfs-Symbole statt Original-Logos; Dashboard-Zahlen aus dem Backend, fehlende Kennzahlen bauen, leere Zustände mit eigenen Texten.
- **Claude** · Vier Showcase-Seiten nach den Entwürfen (`website/showcase.py`, `vorlagen/showcase/`, `statisch/showcase.css`, `statisch/showcase-entwurf.css` – Stile der Entwürfe als Klassen, weil eingebettete Stile nicht erlaubt sind). Dashboard mit Live-Werten: Bestand, Ereignisprotokoll, Alarme, server.json; neu im Backend: `betrieb/kennzahlen.py` (Tagesverlauf der Datenprüfung, Backups), Verfügbarkeit je Tag im Prüfskript, `release.json` im Einspiel-Skript. Tabelle „Letzte Importe“ als echte Tabelle. Tests S1–S8 (`tests/test_showcase_030.py`); axe-core ohne Befund (1280 und 1680 px).
- **Claude** · Gezählt am 26.11.2026 (ohne Leerzeilen, Kommentare, Beschreibungen): Rechenkern/Import/Betrieb ≈ 5’200, internes Dashboard ≈ 2’200, Website ≈ 4’500 Zeilen, Tests ≈ 6’700 Zeilen und 810 Testfälle; 23 Kombinationen mit Schwelle.

## 26.11.2026 – Version 0.29: Englische Texte (Release_14, Design 571)

- **Carsten** · Entscheide zur zweiten Übersetzungsprüfung: «anomaly» → «standout» als Paket, Standard-Sätze S1 (Signalqualität), S2 (Footer), S3 (Wetten), «tipsters» bleibt, zwei deutsche Klarstellungen in der Methodik (D1 «jeder Mannschaft», D2 Spanne).
- **Claude** · Englische Sprachdatei, Methodik, Glossar und Impressum nach Release_14 angepasst (Chips, Gruppen, Box «Standout threshold», Legenden, SEO-Texte, Title/Description, Footer, Excel-Spaltenkopf «Statistic», Untertitel Ebene 3, «overall rate»). Methodik DE: D1 und D2. Abnahme-Suche als Test (`tests/test_englisch_029.py`): kein «anomal», «metric» (ausser «Metrics»), «normal rate» usw. mehr im Englischen. Bestehende Tests angepasst. Umbruch bei 360 px geprüft.
- **Offen (Carsten):** deutsche Klammer der Mindestanforderungen angleichen? Glossar DE spricht weiterhin von «letzten 10 Ligaspielen beider Teams» (D1 galt nur für die Methodik) – angleichen?

## 26.11.2026 – Version 0.28 eingespielt

- **Carsten** · Version 0.28 eingespielt (`4069af4`, Pull Request #32; Tests grün, drei Testmails). GA4-Echtzeit zeigt nach Zustimmung 1 aktiven Nutzer (Schweiz). Prüfung im Netzwerk-Tab am Arbeitsrechner nicht möglich; „vor der Zustimmung nichts an Google“ ist durch den Browser-Test E7 belegt. In GA4 zwei Konten „Soccer Intelligence“ gefunden: 417115377 (Property 565372051, `G-9XH0LGQLQ7`, in Gebrauch) und 417487272 (vermutlich leer, doppelt angelegt).
- **Carsten / Claude** · GA4-Einstellungen gemeinsam durchgegangen und abgeschlossen (Konto 417115377, Property 565372051): Aufbewahrung 14 Monate, Google-Signale aus (waren an), personalisierte Anzeigen für alle Regionen aus, detaillierte Standort- und Gerätedatenerfassung aus, Datenweitergabe an Google alle vier Optionen aus (waren an). Doppelt angelegtes, leeres Konto 417487272 gelöscht.
- **Claude** · Stand nachgetragen.

## 26.11.2026 – Version 0.28: Cookie-Hinweis und Google Analytics

- **Carsten** · Entscheide: Aufbewahrung in GA4 14 Monate (wie in der geprüften Datenschutzerklärung), keine Messung in der Vorschau, Umsetzung genau nach den Entwürfen Cookie_Hinweis und Cookie_Einstellungen. Wunsch: nach dem Release die Einstellungen in GA4 gemeinsam durchgehen.
- **Claude** · Cookie-Hinweis in jeder Seite (`basis.html`, `site.css`, `site.js`): zwei gleichwertige Knöpfe, kein Link, erscheint nur ohne gespeicherte Wahl; eigenes Cookie `cookie_wahl` 6 Monate. Seite Cookie-Einstellungen (`vorlagen/cookie.html`, `seiten.cookie_html`, `vorschau.py`): zeigt die Wahl, funktioniert mit und ohne Skript (Formular, Set-Cookie, 303), noindex. Google Analytics 4 (`G-9XH0LGQLQ7` in `website.toml`) wird erst nach Zustimmung geladen und nur auf der öffentlichen Website; Widerruf beendet die Messung und löscht `_ga`/`_ga_*`. CSP mit den Google-Adressen nur bei Mess-ID. Texte DE/EN nach den Entwürfen.
- **Claude** · Fehler gefunden: In der englischen Datenschutzerklärung stand ein deutsches Wort zu viel („… Google browser add-on verhindern.“) – entfernt, Test E6.
- **Claude** · Tests E1–E7 (`tests/test_einwilligung_028.py`), darunter ein Browser-Test mit Chromium: vor der Zustimmung keine Anfrage an Google. axe-core ohne Befund (DE/EN, 390 und 1280 px, mit sichtbarem Hinweis), kein Querscrollen. Doku `08`, Abschnitt 4.3.

## 26.11.2026 – Version 0.27.1 eingespielt

- **Carsten** · Version 0.27.1 eingespielt (`cacbb83`, Pull Request #31). `https://www.soccer-intelligence.com/en/` → 308 auf `https://soccer-intelligence.com/en/` (Traefik antwortet bei „permanent“ mit 308 statt 301 – ebenfalls dauerhaft, für Google gleichwertig); `http://www…` → 308 auf `https://www…`. Offener Punkt www erledigt.
- **Carsten** · Google Search Console: Property `https://soccer-intelligence.com/` über DNS-TXT bei Hostinger bestätigt, Sitemap eingereicht (anfangs „Konnte nicht abgerufen werden“; Abruf mit Googlebot-Kennung = 200, `application/xml`).
- **Claude** · Stand nachgetragen.

## 26.11.2026 – Version 0.27.1: www leitet weiter

- **Carsten** · Abklärung www auf dem Server: DNS zeigt auf unseren Server, `http://www` → 308 auf `https://www`, dort 404 mit Standard-Zertifikat; Traefik mit HTTP-Challenge und globaler Umleitung auf HTTPS.
- **Claude** · Router `soccerwww` im Container `soccer-website` (`docker-compose.yml`): Zertifikat über `letsencrypt`, Middleware `soccerweb-www` (redirectregex, dauerhaft) auf dieselbe Adresse ohne www; beide Router mit ausdrücklichem Dienst `soccerweb`. Test `test_www_leitet_auf_die_adresse_ohne_www` (Labels, Ausdruck und Ersetzung nachgerechnet, keine Schleife). Doku `01` Abschnitte 0, 3 und 8.

## 26.11.2026 – Version 0.27 eingespielt: Website live

- **Carsten** · Version 0.27 eingespielt (`d6f712f`, Pull Request #30; Tests grün: 744 bestanden, 13 übersprungen, 18 langsame abgewählt; drei Testmails) und Livegang-Befehl ausgeführt: `/` = 301, `/de/` = 200, `/sitemap.xml` = 200, `/dashboard/` = 200, `/vorschau/` = 401. Prüfung im Browser (7 Punkte) bestanden.
- **Carsten** · Komprimierung und HSTS geprüft (offen seit 0.24): `content-encoding: zstd`, `strict-transport-security: max-age=31536000` – erledigt. PageSpeed Insights mobil: Leistung, Barrierefreiheit, Best Practices und SEO je 100 – Tempo-Frage aus 0.24 erledigt.
- **Carsten** · Befund: `www.soccer-intelligence.com` ohne HTTPS (Browser-Warnung) – offener Punkt in `01`, Abschnitt 8.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle; erledigte Punkte aus Abschnitt 8 entfernt).

## 25.11.2026 – Version 0.27: Livegang

- **Carsten** · Entscheide zum Livegang: Archivseiten der laufenden Saison je Liga indexierbar, auch Spieltage vor dem Livegang (1a); Website übernimmt `/`, Platzhalterseite läuft vorerst als Rückweg weiter (2); `index_ab` = 26.11.2026 (3); englische Begriffe „success rate“, „uplift“, „Over 2.5 goals“ bleiben (4a); Statusmail meldet die Sitemap (5); Search Console nach dem Livegang (6); Impressum über das Skript (7); Google Analytics 4 als eigenes Release 0.28, direkt ohne Tag Manager, erst nach Zustimmung (8b, 9, 11); Mess-ID geliefert; Aufbewahrung gewünscht 12 Monate (GA4 bietet 2 oder 14 Monate – offen).
- **Claude** · **Öffentliche Website** als eigener Container `soccer-website` (`docker-compose.yml`: gleiches Programm wie die Vorschau mit leerem Präfix, Traefik-Router `Host(soccer-intelligence.com)` mit Priorität 40, eigene Middlewares für Anfragebremse, Komprimierung und HSTS – die Website hängt nicht an den Labels von Dashboard oder Vorschau –, ohne Passwort und ohne `noindex`); ohne Präfix keine Zeitreise (`vorschau.py`). `index_ab = "2026-11-26T00:00"`; Archivseiten der laufenden Saison im Index und in der Sitemap (`seo.archiv_indexierbar`, `spieltag.py`, `sitemap.py`).
- **Claude** · Betrieb: `einspielen.sh` baut und prüft die Website mit (`/` = 301, `/de/` = 200), `zurueck.sh` stoppt beim Rückweg vor 0.27 die Website (Platzhalterseite antwortet wieder), `impressum_einrichten.sh` erneuert auch den Website-Container, Überwachung prüft `/de/` und die Sitemap (vor dem Livegang-Befehl wie bisher), Statusmail mit Zeile „Website und Sitemap erreichbar: … Seiten“. Doku `01` Abschnitt 6.7 (Livegang und Rückweg), `08` Abschnitte 1, 3, 4.2.
- **Claude** · Fehler vor dem Einspielen gefunden: `zurueck.sh` erwartete für `/` den Code 302, die Website antwortet mit 301 – der Rückweg wäre fälschlich gestoppt. Behoben, Test `test_skripte_erwarten_die_weiterleitung_der_website`. Dazu Tests W19 (Index-Regel Archiv), W33 (Website ohne Zeitreise), B6 (Übergang der Überwachung), B9 (Statusmail), `test_website_container_livegang` (Container, Router, Priorität).
- **Carsten** · Texte „bestätigt“ präzisiert (Vergleich mit dem Ligadurchschnitt): Einleitung der Methodik im eigenen Wortlaut (DE und EN), übrige Stellen nach Vorschlag Claude freigegeben.
- **Carsten** · Englische Fassungen (Übersetzungsprüfung): Einleitung, Schritte 2 und 3, Satz zur Trefferquote übernommen; die bestehenden Begriffe der englischen Seite „success rate“ und „uplift“ bleiben (statt „hit rate“, „added value“), ebenso „Over 2.5 goals“.
- **Claude** · Methodik Ebene 1 (Einleitung, Schritte 2 und 3) und Ebene 2 (Trefferquote), Startseite („Deutliche Abweichungen werden markiert …“), Glossar: neuer Begriff „Bestätigt / Nicht bestätigt“, „Trefferquote“ angeglichen – Deutsch und Englisch.

## 25.11.2026 – Version 0.26 eingespielt

- **Carsten** · Version 0.26 eingespielt (`94d32f7`, Pull Request #29; Tests grün, drei Testmails).
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0).

## 25.11.2026 – Version 0.26: Frühere Spieltage und Feinschliff

- **Carsten** · Gesamtpaket Design Version 550 (Beschlüsse 53–58). Entscheide: am 1. Spieltag kein Link zu früheren Spieltagen; Archiv-Kacheln schon jetzt neu; nur Pfeile zum Blättern; Box-Regel „… über der Marke 2,5“; Vorschau bleibt als Testumgebung, Website live in eigenem Container; `index_ab` = Tag des Livegang-Releases; www nach dem Livegang prüfen. Impressumsdaten genannt (kommen nur in `.env`, nie in Git).
- **Claude** · Link „Frühere Spieltage ansehen“ (`spieltag.py`, `spieltag.html`), Archiv mit Bilanz-Kacheln, Hinweisfeld der Auswertung nur bei Ausnahmen, zwei Tabellen, Texte („für“, „Kein Ligadurchschnitt – feste Marke 2,5.“, „der Marke 2,5“), Chips rechtsbündig, Teamnamen mit Trennung und ausgewogenem Umbruch; `tools/impressum_einrichten.sh`. Tests A8 und angepasste W-Tests.

## 25.11.2026 – Version 0.25 eingespielt

- **Carsten** · Version 0.25 eingespielt (`9b84183`, Pull Requests #27 und #28; Tests grün, drei Testmails). Erster Anlauf in Schritt 4 gestoppt (Befund A7), die Website lief bis dahin mit 0.24.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0).

## 25.11.2026 – Version 0.25: Auswertung nach dem Spiel

- **Carsten / Claude** · Erstes Einspielen gestoppt in Schritt 4 (Test mit echten Daten `test_w13_real_files_all_leagues`): Kachel eines gespielten Spiels **ohne Endstand** brach ab (`bilanz` fehlte). Behoben (`kachel.html`, `spieltag.py`: Bilanz immer gesetzt, „Endstand folgt“), Test A7 ergänzt. Der laufende Stand (0.24) war nicht betroffen.
- **Carsten** · Designpaket „Auswertung“ (Release_00/01b/07/08/09, Entwürfe Version 544). Entscheide: neue gespielte Kachel nach Entwurf; Spaltenköpfe bis 360 px kleiner; Kopfzeile zählt alle Spiele mit Auffälligkeit; fehlen Werte, Bilanz „Bewertung folgt“; Releaseplan: 0.25 Auswertung, 0.26 Livegang, 0.27 Cookie-Hinweis und Analytics, Archivseiten im Release danach.
- **Claude** · **Auswertung nach dem Spiel** (`core/auswertung.py`, `website/spiel.py`, `vorlagen/spiel.html`): gleiche Adresse, mit Endstand Tabelle Erwartet/Tatsächlich, Bestätigung nach Regelwerk 11.1 (Test A2: identisch mit der Sensitivitätsanalyse), Halbzeit, Box „Statistisch auffällig ab“, Hinweise, Description. **Statistik-Korrektur:** Import hält erste Ist-Werte fest (`core/schnappschuss.record_stats`, `*.ist.json`). **Spieltag:** neue gespielte Kachel mit Toren und Bilanz, gespielte Spiele am Ende, Zählung aller Spiele mit Auffälligkeit, Legende „Gespielte Spiele“. **Spielseite vor dem Spiel** nach Release_08 Abschnitt 9 (Fall C ohne ⓘ, Liga im Satz, graue Regelzeile, „Erwarteter Anteil“, „Beide Teams treffen“ ohne Nachkommastellen). Startseiten-Satz, Methodik „Nicht eingestuft“, Signalqualität-Satz in Legende und Glossar. Tests A1–A6 (`test_auswertung_025.py`), bestehende Tests angepasst. axe ohne Befund (DE/EN, 390 und 1280 px).

## 25.11.2026 – Version 0.24 eingespielt

- **Carsten** · Entscheide zur Auswertung nach dem Spiel (Fragen des Design-Chats): „bestätigt/eingetroffen“ nach Regelwerk 11.1 (Vergleich mit dem Ligadurchschnitt, nicht mit dem Grenzwert; Design wird daraufhin geprüft); Hinweis „nachträglich korrigiert“ auch bei geänderten Statistiken, immer die korrekten Werte; Liga im Satz „in der La Liga“ (EN „in La Liga“).
- **Carsten** · Version 0.24 eingespielt (`acf1c60`, Pull Request #26; Tests grün, drei Testmails).
- **Carsten** · Prüfung 0.24: Testmails, Fusszeile, Hinweistexte, Spielseite, Handy (Icon, grüne Leiste, 44 px) in Ordnung. Komprimierung/HSTS am Arbeitsrechner nicht prüfbar, Tempo im Zug „halbwegs“ – beides beim nächsten Release erneut abfragen.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0).

## 24.11.2026 – Version 0.24: Qualität und Sicherheit

- **Carsten** · Designanpassungen 24.11.2026 (Design-Datei Version 508): zwei Hinweistexte DE/EN.
- **Carsten** · Entscheide zum Frontend-Review (ChatGPT): Spielseiten erst ab 6 von 8 bewerteten Kennzahlen indexierbar; Web-App-Manifest mit selbst abgeleiteten Icons; „Zahlen im Detail“ 44 px hoch; `SportsEvent` entfernen.
- **Carsten** · Entscheide zum Backend-Review: ZIP-Weg entfernen (ja); Container ohne root nach dem Livegang (notiert, `01`, Abschnitt 8); Speicher gemessen (Ruhezustand: Dashboard 168 MiB, Import 108 MiB, Vorschau 111 MiB).
- **Claude** · `tools/einspielen.sh` nur noch Weg `github` (ohne Angabe ebenfalls github); ZIP-Weg, Paketsuche und Commit auf dem Server entfernt; Doku `01`, 6.1 (Notfall ohne Skript über `git merge --ff-only`). Tests: ZIP-Tests ersetzt durch „nur noch github“ und „neuer Stand darf das Skript ersetzen“. Speichergrenzen `mem_limit` (Dashboard 1 GB, Import 1,5 GB, Vorschau 1 GB).
- **Carsten** · Juristische Prüfung von Impressum und Datenschutz erledigt; Nutzung der API-Daten in dieser Form zulässig (keine Rohdaten). Backend-Review von ChatGPT übergeben.
- **Claude** · Backend- und Frontend-Review am Code geprüft, Bewertung in `docs/tests/pruefprotokoll_0.24_reviews.md`. Umgesetzt: **Seitenspeicher** (`website/vorschau.py`, Startseite 0,37 s → 0,001 s, 10 gleichzeitige 7,6 s → 0,01 s); HTTP-Dienst mit Zeitlimit 20 s, strenger Prüfung von `Content-Length` (negativ führte zu Lesen bis Verbindungsende) und `Permissions-Policy`; Dashboard-Anmeldung nimmt die Besucher-Adresse aus dem letzten, nicht fälschbaren `X-Forwarded-For`-Eintrag; Kontakt-Bremse prüft und belegt in einem Schritt; Website behält während des Datentauschs den bisherigen Stand; ZIP-Weg prüft Einträge vor dem Entpacken (`.env` konnte überschrieben werden); `no-new-privileges`, Komprimierung und HSTS (`docker-compose.yml`); `requests` 2.32.5; ⓘ-Chip mit 44 px Trefferfläche. Rechenkern unverändert. Tests R1–R5 (`test_review_024.py`).
- **Carsten** · Livegang in Sicht (höchstens noch 3 Releases). Impressum mit eigenen Kontaktdaten; API-Football gestattet die Nutzung der Daten in dieser Form. Prüfung von Komprimierung und HSTS nach dem Livegang (`01`, Abschnitt 8).
- **Claude** · Frontend-Review geprüft und bewertet (Messung: Startseite 0,37 s je Aufruf, bei 10 gleichzeitigen 7,6 s; Touch-Ziele bis auf „Zahlen im Detail“ und ⓘ bereits ≥ 44 px). Umgesetzt: `index_min_kennzahlen = 6` (`website.toml`, `seo.py`), `SportsEvent` entfernt, `/manifest.webmanifest` mit Icons 192/512/maskable (`display: browser`), `theme-color`, Aufklapper 44 px. Tests W19 angepasst, W32 neu.
- **Claude** · Startseite, „Wie lese ich das?“ – Signalqualität: „… in früheren Spielen als Prognose bestätigt haben. Die Einstufung erfolgt in drei Stufen: stark, mittel oder gering.“ (EN entsprechend). Spielseite, Erklärung zum Chip „Nicht eingestuft“: „Ein Blick auf vergangene Spiele zeigt: Solche Abweichungen haben wenig Aussagekraft für zukünftige Spielverläufe. Deshalb stufen wir sie nicht als relevantes Signal ein.“ (EN entsprechend). Die Legende der Spieltag-Seite und das Glossar bleiben vorerst unverändert (im Entwurf offen). Tests W31 und w15 ergänzt.

## 24.11.2026 – Version 0.23 eingespielt

- **Carsten** · Version 0.23 eingespielt (`efcc976`, Pull Request #25; Tests grün). `tools/mail_einrichten.sh` ausgeführt: Zugangsdaten in `.env`, zwei Container neu gestartet, Prüfskript im Zeitplan des Servers (cron), drei Testmails angekommen.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0).
- **Carsten** · Releaseplan: kleine Layout-Anpassungen und Qualitätsrunde Front- und Backend zusammen als 0.24; Cookie-Hinweis und Google Analytics werden 0.25. Frontend-Review mit ChatGPT (Mobile first, app-nahes Erlebnis).

## 24.11.2026 – Version 0.23: E-Mail, Alarme, Überwachung und Designrunde

- **Carsten** · Prüfung 0.22 (Punkte 1–6 in Ordnung); Wunsch: In „Läufe heute“ die Partie nennen. Postfächer `info@` und `alert@` eingerichtet (Weiterleitung an die private Adresse). Entscheide F1–F7 zu `docs/09` (cron-Eintrag ja, vier Container, höchstens 3 Mails je Alarm, Statusmail Montag 06:00, Laufzeiten VPS 22.06.2027, Domain 23.10.2027, Postfach 20.11.2028, alle automatisch). Wunsch: nach jedem Release Testmails über alle Wege.
- **Claude** · Spezifikation `docs/09_Betrieb_EMail.md` v0.4 (neu, in CLAUDE.md als Quelle eingetragen).
- **Claude** · **Mailversand** (`betrieb/mail.py`): SMTP SSL über Hostinger mit **einem** Postfach (`info@`; `alert@` ist ein Alias – Rückfrage Carsten 20.11.2026): Anmeldung und Absender immer `info@` (Name „Soccer Intelligence Alarm“ bzw. „… Kontakt“), Alarme an `alert@`, Kontakt an `info@`; Zugangsdaten nur aus `.env` (`SI_SMTP_USER`, `SI_SMTP_PASSWORT`), Passwort nie in Meldungen.
- **Claude** · **Alarme** (`betrieb/alarme.py`, `betrieb/pruefungen.py`): Import fehlgeschlagen, API-Kontingent, Schnappschuss, Datei-Prüfung, Fassung wartet, Entscheid offen, Statistik fehlt dauerhaft, Laufzeiten, Kontaktformular gescheitert; je Alarmart höchstens eine Mail pro Stunde, Stufe steigt sofort, Erinnerung nach 24 h, „Behoben“, höchstens 3 Mails je Alarm. Jede Minute im Dienst `soccer-import`, dazu Lebenszeichen.
- **Claude** · **Statusmail** Montag 06:00 (`betrieb/status.py`): Läufe, Alarme, Server, Backups (Erinnerung Monatssicherung), Laufzeiten, Hinweise.
- **Claude** · **Server-Prüfskript** `tools/ueberwachen.py` (cron, jede Minute, nur lesen): Festplatte, Arbeitsspeicher, CPU, unsere vier Container, Website erreichbar, Lebenszeichen des Imports; versendet selbst.
- **Claude** · **Laufzeiten** `app/config/laufzeiten.toml` und Block im Reiter Datenimport/API; dazu Blöcke **Alarme** und **Server**.
- **Claude** · **Kontaktformular aktiv** (`website/kontakt.py`): Prüfung mit Fehlern je Feld (DE/EN), wechselnde Rechenaufgabe mit Prüfsumme, höchstens 3 Nachrichten pro Stunde, verstecktes Feld, Versand über `info@`, keine Speicherung, Danke-Seite.
- **Claude** · **Testmails nach jedem Release** über alle drei Wege (`tools/einspielen.sh`, Schritt 5). Einrichten auf dem Server: `tools/mail_einrichten.sh` (`01`, 6.6). Schutzregel 1: cron-Zeile als einzige Ausnahme.
- **Claude** · „Läufe heute“ nennt je geplantem Lauf die Partien (`laufplan.plan_mit_partien`, Test L7).
- **Carsten** · 0.22 im Betrieb geprüft: Läufe nach dem Spiel, Kontrolllauf 04:00, Backups – alles in Ordnung (24.11.2026). Wünsche Dashboard: Warnung „Spieltag unvollständig“ erst nach dem Spieltag; Protokoll höchstens 20 Zeilen sichtbar; Schnappschüsse kurz erklären.
- **Claude** · **Datenqualität:** „Spieltag unvollständig“ in der laufenden Saison nur noch Hinweis; neue Prüfung **„Ergebnis fehlt“** im Spielplan (`core/fixtures._missing_results`): Warnung erst, wenn der Spieltag laut Spielplan vorbei ist und am Folgetag nach dem Kontrolllauf (04:00) ein Ergebnis fehlt; Nachholspiele nach dem eigenen Termin; verschobene, abgesagte, abgebrochene und ausgesetzte Spiele nur Hinweis „Spiel ausstehend“ (Entscheid Carsten 24.11.2026). **Reiter Datenimport/API:** Protokoll scrollt nach rund 20 Zeilen (Kopfzeile bleibt stehen); Erklärung der Schnappschüsse in zwei Sätzen. Tests angepasst (Beispiel-Spielpläne mit festem Zeitpunkt) und ergänzt.
- **Carsten** · Rechenlogik bestätigt (Mittelwert beider Teams, bei Gelben Karten Summe; Schwelle immer relativ zum Ligadurchschnitt) und Entscheid Grenzwert bei allen acht Kennzahlen im Detail (24.11.2026). Designanpassungen 24.11. geliefert (Spiel_P1 „2k final“ und übrige Seiten); Rückfragen beantwortet: Startseite „Endstand“ mit Marke, vor dem Ergebnis „Gespielt“; Methodik-Schaltfläche wie bisher; drei Glossartexte und Texte des Kontaktformulars freigegeben.
- **Claude** · **Spielseite nach 2k final** (`website/spiel.py`, `vorlagen/spiel.html`): Karten A–D, Gruppen „Auffälligkeiten“ / „Ohne Auffälligkeit“, Detail in vier Blöcken mit Grenzwert (exakt mit Brüchen, kaufmännisch gerundet), Schwellensatz, Kurzaussagen je Kennzahl, Hinweis nennt neue Mannschaft. **Übrige Seiten:** Endstand-Marke im Ranking, Legende je Reiter auf der Spieltag-Seite, Kopf auf dem Handy mit Sprachwahl rechts, Ligawahl ab 900 px einzeilig, Methodik-Texte und Spalte „Schwelle (vom Ligadurchschnitt)“, Glossartexte (Gespielt, Werte ab, Datenstand), Kontaktformular gegen doppeltes Absenden. Tests W30, w14/w15 angepasst.
- **Claude** · Tests B1–B8 (`test_betrieb_023.py`); W25 erlaubt die öffentliche Projektadresse. Doku: `01` (0, 5, 6.6), `08`, `09`, RELEASE.md.

## 20.11.2026 – Version 0.22 eingespielt

- **Carsten** · Version 0.22 eingespielt (`1701bc6`, Pull Request #24; Tests grün). Die Verbindung zum Server brach während Schritt 4 ab, der Lauf ging in `tmux` weiter. E-Mail-Postfächer `info@` und `alert@` eingerichtet (Weiterleitung an die private Adresse); Laufzeiten: Postfach bis 20.11.2028, Domain bis 23.10.2027 (für 0.23).
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle).

## 20.11.2026 – Version 0.22: Daten nach jedem Spiel

- **Carsten** · Beschlüsse B1–B5 und F1–F3 (`06`, 10.2): Lauf nach jedem Spiel (Anpfiff + 2¼ h) mit Ergebnis und allen Statistiken, keine Freigabe mehr, Kontrolllauf 04:00, Wiederholung nach 1 Stunde (höchstens zwei), Backups gestaffelt; kritische Spiele einzeln zurückhalten. Freigaben aus 0.21: Glossar, Archivtexte, Namen der 12 Aufsteiger; „Auffällige Spiele je Spieltag“ weglassen. Wünsche: „Athletic Bilbao“, Startseite ohne Datenstand-Zeile. Zuschnitt: 0.23 E-Mail und Überwachung, 0.24 Cookie-Hinweis und Google Analytics.
- **Claude** · **Laufplan** (`importer/laufplan.py`): Läufe aus dem Spielplan (Anpfiff + 2¼ h, zusammengelegt unter 30 Minuten, keiner in der Stunde 04:00, verpasste bis 6 h nachgeholt), Wiederholung, Backup-Staffel (14 Tage, 8 Wochen, 12 Monate, je Saison dauerhaft; bisher die letzten 30).
- **Claude** · **Dienst**: Anlass je Lauf (Kontrolllauf, nach dem Spiel, Wiederholung); Läufe nach dem Spiel holen nur neue Spiele und fehlende Werte (kein Neuprüfen der letzten 2 Spieltage, keine ganze Saison); Ereignisprotokoll `import/ereignisse.jsonl`. **Automatik aktiv** (`automatisch_ab = 2026-11-20`); kritische Punkte sperren die Fassung nicht mehr, Fehler und neue Warnungen schon.
- **Claude** · **Reiter Datenimport/API**: „Läufe heute“, Anlass im Protokoll, nächster Lauf mit Anlass, Entscheide auch nach automatischer Übernahme; Kasten mit „Übernehmen“ nur noch bei Fehlern oder Warnungen.
- **Claude** · **Website**: Anzeigenamen der 12 Aufsteiger und „Athletic Bilbao“ (`teamnamen_anzeige.csv`); Startseite ohne „Aktueller Datenstand“; Glossar freigegeben.
- **Carsten / Claude** · **Nachprüfung vor dem Zusammenführen** (auf Wunsch von Carsten), drei Befunde behoben: (1) „Statistik fehlt“ und „Spieltag unvollständig“ sperrten die automatische Übernahme, also fast jeden Lauf nach dem Spiel – sperren jetzt nicht mehr (Regel 5); (2) ein noch laufendes oder verspätetes Spiel löste keine Wiederholung aus – jetzt schon (Bericht „nicht_beendet“); (3) späte Korrekturen verschwanden nach einem Lauf nach dem Spiel aus „Ihre Entscheidung“ – kommen jetzt aus dem letzten Kontrolllauf. Test `test_score_against_goal_events…` an F1 angepasst (Rest wird übernommen). Der erste GitHub-Testlauf scheiterte daran, dass dieser Test bei der automatischen Übernahme in den echten Ordner `/backup` schreiben wollte; Tests schreiben Backups jetzt immer in einen temporären Ordner (`conftest.py`).
- **Claude** · Tests L1–L6 (`test_import_022.py`), W29, Datenimport-Reiter; Import-Tests laufen standardmässig „von Hand“ (`conftest.py`). Doku: `01` (0, 5, 6.5), `05` v5.11, `06` v0.9 (10.2 freigegeben), `08`, RELEASE.md.

## 20.11.2026 – Version 0.21.2 eingespielt

- **Carsten** · Version 0.21.2 eingespielt (`9efe682`, Pull Request #23; Server und GitHub gleich). Der Pull Request wurde zusammengeführt, bevor der Testlauf fertig war; die Tests liefen beim Einspielen auf dem Server.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle).

## 20.11.2026 – Version 0.21.2: Entwürfe vom 20.11., zweite Lieferung

- **Carsten** · Überarbeitete Briefings (README, Glossar EN, SEO, Template, Kontrast-Check, Entscheidungsprotokoll Beschluss 13) und Entwürfe Main_P1, Spieltag_P1, Spiel_P1, Methodik_10 vom 20.11.2026; Auftrag zur Umsetzung.
- **Carsten** · Entscheide zu den offenen README-Punkten (wie umgesetzt): Level-3-Chip DE „Ebene 3 · Für Statistik-Fans“; englischer Spieltitel mit „vs“; Glossar-Link im Footer nach Methodik.
- **Claude** · **Spielseite:** grüne Schaltfläche „Alle Spiele des Spieltags“, darunter der Textlink „Wie entstehen diese Werte?“ (gegenüber 0.21.1 wieder getauscht); Zeitzonen-Hinweis entfällt auf der Spielseite.
- **Claude** · **Spieltag:** Kopfbereich ohne „Aktueller Datenstand“ (steht in der Fusszeile) und niedriger; Text `spieltag.datenstand` entfernt.
- **Claude** · **Startseite:** SEO-Box als eigener Block nach „Von einem Fußballfan gebaut“; in der Ranking-Karte bleibt der Signalqualität-Chip neben der Kennzahl, ein langer Name bricht um.
- **Claude** · **Methodik:** „Weiter mit Zahlen: Ein Spiel durchgerechnet“ (EN „Continue with numbers: a worked example“) auf dem Computer einzeilig, bis 520 px höchstens 300 px breit mit festem Umbruch nach dem Doppelpunkt.
- **Claude** · Tests W8 und W27 angepasst, W28 neu; axe-core ohne Befund; 320–412 px ohne Querscrollen (DE/EN). Doku: `01` (0), `08` (5.1, 7.1, 7.3, 8, 11), RELEASE.md.

## 20.11.2026 – Version 0.21.1 eingespielt

- **Carsten** · Version 0.21.1 eingespielt (`273b969`, Pull Request #22; Tests grün, Browser-Prüfung mit „j“ bestätigt).
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle).

## 20.11.2026 – Version 0.21.1: Entwürfe vom 20.11. und Vorschau 5 Tage

- **Carsten** · Prüfung der Website, überarbeitete Entwürfe und Briefings vom 20.11.2026; Entscheidungen: Vorschau 5 statt 7 Tage (mehr Ruhe am Spieltag), zusätzliche API-Abfragen an die Spielzeit gekoppelt (Anpfiff + 2¼ h, Umsetzung mit 0.22), später Prognose gegen Ergebnis auf der Spielseite.
- **Claude** · **Vorschau 5 Tage** (`core/anzeige.WINDOW_DAYS` 6 → 5): weitere Spieltage und Sonderspiele erst ab heute + 5, für Dashboard und Website (Tabs, Index-Fenster). Tests A5–A7, A27 und W5 angepasst.
- **Claude** · **Entwürfe vom 20.11.:** kräftigere Grüntöne der Signalqualität (Chip, Balken, Kachel, Karte); Spielseite ohne „Weitere Spiele“, Textlink und Schaltfläche getauscht; Spieltag ohne SEO-Satz „Wir bieten …“; Methodik-Einstieg als drei Karten mit Ein- und Ausblenden der Ebenen und Weiter-Schaltflächen; mobil einzeilige Navigation (Sprachknopf „DE“/„EN“ bis 440 px), Footer-Abstand, Ligen-Tabelle ohne Scrollbalken (Fehler gefunden: Abstände der Kopfzeile überstimmten die Handy-Regel); SEO-Box der Startseite schmaler; Prüfhaken im Kreis.
- **Claude** · Entwurf **Abfrageplan** (`06`, 10.2): Läufe bei Anpfiff + 2¼ h aus dem Spielplan; offen: automatische Übernahme der Abendläufe, Sicherheitslauf, E-Mail-Alarme.
- **Claude** · Tests W27; axe-core ohne Befund; Breiten 320–412 px ohne Querscrollen (DE/EN). Doku: `01` (0), `05` v5.10, `06` v0.8, `07` v2.3, `08` (5, 7.3, 10), RELEASE.md.

## 20.11.2026 – Version 0.21 eingespielt

- **Carsten** · Version 0.21 eingespielt (`006a150`, Pull Request #21; Tests grün). Ein erster Lauf um 06:04 brach ab, der zweite holte die Schritte 4–6 nach. Die Schlussfrage wurde wegen gepufferter Pfeiltasten als „nicht bestätigt“ gelesen; der neue Stand läuft (Server und GitHub auf `006a150`). Browser-Prüfung nach `RELEASE.md` und Live-Test (Freitagsspiel) folgen.
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle).

## 20.11.2026 – Version 0.21 „Neue Website“

- **Carsten** · Auftrag: Release 0.21 nach dem freigegebenen Releaseplan (Templates nach den Entwürfen P1, Deutsch und Englisch, Adressen, SEO, Inhaltsseiten; Cookie-Wahl, Formular-Versand und GA4 erst 0.22). Archiv- und Glossartexte schlägt Claude vor.
- **Claude** · **Vorlagen nach den Entwürfen P1** (Main_P1, Spieltag_P1, Spiel_P1, Methodik_10, Kontakt, Impressum, Datenschutz, Fehler_404): Ranking als Karten mit Signalqualität (drei Balken), Kacheln je Stufe, Legende, Sprachmenü, Sprunglink, Zeitzonen-Hinweis, „Weitere Spiele dieses Spieltags“, kompakter Endstand „Gespielt · 2:1“ auf Kacheln und im Ranking; neues CSS ohne Inline-Stile, Fokus und Kontraste nach WCAG AA.
- **Claude** · **Deutsch und Englisch:** `texte/en.json` (gleiche Schlüssel und Platzhalter, Test), Formate je Sprache, Anzeigenamen der Vereine je Sprache (`app/config/teamnamen_anzeige.csv`, 78 Vereine; Slug bleibt der API-Name).
- **Claude** · **Adressen** `/de/` und `/en/` (`website/adressen.py`): 301 für `/`, alte Vorschau-Adressen, falschen Slug, Grossbuchstaben und fehlenden Schrägstrich; 302 für `/de/spieltag/`; 404 in der Sprache des Verzeichnisses; **Archivseite je Spieltag**; Spielseiten älterer Saisons 404.
- **Claude** · **Suchmaschinen** (`website/seo.py`, `website/sitemap.py`, `app/config/website.toml`): Index-Regeln für Seite und Sitemap aus einer Funktion (vor dem Livegang `index_ab` leer), robots.txt, Sitemap-Index je Liga und Saison mit hreflang, Title und Description je Zustand (höchstens 155 Zeichen), canonical, hreflang, Open Graph, JSON-LD; Icons und Vorschaubild.
- **Claude** · **Inhaltsseiten:** Methodik mit drei Ebenen, Tabellen und Zahlen aus `schwellen.toml` und **Excel-Download** (`website/methodik.py`); Glossar (Vorschlag); Kontakt (Formular, Versand ab 0.22); Impressum und Datenschutz mit Betreiberangaben nur aus `.env`; Seite „nicht gefunden“.
- **Claude** · **Betrieb:** HTML 5 Minuten im Browser zwischenspeichern (Vorschau und Fehler nie), Dateien 30 Tage; bei Dateifehlern 503 mit `Retry-After`; Tabs und Aufklapper ohne JavaScript; Reiter Datenimport/API meldet Vereine ohne Anzeigenamen (zurzeit 12 Aufsteiger).
- **Claude** · Fehler gefunden und behoben: Description der Spielseite bei „Zu wenig Daten“, „Werte ab“ und Status wurde bei langen Vereinsnamen nicht auf 155 Zeichen gekürzt (Test W20). Methodik auf 360 px 5 px zu breit (versteckte Beschriftungen der Tabellen), behoben.
- **Claude** · Tests: `tests/test_website_021.py` (W17–W26), `tests/test_website.py` an die neuen Adressen angepasst; axe-core 4.10 auf allen Seitenarten DE/EN (Desktop und Handy) ohne Befund.
- **Claude** · Doku: `01` (0, 3, 4, 7, 8), `05` v5.9 (6.5), `08` (3, 4, 4.1, neu 4.2, neu 7.3, 8, 9, 11), RELEASE.md.

## 20.11.2026 – Version 0.20 eingespielt

- **Carsten** · Version 0.20 eingespielt (`10fa028`, Pull Request #20; Tests grün, Browser-Prüfung nach `RELEASE.md` mit „j“ bestätigt).
- **Claude** · Stand nachgetragen (`01`, Abschnitt 0 und Versionstabelle).

## 19.11.2026 – Version 0.19.1 eingespielt, Version 0.20 „Fundament“

- **Carsten** · Version 0.19.1 eingespielt (`537b4a4`). Fragerunde mit dem Design-Chat (Entscheidungsprotokoll 19.11.2026), Releaseplan 0.20/0.21/0.22/1.0 freigegeben; Auftrag: Frontend-Qualität bewerten und mit 0.20 beginnen.
- **Claude** · **Signalqualität stark / mittel / gering** statt Prognosewert hoch / mittel / gering in Code, Schwellendatei (Feld `signalqualitaet`; eine alte Datei mit `prognosewert` gibt eine klare Meldung), Dashboard, Website, Tests und Doku. Vollvergleich mit der Referenz-Datenbank (11'978 Spiele, 95'824 Kennzahlen): alle Werte, Formkurven, Richtungen und Texte gleich, einzige Änderung „hoch“ → „stark“ (5'504 Fälle).
- **Claude** · **Schnappschuss je Spiel** (`core/schnappschuss.py`, `importer/schnappschuss.py`): stündlich im Container `soccer-import` und sofort nach jeder Übernahme; eine unveränderliche Datei je Spiel unter `/import/schnappschuesse/` mit Formatnummer, App-Version und Prüfsummen; wartet auf die Vorspiel-Ergebnisse; fehlende werden nachträglich angelegt (erster Lauf: alle gespielten Spiele beider Saisons, Probe 1'856 Spiele in 15 s); erstes Ergebnis festgehalten für „Ergebnis nachträglich korrigiert“; Speichern und Lesen exakt (266 Stichproben gleich). Überwachung im Reiter Datenimport/API.
- **Claude** · **Statusmodell:** gespielt ab Anpfiff + 2 Stunden (ohne Anstosszeit ab Mitternacht), bis dahin normal, kein „Ergebnis folgt“; Top Anomalien (Dashboard und Startseite) ohne Nachrücken, gespielte ausgegraut mit Werten des Schnappschusses; „Werte ab …“ auch auf Spieltag-Seite und Matchdetail der Website (gefundene Lücke); „Zu wenig Daten“ statt „Nicht gewertet“; Hero „Keine der {n} Kennzahlen …“ mit n = 1-Fall; Absicherung gegen nachträgliches „gewertet“ (Hinweis „Gewertet, aber gespielt“); Sonderspiele mit Spieltagsnummer, Zählform „9 Spiele + 1 Nachholspiel · 4 auffällige Spiele“.
- **Claude** · **48-Stunden-Grenze** ab Beginn des letzten erfolgreichen Laufs (`core/importstand.py`, eine Funktion für Dashboard und Website, Bereinigung B7).
- **Claude** · Website-Text korrigiert: Chip „Signalqualität stark“ (stand nach der Umbenennung noch „hoch“).
- **Claude** · Tests: A28–A33 (`test_anzeige.py`), SN1–SN10 (`test_schnappschuss.py`), Website (Schnappschuss, nachträglich, korrigiert, „Werte ab“ auf der Seite, Ranking ohne Nachrücken, Zählform), Reiter Datenimport/API; bestehende Tests an die Beschlüsse angepasst (A23, W2, W8, W14, W15). Probe mit echten Daten: Startseite, vier Spieltag-Seiten und alle Spielseiten zu vier Zeitpunkten fehlerfrei; Dashboard im Browser (Top Anomalien, Bundesliga, Datenimport/API).
- **Claude** · Doku: `01` (0, 2, Aufbau, 8.1 B7), `03` v2.8, `04` (Prüfregel), `05` v5.8, `06` v0.7, `07` v2.2 (4.6, 4.7, 4.8, neu 4.9, Testfälle), `08` (5.2–5.4, 7, Tests, Versionen), Prüfprotokoll `docs/tests/pruefprotokoll_0_20.md` (neu), RELEASE.md.

## 18.11.2026 – Version 0.19 eingespielt, Version 0.19.1: Anpassungen nach der Abnahme

- **Carsten** · Version 0.19 eingespielt (`cd45076`, Tests grün, Browser-Prüfung „j“). Rückmeldungen: neuer Wortlaut für den Text unter den Top Anomalien (mit Zwischentiteln), Reiter Sensitivitätsanalyse und Datenqualität tauschen, verbesserter Vorschlag für die Erklärtexte der Sensitivitätsanalyse, fehlende Prozentangabe bei den Schwellen (Screenshots), Frage nach der Testabdeckung der Spalte Prognosewert. Entscheidungen: Claudes zwei Präzisierungen am Top-Text und fünf Korrekturen an den Erklärtexten übernehmen; Schwellen je Liga unter dem Feld anzeigen; Zeilen ohne Schwelle bleiben leer (keine Vorbelegung mit 0 %); Gegenrechnung ergänzen; KPI 03 bei genau 0,00 % mit eigenem Satz; Aufsteiger-Anzeige bestätigt (Regelwerk Punkt 10); „Schüsse < aufs Tor + daneben“ nur noch Hinweis; Cache-Problem und Bereinigungen B1, B3–B6 in diesem Release.
- **Claude** · Top Anomalien: Text mit drei Zwischentiteln (Berücksichtigte Spiele, Auswahl der Auffälligkeiten, Verteilung der Spiele). Navigation: Sensitivitätsanalyse vor Datenqualität.
- **Claude** · Sensitivitätsanalyse: Erklärfeld und aufklappbare Felder nach Carstens Vorschlag. Korrigiert: Die Rechnung im Beispiel geht jetzt auf (63,44 − 51,57 = +11,87 statt 63 − 52 = +12), „mit 95 % Sicherheit“ bleibt, „rund 5 Treffer mehr pro 100 Spiele“, einheitlich „rechter (oberer) Wert“, „–“ heisst nirgends auffällig. Bei „Alle Ligen“ stehen die gültigen Schwellen je Liga klein unter dem Feld (z. B. „PL 10 · SA 15“).
- **Claude** · Fehler im Browser gefunden und behoben: Nach dem Wechsel von „Alle Ligen“ auf eine Liga blieb das Feld leer („je Liga“) statt die Schwelle der Liga zu zeigen (der Seitentest bemerkte das nicht). Test ergänzt.
- **Claude** · KPI 03 bei genau 0,00 %: Satz „In den bisherigen Spielen beider Teams fielen im Schnitt genau 2,5 Tore – so viele wie die Marke.“ (Regelwerk Punkt 2 erledigt; betrifft 437 von 11'978 Spielen der Referenz-Datenbank). Prüfung „Schüsse < aufs Tor + daneben“ als Hinweis (Spiel-ID 11344 und 22 weitere; `02`, 5.1 erledigt).
- **Claude** · Website: CSS und JS mit Versionsnummer `?v=` (Prüfsumme), damit nach einem Release kein Strg+F5 mehr nötig ist.
- **Claude** · Bereinigungen: **B1** Index je Liga für Team- und Referenzspiele (Fälle der Sensitivitätsanalyse 52,8 s → 5,2 s, Vorladen entsprechend kürzer; Vollvergleich identisch), **B3** gleitendes Fenster im Spielplan-Import, **B4** letzte Zeilenschleife ersetzt, **B5** Spielplan einlesen 0,75 s → 0,53 s (identisch), **B6** `st.iframe` statt `components.html` für das Anmelde-Cookie (im Browser geprüft).
- **Claude** · Tests: Gegenrechnung T13 prüft jetzt auch Empfehlung, Stabilität und Prognosewert; Raster-Test der Regeln (alle Stufen); Tabelle = Datei für alle 23 Schwellen (echte Datenbank); Index = bisherige Filter; Top-Text und Reiterfolge; Schwellen je Liga und Liga-Wechsel; Versionsnummer der Website; Schusssumme als Hinweis; gleitendes Fenster. Gesamt 627 Tests.
- **Claude** · Doku: `01` (Abschnitt 0, Entscheidung, 8, 8.1), `02` (5, 5.1), `03` (5, Punkte 2, 10, 11, 12), `05` v5.7, `08`, Prüfprotokoll (Nachtrag 0.19.1), RELEASE.md.
- **Carsten** · Entscheidung: Der Begriff **„Prognosewert“ (hoch / mittel / gering) heisst künftig „Signalqualität“ (stark / mittel / gering)**, im Dashboard und auf der Website; die Designs passt Carsten an. Umsetzung im nächsten Release (`01`, Abschnitt 2).

## 18.11.2026 – Version 0.18 eingespielt, Version 0.19: Auffälligkeit und Prognosewert (statt leicht/stark)

- **Carsten** · Version 0.18 eingespielt (`fbdd5d9`, 17.11.2026; nach dem Leeren des Browser-Zwischenspeichers alle Seiten wie entworfen). Auftrag: Bewertung der Anomalien nach ihrer Verlässlichkeit statt nach der Grösse der Abweichung. Entwurf „Abweichung + Verlässlichkeit“ von ChatGPT gegengeprüft (Punkte 1–6), Prüfrunde mit Lern- und Prüfsaisons beauftragt. Entscheidungen 17./18.11.2026: eine Auffälligkeit je Liga, KPI und Richtung mit **Prognosewert** hoch/mittel/gering (Begriff überall gleich), Kandidaten 10–35 %, Empfehlung mit sechs Stufen bleibt, „Funktioniert“ mit linkem Rand **> +2 Pp.** (O1), stabil in zwei Dritteln der Saisons, Vergleichsgruppe alle Spiele, keine Handanpassung, keine Obergrenze je Spieltag; Top Anomalien hoch → mittel → gering nach grösster Abweichung, **Liga-Mix höchstens zwei je Liga**, weniger anzeigen statt auffüllen mit nicht Auffälligem (O2), „gering“ bleibt (O3); Sensitivitätsanalyse mit zwei Zeilen je KPI, Spalte Prognosewert, Erklärfeld für Einsteiger; Neuberechnung einmal pro Saison mit Freigabe über GitHub; Herleitung vorerst nur im Dashboard, Website später mit eigenem Design (Release B); Designentwurf Dashboard im Design-Chat. Erste Schwellendatei (23 Kombinationen, Saisons 2019/20–2025/26) und Testfälle P1–P25 freigegeben.
- **ChatGPT** · Gegenprüfung des Bewertungsmodells (Konfidenzintervall bei abhängigen Gruppen, knapper unterer Rand, Handanpassung, Prüfsaisons, Datenzeitpunkt, Abhängigkeit der Tor-Kennzahlen).
- **Claude** · Prüfrunde und Auswertungen (`docs/tests/pruefprotokoll_prognosewert.md`): Lernsaisons 2019/20–2024/25 gegen Prüfsaisons 2025/26–2026/27, Varianten der Vergleichsgruppe und Spanne, Grenze des linken Rands, Datenzeitpunkt am Code geprüft (kein Datenleck), Spezifikation, Design-Briefing für den Designentwurf.
- **Claude** · Rechenkern: `core/kpis.py` (`Signal`, `Thresholds` je Richtung, `classify` → keine/hoch/mittel/gering, ohne Schwelle nie auffällig), `core/thresholds.py` (neues Dateiformat `[grundlage]` + `[[schwelle]]` je Liga, KPI und Richtung mit Herleitung, klare Meldungen, altes Format abgelehnt), `app/config/schwellen.toml` neu (23 Schwellen), alte Fassung nach `app/config/archiv/`. `core/top.py` (Reihenfolge nach Prognosewert, Liga-Mix, Hinweis „gering“), `core/frequency.py` (Häufigkeit nach Prognosewert), `core/sensitivity.py` neu (eine Schwelle je Richtung, Empfehlung mit Rand > +2, Stabilität je Saison, Prognosewert mit Grund, Schwellenvorschlag mit TOML), `core/simulation.py` (Texte, Definitionen-Liste entfernt – Geschichte nur im Regelwerk 11.5).
- **Claude** · Dashboard: Sensitivitätsanalyse (zwei Zeilen je KPI, Spalte Prognosewert, Kurzhilfen, Erklärfeld mit Beispiel aus der Datei, Schwellenvorschlag mit Download), Ligaseiten und Top Anomalien (Prognosewert, Herleitungszeile, Hinweise), Datenqualität („Gültige Schwellen und Prognosewerte“, Häufigkeit). Darstellung als Zwischenstand bis zum Designentwurf. Website: Codes hoch/mittel/gering in Daten und Texten (`de.json`), Sortierung und Ranking nach Prognosewert, Gestaltung unverändert (`stil()`).
- **Claude** · Tests: `test_schwellen.py`, `test_thresholds.py`, `test_top.py`, `test_sensitivity.py` neu geschrieben (P1–P25, T1–T15), `gegenrechnung.grade_signal`; die bestätigten Testfälle rechnen weiter mit 20 % (`LEGACY`); `test_website.py`, `test_h2.py`, `test_simulation.py` und die Seitentests `test_ui.py` (Sensitivitätsanalyse, Datenqualität) angepasst. Vollvergleich 0.18 gegen 0.19 über 11'978 Spiele: alle Werte und Texte gleich, Einstufung und Top Anomalien = eigene Nachrechnung. Mit der echten Datenbank des Probelaufs: Schwellenvorschlag = ausgelieferte Datei. Im Browser geprüft (Top Anomalien, Ligaseite, Datenqualität, Sensitivitätsanalyse mit Vorschlag). Gesamt 619 Tests.
- **Claude** · Fehler beim Testen gefunden und behoben: Das Erklärfeld der Sensitivitätsanalyse zeigte „mehr als 1 %“ statt 10 % (Zahlen ohne Nachkommastellen verloren ihre Endnull, ebenso 60 → 6 und 50 → 5 in den Regeln). Tests `test_rule_numbers_in_texts`, `test_explanation_uses_the_shipped_example`.
- **Claude** · Doku: `03` v2.7 (2.2, 2.3, 2.5, 2.6, Punkt 17 erledigt, 11.2, 11.3, 11.5), `05` v5.6, `08` (Codes, Ranking), `01` (Abschnitt 0, Entscheidung, Aufbau), Prüfprotokoll neu, RELEASE.md.

## 17.11.2026 – Version 0.17 eingespielt, Version 0.18: Website nach den Entwürfen (Startseite, Spieltag, Matchdetail)

- **Carsten** · Version 0.17 eingespielt (`49c2056`, Tests 569 bestanden), Passwort der Vorschau gesetzt, Container `soccer-vorschau` gestartet, `/vorschau/` = 401. Spieltagsanzeige an La Liga durchgetestet: funktioniert. Entwürfe nochmals hochgeladen (diesmal vollständig): Startseite 1d (`Main_P1`, ergänzend 1b), Spieltag 3d (`Spieltag_P1`), Matchdetail 2i (`Spiel_P1`, ergänzend 2c); ältere und neuere Entwürfe ergänzen sich. Auftrag: alle drei Seiten genau nach Entwurf, **jede Paarung des Spieltags mit eigener Spieldetailseite**. Fragerunde Q1–Q7, alle Empfehlungen angenommen (Gelbe Karten als Summe, sonst Mittelwert · KPI 03 mit Marke 2,5 · kurze Texte des Entwurfs · einzelne vorläufige Kennzahl unter Normalbereich · Endstand bzw. „Ergebnis folgt“ mit Hinweis · Foto nur auf dem Server · Tage-Zähler). Fragen zum Mehrwert (Trefferquote gegen Grundquote aller Spiele, Prozentpunkte statt Prozent) und Kritik der Methodik-Seite besprochen; Umsetzung mit der Methodik-Seite.
- **Claude** · Seite **Spieltag** genau nach Entwurf 3d (`vorlagen/spieltag.html`, `statisch/site.css` neu): dunkler Kopfbereich mit Liga-Auswahl, Zusammenfassung je Tab, Legende, Raster der Kacheln. Sortierung wie im Entwurf: Stark → Leicht → Ohne → übrige nach Anstoss; Nachhol- und vorgezogene Spiele mitsortiert (Annahme A2 ersetzt).
- **Claude** · Neue Seite **Matchdetail** `/spiel/<Spiel-ID>` für jede Paarung des Spielplans (`website/spiel.py`, `vorlagen/spiel.html`): Scoreboard mit Formkurve, Kernaussage, Hinweise (Nachholspiel, vorgezogen, gespielt), Karten der Auffälligkeiten mit Balken und „Zahlen im Detail“ (Q1, Q2), Normalbereich (Q4), nicht gewertet mit und ohne Werte, Status-Spiele ohne Kennzahlen, Endstand bzw. „Ergebnis folgt“ (Q5). Werte unverändert aus dem Rechenkern.
- **Claude** · Neue **Startseite** `/` (`website/start.py`, `vorlagen/start.html`): Ranking „Die auffälligsten Spiele“ = Top Anomalien des Dashboards (gleiche Funktionen `top_block`, `values_gate`, `select_top`); Zustände Keine Abweichungen, Spielpause, Winterpause, Saisonstart, Sommerpause, Nächster Spieltag (veraltet), Daten werden geprüft; Tage-Zähler (Q7); Liga-Knöpfe, „So funktioniert’s“, Fan-Block mit Foto aus `website-bilder/portrait.jpg` oder Platzhalter (Q6), SEO-Text.
- **Claude** · Gemeinsame Bausteine `vorlagen/teile.html`; `statisch/site.js` (Tabs, „Zuklappen“); Balkenbreiten über CSS-Klassen (Content-Security-Policy ohne Inline-Stile); `format.zahl`; `daten.py`: Spielplan je Liga und Index Spiel-ID → Paarung im Zwischenspeicher; `vorschau.py`: Startseite statt Weiterleitung, `/spiel/<id>`, `/bilder/portrait.jpg`, JSON `start.json` und `spiel/<id>.json`, Vorladen beim Start (erster Aufruf 0,4 s statt 4,9 s). `docker-compose.yml`: `./website-bilder:/bilder:ro`; `.gitignore`: `website-bilder/`.
- **Claude** · Fehler beim Testen gefunden und behoben: Matchdetail eines verschobenen Spiels zeigte trotz „Für dieses Spiel gibt es keine Werte“ noch Auffälligkeiten – jetzt ohne Kennzahlen (Test W14).
- **Claude** · Tests: `tests/test_website.py` W3/W5/W11/W13 an 0.18 angepasst, neu W14 (Matchdetail, Q1–Q5, jede Paarung des Spieltags und der ganzen Saison mit eigener Seite, echte Saisonlisten), W15 (Startseite: Ranking wie Dashboard, alle Zustände, Tage-Zähler), W16 (keine Inline-Stile/-Skripte), Foto-Adresse, Vorladen; `test_deploy.py`: Foto-Ordner nur lesend, nicht in Git, nicht im Image. Mit den echten Dateien des Probelaufs geprüft (alle Ligen, vier Zeitpunkte, jede verlinkte Paarung) und im Browser (Computer und 360 px, ohne seitliches Scrollen). Gesamt 617 Tests.
- **Claude** · Doku: `08` v1.1 (Q1–Q7, Abschnitt 7 Matchdetail und Startseite, Adressen, Sortierung, Testfälle W14–W16, A1/A2 erledigt), `01` (Abschnitt 0, Projektordner, Container, 6.3 Foto der Startseite, Aufbau), CLAUDE.md, RELEASE.md.

## 16.11.2026 – Version 0.16 eingespielt, Version 0.17: Öffentliche Website (Vorschau, Seite Spieltag)

- **Carsten** · Version 0.16 eingespielt (`5b1e949`, Tests 532 bestanden / 15 übersprungen / 16 ausgelassen). Übergabe der Frontend-Entwürfe (MD-Datei) und Entwurf „1d · Startseite“; die Entwürfe Spieltag und Matchdetail kamen nicht an (vom Upload entfernt), Entscheid „Zu-Not-Weg“: Umsetzung nach der Übergabe-Datei, Annahmen protokollieren. Entscheidungen T1–T5 (statische Seiten ohne Streamlit, Erzeugen nach Übernahme und alle 15 Minuten, Vorschau mit Passwort, Designvorgabe, Website mit ß), F1–F8 (KPI 03 vorerst mit Abweichung, „Nicht gewertet“ = vorläufig, keine Sonderbehandlung „Werte ab“, Nachholspiele und Status-Spiele wie Entwurf, Ranking = Top Anomalien, Pausen wie Dashboard, Adressen und „La Liga“), Datenstand = letzter erfolgreicher Import, Zeitreise `?datum=` nur in der Vorschau.
- **Claude** · Konzept und Protokoll `docs/08_Website.md` (Entscheidungen, Technik, Seiten, Datensatz mit Codes, Zeitreise, Testfälle W1–W13, Annahmen A1–A9).
- **Claude** · `app/website/`: `daten.py` (Laden mit Zwischenspeicher je Dateistand, letzter erfolgreicher Import, Zeitreise: Import an diesem Tag um 04:00 angenommen, Ergebnisse und KPI-Werte nur aus Spielen davor), `spieltag.py` (Datensatz der Seite: Tabs = Abschnitte des Dashboards, Sonderspiele im Tab ihres Zeitraums, Einstufung Status > gespielt > nicht gewertet > stark/leicht/ohne, Sortierung, Zählung, Pausen), `texte/de.json` + `texte.py` (alle Texte mit Schlüsseln, Mehrzahl, Fallback), `format.py` (Datum, Prozent mit echtem Minus, Ergebnis), `seiten.py` + `vorlagen/` (Jinja2, alles maskiert), `statisch/` (CSS nach den Design-Tokens, Outfit und Inter selbst gehostet unter OFL, Tabs-Skript), `vorschau.py` (Webserver unter `/vorschau`, Weiterleitung auf den Spieltag bis 0.19, JSON des Datensatzes, Sicherheits-Kopfzeilen, Dateien nur aus `statisch/`). Seite Spieltag rund 11 KB, 0,2 s; Speicher rund 190 MB.
- **Claude** · Container `soccer-vorschau` (gleiches Image, Befehl `python -m website.vorschau`, `data/` und `import/` nur lesend, Traefik `/vorschau` mit Passwortabfrage `SOCCER_VORSCHAU_AUTH`, Anfragebremse, noindex), `tools/vorschau_passwort.sh` (bcrypt mit htpasswd), `einspielen.sh` baut und prüft die Vorschau mit (`/vorschau/` = 401), `zurueck.sh` baut sie mit, wenn der alte Stand sie kennt; `robots.txt` sperrt `/vorschau`; `jinja2==3.1.6` ausdrücklich in `requirements.txt`.
- **Claude** · Tests: `tests/test_website.py` (35: Formate, Einstufung, Sortierung, Zählung, Nachholspiel, englische Woche, Pausen, Datenstand, Zeitreise, Texte und ß, Maskierung, Vorschau-Dienst, echte Saisonlisten aller vier Ligen über die ganze Saison, echte Dateien), Container- und Skript-Tests ergänzt. Im Browser geprüft (Computer und 360 px, ohne seitliches Scrollen): heute, Sa 21.11. 16:00 (Tabs, gespielt, nicht gewertet), LaLiga 01.12. (vorgezogen), Winterpause 23.12., englische Woche 09.01., Sommerpause. Gesamt 600 Tests.
- **Claude** · Doku: `01` (Abschnitt 0, Container, Zugang, Projektordner, 6.3 Passwort der Vorschau, Architektur), CLAUDE.md (Website, Quelle 08, ß-Ausnahme), RELEASE.md.

## 16.11.2026 – Version 0.15.2 eingespielt, Version 0.16: Anzeige kommender Spieltage

- **Carsten** · Version 0.15.2 eingespielt (`47d54ca`, Tests 463 bestanden / 15 übersprungen / 16 ausgelassen in 8 Minuten, Anmeldemaske im Browser geprüft). Freigabe für Version 0.16 nach dem Designentwurf vom 16.11.2026.
- **Claude** · Neuer Rechenkern `app/core/anzeige.py` (reine Funktionen, „jetzt“ und Importtag als Parameter, Spielplan v2.1, Abschnitt 4): Abschnitte der Ligaseite (anstehender Spieltag, weitere Spieltage heute bis heute + 6, Sonderspiele unter ihrer Nummer, zeitlich sortiert), Pausen-Boxen (Winter-, Spiel-, Sommerpause, Saisonstart) nur bei Datenstand höchstens 3 Tage, sonst „Spielplan zuletzt aktualisiert am …“, Navigation (zurück alle Spieltage beider Saisons, vorwärts 2), Spalte Datum (Anstoss, Zeit offen, Termin offen, Ergebnis, Ergebnis folgt, Status), „Werte ab …“ (vorheriges Spiel beider Teams nach echtem Termin), Top-Anomalien-Block je Liga (nur vor dem Anpfiff, höchstens 14 Tage), Vorschau für den Reiter. Festlegungen bei der Umsetzung in `07`, Abschnitt 4.8. `core/matchday.py`: anstehend = frühester Termin (vorher niedrigste Nummer; im Bestand gleich).
- **Claude** · Oberfläche: `views/liga.py` neu (Kommende Spiele mit Abschnitten und Hinweis-Box, einzelner Spieltag über die Pfeile, „Zu den kommenden Spielen“), `views/kpi_table.py` (Spalte Datum zwischen Spiel und Form, graue gespielte Zeilen mit Werten und Details, „Werte ab“ über alle KPI-Spalten, Vermerke Nachholspiel blau / vorgezogen gelb), `views/top_anomalien.py` (Kästchen je Liga „Spieltag 10 · noch 4 Spiele“ bzw. „Winterpause bis 07.01.“, Karten mit Datum und Anstoss), `views/datenimport.py` (Vorschau „So sieht das Dashboard nach der Übernahme aus“), `state.py` (jetzt, Ergebnisse, Tag des letzten erfolgreichen Laufs), `vorladen.py` (rechnet die Abschnitte vor). KPI-Berechnung unverändert.
- **Claude** · Tests: `tests/test_anzeige.py` (A1–A27 mit festen Spielplänen und den echten Saisonlisten 2026/27 aller vier Ligen, neu in `tests/referenz/api`), Seitentests ohne echte Dateien (Abschnitte, Pfeile vorwärts 2, Winterpause, Datenstand, Top-Kopfzeile), Seitentests mit echten Dateien an 0.16 angepasst und vom Datum unabhängig (Pause zeigt nur den Hinweis). Lokal mit den echten Dateien des Probelaufs vom 15.11. geprüft (wie auf dem Server) und im Browser zu fünf Zeitpunkten (LaLiga 01.12., Bundesliga 22.11., 23.12., 26.12., 09.01., Top Anomalien 21.11.). Gesamt 563 Tests.
- **Claude** · Doku: `07` (Status, 4.8 Festlegungen, Vorschau), `05` v5.5 (4, 4.4, 5, 6.5), `04` (Abschnitt 4), `01` (Abschnitt 0, Architektur, 8.1: B6 neu), RELEASE.md.

## 16.11.2026 – Version 0.15.2, Nachtrag: Seitentest mit Anmeldung

- **Carsten** · Zugang für die Anmeldemaske in `.env` gesetzt (`dashboard_passwort.sh`). Erster Einspielversuch von 0.15.2 (`9a3d0ff`) in Schritt 4 gestoppt: 477 bestanden, 1 Fehler (`test_app_start_page_top_anomalien`), 15 übersprungen nach 20 Minuten; nichts in Betrieb genommen (weiter 0.15.1).
- **Claude** · Ursache: Der Seitentest startet das ganze Dashboard mit den echten Excel-Dateien (läuft nur auf dem Server) und stand seit 0.15.2 vor der Anmeldemaske. Korrektur in `tests/test_ui.py`: Hilfe `_app_logged_in` mit Test-Zugang; neuer Test, dass sie an der Maske vorbeikommt (läuft auch ohne Excel-Dateien, schlägt ohne Anmeldung fehl). Dass alle Tests liefen: Der laufende Aufruf von `einspielen.sh` arbeitet mit seiner alten Fassung zu Ende – in `01`, 6.1 vermerkt; Dauerangabe für Schritt 4 auf rund 8 Minuten angepasst (gemessen: alle Tests 20 Minuten auf dem Server). `01` 6.1 „Ohne Skript“, Schritt 3: veralteten Satz „beim Einspielen immer alle Tests“ berichtigt. Gesamt 479 Tests.

## 16.11.2026 – Version 0.15.1 eingespielt, Version 0.15.2: Anmeldemaske und kürzeres Einspielen

- **Carsten** · Version 0.15.1 eingespielt (`88a3066`; erster Lauf durch Verbindungsabbruch unterbrochen, das Skript hat beim zweiten Aufruf weitergemacht; Tests 470 bestanden / 13 übersprungen nach 24 Minuten, Neubau von Hand, Vorladen 115 s). Wunsch: Einspielen verkürzen; Anmeldemaske statt Passwortabfrage des Browsers (auf Bank-Arbeitsrechnern gesperrt). Entscheidungen L1–L4: ein Konto mit Benutzername und Passwort, 12 Stunden angemeldet, kein Designentwurf nötig, eigenes Release vor 0.16.
- **Claude** · `app/anmeldung.py`: Anmeldemaske (Benutzername, Passwort), PBKDF2-SHA256-Hash aus `.env` (`SI_LOGIN_USER`, `SI_LOGIN_HASH`), signiertes Cookie 12 Stunden, „Abmelden“, Sperre nach 5 Fehlversuchen je Adresse (15 Minuten), ohne Einrichtung bleibt das Dashboard gesperrt; `app.py` prüft die Anmeldung vor der Navigation. `docker-compose.yml`: BasicAuth entfernt, Anfragebremse (Traefik-Label des eigenen Containers), Anmeldedaten aus `.env`. `tools/dashboard_passwort.sh` schreibt jetzt Benutzername und Hash für die Anmeldemaske. `einspielen.sh`: nur die schnellen Tests (die langsamen laufen bei jedem Pull Request auf GitHub), Prüfung `/dashboard/` = 200 (Anmeldemaske); `zurueck.sh` akzeptiert 200 oder 401. Im Browser getestet: Maske, falsches Passwort abgewiesen, Cookie 12 h, nach Neuladen angemeldet, Abmelden. Tests: `tests/test_anmeldung.py` (5), Docker- und Einspiel-Tests angepasst und ergänzt. Gesamt 478 bestanden, 15 übersprungen (schneller Lauf 462 in rund 4 Minuten, langsamer Teil 16 in rund 10 Minuten).
- **Claude** · Doku: `01` (Abschnitt 0, Zugang, 6.1, 6.3), `05` v5.4 (2.4), CLAUDE.md, RELEASE.md. Benutzername und Passwort stehen nirgends im Projekt, nur in `.env` auf dem Server.

## 16.11.2026 – Version 0.15 eingespielt, Version 0.15.1: Massnahmen aus der Code-Prüfung

- **Carsten** · Version 0.15 eingespielt (`a4367eb`), Lauf von Hand, Fassung übernommen (Vorsaison, 5 Nachholspiele und 3 vorgezogene Spiele mit KPIs). Designentwurf 0.16 (Anzeige kommender Spieltage) freigegeben: Datumsspalte zwischen Spiel und Form, gespielte Spiele grau, Pausen-Box. Code-Prüfung durch ChatGPT eingebracht; Entscheidungen: F1 Variante B (Übergabe-Protokoll statt Generationen-Ordner), F2 umsetzen, F3 Variante B (negative Statistik = fehlend, negative Tore = Fehler), F4 Vorladen im Hintergrund statt Umbau des Rechenkerns, F5 Liste offener Bereinigungen mit Regel in CLAUDE.md, F6 schneller Testlauf.
- **Claude** · Prüfbericht am Code nachgeprüft (Befunde zutreffend; keine negativen Werte im Bestand; Testsuite vollständig grün). Umsetzung 0.15.1:
  - **F1** `importer/dienst.py`: Übernahme mit Übergabe-Protokoll (`import/uebergabe.json`). `recover()` beim Start und vor jedem Lauf führt einen abgebrochenen Tausch zu Ende; ein Mischstand bleibt nie bestehen. Hinweis im Reiter, solange ein Protokoll besteht.
  - **F2** Prüfsummen beider Dateien der Fassung vor dem Tausch; Backups mit Sekunden und Lauf im Namen, nie überschrieben.
  - **F3** `core/loader.py`: negativer Statistikwert → Warnung und fehlend; negative Tore, `Gameday`, `id` → Fehler.
  - **F4** `app/vorladen.py` und `app/start.py` (Dockerfile startet über `start.py`): Hintergrund-Helfer rechnet nach jeder Datenänderung, jedem neuen Tag und beim Containerstart alle Seiten vor (Test: Vorladen rund 100 s, danach Sensitivitätsanalyse in 1,9 s statt rund 40 s Rechenzeit).
  - **F5** Liste „Offene Bereinigungen“ (`01`, 8.1), Regel in CLAUDE.md; B2 (Datenhinweise in `loader.py`) gleich erledigt.
  - **F6** Marker `langsam` für Ende-zu-Ende-Tests, schneller Lauf `-m "not langsam"`.
  - Tests: `tests/test_import_0151.py` (Abbruch mitten im Tausch, veränderte und fehlende Fassung, eindeutige Backups), `tests/test_vorladen.py`, zwei Loader-Tests. Gesamt 468 bestanden, 15 übersprungen; schneller Lauf ohne die 16 langsamen Tests 3½ statt rund 12 Minuten.
- **Claude** · Doku: `01` (Abschnitt 0, Tests, 8.1), `02` (Prüfregeln negative Werte), `03` (fehlende Werte), CLAUDE.md, RELEASE.md. Zusammenfassung „Anzeige kommender Spieltage für das Frontend“ an Carsten geliefert.

## 15.11.2026 – Version 0.15: Datenimport nach den Reviews (Spielplan v2.1, Ergebnis-Import v1.1)

- **Carsten** · Version 0.14.1 eingespielt (`1408c50`, Tests 442 bestanden / 13 übersprungen, in `tmux`); 10 Teamnamen mit Akzent übernommen. Spezifikation „Spielplan und Anzeige kommender Spieltage“ mit ChatGPT erstellt; Reviews von ChatGPT zur Spielplan-Spezifikation v2.0 und zum Ergebnis-Import eingebracht. Entscheidungen S1–S10, O1, O2 (Spielplan) und R1–R9 (Ergebnisse): u. a. Status nur aus der API, Nachholspiele mit KPIs, Termin „vorläufig“ nur bei mehr als 14 Tagen, feste Zuordnungsdatei, Top Anomalien nur vor Anpfiff, Sommer-/Winter-/Spielpause, täglicher Lauf; keine Handarbeit bei Korrekturen (Korrekturfenster 7 Tage, danach Buttons), Ergebnis auf dem Platz, Gelb-Rot = 2 Gelbe, Grenzen Ecken 30 / aufs Tor 25, Variante „10 Spiele mit Wert“ für die KPI-Überarbeitung vorgemerkt.
- **Claude** · Spielplan-Import (`importer/spielplan.py`): Status nur aus der API mit Originalcode (Spalte `API-Status`, neue Status `ausgesetzt` und `gewertet`), Datum = Termin laut API, Vermerk `Nachholspiel`/`vorgezogen`, Spalte `Termin` (bestätigt/Zeit offen/vorläufig), Hauptzeitraum nur aus regulären Spielen, laufende Saison **und Vorsaison**. Spielplan-Prüfung (`core/fixtures.py`): neue Spalten und Status; Hinweis „Begegnung bereits gespielt“ entfällt. Aktueller Spieltag: Nachhol- und vorgezogene Spiele halten einen Spieltag nicht mehr offen.
- **Claude** · Ergebnis-Import (`importer/erzeugen.py`, `entscheide.py`, `core/zuordnung.py`): feste Zuordnung eigene ID ↔ API-ID (`config/zuordnung_api.csv`, 11'978 Spiele, Datum und Endstand geprüft); Korrekturfenster 7 Tage, danach späte Korrekturen mit Entscheid; Endstand gegen Tor-Ereignisse (Spiel wartet auf Entscheid „Ergebnis auf dem Platz“/„Endstand der API“); Gelbe Karten aus Ereignissen nur bei stimmigen Ereignissen; Plausibilität neuer/geänderter Spiele; id über alle Ligen eindeutig; verschwundene Spiele und „noch nicht gespielt“ mit vergangenem Termin als kritische Punkte; fehlende KPI-Felder im Bericht; Spielplan-Änderungen nach Gruppen; Automatik nur bei unkritischen Fassungen; täglicher Lauf; Rohdaten 12 Monate; Filterbereich wächst mit. Reiter „Datenimport/API“ nach Entwurf 2 (Blöcke A/B, „Ihre Entscheidung“ mit Buttons). App-Version 0.15.
- **Claude** · Nachweise: Vollvergleich Stichtag/Status alte gegen neue Regel (4 Ligen, 1'446 Spiele 2026/27): 1'437 gleich, 8 früher „verschobene“ LaLiga-Spiele (5 Nachholspiele, 3 vorgezogen) jetzt geplant mit KPIs, 1 abgebrochenes Spiel mit genauem Datum. Probelauf mit der echten API (Kopie): 56 Abfragen, 0 Fehler, 0 kritische Punkte, Zuordnung fehlerfrei, 9 wichtige Spielplan-Änderungen wie erwartet, Vorsaison 1'446 Spiele, Spielplan-Prüfung 0/0/0, Automatik „unkritisch“; LaLiga Spieltag 1 zeigt die Nachholspiele mit KPI-Werten. Prüfprotokoll Abschnitt 7 (R7). Tests: `tests/test_import_015.py` (18), Seitentests Reiter (3), angepasste Import- und Spielplan-Tests. Gesamt 459 bestanden, 15 übersprungen (ohne echte Daten).
- **Claude** · Doku: neue `07_Spielplan_Anzeige.md` (Spezifikation v2.1), `06` v0.6 (Abschnitt 8 verweist auf 07, neuer Abschnitt 10.1, E8 geändert, E21/E22), `04` (Spalten, Status, Pflegeregel ersetzt), `03` (KPI 04 Gelb-Rot, Punkt 18), `05` v5.3 (6.5), `02` (Import-Prüfungen), `01`, CLAUDE.md (Quellen).

## 15.11.2026 – Version 0.14 eingespielt, Nachtrag 0.14.1 (Teamnamen mit Akzenten)

- **Carsten** · API-Schlüssel in `.env` eingetragen (Kontrolle: 32 Zeichen). Pull Request #9 zusammengeführt (`8260056`). Einspielen: Verbindung der Browser-Konsole in Schritt 4 abgerissen; Tests (441 bestanden, 12 übersprungen) und Neubau danach von Hand in `tmux`; beide Container laufen, `/` = 200, `/dashboard/` = 401. Erster Lauf von Hand (`--jetzt`, 9 Abfragen): 0 neue Spiele, 0 Korrekturen, Vollständigkeit überall vollständig, Prüfung 0 Fehler / 35 Warnungen wie bisher, 30 Teamnamen umgestellt, Spielplan 1'446 Spiele (neu 1'368, geändert 78 – genaue Spieltage statt Zeiträume, 4 LaLiga-Spiele vom 1. Spieltag „verschoben“, entfallen 0). Übernommen 15.11.2026 14:37. Entscheidung: Teamnamen mit ü und Akzenten schreiben, wo die API sie weglässt.
- **Claude** · 0.14.1: `teamnamen.toml` – 10 Teams mit ü/Akzent (Fortuna Düsseldorf, 1. FC Nürnberg, SpVgg Greuther Fürth, Alavés, Almería, Atlético Madrid, Cádiz, Deportivo La Coruña, Leganés, Málaga); `alt` darf eine Liste sein (bisherige und API-Schreibweise), die API-Schreibweise löst keine Meldung „Namensänderung“ aus. `einspielen.sh`: merkt sich einen geholten, aber nicht fertig eingespielten Stand (`backup/EINSPIELEN_OFFEN`) und macht beim nächsten Aufruf mit Tests und Neubau weiter. Statustext im Protokoll ohne Doppelung („übernommen 15.11.2026 14:37 (Dashboard)“). `01` Abschnitt 6.1: Einspielen immer in `tmux`. Tests: Akzent-Namen, Weitermachen nach Abbruch. Gesamt 440 bestanden, 15 übersprungen (ohne echte Daten).

## 15.11.2026 – Version 0.14: Datenimport über API-Football

- **Carsten** · Designentwurf Reiter „Datenimport/API“ freigegeben; Entscheidungen: eigener Reiter mit „Übernehmen“/„Verwerfen“ und Qualitätsbericht, Vollständigkeit gegen den Spielplan, 2 Wochen halbautomatisch, je Lauf die letzten 2 Spieltage neu holen (montags die ganze Saison), Verschiebungen automatisch im Spielplan, fehlende Ergebnisse sperren nicht, erste Übernahme stellt die Teamnamen um, Wettquoten/Verletzungen erst in Phase 2 (rückwirkend), E-Mail-Benachrichtigung später.
- **Claude** · Neuer Container `soccer-import` und Paket `app/importer/`: Abfragen mit eigener Obergrenze (500/Tag), höchstens 3 Versuchen, Rohdatenspeicher und Protokoll ohne Schlüssel; Umwandlung eines Spiels in die 58 Spalten (Gelbe Karten bei leerem Wert aus Ereignissen, Halbzeit-Statistik ab 2024); Spielplan aus der Spielliste (Hauptzeitraum, „verschoben“ ausserhalb von 3 Tagen, Status der API); Teamnamen je API-Team-ID (`app/config/teamnamen.toml`, 125 Teams, einmalige Umbenennung); neue Fassung mit Bericht (neue Spiele, Korrekturen, offene Spiele, Spielplan-Änderungen, Vollständigkeit, Prüfung gültig gegen neu); Dienst Montag bis Freitag 04:00, Freigabe über Anfragen aus dem Dashboard, Tausch in einem Schritt mit Backup (`backup/*_vor_import.xlsx`, die letzten 30), Schutz gegen zwischenzeitlich geänderte Dateien; automatischer Tausch ab Datum in `app/config/import.toml`. Neuer Reiter „Datenimport/API“ nach Entwurf. Spielplan-Status `abgebrochen` (E9). `docker-compose.yml` (Dienst soccer-import; Dashboard liest `import/`, schreibt nur `import/anfragen`), `einspielen.sh` und `zurueck.sh` bauen beide Container. App-Version 0.14.
- **Claude** · Probelauf mit der echten API in der Arbeitsumgebung (Kopie der Datenbank): letzter Spieltag je Liga entfernt → 39 Spiele wieder aufgenommen (52 Abfragen), Tore, Ecken, Schüsse aufs Tor, Spieltag und Anstosszeit gleich; Freigabe im Reiter, Tausch und Backup geprüft; Ligaseiten, Datenqualität und Top Anomalien laufen mit den neuen Teamnamen. Tests: `tests/test_import.py` (10, ohne Netz mit gespeicherten Antworten in `tests/referenz/api/`), Seitentests Datenimport, `test_deploy.py` erweitert. Gesamt 438 bestanden, 15 übersprungen (mit echten Daten 452 bestanden, 1 übersprungen).
- **Claude** · Doku: Spezifikation `06` v0.5 (E10 geändert, E15–E20), Dashboard-Briefing v5.2 (6.5), `01` (Container, Ordner, Schutzregeln, Abschnitt 6.5 Datenimport, Architektur), `02`, `04` (Status, Teamnamen, automatischer Spielplan), CLAUDE.md.

## 15.11.2026 – Vollvergleich API-Football und bereinigte Datenbank (aufgespielt)

- **Carsten** · Pro-Abo API-Football (3 Monate, bis 15.02.2027) gebucht, neuer API-Schlüssel (sicher hinterlegt, nicht im Chat). Freigaben: Gelbe Karten bei leerem API-Wert aus Ereignissen zählen; Download der dritten Quelle football-data.co.uk; Bereinigung mit zwei Quellen statt vollständiger Umstellung; Teamnamen erst mit dem automatischen Spielplan. Aktuelle Datenbank vom Server geliefert (identisch mit `451348b6…`). Abweichungsliste an den Datenlieferanten weitergeleitet.
- **Claude** · Phase 1: Tests der API (Plan, Mehrfachabfrage mit Statistik, Halbzeit-Statistik, Zeitzone, leere Kartenwerte, Relegationsspiele). Vollvergleich aller 11'568 Spiele 2018/19–2025/26 (3'534 Abfragen): Zuordnung 100 %, Tore/Datum/Spieltag/Ecken über 99 %, Gelbe Karten 97,2 %, Schüsse aufs Tor 89,6 %. Dreifachvergleich mit football-data.co.uk; Abweichungsliste (8'419 Werte) deutsch und englisch. Befund: LaLiga 2025/26 Spieltag 37 mit vertauschten Toren im Altbestand. Bereinigte Datenbank `3a258961…` (1'932 Zellen, 76 Spieltage, 146 Datenhinweise; Prüfung 0 Fehler, 35 Warnungen, 201 Hinweise) mit Änderungsprotokoll. Vollvergleich Dashboard und Sensitivitätsanalyse neu: unverändert ausser KPI 04 stark (Mehrwert positiv +10,37 → +6,45, negativ +6,70 → +5,00). Doku: Prüfprotokoll `docs/tests/pruefprotokoll_api.md`, `02` Abschnitt 4e, Spezifikation v0.4 (`06`), `01` Abschnitt 0.
- **Carsten** · Pull Request #8 zusammengeführt (`3f44fa1`). Bereinigte Datenbank aufgespielt (direkt überschrieben statt über `upload.xlsx`; Prüfung danach auf dem Server: 0 Fehler, 35 Warnungen, 201 Hinweise, SHA-256 `3a258961…`). Vorherige Fassung `451348b6…` nachträglich aus `tests/referenz/` nach `backup/Database-Soccer-Intelligence_2026-11-15_vor_Bereinigung.xlsx` gesichert.

## 15.11.2026 – Spezifikation Datenlieferung über API-Football (v0.3, freigegeben)

- **Carsten** · Entwurf v0.1 (mit ChatGPT erstellt) zur Prüfung übergeben. Konto bei API-Football eröffnet; Test in der Live Demo: Gratis-Plan nur Saisons 2022–2024. Entscheidungen: Pro-Abo 3 Monate (43,20 $); Umstellung der ganzen Datenbank auf API-Daten, wenn die KPI-Felder zu mindestens 99 % mit dem Altbestand übereinstimmen; Werte, die die API nicht liefert (z. B. Halbzeit-Statistiken vor 2024), aus dem Altbestand behalten; Anreicherung (Tabellenstände, Quoten, Machine Learning) erst in Phase 2.
- **Claude** · Entwurf kritisch geprüft und als v0.2 in `docs/06_Datenlieferung.md` überführt (ersetzt das Footiqo-Konzept, dieses als Anhang): korrigierte Dateinamen und Quellen, neue Fassung statt Änderung der Excel-Datei, keine 59. Spalte (API-Fixture-ID als `id` neuer Spiele), Saison- und Zeitzonen-Umrechnung, Spieltag aus der Runde, Wertungsspiele und eigene Korrekturliste, Statusabbildung auf den Spielplan, Feldzuordnung aller 58 Spalten, Abfragebudget, Rohdatenspeicher, Vollvergleich aller Saisons statt 200 Stichproben, Tests, Phasen und Entscheidungen E1–E12. Befund aus der Datenbank: Schüsse gesamt im Altbestand je Saison unterschiedlich gezählt (Abschnitt 6.1).
- **Carsten** · Entscheidungen E1–E12 getroffen und Spezifikation freigegeben (v0.3): halbautomatischer Tausch nur 2 Wochen (statt 4), Teamnamen künftig von API-Football (je Team-ID fest hinterlegt), Wettquoten und Verletzungen ab Phase 1 nur sammeln; übrige Vorschläge übernommen. KPI-Freigabe je Liga bleibt geparkt, bis die neue Datenbasis steht.

## 14.11.2026 – Version 0.13: Neue Schwellen und Sensitivitätsanalyse nach Entwurf C (eingespielt)

- **Carsten** · Schwellen mit der Sensitivitätsanalyse festgelegt (alle Ligen, Saisons 2019/20–2025/26), je KPI positiv und negativ getrennt; Empfehlungen Claude übernommen (KPI 06 stark positiv 25 und negativ 20/30, KPI 03 und KPI 08 neu). KPI 03 je Liga, weil er an der festen Marke 2,5 misst. Rangfolge der Top Anomalien unverändert. Designentwurf C (eine Tabelle, vier Zeilen je KPI) freigegeben mit Anpassungen: 1 cm Abstand unter dem gelben Hinweis, ⓘ bei Ø/ST und Abdeckung, Info-Text Empfehlung, Erklärung der Empfehlungsstufen für einen 16-Jährigen unter „Definitionen und Änderungen“, Eintrag der neuen Schwellen. KPI 03 bei „Alle Ligen“: Feld leer „je Liga“ statt Durchschnitt.
- **Claude** · Vorarbeit: Auswertung je Liga (Abstand der Ligen, Test auf Zufall), Test „Vergangenheit gegen Zukunft“ (Schwellen aus 2019/20–2023/24, geprüft an 2024/25–2025/26: gemeinsame Schwelle +4,31 Pp., Schwellen je Liga +3,41 Pp.), KPI 03 je Liga (Torniveau der Ligen), Designentwurf C mit echten Zahlen.
- **Claude** · Code: `Thresholds` mit getrennten negativen Schwellen (ohne Angabe symmetrisch wie bisher), `classify` positiv/negativ getrennt; `schwellen.toml` liest `leicht`/`stark` oder die vier Felder `leicht_positiv`, `stark_positiv`, `leicht_negativ`, `stark_negativ` (klare Fehlermeldungen); neue Datei mit den festgelegten Werten; Datenqualität zeigt die vier Schwellen je Geltungsbereich. Sensitivitätsanalyse: Ergebnisqualität auch für stark, Schwellen je Liga (`dict` Liga → Limits), Seite nach Entwurf C mit fester Kopfzeile; KPI 03 bei „Alle Ligen“ „je Liga“ (eine eingetragene Zahl gilt für alle Ligen); unveränderte Felder folgen beim Ligawechsel den gültigen Werten. App-Version 0.13.
- **Claude** · Tests: `tests/test_schwellen.py` neu (ausgelieferte Werte unabhängig gelesen, Grenzfälle, Dateiformat, Dashboard gegen Gegenrechnung `grade_split` für die letzten 5 Spieltage 2025/26 in vier Ligen), `test_sensitivity.py` T13 mit Ergebnisqualität stark und Schwellen je Liga gegen die Gegenrechnung, T14–T16, Seitentest neu, `test_thresholds.py` angepasst. Vollvergleich (`docs/tests/pruefprotokoll_schwellen_0-13.md`): Code 0.12 gegen 0.13 mit den alten Schwellen 0 Abweichungen (11'978 Spiele, 1'226 Spieltage, 316 Top-Listen, Häufigkeit, 77'318 Fälle); mit den neuen Schwellen KPI-Werte, Abweichungen und Referenzen identisch, 14'509 Einstufungen geändert, jede wie nach den festgelegten Schwellen erwartet, Texte nur bei Wechsel zwischen „keine“ und „Anomalie“; Top Anomalien und Häufigkeit gegen eigene Auswahl bzw. Zählung 0 Abweichungen. Lokal 425 Tests bestanden, 15 übersprungen (3:17); mit Testdaten 439 bestanden, 1 übersprungen.
- **Claude** · Doku: KPI-Regelwerk v2.6 (2.2 mit Tabelle der gültigen Schwellen, 2.6, 11.2, 11.3, 11.5), Dashboard-Briefing v5.1 (6.3, 6.4), `01` Abschnitt 0, Prüfprotokoll `docs/tests/pruefprotokoll_schwellen_0-13.md`. Datenqualität: Tabelle der gültigen Schwellen ohne Scrollen.
- **Carsten** · Pull Request #5 zusammengeführt; eingespielt mit `einspielen.sh github` am 14.11.2026: 428 Tests bestanden, 12 übersprungen (7:45), `/` 200, `/dashboard/` 401; Git `89128e5`. Verbindung bei der Schlussfrage (j/n) abgerissen – ohne Folgen, da der Weg „github“ danach nichts mehr ändert. Im Browser geprüft.

## 11.11.2026 – Version 0.12: Sensitivitätsanalyse (eingespielt)

- **Carsten** · Spezifikation „Sensitivitätsanalyse“ (Teil 0 Rahmen, Teil 1 Häufigkeit, Teil 2 Ergebnisqualität) in mehreren Runden festgelegt; Designentwurf B (eine Karte je KPI) gewählt; „Funktioniert leicht“ nur mit unterem Rand ≥ −5 Pp.; Vergleich mit der Grundquote aller Spiele statt „Spiele ohne Anomalie“ (nicht über die Gegenrichtung beeinflussbar). Vorgabe: genaue Berechnung und schlanker Code.
- **Claude** · Rechenkern behalten (`build_cases`, unabhängig gegengerechnet; neu mit Spieltag je Fall), neu `closed_matchdays` (abgeschlossene Spieltage). Auswertung neu in `app/core/sensitivity.py` (vier Schwellen, Häufigkeit mit Ø pro Spieltag und Spieltagsabdeckung, Trefferquote, Grundquote, Mehrwert, Newcombe/Wilson-Spanne, sechs Stufen; Vergleich in ganzen Hundertsteln). Alte Auswertung (symmetrische Schwellen, Urteil vorher/nachher) und alte Seite gelöscht. Seite neu nach Entwurf B: Kopf „Sensitivitätsanalyse“, Tab-Name, nur Liga und Saison, Eingabefelder je KPI (stark wird bei der Eingabe nie unter leicht gelassen), Hinweis „Alle Ligen“, Info-Texte. Saisonnamen ohne „vorläufig“. App-Version 0.12.
- **Claude** · Tests: `tests/test_sensitivity.py` (T1–T13: Zählung über der Schwelle, Teilmenge, Total, Spieltagsabdeckung, Eingaben, Spieltage je Liga, offenes Nachholspiel, Handrechnung, veröffentlichte Newcombe/Wilson-Beispiele, Grundquote unabhängig, Stufengrenzen, Verknüpfung, Ausgangswerte), Gegenrechnung erweitert (`sens_closed_matchdays`, `sens_summary`; vier Ligen, vier Schwellensätze inkl. ungleicher), Seitentest mit Eingaben. Vollvergleich gegen 0.11 mit der aktiven Datenbank: Ligaseiten (11.978 Spiele, 1.226 Spieltage), Top Anomalien (316), Häufigkeit Datenqualität und alle 77.318 Fälle identisch. Lokal 395 Tests bestanden, 15 übersprungen (2:53).
- **Carsten** · Pull Request #4 zusammengeführt; eingespielt mit `einspielen.sh github` am 12.11.2026: 398 Tests bestanden, 12 übersprungen (7:18), `/` 200, `/dashboard/` 401; Git `1482bc3`. Im Browser geprüft.
- **Claude** · Doku: KPI-Regelwerk v2.5 (Abschnitt 11), Dashboard-Briefing v5.0 (6.4), `01` Abschnitt 0.

## 10.11.2026 – Version 0.11: Neue Datenbank 2018/19–2026/27 (eingespielt)

- **Carsten** · Saisons 2018/19 und 2019/20 in allen vier Ligen ergänzt, Spiele 2026/27 bis 10.11.2026 nachgetragen. Entscheidungen: Corona-Saisons zählen normal mit; Spieltage der Premier League 2018/19 und 2019/20 rekonstruiert übernehmen (Quelle liefert keine); älteste Saison = Referenzsaison; Saisonwechsel durch Löschen der ältesten Saison in der Datei; neue Saisonauswahl. Briefing „Neue Datenbank 2018/19–2026/27 einführen“ freigegeben.
- **Claude** · Prüfung der Excel-Datei (Prüfprotokoll `docs/tests/pruefprotokoll_datenbank_2018-2027.md`, Teil A): Eingangsdatei mit 868 Fehlern; Bundesliga Spalten N–BF ab 2020/21 verrutscht (beim Einfügen nur A–M verschoben) – repariert aus `f37e36d3` bzw. der verschobenen Stelle, je Spiel gegen K/L und Halbzeiten geprüft, Stichproben von Carsten (1.600 Werte) gleich; LaLiga id 77856 „Wert“ → 0; Datum aus `matchDate` und Spieltag rekonstruiert ergänzt. Ergebnis `451348b6…`: 0 Fehler, 2020/21–2025/26 zellgenau gleich wie bisher.
- **Claude** · Code (Briefing C1–C6): `app/core/seasons.py` (Referenzsaison, ausgewertete Saisons, Lücken); Simulation wertet alle Saisons ausser der ältesten aus (ersetzt `usable_seasons`); neue Saisonauswahl (Aktuelle Saison · Alle Saisons, voreingestellt · Alle Saisons plus aktuelle · Letzte 2 … n−1 · jede Saison einzeln) mit ⓘ; Datenqualität zeigt je Liga Referenzsaison und ausgewertete Saisons; neue Warnung „Saison fehlt“; Häufigkeit nie in der Referenzsaison. Rechenzeit `build_cases` 42 → 67 s lokal (Server erwartet rund 50 s statt 30 s).
- **Claude** · Doku: KPI-Regelwerk v2.4 (1.2 Referenzsaison, 11.2, 11.4, 11.5), Dashboard-Briefing v4.9 (6.1, 6.3, 6.4), `02_Datenbasis.md` (Abschnitt 4d, Überblick, Prüfregel), `01` Abschnitt 0 und 6.2 (Saisonwechsel).
- **Claude** · Tests: `tests/test_seasons.py` (T1–T6, 26 neu), Referenzkopie `tests/referenz/Database-Soccer-Intelligence_451348b6.xlsx`, gemeinsame Simulationsfälle in `conftest.py`; KPI-Testfälle unverändert an `6d68583c`/`f37e36d3`. Vollvergleich (Teil B): Code vorher/nachher auf beiden Datenbanken, alte gegen neue Datenbank ab 2021/22 (Ligaseiten, Top Anomalien, Häufigkeit, Simulation) und Gegenrechnung aller 3.302 neu ausgewerteten Spiele – 0 Abweichungen. Lokal 373 Tests bestanden, 15 übersprungen (3:35 statt 2:04).
- **Carsten** · Pull Request #2 zusammengeführt; eingespielt mit `einspielen.sh github` am 10.11.2026: 376 Tests bestanden, 12 übersprungen (6:10), `/` 200, `/dashboard/` 401; Git `034e57a`. Danach neue Datenbank aufgespielt (Kopie aus `tests/referenz/`, Prüfung 0 Fehler / 24 Warnungen / 64 Hinweise, SHA-256 `451348b6…`, alte Datei in `backup/`). Im Browser geprüft: Datenqualität, Simulation („Alle Saisons (2019/20–2025/26)“, 9'381 Spiele), Ligaseite.

## 09.11.2026 – GitHub als einzige Quelle (eingespielt)

- **Carsten** · Auftrag: GitHub als einzige Quelle umsetzen.
- **Claude** · Neuer Ablauf (`01`, Abschnitt 6.1): Änderungen entstehen nur auf GitHub (Claude Code auf einem Zweig `claude/…`, Pull Request mit automatischen Tests, Freigabe durch Carsten mit „Squash and merge“); der Server holt mit `bash tools/einspielen.sh github` ab (Backup, nur „fast-forward“, Tests mit echten Daten, Neubau, Prüfung 200/401, j/n). Das Paket `release.zip` bleibt als Ersatz; dieser Weg stoppt jetzt, wenn GitHub schon weiter ist.
- **Claude** · Automatische Tests auf GitHub: `.github/workflows/tests.yml` (Python 3.12, bei Push auf `main`, bei Pull Requests und auf Knopfdruck; nur lesend, kein Zugang zum Server).
- **Claude** · `tools/zurueck.sh`: Gegen-Commit, der genau den alten Stand wiederherstellt, statt `git revert` (funktioniert auch mit Merge-Commits von GitHub). Beide Skripte stehen ganz in `{ … }`, damit bash sie vollständig einliest: Gefunden beim Probelauf – ersetzte ein Paket das laufende Skript, las bash mitten im Lauf in der neuen Fassung weiter und brach ab. Ausserdem: Paket darf `release_2.zip` oder `release (1).zip` heissen.
- **Claude** · Tests: `tests/test_einspielen.py` mit 11 Probeläufen beider Skripte (eigenes „GitHub“, nachgebildetes docker/curl; braucht git, darum im Test-Container auf dem Server übersprungen, auf GitHub aktiv), 2 neue Prüfungen in `tests/test_deploy.py`. `CLAUDE.md` v1.9 (Arbeitsweise Punkt 5).
- **Carsten** · Eingespielt am 10.11.2026 über eine Kopie des alten Skripts: Backup `backup/2026-11-10_0224_vor_release` (Git `0dafea3`), 350 Tests bestanden, 12 übersprungen; Git `20275e9`.

## 09.11.2026 – Einspiel-Skript (eingespielt)

- **Carsten** · Entscheidungen: Commit am Ende mit j/n-Nachfrage; bei Fehler anhalten und Rückweg nennen (nichts automatisch zurücksetzen); eigener Befehl für den Rückweg. Eine Webmaske zum Hochladen wird nicht gebaut (Sicherheit: bräuchte praktisch Vollzugriff auf den Server); die Klick-Variante kommt später über GitHub („Run workflow“).
- **Claude** · `tools/einspielen.sh` (Vorprüfung, Backup, Entpacken mit Löschliste `release_loeschen.txt`, Tests, Neubau nur `football-dashboard`, Prüfung 200/401, Commit nach j/n) und `tools/zurueck.sh` (fragt nach; nicht committet → zurücksetzen und neue Dateien entfernen; committet → `git revert` und Push; danach Neubau und Prüfung). Geprüft in einer Nachbildung des Servers (Git mit GitHub-Ersatz, nachgebildetes docker/curl) mit 8 Fällen; dabei gefunden und behoben: das hochgeladene Paket selbst galt als offene Änderung. 3 Schutztests in `tests/test_deploy.py`. `01`, Abschnitt 6.1: Skript als Normalfall.
- **Carsten** · Eingespielt (von Hand, weil das Skript selbst neu war): Backup `backup/2026-11-09_1630_vor_skript` (Git `0d4d856`), 348 Tests bestanden, 1 übersprungen; Git `0dafea3`. Hinweis: Der Browser hatte das Paket als `release_2.zip` gespeichert.

## 09.11.2026 – Dokumentation zusammengeführt (nur Doku, eingespielt)

- **Carsten** · Auftrag: Anleitungen und Dokumentation zusammenführen, weil vieles mehrfach beschrieben ist.
- **Claude** · Projektstand nur noch in `docs/01_Technisches_Setup.md`, Abschnitt 0 (Kurzstand, nächste Schritte, Versionstabelle mit Git-Nummern und Tests). Ein einheitlicher Release-Ablauf in `01`, Abschnitt 6.1; jedes Paket heisst künftig `release.zip` und bringt eine neue `RELEASE.md` mit (ersetzt die 12 Dateien `ANLEITUNG_*.md`, im Git-Verlauf erhalten). `CLAUDE.md` v1.8 gestrafft (Einstieg, Quellen, Arbeitsweise, Regeln). `01` gestrafft: Kopie von `docker-compose.yml` durch Kurzbeschreibung ersetzt, veraltete Abläufe entfernt, Entscheidungen nach Datum sortiert, erledigte offene Punkte entfernt.
- **Carsten** · Eingespielt: Backup `backup/2026-11-08_1809_vor_doku` (Git `9684edb`), 12 Anleitungen gelöscht; Git `0d4d856`.

## 09.11.2026 – Etappe I.1, Nachtrag (Version 0.10.1, eingespielt)

- **Carsten** · Rückmeldungen nach dem ersten Ausprobieren: Info-Felder ohne Text, KPI-Spalte zu breit, Schwellen fehlen in „Ergebnisqualität“, Saisonauswahl, Stufe nach oben, linker Bereich schmaler und dunkler.
- **Claude** · Info-Felder: eigenes Fenster beim Darüberfahren statt Browser-Tooltip (der in Streamlit nicht erschien; Fehler von Claude). KPI-Spalte zweizeilig, neue Spalte „Schwellen“ in der Ergebnisqualität (eigene Werte blau, darunter die gültigen), Urteil schmaler. Saisons: alle abgeschlossenen, letzte 4/3/2, letzte Saison, aktuelle Saison (ersetzt Einstellen/Prüfen und das Kästchen „laufende Saison“; Regelwerk 11.4). Stufe über „Je KPI“ mit ⓘ. Einstellungen 10 % schmaler und grau hinterlegt. Rechnung unverändert, Gegenrechnung läuft weiter; lokal 336 Tests bestanden.
- **Carsten** · Nachtrag eingespielt: Backup `backup/2026-11-08_1751_vor_I1b` (Git `dbd90c5`), 345 Tests bestanden, 1 übersprungen; `/` 200, `/dashboard/` 401; Git `9684edb`.

## 08.11.2026 – Etappe I.1: Simulation – Spielwiese (Version 0.10, eingespielt)

- **Carsten** · Mini-Briefing „Saison-Kalibrator und Ergebniskontrolle“. **Claude** · kritische Prüfung mit Probelauf (Saisons 2021/22–2025/26): Trefferquote allein täuscht (z. B. KPI 06 positiv 38,5 % gegen 36,7 % ohne Anomalie), darum Mehrwert als Hauptkennzahl; globale Schwellen allein reichen nicht (KPI 05/09 nur 22–80 Fälle); erste Saison ohne Vorsaison ungeeignet.
- **Carsten** · Entscheidungen: Mehrwert als Hauptzahl mit Info-Texten; eingetroffen = tatsächlicher Wert gegen die Ligareferenz vor dem Spiel (KPI 03: 2,5-Marke, KPI 08: beide treffen); Urteil besser/schlechter nur über der Schwankung, unter 100 Fällen grau; Saisons ohne 2020/21, Einstellen 2021/22–2023/24 / Prüfen 2024/25–2025/26; ein Tab mit Ligaauswahl; Aufsteiger/vorläufig raus; leicht und stark getrennt in der Häufigkeit, zwei Tabellen; Schwellen global und je KPI; Überschrift „Spielwiese“; Design **Variante B** (Einstellungen links).
- **Claude** · Umsetzung: `app/core/simulation.py` (Fälle einmal je Datenbankstand, rund 30 s; neu einstufen in 0,2 s), `app/views/simulation.py`, Zwischenspeicher in `state.py`, Navigation, `simulation` als reservierte Adresse. Regelwerk v2.3 Abschnitt 11 (Punkt 13 erledigt), Briefing v4.8 Abschnitt 6.4.
- **Claude** · Prüfung: 26 neue Tests (`tests/test_simulation.py`, Seitentest), lokal 336 bestanden. Unabhängige Gegenrechnung (`tests/gegenrechnung.py`, `sim_events`/`sim_summary`): „eingetroffen“ je Spiel für alle 306 Spiele der Bundesliga 2025/26 sowie alle Tabellenwerte (Anzahl leicht/stark, Fälle, Trefferquote, ohne Anomalie, Mehrwert) für alle vier Ligen 2025/26 bei vier Schwellenpaaren – automatisch bei jedem Einspielen. Einmaliger Vollvergleich 2021/22–2025/26 (7'230 Spiele, je Liga und alle Ligen, fünf Schwellenpaare): 2'000 Vergleichswerte, 0 Abweichungen. Bestehende KPIs, Schwellen und Seiten unverändert.
- **Carsten** · Etappe I.1 eingespielt: Backup `backup/2026-11-08_1626_vor_I1` (Git `291eeac`), 345 Tests bestanden, 1 übersprungen; `/` 200, `/dashboard/` 401; Git `dbd90c5`.

## 08.11.2026 – H.2: Stabilität (Version 0.9.2, eingespielt)

- **Carsten** · Zweite Code-Prüfung durch ChatGPT: 6 Stabilitätsbefunde S1–S6. **Claude** · alle 6 am Code nachvollzogen (S1–S4 selbst nachgestellt), keiner betrifft die KPI-Berechnung mit den echten Daten. **Carsten** · Freigabe zur Umsetzung.
- **Claude** · S1: `ligen.toml`, `teams.toml`, `schwellen.toml` mit falscher Struktur (z. B. `liga = 1`, `standard = 35`) oder als Ordner → Meldung „Konfiguration ungültig“ statt Absturz (`config.table_list`). S2: Zahl in der Spalte `Date` (z. B. 45800) → Fehler „Ungültiges Datum“, statt still als 01.01.1970 gelesen zu werden. S3: id `inf`, `-inf`, NaN, Text → kein Absturz mehr beim Erstellen der Meldungen (`rows.valid_id`). S4: Datenhinweis mit id 1,5 gilt für kein Spiel (vorher für Spiel 1). S5: Zwischenspeicher erkennt eine ersetzte Datei auch bei gleicher Grösse und Änderungszeit (Schlüssel zusätzlich mit ctime und Dateinummer, `files.file_key`; betrifft Datenbank, aufbereitete Ligen, Häufigkeit, Spieltags-KPIs, Schwellen, Spielplan). S6: Datenbank und Spielplan werden nur einmal gelesen; Prüfsumme und Inhalt stammen sicher vom selben Stand, eine verschwundene Datei ergibt „Datei nicht lesbar“ (`files.read_file`). Zudem: `tests/test_ui.py` lässt sich ohne Streamlit laden.
- **Claude** · Prüfung: 32 neue Tests (`tests/test_h2.py`), lokal 311 bestanden; alle 8'808 Begegnungen, Häufigkeit und Prüfmeldungen vor/nach identisch. Formeln, Schwellen, Testfälle und Darstellung unverändert. `02_Datenbasis.md`: Prüfregeln (Zahl statt Datum, Datenhinweis-id).
- **Carsten** · H.2 eingespielt: Backup `backup/2026-11-08_1122_vor_H2` (Git `b5a7ea8`), 319 Tests bestanden, 1 übersprungen; `/` 200, `/dashboard/` 401; Git `291eeac`.

## 08.11.2026 – H.1: Aufräumen und Tempo (Version 0.9.1, eingespielt)

- **Carsten** · Code-Prüfung durch einen zweiten Claude (Opus) beauftragt. Bericht: keine Rechenfehler; 3 mögliche Abstürze, Tempo, Aufräumen. **Freigabe H.1** mit Entscheidungen: (1) Kommazahl bei Toren, `Gameday` oder `id` = Fehler; bei Ecken, Karten, Schüssen = Warnung, der Wert gilt als fehlend, nie abschneiden. (2) Anteile in der Häufigkeit kaufmännisch runden wie alle anderen Werte.
- **Claude** · Abstürze verhindert: Blatt *Datenhinweise* ohne Spalte `Liga` (R1); kaputtes XML in einer Excel-Datei → Meldung „Datei nicht lesbar“ statt Absturz, in Datenbank und Spielplan (R2); ungültige `teams.toml` oder `schwellen.toml` → Meldung „Konfiguration ungültig“ beim Start (R3).
- **Claude** · Tempo: Spiele je Begegnung nur noch einmal in Zeilen umgewandelt (L1); Ligareferenzen in der Häufigkeit je Saison, Spieltag **und Stichtag** geteilt (L2). Häufigkeit vier Ligen 28,7 → 5,8 s, aktueller Spieltag (39 Begegnungen) 0,76 → 0,18 s. KPI-Ergebnisse eines Spieltags werden zwischengespeichert (L3), neu berechnet erst, wenn sich Datenbank, Spielplan, Schwellen, Ligen oder Teamliste ändern.
- **Claude** · Aufbau: Berechnung der Spieltags-KPIs aus der Oberfläche nach `app/core/results.py` (A11, Top Anomalien ruft nicht mehr den Liga-Bereich auf); Top Anomalien rechnet erst nach der Fehlerprüfung (R7); `League.matchdays` statt mehrfach `2 × (Teams − 1)` (A5); gemeinsame Prüfsumme `app/core/files.py` (A4); Meldungen „Statistik fehlt“ je Stufe auf 50 begrenzt wie alle anderen (R8).
- **Claude** · Aufräumen: alte Tabelle aus Etappe C/F samt CSS entfernt (A1), ungenutzte Funktionen und Doppelungen entfernt (A2, A3, A8), Importe in `state.py` (A7), veraltete Kommentare (A9), doppelte und veraltete Tests (A10), Formkurve nutzt die Konstante statt „5“ (A12). Nicht umgesetzt: R9 (`except Exception` um `st.page_link`), weil es sich ohne Streamlit nicht prüfen lässt.
- **Claude** · Prüfung: alle 8'808 Begegnungen und die Häufigkeit vor und nach dem Umbau verglichen, **vollständig identisch** (alle Werte, Texte, ids); Gegenrechnung weiter 0 Abweichungen; Seiten-HTML identisch; 31 neue Tests (`tests/test_h1.py`, Loader, Spielplan), 4 entfernt, lokal 279 bestanden. Protokoll `docs/tests/pruefprotokoll_h1.md`.
- **Claude** · Doku: `03_KPI_Regelwerk.md` v2.2 (Kommazahlen gelten als fehlend), `02_Datenbasis.md` (Prüfregeln), `05_Dashboard.md` v4.7 (6.3, 11), `01_Technisches_Setup.md` (Status, Architektur, Test-Befehl), `CLAUDE.md` v1.7.
- **Carsten** · H.1 eingespielt: Backup `backup/2026-11-08_1042_vor_H1` (Git `51e595b`), 287 Tests bestanden, 1 übersprungen; `/` 200, `/dashboard/` 401; Git `b5a7ea8`.

## 08.11.2026 – Etappe H eingespielt

- **Carsten** · Etappe H eingespielt: 260 Tests bestanden, 1 übersprungen; `/` 200, `/dashboard/` 401; Git `51e595b`. Test-Befehl dabei korrigiert (`tests` am Ende, `SI_DATA_DIR=/src/data`).
- **Claude** · Word-Dokument „KPI-Definitionen“ aus dem Regelwerk neu erzeugt (`Soccer_Intelligence_KPI-Definitionen_2026-11-08.docx` auf Carstens PC, nur Archiv; massgeblich bleibt die md-Datei).

## 08.11.2026 – Neue KPIs 05–13: Spezifikation, Rundgang, Testfälle bestätigt, Freigabe Etappe H

- **Carsten** · Spezifikation „KPI-Regelwerk KPI 05–13, Entwurf“ (Word): 5 Frontend-KPIs (05 Ecken, 06 Tore 1. HZ, 07 Tore 2. HZ, 08 Beide Teams treffen, 09 Schüsse aufs Tor) und 4 Simulations-KPIs nur im Backend (10/11 Angriff gegen Abwehr, 12 Offensivdruck, 13 Abschluss-Effizienz). Ziel: später Schwellen je Liga/KPI schärfen und Ergebniskontrolle („trifft die Anomalie ein?“).
- **Carsten / Claude** · Entscheidungen: Schwellen pro Liga und KPI einstellbar (`schwellen.toml`, Standard ±20/±35 %, kein eigener Tab); kompakte Tabelle mit Details per Aufklappen; einheitlich „Keine statistische Besonderheit“; Datenbasis mit Referenzspielen (KPI 05, 09); KPI 08 relative Abweichung, Text mit Liga-Wert; KPI 10/11 Spielwert = Summe der Richtungen (gleicher Massstab wie Ligareferenz); KPI 12 Ligawert pro Team und Spiel; KPI 13 Eigentore zählen mit.
- **Claude** · Probelauf 2025/26: neue KPIs schlagen mit ±20/±35 % in 14–41 % der Spiele an (KPI 02: 9–15 %), v. a. BTTS und Tore 1. HZ eher zu oft → Klärung im Simulations-Tab. Datenvollständigkeit Ecken/Schüsse aufs Tor: nur die dokumentierten Sonderfälle fehlen.
- **Claude** · `03_KPI_Regelwerk.md` v2.0 (Entwurf): Abschnitte 9 (KPI 05–09) und 10 (KPI 10–13), 2.2 Schwellen-Konfiguration, 2.4 Regel „−0,0 → 0,0“, 2.5 Datenbasis, 2.6 Top-Anomalien, 7 Übersicht, offene Punkte 12–14. `05_Dashboard.md` v4.5 (Entwurf): kompakte Tabelle (4.1), Anzeige der Schwellen (6.3), Bereich Simulation geplant (6.4). `01`: Etappen H und I.
- **Claude** · Testfälle KPI 05–09 (je 9: Standard, Anomalien in allen vier Ligen, Grenzwert genau +20,0 %, Aufsteiger vorläufig, Aufsteiger ohne Spiele, fehlender Wert Union – Bochum, Rundung −0,0) aus einer unabhängigen Berechnung; Excel-Datei zur Nachprüfung mit Formeln (45 von 45 Ergebnissen identisch).
- **Carsten / Claude** · Gemeinsamer Rundgang durch KPI 05–09 (je eine normale Partie und ein Aufsteiger am 1. Spieltag 2026/27). **KPI 05 bestätigt mit Änderung (Carsten):** Nur eigene Ecken zu zählen bevorzugt Top-Teams und verzerrt Spiele zweier starker Teams; ein Abstiegskandidat hat viele Ecken gegen sich. Neu zählen eigene **und** gegnerische Ecken, Hauptwert = Mittelwert (System wie KPI 02). **KPI 09 ebenso umgestellt** (eigene + zugelassene Schüsse aufs Tor). Beispiel Bayern – Stuttgart: KPI 05 bisher 13,2 (+35,4 %, stark), neu 10,8 (+10,3 %, keine).
- **Claude** · Folge der Umstellung: KPI 05 und 09 schlagen mit ±20/±35 % nur noch in 0,5–4 % der Spiele an (vorher 14–32 %); für eine Häufigkeit wie KPI 02 wären etwa ±12/±18 % nötig. **Carsten:** Schwellen werden später bearbeitet (Etappe I).
- **Claude** · `03_KPI_Regelwerk.md`: 9.1 und 9.5 neu (Formel, Begründung, Dashboard-Angaben), Übersicht 7, offener Punkt 12 aktualisiert. Testfälle KPI 05 und 09 neu berechnet; neue Testfälle T10 Bayern – Stuttgart, T11 Elversberg – Leverkusen, T12 Gladbach – Elversberg (KPI 05) sowie T10, T13 West Ham – Wolves (Rundung −0,0, bisher in T9 bei KPI 05) und T14 Paderborn – Freiburg (KPI 09). KPI 06–08: nur Zweck-Spalte von T5 und T9 angepasst, Werte unverändert. Excel-Nachprüfung neu (51 von 51 Ergebnissen identisch).
- **Carsten / Claude** · Rundgang KPI 06 (Newcastle – Liverpool, Hull – Man Utd, Coventry – Hull): Werte bestätigt. Aufsteiger mit 1 Spiel dürfen wie bei KPI 02–04 eine Anomalie zeigen (mit „vorläufig“). **Entscheidung Carsten:** KPI 06 und 07 mit **zwei Nachkommastellen** im Dashboard (Teamwerte, Ligareferenz, Hauptwert, Text); Abweichung weiter eine. Website: später (offener Punkt 15). Spielplan Premier League, 1. Spieltag (16.–20.08. statt gespielt 21.–24.08.): prüft Carsten.
- **Claude** · `03_KPI_Regelwerk.md` 2.3, 9.2, 9.3, Punkt 15; Testfälle KPI 06 und 07 mit zwei Nachkommastellen neu erzeugt, KPI 06 ergänzt um T15–T17; Excel-Nachprüfung neu (54 von 54 identisch).
- **Carsten / Claude** · Rundgang KPI 07 (Torino – AC Milan, Inter – Monza, Monza – Udinese): Werte bestätigt. **Claude** · Testfälle KPI 07 ergänzt um T18–T20; Excel-Nachprüfung neu (57 von 57 identisch).
- **Carsten / Claude** · Rundgang KPI 08 (Real Madrid – Real Sociedad, Atl. Madrid – Malaga, Getafe – Racing): Werte bestätigt. Frage Carsten zur Aussagekraft für Prognosen; Auswertung Claude über 6'182 Spiele: KPI 08 trennt nur um wenige Prozentpunkte (48 % gegen 63 % BTTS), Varianten „Angriff gegen Abwehr“ nicht besser. **Entscheidung Carsten:** KPI 08 bleibt; Prüfung der Varianten in Etappe I (offener Punkt 16); Ergebnisse als Stoff für spätere Blog-Beiträge. **Claude** · Testfälle KPI 08 ergänzt um T21–T22; Excel-Nachprüfung 59 von 59 identisch.
- **Carsten / Claude** · Rundgang KPI 09 (Freiburg – Werder Bremen, Mainz – Paderborn, Paderborn – Freiburg): Werte bestätigt. Frage Carsten, ob eigene Schüsse aussagekräftiger sind; Gegenprobe Claude über 6'689 Spiele: eigene + gegnerische sind für Spiel und Team leicht besser. **Entscheidung Carsten:** KPI 09 bleibt, keine Aufteilung in der Detailansicht. Datenprüfung: 47 von 8'728 Spielen mit mehr Toren als Schüssen aufs Tor (vermutlich Eigentore), kein Datenfehler. **Claude** · Testfälle KPI 09 ergänzt um T23–T24; Excel-Nachprüfung 61 von 61 identisch. Rundgang KPI 05–09 damit abgeschlossen.
- **Carsten** · **Freigabe Etappe H** mit Entscheidungen: (1) **alle KPIs mit zwei Nachkommastellen**, auch die Abweichung, Einstufung nach dem auf zwei Stellen gerundeten Wert (Nachvollziehbarkeit); (2) zuerst überall gleiche Schwellen, danach interner Tab zur Schwellen-Analyse je KPI und Liga und Feintuning; (3) kompaktere Liga-Tabelle; (4) Häufigkeit in Datenqualität wie vorgeschlagen; (5) **Top Anomalien über KPI 02–09** mit der bisherigen Rangfolge, Gewichtung für einen guten Mix je Spieltag später; (6) Tests wie vorgeschlagen; (7) Design-Vorschlag vor der Umsetzung; (8) md-Dateien aktualisieren. Ablauf: md-Dateien → Backup → Design-Vorschlag → Programmieren und Einspielen.
- **Claude** · Probelauf Top Anomalien 2025/26 (vier Ligen): bisherige Regel über KPI 02–09 → KPI 03 39 %, 08 27 %, 06 18 %, 04 10 %, 07 7 %, 02/05/09 nie; Varianten (max. 1 je KPI, Rang nach Seltenheit) als offener Punkt 17 festgehalten.
- **Claude** · Testfälle KPI 02–04 auf zwei Nachkommastellen umgestellt (JSON, Texte, Kontrollpunkte; 24 Testfälle neu nachgerechnet, **keine Einstufung ändert sich**); Testfälle KPI 05–09 neu erzeugt und als bestätigt markiert (T13 West Ham – Wolves zeigt jetzt −0,02 %; den Sonderfall −0,00 gibt es in den echten Daten nicht, er wird im Code mit einem Formattest geprüft). Excel-Nachprüfung mit zwei Nachkommastellen: 61 von 61 identisch.
- **Claude** · `03_KPI_Regelwerk.md` v2.1 (2.1–2.4, 2.6, 7, 8 mit Punkten 6, 9 erledigt und neuem Punkt 17, 9), `05_Dashboard.md` v4.6 (4.1, 5.1, 6.4, 7, 8, 15), `01_Technisches_Setup.md` (Status, Entscheidungen, Etappen H und I), `CLAUDE.md` v1.6.
- **Carsten** · Backup `backup/2026-11-08_0547_vor_Etappe_H` (Git `cc00dd9`). Design-Vorschlag abgenommen; KPI 03 zeigt in der kompakten Zeile die Abweichung zur 2,5-Marke (Prozent statt doppeltem Hauptwert).

## 08.11.2026 – Etappe H: KPI 05–09 (Version 0.9, Paket bereit)

- **Claude** · Rechenkern: KPI 05–09 (`app/core/kpis.py`, ein gemeinsamer Aufbau für alle fünf), zwei Nachkommastellen für alle Werte (auch Abweichung, −0,00 → 0,00), Spiele je Team und Referenzspiele nur noch einmal je Begegnung bestimmt. Neue Schwellen-Datei `app/config/schwellen.toml` mit `app/core/thresholds.py` (Standard ±20/±35 %, Abweichungen je Liga/KPI möglich, Vorrang Liga+KPI > KPI > Liga).
- **Claude** · Oberfläche: kompakte Liga-Tabelle mit Aufklappen (`views/kpi_table.py`, CSS in `components.py`), Top Anomalien über KPI 02–09 (`core/top.py`, bei Gleichstand kleinere KPI-Nummer), Bereich Datenqualität mit gültigen Schwellen und Häufigkeit für KPI 02–09.
- **Claude** · Tests: Testfälle KPI 02–04 mit zwei Nachkommastellen, 61 Testfälle KPI 05–09 (neue Referenz-Datenbank `tests/referenz/…_f37e36d3.xlsx`), Gegenrechnung auf KPI 05–09 erweitert, `test_thresholds.py`, Oberflächentests für die kompakte Tabelle. Lokal 252 bestanden. Vollvergleich aller 8'808 Begegnungen: 0 Abweichungen (`docs/tests/pruefprotokoll_etappe_h.md`).
- **Offen** · Einspielen (Anleitung `ANLEITUNG_ETAPPE_H.md`), Abnahme im Browser, Commit.

## 07.11.2026 – Etappe F: Vier Ligen

- **Carsten** · Etappe F eingespielt (171 Tests bestanden), Git `cc00dd9`.

- **Carsten** · Korrigierte Datenbank eingespielt (`f37e36d3…`): LaLiga 17.05.2026 (7 Spiele, K–M aus N–P), *Datenhinweise* ergänzt, id 9198 `Serie A`. Freigabe Etappe F („Bitte programmieren“).
- **Claude** · Serie A (`/dashboard/serie-a`) und LaLiga (`/dashboard/laliga`) aktiv (`app/config/ligen.toml`); Blattname `Serie A` im Code; alle vier Ligablätter sind Pflicht; Ausnahme für „Seria A“ bei der Prüfung „Liga ≠ Blattname“ entfernt; Kopfbereich der Top Anomalien kompakt in zwei Spalten (auf dem Handy untereinander). Version 0.8.
- **Claude** · Prüfung: unabhängige zweite KPI-Berechnung (`tests/gegenrechnung.py`), bestätigt an den Testfällen; Vergleich mit der App für alle 8'808 Begegnungen (alle Spiele der Datenbank + Spielplan, vier Ligen): **0 Abweichungen**. Plausibilität (Tore, Karten, Over 2,5 je Saison) und Häufigkeit der Anomalien geprüft. Protokoll: `docs/tests/pruefprotokoll_etappe_f.md`.
- **Claude** · Tests: `tests/test_gegenrechnung.py` (Gegenrechnung gegen Testfälle; App gegen Gegenrechnung für alle aktiven Ligen), Loader- und Konfigurationstests auf vier Ligen umgestellt, Seitentests für Serie A und LaLiga. 158 Tests lokal grün (ohne Oberflächentests).
- **Claude** · Doku: `01`, `02` (Pflichtblätter), `03` (offener Punkt 11 mit Ergebnis), `04` (Folge des Stichtags bei Zeiträumen), `05` (Kopfbereich), `CLAUDE.md`.

## 07.11.2026 – Vier Ligen beschlossen, Daten Serie A und LaLiga, Regel für verlegte Spiele

- **Carsten** · Gespräch mit Footiqo: fester Download-Link, kumulative Excel-Datei (alle Spiele ab 2020/21), Updates dienstags und donnerstags, dauerhafte Spiel-IDs. Offen u. a.: Spielplan, Spalte `Gameday`, Nutzungsrechte. Konzept `06_Datenlieferung.md` überarbeitet (Etappe G).
- **Carsten / Claude** · Daten Serie A und LaLiga aufbereitet (04.11.): Datum aus `matchDate`, Spieltage berechnet (Methode an Bundesliga/Premier League geprüft), leere Zusatzspalten entfernt; Serie A 2019/20 (10 Spiele) und Entscheidungsspiel Spezia – Verona gelöscht; Verona – Roma (id 9198) nachgetragen und in *Datenhinweise* dokumentiert. Details: `02_Datenbasis.md`, Abschnitt 4c.
- **Carsten** · LaLiga 2026/27 Spieltage 1–2 und Teil von 3 eingetragen; Blatt `Seria A` in `Serie A` umbenannt; Spielplan mit vier Blättern (`LaLiga` ohne Leerzeichen).
- **Carsten / Claude** · Auswertung verzerrter Spieltage 2022/23–2025/26 (ohne Corona): 2+ verlegte Spiele je Saison Bundesliga 0–1, Serie A 0–1, LaLiga 1–3, Premier League 1–5 (meist Supercup bzw. Pokal), unter 2 % der Spiele. **Entscheidung:** bestehende Logik bleibt; Pflegeregel „mehr als 3 Tage ausserhalb des Hauptzeitraums → Status `verschoben`“ (`04_Spielplan.md`, Abschnitt 6). Mehrheitsregel als Idee für später abgelegt.
- **Carsten** · Entscheidung: Dashboard wird auf vier Ligen erweitert (Etappe F), vor der Datenlieferung (Etappe G).
- **Claude** · Doku nachgeführt: `01` (Status, Entscheidungen, Etappen F/G, offene Punkte, Ideen), `02` (vier Ligen, Abschnitt 4c), `03` v1.3 (Ligareferenz für 38 Spieltage, offener Punkt 11 Schwellen), `04` (Blattnamen, Pflegeregel), `05` v4.4 (Bereiche Serie A und LaLiga, Navigation, Regel 4), `06` (Footiqo), `CLAUDE.md` v1.4.
- **Offen** · LaLiga 17.05.2026 korrigieren; *Datenhinweise* id 9198 `Liga` → `Serie A`; Spielplan LaLiga Spieltag 1 nach Pflegeregel anpassen.

## 02.11.2026 – Dokumentation nach Phase 1, Datenlieferung in Klärung *(Paket nicht eingespielt; Inhalt geht im Eintrag vom 07.11.2026 auf)*

- **Carsten** · Angebot eines Datenlieferanten erhalten (Excel per E-Mail dienstags und freitags, vier Ligen ab 2015/16, keine API; 49.99 € inkl. 4 Wochen, danach 9.99 € je 4 Wochen oder 99.99 € pro Jahr). Noch keine Entscheidung.
- **Carsten / Claude** · Reihenfolge festgehalten: zuerst Datenquelle klären (Etappe F), neue KPIs parallel möglich, danach öffentliche Website.
- **Claude** · Neu `docs/06_Datenlieferung.md` (Entwurf): Rückfragen an den Lieferanten, Grundsatz „wir holen ab“, Prüfschranke, Zusammenführen bei Teil- oder Volllieferung, Ergänzung von `Gameday` aus dem Spielplan, Vorgehen in Stufen.
- **Claude** · `01_Technisches_Setup.md` (Status, Entscheidungen, Umsetzungsplan, offene Punkte), `02_Datenbasis.md` (Saison 2026/27 wird ergänzt, Herkunft der Daten), `03_KPI_Regelwerk.md` (Punkt 8.7), `CLAUDE.md` v1.3 nachgeführt.
- **Offen** · Anmeldung im Browser unter `/dashboard` noch zu bestätigen; Name des bisherigen Datenanbieters ermitteln.

## 31.10.2026 (nachts) – Etappe E: Dashboard-Zugang

- **Carsten** · Etappe E eingespielt (152 Tests bestanden; `/` 200, `/robots.txt` 200, `/dashboard/` 401 ohne Passwort), Git `64a684b`.

- **Carsten** · Freigabe Etappe E: Platzhalterseite unter `/` (Variante b), Dashboard unter `/dashboard` mit Passwortschutz, Ziel vor allem: keine Aufnahme in Suchmaschinen. Ein gemeinsamer Zugang (Benutzername und Passwort nur in `.env`).
- **Claude** · `docker-compose.yml`: Dashboard-Router nur noch für `/dashboard`, Passwortabfrage (Traefik BasicAuth, Hash aus `.env`, Variable `SOCCER_DASHBOARD_AUTH`), Kopfzeile `X-Robots-Tag: noindex, nofollow`; Streamlit unter `/dashboard` (`STREAMLIT_SERVER_BASE_URL_PATH`). Fehlt der Eintrag in `.env`, startet Compose nicht.
- **Claude** · Neuer Container `soccer-placeholder` (nginx 1.27, nur lesend) mit `placeholder/index.html` und `robots.txt` (sperrt `/dashboard`). Keine externen Schriften oder Skripte.
- **Claude** · 6 neue Tests (`tests/test_deploy.py`): Pfad, Passwort-Middleware, noindex, keine Zugangsdaten in Git, Daten nur lesbar, Platzhalter vorhanden. Skript `tools/dashboard_passwort.sh` (Zugang setzen/ändern, Passwort verdeckt, nur Hash in `.env`, Abbruch ohne Änderung bei Fehlern). Doku: Architektur, Ordner, Compose, Ablauf „Dashboard-Zugang setzen“. Version 0.7.

## 31.10.2026 (nachts) – Etappe D: Top Anomalien

- **Carsten** · Etappe D eingespielt und abgenommen (145 Tests bestanden, 4 Karten wie erwartet), Git `1a1c527`.

- **Carsten** · Anpassungen nach Abnahme C eingespielt (Git `4c3be5c`). Die vier ergänzten Spielplan-Regeln (`04_Spielplan.md`) bestätigt.
- **ChatGPT** (mit Carsten) · Server-Update: Ubuntu-Pakete und Docker aktualisiert, Neustart erfolgreich, alle vier Anwendungen laufen.
- **Claude** · Auswahl der Top-Anomalien gemäss Regelwerk 2.6 / Briefing 5.1 (`app/core/top.py`): nur KPI 02 und 04, nur leicht/stark, ohne vorläufige Werte und ohne verschobene/abgesagte Spiele; stark vor leicht, dann grösste Abweichung, dann Datum, dann Reihenfolge im Spielplan; höchstens ein Eintrag je Begegnung, höchstens vier, kein Auffüllen.
- **Claude** · Startseite „Top Anomalien“ mit Karten (Rang, Liga, Spieltag, Begegnung, KPI, Hauptwert, Abweichung, Einstufung, Text) und Link zur Liga (`app/views/top_anomalien.py`). 13 neue Tests (`tests/test_top.py`).
- **Claude** · Spieltag-Pfeile grösser, Spieltagsfeld ohne Zeilenumbruch. Version 0.6.

## 31.10.2026 (abends) – Anpassungen nach Abnahme Etappe C (Paket vorbereitet)

- **Carsten** · Abnahme Etappe C: Zahlen FC Köln geprüft, „sieht gut aus“. Etappe C eingespielt als Git `8cb5f0f`.
- **Carsten / Claude** · Neue Datenbank (`6b84d8d2…`, mit Spieltag 1 2026/27) und Spielplan Version 2 (Spieltage 1–2) geprüft und aktiviert. Korrigiert: id 119365 Gelbe Karten (Leerzeichen → 2), PL-Spieltag 2 falsch nummeriert, BL-Spieltag 2 unvollständig. Spieltag 1 alt vs. neu nachgerechnet: 57 KPI-Werte, 0 Unterschiede.
- **Carsten** · Wünsche: (1) Abstand Navigation → Überschrift um 80 % verkleinern, (2) Navigation dunkelgrau mit weisser Schrift, aktiver Tab fett mit blauem Balken, (3) Spieltage mit Pfeilen wählbar, je Liga getrennt, nicht in die Zukunft, Auswahl in der Adresse (`?spieltag=1`), Top Anomalien immer aktueller Spieltag.
- **Claude** · Umgesetzt (`app/views/components.py`, `app/views/liga.py`, `app/core/matchday.py`). Briefing (`05_Dashboard.md`) Kapitel 3.2 und 14 angepasst.
- **Claude** · Tests: Referenz-Datenbank `6d68583c…` als Kopie unter `tests/referenz/`, damit die 32 KPI-Testfälle unabhängig vom aktuellen Datenstand laufen. Neue Tests für die Spieltag-Auswahl und dafür, dass spätere Spiele einen früheren Spieltag nicht verändern.
- **Claude** · `02_Datenbasis.md` und `04_Spielplan.md` auf den neuen Datenstand gebracht.
- **Carsten** · Entscheidung: Die md-Dateien sind ab sofort die einzige massgebliche Quelle, Word nur noch Archiv. **Claude** · Umgestellt in `03_KPI_Regelwerk.md` (v1.2), `05_Dashboard.md` (v4.3), `CLAUDE.md`, `01_Technisches_Setup.md`, `test_kpi04_gelbe_karten.md`; neu `word/README.md` (Archivhinweis).

## 31.10.2026 – Etappe C (Paket vorbereitet)

- **Carsten** · Etappe B abgenommen („Darstellung passt“), eingespielt als Git `ff4fbe8`.
- **Claude** · KPI 01–04 berechnet gemäss `03_KPI_Regelwerk.md` (`app/core/kpis.py`). Exakte Rechnung mit Brüchen, Rundung erst für die Anzeige (kaufmännisch, 4,35 → 4,4). Stichtag = „Datum von“ aus dem Spielplan.
- **Claude** · Alle JSON-Testfälle aus `docs/tests/` laufen als automatische Tests (32 Testfälle, dazu Kontrolle der verwendeten Spiel-IDs, Nachholspiel id 14680, fehlende Karten id 14421, 2-Tage-Regel, Grenzwerte ±20/±35 %): alle bestanden.
- **Claude** · Liga-Tabellen mit KPI-Spalten gemäss Briefing Kapitel 7–9: Formkurve als farbige Punkte, Anomalie-Punkte grau/gelb/rot, Datenbasis mit „V“ für vorläufig, Beschreibung gemäss Regelwerk, Legende unter der Tabelle.
- **Claude** · Datenqualität → Häufigkeit der Anomalien (Briefing 6.3) für die letzte abgeschlossene Saison. Ergebnis 2025/26: KPI 03 Bundesliga 59,5 % Anomalien (Premier League 19,9 %), KPI 02 und 04 zwischen 8,5 % und 27,1 %.
- **Carsten** · Problem gemeldet: Tabelle liess sich nicht nach rechts scrollen. **Claude** · Ursache: Die Scrollbar lag am unteren Tabellenende ausserhalb des sichtbaren Bereichs. Lösung: Tabelle in eigenem Rahmen (max. 72 % der Fensterhöhe) mit immer sichtbarer, breiterer Scrollbar; Kopfzeilen bleiben oben, # und Spiel links fixiert.
- **Claude** · Offene KPI-Punkte umgesetzt wie in den Testfällen angenommen (Regelwerk 8): KPI 03 bei genau 0,0 % nur Überschrift ohne Satz (Punkt 2); Teamabweichungen und Hauptwert mit einer Nachkommastelle (Punkte 6, 9); Aufsteiger-Spiele zeigen Gegnerwert und Ligareferenz, Hauptwert/Abweichung/Anomalie als „–“ (Punkt 10).

## 31.10.2026 – Etappe B (Paket vorbereitet)

- **Claude** · Spielplan einlesen und prüfen (`app/core/fixtures.py`), aktueller Spieltag je Liga (`app/core/matchday.py`), Konfiguration der Ligen und Teamliste (`app/config/ligen.toml`, `app/config/teams.toml`).
- **Claude** · Navigation als Tabs oben: Top Anomalien (Startbereich, Inhalt folgt in Etappe D) · Bundesliga · Premier League · Datenqualität. Die Seite „Übersicht“ entfällt, ihr Inhalt steht jetzt unter Datenqualität → Datenbank.
- **Claude** · Liga-Bereiche zeigen die Begegnungen des aktuellen Spieltags in der Tabelle mit fixierten Spalten # und Spiel (KPI-Spalten folgen in Etappe C). Kopfbereich gemäss Briefing 3.2.
- **Claude** · Datenqualität mit drei Reitern: Datenbank, Spielplan und Spieltage (Übersicht mit Status beendet/aktuell/kommend), Häufigkeit der Anomalien (folgt).
- **Claude** · Zeitzone für „heute“ auf Europe/Zurich korrigiert (vorher Europe/Berlin).
- **Claude** · Tests: 72 (davon 4 Seiten-Tests, die nur auf dem Server mit Streamlit laufen). Tests mit echten Dateien prüfen genaue Werte nur für den bekannten Dateistand (SHA-256), bei neueren Dateien nur noch „keine Fehler“.
- **Claude** · Ergänzte Spielplan-Regeln (bitte bestätigen, Details `04_Spielplan.md`): fehlendes Blatt einer aktiven Liga = Fehler; leeres Blatt einer aktiven Liga = Warnung; Team ohne Ligaspiele in Saison und Vorsaison = Hinweis; Spieltag, dessen Spiele alle verschoben/abgesagt sind, gilt als beendet.
- **Claude** · Doku: `01_Technisches_Setup.md`, `02_Datenbasis.md`, `04_Spielplan.md` auf den Stand nach Etappe A gebracht.

## 31.10.2026 – Etappe A eingespielt

- **Carsten** · Neue Datenbank (58 Spalten, SHA-256 6d68583c…) und Spielplan.xlsx nach data/ übernommen; alte Datenbank gesichert in backup/…_alt_57Spalten.xlsx.
- **Carsten / Claude** · Git eingerichtet (30.10.2026), privates Repository Carsten1982/soccer-intelligence auf GitHub.
- **Carsten / Claude** · Paket Schritt 1 eingespielt: 26 Tests bestanden, nur football-dashboard neu gebaut. App zeigt Übersicht und Datenqualität: 0 Fehler, 2 Warnungen (id 11344), 17 Hinweise.

## 30.10.2026 (abends) – Dokumentation bereinigt

- **Claude** · Neue Datei `docs/05_Dashboard.md`, erzeugt aus dem Dashboard-Briefing v4.2 (Word). Damit liegen alle Vorgaben für Claude Code als md im Projekt. Massgeblich bleibt das Word-Dokument. Verweise in `CLAUDE.md` und `01_Technisches_Setup.md` angepasst.

- **Claude** · Neue Datenbank geprüft (58 Spalten mit `Gameday`). Zwei überschriebene Zellen in der Premier League korrigiert: id 5393 `Gameday` „bitte“ → 4, id 99466 `FT Home Goals` „Ergebnisse stimmen.“ → 2. Neue SHA-256 `6d68583c2e66616e92c1bf3e8a8611b4b517bcf4c0a7a91c68101ea26a2284e2`. Details: `02_Datenbasis.md`, Abschnitt 4b.
- **Claude** · Alle erwarteten Werte der Testfälle KPI 01–04 mit der korrigierten Datenbank nachgerechnet: 144 Prüfwerte, 0 Abweichungen. SHA-256 in allen Testfällen aktualisiert.
- **Carsten / Claude** · Festgelegt: Es gibt nur noch ein KPI-Regelwerk, `docs/03_KPI_Regelwerk.md` (v1.1). `03_KPI_Grundregeln.md` und `docs/kpis/` gelöscht. Die Auswahl der Top-Anomalien wurde als Abschnitt 2.6 übernommen.
- **Claude** · `03_KPI_Regelwerk.md` v1.1: Stichtag = `Datum von`; Reihenfolge bei fehlenden Werten; Sortierung; Rundung mit Dezimalarithmetik; Vorzeichen im Text „Keine Anomalie“; Spalten AC/AD für KPI 04; offene Punkte 1, 3, 8 erledigt, 9 und 10 neu.
- **Claude** · Testfall KPI 02, PL-1: Text auf „+7,0 %“ angepasst (Vorzeichenregel). Annahmen in den Testfällen KPI 02–04 als geklärt markiert.
- **Claude** · Word „Definition der Dashboard-KPIs“: Änderungen mit Änderungsverfolgung (Stichtag, Rundung, Vorzeichen, Hinweis KPI 02 Fall A, Platzhalter KPI 03, „2,5“). Mit der Annahme gelten die Punkte als erledigt.
- **Claude** · Dashboard-Briefing v4.2 (Änderungsverfolgung): Verweis auf `03_KPI_Regelwerk.md`, „Datum von/bis“ in Kapitel 4.4, Abschnittsnummern des Regelwerks, Testfälle als vorhanden markiert.
- **Claude** · `CLAUDE.md` neu: Passwortschutz statt „öffentlich ohne Login“, Etappen A–E, richtige Dateinamen, keine Logos, Top Anomalien und Datenqualität.
- **Claude** · `01_Technisches_Setup.md`, `02_Datenbasis.md`, `04_Spielplan.md` an die Änderungen angepasst. Doppelte Dateien `_1` aufgelöst: es gilt jeweils die neue Fassung.
- **Claude** · Code-Paket Schritt 1 an 58 Spalten angepasst: `Gameday` als Pflicht-Zahlenspalte, neue Prüfung der Spieltage (Bereich, Anzahl Spiele, Team doppelt). 26 Tests, alle bestanden. Die unkorrigierte Datei wird korrekt mit 2 Fehlern abgelehnt.

## 30.10.2026

- **Carsten** · `Spielplan.xlsx` im neuen Format geliefert (Spieltag 1, 2026/27). **Claude** · geprüft: keine Fehler. `04_Spielplan.md` Abschnitt 7 und Umsetzungsplan in `01_Technisches_Setup.md` aktualisiert.
- **Carsten** · Entscheidung: Spielplan mit zwei Datumsspalten „Datum von“ / „Datum bis“ statt eines Datums pro Spiel. Stichtag für KPIs = „Datum von“. `04_Spielplan.md` angepasst (Claude).
- **Claude** · Gesamtprüfung der Dokumentation: Umsetzungsplan in `01_Technisches_Setup.md` auf Etappen A–E umgestellt, Abschnitt 6 in `02_Datenbasis.md` aktualisiert, offene Punkte „Gameday“ und doppelte KPI-Datei eingetragen.
- **Carsten** · Entscheidung: Dashboard unter `/dashboard` mit Passwortschutz, Platzhalterseite bleibt unter `/`. Ersetzt die Entscheidung vom 25.10.2026 („öffentlich ohne Login“).
- **Claude** · `01_Technisches_Setup.md` angepasst (Statusübersicht, Entscheidungen, geplantes Routing, Schutzregel 8, Umsetzungsplan). Am Server wurde nichts geändert.
- **Carsten** · Entscheidung: Spielplan mit einem Datum pro Spiel und Spalte „Saison“. Aktueller Spieltag pro Liga gemäss Regel „nächster nicht beendeter Spieltag, sonst letzter der Datei“.
- **Claude** · KPI-Regelwerk als md erzeugt aus Word (Arbeitsstand 30.10.2026): `03_KPI_Grundregeln.md` und `kpis/KPI_01…04` (am Abend durch `03_KPI_Regelwerk.md` ersetzt, siehe oben).
- **Carsten** · Entscheidung: 2-Tage-Regel statt 3-Tage-Regel, gilt nur für Teamwerte.
- **Carsten** · Entscheidung: keine Vereinslogos (rechtliche Gründe). In `01_Technisches_Setup.md` nachgetragen.
- **Claude** · Neue Datei `04_Spielplan.md` (Aufbau, aktueller Spieltag, Prüfregeln, Stand der hochgeladenen Datei). Abschnitt 7 in `02_Datenbasis.md` verweist jetzt darauf.

## 28./29.10.2026

- **Carsten / ChatGPT** · Spalte `Gameday` in der Datenbank ergänzt. Ligareferenz = letzte 20 Spieltage laut `Gameday`.
- **Carsten / ChatGPT** · Testfälle KPI 01–04 erstellt und bestätigt (Spieltag 1 2026/27 am 28.10., Spieltag 3 2025/26 am 29.10.).
- **ChatGPT** · `03_KPI_Regelwerk.md` und `CLAUDE.md` erstellt.

## 25.10.2026 – Initiale Dokumentation

Ausgangsstand des Projekts: siehe `01_Technisches_Setup.md` und `02_Datenbasis.md`.
Ab dem Einspielen von Schritt 1 wird jede Änderung hier eingetragen.
