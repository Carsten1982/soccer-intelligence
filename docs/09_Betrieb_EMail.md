# Soccer Intelligence – E-Mail, Alarme und Überwachung (Spezifikation)

**Version 0.4** · Stand 20.11.2026 (v0.4: umgesetzt mit 0.23, Abschnitt 10; v0.3: F5 und F6 bestätigt, Testmails nach jedem Release M9; v0.2: Entscheide F1–F7) · **Status: freigegeben von Carsten am 20.11.2026** · Umsetzung mit Version 0.23

Diese Datei ist die einzige Stelle für den Mailversand, die Alarme, die wöchentliche Statusmail, die
Server-Überwachung, die Laufzeiten (Abos, Domain, Postfach) und den Versand des Kontaktformulars. Grundlage: Entscheide
Carsten vom 20.11.2026 (Zuschnitt 0.22/0.23/0.24, Postfächer, Alarmliste, Statusmail, Spamschutz).

---

## 1. Entscheide (Carsten 20.11.2026)

| Nr. | Thema | Entscheid |
|---|---|---|
| M1 | Postfächer | Bei Hostinger: **ein Postfach** `info@soccer-intelligence.com` (allgemeine Mails, Kontaktformular, Impressum) und `alert@soccer-intelligence.com` als **Alias** darauf (Alarme). Postfach gültig bis 20.11.2028 (Carsten 20.11.2026). |
| M2 | Was kommt per Mail | **Nur Alarme** und **eine Statusmail pro Woche** (Beweis, dass alles läuft). Keine tägliche Sammelmail. |
| M3 | Daten-Alarme (sofort) | Import fehlgeschlagen · API-Kontingent fast aufgebraucht · Schnappschuss fehlt · Datei-Prüfung gescheitert (Website zeigt „Daten werden geprüft“). |
| M4 | Server-Alarme (Warnung / Kritisch) | Festplatte über 85 % / über 95 % · Arbeitsspeicher über 90 % für 15 Minuten / über 95 % für 5 Minuten · CPU über 90 % für 30 Minuten / – · Docker-Container mehr als 3 Neustarts in 10 Minuten / länger als 5 Minuten nicht verfügbar. |
| M5 | Häufigkeit | Je Alarmart höchstens eine Mail pro Stunde; ist das Problem behoben, eine Mail „Behoben“. |
| M6 | Kontaktformular | Versand per Mail, keine Speicherung (Beschluss 8, 19.11.2026). Spamschutz: Rechenaufgabe, verstecktes Feld, höchstens 3 Nachrichten pro Stunde je Absender – reicht für den Anfang. |
| M7 | Laufzeiten | Im Dashboard verfolgen: API-Football-Abo (aus der API), Domain (bis 23.10.2027, automatische Verlängerung an), Postfach (bis 20.11.2028). |
| M9 | Testmails nach jedem Release | Wunsch Carsten 20.11.2026: Nach jedem Einspielen geht über **jeden** Versandweg eine Testmail (Abschnitt 2.1). |
| M8 | Weiterleitung | Das Postfach leitet an die private Adresse von Carsten weiter, also auch alles, was an den Alias `alert@` geht (eingerichtet bei Hostinger; die Adresse steht nur dort, nie im Programm oder in `.env`). |

## 2. Mailversand (Technik)

- **Eine Anmeldung:** Versand immer über das Postfach `info@` (SMTP von Hostinger mit SSL, `smtp.hostinger.com`,
  Port 465). Ein Alias hat kein eigenes Login; ob Hostinger einen Alias als Absender erlaubt, ist nicht sicher –
  darum ist der Absender immer `info@`, mit eigenem Namen je Zweck: „Soccer Intelligence Alarm“ bzw. „Soccer
  Intelligence Kontakt“ (Rückfrage Carsten 20.11.2026).
