"""Prognose-Controlling (Version 0.46; KPI-Regelwerk 11.6, Testfälle docs/tests/test_prognose_controlling.md).

Teil 1: Statuslogik mit festen Zahlen (S1–S12). Teil 2: Rechenweg mit erfundenen Fällen (abgeschlossene Spieltage,
R1, Verlauf, kein Signal, Summen). Teil 3: R2 (Vorschläge). Teil 4: echte Zeilen der Referenz-Datenbank 451348b6
(bestätigt von Carsten am 31.12.2026) – exakt die JSON-Werte des Testfalls.
"""

from __future__ import annotations

import json
import re
from decimal import Decimal as D
from pathlib import Path

import pandas as pd
import pytest

from conftest import LEAGUE_TEAMS, ROOT
from core import prognose as P
from core.thresholds import load_thresholds

TESTFALL = ROOT / "docs" / "tests" / "test_prognose_controlling.md"
LABEL = {P.WENIG: "zu wenige Daten", P.HANDLUNG: "Handlungsbedarf", P.BEOBACHTEN: "beobachten",
         P.UEBER: "über den Vorjahren", P.RAHMEN: "im Rahmen"}


# --- Teil 1: Statuslogik (Testfall, Abschnitt 1) ------------------------------------------------------------------

def _q(h, n):
    return P.quote(h, n)


STATUSFAELLE = [
    # Fall, n, q, Ø, schwächstes, bestes, rechter Rand, erwartet
    ("S1", 19, D("40.00"), D("60.00"), D("55.00"), D("66.00"), None, P.WENIG),
    ("S2", 20, _q(12, 20), D("60.00"), D("55.00"), D("66.00"), P.spanne(12, 20)[1], P.RAHMEN),
    ("S3", 20, _q(10, 20), D("60.00"), D("55.00"), D("66.00"), P.spanne(10, 20)[1], P.BEOBACHTEN),
    ("S4", 50, _q(20, 50), D("60.00"), D("55.00"), D("66.00"), P.spanne(20, 50)[1], P.HANDLUNG),
    ("S5", 20, _q(11, 20), D("60.00"), D("55.00"), D("66.00"), P.spanne(11, 20)[1], P.RAHMEN),
    ("S6", 20, _q(11, 20), D("60.00"), D("58.00"), D("66.00"), P.spanne(11, 20)[1], P.BEOBACHTEN),
    ("S7", 20, D("55.01"), D("60.00"), D("58.00"), D("66.00"), D("70.00"), P.RAHMEN),
    ("S8", 20, _q(14, 20), D("60.00"), D("55.00"), D("66.00"), P.spanne(14, 20)[1], P.UEBER),
    ("S9", 20, D("66.00"), D("60.00"), D("55.00"), D("66.00"), D("80.00"), P.RAHMEN),
    ("S10", 20, D("64.00"), D("60.00"), D("55.00"), D("63.00"), D("80.00"), P.RAHMEN),
    ("S11", 50, _q(20, 50), D("60.00"), None, None, P.spanne(20, 50)[1], P.HANDLUNG),
    ("S12", 40, _q(20, 40), D("60.00"), D("55.00"), D("66.00"), P.spanne(20, 40)[1], P.BEOBACHTEN),
]


@pytest.mark.parametrize("fall,n,q,schnitt,schwach,best,rechts,erwartet", STATUSFAELLE, ids=[f[0] for f in STATUSFAELLE])
def test_statuslogik(fall, n, q, schnitt, schwach, best, rechts, erwartet):
    assert P.status(n, q, schnitt, schwach, best, rechts) == erwartet


def test_spannen_der_statusfaelle_wie_im_testfall():
    """Die rechten Ränder der Tabelle in Abschnitt 1 (Wilson 95 %, zwei Stellen)."""
    assert [P.spanne(h, n)[1] for h, n in [(12, 20), (10, 20), (20, 50), (11, 20), (14, 20), (20, 40)]] == [
        D("78.12"), D("70.07"), D("53.82"), D("74.18"), D("85.45"), D("64.80")]


def test_quote_exakt_kaufmaennisch():
    """Dezimalarithmetik: 1 von 800 = 0,125 % → 0,13 (mit Gleitkomma wäre die Rundung zufällig)."""
    assert P.quote(1, 800) == D("0.13")
    assert P.quote(2, 3) == D("66.67") and P.quote(0, 5) == D("0.00") and P.quote(0, 0) is None


def test_saisons_aus_grundlage():
    assert P.saisons_aus("2019/2020-2025/2026") == [f"{j}/{j + 1}" for j in range(2019, 2026)]
    assert P.saisons_aus("2024/2025") == ["2024/2025"]
    assert P.saisons_aus("") == [] and P.saisons_aus("abc") == []


# --- Teil 2: Rechenweg mit erfundenen Fällen ---------------------------------------------------------------------

