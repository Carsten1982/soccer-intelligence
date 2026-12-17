# Release: Version 0.42 – SEO-Agent: Showcase-Seite

**Stand:** 17.12.2026 · Version 0.42 · freigegeben von Carsten 17.12.2026 („0.42 freigeben“, mit Chip „Im Betrieb“
und öffentlichen Suchbegriffen)
(Einzelheiten: `docs/10_SEO_Agent.md`, Abschnitte 9.3, 11 und 12; Methodik: `docs/08_Website.md`, Release_26)

**Commit:** Version 0.42: SEO-Agent Teil 3 – öffentliche Showcase-Seite (DE/EN), Karte 03 verlinkt, Methodik-Text nach Release_26

## Was ändert sich?

- **Neue Showcase-Seite „SEO-Agent“** unter `/showcase/ki-automation/seo-agent` (Englisch
  `/en/showcase/ai-automation/seo-agent`), nach dem Entwurf des Design-Chats (Release_25): links das dunkelgrüne
  „SEO-Control-Center“ mit 7 Bereichen, in der Mitte der Bereich, rechts auf Klick die Details einer URL.
- **Echte Daten, nur lesend:** dieselben Zahlen wie im internen Reiter (letzter Bericht des Agenten). Die Seite ändert
  nichts; den Status setzt du weiter nur im Dashboard. **Deine Notizen und Fehlertexte erscheinen nie.**
- **Ohne JavaScript:** Bereiche, Filter, Zeitraum (7/28/90 Tage), Blättern (50 Zeilen) und Detailspalte sind Links.
- **Ehrlicher Hinweis** im Kopf: „Technisches SEO-Monitoring mit Daten von Google: Es misst Fehlerfreiheit und
  Indexierung, nicht Rankings.“
- **Karte 03** auf der Seite „KI & Automatisierung“ ist jetzt klickbar, Chip „● Im Betrieb“.
- **Methodik (Release_26):** Unter „Wann gilt ein Wert als auffällig?“ ist der zweite Satz gestrichen (Deutsch und
  Englisch). Der Live-Text enthielt bereits den Zusatz „in welcher Liga“ – mit dem ganzen Satz ist der offene Punkt aus
  Release_24 hinfällig.
- **Zur Freigabe (A21):** die englischen Texte der Seite (`app/website/texte/en.json`, Abschnitt `showcase.seo`) und
  die englischen Regeltexte der Empfehlungen – sie sind jetzt auf der englischen Seite sichtbar.
- **An den Design-Chat zu melden:** Abweichungen vom Entwurf (`docs/10_SEO_Agent.md`, Abschnitt 12), z. B. Chips statt
  Knöpfe, kein „Zur Freigabe vormerken“, Sichtbarkeit ohne Zahl „nicht im Score“, Blättern statt langer Listen.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.) Keine neuen Schlüssel, keine Änderung an
`.env` oder `docker-compose.yml`.

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1075, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.42 – SEO-Agent: Showcase-Seite“.
- Zugangsprüfung wie bei 0.41: fünf Zeilen „… in Ordnung“.
- Die Seite zeigt sofort den letzten Bericht (Score 73 aus deinem Lauf von Hand); nach den Läufen am 20./21.12.
  erwartet rund 93.

## Im Browser prüfen

1. `https://soccer-intelligence.com/showcase/ki-automation` → Karte **03 „SEO & Website Quality Agent“** zeigt
   „● Im Betrieb“ und einen Pfeil; Klick öffnet die neue Seite.
2. **SEO-Übersicht:** Score-Ring mit 73 (gelb, „Mit Handlungsbedarf“), Zielbalken mit Marke bei 85, vier Teilwerte und
   „Sichtbarkeit · Info · nicht im Score“; sechs Kacheln; „Wichtigste Handlungsempfehlungen“ (fünf); „Prüfungen des
   Agenten“ (20, zwei Spalten); Klickgrafik 28 Tage mit Vorzeitraum (gestrichelt); „Prüfläufe“ mit fünf Läufen.
   Die Zahlen müssen zum internen Reiter „SEO-Agent“ passen.
3. **Links in der Leiste** der Reihe nach anklicken. Indexierung: Klick auf einen Balkenabschnitt oder einen Grund
   filtert die Tabelle; unten „Einträge 1–50 von …“ mit „Weiter“. Technische SEO und OnPage: Filter oben.
   Google-Suchleistung: 7/28/90 Tage wechseln, Seiten und Suchbegriffe. Performance: Ampeln je gemessener Seite.
   Empfehlungen: Filter nach Priorität und Status (z. B. „Erledigt“).
4. **Detailspalte:** in einer Tabelle auf eine URL klicken → rechts erscheinen Indexierung, Befunde, PageSpeed (falls
   gemessen), Google-Suche und Empfehlungen; das ✕ schliesst sie.
5. **Englisch:** über die Sprachauswahl oben wechseln – dieselbe Ansicht auf Englisch. Bitte die englischen Texte
   ansehen (Freigabe A21).
6. **Methodik:** `https://soccer-intelligence.com/de/methodik/` → „Wann gilt ein Wert als auffällig?“: erster Absatz
   endet mit „… eigene Schwellen festgelegt.“; Englisch `/en/methodology/` mit „… separate thresholds for each
   statistic.“
7. Die Seite ist **nicht im Index** (wie alle Showcase-Seiten noindex) und erscheint nicht in der Sitemap.