- **Empfänger:** Alarme und Statusmail **an den Alias `alert@`**, Kontaktformular an `info@`; beides landet im Postfach,
  das an die private Adresse weiterleitet (M8). Alarme bleiben am Empfänger `alert@` und am Absendernamen erkennbar und
  lassen sich filtern. Die private Adresse steht nirgends im Programm, auch nicht in `.env`.
- **Zugangsdaten nur in `.env`** auf dem Server (nie in Git, Code, Logs oder Chat):
  `SI_SMTP_HOST`, `SI_SMTP_PORT`, `SI_SMTP_USER`, `SI_SMTP_PASSWORT`, dazu die Empfänger `SI_ALARM_AN` und
  `SI_KONTAKT_AN` (Standard `alert@` bzw. `info@`). Eintragen
  mit dem Skript `tools/mail_einrichten.sh` (Passwort wird nicht angezeigt, vorher Kopie von `.env` nach `backup/`;
  Ablauf in `01`, Abschnitt 6.6).
- **Fehlt die Konfiguration**, wird nichts versendet; das Dashboard zeigt „Mailversand nicht eingerichtet“, die Website
  zeigt beim Kontaktformular den heutigen Hinweis (Versand gesperrt).
- **Scheitert der Versand** (Server nicht erreichbar, Passwort falsch): Eintrag im Ereignisprotokoll, Hinweis im
  Dashboard, neuer Versuch beim nächsten Anlass. Eine fehlende Statusmail am Montag ist das Zeichen, dass der Versand
  selbst gestört ist.
- **Testmail von Hand:** `docker exec soccer-import python -m betrieb.mail --test alert` (bzw. `info` im Container
  `soccer-vorschau`, `python3 tools/ueberwachen.py --test` auf dem Server).

### 2.1 Integrierter Test nach jedem Release (M9)

Das Einspiel-Skript schickt nach dem Neustart (Schritt 5) über **alle drei Versandwege** je eine Testmail und meldet
das Ergebnis; in Schritt 6 fragt es, ob alle drei angekommen sind:

| Weg | Empfänger | Prüft |
|---|---|---|
| Container `soccer-import` | an `alert@` | Alarme und Statusmail (Zugangsdaten im Container) |
| Container `soccer-vorschau` | an `info@` | Kontaktformular (Zugangsdaten im Container) |
| Prüfskript auf dem Server | an `alert@` | Server-Alarme (Zugangsdaten aus `.env`, ohne Container) |

Betreff: `[Soccer Intelligence] Test nach Release <Version> (<Git>) – <Weg>`. Eine gescheiterte Testmail stoppt das
Einspielen nicht (die Website läuft trotzdem), wird aber deutlich gemeldet und ins Ereignisprotokoll geschrieben. Ist
der Mailversand noch nicht eingerichtet, sagt das Skript das und schickt nichts.
- Mails sind einfacher Text, Deutsch (Schweizer Schreibweise wie das Dashboard), Betreff mit Stufe:
  `[Soccer Intelligence] KRITISCH: …`, `WARNUNG: …`, `BEHOBEN: …`, `Wochenstatus KW 48`.
  Jede Alarm-Mail nennt: was, seit wann, betroffene Werte, was zu tun ist (Reiter im Dashboard oder Befehl).

## 3. Alarme

### 3.1 Daten-Alarme (Container `soccer-import`)

