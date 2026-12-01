# Release: Version 0.33 – Besuchermonitoring, Teil 2 Dashboard

**Stand:** 01.12.2026 · Version 0.33 · Paket Release_21 des Design-Chats, Entscheide Carsten 28./29.11.2026
(`docs/08_Website.md`, Abschnitt 13)

**Commit:** Version 0.33: Besuchermonitoring Teil 2 – täglicher Abruf aus GA4, Dashboard im Showcase, Karte 02 verlinkt

## Was ändert sich?

- **Neues Dashboard „Besuchermonitoring“** im Showcase:
  - Deutsch: `https://soccer-intelligence.com/showcase/ki-automation/visitors`
  - Englisch: `https://soccer-intelligence.com/en/showcase/ai-automation/visitors`
  - Aufbau nach dem Entwurf des Design-Chats, mit echten Zahlen aus Google Analytics, nur Desktop.
  - Zeitraum über die Knöpfe 30 Tage / 90 Tage / 12 Monate, ohne Datumsfelder und ohne Demo-Ansicht.
- **Karte 02 „Besuchermonitoring“** auf der Seite KI & Automatisierung ist jetzt klickbar und steht auf „Im Betrieb“.
- **Täglicher Abruf:** Jeden Morgen ab 05:30 holt der Import-Dienst die Zahlen bei Google und speichert sie in
  `import/besucher/besucher.json`. Die Seite liest nur diese Datei.
- **Neuer Alarm:** Eine Mail kommt, wenn der Abruf scheitert und die letzten Werte älter als ein Tag sind.
- **Regeln bei kleinen Zahlen:**
  - Veränderungen in Prozent erst ab 50 im Vorzeitraum, sonst als Anzahl.
  - Raten (Interaktionsrate, Conversion-Rate) ändern sich in Prozentpunkten („Pp.“).
  - Solange der Vorzeitraum vor dem 26.11.2026 liegt, steht „–“ und der Hinweis „Kein Vergleich …“. Das ist in den
    ersten Wochen bei allen drei Zeiträumen so.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

## Erwartungswerte

- Rund **915 Tests bestanden** (rund 20 übersprungen), keine Fehler. Dashboard-Fusszeile: „Version 0.33 – Besuchermonitoring Dashboard“.
- Schritt 5 zeigt jetzt auch die Prüfung von Google Analytics: `GA4-Zugriff in Ordnung: Property 565372051, …` und
  `✓ Google Analytics 4 lesbar.`

## Nach dem Einspielen: einmal von Hand abrufen

Sonst kämen die ersten Werte erst morgen um 05:30:

```bash
docker exec soccer-import python -m betrieb.besucher abrufen
```

Erwartet: `Abruf in Ordnung: Werte bis <gestern>.` Bei `FEHLER: …` die Zeile an Claude schicken.

## Im Browser prüfen

1. `https://soccer-intelligence.com/showcase/ki-automation`: Karte 02 „Besuchermonitoring“ steht auf **Im Betrieb**
   und hat den Pfeil. Ein Klick öffnet das neue Dashboard.
2. **Dashboard, 30 Tage:**
   - Oben rechts im grünen Bereich steht „Stand: … · Werte bis gestern“.
   - Die Karten zeigen echte, kleine Zahlen, darunter „–“ und der Hinweis „Kein Vergleich: …“.
   - Herkunft, Geräte, Länder und Ligen zeigen Anzahlen statt Prozent, weil es weniger als 50 sind.
3. **Knöpfe 90 Tage und 12 Monate:** Der gewählte Knopf ist dunkel, die Adresse endet auf `?zeitraum=90` bzw.
   `?zeitraum=365`, und der Verlauf zeigt Wochen bzw. Monate.
4. **Sprachwechsel auf English:** Die Seite erscheint auf Englisch, der gewählte Zeitraum bleibt.
5. **„Nutzung der Plattform“:** „Kontaktanfragen“ zeigt die Zahl des Server-Zählers (deine Testnachricht vom 28.11.).
6. **Neue Texte prüfen** (vorläufig, von mir formuliert):
   - Titel der Seite im Browser-Tab
   - „Stand: … · Werte bis gestern“
   - „Pp.“ für Prozentpunkte
   - „Besucher pro Woche.“ / „Besucher pro Monat.“
   - Monatsbeschriftung wie „Nov 26“

   Änderungen bitte an Claude melden.
