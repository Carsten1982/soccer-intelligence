"""Tests für Version 0.48: Befunde 11–15 der Code-Prüfung Paket 2 (Teil A) und Effizienz aus dem Review (Teil B).

Teil A (Fehler, die man bemerken würde):
A11 Kontaktformular: „4²“ in der Rechenaufgabe ergibt einen Feldhinweis statt einer Fehlerseite.
A12 Laufzeiten: Datum in Anführungszeichen wird gelesen, unlesbare Einträge stoppen nichts.
A13 Daten-Alarme: Einträge ohne lesbare ID stoppen die Prüfung nicht.
A14 Datenmonitoring: eine beschädigte Zeile im Ereignisprotokoll legt die Seite nicht lahm.
A15 Statusmail: am Montag verpasst → später in derselben Woche nachgeholt.

Teil B (Effizienz, Code-Review 02.01.2027):
B1 Laufplan: Spielplan-Excel nur neu lesen, wenn sich die Datei ändert.
B2 Datenspeicher der Website: eine Rechnung je Schlüssel, die ältesten Einträge fallen weg statt aller.
B3 Gemeinsame Lesehilfe für JSON (core.jsonio).
B4 requests in der korrigierten Fassung.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

import pytest

from betrieb import laufzeiten as LZ
from betrieb import pruefungen as PR
from betrieb import status
from conftest import ROOT
from website import kontakt as KT
from website import showcase as SC
from website import vorschau


# --- A11 Kontaktformular ----------------------------------------------------------------------------------------------

def _formular(antwort=None) -> dict:
    frage, token = KT.neue_aufgabe()
    richtig = KT.AUFGABEN[KT.aufgabe_aus(token)][1]
    return {"name": ["Max"], "email": ["max@example.com"], "nachricht": ["Hallo, eine Frage zur Methodik."],
            "einverstanden": ["ja"], "antwort": [str(richtig) if antwort is None else antwort.format(richtig)],
            "aufgabe": [token], "website": [""]}


@pytest.mark.parametrize("antwort", ["{}²", "²", "³", "¹²", "4 ²", "-", "", "12345", "1_0", "0x1"])
def test_a11_antwort_ohne_ziffern_gibt_feldhinweis(antwort):
    _, fehler = KT.pruefen(_formular(antwort))
    assert fehler == {"antwort": "antwort"}


def test_a11_richtige_antwort_gilt_weiter():
    assert KT.pruefen(_formular())[1] == {}
    arabisch = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")        # Dezimalziffern anderer Schriften zählen wie bisher
    f = _formular()
    f["antwort"] = [f["antwort"][0].translate(arabisch)]
    assert KT.pruefen(f)[1] == {}


def test_a11_seite_zeigt_hinweis_statt_fehlerseite(monkeypatch, tmp_path):
    monkeypatch.setattr(KT, "BREMSE", KT.Bremse())
    monkeypatch.setattr(KT, "MELDUNGEN", tmp_path)
    body = urlencode({k: v[0] for k, v in _formular("{}²").items()}).encode()
    a = vorschau.beantworten_post("/vorschau/de/kontakt/", body, "1.1.1.1", senden=lambda b, t, x: (True, "gesendet"))
    assert a.status == 200 and 'aria-invalid="true"' in a.inhalt.decode()


# --- A12 Laufzeiten ---------------------------------------------------------------------------------------------------

def test_a12_datum_in_anfuehrungszeichen(tmp_path):
    datei = tmp_path / "laufzeiten.toml"
    datei.write_text('[[dienst]]\nname = "Domain"\nbis = "2027-03-01"\nautomatisch = true\n\n'
                     '[[dienst]]\nname = "VPS"\nbis = 2027-06-22\n\n'
                     '[[dienst]]\nname = "Mit Zeit"\nbis = 2027-05-01T10:00:00\n', encoding="utf-8")
    lz = LZ.laden(datei)
    assert [(x.name, x.bis) for x in lz] == [("Domain", date(2027, 3, 1)), ("Mit Zeit", date(2027, 5, 1)),
                                             ("VPS", date(2027, 6, 22))]
    assert lz[0].stufe(date(2027, 2, 20)) == "warnung"                         # rechnet wie ein echtes Datum


def test_a12_unlesbares_wird_uebersprungen(tmp_path, capsys):
    datei = tmp_path / "laufzeiten.toml"
    datei.write_text('[[dienst]]\nname = "Kaputt"\nbis = "März 2027"\n\n[[dienst]]\nbis = 2027-01-01\n\n'
                     '[[dienst]]\nname = "VPS"\nbis = 2027-06-22\n', encoding="utf-8")
    assert [x.name for x in LZ.laden(datei)] == ["VPS"]
    assert "übersprungen" in capsys.readouterr().out
    datei.write_text("[[dienst]\nname = ", encoding="utf-8")                  # keine gültige TOML-Datei
    assert LZ.laden(datei, {"plan": "Pro", "bis": "2027-02-01"})[0].bis == date(2027, 2, 1)


# --- A13 Daten-Alarme -------------------------------------------------------------------------------------------------

def test_a13_eintraege_ohne_id_stoppen_nichts(tmp_path):
    (tmp_path / "entscheidungen.json").write_text(json.dumps([{"art": "endstand", "id": None},
                                                              {"art": "korrektur", "id": "7", "spalte": "Tore"}, "Text"]))
    (tmp_path / "anfragen").mkdir()
    (tmp_path / "anfragen" / "a.json").write_text(json.dumps({"aktion": "entscheid", "art": "endstand"}))
    (tmp_path / "anfragen" / "b.json").write_text(json.dumps([1, 2]))
    rep = {"status": "übernommen (automatisch)", "anlass": "kontrolle",
           "kritisch": [{"art": "endstand", "liga": "Serie A", "spiel": "A – B", "api": "1:0", "ereignisse": "2:0"},
                        "kaputt"],
           "spaete_korrekturen": [{"id": 7, "spalte": "Tore", "liga": "LaLiga", "spiel": "C – D", "alt": 1, "neu": 2},
                                  {"id": "x", "spalte": "Ecken", "liga": "LaLiga", "spiel": "E – F", "alt": 3, "neu": 4}]}
    offen = PR.offene_entscheide(tmp_path, [rep])
    assert offen == ["Serie A: A – B – Endstand der API 1:0, laut Tor-Ereignissen 2:0",    # ohne ID: bleibt offen
                     "LaLiga: E – F – späte Korrektur Ecken 3 → 4"]                       # 7/Tore ist entschieden


def test_a13_bericht_ist_keine_liste(tmp_path):
    lauf = tmp_path / "laeufe" / "2027-01-02_0400"
    lauf.mkdir(parents=True)
    (lauf / "bericht.json").write_text("[1, 2]")
    assert PR.berichte(tmp_path) == []


# --- A14 Datenmonitoring ----------------------------------------------------------------------------------------------

def test_a14_beschaedigte_zeilen_werden_uebersprungen(tmp_path):
    ok = {"zeit": "2027-01-02T04:05:00", "lauf": "a", "anlass": "kontrolle", "status": "übernommen (automatisch)"}
    zeilen = [json.dumps(ok), json.dumps(dict(ok, zeit="kaputt")), json.dumps(dict(ok, zeit=["2027-01-02"])), "42",
              '{"zeit": "2027-01-02T05:00:00", "lauf": "b", "anl', json.dumps(dict(ok, zeit="2027-01-01T22:00:00+01:00"))]
    (tmp_path / "ereignisse.jsonl").write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    laeufe, woche = SC._laeufe(tmp_path, datetime(2027, 1, 2, 12, 0), "de")
    assert [z["zeit"] for z in laeufe] == ["04:05", "22:00"] and "2" in woche


def test_a14_zeit_hilfe():
    assert SC._zeit("2027-01-02T10:00:00+01:00") == datetime(2027, 1, 2, 10, 0)
    assert SC._zeit("kaputt") is None and SC._zeit(None) is None


# --- A15 Statusmail ---------------------------------------------------------------------------------------------------

def test_a15_statusmail_wird_nachgeholt():
    mo = datetime(2027, 1, 4, 6, 0)                                              # Montag, KW 1
    assert status.faellig({"letzte_statusmail": "2026-53"}, mo)
    assert not status.faellig({"letzte_statusmail": "2026-53"}, mo.replace(hour=5))
    for tage in (1, 3, 6):                                                       # Dienst lief am Montag nicht
        assert status.faellig({"letzte_statusmail": "2026-53"}, mo + timedelta(days=tage, hours=3))
        assert not status.faellig({"letzte_statusmail": "2027-01"}, mo + timedelta(days=tage, hours=3))


def test_a15_ereignisse_mit_kaputter_zeile(tmp_path):
    (tmp_path / "ereignisse.jsonl").write_text('{"zeit": "kaputt"}\n7\n{"zeit": "2027-01-03T10:00:00", "x": 1}\n',
                                               encoding="utf-8")
    assert status._ereignisse(tmp_path, datetime(2027, 1, 1)) == [{"zeit": "2027-01-03T10:00:00", "x": 1}]


# --- B1 Laufplan: Spielplan nur bei neuem Dateistand lesen ----------------------------------------------------------

@pytest.fixture
def lesezaehler(monkeypatch):
    from importer import laufplan
    aufrufe = []
    echt = laufplan.openpyxl.load_workbook
    monkeypatch.setattr(laufplan.openpyxl, "load_workbook", lambda *a, **k: aufrufe.append(a) or echt(*a, **k))
    laufplan._GELESEN.clear()
    return aufrufe


def test_b1_spielplan_einmal_je_dateistand(tmp_path, lesezaehler):
    from importer import laufplan
    from test_import_022 import SA, _spielplan
    fx = _spielplan(tmp_path / "Spielplan.xlsx", [(SA, "15:30", None, "bestätigt"), (SA, "18:30", None, "vorläufig")])
    jetzt = datetime.combine(SA, datetime.min.time()).replace(hour=18)
    for _ in range(10):                                                          # wie die 30-Sekunden-Schleife
        assert laufplan.faellig({}, jetzt, fx) == datetime(2026, 11, 21, 17, 45)
    assert laufplan.plan_mit_partien(fx, SA) == [(datetime(2026, 11, 21, 17, 45), ["H0 – G0"]),
                                                 (datetime(2026, 11, 21, 20, 45), ["H1 – G1"])]
    assert len(lesezaehler) == 1
    _spielplan(fx, [(SA, "15:30", None, "bestätigt"), (SA, "16:00", "verschoben", "bestätigt")])   # neue Fassung
    assert laufplan.plan(fx, SA) == [datetime(2026, 11, 21, 17, 45)] and len(lesezaehler) == 2
    fx.unlink()
    assert laufplan.plan(fx, SA) == [] and len(lesezaehler) == 2                  # ohne Datei: nichts, kein Lesen


def test_b1_ergebnis_ist_nicht_veraenderbar(tmp_path, lesezaehler):
    """Aufrufer bekommen eigene Listen: Änderungen daran verfälschen den Zwischenspeicher nicht."""
    from importer import laufplan
    from test_import_022 import SA, _spielplan
    fx = _spielplan(tmp_path / "Spielplan.xlsx", [(SA, "15:30", None, "bestätigt")])
    laufplan.spiele(fx, {SA})[datetime(2026, 11, 21, 15, 30)].append("fremd")
    assert laufplan.spiele(fx, {SA}) == {datetime(2026, 11, 21, 15, 30): ["H0 – G0"]}


def test_b1_unmoegliche_uhrzeit_wird_uebergangen(tmp_path, lesezaehler):
    from importer import laufplan
    from test_import_022 import SA, _spielplan
    fx = _spielplan(tmp_path / "Spielplan.xlsx", [(SA, "25:00", None, "bestätigt"), (SA, "15:30", None, "bestätigt")])
    assert laufplan.plan(fx, SA) == [datetime(2026, 11, 21, 17, 45)]             # bis 0.47: Abbruch mit ValueError


# --- B2 Datenspeicher der Website -------------------------------------------------------------------------------------

def _daten():
    from website import daten as D
    d = D.Daten.__new__(D.Daten)
    D.Daten.__init__(d, import_dir=Path("."))
    return d


def test_b2_gleicher_schluessel_nur_einmal_gerechnet():
    import threading
    import time
    d, aufrufe, start = _daten(), [], threading.Event()

    def rechnen():
        aufrufe.append(1)
        time.sleep(0.2)
        return {"wert": 42}
    ergebnisse = []
    fs = [threading.Thread(target=lambda: (start.wait(), ergebnisse.append(d._merken(("kpis", 1), rechnen))))
          for _ in range(8)]
    for f in fs:
        f.start()
    start.set()
    for f in fs:
        f.join()
    assert len(aufrufe) == 1 and len(ergebnisse) == 8 and all(e is ergebnisse[0] for e in ergebnisse)
    assert d._rechnend == {}


def test_b2_verschiedene_schluessel_rechnen_nebeneinander():
    import threading
    import time
    d = _daten()
    t0 = time.perf_counter()
    fs = [threading.Thread(target=d._merken, args=(("k", i), lambda: time.sleep(0.3))) for i in range(4)]
    for f in fs:
        f.start()
    for f in fs:
        f.join()
    assert time.perf_counter() - t0 < 0.9                                        # nicht 4 × 0,3 s nacheinander


def test_b2_fehler_wird_nicht_gespeichert():
    d = _daten()

    def kaputt():
        raise RuntimeError("x")
    with pytest.raises(RuntimeError):
        d._merken("k", kaputt)
    assert "k" not in d._cache and d._rechnend == {}
    assert d._merken("k", lambda: 5) == 5                                        # nächste Anfrage rechnet neu


def test_b2_aelteste_eintraege_fallen_weg(monkeypatch):
    d = _daten()
    monkeypatch.setattr(d, "MAX_EINTRAEGE", 3)
    for i in range(3):
        d._merken(i, lambda i=i: i)
    d._merken(0, lambda: "neu")                                                  # 0 wird genutzt → bleibt
    d._merken(3, lambda: 3)
    assert list(d._cache) == [2, 0, 3] and d._merken(0, lambda: "neu") == 0      # 1 ist weg, nicht alles geleert


# --- B3 Lesehilfe für JSON --------------------------------------------------------------------------------------------

def test_b3_jsonio(tmp_path):
    from core import jsonio
    for wert in (0, False, None, [], {}, {"a": 1}, "text"):
        (tmp_path / "x.json").write_text(json.dumps(wert), encoding="utf-8")
        assert jsonio.lesen(tmp_path / "x.json", "ERSATZ") == wert               # gültige Werte unverändert
    (tmp_path / "x.json").write_text("{kaputt", encoding="utf-8")
    assert jsonio.lesen(tmp_path / "x.json") is None and jsonio.lesen(tmp_path / "x.json", {}) == {}
    assert jsonio.lesen(tmp_path / "fehlt.json") is None
    (tmp_path / "bin.json").write_bytes(b"\xff\xfe")
    assert jsonio.lesen(tmp_path / "bin.json") is None                           # kein UTF-8: ValueError


def test_b3_vier_module_nutzen_die_gemeinsame_hilfe():
    from core import jsonio
    from website import besucher as WB
    from website import seoagent as SA
    assert SC._json is WB._json is SA._json is PR._json is jsonio.lesen


# --- B4 requests ------------------------------------------------------------------------------------------------------

def test_b4_requests_mit_korrektur():
    zeile = next(z for z in (ROOT / "requirements.txt").read_text().splitlines() if z.startswith("requests=="))
    assert tuple(int(x) for x in zeile.split("==")[1].split(".")[:2]) >= (2, 33)   # Dependabot: behoben ab 2.33.0


def test_doku_erwaehnt_0_48():
    assert "| 0.48 |" in (ROOT / "docs" / "01_Technisches_Setup.md").read_text(encoding="utf-8")