| Alarm | Auslöser | Stufe |
|---|---|---|
| Import fehlgeschlagen | Kontrolllauf fehlgeschlagen, oder ein Lauf nach dem Spiel ist auch nach den 2 Wiederholungen fehlgeschlagen | Kritisch |
| API-Kontingent | 80 % der eigenen Tagesgrenze (400 von 500) verbraucht → Warnung; Grenze erreicht oder Rest laut API unter 10 % → Kritisch | Warnung / Kritisch |
| Schnappschuss fehlt | Schnappschuss-Lauf mit Fehler oder seit über 2 Stunden nicht gelaufen, oder ein Spiel hat angepfiffen, ohne dass sein Schnappschuss besteht (`07`, 4.9) | Kritisch |
| Datei-Prüfung gescheitert | Die gültigen Dateien in `data/` haben Fehler der Prüfregeln (dieselbe Prüfung, nach der die Website „Daten werden geprüft“ zeigt). Geprüft beim stündlichen Schnappschuss-Lauf und nach jedem Tausch | Kritisch |
| Fassung wartet auf Freigabe *(Frage F4)* | Eine Fassung mit Fehlern oder neuen Warnungen wartet im Reiter (`06`, 10.2, Regel 3) | Warnung |
| Entscheid offen *(Frage F4)* | Ein Spiel wird zurückgehalten und wartet auf den Entscheid (`06`, 10.2, Regel 4). Seit 0.48 stoppt ein Eintrag ohne lesbare Spiel-ID die Prüfung nicht mehr; ein offener Punkt ohne ID bleibt gemeldet | Warnung |
| Statistik fehlt dauerhaft | Ein Spiel hat 7 Tage nach dem Spiel noch fehlende Werte (`06`, Abschnitt 10) | Warnung |
| Laufzeit endet | Ohne automatische Verlängerung (API-Abo): 30 Tage vorher Warnung, 7 Tage vorher Kritisch. Mit automatischer Verlängerung (VPS, Domain, Postfach): 14 Tage vorher Warnung „Bitte prüfen, ob verlängert wurde, und das neue Datum in `laufzeiten.toml` nachtragen“ (die Datei kennt eine Verlängerung nicht von selbst) | Warnung / Kritisch |
| Besuchermonitoring: Abruf gescheitert *(seit 0.33)* | Der tägliche Abruf aus Google Analytics scheitert, und die letzten gültigen Werte sind älter als ein Tag (oder es gibt noch keine). Der Text nennt die Ursache (`08`, 13.3; Prüfung `01`, 6.8) | Warnung |

### 3.2 Server-Alarme (Prüfskript auf dem Server)

| Alarm | Warnung | Kritisch | Gemessen |
|---|---|---|---|
| Festplatte | über 85 % belegt | über 95 % belegt | Partition mit `/docker/football-dashboard/` |
| Arbeitsspeicher | über 90 % während 15 Minuten | über 95 % während 5 Minuten | verfügbarer Speicher (`MemAvailable`) |
| CPU | über 90 % während 30 Minuten | – | Auslastung aller Kerne |
| Container | mehr als 3 Neustarts in 10 Minuten | länger als 5 Minuten nicht verfügbar (gestoppt oder „unhealthy“) | `football-dashboard`, `soccer-import`, `soccer-vorschau`, `soccer-website` (seit 0.27 statt `soccer-placeholder`; solange `soccer-website` noch nie angelegt wurde, wird er ausgelassen) |
| Website erreichbar | – | länger als 5 Minuten nicht erreichbar: seit 0.27 `/de/` oder `/sitemap.xml` nicht 200 (vorher und bis zum Livegang-Befehl: `/` nicht 200), `/dashboard/` nicht 200, `/vorschau/` nicht 200/401 | Abruf von aussen über Traefik (deckt auch einen Ausfall von Traefik ab, ohne ihn anzufassen) |
| Neustart steht aus *(seit 0.38)* | Ubuntu verlangt seit mindestens 14 Tagen einen Neustart (`/var/run/reboot-required`); vorher nur Anzeige im Dashboard und in der Statusmail (`01`, 6.9) | – | Änderungszeit der Datei |
| Import-Dienst lebt | – | `soccer-import` meldet sich seit über 30 Minuten nicht (Lebenszeichen-Datei; 30 statt 15, weil ein langer Kontrolllauf es nicht erneuert) | Datei `import/lebenszeichen` |

