# Release: Version 0.34 – Startseite nach Browsersprache, Partien im Importprotokoll

**Stand:** 01.12.2026 · Version 0.34 · Befund und Entscheide Carsten 01.12.2026

**Commit:** Version 0.34: Startseite nach Browsersprache, Partien im Importprotokoll

## Was ändert sich?

- **`https://soccer-intelligence.com/`** leitet jetzt nach der Sprache des Browsers weiter:
  - Deutsch steht im Browser vor Englisch → `/de/`
  - Englisch steht vor Deutsch, oder der Browser hat weder Deutsch noch Englisch (z. B. Französisch) → `/en/`
  - keine Sprachangabe (Suchmaschinen, Prüfskripte) → `/de/`
- Die Weiterleitung ist vorübergehend (302) statt dauerhaft (301), weil das Ziel je Besucher verschieden ist.
- **Dashboard, Reiter „Datenimport/API“:** Im „Protokoll der letzten 14 Tage“ steht beim Anlass jetzt auch die
  Partie, z. B. „nach dem Spiel: Coventry – Ipswich“ (ebenso bei Wiederholungen und bei den gelaufenen Einträgen unter
  „Läufe heute“). Gilt auch für die bereits gelaufenen Einträge.
- **Showcase, Seite „KI-Agenten & Automatisierung“** (Release_22, Entwurf 588): Die beiden Untertitel rechts
  neben „Monitoring“ und „KI-Agenten“ entfallen (Deutsch und Englisch); Überschriften und Karten bleiben.
- Alle anderen Adressen sind unverändert. Die Wahl im Sprachmenü wird nicht gespeichert (kein neues Cookie).
- **Reihenfolge:** zuerst Version 0.33 (Dashboard Besuchermonitoring) zusammenführen und einspielen, danach 0.34.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.34 – Startseite nach Browsersprache“.
- Im Einspiel-Skript: `/ = 302` (statt 301).
- Prüfen auf dem Server (nur lesend):
  ```bash
  curl -sI -H "Accept-Language: en-GB,en;q=0.9" https://soccer-intelligence.com/ | grep -iE "^HTTP|^location|^vary"
  ```
  Erwartet: `HTTP/2 302`, `location: /en/`, `vary: Accept-Language`. Ohne `-H …` erwartet: `location: /de/`.

## Im Browser prüfen

1. `https://soccer-intelligence.com/` mit deutschem Browser öffnen → deutsche Startseite `/de/`.
2. In den Browser-Einstellungen Englisch an die erste Stelle setzen (oder ein privates Fenster eines englischen
   Browsers) und `https://soccer-intelligence.com/` erneut öffnen → `/en/`. Danach die Einstellung zurücksetzen.
3. `https://soccer-intelligence.com/de/` und `/en/` direkt aufrufen: bleiben unverändert in ihrer Sprache.
4. `https://soccer-intelligence.com/showcase/ki-automation` und `/en/showcase/ai-automation`: neben „Monitoring“ und
   „KI-Agenten“ steht rechts kein Satz mehr, die Karten darunter sind unverändert.
5. Dashboard → „Datenimport/API“ → „Protokoll der letzten 14 Tage“: Bei „nach dem Spiel“ stehen die Partien.
