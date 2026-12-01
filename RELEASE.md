# Release: Version 0.36 – Wetttyp-Mix der Top Anomalien

**Stand:** 01.12.2026 · Version 0.36 · Entscheide Carsten 01.12.2026

**Commit:** Version 0.36: Wetttyp-Mix der Top Anomalien (höchstens zwei je Kennzahl, Ersatz nur stark)

## Was ändert sich?

- **Top Anomalien (Dashboard) und „Die auffälligsten Spiele“ (Startseite):** neben höchstens zwei Spielen je Liga jetzt
  auch **höchstens zwei Einträge je Kennzahl** (Wetttyp), damit nicht viermal „Über 2,5 Tore“ erscheint.
  - Ist die beste Kennzahl einer Begegnung schon zweimal vergeben, tritt die Begegnung mit ihrer **nächstbesten**
    Auffälligkeit an.
  - Sobald ein Eintrag wegen einer Grenze übersprungen wurde, rücken **nur Einträge mit Signalqualität „stark“** nach.
  - Reicht das nicht für vier, wird wie bisher in der Rangfolge aufgefüllt – dann auch mit einem dritten
    „Über 2,5 Tore“ oder einem dritten Spiel derselben Liga.
- Regelwerk 2.6 (v2.9), Dashboard-Briefing und Text unter den Top Anomalien („Verteilung der Spiele“) angepasst.
- **Bestätigte Testfälle geändert:** P23 (`tests/test_top.py`) und W15 (`tests/test_website.py`) haben wegen der neuen
  Regel neue Erwartungswerte (bisherige Werte als Kommentar im Test). Neue Tests M1–M3.
- Einspiel-Skript wartet vor den Prüfungen auch auf die Startadresse `/` (kein Abbruch „502“ mehr direkt nach dem Neubau).

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

## Danach: Server-Updates und Neustart (Entscheid Carsten 01.12.2026)

Erst wenn das Einspielen mit „✅ Eingespielt“ endet. Am besten in einer `screen`-Sitzung, falls die Verbindung abreisst:

```bash
screen -S update
```

```bash
apt update && apt upgrade -y
```

Fragt ein Fenster nach einer Konfigurationsdatei, die bisherige Fassung behalten (Voreinstellung, Enter). Docker wird
dabei neu gestartet; die Container kommen von selbst wieder (`restart: unless-stopped`). Danach den Server neu starten:

```bash
reboot
```

Nach etwa 4 Minuten wieder anmelden und prüfen:

```bash
docker ps --format '{{.Names}}: {{.Status}}'
```

```bash
for u in https://soccer-intelligence.com/ https://soccer-intelligence.com/de/ https://soccer-intelligence.com/dashboard https://soccer-intelligence.com/vorschau; do curl -s -o /dev/null -w "%{http_code} $u\n" "$u"; done
```

```bash
apt list --upgradable 2>/dev/null | tail -n +2 | wc -l; ls /var/run/reboot-required 2>/dev/null || echo "kein Neustart nötig"
```

## Erwartungswerte

- Alle Tests bestanden, keine Fehler. Dashboard-Fusszeile: „Version 0.36 – Wetttyp-Mix der Top Anomalien“.
- In den Top Anomalien und auf der Startseite steht dieselbe Kennzahl höchstens zweimal – ausser es gibt nicht genügend
  andere Auffälligkeiten (dann wird aufgefüllt).
- Nach dem Neustart: alle eigenen Container „Up“ (football-dashboard, soccer-import, soccer-vorschau, soccer-website;
  die Platzhalterseite nicht), Adressen `302 /`, `200 /de/`, `200 /dashboard`, `401 /vorschau`.
- `0` ausstehende Updates (oder nur zurückgehaltene) und „kein Neustart nötig“.

## Im Browser prüfen

1. Dashboard → „Top Anomalien“: höchstens zwei Einträge je Kennzahl (sofern genug Auffälligkeiten); unter der Liste im
   Absatz „Verteilung der Spiele“ der neue Satz zu „höchstens zwei Spiele je Kennzahl (Wetttyp)“.
2. `https://soccer-intelligence.com/de/`: „Die auffälligsten Spiele“ zeigen dieselben vier Einträge in derselben
   Reihenfolge wie das Dashboard.
3. Eine verlinkte Spielseite öffnen: Die auf der Startseite genannte Kennzahl ist dort als auffällig markiert.