- **Technik:** Skript `tools/ueberwachen.sh` im Projektordner, läuft **jede Minute** über den Zeitplan des Servers
  (`cron`, einmaliger Eintrag – Frage F1). Es liest nur: `/proc`, `df`, `docker inspect` unserer vier Container, einen
  Abruf der eigenen Adressen. Es startet, stoppt oder ändert nichts (Schutzregeln `01`, Abschnitt 5).
- Das Skript verschickt seine Alarme **selbst** (mit `curl` über SMTP, Zugangsdaten aus `.env`), damit eine Meldung
  auch dann kommt, wenn gerade der Container `soccer-import` ausgefallen ist.
- **Seit 0.38:** alle Zeiten in Schweizer Zeit (der Server läuft in UTC). Einmal pro Stunde liest es zusätzlich die
  bereitliegenden Updates (davon Sicherheit, `apt-check`), „Neustart nötig“ seit, Livepatch (`pro status`) und den Start
  des Servers. Ein zweiter Aufruf `--neustart-wenn-noetig` (Dienstag 02:30) startet den Server nur neu, wenn Ubuntu es
  verlangt und kein Einspielen läuft oder offen ist (`01`, 6.9; Ergebnis in `import/neustart.json`).
- Es schreibt seine letzten Messwerte nach `import/server.json` (Dashboard und Statusmail lesen sie) und seinen Zustand
  (seit wann über der Schwelle, letzte Mail je Alarm) nach `import/ueberwachung.json`.

### 3.3 Häufigkeit und „Behoben“ (M5)

- Je Alarmart (z. B. „Festplatte“, „Container soccer-vorschau“) **höchstens eine Mail pro Stunde**.
- Steigt die Stufe (Warnung → Kritisch), geht sofort eine Mail, auch innerhalb der Stunde. Scheitert sie, wird sie
  nachgeholt (seit 0.47; vorher kam erst die Erinnerung nach 24 Stunden).
- **Erinnerung** alle 24 Stunden, solange ein Alarm besteht.
- **Höchstens 3 Mails je Alarm, egal was sonst passiert** (F5, Carsten 20.11.2026): Meldung, höhere Stufe,
  Erinnerung und „Behoben“ zählen zusammen. Danach steht der Alarm nur noch im Dashboard und in der Statusmail.
  Endet ein Alarm und tritt später neu auf, ist das ein neuer Alarm.
- Ist das Problem behoben, eine Mail **„BEHOBEN: …“** mit Dauer (sofern die 3 Mails nicht aufgebraucht sind). Scheitert
  sie, wird sie bei den nächsten Prüfungen nachgeholt, höchstens 7 Tage lang; kommt der Alarm vorher wieder, entfällt sie
  (seit 0.47; vorher ging die Entwarnung verloren).
- Nach einem gescheiterten Versand wartet jede weitere Alarm-Mail 15 Minuten (nicht jede Minute ein neuer Versuch).
- Alle Alarme und Mails stehen im Ereignisprotokoll (`import/ereignisse.jsonl`) und im Reiter Datenimport/API
  (Block „Alarme“: offene Alarme, letzte 14 Tage).

## 4. Wöchentliche Statusmail (M2)

**Jeden Montag um 06:00** (F7) von `soccer-import` an `alert@`, Betreff `[Soccer Intelligence] Wochenstatus KW 48`.
Läuft der Import-Dienst am Montag nicht (Neustart, abgebrochenes Einspielen), geht die Mail seit 0.48 bei der nächsten
Gelegenheit in derselben Woche, einmal je Kalenderwoche (vorher fiel sie für diese Woche aus).

1. **Gesamturteil** in der ersten Zeile: „Alles in Ordnung“ oder „n offene Alarme“.
2. **Läufe der Woche:** Anzahl je Anlass (Kontrolllauf, nach dem Spiel, Wiederholung), davon übernommen, wartend,
   fehlgeschlagen; geschriebene Spiele, Korrekturen, offene Spiele mit fehlenden Werten.
