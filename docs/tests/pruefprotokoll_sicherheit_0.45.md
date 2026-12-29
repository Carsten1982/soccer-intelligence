# Prüfprotokoll Sicherheit (Phase 2) – Version 0.45

**Stand:** 29.12.2026 · geprüft von Claude im Auftrag von Carsten („Versetze Dich hier klar in die Position eines
Angreifers. Was kann er beschädigen?“) · Plan: `docs/01_Technisches_Setup.md`, Abschnitt 0

Das Repository ist öffentlich. Dieses Protokoll erscheint darum erst mit dem Release, das die Befunde behebt, und nennt
für den Server und für bewusst offene Punkte keine Einzelheiten (Adressen, Ports, Konfiguration), die einem Angreifer
helfen würden. Die Einzelheiten kennt Carsten.

## 1. Vorgehen

- **Code:** ganzer Code mit Blick auf Eingaben von aussen (Adressen, Parameter, Formulare, Kopfzeilen), Anmeldung,
  Ausgabe (Maskierung, CSP), Dateizugriffe, Wege zwischen den Containern (`/import/anfragen`), Einspiel-Skript und
  Überwachung, Abhängigkeiten, GitHub-Abläufe und Schutzregeln von `main`.
- **Git-Historie:** alle Commits nach Schlüsseln, Passwort-Hashes und privaten Schlüsseln durchsucht – nur
  Platzhalter in Tests; Autor-Adressen nur `noreply`.
- **Von aussen:** rund 25 einzelne, harmlose Aufrufe der Website (Kopfzeilen, Fehlerseiten, Pfad-Tricks, ohne
  Anmeldung erreichbare Adressen, eine Formular-Anfrage fremder Herkunft mit „abgelehnt“). Keine Last, kein
  Durchprobieren von Passwörtern. TLS konnte von der Cloud-Sitzung aus nicht geprüft werden (Proxy).
- **Server:** Befehle, die nur lesen, ausgeführt von Carsten (offene Ports, Firewall, SSH, Dienste, Rechte, Container).

## 2. Was ein Angreifer nicht kann (geprüft)

| Ziel | Warum nicht |
|---|---|
| Analysen verfälschen | Excel in den Web-Containern nur lesbar; neue Daten nur über die Freigabe im Dashboard mit Prüfsummen; Lauf-Nummer der Freigabe geprüft |
| Geheimnisse aus dem Repository | keine in 75 Commits; Schlüssel nur in `.env` (nur root lesbar) und `geheim/` (nur Container-Benutzer) |
| Dateien vom Server lesen | `statisch/` und Bilder mit fester Liste bzw. Pfadprüfung; `../` live 404 |
| Schadcode in Seiten (XSS) | Jinja maskiert jeden Wert, strenge CSP ohne Inline-Skripte; Dashboard maskiert fremde Werte (Google, OpenAI) |
| Mail-Kopfzeilen fälschen, Spam an Dritte | Adresse ohne Leer- und Steuerzeichen, Betreff ohne Zeilenumbruch; keine Bestätigung an den Absender |
| Aus einem Container ausbrechen | eigener Benutzer statt root, `no-new-privileges`, Daten nur lesbar, Speichergrenzen; Dashboard nur intern |
| `main` überschreiben | Regel „main schützen“: Pull Request mit grünen Tests, kein Force-Push, kein Löschen, niemand darf umgehen |

## 3. Befunde und Entscheide

| # | Schwere | Befund | Entscheid Carsten 29.12.2026 |
|---|---|---|---|
| S1 | mittel | Jede erfundene Angabe in der Adresse rechnete eine Seite neu (live gemessen: doppelte Antwortzeit); ein einzelner Rechner hätte die Website verlangsamen bis lahmlegen können | **0.45:** Zwischenspeicher nur nach den Angaben, die die Seite nutzt; Anfragebremse der Website 10/50 statt 30/100 |
| S2 | mittel | Datensätze `/daten/…` öffentlich, ohne Zwischenspeicher (nur für die Vorschau gedacht, `08`, Abschnitt 3) | **0.45:** nur noch in der Vorschau |
| S3 | mittel | Wer `main` steuert, steuert beim nächsten Einspielen den Server (Container-Aufbau und Skripte laufen als root) | **0.45:** `einspielen.sh` fragt nach, wenn Steuerdateien geändert sind; Zwei-Faktor-Anmeldung bei GitHub prüft Carsten |
| S4 | niedrig | Cookie-Wahl und Kontaktformular nahmen Anfragen fremder Websites an (fremde Seite hätte „zugestimmt“ setzen können) | **0.45:** nur noch von der eigenen Website (403) |
| S5–S9 | niedrig | kleinere Härtungen (internes Dashboard, Spam-Schutz des Formulars, Passwort der Vorschau, Grösse beim Crawler) | notiert, nicht umgesetzt; Spam-Schutz erst bei Bedarf (deckt sich mit UX-Befund 7) |
| H1 | hoch → niedrig | SSH aus dem Internet nur durch das Passwort geschützt; im Protokoll 481 erkannte Fehlversuche | **erledigt 29.12.2026 (Server):** fail2ban – 5 Fehlversuche in 15 Minuten sperren die Adresse 15 Minuten; der interne Zugang von Hostinger ist ausgenommen; Passwort lang |
| H2 | hoch | ein Dienst eines anderen Projekts auf demselben Server ist direkt und unverschlüsselt erreichbar | **bewusst getragen:** gehört zu einer anderen Anwendung, wird nicht angefasst; Empfehlungen (Zwei-Faktor-Anmeldung im Dienst, Zugang nur über HTTPS) an Carsten |
| M1 | mittel | keine Firewall auf dem Server | offen; Firewall von Hostinger erst sinnvoll, wenn H2 geklärt ist |

## 4. Nachweis der Umsetzung (0.45)

`tests/test_release_045.py`: S1 (20 erfundene Angaben → eine Rechnung; Zeitreise der Vorschau weiter getrennt;
Anfragebremse), S2 (404 öffentlich, JSON in der Vorschau), S3 (fünf Arten Steuerdateien: „n“ bricht ab, nichts
übernommen; „j“ übernimmt; ohne Steuerdateien keine Rückfrage), S4 (zehn Fälle der Herkunft; echter Webserver: fremd
403 ohne Cookie, eigen 303). Gegenprobe am Stand 0.44: alle Sicherheitstests schlagen an.
