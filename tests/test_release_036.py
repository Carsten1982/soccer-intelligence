"""Version 0.36: Auswahl der Top Anomalien mit Wetttyp-Mix (Regelwerk 2.6, Entscheid Carsten 01.12.2026).

M1 höchstens zwei Einträge je Wetttyp (KPI); die Begegnung tritt mit ihrer nächstbesten Auffälligkeit an.
M2 Ersatz für einen übersprungenen Eintrag nur mit Signalqualität „stark“; sonst wird ohne Grenzen aufgefüllt.
M3 Liga-Mix (höchstens zwei je Liga) gilt weiter; beide Grenzen zusammen.
"""

from core.kpis import HIGH, LOW, MEDIUM
from core.top import MAX_PER_KPI, select_top
from test_top import cand, names


def _typen(entries):
    return [e.kpi_key for e in entries]


def test_m1_hoechstens_zwei_je_wetttyp_mit_ausweichen():
    assert MAX_PER_KPI == 2
    top = select_top([cand("A", "L1", kpi03=(60.0, HIGH)), cand("B", "L2", kpi03=(55.0, HIGH)),
                      cand("C", "L3", kpi03=(50.0, HIGH), kpi05=(-20.0, HIGH)),   # weicht auf Ecken aus
                      cand("D", "L4", kpi03=(45.0, HIGH), kpi04=(30.0, HIGH))])   # weicht auf Karten aus
    assert names(top) == ["A", "B", "D", "C"]                     # Rangfolge nach Betrag: 30 vor 20
    assert _typen(top) == ["kpi03", "kpi03", "kpi04", "kpi05"]


def test_m2_ersatz_nur_mit_stark_sonst_drittes_gleiches():
    # Beispiel aus dem Entscheid: dreimal Über 2,5 stark, Ecken stark, Karten mittel
    top = select_top([cand("SA", "Serie A", kpi03=(60.0, HIGH)), cand("PL", "Premier League", kpi03=(55.0, HIGH)),
                      cand("LL", "LaLiga", kpi03=(50.0, HIGH)), cand("BL", "Bundesliga", kpi05=(-25.0, HIGH)),
                      cand("SA2", "Serie A", kpi04=(40.0, MEDIUM))])
    assert names(top) == ["SA", "PL", "LL", "BL"]                 # kein starker Ersatz → drittes Über 2,5
    assert _typen(top).count("kpi03") == 3


def test_m2_mittel_ersetzt_nicht_vor_dem_auffuellen():
    top = select_top([cand("A", "L1", kpi03=(60.0, HIGH)), cand("B", "L2", kpi03=(55.0, HIGH)),
                      cand("C", "L3", kpi03=(50.0, HIGH)), cand("D", "L4", kpi04=(30.0, MEDIUM)),
                      cand("E", "L5", kpi05=(20.0, LOW))])
    assert names(top) == ["A", "B", "C", "D"]                     # aufgefüllt in der Rangfolge: stark vor mittel


def test_m3_liga_und_wetttyp_zusammen():
    top = select_top([cand("A", "Serie A", kpi03=(60.0, HIGH)), cand("B", "Serie A", kpi05=(50.0, HIGH)),
                      cand("C", "Serie A", kpi04=(45.0, HIGH)), cand("D", "LaLiga", kpi03=(40.0, HIGH)),
                      cand("E", "LaLiga", kpi03=(35.0, HIGH), kpi08=(30.0, HIGH))])
    assert names(top) == ["A", "B", "D", "E"]                     # C: Serie A voll; E weicht auf Beide treffen aus
    assert _typen(top) == ["kpi03", "kpi05", "kpi03", "kpi08"]


def test_m3_ohne_konflikt_unveraendert():
    top = select_top([cand("A", "L1", kpi02=(22.0, HIGH)), cand("B", "L2", kpi04=(35.0, HIGH)),
                      cand("C", "L3", kpi05=(-12.0, MEDIUM))])
    assert names(top) == ["B", "A", "C"]