3. **Alarme der Woche:** je Alarm Stufe, Beginn, Ende bzw. „offen“.
4. **Server:** Festplatte, Arbeitsspeicher, CPU (aktuell und Höchstwert der Woche), Neustarts der Container; seit 0.38
   Updates (bereit, davon Sicherheit), „Neustart nötig seit“, Livepatch, letzter bedingter Neustart.
5. **Backups:** Anzahl und Grösse, ältestes und neuestes, letzte Monatssicherung.
6. **Laufzeiten:** API-Abo, Domain, Postfach mit Datum und Resttagen.
7. **Hinweise:** Vereine ohne Anzeigenamen der Website, offene Entscheide.
8. **Am ersten Montag im Monat:** Erinnerung, die Monatssicherung auf den Laptop zu laden (Befehl aus `01`, 6.5).
9. **Website** (seit 0.27, Livegang; Wunsch Carsten 25.11.2026: Sitemap einmal pro Woche prüfen): „Website und Sitemap
   erreichbar: n Seiten in m Teil-Sitemaps.“ bzw. „Sitemap nicht erreichbar (…)“. Abruf von `/sitemap.xml` und allen
   Teilen über die Domain.
10. **SEO-Agent** (seit 0.40, `10_SEO_Agent.md`, Abschnitt 9): Qualitätsscore mit Einstufung und Veränderung zur
    Vorwoche, Zusammenfassung der Prüfungen (Fehler, Warnungen, Bestanden, nicht geprüft), fehlgeschlagene Läufe mit
    Meldung, sonst „Alle Läufe in Ordnung“. **Kein Alarm-Mail** für den SEO-Agenten (Entscheid A20); ein
    fehlgeschlagener Lauf steht zusätzlich rot im Reiter „Datenimport/API“.

### 4.1 Kennzahlen für den Showcase (seit 0.30)

Für das Dashboard „Datenmonitoring“ des Showcase (`08_Website.md`, Abschnitt 12) schreibt das Backend drei kleine
Dateien nach `import/` (die Website liest sie nur):
- `kennzahlen.json` – Import-Dienst (`betrieb/kennzahlen.py`), einmal am Tag und nach jeder neuen Fassung der
  Datenbank: Ergebnis der Datenprüfung (Fehler, Warnungen, Hinweise) als Verlauf (60 Tage) und Backups (Anzahl, neueste).
- `server.json` – Prüfskript (`tools/ueberwachen.py`), jede Minute; zusätzlich `verfuegbarkeit`: je Tag
  [Prüfungen, davon Startseite erreichbar], 35 Tage.
- `release.json` – Einspiel-Skript nach den Tests: Version, Anzahl Testfälle (bestanden + übersprungen + abgewählt).

### 4.2 Prognose-Controlling für den Showcase (seit 0.46)

Für die Showcase-Seite „Prognose-Controlling“ (`08_Website.md`, Abschnitt 14; Regeln im KPI-Regelwerk, Abschnitt 11.6)
schreibt der Import-Dienst `import/prognose.json` (`betrieb/prognose.py`). Die Website liest die Datei nur.
- **Wann:** Der Import-Dienst prüft jede Minute (`betrieb_pruefen`), ob sich Datenbank, Schwellendatei oder Ligendatei
  geändert haben (Dateistand wie beim Seitenspeicher) oder die Fassung der Datei neu ist. Nur dann rechnet er neu, also
  praktisch nach jeder neuen Fassung der Datenbank (nach jedem Spiel) und nach einer neuen Schwellendatei.
- **Wie:** als eigener Prozess (`python -m betrieb.prognose`, wie `lastmod`), nie zwei gleichzeitig; der Dienst wartet
  nicht. Gemessen mit der Referenz-Datenbank (31.12.2026, lokal): 9,3 s und höchstens 174 MB Speicher für alle vier Ligen.
