# Release: Version 0.32.1 – Startseite nach Browsersprache

**Stand:** 01.12.2026 · Version 0.32.1 · Befund und Entscheide Carsten 01.12.2026

**Commit:** Version 0.32.1: Startseite nach Browsersprache

## Was ändert sich?

- **`https://soccer-intelligence.com/`** leitet jetzt nach der Sprache des Browsers weiter:
  - Deutsch steht im Browser vor Englisch → `/de/`
  - Englisch steht vor Deutsch, oder der Browser hat weder Deutsch noch Englisch (z. B. Französisch) → `/en/`
  - keine Sprachangabe (Suchmaschinen, Prüfskripte) → `/de/`
- Die Weiterleitung ist vorübergehend (302) statt dauerhaft (301), weil das Ziel je Besucher verschieden ist.
- Alle anderen Adressen sind unverändert. Die Wahl im Sprachmenü wird nicht gespeichert (kein neues Cookie).
- Enthält Version 0.32 (Besuchermonitoring, Teil 1), falls diese noch nicht eingespielt ist; deren Hinweise gelten weiter
  (vor dem Einspielen `geheim/` in `.git/info/exclude`, siehe `01`, Abschnitt 6.8).

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.32.1 – Startseite nach Browsersprache“.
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
