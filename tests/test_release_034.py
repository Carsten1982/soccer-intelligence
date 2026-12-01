"""Version 0.34: Startadresse / nach Browsersprache; Partien im Protokoll des Datenimports (P1) (Entscheid Carsten 01.12.2026, docs/08_Website.md, Abschnitt 3).

L1 Die erste von Deutsch oder Englisch in der Reihenfolge des Browsers gewinnt (Gewichte q beachtet); keine der beiden
   → Englisch; ohne Kopfzeile (Suchmaschinen, Prüfskripte) → Deutsch (wie x-default).
L2 / leitet vorübergehend (302) weiter, mit Vary: Accept-Language und ohne Zwischenspeicher; Zeitreise bleibt erhalten.
L3 Alle übrigen Adressen sind unverändert (keine Weiterleitung nach Browsersprache auf Unterseiten).
"""

from __future__ import annotations

import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture

from website import adressen as AD
from website import einstellungen as W
from website import vorschau


@pytest.mark.parametrize("kopf, sprache", [
    (None, "de"), ("", "de"), ("   ", "de"),
    ("de-CH,de;q=0.9,en;q=0.8", "de"), ("de", "de"), ("de-AT", "de"),
    ("en-GB,en;q=0.9", "en"), ("en-US", "en"), ("EN", "en"),
    ("en-US,en;q=0.9,de;q=0.8", "en"), ("de;q=0.5,en;q=0.8", "en"),
    ("fr-CH,fr;q=0.9", "en"), ("it-IT", "en"), ("es-ES,es;q=0.9,pt;q=0.5", "en"),
    ("fr-CH,fr;q=0.9,de;q=0.7,en;q=0.5", "de"), ("fr-CH,fr;q=0.9,en;q=0.7,de;q=0.5", "en"),
    ("*", "en"), ("de;q=0,en", "en"), ("de;q=abc,fr", "en"),
])
def test_l1_browser_sprache(kopf, sprache):
    assert AD.browser_sprache(kopf) == sprache


@pytest.mark.parametrize("kopf, ziel", [(None, "/de/"), ("en-GB,en;q=0.9", "/en/"), ("fr-FR", "/en/"),
                                        ("de-CH,de;q=0.9", "/de/")])
def test_l2_weiterleitung(dienst, monkeypatch, kopf, ziel):
    for prefix, pfad in (("/vorschau/", "/vorschau/"), ("/vorschau/", "/vorschau")):
        vorschau.SEITEN.leeren()
        a = vorschau.beantworten(pfad, "", dienst, sprachen=kopf)
        assert a.status == 302 and a.kopf["Location"] == "/vorschau" + ziel
        assert a.kopf["Vary"] == "Accept-Language" and a.kopf["Cache-Control"] == "no-store"
    a = vorschau.beantworten("/vorschau/", "datum=2026-10-03", dienst, sprachen=kopf)
    assert a.kopf["Location"] == f"/vorschau{ziel}?datum=2026-10-03"
    monkeypatch.setattr(W, "PREFIX", "")
    monkeypatch.setattr(W, "VORSCHAU", False)
    a = vorschau.beantworten("/", "", dienst, sprachen=kopf)
    assert a.status == 302 and a.kopf["Location"] == ziel


def test_l3_unterseiten_unveraendert(dienst):
    for pfad in ("/vorschau/de/", "/vorschau/de/methodik/"):
        assert vorschau.beantworten(pfad, "", dienst, sprachen="en-GB").status == 200
    a = vorschau.beantworten("/vorschau/de/methodik", "", dienst, sprachen="en-GB")
    assert a.status == 301 and a.kopf["Location"] == "/vorschau/de/methodik/"


def test_l2_server_reicht_kopfzeile_weiter():
    import inspect
    quelle = inspect.getsource(vorschau.Handler._senden)
    assert 'sprachen=self.headers.get("Accept-Language")' in quelle


# --- P Dashboard „Datenimport/API“: Partien im Protokoll der letzten 14 Tage (Wunsch Carsten 01.12.2026) -------------

def test_p1_protokoll_nennt_partien(tmp_path):
    from test_import_022 import SA, _spielplan
    from views import datenimport as DI
    fx = _spielplan(tmp_path / "Spielplan.xlsx", [(SA, "15:30", None, "bestätigt"), (SA, "15:30", None, "bestätigt"),
                                                  (SA, "18:15", None, "bestätigt"), (SA, "18:30", None, "bestätigt")])
    lauf = {"anlass": "spiel", "start": "2026-11-21T17:45:12+01:00"}
    assert DI.anlass_text(lauf, fx) == "nach dem Spiel: H0 – G0, H1 – G1"
    assert DI.anlass_text({"anlass": "spiel", "start": "2026-11-21T20:46:00"}, fx) == "nach dem Spiel: H2 – G2, H3 – G3"
    # Wiederholung 1 Stunde danach: dieselben Partien
    assert DI.anlass_text({"anlass": "wiederholung", "start": "2026-11-21T21:45:00"}, fx).endswith("H2 – G2, H3 – G3")
    # Kontrolllauf, fehlender Spielplan, unlesbare Zeit: ohne Partien
    assert DI.anlass_text({"anlass": "kontrolle", "start": "2026-11-22T04:00:00"}, fx) == "Kontrolllauf"
    assert DI.anlass_text(lauf, tmp_path / "fehlt.xlsx") == "nach dem Spiel"
    assert DI.anlass_text({"anlass": "spiel", "start": "kaputt"}, fx) == "nach dem Spiel"


# --- K Showcase KI-Seite: Untertitel der Gruppen entfallen (Release_22, Entwurf 588) ----------------------------------

@pytest.mark.parametrize("pfad, lang", [("/vorschau/showcase/ki-automation", "de"),
                                        ("/vorschau/en/showcase/ai-automation", "en")])
def test_k1_ki_seite_ohne_untertitel(dienst, pfad, lang):
    import json
    from pathlib import Path
    vorschau.SEITEN.leeren()
    html = vorschau.beantworten(pfad, "", dienst).inhalt.decode()
    for satz in ("Laufende Überwachung von Daten und Website-Nutzung.",
                 "Analysieren Veränderungen und leiten Handlungsempfehlungen ab.",
                 "Ongoing monitoring of data and website usage.", "Analyse changes and turn them into recommendations."):
        assert satz not in html
    assert 'class="sx-106"' not in html and 'class="sx-117"' not in html and "<p></p>" not in html
    kopf = "Monitoring" if lang == "en" else "Monitoring"
    assert f">{kopf}</h2>" in html                                     # Gruppen-Überschriften bleiben
    app = Path(__file__).resolve().parents[1] / "app" / "website"
    ki = json.loads((app / "texte" / f"{lang}.json").read_text(encoding="utf-8"))["showcase"]["ki"]
    assert "gA_s" not in ki and "gB_s" not in ki and {"gA", "gA_h", "gB", "gB_h"} <= ki.keys()
    assert ".sx-106{" not in (app / "statisch" / "showcase-entwurf.css").read_text(encoding="utf-8")