- **Inhalt:** nur Zahlen (je Signal-Zeile Vorjahre je Saison, Durchschnitt, schwächstes und bestes Vorjahr, laufende
  Saison, Spanne, Abweichung, Status, Verlauf je Spieltag, bei Handlungsbedarf der Vorschlag nach R2), dazu „kein
  Signal“, Summen, Stufen, Zeit der Berechnung und Datenstand je Liga. Keine Texte, keine Namen von Dateien oder Servern.
- **Fehler:** Die Datei behält den letzten Stand; dazu `fehler` mit Zeit und Art des Fehlers (ohne Text). Die Seite zeigt
  dann den letzten Stand mit dem Hinweis „Die letzte Berechnung … ist fehlgeschlagen“. Neuer Versuch frühestens nach
  einer Stunde (oder sofort bei neuem Dateistand). Seit 0.47 auch, wenn der Prozess hart beendet wird (z. B. Speicher
  voll) und selbst keinen Fehler schreiben kann: Dann trägt der Dienst den Fehler mit der Startzeit ein. **Kein Alarm-Mail** (Showcase, wie der SEO-Agent); Fehlerausgabe im
  Protokoll von `soccer-import`. Eine Datenbank mit Fehlern der Datenprüfung wird nicht ausgewertet.
- **Abschalten:** `SI_PROGNOSE=0` (Tests setzen das immer, wie `SI_SEO_AGENT=0`).

## 5. Laufzeiten (M7)

- Datei `app/config/laufzeiten.toml` (keine Geheimnisse, Änderung über Git): je Eintrag Name, Ablaufdatum,
  automatische Verlängerung ja/nein. Einträge (Carsten 20.11.2026, alle mit automatischer Verlängerung): **VPS KVM 1
  bis 22.06.2027** (frühester Ablauf, auf ihm läuft alles), Domain `soccer-intelligence.com` bis 23.10.2027,
  E-Mail-Postfach bis 20.11.2028. Das API-Abo kommt wie heute aus der API.
- Das Datum steht ohne Anführungszeichen (`bis = 2027-06-22`). Seit 0.48 wird auch ein Datum in Anführungszeichen
  gelesen; ein Eintrag ohne lesbaren Namen oder Datum wird übersprungen und im Protokoll von `soccer-import` gemeldet
  (vorher stoppte er Daten-Alarme, Statusmail und den Block im Dashboard).
- Dashboard, Reiter Datenimport/API: Block **„Laufzeiten“** neben der Statusleiste: Datum, Resttage, Farbe (grün,
  ab 30 Tagen gelb, ab 7 Tagen oder abgelaufen rot).
- Alarme nach 3.1, Zeile in der Statusmail.

## 6. Kontaktformular (Website, M6)

- Das Formular besteht seit 0.21 (`vorlagen/inhalt/kontakt.*.html`): Name (optional), E-Mail, Nachricht, Einwilligung
  Datenschutz, Sicherheitsfrage, verstecktes Feld. Ab 0.23 ist der Knopf „Senden“ aktiv, sobald die Zugangsdaten
  für `info@` in `.env` stehen.
- **Prüfung auf dem Server** (ohne JavaScript nutzbar): Pflichtfelder, gültige E-Mail-Adresse, Nachricht 10 bis 5'000
  Zeichen, Name höchstens 100 Zeichen, Einwilligung gesetzt, Sicherheitsfrage richtig, verstecktes Feld leer. Bei
  Fehlern bleibt die Eingabe stehen, die Fehler stehen je Feld (Texte Abschnitt 6.1).
- **Sicherheitsfrage:** zufällig aus 10 einfachen Rechenaufgaben (z. B. „Was ergibt 4 + 3?“). Als Antwort zählen nur
  Ziffern (seit 0.48: „4²“ oder hochgestellte Ziffern ergeben den Feldhinweis statt einer Fehlerseite); welche gestellt wurde,
  steht in einem versteckten Feld mit Prüfsumme (das Geheimnis entsteht beim Start des Dienstes, die Aufgabe gilt
  2 Stunden – keine Konfiguration nötig), damit niemand die Antwort mitschicken kann.