def _konfig(tmp_path, saisons="2019/2020-2021/2022"):
    (tmp_path / "s.toml").write_text(
        f'[grundlage]\nsaisons = "{saisons}"\nberechnet = "2026-11-18"\nfreigabe = "2026-11-18"\n\n'
        '[[schwelle]]\nliga = "Bundesliga"\nkpi = "kpi05"\nrichtung = "mehr"\nschwelle = 10\nsignalqualitaet = "stark"\n',
        encoding="utf-8")
    return load_thresholds(tmp_path / "s.toml", ["Bundesliga"])


def _faelle(saison, spieltag, n, treffer, dev=1500, kpi="kpi05", ohne_ergebnis=0):
    """n Fälle über der Schwelle (dev in Hundertsteln), davon `treffer` eingetroffen; dazu Fälle ohne Ergebnis."""
    rows = [("Bundesliga", saison, spieltag, True, i, kpi, dev, 1.0 if i < treffer else 0.0, 0.0) for i in range(n)]
    rows += [("Bundesliga", saison, spieltag, True, 900 + i, kpi, dev, float("nan"), float("nan"))
             for i in range(ohne_ergebnis)]
    return rows


def _rechnen(tmp_path, rows, tage, **kw):
    cases = pd.DataFrame(rows, columns=["league", "season", "gameday", "complete", "game", "kpi", "dev", "up", "down"])
    md = pd.DataFrame(tage, columns=["league", "season", "gameday"])
    return P.berechnen(cases, md, _konfig(tmp_path), ["Bundesliga"], **kw)


def test_rechenweg_r1_verlauf_kein_signal(tmp_path):
    rows = (_faelle("2019/2020", 1, 30, 21) + _faelle("2020/2021", 1, 30, 18) + _faelle("2021/2022", 1, 10, 1)
            + _faelle("2022/2023", 1, 12, 8, ohne_ergebnis=3) + _faelle("2022/2023", 2, 10, 4)
            + _faelle("2022/2023", 3, 9, 9)                                # Spieltag 3 noch offen: zählt nicht
            + _faelle("2022/2023", 1, 5, 5, dev=1000)                      # genau auf der Schwelle: keine Voraussage
            + _faelle("2022/2023", 1, 5, 5, dev=-1500))                    # andere Richtung: keine Voraussage
    tage = [("Bundesliga", s, 1) for s in ("2019/2020", "2020/2021", "2021/2022", "2022/2023")]
    tage += [("Bundesliga", "2022/2023", 2)]
    out = _rechnen(tmp_path, rows, tage)
    assert out["saison"] == "2022/2023" and out["vorjahre"] == ["2019/2020", "2020/2021", "2021/2022"]
    assert out["ligen"]["Bundesliga"] == {"spieltage": 2, "letzter": 2}
    (z,) = out["zeilen"]
    assert z["vorjahre"] == [40, 70] and z["durchschnitt"] == 57.14                # gepoolt, mit 2021/22 (E2)
    assert z["schwaechstes"] == 60.0 and z["bestes"] == 70.0                       # 2021/22 (10 Voraussagen) nicht (R1)
    assert z["laufend"] == [12, 22] and z["trefferquote"] == 54.55                 # ohne Ergebnis und Spieltag 3
    assert z["verlauf"] == [[1, 8, 12], [2, 12, 22]]
    assert z["status"] == P.RAHMEN                                                 # −2,59 Pp.
    assert len(out["kein_signal"]) == 15 and {"liga": "Bundesliga", "kpi": "kpi05", "richtung": "weniger"} in out["kein_signal"]
    assert out["gesamt"] == {"zeilen": 1, "vorjahre": [40, 70], "durchschnitt": 57.14, "laufend": [12, 22],
                             "trefferquote": 54.55}
    assert out["stufen"]["mittel"]["zeilen"] == 0 and out["stufen"]["mittel"]["durchschnitt"] is None


def test_handlungsbedarf_mit_vorschlag(tmp_path, monkeypatch):
    """Nur bei Handlungsbedarf wird die Sensitivitätsanalyse gefragt – mit Vorjahren plus laufender Saison (R2)."""
    gefragt = []

    def vorschlag(rows, tage, ligen, kpis):
        gefragt.append(sorted(rows["season"].unique()))
        return pd.DataFrame([{"liga": "Bundesliga", "kpi": "kpi05", "richtung": "mehr", "schwelle": 25,
                              "signalqualitaet": "mittel"}])
    monkeypatch.setattr(P, "proposal", vorschlag)
    rows = _faelle("2019/2020", 1, 30, 21) + _faelle("2020/2021", 1, 30, 18) + _faelle("2022/2023", 1, 50, 15)
    rows += _faelle("2018/2019", 1, 30, 30)                                         # nicht in [grundlage]
    tage = [("Bundesliga", s, 1) for s in ("2018/2019", "2019/2020", "2020/2021", "2022/2023")]
    (z,) = _rechnen(tmp_path, rows, tage)["zeilen"]
    assert z["status"] == P.HANDLUNG and z["trefferquote"] == 30.0 and z["spanne"][1] < z["durchschnitt"]
    assert z["vorschlag"] == {"art": "schwelle", "neu": 25, "alt": 10.0, "stufe": "mittel"}
    assert gefragt == [["2019/2020", "2020/2021", "2022/2023"]]


