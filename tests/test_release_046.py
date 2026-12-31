"""Version 0.46: Prognose-Controlling im Betrieb und im Showcase (KPI-Regelwerk 11.6, docs/08_Website.md, Abschnitt 15,
docs/09_Betrieb_EMail.md, Abschnitt 4.3) und Anpassungen aus Release 27/28 (Design-Chat, 31.12.2026).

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

from betrieb import prognose as BP
from conftest import REFERENCE_DATABASE_2018, ROOT
from core import settings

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
    from importer import dienst
    monkeypatch.setattr(pruefungen, "befunde", lambda *a: [])
    monkeypatch.setattr(dienst, "fehlende_namen", lambda d: [])
    gestartet = []
    monkeypatch.setattr(BP, "starten", lambda base, jetzt: gestartet.append((base, jetzt)))
    tz = dienst.ZoneInfo("Europe/Zurich")
    dienst.betrieb_pruefen(tmp_path, tmp_path, datetime(2026, 12, 31, 9, 15, 30, tzinfo=tz),
                           senden=lambda b, t: (True, "gesendet"))
    assert gestartet == [(tmp_path, datetime(2026, 12, 31, 9, 15, 30))]


def test_import_dienst_laeuft_weiter_wenn_prognose_scheitert(tmp_path, monkeypatch, capsys):
    from betrieb import pruefungen
    from importer import dienst
    monkeypatch.setattr(pruefungen, "befunde", lambda *a: [])
    monkeypatch.setattr(dienst, "fehlende_namen", lambda d: [])

    def kaputt(*_a):
        raise OSError("kein Platz")
    monkeypatch.setattr(BP, "starten", kaputt)
    tz = dienst.ZoneInfo("Europe/Zurich")
    dienst.betrieb_pruefen(tmp_path, tmp_path, datetime(2026, 12, 31, 9, 15, tzinfo=tz), senden=lambda b, t: (True, ""))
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