- **Anfragebremse:** höchstens 3 gesendete Nachrichten pro Stunde je Absender-Adresse (IP), danach Hinweis
  „Bitte später noch einmal versuchen“. Die Zählung liegt nur im Arbeitsspeicher, nichts wird gespeichert.
- **Versand:** von `info@` an `info@`, „Antwort an“ = Adresse des Absenders; Betreff
  `Kontaktformular: <erste 60 Zeichen der Nachricht>`; Inhalt: Name, E-Mail, Sprache der Seite, Zeitpunkt, Nachricht.
  Keine Speicherung, kein Protokoll des Inhalts (nur „Nachricht gesendet“ / „Versand fehlgeschlagen“ ohne Inhalt).
  Seit 0.32 zählt die öffentliche Website jeden erfolgreichen Versand (nur Zeit und Sprache, für das
  Besuchermonitoring; Regeln in `08_Website.md`, Abschnitt 13).
- **Nach dem Senden:** Weiterleitung auf die Seite mit „Danke, deine Nachricht ist angekommen.“ (kein doppeltes Senden
  beim Neuladen). Scheitert der Versand: „Die Nachricht konnte gerade nicht gesendet werden. Bitte versuche es später
  noch einmal oder schreib an info@soccer-intelligence.com.“ und ein Daten-Alarm „Kontaktformular: Versand gescheitert“.
  **Seit 0.38** (Entscheid Carsten 10.12.2026): Lehnt der Mailserver die Nachricht als Spam ab (Meldung enthält
  „Spam“, z. B. `554 5.7.1 Spam message rejected`), ist das kein Fehler bei uns: kein Alarm, nur ein Hinweis im
  Dashboard „Datenimport/API“ (Anzahl der letzten 7 Tage). Alle anderen Fehler, auch `5.7.1` ohne „Spam“, bleiben eine Warnung.
- Die Datenschutzerklärung hat den Abschnitt „Kontakt per E-Mail und Kontaktformular“ bereits; die juristische
  Prüfung steht vor dem Livegang an (`01`, Abschnitt 0, 1.0).
- Die Website schreibt mit „ß“ (Entscheid 16.11.2026); alle Texte Deutsch und Englisch.

### 6.1 Texte der Feldfehler (Deutsch / Englisch)

| Fall | Deutsch | Englisch |
|---|---|---|
| E-Mail fehlt | Bitte gib deine E-Mail-Adresse ein. | Please enter your email address. |
| E-Mail ungültig | Diese E-Mail-Adresse sieht nicht vollständig aus. | This email address doesn't look complete. |
| Nachricht fehlt | Bitte schreib eine Nachricht. | Please write a message. |
| Nachricht zu kurz | Deine Nachricht ist etwas kurz – bitte mindestens 10 Zeichen. | Your message is a little short – please use at least 10 characters. |
| Nachricht zu lang | Deine Nachricht ist zu lang – bitte höchstens 5.000 Zeichen. | Your message is too long – please use no more than 5,000 characters. |
| Name zu lang | Bitte höchstens 100 Zeichen. | Please use no more than 100 characters. |
| Einwilligung fehlt | Bitte bestätige, dass du die Datenschutzerklärung gelesen hast. | Please confirm that you have read the privacy policy. |
| Sicherheitsfrage falsch | Das Ergebnis stimmt leider nicht. Bitte versuch es noch einmal. | That answer isn't right. Please try again. |
| Zu viele Nachrichten | Du hast gerade mehrere Nachrichten gesendet. Bitte versuch es in einer Stunde noch einmal. | You have just sent several messages. Please try again in an hour. |

## 7. Ereignisprotokoll und Dashboard

- `import/ereignisse.jsonl` (seit 0.22) bekommt zusätzlich: Alarm ausgelöst / erinnert / behoben, Mail gesendet /
  gescheitert, Statusmail gesendet, Kontaktformular gesendet / gescheitert (ohne Inhalt).
