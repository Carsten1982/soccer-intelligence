"""Version 0.46: Prognose-Controlling im Betrieb und im Showcase (KPI-Regelwerk 11.6, docs/08_Website.md, Abschnitt 14,
docs/09_Betrieb_EMail.md, Abschnitt 4.2) und Anpassungen aus Release 27/28 (Design-Chat, 31.12.2026).

Teil 1: betrieb/prognose.py (wann gerechnet wird, Fehlerfall, nie doppelt, Abschalter, Anschluss im Import-Dienst).
Teil 2: Showcase-Seite (Darstellung aus prognose.json, Leerzustand, Parameter, Sicherheitsrichtlinie).
Teil 3: übrige Showcase-Anpassungen (Karte 04, Projekt, Datenmonitoring, Besucher, Rückbau U1).
Die Rechnung selbst prüft tests/test_prognose_046.py.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture (Spielplan, Daten-Ersatz der Website)

from betrieb import prognose as BP
from conftest import REFERENCE_DATABASE_2018, ROOT
from core import prognose as P
from core import settings
from website import prognose as PC
from website import showcase as SC
from website import vorschau
from website.texte import t

T0 = datetime(2026, 12, 31, 9, 15)


@pytest.fixture
def dateien(tmp_path, monkeypatch):
    """Eigene Datenbank-, Schwellen- und Ligendatei (nur ihr Dateistand zählt für den Schlüssel)."""
    pfade = {}
    for name, attr in (("db.xlsx", "DATABASE_FILE"), ("schwellen.toml", "THRESHOLDS_FILE"),
                       ("ligen.toml", "LEAGUES_FILE")):
        p = tmp_path / "cfg" / name
        p.parent.mkdir(exist_ok=True)
        p.write_text("eins", encoding="utf-8")
        monkeypatch.setattr(settings, attr, p)
        pfade[attr] = p
    imp = tmp_path / "import"
    imp.mkdir()
    monkeypatch.setitem(BP._PROZESS, "p", None)
    return SimpleNamespace(imp=imp, **pfade)


# --- Teil 1: Betrieb -----------------------------------------------------------------------------------------------

def test_faellig_nur_bei_neuem_dateistand(dateien):
    assert BP.faellig(dateien.imp, T0)                          # noch nie gerechnet
    (dateien.imp / BP.DATEI).write_text(json.dumps({"schluessel": BP.schluessel(), "zeilen": []}), encoding="utf-8")
    assert not BP.faellig(dateien.imp, T0)                      # gleicher Stand: nichts zu tun
    dateien.THRESHOLDS_FILE.write_text("zwei, länger", encoding="utf-8")   # Schwellen neu → neu rechnen
    assert BP.faellig(dateien.imp, T0)


def test_schluessel_enthaelt_fassung(dateien, monkeypatch):
    from core import prognose as P
    vorher = BP.schluessel()
    monkeypatch.setattr(P, "FASSUNG", P.FASSUNG + 1)          # neuer Aufbau der Datei → neu rechnen
    assert BP.schluessel() != vorher and BP.schluessel()[0] == P.FASSUNG


def test_fehler_behaelt_letzten_stand_und_wartet_eine_stunde(dateien, monkeypatch):
    from core import config, loader
    monkeypatch.setattr(config, "load_leagues", lambda _p: [])
    alt = {"zeit": "2026-12-30T04:00:00", "schluessel": ["alt"], "saison": "2026/2027", "zeilen": [{"liga": "x"}]}
    (dateien.imp / BP.DATEI).write_text(json.dumps(alt), encoding="utf-8")

    def kaputt(_pfad):
        raise ValueError("Datei unlesbar")
    monkeypatch.setattr(loader, "load_database", kaputt)
    assert BP.rechnen(dateien.imp, T0) is False
    d = BP.laden(dateien.imp)
    assert d["zeilen"] == [{"liga": "x"}] and d["zeit"] == alt["zeit"]          # letzter Stand bleibt sichtbar
    assert d["fehler"] == {"zeit": "2026-12-31T09:15:00", "schluessel": BP.schluessel(), "meldung": "ValueError"}
    assert not BP.faellig(dateien.imp, T0 + timedelta(minutes=59))             # nicht jede Minute neu versuchen
    assert BP.faellig(dateien.imp, T0 + timedelta(hours=1))


def test_datenbank_mit_fehlern_wird_nicht_ausgewertet(dateien, monkeypatch):
    from core import config, loader
    monkeypatch.setattr(config, "load_leagues", lambda _p: [])
    monkeypatch.setattr(loader, "load_database", lambda _p: SimpleNamespace(has_errors=True, leagues={}))
    assert BP.rechnen(dateien.imp, T0) is False
    assert "zeilen" not in BP.laden(dateien.imp) and BP.laden(dateien.imp)["fehler"]["meldung"] == "RuntimeError"


class _Prozess:
    def __init__(self):
        self.ende = None

    def poll(self):
        return self.ende


def test_starten_nie_doppelt_und_abschaltbar(dateien):
    aufrufe = []

    def popen(args, cwd, env):
        aufrufe.append((args, cwd, env))
        return prozess
    prozess = _Prozess()
    assert BP.starten(dateien.imp, T0, popen=popen, env={"SI_PROGNOSE": "0"}) is False and not aufrufe
    assert BP.starten(dateien.imp, T0, popen=popen, env={}) is True
    args, cwd, env = aufrufe[0]
    assert args[1:] == ["-m", "betrieb.prognose"] and Path(cwd) == ROOT / "app"
    assert env["SI_IMPORT_DIR"] == str(dateien.imp)
    assert BP.starten(dateien.imp, T0, popen=popen, env={}) is False and len(aufrufe) == 1   # läuft noch
    prozess.ende = 0                                              # fertig, Ergebnis geschrieben
    (dateien.imp / BP.DATEI).write_text(json.dumps({"schluessel": BP.schluessel()}), encoding="utf-8")
    assert BP.starten(dateien.imp, T0, popen=popen, env={}) is False and len(aufrufe) == 1
    assert BP._PROZESS["p"] is None                               # beendeter Prozess abgeholt (kein Zombie)


def test_import_dienst_startet_prognose_jede_minute(tmp_path, monkeypatch):
    from betrieb import pruefungen
    from importer import dienst as ID
    monkeypatch.setattr(pruefungen, "befunde", lambda *a: [])
    monkeypatch.setattr(ID, "fehlende_namen", lambda d: [])
    gestartet = []
    monkeypatch.setattr(BP, "starten", lambda base, jetzt: gestartet.append((base, jetzt)))
    tz = ID.ZoneInfo("Europe/Zurich")
    ID.betrieb_pruefen(tmp_path, tmp_path, datetime(2026, 12, 31, 9, 15, 30, tzinfo=tz),
                           senden=lambda b, t: (True, "gesendet"))
    assert gestartet == [(tmp_path, datetime(2026, 12, 31, 9, 15, 30))]


def test_import_dienst_laeuft_weiter_wenn_prognose_scheitert(tmp_path, monkeypatch, capsys):
    from betrieb import pruefungen
    from importer import dienst as ID
    monkeypatch.setattr(pruefungen, "befunde", lambda *a: [])
    monkeypatch.setattr(ID, "fehlende_namen", lambda d: [])

    def kaputt(*_a):
        raise OSError("kein Platz")
    monkeypatch.setattr(BP, "starten", kaputt)
    tz = ID.ZoneInfo("Europe/Zurich")
    ID.betrieb_pruefen(tmp_path, tmp_path, datetime(2026, 12, 31, 9, 15, tzinfo=tz), senden=lambda b, t: (True, ""))
    assert "kein Platz" in capsys.readouterr().err


@pytest.mark.langsam
def test_eigener_prozess_schreibt_fehler_ohne_datenbank(tmp_path):
    """python -m betrieb.prognose wie im Dienst, mit einem Datenordner ohne Datenbank: Rückgabe 1, Fehler vermerkt."""
    leer = tmp_path / "data"
    leer.mkdir()
    env = {**os.environ, "SI_IMPORT_DIR": str(tmp_path), "SI_DATA_DIR": str(leer)}
    r = subprocess.run([sys.executable, "-m", "betrieb.prognose"], cwd=ROOT / "app", env=env, capture_output=True,
                       text=True, timeout=300)
    assert r.returncode == 1 and "fehlgeschlagen" in r.stdout
    assert json.loads((tmp_path / BP.DATEI).read_text(encoding="utf-8"))["fehler"]["meldung"]


@pytest.mark.langsam
def test_rechnen_mit_referenzdatenbank_wie_bestaetigt(tmp_path, monkeypatch):
    """Ganzer Weg wie auf dem Server (Ligen, Datenbank, Schwellen → prognose.json) mit der Referenz-Datenbank 451348b6:
    dieselben Zeilen wie im bestätigten Testfall."""
    from test_prognose_046 import LABEL, _erwartet
    if not REFERENCE_DATABASE_2018.exists():
        pytest.skip("Referenz-Datenbank 451348b6 nicht vorhanden")
    monkeypatch.setattr(settings, "DATABASE_FILE", REFERENCE_DATABASE_2018)
    assert BP.rechnen(tmp_path, T0) is True
    d = BP.laden(tmp_path)
    soll = _erwartet()
    assert d["zeit"] == "2026-12-31T09:15:00" and d["schluessel"] == BP.schluessel() and "fehler" not in d
    assert d["saison"] == "2026/2027" and d["vorjahre"][0] == "2019/2020" and d["vorjahre"][-1] == "2025/2026"
    assert {k: v["spieltage"] for k, v in d["ligen"].items()} == soll["spieltage_laufend"]
    assert all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v["bis"][:10]) for v in d["ligen"].values())
    ist = [(z["liga"], z["kpi"], z["richtung"], LABEL[z["status"]], z["trefferquote"]) for z in d["zeilen"]]
    assert ist == [(s["liga"], s["kpi"], s["richtung"], s["status"], s["trefferquote"]) for s in soll["zeilen"]]
    assert d["gesamt"]["laufend"] == [180, 269] and len(d["kein_signal"]) == 41
    assert not BP.faellig(tmp_path, T0)


# --- Teil 2: Showcase-Seite ------------------------------------------------------------------------------------------

DE = "/showcase/ki-automation/forecast"
EN = "/en/showcase/ai-automation/forecast"
VORJAHRE = {"2023/2024": [30, 50], "2024/2025": [32, 50], "2025/2026": [28, 50]}      # Ø 60 %, schwächstes 56 %


def _zeile(liga, kpi, richtung, soll, h, n, stufe="stark", vorschlag=None, je=None):
    """Eine Zeile wie core/prognose.berechnen sie schreibt; der Status wird nachgerechnet (muss `soll` sein)."""
    je = je or VORJAHRE
    ph, pn = sum(a for a, _ in je.values()), sum(b for _, b in je.values())
    schnitt = P.quote(ph, pn)
    gueltig = [P.quote(a, b) for a, b in je.values() if b >= P.MIN_VORAUSSAGEN]
    q, sp = P.quote(h, n), P.spanne(h, n)
    st = P.status(n, q, schnitt, min(gueltig), max(gueltig), sp[1] if sp else None)
    assert st == soll, (liga, kpi, st)
    f = lambda x: float(x) if x is not None else None    # noqa: E731
    return {"liga": liga, "kpi": kpi, "richtung": richtung, "stufe": stufe, "schwelle": 10.0,
            "vorjahre_je_saison": je, "vorjahre": [ph, pn], "durchschnitt": f(schnitt), "schwaechstes": f(min(gueltig)),
            "bestes": f(max(gueltig)), "laufend": [h, n], "trefferquote": f(q),
            "spanne": [f(sp[0]), f(sp[1])] if sp else [None, None],
            "abweichung": f(q - schnitt) if q is not None else None, "status": st,
            "verlauf": [[1, h // 2, n // 2], [2, h, n]] if n else [], "vorschlag": vorschlag}


def _prognose(base: Path, **mehr) -> dict:
    zeilen = [
        _zeile("Serie A", "kpi05", "mehr", P.HANDLUNG, 12, 40, "mittel",
               {"art": "schwelle", "neu": 15, "alt": 10.0, "stufe": "mittel"}),
        _zeile("Premier League", "kpi02", "weniger", P.HANDLUNG, 12, 40, vorschlag={"art": "signal"}),
        _zeile("LaLiga", "kpi09", "mehr", P.BEOBACHTEN, 26, 50),
        _zeile("LaLiga", "kpi03", "mehr", P.UEBER, 36, 50),
        _zeile("LaLiga", "kpi04", "weniger", P.RAHMEN, 30, 50, "gering"),
        _zeile("Bundesliga", "kpi05", "mehr", P.WENIG, 5, 8),
    ]
    d = {"fassung": P.FASSUNG, "saison": "2026/2027", "vorjahre": list(VORJAHRE), "zeit": "2026-12-31T04:12:00",
         "schluessel": ["x"],
         "ligen": {"Bundesliga": {"spieltage": 9, "letzter": 9, "bis": "2026-12-20"},
                   "Premier League": {"spieltage": 18, "letzter": 18, "bis": "2026-12-28"},
                   "Serie A": {"spieltage": 17, "letzter": 17, "bis": "2026-12-28"},
                   "LaLiga": {"spieltage": 17, "letzter": 17, "bis": "2026-12-27"}},
         "zeilen": zeilen, "kein_signal": [{"liga": "LaLiga", "kpi": "kpi06", "richtung": "mehr"}],
         "gesamt": P._summe(zeilen), "stufen": {st: P._summe([z for z in zeilen if z["stufe"] == st]) for st in P.STUFEN}}
    d.update(mehr)
    (base / BP.DATEI).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def _html(d, pfad, query=""):
    vorschau.SEITEN.leeren()
    a = vorschau.beantworten("/vorschau" + pfad, query, d)
    assert a.status == 200
    return a, a.inhalt.decode()


def test_s1_adressen_rahmen_ohne_skript_und_stile(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    assert SC.erkennen(DE) == ("prognose", "de") and SC.erkennen(EN + "/") == ("prognose", "en")
    for pfad, lang in ((DE, "de"), (EN, "en")):
        a, html = _html(dienst, pfad)
        assert a.kopf["X-Robots-Tag"] == "noindex, nofollow" and '<meta name="robots" content="noindex, nofollow">' in html
        assert f'<h1 class="pc-h1">{t("showcase.prognose.h1", lang)}</h1>' in html and "showcase-prognose.css" in html
        assert re.findall(r"<script[^>]*>", html, re.IGNORECASE) == [
            f'<script src="{re.search(r"/vorschau/statisch/site.js[^\"]*", html).group(0)}" defer>']
        assert " style=" not in html and "<style" not in html and "<button" not in html
        for verboten in ("Entwurf:", "Draft:", "Prototyp", "erfundene", "invented"):
            assert verboten not in html, verboten
        assert not re.search(r"\b(None|nan|NaN)\b", html)
        assert 'hreflang="de" href="https://soccer-intelligence.com/showcase/ki-automation/forecast"' in html
    _, besucher = _html(dienst, "/showcase/ki-automation/visitors")
    assert "showcase-prognose.css" not in besucher                                # Stildatei nur auf dieser Seite


def test_s2_kopf_kacheln_stand_in_kuerze(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    _, html = _html(dienst, DE)
    assert "Letzte Berechnung: 31.12.2026 · 04:12 Uhr" in html and "Saison 2026/27 · Datenstand 28.12.2026" in html
    gesamt = P._summe(json.loads((tmp_path / BP.DATEI).read_text())["zeilen"])
    assert f'<span class="pc-kachel-wert">{PC.pz(gesamt["trefferquote"], "de")}</span>' in html
    assert "Durchschnitt der Vorjahre (Saison 2023/24 bis 2025/26)" in html
    agenda = re.findall(r'class="pc-chip pc-chip-gross pc-st-(\w+)"', html.split('class="pc-agenda"')[1].split("</section>")[0])
    assert agenda == ["handlung", "beobachten", "ueber", "rahmen", "wenig"]            # Reihenfolge, ohne leere Status
    assert html.count('class="pc-warnung"') == 1 and "<b>Bundesliga:</b> Noch wenige Spieltage (9)" in html


def test_s3_reiter_tabelle_und_auswahl(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    _, html = _html(dienst, DE, "liga=serie-a")
    reiter = re.findall(r'<a href="([^"]+)" class="pc-tab( pc-tab-aktiv)?"', html)
    assert [r[0] for r in reiter] == [f"/vorschau{DE}?liga={s}#ergebnisse" for s in ("bundesliga", "premier-league",
                                                                                     "serie-a", "laliga")]
    assert [bool(r[1]) for r in reiter] == [False, False, True, False]
    assert '<span class="pc-zahl pc-zahl-handlung">1</span>' in html                 # Serie A und Premier League
    assert html.count('class="pc-zeile pc-zeile-handlung pc-zeile-aktiv"') == 1      # erste Zeile gewählt
    assert "30,0\u00a0%" in html and "12 von 40" in html and "−30,0\u00a0Pp." in html
    assert "<b>Serie A · Ecken · mehr</b>" in html and "Die ganze Spanne liegt unter dem Durchschnitt" in html
    assert 'aria-label="' in html and html.count('class="pc-svg"') == 2
    # LaLiga: Reihenfolge nach Status, gewählte Zeile über die Adresse, kein Signal als Liste
    _, html = _html(dienst, DE, "liga=laliga&zeile=kpi04-weniger")
    zeilen = re.findall(r'class="pc-zeile pc-zeile-(\w+)( pc-zeile-aktiv)?"', html)
    assert zeilen == [("beobachten", ""), ("ueber", ""), ("rahmen", " pc-zeile-aktiv")]
    assert "<b>LaLiga · Gelbe Karten · weniger</b>" in html
    assert '<span class="pc-kein-chip">Erwartete Tore 1. Halbzeit · mehr</span>' in html


def test_s4_empfehlungen_nach_r2(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    _, html = _html(dienst, DE)
    karten = re.findall(r'<div class="pc-akt-titel">([^<]+)</div>', html)
    assert karten == ["Serie A · Ecken · mehr", "Premier League · Erwartete Tore · weniger"]
    assert "<b>Schwelle prüfen:</b> Die Sensitivitätsanalyse schlägt mit der laufenden Saison 15\u00a0% statt 10\u00a0% vor." in html
    assert "<b>Signal prüfen:</b>" in html and "Signalstufe prüfen" not in html
    assert re.findall(r'<div class="pc-obs-titel">([^<]+)</div>', html) == ["LaLiga · Erwartete Schüsse aufs Tor · mehr"]
    assert "Im Auge behalten. Bei der jährlichen Neuberechnung im Sommer besonders prüfen." in html
    assert len(re.findall(r'class="pc-gut"', html)) == 2                              # über den Vorjahren, im Rahmen
    assert t("showcase.prognose.rNever", "de") in html


def test_s5_englisch_mit_eigenen_zahlformaten(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    _, html = _html(dienst, EN, "liga=serie-a")
    assert "action needed" in html and "12 of 40" in html and "30.0%" in html and "−30.0 pp" in html
    assert "<b>Check the threshold:</b>" in html or "<b>Review the threshold:</b>" in html
    assert "Last calculation: 31 Dec 2026" in html
    sprachen = re.findall(r'<a href="([^"]*forecast[^"]*)" lang="(de|en)"', html)
    assert (f"/vorschau{DE}?liga=serie-a", "de") in sprachen                         # Sprachwechsel behält die Liga


def test_s6_leerzustand_und_fehler(dienst, tmp_path):  # noqa: F811
    dienst.import_dir = tmp_path
    _, html = _html(dienst, DE)
    assert "Noch keine Auswertung" in html and "Noch nicht berechnet" in html and "pc-tabelle" not in html
    assert t("showcase.prognose.w4t_leer", "de") in html and "– bis –" not in html
    assert "Wie lese ich das?" in html                                               # bleibt sichtbar
    _prognose(tmp_path, fehler={"zeit": "2026-12-31T09:15:00", "schluessel": ["neu"], "meldung": "ValueError"})
    _, html = _html(dienst, DE)
    assert 'class="pc-fehler"' in html and "31.12.2026" in html and "pc-tabelle" in html   # letzter Stand bleibt
    assert "ValueError" not in html                                                  # keine technischen Details


def test_s7_parameter_nur_gepruefte_werte(dienst, tmp_path):  # noqa: F811
    _prognose(tmp_path)
    dienst.import_dir = tmp_path
    assert PC.parameter({"liga": ["<script>"], "zeile": ["kpi10-mehr"]}) == {"liga": "", "zeile": ""}
    assert PC.parameter({"liga": [" LaLiga "], "zeile": ["KPI09-MEHR"]}) == {"liga": "laliga", "zeile": "kpi09-mehr"}
    assert PC.parameter({}) == {"liga": "", "zeile": ""}
    _, html = _html(dienst, DE, "liga=%3Cscript%3E&zeile=kpi05-mehr&x=1")
    assert "<script>" not in html and 'class="pc-tab pc-tab-aktiv"' in html          # Standard: erste Liga
    _, html = _html(dienst, DE, "liga=serie-a&zeile=kpi09-weniger")                  # gibt es in Serie A nicht
    assert "<b>Serie A · Ecken · mehr</b>" in html


def test_s8_texte_vollstaendig():
    de, en = (json.loads((ROOT / "app" / "website" / "texte" / f"{s}.json").read_text(encoding="utf-8"))
              ["showcase"]["prognose"] for s in ("de", "en"))
    assert de.keys() == en.keys() and all(de.values()) and all(en.values())
    for k in de:
        assert sorted(re.findall(r"\{(\w+)\}", de[k])) == sorted(re.findall(r"\{(\w+)\}", en[k])), k


# --- Teil 3: übrige Showcase-Anpassungen (Release 27/28) ----------------------------------------------------------------

def test_a1_karte_04_und_projekt_auch_englisch(dienst):  # noqa: F811
    _, ki = _html(dienst, "/en/showcase/ai-automation")
    assert '<a id="prognose-controlling" class="sg-card sx-108" href="/vorschau/en/showcase/ai-automation/forecast">' in ki
    assert "Forecast controlling" in ki and "Competitor" not in ki and SC.STATUS["s4"] == "live"
    assert ki.index('id="besuchermonitoring"') < ki.index('id="datenmonitoring"')
    _, projekt = _html(dienst, "/en/showcase/project")
    assert "Forecast controlling" in projekt and "(Forecast quality)" in projekt and "Competitor" not in projekt


def test_a2_zeitraum_spiele_je_liga_aus_den_daten(dienst, monkeypatch):  # noqa: F811
    import pandas as pd
    ligen = {"Bundesliga": pd.DataFrame({"Season": ["2019/2020", "2026/2027"]}),
             "LaLiga": pd.DataFrame({"Season": ["2018/2019", "2025/2026"]})}
    db = SimpleNamespace(leagues=ligen, file_modified=None)
    monkeypatch.setattr(dienst, "bestand", lambda: SimpleNamespace(db=db, gesperrt=False), raising=False)
    assert SC.aelteste_saison(dienst) == "2018/2019"
    _, html = _html(dienst, "/showcase/ki-automation/data")
    assert '<div class="sc-zeitraum">Saison 2018/19 bis heute</div>' in html
    _, html = _html(dienst, "/en/showcase/ai-automation/data")
    assert '<div class="sc-zeitraum">Season 2018/19 to date</div>' in html
    monkeypatch.setattr(dienst, "bestand", lambda: (_ for _ in ()).throw(OSError("weg")), raising=False)
    assert SC.aelteste_saison(dienst) is None


@pytest.mark.parametrize("hoechster, schritt, oben", [(5, 2, 10), (1, 1, 2), (3, 1, 6), (0, 1, 2), (12, 5, 25),
                                                      (614, 500, 1500), (1234, 500, 2500)])
def test_a3_y_achse_doppelter_hoechstwert_runde_schritte(hoechster, schritt, oben):
    from website import besucher as BM
    assert BM.achse(hoechster) == (schritt, oben)
    assert oben >= 2 * max(1, hoechster) and oben // schritt <= 6


def test_a3_y_achse_im_verlauf():
    from website import besucher as BM
    v = BM.verlauf({"stufe": "date", "punkte": [["20261127", 3], ["20261128", 5]]}, "de")
    assert [g["text"] for g in v["gitter"]] == ["0", "2", "4", "6", "8", "10"]
    assert v["gitter"][0]["y"] == "272.0" and v["gitter"][-1]["y"] == "30.0"
    assert v["linie"].startswith("52.0,") and v["y"] == f"{272 - 242 * 5 / 10:.1f}"
    w = BM.verlauf({"stufe": "isoYearIsoWeek", "punkte": [["202647", 1200], ["202648", 2400]]}, "de")
    assert [g["text"] for g in w["gitter"]][-1] == "5’000"


def test_a4_rueckbau_u1_nicht_eingestuft_wie_normal():
    from website import seiten
    for wert, klasse in ((20, "f-normal-hoch"), (-20, "f-normal-tief")):
        assert seiten.balken_daten({"abweichung": wert, "stufe": "normal", "fall": "C"})["klasse"] == klasse
    assert seiten.balken_daten({"abweichung": 20, "stufe": "zu_wenig_daten", "fall": "D"})["klasse"] == "f-schraffiert"
    spiel = (ROOT / "app" / "website" / "vorlagen" / "spiel.html").read_text(encoding="utf-8")
    assert "'neutral'" not in spiel and "chip_nicht_eingestuft" in spiel and "c_notiz" in spiel


@pytest.mark.langsam
def test_echte_daten_ganze_seite(dienst, tmp_path, cases_2018, matchdays_2018):  # noqa: F811
    """Alle vier Ligen mit den Zahlen des bestätigten Testfalls (Referenz-Datenbank 451348b6): jede Zeile steht genau
    einmal in der Tabelle ihrer Liga, mit Status-Chip; keine leeren oder technischen Werte."""
    from core.thresholds import load_thresholds
    cfg = load_thresholds(ROOT / "app" / "config" / "schwellen.toml", ["Bundesliga", "Premier League", "Serie A", "LaLiga"])
    d = P.berechnen(cases_2018, matchdays_2018, cfg, ["Bundesliga", "Premier League", "Serie A", "LaLiga"])
    d["zeit"] = "2026-11-10T04:12:00"
    (tmp_path / BP.DATEI).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    dienst.import_dir = tmp_path
    zusammen = 0
    for slug, liga in PC.LIGEN.items():
        for pfad in (DE, EN):
            _, html = _html(dienst, pfad, f"liga={slug}")
            n = len(re.findall(r'<tr class="pc-zeile ', html))
            assert n == sum(1 for z in d["zeilen"] if z["liga"] == liga)
            assert html.count('class="pc-svg"') == (2 if n else 0)
            koerper = html.split("<body")[1]
            assert not re.search(r"\b(None|nan|NaN|inf)\b|[{}]", koerper), (slug, pfad)
        zusammen += n
    assert zusammen == 23
