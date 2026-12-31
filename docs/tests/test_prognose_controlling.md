# Testfall Prognose-Controlling (Regelwerk 11.6)

**Stand:** 31.12.2026 · **Status:** Bestätigt durch Carsten am 31.12.2026 (mit R1 und R2)
**Regelwerk:** `03_KPI_Regelwerk.md`, Abschnitt 11.6 (Entscheide 30./31.12.2026; R1 und R2 bestätigt 31.12.2026)
**Datenbasis:** `tests/referenz/Database-Soccer-Intelligence_451348b6.xlsx`, SHA-256
`451348b6550b91f4df3a26450a26d205e76f69c13ac520d080d3a427ff084904` (Stand 10.11.2026, laufende Saison 2026/27 mit 9–12
Spieltagen) · **Schwellen:** `app/config/schwellen.toml` (Grundlage 2019/20–2025/26, Freigabe 18.11.2026)

Die echte Datenbank ist neuer (Stand Ende Dezember); die Zahlen der Showcase-Seite werden darum andere sein. Dieser
Testfall prüft die **Regeln** mit einem festen Datenstand. Hinweis: Die Referenz-Datenbank vom 10.11. ist nicht ganz die
bereinigte Fassung, aus der `schwellen.toml` am 18.11. hergeleitet wurde; einzelne Vorjahreszahlen weichen darum leicht
von `spiele` / `trefferquote` in der Datei ab (z. B. Premier League, Gelbe Karten, mehr: 728 statt 723 Spiele).

---

## 1. Statuslogik mit festen Zahlen (ohne Datenbank)

Eingaben: Voraussagen n, Trefferquote q, Ø Vorjahre, schwächstes und bestes Vorjahr, rechter Rand der Spanne.
Alle Werte auf zwei Stellen gerundet, Abweichung = q − Ø.

| Fall | n | q | Ø | schwächstes | bestes | Spanne rechts | Abweichung | Erwartet | Geprüfte Regel |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 19 | 40,00 | 60,00 | 55,00 | 66,00 | – | – | zu wenige Daten | unter 20 Voraussagen |
| S2 | 20 | 60,00 (12/20) | 60,00 | 55,00 | 66,00 | 78,12 | 0,00 | im Rahmen | Normalfall |
| S3 | 20 | 50,00 (10/20) | 60,00 | 55,00 | 66,00 | 70,07 | −10,00 | beobachten | unter schwächstem, −5 Pp., Spanne reicht bis Ø |
| S4 | 50 | 40,00 (20/50) | 60,00 | 55,00 | 66,00 | 53,82 | −20,00 | **Handlungsbedarf** | zusätzlich ganze Spanne unter Ø |
| S5 | 20 | 55,00 (11/20) | 60,00 | 55,00 | 66,00 | 74,18 | −5,00 | im Rahmen | **gleich** dem schwächsten Vorjahr ist nicht „unter“ |
| S6 | 20 | 55,00 (11/20) | 60,00 | 58,00 | 66,00 | 74,18 | −5,00 | beobachten | genau −5,00 Pp. zählt |
| S7 | 20 | 55,01 | 60,00 | 58,00 | 66,00 | – | −4,99 | im Rahmen | knapp unter 5 Pp. zählt nicht |
| S8 | 20 | 70,00 (14/20) | 60,00 | 55,00 | 66,00 | 85,45 | +10,00 | über den Vorjahren | über bestem und +5 Pp. |
| S9 | 20 | 66,00 | 60,00 | 55,00 | 66,00 | – | +6,00 | im Rahmen | **gleich** dem besten Vorjahr ist nicht „über“ |
| S10 | 20 | 64,00 | 60,00 | 55,00 | 63,00 | – | +4,00 | im Rahmen | über bestem, aber unter 5 Pp. |
| S11 | 50 | 40,00 (20/50) | 60,00 | – | – | 53,82 | −20,00 | Handlungsbedarf | R1: kein Vorjahr mit ≥ 20 Voraussagen → nur Abweichung und Spanne |
| S12 | 40 | 50,00 (20/40) | 60,00 | 55,00 | 66,00 | 64,80 | −10,00 | beobachten | rechter Rand 64,80 ≥ Ø |