- Reiter Datenimport/API: neue Blöcke **„Alarme“** (offene Alarme mit Stufe und Beginn, letzte 14 Tage),
  **„Server“** (letzte Messwerte aus `server.json`, Zeit der Messung) und **„Laufzeiten“**; in der Statusleiste
  „Mailversand: eingerichtet ✓ / nicht eingerichtet / gestört“.
- Dazu der Wunsch vom 20.11.2026: „Läufe heute“ nennt die Partien (schon umgesetzt, kommt mit 0.23).

## 8. Tests (0.23)

Alarmregeln je Auslöser (Schwelle knapp darunter und darüber, Dauer), Drosselung (eine Mail pro Stunde, Stufe steigt,
Erinnerung, „Behoben“), Statusmail (Inhalt aus einem Beispiel-Protokoll, erster Montag im Monat), Laufzeiten (Farben,
30/7 Tage, automatische Verlängerung), Kontaktformular (jeder Feldfehler DE/EN, Sicherheitsfrage mit falscher
Prüfsumme, Anfragebremse, ohne Konfiguration gesperrt, keine Speicherung), Mailversand mit nachgebildetem
SMTP-Server (keine echte Mail), Prüfskript mit Beispielwerten aus `/proc` und `docker inspect` (ohne echten Server),
keine Zugangsdaten in Logs oder Protokoll.

## 9. Entscheide Carsten 20.11.2026 (Fragen F1–F7)

| Nr. | Frage | Entscheid |
|---|---|---|
| F1 | Eintrag im Zeitplan (`cron`) des Servers für das Prüfskript | **Ja** (einmaliger Eintrag, nur diese Zeile; Befehl in `01`, Abschnitt 6, nach der Umsetzung) |
| F2 | Welche Container | **Nur unsere vier**; Traefik über „Website erreichbar“ |
| F3 | Kontaktformular | An `info@`; **beide Postfächer leiten an die private Adresse weiter** (M8) |
| F4 | „Fassung wartet auf Freigabe“ und „Entscheid offen“ als Alarm | **Ja** (Warnung) |
| F5 | Erinnerung | **Höchstens 3 Mails je Alarm, egal was sonst passiert** (bestätigt) |
| F6 | Laufzeiten | VPS KVM 1 bis 22.06.2027, Domain bis 23.10.2027, Postfach bis 20.11.2028; alle mit automatischer Verlängerung |
| F7 | Statusmail | **Montag 06:00** |

## 10. Umsetzung (Version 0.23)

| Teil | Datei |
|---|---|
| Mailversand, Testmail | `app/betrieb/mail.py` (nur Standardbibliothek) |
| Alarm-Zustand, Drosselung, höchstens 3 Mails | `app/betrieb/alarme.py` (nur Standardbibliothek) |
| Daten-Alarme | `app/betrieb/pruefungen.py`, aufgerufen jede Minute vom Dienst `soccer-import` (`importer/dienst.py`) |
| Statusmail | `app/betrieb/status.py` (Montag 06:00) |
| Laufzeiten | `app/config/laufzeiten.toml`, `app/betrieb/laufzeiten.py` |
| Server-Prüfskript | `tools/ueberwachen.py` (cron jede Minute; schreibt `import/server.json`, `import/ueberwachung.json`) |
| Einrichten auf dem Server | `tools/mail_einrichten.sh` (`01`, Abschnitt 6.6) |
| Testmails nach jedem Release | `tools/einspielen.sh`, Schritt 5 |
| Kontaktformular | `app/website/kontakt.py`, `vorschau.py` (POST), `vorlagen/inhalt/kontakt.*.html`, Texte `formular.*` |
| Dashboard | Reiter Datenimport/API: Blöcke Alarme, Server, Laufzeiten |
| Tests | `tests/test_betrieb_023.py` (B1–B8) |
