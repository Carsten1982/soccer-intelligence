"""Release 0.40.1 – Befunde des SEO-Agenten vom 17.12.2026 (docs/10_SEO_Agent.md, erster Lauf).

F1  Archiv: Hat der vorherige Spieltag noch nicht begonnen (dieser hat ein vorgezogenes Spiel), führt der Pfeil zurück
    auf die Spieltag-Seite statt auf eine Archivseite, die es noch nicht gibt (404; LaLiga Spieltag 22/23).
F2  Das Fenster (Tabs der Spieltag-Seite) rechnet die Website je Liga, Tag und Importstand einmal (Daten.fenster)
    statt für jedes Spiel neu; das Ergebnis bleibt gleich (Sitemap auf dem Server 15–24 s, Agent wartet 20 s).
F3  Die fertige Sitemap bleibt im Speicher: gleiche Stunde und gleicher Datenstand → keine neue Rechnung; neue
    Stunde oder neuer Datenstand → neu; „nicht gefunden“ wird nicht gespeichert.

Ohne Netz, ohne Streamlit; Hilfen aus test_website.py und test_anzeige.py.
"""

from __future__ import annotations

import re
import threading
from collections import OrderedDict
from datetime import date

import pytest
from test_anzeige import game, plan, rnd
from test_website import FakeDaten, zp

from website import daten as D
from website import sitemap as SM
from website import spiel, vorschau
from website.texte import t


# --- F1 Pfeil zurück im Archiv -----------------------------------------------------------------------------------

def _vorgezogen():
    """Spieltag 23 hat ein vorgezogenes Spiel am 16.12.; Spieltag 22 beginnt erst am 22.01."""
    fx = plan(rnd(21, date(2026, 12, 12), date(2026, 12, 13)), rnd(22, date(2027, 1, 22), date(2027, 1, 24)),
              game(23, date(2026, 12, 16), "20:00", "E", "F"), rnd(23, date(2027, 1, 29), date(2027, 1, 31)))
    fx["api_id"] = range(1, len(fx) + 1)
    return FakeDaten({"Bundesliga": fx})


def _pfeil_zurueck(html: str) -> str:
    """Ziel des Pfeils „Spieltag 22“ (der Link direkt vor dem Text)."""
    nav = html[html.index('<nav class="archiv-pfeile"'):]
    m = re.search(r'<a href="([^"]+)"><svg[^>]*>.*?</svg>' + re.escape(t("archiv.spieltag", n=22)) + "</a>", nav)
    assert m, "Pfeil zum Spieltag 22 fehlt"
    return m.group(1)


def test_f1_pfeil_zurueck_auf_spieltag_seite_wenn_vorheriger_nicht_begonnen():
    d = _vorgezogen()
    a = vorschau.beantworten("/vorschau/de/spieltag/bundesliga/2026-27/23/", "datum=2026-12-17", d)
    assert a.status == 200                                                # begonnen (vorgezogenes Spiel)
    html = a.inhalt.decode()
    assert _pfeil_zurueck(html) == "/vorschau/de/spieltag/bundesliga/?datum=2026-12-17"
    assert "/2026-27/22/" not in html                                     # kein Link auf eine 404-Seite
    assert vorschau.beantworten("/vorschau/de/spieltag/bundesliga/2026-27/22/", "datum=2026-12-17", d).status == 404
    en = vorschau.beantworten("/vorschau/en/matchday/bundesliga/2026-27/23/", "datum=2026-12-17", d).inhalt.decode()
    assert "/2026-27/22/" not in en


def test_f1_pfeil_zurueck_ins_archiv_wenn_vorheriger_begonnen():
    d = _vorgezogen()
    html = vorschau.beantworten("/vorschau/de/spieltag/bundesliga/2026-27/23/", "datum=2027-01-23", d).inhalt.decode()
    assert _pfeil_zurueck(html) == "/vorschau/de/spieltag/bundesliga/2026-27/22/?datum=2027-01-23"


# --- F2 Fenster einmal je Liga und Tag ----------------------------------------------------------------------------

class MitFenster(FakeDaten):
    """FakeDaten mit dem Zwischenspeicher der echten Daten-Klasse (fenster, _merken)."""
    MAX_EINTRAEGE = D.Daten.MAX_EINTRAEGE
    fenster = D.Daten.fenster
    _merken = D.Daten._merken

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._lock, self._schluessel = threading.RLock(), ("probe",)
        self._cache, self._rechnend = OrderedDict(), {}                        # seit 0.48 (test_release_048 B2)


@pytest.fixture
def zaehler(monkeypatch):
    aufrufe = []
    echt = D.upcoming
    monkeypatch.setattr(D, "upcoming", lambda *a: aufrufe.append(a) or echt(*a))
    return aufrufe


def _saison():
    fx = plan(rnd(10, date(2026, 11, 13), date(2026, 11, 15)), rnd(11, date(2026, 11, 20), date(2026, 11, 22)),
              rnd(12, date(2026, 11, 27), date(2026, 11, 29)), rnd(13, date(2026, 12, 4), date(2026, 12, 6)))
    fx["api_id"] = range(1, len(fx) + 1)
    return fx


