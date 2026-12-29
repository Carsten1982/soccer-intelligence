"""Version 0.44: Paket 1 der Code-Prüfung (SEO-Agent vereinfacht, Verhalten unverändert – abgesichert durch die Tests
von 0.40 bis 0.43 und einen Vergleich vorher/nachher), dazu:

- W  Spielseite mit `WebPage` im JSON-LD (fehlte seit 0.24; gefunden von Prüfung 22 des SEO-Agenten, vorgemerkt
     28.12.2026) – und kein Befund der Prüfung 22 auf irgendeiner Seite der Sitemap;
- R  kaufmännische Rundung in allen Zahlen der SEO-Anzeigen (vorher rundete Python 2,5 auf 2 und 0,125 auf 0,12);
- T  veralteter Text im internen Reiter.
"""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import seo_attrappe as A
from test_website_021 import dienst  # noqa: F401 - Fixture

from seo_agent import crawler as C
from seo_agent import einstellungen as SE
from seo_agent import pruefungen as P
from seo_agent import speicher as S
from website import adressen as AD
from website import einstellungen as W
from website import lastmod as LM
from website import seoagent as SA
from website import sitemap as SM
from website import vorschau

ROOT = Path(__file__).resolve().parents[1]
D = A.D


@pytest.fixture
def konfig():
    return SE.laden()


def _jsonld(html: str) -> list[dict]:
    daten = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
    return daten["@graph"]


# --- W Spielseite mit WebPage -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("pfad", ["/de/spiel/bundesliga/e-f-1388512/", "/en/match/bundesliga/e-f-1388512/"])
def test_w1_spielseite_mit_webpage(dienst, pfad):  # noqa: F811
    vorschau.SEITEN.leeren()
    html = vorschau.beantworten("/vorschau" + pfad, "", dienst).inhalt.decode()
    teile = _jsonld(html)
    assert [x["@type"] for x in teile] == ["BreadcrumbList", "WebPage"]
    seite = teile[1]
    titel = re.search(r"<title>(.*?)</title>", html).group(1)
    assert seite["url"] == seite["@id"] == f"{D}{pfad}" and f'<link rel="canonical" href="{D}{pfad}">' in html
    assert seite["name"] == titel.replace("&amp;", "&") and seite["isPartOf"] == {"@id": f"{D}/#website"}
    assert seite["inLanguage"] == W.IN_LANGUAGE["de" if pfad.startswith("/de/") else "en"]
    assert teile[0]["itemListElement"][-1]["item"] == f"{D}{pfad}"
    # Nur im Kopf der Seite: Der Fingerabdruck für lastmod (Hauptinhalt) bleibt gleich, kein neues lastmod
    assert "ld+json" not in LM.hauptinhalt(html) and "WebPage" not in LM.hauptinhalt(html)


def test_w2_alle_seiten_der_sitemap_ohne_befund_der_pruefung_22(dienst, konfig):  # noqa: F811
    """Jede Adresse der Sitemap, wie die öffentliche Website sie ausliefert, besteht Prüfung 22 (eigener Teil):
    erwartete Typen je Seitenart (seo.toml), Pflichtfelder, Navigationspfad. Hätte das fehlende WebPage gefunden."""
    zp = dienst.zeitpunkt()
    arten = set()
    for ziele in SM.ziele_je_teil(dienst).values():
        for z in ziele:
            for lang in W.SPRACHEN:
                zl = z.in_sprache(lang)
                html = LM.rendern(zl, dienst, zp)
                if html is None:
                    continue
                url = W.DOMAIN + AD.pfad(zl)
                art = SE.seitenart(url, konfig["domain"])["art"]
                arten.add(art)
                s = {"jsonld": C.jsonld_lesen(C.lesen(html).jsonld), "art": art, "canonical": url}
                fehler, warn = P.jsonld_befunde(url, s, konfig)
                assert not fehler and not warn, (url, [p["befund"] for p in fehler + warn])
    assert {"start", "spieltag", "spiel", "methodik", "glossar", "kontakt", "impressum", "datenschutz"} <= arten