@pytest.mark.parametrize("antwort,erwartet", [
    ([], {"art": "signal"}),
    ([{"richtung": "weniger", "schwelle": 10, "signalqualitaet": "stark"}], {"art": "signal"}),
    ([{"richtung": "mehr", "schwelle": 10, "signalqualitaet": "gering"}], {"art": "stufe", "stufe": "gering"}),
    ([{"richtung": "mehr", "schwelle": 15, "signalqualitaet": "stark"}], {"art": "schwelle", "neu": 15, "alt": 10.0,
                                                                          "stufe": "stark"}),
])
def test_r2_drei_arten_von_vorschlaegen(monkeypatch, antwort, erwartet):
    monkeypatch.setattr(P, "proposal", lambda *a: pd.DataFrame(antwort, columns=["richtung", "schwelle", "signalqualitaet"]))
    assert P._vorschlag(None, None, "Bundesliga", "kpi05", "mehr", D(10)) == erwartet


def test_ohne_voraussagen_alles_zu_wenige_daten(tmp_path):
    rows = _faelle("2019/2020", 1, 30, 21) + _faelle("2022/2023", 1, 1, 0, dev=500)
    out = _rechnen(tmp_path, rows, [("Bundesliga", "2019/2020", 1)])
    (z,) = out["zeilen"]
    assert out["ligen"]["Bundesliga"] == {"spieltage": 0, "letzter": None}
    assert z["laufend"] == [0, 0] and z["trefferquote"] is None and z["spanne"] == [None, None]
    assert z["abweichung"] is None and z["status"] == P.WENIG and z["verlauf"] == []


# --- Teil 4: echte Zeilen (Referenz-Datenbank 451348b6, bestätigt 31.12.2026) -------------------------------------

def _erwartet() -> dict:
    block = re.search(r"```json\n(.*?)```", TESTFALL.read_text(encoding="utf-8"), re.S).group(1)
    return json.loads(block)


def test_testfall_ist_bestaetigt():
    assert "Bestätigt durch Carsten am 31.12.2026" in TESTFALL.read_text(encoding="utf-8")


@pytest.mark.langsam
def test_echte_zeilen_wie_bestaetigt(cases_2018, matchdays_2018):
    cfg = load_thresholds(ROOT / "app" / "config" / "schwellen.toml", list(LEAGUE_TEAMS))
    out = P.berechnen(cases_2018, matchdays_2018, cfg, ["Bundesliga", "Premier League", "Serie A", "LaLiga"])
    soll = _erwartet()
    assert {k: v["spieltage"] for k, v in out["ligen"].items()} == soll["spieltage_laufend"]
    assert len(out["zeilen"]) == len(soll["zeilen"]) == 23 and len(out["kein_signal"]) == 41
    abweichungen = []
    for ist, s in zip(out["zeilen"], soll["zeilen"]):
        for k, v in s.items():
            wert = LABEL[ist[k]] if k == "status" else ist[k]
            if wert != v:
                abweichungen.append((ist["liga"], ist["kpi"], ist["richtung"], k, wert, v))
    assert not abweichungen, abweichungen
    assert out["gesamt"]["vorjahre"] == [4749, 7882] and out["gesamt"]["laufend"] == [180, 269]
    assert out["gesamt"]["durchschnitt"] == 60.25 and out["gesamt"]["trefferquote"] == 66.91
    assert {k: (v["durchschnitt"], v["trefferquote"]) for k, v in out["stufen"].items()} == {
        "stark": (62.81, 67.26), "mittel": (58.28, 66.28), "gering": (52.15, 66.67)}


@pytest.mark.langsam
def test_echter_vorschlag_entspricht_sensitivitaetsanalyse(cases_2018, matchdays_2018):
    """R2 mit echten Daten: LaLiga, Erwartete Schüsse aufs Tor, mehr (Vorjahre plus 2026/27) – dasselbe Ergebnis wie
    der Schwellenvorschlag der Sensitivitätsanalyse direkt."""
    from core.sensitivity import proposal
    seasons = P.saisons_aus("2019/2020-2025/2026") + ["2026/2027"]
    rows = cases_2018[(cases_2018["league"] == "LaLiga") & (cases_2018["kpi"] == "kpi09") & cases_2018["season"].isin(seasons)]
    tage = matchdays_2018[matchdays_2018["league"] == "LaLiga"]
    direkt = proposal(rows, tage, ["LaLiga"], ["kpi09"])
    direkt = direkt[direkt["richtung"] == "mehr"].iloc[0]
    v = P._vorschlag(rows, tage, "LaLiga", "kpi09", "mehr", D(10))
    if int(direkt["schwelle"]) == 10:
        assert v == {"art": "stufe", "stufe": direkt["signalqualitaet"]}
    else:
        assert v == {"art": "schwelle", "neu": int(direkt["schwelle"]), "alt": 10.0, "stufe": direkt["signalqualitaet"]}


def test_testfall_datei_vorhanden():
    assert Path(TESTFALL).is_file()