---

## 2. Echte Zeilen (Referenz-Datenbank, alle 23 Kombinationen mit Signal)

Abgeschlossene Spieltage 2026/27: Bundesliga 9, Premier League 10, Serie A 11, LaLiga 12 → **Warnhinweis** für
Bundesliga, Premier League und Serie A, **nicht** für LaLiga (genau 12 zählt nicht mehr als „weniger als 12“).

Schwächstes / bestes Vorjahr nach R1 (nur Saisons mit mindestens 20 Voraussagen).

| Liga | Kennzahl | Richtung | Stufe | Vorjahre | Ø | schwächstes | bestes | 2026/27 | Quote | Spanne | Abw. | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bundesliga | Gelbe Karten | mehr | gering | 291/558 | 52,15 | 36,51 | 58,97 | 10/15 | 66,67 | 41,71–84,82 | 14,52 | **zu wenige Daten** |
| Bundesliga | Erwartete Tore 1. Halbzeit | weniger | mittel | 390/610 | 63,93 | 59,49 | 72,22 | 3/3 | 100,00 | 43,85–100,00 | 36,07 | **zu wenige Daten** |
| Bundesliga | Beide Teams treffen | weniger | stark | 35/55 | 63,64 | – | – | 0/0 | – | – | – | **zu wenige Daten** |
| Bundesliga | Erwartete Schüsse aufs Tor | mehr | stark | 57/87 | 65,52 | 61,90 | 69,57 | 6/10 | 60,00 | 31,27–83,18 | −5,52 | **zu wenige Daten** |
| Bundesliga | Erwartete Schüsse aufs Tor | weniger | stark | 143/227 | 63,00 | 50,00 | 77,42 | 0/0 | – | – | – | **zu wenige Daten** |
| Premier League | Erwartete Tore | weniger | mittel | 323/568 | 56,87 | 45,83 | 65,22 | 8/11 | 72,73 | 43,44–90,25 | 15,86 | **zu wenige Daten** |
| Premier League | Über 2,5 Tore | mehr | stark | 184/289 | 63,67 | 55,56 | 68,29 | 1/6 | 16,67 | 3,01–56,35 | −47,00 | **zu wenige Daten** |
| Premier League | Gelbe Karten | mehr | mittel | 399/728 | 54,81 | 43,02 | 60,42 | 17/23 | 73,91 | 53,53–87,45 | 19,10 | **über den Vorjahren** |
| Premier League | Erwartete Tore 1. Halbzeit | weniger | stark | 173/240 | 72,08 | 58,62 | 81,25 | 12/12 | 100,00 | 75,75–100,00 | 27,92 | **zu wenige Daten** |
| Premier League | Beide Teams treffen | mehr | stark | 160/254 | 62,99 | 53,19 | 78,95 | 4/8 | 50,00 | 21,52–78,48 | −12,99 | **zu wenige Daten** |
| Premier League | Erwartete Schüsse aufs Tor | mehr | mittel | 165/285 | 57,89 | 46,88 | 64,81 | 3/9 | 33,33 | 12,06–64,58 | −24,56 | **zu wenige Daten** |
| Serie A | Erwartete Tore | weniger | stark | 204/328 | 62,20 | 48,48 | 71,64 | 4/7 | 57,14 | 25,05–84,18 | −5,06 | **zu wenige Daten** |
| Serie A | Über 2,5 Tore | mehr | stark | 186/304 | 61,18 | 57,14 | 68,18 | 5/6 | 83,33 | 43,65–96,99 | 22,15 | **zu wenige Daten** |
| Serie A | Gelbe Karten | weniger | stark | 275/455 | 60,44 | 52,38 | 75,81 | 19/29 | 65,52 | 47,35–80,06 | 5,08 | **im Rahmen** |
| Serie A | Ecken | mehr | mittel | 140/252 | 55,56 | 37,50 | 75,76 | 8/11 | 72,73 | 43,44–90,25 | 17,17 | **zu wenige Daten** |
| Serie A | Ecken | weniger | stark | 197/317 | 62,15 | 54,05 | 67,35 | 5/7 | 71,43 | 35,89–91,78 | 9,28 | **zu wenige Daten** |
| Serie A | Erwartete Schüsse aufs Tor | weniger | stark | 189/292 | 64,73 | 60,53 | 74,51 | 3/3 | 100,00 | 43,85–100,00 | 35,27 | **zu wenige Daten** |
| LaLiga | Erwartete Tore | mehr | stark | 138/229 | 60,26 | 50,00 | 73,68 | 10/14 | 71,43 | 45,35–88,28 | 11,17 | **zu wenige Daten** |
| LaLiga | Über 2,5 Tore | mehr | stark | 122/203 | 60,10 | 46,51 | 72,09 | 21/28 | 75,00 | 56,64–87,32 | 14,90 | **über den Vorjahren** |
| LaLiga | Gelbe Karten | mehr | stark | 109/177 | 61,58 | 51,28 | 80,77 | 5/6 | 83,33 | 43,65–96,99 | 21,75 | **zu wenige Daten** |
| LaLiga | Gelbe Karten | weniger | mittel | 416/702 | 59,26 | 48,42 | 65,32 | 18/29 | 62,07 | 44,00–77,31 | 2,81 | **im Rahmen** |
| LaLiga | Erwartete Schüsse aufs Tor | mehr | stark | 222/365 | 60,82 | 56,41 | 70,37 | 13/24 | 54,17 | 35,07–72,11 | −6,65 | **beobachten** |
| LaLiga | Erwartete Schüsse aufs Tor | weniger | stark | 231/357 | 64,71 | 57,89 | 70,49 | 5/8 | 62,50 | 30,57–86,32 | −2,21 | **zu wenige Daten** |

