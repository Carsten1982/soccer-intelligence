# Release: Version 0.32 – Besuchermonitoring, Teil 1 Messung

**Stand:** 28.11.2026 · Version 0.32 · Paket Release_21 des Design-Chats, Entscheide Carsten 28.11.2026
(`docs/08_Website.md`, Abschnitt 13)

**Commit:** Version 0.32: Besuchermonitoring Teil 1 – GA4-Ereignisse, Zähler der Kontaktanfragen, Zugriff auf die Data API

## Was ändert sich?

Für Besucher sieht die Website gleich aus. Neu wird gemessen, damit das Besuchermonitoring (Teil 2) ab jetzt Daten hat:

- **Drei eigene GA4-Ereignisse**, nur nach Zustimmung im Cookie-Hinweis:
  - `contact_form_success`: nur direkt nach einem **erfolgreich** gesendeten Kontaktformular. Fehler, Bremse oder
    gescheiterter Versand zählen nie, Neuladen der Bestätigung auch nicht.
  - `cta_click`: Klick auf „Kontakt“ im Kopf oder im Footer, Excel-Download der Methodik, E-Mail im Impressum.
  - `methodik_read_half`: jemand hat auf der Methodik mindestens die halbe Seite gelesen (gescrollt).
- **Der Server zählt jede erfolgreiche Kontaktanfrage**, auch ohne Zustimmung: eine Zeile mit Zeit und Sprache in
  `import/besucher/kontaktanfragen.jsonl`. Kein Name, keine Adresse, kein Inhalt.
- **Zugriff auf Google Analytics** über das Dienstkonto `ga4-leser`. Das Einspiel-Skript prüft ihn in Schritt 5.
- Nach dem Senden des Kontaktformulars steht in der Adresse kurz `?gesendet=<Zahl>.<Zeichen>` statt `?gesendet=1`;
  das Skript kürzt sie sofort wieder auf `?gesendet=1`.

## Vor dem Einspielen (einmalig)

In WinSCP die Datei `/docker/football-dashboard/.git/info/exclude` öffnen (versteckte Dateien mit **Strg + Alt + H**
einblenden, Datei markieren, **F4**) und ganz unten die Zeile `geheim/` anfügen, speichern. Sonst bricht das Skript in
Schritt 1 mit `?? geheim/` ab. Ab 0.32 steht der Ordner in `.gitignore`.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

Der Container `soccer-import` bekommt dabei das Paket `google-auth`; der Neubau dauert etwas länger als sonst.

## Erwartungswerte

- Rund **875 Tests bestanden** (rund 20 übersprungen), keine Fehler. Dashboard-Fusszeile: „Version 0.32 – Besuchermonitoring Messung“.
- Schritt 5 zeigt nach den Testmails:
  - `GA4-Zugriff in Ordnung: Property 565372051, Dienstkonto ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com.`
  - eine Zeile mit Besuchern, Sitzungen und Seitenaufrufen der letzten 7 Tage (kleine Zahlen sind richtig),
  - eine Zeile mit den Ereignissen (mindestens `page_view`, `session_start`, `first_visit`) und die drei eigenen
    Ereignisse als „noch nicht erfasst“ (normal direkt nach dem Einspielen).
  - Danach `✓ Google Analytics 4 lesbar.`
- Steht dort `FEHLER: …`, läuft die Website trotzdem. Die Zeile nennt die Ursache; bitte mir schicken.

## Nach dem Einspielen: eine Einstellung in GA4 (2 Minuten)

Damit GA4 die Klicks je Schaltfläche unterscheidet (wirkt nicht rückwirkend, darum gleich machen):

1. GA4 → **Verwaltung** → Spalte Property → **Datenanzeige** → **Benutzerdefinierte Definitionen**.
2. **Benutzerdefinierte Dimension erstellen**: Name `CTA`, Bereich **Ereignis**, Ereignisparameter `cta` → Speichern.

## Im Browser prüfen

Dafür auf deinem Gerät in den Cookie-Einstellungen kurz **Zustimmen** (nachher wieder so lassen, wie du willst).

1. GA4 → **Berichte → Echtzeit** öffnen (zweites Fenster).
2. `https://soccer-intelligence.com/de/` → oben auf **Kontakt** klicken. In der Echtzeit-Ansicht erscheint unter
   „Ereignisanzahl nach Ereignisname“ nach etwa 10–30 Sekunden **`cta_click`**.
3. Die Methodik öffnen und bis über die Hälfte scrollen: **`methodik_read_half`** erscheint.
4. Das Kontaktformular einmal absenden (z. B. „Test Besuchermonitoring“): Die Bestätigung erscheint, die Adresse endet
   auf `?gesendet=1`, in der Echtzeit erscheint **`contact_form_success`**. Seite neu laden: Die Bestätigung bleibt, es
   kommt **kein** zweites `contact_form_success` dazu.
5. Formular mit falscher Rechenaufgabe absenden: Fehlermeldung, **kein** `contact_form_success`.
6. Zähler auf dem Server (nur lesend; erwartet eine Zeile je erfolgreichem Test aus Punkt 4, nur Zeit und Sprache):
   ```bash
   cat /docker/football-dashboard/import/besucher/kontaktanfragen.jsonl
   ```
7. In den Cookie-Einstellungen **Ablehnen** wählen und noch einmal auf **Kontakt** klicken: kein neues Ereignis.
