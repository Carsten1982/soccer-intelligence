"""Version 0.43: `lastmod` in der Sitemap (docs/08_Website.md, Abschnitt 10, Variante B „Fingerabdruck“) und die
Prüfungen 21 „hreflang“ und 22 „Strukturierte Daten“ des SEO-Agenten (docs/10_SEO_Agent.md, Abschnitt 14).

Website mit den Test-Attrappen aus test_website.py (ohne Excel), SEO-Agent gegen die Attrappe tests/seo_attrappe.py.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

import pytest
import seo_attrappe as A
from test_website import HIGH, kpi, match
from test_website_021 import dienst  # noqa: F401 - Fixture

from seo_agent import crawler as C
from seo_agent import einstellungen as SE
from seo_agent import empfehlungen as EM
from seo_agent import google as G
from seo_agent import pruefungen as P
from seo_agent import speicher as S
from website import daten as WD
from website import lastmod as LM
from website import sitemap as SM
from website import vorschau
from website.texte import t

ROOT = Path(__file__).resolve().parents[1]
SO = datetime(2026, 12, 13, 1, 0)
D = A.D


def _still(*_a, **_k):
    return None


@pytest.fixture
def konfig():
    return SE.laden()


def _zp(d, jetzt: datetime):
    d.zeitpunkt = lambda: WD.Zeitpunkt(jetzt, datetime(2026, 11, 16, 4, 5), None)


def _datei(ordner) -> dict:
    return json.loads((ordner / LM.DATEI).read_text(encoding="utf-8"))


# --- L1 lastmod: Fingerabdruck und Speicher -------------------------------------------------------------------------

def test_l1_erster_lauf_und_gleicher_inhalt(dienst, tmp_path):  # noqa: F811
    """Erster Lauf: alle Adressen mit dem Zeitpunkt des Laufs. Gleicher Inhalt eine Stunde und einen Tag später:
    kein neuer lastmod (die Uhrzeit allein ist keine Änderung)."""
    dienst.import_dir = tmp_path
    r = LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 10, 0))
    assert r["geschrieben"] and r["geaendert"] == r["anzahl"] > 20 and r["fehler"] is None
    a = _datei(tmp_path)["adressen"]
    assert a[f"{D}/de/methodik/"]["lastmod"] == "2026-11-16T10:00:00+01:00" and a[f"{D}/de/methodik/"]["teil"] == "seiten"
    assert f"{D}/en/match/bundesliga/e-f-1388512/" in a and a[f"{D}/en/match/bundesliga/e-f-1388512/"]["teil"] == \
        "bundesliga-2026-27"
    for jetzt in (datetime(2026, 11, 16, 11, 0), datetime(2026, 11, 17, 11, 0)):
        _zp(dienst, jetzt)
        assert LM.aktualisieren(tmp_path, dienst, jetzt)["geaendert"] == 0
    assert _datei(tmp_path)["adressen"][f"{D}/de/methodik/"]["lastmod"] == "2026-11-16T10:00:00+01:00"


def test_l1_neue_werte_aendern_nur_betroffene_seiten(dienst, tmp_path):  # noqa: F811
    dienst.import_dir = tmp_path
    LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 10, 0))
    dienst._kpis["E"] = match(kpi03=kpi(HIGH, 61))                     # neues Ergebnis vor dem Stichtag: andere Werte
    _zp(dienst, datetime(2026, 11, 16, 11, 0))
    r = LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 11, 0))
    a = _datei(tmp_path)["adressen"]
    neu = {u for u, e in a.items() if e["lastmod"] == "2026-11-16T11:00:00+01:00"}
    assert f"{D}/de/spiel/bundesliga/e-f-1388512/" in neu and f"{D}/en/match/bundesliga/e-f-1388512/" in neu
    assert f"{D}/de/methodik/" not in neu and f"{D}/de/impressum/" not in neu and f"{D}/en/glossary/" not in neu
    assert r["geaendert"] == len(neu) < r["anzahl"]


def test_l1_hauptinhalt_ohne_rahmen():
    html = ('<html><head><title>x</title></head><body><nav>Menü</nav><main id="inhalt"><p>Wert 44</p>'
            '<img src="/statisch/a.png?v=0123abcd"></main><footer>Stand 10:00</footer></body></html>')
    assert LM.hauptinhalt(html) == '<p>Wert 44</p><img src="/statisch/a.png">'
    anders = html.replace("Stand 10:00", "Stand 11:00").replace("Menü", "Menu").replace("0123abcd", "ffff0000")
    assert LM.fingerabdruck(anders) == LM.fingerabdruck(html)
    assert LM.fingerabdruck(html.replace("Wert 44", "Wert 45")) != LM.fingerabdruck(html)
    assert LM.zeit_text(datetime(2026, 7, 1, 14, 37, 12)) == "2026-07-01T14:37:00+02:00"      # Sommerzeit


def test_l1_kontakt_ohne_wechselnde_aufgabe(dienst):  # noqa: F811
    """Die Rechenaufgabe des Kontaktformulars wechselt bei jedem Aufruf – sie darf den Fingerabdruck nicht ändern."""
    from website import adressen as AD
    z = AD.Ziel("kontakt", "de")
    zp = dienst.zeitpunkt()
    assert LM.fingerabdruck(LM.rendern(z, dienst, zp)) == LM.fingerabdruck(LM.rendern(z, dienst, zp))


def test_l1_gesperrte_daten_lassen_datei_unveraendert(dienst, tmp_path):  # noqa: F811
    LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 10, 0))
    vorher = (tmp_path / LM.DATEI).read_text(encoding="utf-8")
    dienst.gesperrt = True
    r = LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 11, 0))
    assert not r["geschrieben"] and "gesperrt" in r["fehler"]
    assert (tmp_path / LM.DATEI).read_text(encoding="utf-8") == vorher


# --- L2 lastmod in der Sitemap ----------------------------------------------------------------------------------------

def test_l2_sitemap_mit_und_ohne_datei(dienst, tmp_path):  # noqa: F811
    dienst.import_dir = tmp_path
    ohne = {t: SM.sitemap(t, dienst) for t in ("/sitemap.xml", "/sitemaps/seiten.xml", "/sitemaps/bundesliga-2026-27.xml")}
    assert all("<lastmod>" not in x for x in ohne.values())                    # Datei fehlt: wie bis 0.42
    LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 10, 0))
    seiten_xml = SM.sitemap("/sitemaps/seiten.xml", dienst)
    assert (f"<url><loc>{D}/de/methodik/</loc><lastmod>2026-11-16T10:00:00+01:00</lastmod><xhtml:link"
            in seiten_xml)                                                     # loc, lastmod, dann die Sprachverweise
    assert seiten_xml.count("<lastmod>") == seiten_xml.count("<loc>")
    assert seiten_xml.replace("<lastmod>2026-11-16T10:00:00+01:00</lastmod>", "") == ohne["/sitemaps/seiten.xml"]
    # Index: je Teil der späteste Eintrag
    dienst._kpis["E"] = match(kpi03=kpi(HIGH, 61))
    _zp(dienst, datetime(2026, 11, 16, 12, 0))
    LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 12, 0))
    index = SM.sitemap("/sitemap.xml", dienst)
    assert (f"<loc>{D}/sitemaps/bundesliga-2026-27.xml</loc><lastmod>2026-11-16T12:00:00+01:00</lastmod>" in index)
    teil = SM.sitemap("/sitemaps/bundesliga-2026-27.xml", dienst)
    assert "<lastmod>2026-11-16T12:00:00+01:00</lastmod>" in teil


def test_l2_sitemap_speicher_erneuert_mit_neuer_datei(dienst, tmp_path):  # noqa: F811
    dienst.import_dir = tmp_path
    vorschau.SITEMAPS.leeren()
    assert b"<lastmod>" not in vorschau.beantworten("/vorschau/sitemaps/seiten.xml", "", dienst).inhalt
    LM.aktualisieren(tmp_path, dienst, datetime(2026, 11, 16, 10, 0))
    assert b"<lastmod>" in vorschau.beantworten("/vorschau/sitemaps/seiten.xml", "", dienst).inhalt


def test_l2_import_dienst_startet_nicht_doppelt(tmp_path):
    from importer import dienst as ID
    gestartet = []

    class Prozess:
        def __init__(self, befehl, **kw):
            gestartet.append((befehl, kw))
            self.laeuft = True

        def poll(self):
            return None if self.laeuft else 0

    ID._LASTMOD["prozess"] = None
    assert ID.lastmod_starten(tmp_path, popen=Prozess)
    assert not ID.lastmod_starten(tmp_path, popen=Prozess)                    # der vorige läuft noch
    ID._LASTMOD["prozess"].laeuft = False
    assert ID.lastmod_starten(tmp_path, popen=Prozess)
    befehl, kw = gestartet[0]
    assert befehl[1:] == ["-m", "website.lastmod"] and kw["env"]["SI_IMPORT_DIR"] == str(tmp_path)
    ID._LASTMOD["prozess"] = None


# --- C Crawler: Sitemap-Angaben und JSON-LD ---------------------------------------------------------------------------

def _crawl(seite=None, konfig=None):
    return C.crawlen(konfig or SE.laden(), A.holer(seite), SO, zertifikat=A.zertifikat, uhr=lambda: 0.0,
                     protokoll=_still)


def test_c_crawler_liest_lastmod_hreflang_und_jsonld():
    """Fehler beim Bau (0.43): Der Name der Sitemap-Angaben überdeckte eine andere Variable – der Crawler lieferte
    leere Angaben, die Prüfung hätte jedes lastmod als fehlend gemeldet."""
    seite = A.website()
    alt = (f'<xhtml:link rel="alternate" hreflang="de" href="{D}/de/"/>'
           f'<xhtml:link rel="alternate" hreflang="en" href="{D}/en/"/>')
    seite["/sitemaps/seiten.xml"] = (200, {"content-type": "application/xml"}, (
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml"><url><loc>{D}/de/</loc><lastmod>{A.LASTMOD}</lastmod>{alt}</url>'
        f'<url><loc>{D}/de/methodik/</loc></url></urlset>'))
    e = _crawl(seite)
    sm = e["sitemap_angaben"]
    assert sm[f"{D}/de/"] == {"lastmod": A.LASTMOD, "hreflang": {"de": f"{D}/de/", "en": f"{D}/en/"}}
    assert sm[f"{D}/de/methodik/"] == {"lastmod": None, "hreflang": {}}
    assert sm[f"{D}/de/spiel/bundesliga/a-b-1/"]["lastmod"] == A.LASTMOD          # andere Teile ebenso
    assert f"{D}/de/spiel/bundesliga/alt-5/" not in sm                            # ältere Saison: nicht im Umfang
    start = e["seiten"][f"{D}/de/"]
    assert start["jsonld"][0]["ok"] and start["jsonld"][0]["daten"]["@graph"][0]["@type"] == "Organization"
    assert start["hreflang"] == {"de": f"{D}/de/", "en": f"{D}/en/", "x-default": f"{D}/de/"}
    assert C.jsonld_lesen(['{"a": 1', '{"@type": "Thing"}']) == [
        {"ok": False, "fehler": "ungültiges JSON (Expecting ',' delimiter, Zeichen 7)"}, {"ok": True, "daten": {"@type": "Thing"}}]


# --- H Prüfung 21 hreflang --------------------------------------------------------------------------------------------

def test_h_bestanden_auf_der_attrappe(konfig):
    p = P.p_hreflang(_crawl(), konfig)
    assert (p["status"], p["bereich"]) == ("bestanden", "indexierung")
    assert p["befund"].startswith("Alle 8 indexierbaren Seiten verweisen gegenseitig")
    assert P.p_hreflang(None, konfig)["status"] == "nicht_geprueft"


def test_h_fehler_und_warnungen(konfig):
    seite = A.website()
    H = {"content-type": "text/html; charset=utf-8"}
    # /en/ nennt /de/ nicht → bei /de/ fehlt der Rückverweis (Fehler); bei /en/ fehlt „de“ (Warnung)
    seite["/en/"] = (200, H, A.html(title="Soccer Intelligence – football analytics with statistics",
                                    canonical=f"{D}/en/", links=A.NAV, hreflang={"en": f"{D}/en/", "x-default": f"{D}/en/"}))
    # Ziel 404 (Fehler) und Ziel noindex (Warnung)
    seite["/de/methodik/"] = (200, H, A.html(title="Methodik: So erkennen wir Auffälligkeiten | Soccer Intelligence",
                                             canonical=f"{D}/de/methodik/", links=A.NAV, ids=["teil-2"],
                                             hreflang={"de": f"{D}/de/methodik/", "en": f"{D}/de/kaputt/",
                                                       "x-default": f"{D}/de/kontakt/"}))
    # x-default fehlt und ein ungültiger Code
    seite["/de/spieltag/bundesliga/"] = (200, H, A.html(
        title="Bundesliga – aktueller Spieltag | Soccer Intelligence", canonical=f"{D}/de/spieltag/bundesliga/",
        links=A.NAV + ["/de/spiel/bundesliga/a-b-1/", "/de/spieltag/bundesliga/2026-27/1/"],
        hreflang={"de": f"{D}/de/spieltag/bundesliga/", "en": f"{D}/en/matchday/bundesliga/", "deutsch": f"{D}/x/"}))
    p = P.p_hreflang(_crawl(seite), konfig)
    befunde = {(x["url"], x["befund"], x["regel"]) for x in p["probleme"]}
    assert p["status"] == "fehler"
    assert (f"{D}/de/", f"Rückverweis fehlt: {D}/en/ („en“) nennt diese Seite nicht", "hreflang_rueckverweis") in befunde
    assert (f"{D}/en/", "fehlt: de", "hreflang_unvollstaendig") in befunde
    assert (f"{D}/de/methodik/", f"Ziel „en“ {D}/de/kaputt/: HTTP 404", "hreflang_ziel") in befunde
    assert (f"{D}/de/methodik/", f"Ziel „x-default“ {D}/de/kontakt/ ist noindex", "hreflang_ziel") in befunde
    assert (f"{D}/de/spieltag/bundesliga/", "fehlt: x-default", "hreflang_unvollstaendig") in befunde
    assert (f"{D}/de/spieltag/bundesliga/", "ungültiger Sprachcode: deutsch", "hreflang_unvollstaendig") in befunde
    assert p["befund"] == "1× fehlt der Rückverweis; 1 Ziel(e) nicht erreichbar; 3 Seite(n) mit unvollständigen oder " \
        "unpassenden Angaben"


def test_h_sitemap_weicht_vom_kopf_ab(konfig):
    seite = A.website()
    alt = (f'<xhtml:link rel="alternate" hreflang="de" href="{D}/de/methodik/"/>'
           f'<xhtml:link rel="alternate" hreflang="en" href="{D}/en/methodology/"/>'
           f'<xhtml:link rel="alternate" hreflang="x-default" href="{D}/de/methodik/"/>')
    seite["/sitemaps/seiten.xml"] = (200, {"content-type": "application/xml"}, (
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml"><url><loc>{D}/de/methodik/</loc>{alt}</url></urlset>'))
    p = P.p_hreflang(_crawl(seite), konfig)
    assert p["status"] == "warnung"
    assert [x["befund"] for x in p["probleme"]] == ["Kopf und Sitemap nennen verschiedene Ziele"]


# --- J Prüfung 22 Strukturierte Daten ---------------------------------------------------------------------------------

def test_j_bestanden_auf_der_attrappe(konfig):
    p = P.p_strukturierte_daten(_crawl(), {}, konfig)
    assert (p["status"], p["bereich"]) == ("bestanden", "onpage")
    assert p["befund"] == ("Alle 8 indexierbaren Seiten mit gültigen strukturierten Daten; Google: noch keine Angaben "
                           "(folgen mit der nächsten Indexierungsprüfung)")


def test_j_eigene_befunde(konfig):
    seite = A.website()
    H = {"content-type": "text/html; charset=utf-8"}
    a_b = f"{D}/de/spiel/bundesliga/a-b-1/"
    seite["/de/methodik/"] = (200, H, A.html(canonical=f"{D}/de/methodik/", links=A.NAV, jsonld='{"@type": "WebPage",'))
    fremd = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Start", "item": "https://example.org/"},
            {"@type": "ListItem", "position": 2, "name": "Spieltag", "item": f"{D}/de/spieltag/bundesliga/"}]},
        {"@type": "WebPage", "name": "A – B"}]}
    seite["/de/spiel/bundesliga/a-b-1/"] = (200, H, A.html(canonical=a_b, links=A.NAV, jsonld=json.dumps(fremd)))
    seite["/de/spieltag/bundesliga/2026-27/1/"] = (200, H, A.html(
        canonical=f"{D}/de/spieltag/bundesliga/2026-27/1/", links=A.NAV, jsonld=json.dumps({"@type": "WebPage",
                                                                                           "name": "x", "url": f"{D}/x/"})))
    p = P.p_strukturierte_daten(_crawl(seite), {}, konfig)
    befunde = {(x["url"], x["befund"], x["regel"]) for x in p["probleme"]}
    assert p["status"] == "fehler"
    assert any(u == f"{D}/de/methodik/" and r == "jsonld_ungueltig" and b.startswith("JSON-LD nicht lesbar")
               for u, b, r in befunde)
    assert (a_b, "WebPage: Pflichtfeld fehlt (url)", "jsonld_angaben") in befunde
    assert (a_b, "BreadcrumbList: item nicht auf der eigenen Domain", "jsonld_angaben") in befunde
    assert (a_b, f"letzter Navigationspunkt {D}/de/spieltag/bundesliga/ ist nicht die Seite selbst",
            "jsonld_angaben") in befunde
    assert (f"{D}/de/spieltag/bundesliga/2026-27/1/", "erwarteter Typ fehlt: BreadcrumbList", "jsonld_typ") in befunde


def test_j_google_rich_results(konfig):
    antwort = {"inspectionResult": {"indexStatusResult": {"verdict": "PASS"}, "richResultsResult": {
        "verdict": "FAIL", "detectedItems": [{"richResultType": "Breadcrumbs", "items": [{"name": "x", "issues": [
            {"issueMessage": "Missing field \"item\"", "severity": "ERROR"},
            {"issueMessage": "Missing field \"name\"", "severity": "WARNING"}]}]}]}}}
    rich = G.rich_results(antwort["inspectionResult"]["richResultsResult"])
    assert rich == {"verdict": "FAIL", "typen": ["Breadcrumbs"], "fehler": ['Breadcrumbs: Missing field "item"'],
                    "warnungen": ['Breadcrumbs: Missing field "name"']}
    assert G.rich_results(None) is None
    insp = {f"{D}/de/methodik/": {"zeit": "2026-12-13T05:00:00", "rich": rich}}
    p = P.p_strukturierte_daten(_crawl(), insp, konfig)
    assert p["status"] == "fehler" and p["befund"].endswith("; Google: 1 Seite(n) geprüft")
    assert [(x["schweregrad"], x["befund"], x["regel"]) for x in p["probleme"]] == [
        ("hoch", 'Google: Breadcrumbs: Missing field "item"', "jsonld_google"),
        ("mittel", 'Google: Breadcrumbs: Missing field "name"', "jsonld_google")]
    # Regel 2 (Entscheid Carsten 18.12.2026): nur eine Warnung von Google → Warnung
    insp[f"{D}/de/methodik/"]["rich"] = {**rich, "fehler": []}
    assert P.p_strukturierte_daten(_crawl(), insp, konfig)["status"] == "warnung"


def test_j_speicher_mit_rich_results_und_alter_datenbank(tmp_path):
    pfad = tmp_path / "seo.sqlite"
    alt = sqlite3.connect(pfad)                                                # Datenbank aus 0.40–0.42
    alt.execute("CREATE TABLE inspektion (url TEXT, zeit TEXT, verdict TEXT, abdeckung TEXT, indexierung TEXT, "
                "abruf TEXT, robots TEXT, google_canonical TEXT, eigener_canonical TEXT, letzter_crawl TEXT, "
                "PRIMARY KEY (url, zeit))")
    alt.execute("INSERT INTO inspektion VALUES ('u1', '2026-12-07T05:00:00', 'PASS', '', '', '', '', '', '', '')")
    alt.commit()
    alt.close()
    db = S.verbinden(pfad)
    S.inspektion_speichern(db, "u2", datetime(2026, 12, 13, 5, 0), {"verdict": "PASS", "rich": {"fehler": ["x"]}})
    letzte = S.inspektion_letzte(db)
    assert letzte["u1"]["rich"] is None and letzte["u2"]["rich"] == {"fehler": ["x"]}


# --- S Sitemap: lastmod geprüft, Google zuletzt gelesen ---------------------------------------------------------------

def test_s_lastmod_in_der_zukunft_oder_fehlend(konfig):
    seite = A.website()
    seite["/sitemaps/seiten.xml"] = (200, {"content-type": "application/xml"}, A.urlset(
        ["/de/", "/en/", "/de/methodik/", "/de/spieltag/bundesliga/", "/de/kontakt/"], lastmod=None))
    seite["/sitemaps/bundesliga-2026-27.xml"] = (200, {"content-type": "application/xml"}, A.urlset(
        ["/de/spiel/bundesliga/a-b-1/", "/de/spieltag/bundesliga/2026-27/1/", "/de/spiel/bundesliga/verwaist-9/"],
        lastmod="2026-12-14T09:00:00+01:00"))                                  # nach dem Crawler-Lauf (13.12. 01:00)
    crawl = _crawl(seite)
    # ohne vorigen Lauf: fehlende Angaben sind neu (Messlauf folgt) – nur die Zukunft zählt
    p = P.p_sitemap_inhalt(crawl)
    lm = [x for x in p["probleme"] if x.get("regel") == "sitemap_lastmod"]
    assert {x["befund"] for x in lm} == {"lastmod in der Zukunft (2026-12-14T09:00:00+01:00)"} and len(lm) == 3
    # mit vorigem Lauf: dieselben Adressen standen schon in der Sitemap → fehlender lastmod ist ein Befund
    p = P.p_sitemap_inhalt(crawl, {"sitemap_urls": crawl["sitemap_urls"]})
    fehlt = [x["url"] for x in p["probleme"] if x["befund"] == "lastmod fehlt"]
    assert len(fehlt) == 5 and f"{D}/de/methodik/" in fehlt
    assert "8 Adresse(n) mit fehlendem oder unplausiblem lastmod" in p["befund"] and p["status"] == "warnung"
    # wie die Website: lastmod vorhanden und plausibel → kein Befund
    assert not [x for x in P.p_sitemap_inhalt(_crawl(), {"sitemap_urls": crawl["sitemap_urls"]})["probleme"]
                if x.get("regel") == "sitemap_lastmod"]


def test_s_google_zuletzt_gelesen():
    gsc = [{"pfad": f"{D}/sitemap.xml", "fehler": 0, "warnungen": 0, "geladen": "2026-12-12T23:30:00Z"},
           {"pfad": f"{D}/sitemaps/seiten.xml", "fehler": 0, "warnungen": 0, "geladen": "2026-12-10T08:00:00.123Z"}]
    assert P.sitemap_gelesen(gsc) == datetime(2026, 12, 13, 0, 30)               # Schweizer Zeit
    p = P.p_sitemap_erreichbar(_crawl(), gsc)
    assert p["befund"].endswith("Search Console: 0 Fehler, 0 Warnungen, von Google zuletzt gelesen am 13.12.2026")
    assert P.sitemap_gelesen([]) is None


# --- E Empfehlungen, Texte, Bericht -----------------------------------------------------------------------------------

NEUE_REGELN = ("sitemap_lastmod", "hreflang_ziel", "hreflang_rueckverweis", "hreflang_unvollstaendig",
               "jsonld_ungueltig", "jsonld_typ", "jsonld_angaben", "jsonld_google")


def test_e_regeln_und_texte():
    for r in NEUE_REGELN:
        regel = EM.REGELN[r]
        assert regel["bereich"] in ("indexierung", "onpage") and len(regel["de"]) == len(regel["en"]) == 2
        assert all(x and "{" not in x for x in regel["de"] + regel["en"])
    for pid, de, en in (("hreflang", "hreflang", "hreflang"), ("strukturierte_daten", "Strukturierte Daten",
                                                               "Structured data")):
        assert (t(f"showcase.seo.pr_{pid}", "de"), t(f"showcase.seo.pr_{pid}", "en")) == (de, en)


def test_e_bericht_mit_22_pruefungen_und_empfehlungen(tmp_path, konfig):
    from seo_agent import lauf as L
    seite = A.website()
    H = {"content-type": "text/html; charset=utf-8"}
    seite["/de/methodik/"] = (200, H, A.html(canonical=f"{D}/de/methodik/", links=A.NAV, ids=["teil-2"],
                                             jsonld="{kaputt"))
    assert L.ausfuehren("crawler", tmp_path, SO, True, protokoll=_still, uhr=lambda: SO, holen=A.holer(seite),
                        zertifikat=A.zertifikat)[0]
    b = json.loads((SE.ordner(tmp_path) / SE.BERICHT).read_text(encoding="utf-8"))
    ids = [p["id"] for p in b["pruefungen"]]
    assert len(ids) == 22 and ids.index("hreflang") == ids.index("canonical") + 1
    assert ids.index("strukturierte_daten") == ids.index("alt") + 1
    assert b["sitemap_google"] is None
    e = EM.laden(tmp_path)
    x = {i["id"]: i for i in e["liste"]}["jsonld_ungueltig|methodik"]
    assert (x["dringlichkeit"], x["anzahl"], x["bereich"]) == ("hoch", 1, "onpage")


def test_e_showcase_zeigt_neue_pruefungen(dienst, tmp_path):  # noqa: F811
    from seo_agent import lauf as L
    assert L.ausfuehren("crawler", tmp_path, SO, True, protokoll=_still, uhr=lambda: SO, holen=A.holer(),
                        zertifikat=A.zertifikat)[0]
    dienst.import_dir = tmp_path
    for pfad, namen in (("/showcase/ki-automation/seo-agent", ("hreflang", "Strukturierte Daten")),
                        ("/en/showcase/ai-automation/seo-agent", ("hreflang", "Structured data"))):
        vorschau.SEITEN.leeren()
        html = vorschau.beantworten("/vorschau" + pfad, "", dienst).inhalt.decode()
        assert html.count('class="sq-pruefung"') == 22
        assert all(n in html for n in namen)
