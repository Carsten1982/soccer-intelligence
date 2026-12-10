# Release: Version 0.38.1 – Lebenszeichen in Schweizer Zeit

**Stand:** 10.12.2026 · Version 0.38.1 · Befund Carsten 10.12.2026

**Commit:** Version 0.38.1: Lebenszeichen des Import-Dienstes in Schweizer Zeit (Fehlalarm aus 0.38)

## Was ändert sich?

- **Fehlalarm behoben:** Seit 0.38 meldete die Server-Überwachung „Import-Dienst meldet sich nicht“ (kritisch), und der
  Showcase zeigte „Systemstatus: Störung“. Der Import-Dienst lief die ganze Zeit; das Prüfskript hat das Alter des
  Lebenszeichens gegen die Uhr des Servers (UTC) statt in Schweizer Zeit gerechnet und es darum eine Stunde zu alt
  gemeldet.
- Sonst keine Änderung. Zeitplan-Einträge und Livepatch bleiben, wie sie sind.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.38.1 – Lebenszeichen in Schweizer Zeit“.
- Innerhalb einer Minute nach dem Einspielen endet der Alarm; es kommt eine Mail „BEHOBEN: Import-Dienst meldet sich
  nicht“ (die Entwarnung).

## Im Browser prüfen

1. Dashboard „Datenimport/API“ → Alarme: kein offener Alarm „Import-Dienst meldet sich nicht“; unter „Behobene
   Alarme“ steht er mit Dauer.
2. Showcase `/showcase/ki-automation/data` (Datenmonitoring): „Systemstatus“ ohne Störung.
3. Block „Server“: spätestens eine Stunde nach dem Einrichten von Livepatch „Livepatch aktiv“.
