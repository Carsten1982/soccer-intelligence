# Release: Version 0.41 – SEO-Agent: Empfehlungen

**Stand:** 17.12.2026 · Version 0.41 · freigegeben von Carsten 17.12.2026 („0.41 freigeben“)
(Einzelheiten: `docs/10_SEO_Agent.md`, Abschnitte 5, 7 und 9)

**Commit:** Version 0.41: SEO-Agent Teil 2 – Empfehlungen mit Status, OpenAI-Formulierung, Regel für veraltete Google-Angaben, schnellere URL-Prüfung

## Was ändert sich?

- **Empfehlungen** im Reiter „SEO-Agent“ (direkt nach den Kennzahlen): Aus den Befunden entstehen nach festen Regeln
  Empfehlungen, **je Befund und Seitentyp gebündelt** (z. B. „Titles zu lang“ für alle Spielseiten = eine Zeile mit
  Anzahl, Beispielen und „Was tun“). Dringlichkeit aus den Regeln: hoch (verhindert Erreichbarkeit oder Indexierung),
  mittel (Qualitätsmangel), niedrig (geringe Wirkung, z. B. externe Links oder „wartet auf Google“).
- **Status:** Offen · In Arbeit · Erledigt · Bewusst belassen. Ändern unter „Status einer Empfehlung ändern“; der
  Reiter schreibt nur eine Anfrage, der Import-Dienst trägt sie **innerhalb einer Minute** ein. Der Agent setzt
  „Erledigt (behoben erkannt am …)“ selbst, wenn ein Befund verschwindet, und öffnet die Empfehlung wieder, wenn er in
  neueren Daten zurückkommt.
- **OpenAI formuliert nur die Texte** (Deutsch und Englisch), nie Status, Dringlichkeit oder Zahlen. Neu formuliert
  wird nur, wenn sich die Fakten ändern (rund 30 Anfragen beim ersten Mal, danach meist keine). **Ohne Schlüssel
  oder bei einem Fehler gelten die Regeltexte** – 0.41 läuft also auch ohne OpenAI. Im Reiter steht „Formuliert mit
  OpenAI (gpt-5.4-mini)“ bzw. der Grund, warum nicht.
- **Regel für veraltete Angaben von Google** (die 647 Spielseiten „Durch noindex ausgeschlossen“): War Google zuletzt
  vor unserem Crawler-Lauf auf der Seite und ist sie heute indexierbar, ist das eine **Warnung** „wartet auf erneuten
  Besuch von Google“ statt ein Fehler.
- **Schnellere URL-Prüfung:** 5 Anfragen gleichzeitig statt einzeln (vorher 2 h 17 min, erwartet rund 30 min); der
  Montag prüft nur noch, was am Sonntag nicht drankam.
- **Verlauf** (aufklappbar): Score und Teilwerte je Woche, alle Statusänderungen. **CSV** der vollständigen Listen.
  „Nicht indexiert“ zeigt „davon … warten auf Google“, die Überschrift „Seiten ohne Indexierung“ die Aufteilung;
  „Performance 100“ bricht nicht mehr um.
- **Zur Freigabe:** die englischen Regeltexte (A21) in `app/seo_agent/empfehlungen.py`. Im Dashboard erscheinen sie
  nicht; sichtbar werden sie mit der Showcase-Seite 0.42 – bitte bis dahin ansehen.

## Vor dem Einspielen (einmalig, freiwillig)

OpenAI-Schlüssel nach `docs/01_Technisches_Setup.md`, Abschnitt 6.10, **Schritt 5** in `.env` eintragen (Projekt
`soccer-intelligence`, Monatsbudget, automatisches Aufladen aus; Befehl ohne Anzeige des Schlüssels). Geht auch
später; bis dahin gelten die Regeltexte.

## Einspielen

```bash
bash /docker/football-dashboard/tools/einspielen.sh github
```

(Am besten in `screen -S einspielen`, falls die Verbindung abreisst.)

## Erwartungswerte

- Alle Tests bestanden, keine Fehler (lokal 1058, ganze Suite wie auf GitHub; auf dem Server wie gewohnt etwas
  weniger). Dashboard-Fusszeile: „Version 0.41 – SEO-Agent: Empfehlungen“.
- **Zugangsprüfung** beim Einspielen: jetzt **fünf** Zeilen – die vier bisherigen „… in Ordnung“ und
  „OpenAI: in Ordnung – Modell gpt-5.4-mini verfügbar.“ (ohne Schlüssel: „OpenAI: nicht eingerichtet …“, nur ein
  Hinweis). Bei „FEHLER OpenAI: Das Modell … ist unbekannt“ mir die Zeile schicken (dann stellen wir das Modell um).
- Keine neuen Alarme. Die Empfehlungen erscheinen nach dem **nächsten Lauf** des Agenten (spätestens Search Console
  morgen 07:30) – sofort mit dem Bericht von Hand (siehe unten, unter 1 min).

## Im Browser prüfen

1. **Empfehlungen sofort erzeugen** (unter 1 min; mit OpenAI-Schlüssel etwas länger):
   ```bash
   docker exec soccer-import python -m seo_agent.lauf bericht
   ```
   Dashboard → „SEO-Agent“: Block **Empfehlungen** mit Zeilen wie „Titles sind zu lang oder zu kurz (Ziel 30–60
   Zeichen, gefunden …)“ je Seitentyp (Spielseite, Archiv, Spieltag, Kontakt) und „Google kennt noch einen alten Stand
   mit Sperre …“ (Spielseite, Dringlichkeit niedrig). Darüber die Zählung nach Dringlichkeit und der Hinweis
   „Formuliert mit OpenAI (gpt-5.4-mini)“ bzw. „Texte aus den Regeln des Agenten“.
2. **Indexierungsstatus:** in „Prüfungen“ jetzt **Warnung** (vorher Fehler) mit „… warten auf erneuten Besuch von
   Google“; Kennzahl „Nicht indexiert (davon … warten auf Google)“. Score dadurch etwa +3.
3. **Status ändern:** „Status einer Empfehlung ändern“ aufklappen, eine Empfehlung wählen, „Bewusst belassen“, Notiz
   „Test“, speichern. Nach höchstens einer Minute die Seite neu laden: Die Zeile steht unter „Erledigt und bewusst
   belassen“ mit der Notiz; im „Verlauf“ die Änderung „Offen → Bewusst belassen“, durch Dashboard. Danach gern
   wieder auf „Offen“ stellen.
4. **CSV:** in „Indexierung“ „Vollständige Liste als CSV“ herunterladen und in Excel öffnen – Umlaute und Spalten
   korrekt.
5. **Schnellere URL-Prüfung:** kommt von selbst am Sonntag 20.12. 05:00 (erwartet rund 30 min statt 2 h 17 min) und
   Montag 21.12. 05:00 (nur der Rest, wenige Minuten). Laufzeit unter „Prüfläufe“ – bitte am Montag kurz melden.
