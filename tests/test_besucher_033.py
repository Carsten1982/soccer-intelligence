"""Besuchermonitoring, Teil 2: Abruf und Dashboard (seit 0.33; Release_21, Entscheide Carsten 28./29.11.2026,
docs/08_Website.md, Abschnitt 13). Testfälle W1–W6, mit der nachgebauten Data API (tests/ga4_attrappe.py):

W1 Abruf: drei Zeiträume bis gestern mit gleich langem Vorzeitraum, nur runReport (lesend); Summen, Herkunft, Geräte,
   Länder, Sprachen, Seitengruppen, Ligen, Nutzung; Verlauf erst ab Messbeginn, fehlende Tage als echte 0.
W2 Zeitplan: einmal am Tag ab 05:30; nach einem Fehler bleibt der letzte Stand, neuer Versuch nach einer Stunde.
W3 Alarm, wenn der Abruf scheitert und die letzten Werte älter als ein Tag sind.
W4 Regeln der Anzeige: geringe Fallzahl (Basis 50), kein Vergleich vor dem Messbeginn, Raten in Prozentpunkten,
   Anteile absolut unter 50, Kontaktanfragen aus dem Server-Zähler, Leerzustand ohne Daten.
W5 Seite DE/EN: Schnellwahl als Links (ohne Datumsfelder), keine Demo-Elemente, keine eingebetteten Stile, noindex,
   Sprachwechsel behält den Zeitraum, ungültiger Zeitraum = 30 Tage.
W6 Einbindung: Import-Dienst ruft den Abruf auf; Stildatei nur auf dieser Seite; Texte DE/EN vollständig.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

import ga4_attrappe as G
import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture (Spielplan mit Spieltag 10/11)

from betrieb import besucher as B
from betrieb import pruefungen
from website import besucher as BM
from website import vorschau
from website.texte import t

ROOT = Path(__file__).resolve().parents[1]
JETZT = datetime(2026, 11, 29, 5, 31)


def _abruf(base: Path, jetzt: datetime = JETZT, sitzung=None) -> bool:
    s = sitzung or G.Sitzung()
    return B.aktualisieren(base, jetzt, sitzung_bauen=lambda pfad: (s, "konto"))


def _stand(base: Path) -> dict:
    return json.loads((base / "besucher" / "besucher.json").read_text(encoding="utf-8"))


# --- W1 Abruf --------------------------------------------------------------------------------------------------------

def test_w1_zeitraeume_bis_gestern_mit_vorzeitraum():
    assert B.zeitraum(30, date(2026, 11, 28)) == {"von": "2026-10-30", "bis": "2026-11-28", "vor_von": "2026-09-30",
                                                 "vor_bis": "2026-10-29"}
    z = B.zeitraum(365, date(2026, 11, 28))
    assert z["von"] == "2025-11-29" and z["vor_bis"] == "2025-11-28" and z["vor_von"] == "2024-11-29"


def test_w1_abruf_schreibt_nur_zusammengefasste_werte(tmp_path):
    s = G.Sitzung()
    assert _abruf(tmp_path, sitzung=s)
    d = _stand(tmp_path)
    assert d["tag"] == "2026-11-29" and d["bis"] == "2026-11-28" and d["messbeginn"] == "2026-11-26"
    assert d["fehler"] is None and set(d["zeitraeume"]) == {"30", "90", "365"}
    z = d["zeitraeume"]["30"]
    assert z["summen"]["a"] == {"besucher": 12, "sitzungen": 15, "seitenaufrufe": 48, "interaktion_s": 1296,
                                "interaktive_sitzungen": 9, "wiederkehrende": 3, "contact_form_success": 1,
                                "methodik_read_half": 2}
    assert z["summen"]["v"]["besucher"] == 4
    assert z["seiten"] == {"start": [22, 310], "spieltag": [10, 400], "spiele": [8, 290], "methodik": [4, 500],
                           "glossar": [2, 60], "archiv": [1, 20]}                     # Kontakt: keine Gruppe
    assert z["ligen"] == {"bundesliga": 5, "serie-a": 3}
    assert z["nutzung"] == {"spiele_vom_spieltag": 4, "glossar_aus_methodik": 1}
    assert z["sprachen"] == {"de": 8, "en": 3, "sonstige": 1}
    assert z["laender"][0] == ["CH", "Switzerland", 7]
    roh = json.dumps(d)
    for verboten in ("pageReferrer", "google.com", "/de/spiel/bundesliga/x-y-2/"):  # keine Einzelseiten, keine Verweise
        assert verboten not in roh, verboten
    assert len(s.anfragen) == 30 and all(set(a) <= {"dateRanges", "dimensions", "metrics", "limit", "dimensionFilter"}
                                         for a in s.anfragen)


def test_w1_verlauf_ab_messbeginn_und_echte_nullen(tmp_path):
    class Luecke(G.Sitzung):                       # GA4 lässt Tage ohne Besuch weg
        def post(self, url, json=None, timeout=None):
            a = super().post(url, json, timeout)
            if (json.get("dimensions") or [{}])[0].get("name") == "date":
                a._daten["rows"] = [r for r in a._daten["rows"] if r["dimensionValues"][0]["value"] != "20261127"]
            return a
    _abruf(tmp_path, sitzung=Luecke())
    z = _stand(tmp_path)["zeitraeume"]
    assert z["30"]["verlauf"] == {"stufe": "date", "punkte": [["20261126", 3], ["20261127", 0], ["20261128", 1]]}
    assert z["90"]["verlauf"]["stufe"] == "isoYearIsoWeek" and [p[0] for p in z["90"]["verlauf"]["punkte"]] == ["202648"]
    assert z["365"]["verlauf"]["punkte"] == [["202611", 8]]


@pytest.mark.parametrize("pfad,gruppe,liga", [
    ("/", "start", None), ("/de/", "start", None), ("/en", "start", None),
    ("/de/spieltag/bundesliga/", "spieltag", None), ("/en/matchday/laliga/", "spieltag", None),
    ("/de/spieltag/bundesliga/2026-27/10/", "archiv", None),
    ("/de/spiel/premier-league/a-b-123/", "spiele", "premier-league"), ("/en/match/serie-a/a-b-1/", "spiele", "serie-a"),
    ("/de/methodik/", "methodik", None), ("/en/methodology/", "methodik", None), ("/de/glossar/", "glossar", None),
    ("/de/kontakt/", None, None), ("/showcase", None, None), ("", None, None)])
def test_w1_seitengruppen(pfad, gruppe, liga):
    assert B.seitengruppe(pfad) == gruppe and B.liga(pfad) == liga


# --- W2 Zeitplan und Fehler ------------------------------------------------------------------------------------------

def test_w2_einmal_am_tag_ab_0530():
    assert not B.faellig({}, datetime(2026, 11, 29, 5, 29))
    assert B.faellig({}, datetime(2026, 11, 29, 5, 30))
    assert not B.faellig({"tag": "2026-11-29"}, datetime(2026, 11, 29, 23, 0))
    assert B.faellig({"tag": "2026-11-28"}, datetime(2026, 11, 29, 6, 0))
    assert not B.faellig({"tag": "2026-11-28", "versuch": "2026-11-29T05:31:00"}, datetime(2026, 11, 29, 6, 30))
    assert B.faellig({"tag": "2026-11-28", "versuch": "2026-11-29T05:31:00"}, datetime(2026, 11, 29, 6, 31))


def test_w2_fehler_behaelt_den_letzten_stand(tmp_path, capsys):
    assert _abruf(tmp_path, datetime(2026, 11, 28, 6, 0))
    vorher = _stand(tmp_path)

    class Kaputt(G.Sitzung):
        def post(self, url, json=None, timeout=None):
            return G.Antwort({}, 403)
    assert not _abruf(tmp_path, JETZT, Kaputt())
    d = _stand(tmp_path)
    assert d["zeitraeume"] == vorher["zeitraeume"] and d["tag"] == "2026-11-28"
    assert d["versuch"] == "2026-11-29T05:31:00" and "Betrachter" in d["fehler"]
    assert "Abruf gescheitert" in capsys.readouterr().out
    assert not B.aktualisieren(tmp_path, datetime(2026, 11, 29, 6, 0))                 # vor Ablauf der Stunde: nichts
    assert _abruf(tmp_path, datetime(2026, 11, 29, 6, 31))                            # danach: neuer Versuch
    assert _stand(tmp_path)["fehler"] is None


def test_w2_ohne_schluessel_kein_absturz(tmp_path, monkeypatch):
    monkeypatch.setenv(B.SCHLUESSEL_VAR, str(tmp_path / "fehlt.json"))
    assert not B.aktualisieren(tmp_path, JETZT)
    assert "Schlüsseldatei fehlt" in _stand(tmp_path)["fehler"]


# --- W3 Alarm --------------------------------------------------------------------------------------------------------

def _besucher_befunde(base: Path, jetzt: datetime) -> list:
    return [b for b in pruefungen.befunde(base, base, jetzt) if b.schluessel == "besucher"]


def test_w3_alarm_erst_wenn_die_werte_alt_sind(tmp_path):
    (tmp_path / "besucher").mkdir()
    datei = tmp_path / "besucher" / "besucher.json"
    datei.write_text(json.dumps({"tag": "2026-11-28", "fehler": "Kein Zugriff"}), encoding="utf-8")
    assert _besucher_befunde(tmp_path, datetime(2026, 11, 29, 8, 0)) == []
    alarm = _besucher_befunde(tmp_path, datetime(2026, 11, 30, 8, 0))
    assert len(alarm) == 1 and alarm[0].stufe == "warnung" and "28.11.2026" in alarm[0].text
    datei.write_text(json.dumps({"tag": "2026-11-28", "fehler": None}), encoding="utf-8")
    assert _besucher_befunde(tmp_path, datetime(2026, 12, 5, 8, 0)) == []              # kein Fehler: kein Alarm


# --- W4 Regeln der Anzeige -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("a,v,art,basis,de,gering", [
    (120, 100, "zahl", None, "▲ 20 % zum Vorzeitraum", False),
    (80, 100, "zahl", None, "▼ 20 % zum Vorzeitraum", False),
    (12, 4, "zahl", None, "▲ 8 zum Vorzeitraum", True),                                 # Basis unter 50: absolut
    (4, 4, "zahl", None, "± 0 zum Vorzeitraum", True),
    (1500, 1000, "zahl", None, "▲ 50 % zum Vorzeitraum", False),
    (100, 90, "sekunden", 30, "▲ 10 s zum Vorzeitraum", True),
    (100, 80, "sekunden", 60, "▲ 25 % zum Vorzeitraum", False),
    (0.64, 0.61, "rate", None, "▲ 3 Pp. zum Vorzeitraum", False),                       # Raten: Prozentpunkte
    (0.024, 0.03, "rate1", None, "▼ 0,6 Pp. zum Vorzeitraum", False)])
def test_w4_veraenderung(a, v, art, basis, de, gering):
    assert BM.veraenderung(a, v, True, "de", art, basis) == (de, gering)


def test_w4_kein_vergleich_und_englisch():
    assert BM.veraenderung(12, 4, False, "de") == ("–", False)
    assert BM.veraenderung(12, None, True, "de") == ("–", False)
    assert BM.veraenderung(120, 100, True, "en") == ("▲ 20% vs previous period", False)
    assert BM.veraenderung(0.64, 0.61, True, "en", "rate") == ("▲ 3 pp vs previous period", False)


def test_w4_anteile_absolut_unter_50():
    klein = BM.anteile([("A", 9), ("B", 3)], "de")
    assert [(z["wert"], z["breite"]) for z in klein] == [("9", 75), ("3", 25)]
    gross = BM.anteile([("A", 60), ("B", 40)], "de")
    assert [(z["wert"], z["breite"]) for z in gross] == [("60 %", 60), ("40 %", 40)]
    assert [z["wert"] for z in BM.anteile([("A", 60), ("B", 40)], "en")] == ["60%", "40%"]


def test_w4_ansicht_mit_kleinen_zahlen(tmp_path):
    _abruf(tmp_path)
    (tmp_path / "besucher" / "kontaktanfragen.jsonl").write_text(
        '{"zeit": "2026-11-28T22:29:15", "sprache": "de"}\n{"zeit": "2026-11-29T08:00:00", "sprache": "en"}\nkaputt\n',
        encoding="utf-8")
    m = BM.ansicht(tmp_path, "de", "30", lambda iso: iso)
    werte = {k["key"]: (k["wert"], k["aenderung"]) for k in m["kpis"]}
    assert werte == {"k1": ("12", "–"), "k2": ("15", "–"), "k3": ("48", "–"), "k4": ("1:48 Min.", "–"),
                     "k5": ("60 %", "–"), "k6": ("6,7 %", "–"), "k7": ("3", "–")}       # Vorzeitraum vor Messbeginn
    assert m["hinweise"] == [t("showcase.besucher.kein_vergleich", "de")]
    assert m["nutzung"] == {"e1": "4", "e2": "2", "e3": "1", "e4": "1"}                # heute (29.11.) zählt nicht
    assert [z["wert"] for z in m["herkunft"]] == ["4", "9", "0", "1", "1"]
    assert [z["name"] for z in m["laender"]] == ["Schweiz", "Deutschland", "Österreich", "Frankreich", "Sonstige"]
    assert [c["text"] for c in m["sprachen"]] == ["Deutsch 8", "Englisch 3"]
    assert [z["name"] for z in m["seiten"]][:2] == ["Startseite", "Spieltag"] and m["seiten"][0]["zeit"] == "0:14"
    assert m["verlauf"]["notiz"] == t("showcase.besucher.p1n", "de")


def test_w4_vergleich_und_geringe_fallzahl(tmp_path):
    _abruf(tmp_path)
    datei = tmp_path / "besucher" / "besucher.json"
    d = json.loads(datei.read_text())
    d["messbeginn"] = "2025-01-01"                                                    # Vorzeitraum vollständig
    datei.write_text(json.dumps(d))
    m = BM.ansicht(tmp_path, "de", "30", lambda iso: iso)
    werte = {k["key"]: k["aenderung"] for k in m["kpis"]}
    assert werte["k1"] == "▲ 8 zum Vorzeitraum" and werte["k5"] == "▲ 20 Pp. zum Vorzeitraum"
    assert t("showcase.besucher.gering", "de") in m["hinweise"]
    assert t("showcase.besucher.kein_vergleich", "de") not in m["hinweise"]


def test_w4_leerzustand_ohne_daten(tmp_path):
    m = BM.ansicht(tmp_path, "de", "30", lambda iso: iso)
    assert m["daten"] is False and m["kpis"] == [] and m["stand"] == t("showcase.besucher.stand_fehlt", "de")


# --- W5 Seite --------------------------------------------------------------------------------------------------------

def _seite(d, pfad, query=""):
    vorschau.SEITEN.leeren()
    return vorschau.beantworten("/vorschau" + pfad, query, d)


@pytest.mark.parametrize("lang,pfad", [("de", "/showcase/ki-automation/visitors"),
                                       ("en", "/en/showcase/ai-automation/visitors")])
def test_w5_seite(dienst, tmp_path, lang, pfad):
    _abruf(tmp_path)
    dienst.import_dir = tmp_path
    a = _seite(dienst, pfad)
    html = a.inhalt.decode()
    assert a.status == 200 and a.kopf["X-Robots-Tag"] == "noindex, nofollow"
    assert f"<h1 class=\"bx-10\">{t('showcase.besucher.h1', lang)}</h1>".replace("&", "&amp;") in html
    links = re.findall(r'<a href="([^"]+)" class="(bx-2[01])"( aria-current="true")?>', html)
    assert [x[0] for x in links] == ["/vorschau" + pfad, f"/vorschau{pfad}?zeitraum=90", f"/vorschau{pfad}?zeitraum=365"]
    assert links[0][1:] == ("bx-20", ' aria-current="true"') and links[1][1] == "bx-21"
    for verboten in ('type="date"', "Beispielwerte", "Sample values", "Entwurf:", "Draft:", "Absprungrate",
                     "Bounce rate", " style=", "<script>"):
        assert verboten not in html, verboten
    assert "showcase-besucher.css" in html and t("showcase.besucher.einwilligung", lang) in html
    assert html.count('class="bx-25"') == 7


def test_w5_zeitraum_und_sprachwechsel(dienst, tmp_path):
    _abruf(tmp_path)
    dienst.import_dir = tmp_path
    html = _seite(dienst, "/showcase/ki-automation/visitors", "zeitraum=365").inhalt.decode()
    assert '<a href="/vorschau/showcase/ki-automation/visitors?zeitraum=365" class="bx-20" aria-current="true">' in html
    assert 'href="/vorschau/en/showcase/ai-automation/visitors?zeitraum=365"' in html          # Sprachwechsel
    assert t("showcase.besucher.p1n_m", "de") in html
    falsch = _seite(dienst, "/showcase/ki-automation/visitors", "zeitraum=7").inhalt.decode()
    assert '<a href="/vorschau/showcase/ki-automation/visitors" class="bx-20" aria-current="true">' in falsch


def test_w5_ohne_daten_leerzustand(dienst, tmp_path):
    dienst.import_dir = tmp_path
    html = _seite(dienst, "/showcase/ki-automation/visitors").inhalt.decode()
    assert t("showcase.besucher.stand_fehlt", "de") in html
    assert html.count(t("showcase.besucher.leer", "de", datum="26.11.2026")) == 6                 # alle Bereiche


def test_w5_stildatei_nur_hier(dienst):
    assert "showcase-besucher.css" not in _seite(dienst, "/showcase/ki-automation/data").inhalt.decode()
    css = (ROOT / "app" / "website" / "statisch" / "showcase-besucher.css").read_text(encoding="utf-8")
    vorlage = (ROOT / "app" / "website" / "vorlagen" / "showcase" / "besucher.html").read_text(encoding="utf-8")
    for klasse in set(re.findall(r'class="(bx-[\w-]+)', vorlage)):
        assert f".{klasse}{{" in css, klasse
    assert all(f".bw-{i}{{width:{i}%}}" in css for i in (0, 50, 100))


# --- W6 Einbindung ---------------------------------------------------------------------------------------------------

def test_w6_dienst_texte_konfiguration():
    dienst_py = (ROOT / "app" / "importer" / "dienst.py").read_text(encoding="utf-8")
    assert "besucher.starten(base, local)" in dienst_py                  # seit 0.47 eigener Prozess (Befund 8)
    de = json.loads((ROOT / "app" / "website" / "texte" / "de.json").read_text(encoding="utf-8"))["showcase"]["besucher"]
    en = json.loads((ROOT / "app" / "website" / "texte" / "en.json").read_text(encoding="utf-8"))["showcase"]["besucher"]
    assert set(de) == set(en) and all(de.values()) and all(en.values())
    assert B.messbeginn() == date(2026, 11, 26)
