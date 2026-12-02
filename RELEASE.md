# Release: Version 0.37 – Zurück-Link im Showcase

**Stand:** 02.12.2026 · Version 0.37 · Release_23 des Design-Chats (Entwurf 598)

**Commit:** Version 0.37: Zurück-Link im Showcase (Release_23)

## Was ändert sich?

- **Showcase „KI-Agenten & Automatisierung“ und „Projekt“ (Deutsch und Englisch):** Im dunkelgrünen Kopfbereich steht
  über der kleinen Überschrift der Link **„← Zurück zur Übersichtsseite“** („Back to overview page“). Er führt zur
  Showcase-Startseite (`/showcase`, englisch `/en/showcase`). Gestaltung wie der Zurück-Link der Dashboards.
- Der Kopfbereich wird nicht höher (470 px wie bisher).
- Nicht betroffen: Showcase-Startseite, Dashboards Datenmonitoring und Besuchermonitoring.
- Release_23 Punkt A (Untertitel entfallen) ist seit 0.34, Punkt C (Karte 02 „Im Betrieb“ mit Link) seit 0.33 live.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.37 – Zurück-Link im Showcase“.

## Im Browser prüfen

1. `https://soccer-intelligence.com/showcase/ki-automation`: über „Soccer Intelligence“ der Link „← Zurück zur
   Übersichtsseite“; Klick führt zu `/showcase`.
2. `https://soccer-intelligence.com/showcase/project`: derselbe Link über „Digitales Projekt-Showcase“.
3. Englisch (`/en/showcase/ai-automation`, `/en/showcase/project`): „Back to overview page“, Ziel `/en/showcase`.
4. Mit der Tabulatortaste zum Link springen: hellgrüner Rahmen sichtbar.
5. Showcase-Startseite und die beiden Dashboards unverändert; Kopfbereich gleich hoch wie vorher.