def test_f2_fenster_einmal_je_liga_und_tag(zaehler):
    d = MitFenster({"Bundesliga": _saison()})
    morgens, abends = zp("2026-11-18T09:00"), zp("2026-11-18T21:30")
    erwartet = D.fenster_rechnen(_saison(), morgens)
    zaehler.clear()
    assert d.fenster("Bundesliga", morgens) == erwartet == frozenset({2, 3})   # Spieltag 11 ist der Tab
    assert d.fenster("Bundesliga", abends) == erwartet
    assert len(zaehler) == 1                                                    # gleicher Tag: nur einmal gerechnet
    assert d.fenster("Bundesliga", zp("2026-11-24T09:00")) == frozenset({4, 5})
    assert len(zaehler) == 2                                                    # neuer Tag: neu gerechnet
    d._schluessel = ("neue Daten",)
    d.fenster("Bundesliga", abends)
    assert len(zaehler) == 3                                                    # neuer Datenstand: neu gerechnet


def test_f2_spielseiten_und_sitemap_unveraendert(zaehler):
    """Gleiche Spieldaten und gleiche Sitemap wie mit der Rechnung je Spiel (FakeDaten ohne fenster)."""
    class Je(FakeDaten):
        def zeitpunkt(self):
            return zp("2026-11-18T09:00")

    class Einmal(MitFenster):
        def zeitpunkt(self):
            return zp("2026-11-18T09:00")

    alt, neu = Je({"Bundesliga": _saison()}), Einmal({"Bundesliga": _saison()})
    for i in range(1, 9):
        a, n = spiel.spiel_daten(alt, i, alt.zeitpunkt()), spiel.spiel_daten(neu, i, neu.zeitpunkt())
        assert a == n
    assert [spiel.spiel_daten(neu, i, neu.zeitpunkt())["im_fenster"] for i in range(1, 9)] == [
        False, False, True, True, False, False, False, False]
    frisch = Einmal({"Bundesliga": _saison()})                     # leerer Zwischenspeicher
    zaehler.clear()
    teil = SM.sitemap("/sitemaps/bundesliga-2026-27.xml", frisch)
    assert len(zaehler) == 1                                       # vorher je Spiel einmal (hier 8, Serie A 380)
    assert teil == SM.sitemap("/sitemaps/bundesliga-2026-27.xml", alt)
    assert "/de/spiel/bundesliga/" in teil                         # Spielseiten sind drin (Vergleich nicht leer)


# --- F3 Sitemap im Speicher ---------------------------------------------------------------------------------------

class Uhr(FakeDaten):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.jetzt, self.stand_daten = "2026-11-18T09:05", ("v1",)

    def zeitpunkt(self):
        return zp(self.jetzt)

    def dateistand(self):
        return self.stand_daten


def test_f3_sitemap_bleibt_im_speicher(monkeypatch):
    vorschau.SITEMAPS.leeren()
    gerechnet = []
    echt = SM.sitemap
    monkeypatch.setattr(SM, "sitemap", lambda rest, d: gerechnet.append(rest) or echt(rest, d))
    d = Uhr({"Bundesliga": _saison()})
    erster = vorschau.beantworten("/vorschau/sitemaps/bundesliga-2026-27.xml", "", d)
    assert erster.status == 200 and erster.kopf["Cache-Control"] == "public, max-age=3600"
    d.jetzt = "2026-11-18T09:55"
    assert vorschau.beantworten("/vorschau/sitemaps/bundesliga-2026-27.xml", "", d).inhalt == erster.inhalt
    assert len(gerechnet) == 1                                     # gleiche Stunde, gleicher Datenstand
    d.jetzt = "2026-11-18T10:00"
    vorschau.beantworten("/vorschau/sitemaps/bundesliga-2026-27.xml", "", d)
    assert len(gerechnet) == 2                                     # neue Stunde
    d.stand_daten = ("v2",)
    vorschau.beantworten("/vorschau/sitemaps/bundesliga-2026-27.xml", "", d)
    assert len(gerechnet) == 3                                     # neue Daten
    vorschau.beantworten("/vorschau/sitemap.xml", "", d)
    assert len(gerechnet) == 4                                     # anderer Teil: eigener Eintrag
    for _ in range(2):
        assert vorschau.beantworten("/vorschau/sitemaps/gibt-es-nicht.xml", "", d).status == 404
    assert len(gerechnet) == 6                                     # 404 wird nicht gespeichert
    vorschau.SITEMAPS.leeren()


def test_f3_sitemap_haelt_seiten_nicht_auf():
    """Eigener Speicher mit eigener Sperre: Die Rechnung der Sitemap blockiert keine Seite."""
    assert vorschau.SITEMAPS is not vorschau.SEITEN
    # seit 0.47 Sperre je Seite und eigene Plätze je Speicher (Befund 9, tests/test_release_047.py)
    assert vorschau.SITEMAPS._sperre is not vorschau.SEITEN._sperre
    assert vorschau.SITEMAPS._plaetze is not vorschau.SEITEN._plaetze