**Was R1 hier ändert** (Vergleich, warum R1 nötig ist): Ohne R1 (alle Saisons zählen, auch mit 1 bis 19 Voraussagen) wäre bei LaLiga, Über 2,5 Tore,
mehr, das beste Vorjahr 82,35 % (2022/23 mit 14 von 17) statt 72,09 %, und der Status „im Rahmen“ statt „über den
Vorjahren“. Bei Serie A, Über 2,5 Tore, mehr, wäre das schwächste Vorjahr 0,00 % (2025/26 mit 0 von 1).

Die übrigen 41 Kombinationen haben **kein Signal**.

---

## 3. Gesamt und je Signalstufe (gepoolt)

| | Vorjahre | Ø | 2026/27 | Trefferquote |
|---|---|---|---|---|
| Gesamt (23 Zeilen) | 4749/7882 | 60,25 | 180/269 | 66,91 |
| stark (16) | 2625/4179 | 62,81 | 113/168 | 67,26 |
| mittel (6) | 1833/3145 | 58,28 | 57/86 | 66,28 |
| gering (1) | 291/558 | 52,15 | 10/15 | 66,67 |

---

## 4. Erwartete Werte als JSON (für automatische Tests)

```json
{
 "spieltage_laufend": {"Bundesliga": 9, "LaLiga": 12, "Premier League": 10, "Serie A": 11},
 "zeilen": [
  {"liga": "Bundesliga", "kpi": "kpi04", "richtung": "mehr", "stufe": "gering", "vorjahre_je_saison": {"2019/2020": [64, 113], "2020/2021": [23, 63], "2021/2022": [46, 78], "2022/2023": [44, 89], "2023/2024": [41, 74], "2024/2025": [28, 55], "2025/2026": [45, 86]}, "vorjahre": [291, 558], "durchschnitt": 52.15, "schwaechstes": 36.51, "bestes": 58.97, "laufend": [10, 15], "trefferquote": 66.67, "spanne": [41.71, 84.82], "abweichung": 14.52, "status": "zu wenige Daten"},
  {"liga": "Bundesliga", "kpi": "kpi06", "richtung": "weniger", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [60, 85], "2020/2021": [65, 90], "2021/2022": [57, 95], "2022/2023": [56, 92], "2023/2024": [47, 79], "2024/2025": [53, 87], "2025/2026": [52, 82]}, "vorjahre": [390, 610], "durchschnitt": 63.93, "schwaechstes": 59.49, "bestes": 72.22, "laufend": [3, 3], "trefferquote": 100.0, "spanne": [43.85, 100.0], "abweichung": 36.07, "status": "zu wenige Daten"},
  {"liga": "Bundesliga", "kpi": "kpi08", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [3, 6], "2020/2021": [13, 19], "2021/2022": [5, 7], "2022/2023": [3, 4], "2023/2024": [4, 5], "2024/2025": [5, 10], "2025/2026": [2, 4]}, "vorjahre": [35, 55], "durchschnitt": 63.64, "schwaechstes": null, "bestes": null, "laufend": [0, 0], "trefferquote": null, "spanne": [null, null], "abweichung": null, "status": "zu wenige Daten"},
  {"liga": "Bundesliga", "kpi": "kpi09", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [3, 6], "2020/2021": [2, 3], "2021/2022": [13, 21], "2022/2023": [16, 23], "2023/2024": [6, 10], "2024/2025": [6, 7], "2025/2026": [11, 17]}, "vorjahre": [57, 87], "durchschnitt": 65.52, "schwaechstes": 61.9, "bestes": 69.57, "laufend": [6, 10], "trefferquote": 60.0, "spanne": [31.27, 83.18], "abweichung": -5.52, "status": "zu wenige Daten"},
  {"liga": "Bundesliga", "kpi": "kpi09", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [17, 30], "2020/2021": [19, 35], "2021/2022": [12, 22], "2022/2023": [31, 41], "2023/2024": [24, 31], "2024/2025": [26, 40], "2025/2026": [14, 28]}, "vorjahre": [143, 227], "durchschnitt": 63.0, "schwaechstes": 50.0, "bestes": 77.42, "laufend": [0, 0], "trefferquote": null, "spanne": [null, null], "abweichung": null, "status": "zu wenige Daten"},
  {"liga": "Premier League", "kpi": "kpi02", "richtung": "weniger", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [47, 91], "2020/2021": [58, 98], "2021/2022": [40, 71], "2022/2023": [46, 80], "2023/2024": [39, 64], "2024/2025": [60, 92], "2025/2026": [33, 72]}, "vorjahre": [323, 568], "durchschnitt": 56.87, "schwaechstes": 45.83, "bestes": 65.22, "laufend": [8, 11], "trefferquote": 72.73, "spanne": [43.44, 90.25], "abweichung": 15.86, "status": "zu wenige Daten"},
  {"liga": "Premier League", "kpi": "kpi03", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [7, 10], "2020/2021": [9, 16], "2021/2022": [15, 27], "2022/2023": [28, 41], "2023/2024": [81, 122], "2024/2025": [42, 64], "2025/2026": [2, 9]}, "vorjahre": [184, 289], "durchschnitt": 63.67, "schwaechstes": 55.56, "bestes": 68.29, "laufend": [1, 6], "trefferquote": 16.67, "spanne": [3.01, 56.35], "abweichung": -47.0, "status": "zu wenige Daten"},
  {"liga": "Premier League", "kpi": "kpi04", "richtung": "mehr", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [50, 101], "2020/2021": [37, 86], "2021/2022": [63, 117], "2022/2023": [66, 115], "2023/2024": [58, 96], "2024/2025": [48, 84], "2025/2026": [77, 129]}, "vorjahre": [399, 728], "durchschnitt": 54.81, "schwaechstes": 43.02, "bestes": 60.42, "laufend": [17, 23], "trefferquote": 73.91, "spanne": [53.53, 87.45], "abweichung": 19.1, "status": "über den Vorjahren"},
  {"liga": "Premier League", "kpi": "kpi06", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [23, 34], "2020/2021": [35, 44], "2021/2022": [27, 41], "2022/2023": [26, 32], "2023/2024": [19, 26], "2024/2025": [26, 34], "2025/2026": [17, 29]}, "vorjahre": [173, 240], "durchschnitt": 72.08, "schwaechstes": 58.62, "bestes": 81.25, "laufend": [12, 12], "trefferquote": 100.0, "spanne": [75.75, 100.0], "abweichung": 27.92, "status": "zu wenige Daten"},
  {"liga": "Premier League", "kpi": "kpi08", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [22, 36], "2020/2021": [27, 47], "2021/2022": [20, 33], "2022/2023": [25, 47], "2023/2024": [30, 38], "2024/2025": [12, 17], "2025/2026": [24, 36]}, "vorjahre": [160, 254], "durchschnitt": 62.99, "schwaechstes": 53.19, "bestes": 78.95, "laufend": [4, 8], "trefferquote": 50.0, "spanne": [21.52, 78.48], "abweichung": -12.99, "status": "zu wenige Daten"},
  {"liga": "Premier League", "kpi": "kpi09", "richtung": "mehr", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [25, 39], "2020/2021": [35, 54], "2021/2022": [26, 46], "2022/2023": [20, 40], "2023/2024": [35, 55], "2024/2025": [9, 19], "2025/2026": [15, 32]}, "vorjahre": [165, 285], "durchschnitt": 57.89, "schwaechstes": 46.88, "bestes": 64.81, "laufend": [3, 9], "trefferquote": 33.33, "spanne": [12.06, 64.58], "abweichung": -24.56, "status": "zu wenige Daten"},
  {"liga": "Serie A", "kpi": "kpi02", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [14, 28], "2020/2021": [29, 47], "2021/2022": [48, 67], "2022/2023": [31, 48], "2023/2024": [33, 48], "2024/2025": [33, 57], "2025/2026": [16, 33]}, "vorjahre": [204, 328], "durchschnitt": 62.2, "schwaechstes": 48.48, "bestes": 71.64, "laufend": [4, 7], "trefferquote": 57.14, "spanne": [25.05, 84.18], "abweichung": -5.06, "status": "zu wenige Daten"},
  {"liga": "Serie A", "kpi": "kpi03", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [60, 91], "2020/2021": [56, 98], "2021/2022": [45, 66], "2022/2023": [4, 12], "2023/2024": [10, 18], "2024/2025": [11, 18], "2025/2026": [0, 1]}, "vorjahre": [186, 304], "durchschnitt": 61.18, "schwaechstes": 57.14, "bestes": 68.18, "laufend": [5, 6], "trefferquote": 83.33, "spanne": [43.65, 96.99], "abweichung": 22.15, "status": "zu wenige Daten"},
  {"liga": "Serie A", "kpi": "kpi04", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [42, 63], "2020/2021": [43, 65], "2021/2022": [34, 61], "2022/2023": [32, 60], "2023/2024": [47, 62], "2024/2025": [44, 81], "2025/2026": [33, 63]}, "vorjahre": [275, 455], "durchschnitt": 60.44, "schwaechstes": 52.38, "bestes": 75.81, "laufend": [19, 29], "trefferquote": 65.52, "spanne": [47.35, 80.06], "abweichung": 5.08, "status": "im Rahmen"},
  {"liga": "Serie A", "kpi": "kpi05", "richtung": "mehr", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [13, 29], "2020/2021": [25, 33], "2021/2022": [20, 31], "2022/2023": [20, 40], "2023/2024": [35, 51], "2024/2025": [15, 36], "2025/2026": [12, 32]}, "vorjahre": [140, 252], "durchschnitt": 55.56, "schwaechstes": 37.5, "bestes": 75.76, "laufend": [8, 11], "trefferquote": 72.73, "spanne": [43.44, 90.25], "abweichung": 17.17, "status": "zu wenige Daten"},
  {"liga": "Serie A", "kpi": "kpi05", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [22, 36], "2020/2021": [34, 54], "2021/2022": [20, 37], "2022/2023": [33, 49], "2023/2024": [25, 41], "2024/2025": [41, 66], "2025/2026": [22, 34]}, "vorjahre": [197, 317], "durchschnitt": 62.15, "schwaechstes": 54.05, "bestes": 67.35, "laufend": [5, 7], "trefferquote": 71.43, "spanne": [35.89, 91.78], "abweichung": 9.28, "status": "zu wenige Daten"},
  {"liga": "Serie A", "kpi": "kpi09", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [3, 11], "2020/2021": [30, 45], "2021/2022": [46, 76], "2022/2023": [28, 43], "2023/2024": [25, 35], "2024/2025": [38, 51], "2025/2026": [19, 31]}, "vorjahre": [189, 292], "durchschnitt": 64.73, "schwaechstes": 60.53, "bestes": 74.51, "laufend": [3, 3], "trefferquote": 100.0, "spanne": [43.85, 100.0], "abweichung": 35.27, "status": "zu wenige Daten"},
  {"liga": "LaLiga", "kpi": "kpi02", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [12, 22], "2020/2021": [14, 28], "2021/2022": [21, 39], "2022/2023": [26, 39], "2023/2024": [17, 30], "2024/2025": [28, 38], "2025/2026": [20, 33]}, "vorjahre": [138, 229], "durchschnitt": 60.26, "schwaechstes": 50.0, "bestes": 73.68, "laufend": [10, 14], "trefferquote": 71.43, "spanne": [45.35, 88.28], "abweichung": 11.17, "status": "zu wenige Daten"},
  {"liga": "LaLiga", "kpi": "kpi03", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [11, 21], "2020/2021": [6, 11], "2021/2022": [13, 27], "2022/2023": [14, 17], "2023/2024": [20, 43], "2024/2025": [31, 43], "2025/2026": [27, 41]}, "vorjahre": [122, 203], "durchschnitt": 60.1, "schwaechstes": 46.51, "bestes": 72.09, "laufend": [21, 28], "trefferquote": 75.0, "spanne": [56.64, 87.32], "abweichung": 14.9, "status": "über den Vorjahren"},
  {"liga": "LaLiga", "kpi": "kpi04", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [10, 14], "2020/2021": [13, 16], "2021/2022": [28, 45], "2022/2023": [5, 17], "2023/2024": [21, 26], "2024/2025": [12, 20], "2025/2026": [20, 39]}, "vorjahre": [109, 177], "durchschnitt": 61.58, "schwaechstes": 51.28, "bestes": 80.77, "laufend": [5, 6], "trefferquote": 83.33, "spanne": [43.65, 96.99], "abweichung": 21.75, "status": "zu wenige Daten"},
  {"liga": "LaLiga", "kpi": "kpi04", "richtung": "weniger", "stufe": "mittel", "vorjahre_je_saison": {"2019/2020": [53, 83], "2020/2021": [81, 124], "2021/2022": [46, 95], "2022/2023": [60, 103], "2023/2024": [56, 97], "2024/2025": [76, 121], "2025/2026": [44, 79]}, "vorjahre": [416, 702], "durchschnitt": 59.26, "schwaechstes": 48.42, "bestes": 65.32, "laufend": [18, 29], "trefferquote": 62.07, "spanne": [44.0, 77.31], "abweichung": 2.81, "status": "im Rahmen"},
  {"liga": "LaLiga", "kpi": "kpi09", "richtung": "mehr", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [31, 50], "2020/2021": [33, 55], "2021/2022": [42, 73], "2022/2023": [26, 44], "2023/2024": [22, 39], "2024/2025": [38, 54], "2025/2026": [30, 50]}, "vorjahre": [222, 365], "durchschnitt": 60.82, "schwaechstes": 56.41, "bestes": 70.37, "laufend": [13, 24], "trefferquote": 54.17, "spanne": [35.07, 72.11], "abweichung": -6.65, "status": "beobachten"},
  {"liga": "LaLiga", "kpi": "kpi09", "richtung": "weniger", "stufe": "stark", "vorjahre_je_saison": {"2019/2020": [45, 67], "2020/2021": [29, 48], "2021/2022": [28, 45], "2022/2023": [22, 38], "2023/2024": [43, 61], "2024/2025": [43, 62], "2025/2026": [21, 36]}, "vorjahre": [231, 357], "durchschnitt": 64.71, "schwaechstes": 57.89, "bestes": 70.49, "laufend": [5, 8], "trefferquote": 62.5, "spanne": [30.57, 86.32], "abweichung": -2.21, "status": "zu wenige Daten"}
 ]
}
```
