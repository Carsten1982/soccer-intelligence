"""Auswahl der Top Anomalien (KPI-Regelwerk, Abschnitt 2.6; seit Version 0.19 nach Prognosewert, seit 0.20 Signalqualität).

- Grundlage: je aktiver Liga der zeitlich nächste Block (anstehender Spieltag samt Sonderspielen an seinen Tagen bzw.
  Sonderspiele davor, höchstens 14 Tage entfernt), nur Spiele mit Werten (core/anzeige.py). Seit 0.20 bleiben
  angepfiffene Spiele mit den Werten ihres Schnappschusses in der Auswahl: Die Liste steht vor dem ersten Anpfiff
  fest und bleibt bis zum Ende des Blocks, gespielte Spiele ausgegraut; es rückt keines nach.
- Auffällig ist eine Kennzahl KPI 02–09, wenn ihre Abweichung über der Schwelle ihrer Liga liegt (schwellen.toml);
  sie trägt die Signalqualität stark / mittel / gering. Ausgeschlossen: vorläufige Werte, verschobene/abgesagte Spiele.
- Pro Begegnung ein Eintrag: die Kennzahl mit der höchsten Signalqualität, dann der grössten Abweichung (gerundet),
  bei Gleichstand die kleinere KPI-Nummer.
- Rangfolge: stark vor mittel vor gering; innerhalb einer Stufe grösste Abweichung; dann früheres „Datum von“,
  Reihenfolge der Ligen in der Konfiguration und im Spielplan.
- Liga-Mix: höchstens zwei Einträge je Liga; seit 0.36 auch höchstens zwei je Wetttyp (KPI), Entscheid Carsten
  01.12.2026. Ist der beste Wetttyp einer Begegnung schon zweimal vergeben, tritt sie mit ihrer nächstbesten
  Auffälligkeit an. Sobald ein Eintrag wegen einer Grenze übersprungen wurde, kommen weitere nur noch mit der
  Signalqualität „stark“ dazu; reicht das nicht für vier, wird ohne Grenzen in der Rangfolge aufgefüllt (z. B. ein
  drittes „Über 2,5 Tore“). Höchstens vier Einträge; gibt es weniger Auffälligkeiten, werden weniger angezeigt.

Die Auswahl ist reine Logik ohne Oberfläche und gilt auch für die Website (Startseite).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .fixtures import INACTIVE_STATUS
from .kpis import HIGH, LEVELS, LOW, RANK, KpiResult, MatchKpis

# KPIs, die in die Auswahl einfliessen (Schlüssel = Attribut in MatchKpis), in der Reihenfolge der KPI-Nummer.
TOP_KPIS = {
    "kpi02": "KPI 02 – Erwartete Tore", "kpi03": "KPI 03 – Over 2.5 Goals", "kpi04": "KPI 04 – Gelbe Karten",
    "kpi05": "KPI 05 – Ecken", "kpi06": "KPI 06 – Tore 1. Halbzeit", "kpi07": "KPI 07 – Tore 2. Halbzeit",
    "kpi08": "KPI 08 – Beide Teams treffen", "kpi09": "KPI 09 – Schüsse aufs Tor",
}
MAX_ENTRIES = 4
MAX_PER_LEAGUE = 2           # Liga-Mix (Entscheidung Carsten 18.11.2026)
MAX_PER_KPI = 2              # Wetttyp-Mix (seit 0.36, Entscheidung Carsten 01.12.2026)
NO_ANOMALIES_TEXT = "Für die anstehenden Spiele liegen keine Auffälligkeiten vor."
LOW_HINT = "Ergänzt mit Spielen geringer Verlässlichkeit."


@dataclass(frozen=True)
class Candidate:
    """Eine Begegnung des aktuellen Spieltags mit ihren KPI-Ergebnissen."""
    league: str
    league_order: int        # Reihenfolge der Liga in der Konfiguration
    season: str
    matchday: int
    datum_von: date
    file_order: int          # Reihenfolge der Begegnung im Spielplan-Blatt
    home: str
    away: str
    status: str
    kpis: MatchKpis | None   # None bei verschobenen/abgesagten Spielen
    when: str = ""           # Datum und Anstoss für die Karte („Sa 21.11. · 18:30“, seit 0.16)
    played: bool = False     # gespielt (ab Anpfiff + 2 Stunden): Karte ausgegraut (seit 0.20)


@dataclass(frozen=True)
class TopEntry:
    rank: int
    candidate: Candidate
    kpi_key: str
    kpi_name: str
    result: KpiResult


def _eligible(result: KpiResult) -> bool:
    return result.anomalie in LEVELS and not result.vorlaeufig and result.abweichung_rund is not None


def _sort_key(c: Candidate, result: KpiResult, kpi_order: int) -> tuple:
    return (
        -RANK[result.anomalie],                     # 1. stark vor mittel vor gering
        -abs(result.abweichung_rund),               # 2. grösster Betrag zuerst
        c.datum_von,                                # 3. früheres Spieldatum
        c.league_order, c.file_order,               # 4. Reihenfolge im Spielplan
        kpi_order,                                  # bei Gleichstand in einer Begegnung: kleinere KPI-Nummer
    )


def select_top(candidates: list[Candidate], max_entries: int = MAX_ENTRIES,
               max_per_league: int = MAX_PER_LEAGUE, max_per_kpi: int = MAX_PER_KPI) -> list[TopEntry]:
    """Regelwerk 2.6: höchstens ein Eintrag je Begegnung, höchstens max_per_league je Liga und max_per_kpi je
    Wetttyp. Ablauf: alle Auffälligkeiten aller Begegnungen in der Rangfolge durchgehen (die beste einer Begegnung
    zuerst, sonst ihre nächstbeste); was an einer Grenze scheitert, wird übersprungen. Danach nur noch „stark“
    (Ersatz, Entscheid Carsten 01.12.2026). Fehlen dann noch Einträge, wird ohne Grenzen in der Rangfolge aufgefüllt
    (je Begegnung ihre beste noch mögliche Auffälligkeit)."""
    options: list[tuple[tuple, Candidate, str]] = []
    for c in candidates:
        if c.kpis is None or c.status in INACTIVE_STATUS:
            continue
        for order, key in enumerate(TOP_KPIS):
            result = getattr(c.kpis, key)
            if _eligible(result):
                options.append((_sort_key(c, result, order), c, key))
    options.sort(key=lambda o: o[0])
    chosen: list[tuple[tuple, Candidate, str]] = []
    used: set[int] = set()
    per_league: dict[str, int] = {}
    per_kpi: dict[str, int] = {}
    uebersprungen = False
    for item in options:                                               # 1. mit Grenzen
        if len(chosen) >= max_entries:
            break
        _, c, key = item
        if id(c) in used:
            continue
        if uebersprungen and getattr(c.kpis, key).anomalie != HIGH:   # Ersatz nur mit „stark“
            continue
        if per_league.get(c.league, 0) >= max_per_league or per_kpi.get(key, 0) >= max_per_kpi:
            uebersprungen = True
            continue
        chosen.append(item)
        used.add(id(c))
        per_league[c.league] = per_league.get(c.league, 0) + 1
        per_kpi[key] = per_kpi.get(key, 0) + 1
    for item in options:                                               # 2. auffüllen ohne Grenzen
        if len(chosen) >= max_entries:
            break
        if id(item[1]) not in used:
            chosen.append(item)
            used.add(id(item[1]))
    chosen.sort(key=lambda o: o[0])
    return [
        TopEntry(rank=i, candidate=c, kpi_key=key, kpi_name=TOP_KPIS[key], result=getattr(c.kpis, key))
        for i, (_, c, key) in enumerate(chosen, start=1)
    ]


def has_low(entries: list[TopEntry]) -> bool:
    """Enthält die Auswahl Einträge mit Signalqualität „gering“ (Hinweis über der Liste)?"""
    return any(e.result.anomalie == LOW for e in entries)
