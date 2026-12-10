# Release: Version 0.38 – Befunde im Betrieb: Schweizer Zeit, Spam-Hinweis, Server-Updates

**Stand:** 10.12.2026 · Version 0.38 · Entscheide Carsten 10.12.2026

**Commit:** Version 0.38: Schweizer Zeit in der Server-Überwachung, Spam nur als Hinweis, Server-Updates und bedingter Neustart

## Was ändert sich?

- **Server-Messung in Schweizer Zeit:** Das Dashboard „Datenimport/API“ meldete die Messung fälschlich als „älter als
  5 Minuten“, weil der Server in UTC läuft. Jetzt stimmen Zeit und Alter.
- **Kontaktformular:** Lehnt der Mailserver eine Nachricht als Spam ab (`554 5.7.1 Spam message rejected`), gibt es
  keine Warnung und keine Alarm-Mail mehr, nur einen Hinweis im Dashboard. Andere Versandfehler bleiben eine Warnung.
- **Server-Updates sichtbar** (Block „Server“ im Dashboard und Statusmail): Updates bereit (davon Sicherheit),
  „Neustart nötig seit …“, Livepatch, Start des Servers, letzter bedingter Neustart. Warnung erst, wenn ein Neustart
  länger als 14 Tage aussteht.
- **Bedingter Neustart** jeden Dienstag 02:30: nur wenn Ubuntu ihn verlangt und kein Einspielen läuft. Der
  Zeitplan-Eintrag wird nach dem Einspielen von Hand eingerichtet (unten).
- Anleitung Updates, Neustart, Ubuntu Pro/Livepatch: `docs/01_Technisches_Setup.md`, Abschnitt 6.9.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Danach einmalig (Abschnitt 6.9)

1. Prüfen, ob andere Dienste nachts Aufgaben haben (n8n, article-generator): `crontab -l; ls /etc/cron.d` und in n8n
   die Workflows mit Zeitplan um Dienstag 02:30–03:00 ansehen.
2. Zeitplan-Eintrag für den bedingten Neustart:
   ```bash
   ( crontab -l 2>/dev/null | grep -v -- "--neustart-wenn-noetig"; echo "30 1 * * 2 /usr/bin/env python3 /docker/football-dashboard/tools/ueberwachen.py --neustart-wenn-noetig >/dev/null 2>&1" ) | crontab -
   ```
3. Ubuntu Pro und Livepatch: `pro attach <TOKEN>` (Token von ubuntu.com/pro, geheim, nur im Terminal), dann
   `pro enable livepatch` und `pro status`.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.38 – Befunde im Betrieb: Schweizer Zeit, Spam-Hinweis, Server-Updates“.
- `crontab -l` zeigt zwei Zeilen mit `tools/ueberwachen.py` (jede Minute, Dienstag `30 1 * * 2`).
- `pro status`: `livepatch` „enabled“.

## Im Browser prüfen

1. Dashboard „Datenimport/API“, Block „Server“: „Messung“ mit Schweizer Uhrzeit (aktuelle Minute), kein Hinweis
   „älter als 5 Minuten“.
2. Darunter innerhalb einer Minute: „Updates: … · kein Neustart nötig · Livepatch …“ und „Server gestartet …“ (Datum
   des letzten Neustarts, 10.12.2026).
3. Systemstatus ohne Warnung „Kontaktformular: Versand gescheitert“ (die Spam-Meldung vom 09.12. zählt nicht mehr); im
   Block Alarme der Hinweis „Kontaktformular: 1 Nachricht … als Spam abgelehnt“ bis 16.12.
4. Nach dem Einrichten von Livepatch (spätestens nach einer Stunde): „Livepatch aktiv“.