def test_w2_ohne_webpage_waere_die_warnung_da(konfig):
    """Gegenprobe: eine Spielseite nur mit BreadcrumbList (Stand bis 0.43) meldet „erwarteter Typ fehlt: WebPage“."""
    u = f"{D}/de/spiel/bundesliga/e-f-1388512/"
    nur_pfad = {"@context": "https://schema.org", "@graph": [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Bundesliga", "item": f"{D}/de/spieltag/bundesliga/"},
        {"@type": "ListItem", "position": 2, "name": "E – F", "item": u}]}]}
    s = {"jsonld": C.jsonld_lesen([json.dumps(nur_pfad)]), "art": "spiel", "canonical": u}
    fehler, warn = P.jsonld_befunde(u, s, konfig)
    assert not fehler and [p["befund"] for p in warn] == ["erwarteter Typ fehlt: WebPage"]


# --- R Kaufmännische Rundung ------------------------------------------------------------------------------------------

def test_r1_dezimal_kaufmaennisch():
    assert P.dezimal(2.5) == 3 and P.dezimal(3.5) == 4 and P.dezimal(-2.5) == -3        # nicht 2 / 4 / −2
    assert str(P.dezimal(0.125, 2)) == "0.13" and str(P.dezimal(2.675, 2)) == "2.68"    # Wert wie im JSON
    assert str(P.dezimal(6.25, 1)) == "6.3" and str(P.dezimal(Fraction(1, 8), 2)) == "0.13"
    assert str(P.dezimal(-0.04, 1)) == "0.0" and str(P.dezimal(12, 1)) == "12.0"         # nie „−0,0“


def test_r1_zahl_im_bericht_und_im_reiter():
    assert P.zahl(2.5) == "3" and P.zahl(1234.5) == "1’235" and P.zahl(None, 1) == "–"
    assert P.zahl(0.125, 2) == "0,13" and P.zahl(2.675, 2) == "2,68" and P.zahl(1234.25, 1) == "1’234,3"
    from views import seo_agent as V
    assert V._ctr(7.25) == "7,3 %" and V._ctr(None) == "–"


def test_r1_zahl_im_showcase():
    assert SA.zahl(2.5, "de") == "3" and SA.zahl(2.5, "en") == "3" and SA.zahl(1234.5, "de") == "1’235"
    assert SA.zahl(1234.5, "en") == "1,235" and SA.zahl(6.25, "de", 1) == "6,3" and SA.zahl(6.25, "en", 1) == "6.3"
    assert SA.prozent(12.5, "de", 0) == "13 %" and SA.prozent(7.25, "en") == "7.3%" and SA.prozent(None, "de") == "–"
    assert SA.veraenderung(1025, 1000, "de") == ("+3 %", "ok")                   # vorher +2 % (Gleitkomma 2,4999…)
    assert SA.veraenderung(1025.0, 1000.0, "en") == ("+3%", "ok")                # Klicks kommen als REAL
    assert SA.veraenderung(1004, 1000, "de") == ("±0 %", "mute") and SA.veraenderung(9, 10, "de") == ("−10 %", "bad")
    assert SA.veraenderung(5, None, "de") == ("–", "mute") and SA.veraenderung(None, 5, "de") == ("–", "mute")


def test_r2_klickrate_erst_mal_hundert(tmp_path):
    """29 Klicks bei 400 Impressionen sind 7,25 % (vorher 7,2499… % → Anzeige 7,2 %)."""
    db = S.verbinden(tmp_path / "seo.sqlite")
    db.execute("INSERT INTO gsc_tage (datum, klicks, impressionen, position) VALUES ('2026-12-20', 29, 400, 3.0)")
    z = S.gsc_summen(db, "gsc_tage", "2026-12-01", "2026-12-31")
    assert z["ctr"] == 7.25 and P.zahl(z["ctr"], 1) == "7,3"
    assert 29 / 400 * 100 != 7.25                                                # so rechnete 0.43


# --- T Text im internen Reiter ----------------------------------------------------------------------------------------

def test_t1_reiter_ohne_veralteten_text():
    quelle = (ROOT / "app/views/seo_agent.py").read_text(encoding="utf-8")
    assert "folgt mit 0.42" not in quelle and "/showcase/ki-automation/seo-agent" in quelle
    init = (ROOT / "app/seo_agent/__init__.py").read_text(encoding="utf-8")
    assert "22 Prüfungen" in init and "empfehlungen" in init and "20 Prüfungen" not in init
