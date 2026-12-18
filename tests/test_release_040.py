"""Version 0.40: SEO-Agent, Etappe 1 „Messung“ (docs/10_SEO_Agent.md) und Sitemap mit der ganzen Saison (F1)."""

from __future__ import annotations

from datetime import datetime

from test_website_021 import dienst  # noqa: F401 - Fixture

from website import seo
from website import sitemap as SM


# --- F1 Sitemap: Spielseiten der ganzen Saison 2026/27 (Fehler seit 0.35, gefunden 15.12.2026) ----------------------

def test_f1_sitemap_ganze_saison(dienst, monkeypatch):  # noqa: F811
    """Seit 0.35 sind Spielseiten der Saison 2026/27 auch mit Anstoss vor dem Livegang indexierbar (seo.py); die
    Sitemap filterte aber weiter nach Anstoss ab index_ab. Seite und Sitemap müssen dieselbe Regel nutzen."""
    k = seo.Konfig(datetime(2026, 11, 26), "2025/2026", 6, "2026/2027")
    monkeypatch.setattr(seo, "konfig", lambda: k)
    teil = SM.sitemap("/sitemaps/bundesliga-2026-27.xml", dienst)
    assert "/de/spiel/bundesliga/e-f-1388512/" in teil and "/en/match/bundesliga/e-f-1388512/" in teil   # 21.11.2026
    ohne = seo.Konfig(datetime(2026, 11, 26), "2025/2026", 6, None)                   # wie bis 0.34
    monkeypatch.setattr(seo, "konfig", lambda: ohne)
    assert "e-f-1388512" not in SM.sitemap("/sitemaps/bundesliga-2026-27.xml", dienst)


# --- SEO-Agent, Etappe 1 „Messung“ (docs/10_SEO_Agent.md) -----------------------------------------------------------

import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
from datetime import timedelta  # noqa: E402
from fractions import Fraction  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402
import seo_attrappe as A  # noqa: E402

from seo_agent import crawler as C  # noqa: E402
from seo_agent import einstellungen as SE  # noqa: E402
from seo_agent import google as G  # noqa: E402
from seo_agent import lauf as L  # noqa: E402
from seo_agent import pruefungen as P  # noqa: E402
from seo_agent import speicher as S  # noqa: E402
from seo_agent import stand  # noqa: E402
from seo_agent import zeitplan as Z  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SO = datetime(2026, 12, 13, 1, 0)                      # Sonntag, Termin des Crawlers
D = A.D


def _still(*_a, **_k):
    return None


@pytest.fixture
def konfig():
    return SE.laden()


@pytest.fixture
def gecrawlt(tmp_path):
    """Crawler-Lauf über die Attrappe der Website (tests/seo_attrappe.py) → (Ordner, Bericht)."""
    ok, meldung = L.ausfuehren("crawler", tmp_path, SO, True, protokoll=_still, uhr=lambda: SO,
                               holen=A.holer(), zertifikat=A.zertifikat)
    assert ok and meldung == "9 Seiten geprüft"
    return tmp_path, stand.laden(tmp_path)


# --- Konfiguration ---------------------------------------------------------------------------------------------------

def test_s1_konfiguration(konfig):
    assert konfig["search_console_property"] == "https://soccer-intelligence.com/"
    assert konfig["sichtbarkeit"]["bewerten"] is False                         # Entscheid 15.12.2026: nur Info
    assert (konfig["score"]["gut_ab"], konfig["score"]["handlungsbedarf_ab"], konfig["score"]["ziel"]) == (80, 60, 85)
    z = konfig["zeitplan"]
    assert (z["search_console"], z["crawler"], z["pagespeed"], z["inspektion"], z["bericht"]) == (
        "täglich 07:30", "So 01:00", "So 02:00", "So,Mo 05:00", "Mo 05:45")
    assert konfig["inspektion"]["pro_lauf"] <= 2000                              # Kontingent 2000 je Tag und Property
    for teil in (z[a] for a in SE.AUFTRAEGE):
        SE.regel(teil)                                                          # alle Regeln verständlich


def test_s2_keine_geheimnisse():
    """Schlüssel nur in .env: nichts in Konfiguration oder Code; der PSI-Schlüssel nie in der Adresse."""
    texte = [(ROOT / "app/config/seo.toml").read_text(encoding="utf-8")] + [
        p.read_text(encoding="utf-8") for p in (ROOT / "app/seo_agent").glob("*.py")]
    for t in texte:
        assert not re.search(r"AIza[0-9A-Za-z_-]{20,}", t)                      # Google-API-Schlüssel
        assert not re.search(r"sk-[0-9A-Za-z_-]{20,}", t)                       # OpenAI-Schlüssel
        assert "BEGIN PRIVATE KEY" not in t
    g = (ROOT / "app/seo_agent/google.py").read_text(encoding="utf-8")
    assert '("key"' not in g and "key=" not in g and "X-goog-api-key" in g


def test_s3_compose_und_einspielen():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    block = compose[compose.index("soccer-import:"):compose.index("soccer-vorschau:")]
    assert "- SI_PAGESPEED_KEY=${SI_PAGESPEED_KEY:-}" in block and "- SI_SEO_AGENT=${SI_SEO_AGENT:-1}" in block
    skript = (ROOT / "tools/einspielen.sh").read_text(encoding="utf-8")
    assert "docker exec soccer-import python -m seo_agent.lauf pruefen" in skript
    assert os.environ.get("SI_SEO_AGENT") == "0"                                # Tests starten nie echte Läufe


def test_s4_seitenart():
    assert SE.seitenart(f"{D}/de/", D)["art"] == "start"
    a = SE.seitenart(f"{D}/en/match/bundesliga/e-f-1388512/", D)
    assert (a["art"], a["lang"], a["liga"]) == ("spiel", "en", "bundesliga")
    assert SE.seitenart("https://example.org/x", D)["art"] == "extern"
    assert SE.seitenart(f"{D}/gibt-es-nicht/", D)["art"] == "sonstige"


def test_s5_zertifikat_mindestens_tls12(monkeypatch):
    """CodeQL (0.40): Die Prüfung des Zertifikats darf kein TLS 1.0/1.1 zulassen."""
    import socket
    import ssl
    gesehen = {}

    class Verbindung:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def getpeercert(self):
            return {"notAfter": "Feb  1 12:00:00 2027 GMT"}

    class Kontext:
        minimum_version = ssl.TLSVersion.MINIMUM_SUPPORTED

        def wrap_socket(self, roh, server_hostname=None):
            gesehen["min"] = self.minimum_version
            return Verbindung()
    monkeypatch.setattr(ssl, "create_default_context", lambda: Kontext())
    monkeypatch.setattr(socket, "create_connection", lambda *a, **k: Verbindung())
    z = C.zertifikat_pruefen("soccer-intelligence.com", datetime(2026, 12, 15))
    assert gesehen["min"] == ssl.TLSVersion.TLSv1_2
    assert (z["gueltig"], z["bis"], z["tage"]) == (True, "2027-02-01", 48)


# --- Crawler ---------------------------------------------------------------------------------------------------------

def test_c1_crawler_umfang(konfig):
    protokoll = []
    e = C.crawlen(konfig, A.holer(protokoll=protokoll), SO, zertifikat=A.zertifikat, uhr=lambda: 0.0, protokoll=_still)
    seiten = set(e["seiten"])
    assert f"{D}/de/spiel/bundesliga/alt-5/" not in seiten                       # alte Saison: nicht im Umfang
    assert f"{D}/de/spiel/bundesliga/verwaist-9/" in seiten                      # aus der Sitemap, nirgends verlinkt
    assert f"{D}/de/spiel/bundesliga/c-d-2/" in seiten                           # verlinkt, nicht in der Sitemap
    assert not any("/vorschau" in u for _, u in protokoll)                      # ausgeschlossen (seo.toml)
    assert not any(u.startswith("mailto:") for _, u in protokoll)
    assert e["saisons"] == {"bundesliga": "2026-27"}
    assert e["seiten"][f"{D}/de/"]["title"] == "Soccer Intelligence – Fussball-Analysen mit Statistik"   # SVG-Titel nicht
    assert e["status_ziele"][f"{D}/de/kaputt/"]["status"] == 404
    assert e["status_ziele"][f"{D}/de/weiter/"]["kette"] == [[f"{D}/de/weiter/", 301], [f"{D}/de/weiter2/", 301]]
    assert {(a["nach"], a["anker"]) for a in e["kaputte_anker"]} == {(f"{D}/de/methodik/", "fehlt")}
    assert e["externe"]["https://example.org/weg"]["status"] == 404
    assert e["https"]["http_status"] == 301 and e["abgebrochen"] is None


def test_c2_crawler_abbruch_nach_hoechstzahl(konfig):
    k = {**konfig, "crawler": {**konfig["crawler"], "hoechstens_seiten": 3}}
    e = C.crawlen(k, A.holer(), SO, zertifikat=A.zertifikat, uhr=lambda: 0.0, protokoll=_still)
    assert len(e["seiten"]) == 3 and "3" in e["abgebrochen"]


# --- Prüfungen und Score -----------------------------------------------------------------------------------------------

ERWARTET = {"indexierungsstatus": "nicht_geprueft", "sitemap_erreichbar": "bestanden", "sitemap_inhalt": "warnung",
            "robots": "bestanden", "canonical": "bestanden", "hreflang": "bestanden", "strukturierte_daten": "bestanden", "http_status": "fehler", "links": "fehler",
            "weiterleitungen": "fehler", "verwaist": "warnung", "title": "warnung", "description": "fehler",
            "dubletten": "warnung", "h1": "warnung", "alt": "warnung", "https": "bestanden", "mobil": "bestanden",
            "pagespeed": "nicht_geprueft", "cwv": "nicht_geprueft", "klicktrend": "nicht_geprueft",
            "ctr": "nicht_geprueft"}


def test_p1_alle_pruefungen(gecrawlt):
    _, b = gecrawlt
    assert {p["id"]: p["status"] for p in b["pruefungen"]} == ERWARTET
    assert len(b["pruefungen"]) == 22                                         # seit 0.43 (bis 0.42: 20)
    assert sum(1 for p in b["pruefungen"] if p["bereich"] in P.SCORE_BEREICHE) == 20    # A4: Sichtbarkeit nicht im Score
    pr = {p["id"]: p for p in b["pruefungen"]}
    assert pr["sitemap_inhalt"]["urls"] == [f"{D}/de/kontakt/", f"{D}/de/spiel/bundesliga/c-d-2/"]
    assert pr["verwaist"]["urls"] == [f"{D}/de/kontakt/", f"{D}/de/spiel/bundesliga/verwaist-9/"]
    assert pr["description"]["urls"] == [f"{D}/de/spieltag/bundesliga/2026-27/1/"]
    assert pr["h1"]["urls"] == pr["alt"]["urls"] == [f"{D}/de/methodik/"]


def test_p2_score_bericht(gecrawlt):
    """Seit 0.43 (hreflang und strukturierte Daten bestanden): Indexierung (100+50+100+100+100)/5 = 90; Technik
    (0+0+0+50)/4 = 12,5 → 13 (kaufmännisch, nicht 12); OnPage (50+0+50+50+50+100)/6 = 50; Performance 100. Gesamt
    aus den ungerundeten Teilwerten: 252,5/4 = 63,125 → 63 (bis 0.42: 88/13/40/100, Gesamt 60)."""
    _, b = gecrawlt
    sc = b["score"]
    assert sc["teilwerte"] == {"indexierung": 90, "technik": 13, "onpage": 50, "performance": 100}
    assert (sc["gesamt"], sc["einstufung"], sc["bis_ziel"], sc["bewertet"]) == (63, "handlungsbedarf", 22, 17)
    assert b["zusammenfassung"] == {"fehler": 4, "warnung": 6, "bestanden": 7, "nicht_geprueft": 3}
    k = b["kennzahlen"]
    assert (k["gepruefte_urls"], k["beabsichtigt"], k["noch_nicht_geprueft"]) == (9, 1, 8)
    assert b["technik"]["arten"]["Fehler 404"] == 1 and b["technik"]["arten"]["Weiterleitungskette"] == 1


def _pr(bereich, status):
    return {"bereich": bereich, "status": status}


def test_p3_score_regeln(konfig):
    pr = [_pr("technik", s) for s in ("bestanden", "bestanden", "bestanden", "warnung", "fehler")]
    pr += [_pr("technik", "nicht_geprueft"), _pr("sichtbarkeit", "fehler"), _pr("sichtbarkeit", "info")]
    sc = P.score(pr, konfig)
    assert sc["teilwerte"]["technik"] == 70 and sc["gesamt"] == 70             # (300 + 50 + 0) / 5
    assert sc["teilwerte"]["indexierung"] is None and sc["bewertet"] == 5
    assert P.score([], konfig)["gesamt"] is None
    assert [P.runden(Fraction(x, 2)) for x in (1, 3, 5, 159)] == [1, 2, 3, 80]  # 0,5 → 1, 2,5 → 3, 79,5 → 80
    for g, e in ((80, "gut"), (79, "handlungsbedarf"), (60, "handlungsbedarf"), (59, "kritisch")):
        pr = [_pr("onpage", "bestanden")] * g + [_pr("onpage", "fehler")] * (100 - g)
        assert P.score(pr, konfig)["einstufung"] == e


def _suche(klicks, vorher, seiten=()):
    return {"bis": "2026-12-14", "zeitraeume": {"28": {"aktuell": {"klicks": klicks}, "vorher": {"klicks": vorher}}},
            "seiten": list(seiten)}


def test_p4_sichtbarkeit_nur_info(konfig):
    """Entscheid 15.12.2026: Klicktrend und CTR nur Info – nie Warnung/Fehler, ausser bewerten = true."""
    seite = {"seite": f"{D}/de/", "impressionen": 500, "position": 4.0, "ctr": 0.4}
    trend, ctr = P.p_sichtbarkeit(_suche(10, 100, [seite]), konfig)
    assert (trend["status"], ctr["status"]) == ("info", "info")
    assert "−90 %" in trend["befund"]
    k = {**konfig, "sichtbarkeit": {**konfig["sichtbarkeit"], "bewerten": True}}
    trend, ctr = P.p_sichtbarkeit(_suche(10, 100, [seite]), k)
    assert (trend["status"], ctr["status"]) == ("fehler", "warnung")
    trend, _ = P.p_sichtbarkeit(_suche(80, 100), k)
    assert trend["status"] == "warnung"                                         # −20 %
    trend, _ = P.p_sichtbarkeit(_suche(5, 10), k)
    assert trend["status"] == "info" and "zu wenig Daten" in trend["befund"]    # unter 50 Klicks
    assert P.score([trend, ctr], konfig)["gesamt"] is None                       # nie im Score


def _crawl(*urls):
    return {"seiten": {u: {"status": 200, "indexierbar": True} for u in urls}}


def test_p5_indexierungsstatus(konfig):
    kern, spiel = f"{D}/de/", f"{D}/de/spiel/bundesliga/a-b-1/"
    weitere = [f"{D}/de/spiel/bundesliga/x-{i}/" for i in range(4)]
    crawl = _crawl(kern, spiel, *weitere)
    ok = {"verdict": "PASS"}
    insp = {kern: ok, spiel: ok, **{u: ok for u in weitere}}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "bestanden"
    insp[spiel] = {"verdict": "NEUTRAL", "abdeckung": "Crawled - currently not indexed"}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "bestanden"     # 5 von 6 = 83 % ≥ 80 %
    insp[weitere[0]] = {"verdict": "NEUTRAL"}
    r = P.p_indexierungsstatus(crawl, insp, konfig)
    assert r["status"] == "warnung" and "67 %" in r["befund"]                   # 4 von 6
    insp[kern] = {"verdict": "NEUTRAL"}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "fehler"     # Kernseite nicht indexiert
    insp = {kern: ok, spiel: {"verdict": "FAIL", "indexierung": "BLOCKED_BY_META_TAG"}}
    r = P.p_indexierungsstatus(crawl, insp, konfig)
    assert r["status"] == "fehler" and "4 noch nicht geprüft" in r["befund"]   # eigener Blocker


# --- Quellen: PageSpeed, Search Console, URL-Prüfung -------------------------------------------------------------------

class _Antwort:
    def __init__(self, status_code=200, daten=None, text=""):
        self.status_code, self._daten, self.text = status_code, daten, text or json.dumps(daten or {})

    def json(self):
        return self._daten


PSI_ANTWORT = {
    "lighthouseResult": {
        "categories": {"performance": {"score": 0.87}, "seo": {"score": 1}, "accessibility": {"score": 0.95},
                       "best-practices": {"score": 0.96}},
        "audits": {"largest-contentful-paint": {"numericValue": 2650.4}, "cumulative-layout-shift": {"numericValue": 0.02},
                   "total-blocking-time": {"numericValue": 180}, "viewport": {"score": 1, "title": "viewport"},
                   "font-size": {"score": 0, "title": "Schriftgrösse zu klein"}}},
    "loadingExperience": {"metrics": {"INTERACTION_TO_NEXT_PAINT": {"percentile": 210}}}}


def test_q1_pagespeed_schluessel_im_kopf(monkeypatch):
    import requests
    gesehen = {}

    def get(url, params=None, headers=None, timeout=None):
        gesehen.update(url=url, params=params, headers=headers)
        return _Antwort(200, PSI_ANTWORT)
    monkeypatch.setattr(requests, "get", get)
    w = G.messen(f"{D}/de/", "mobile", "geheim-123")
    assert gesehen["headers"] == {"X-goog-api-key": "geheim-123"}
    assert "geheim-123" not in gesehen["url"] and all("geheim-123" not in str(v) for _, v in gesehen["params"])
    assert (w["leistung"], w["seo"], w["barrierefreiheit"], w["praxis"]) == (87, 100, 95, 96)
    assert (w["lcp_ms"], w["cls"], w["tbt_ms"], w["inp_ms"]) == (2650.4, 0.02, 180.0, 210.0)
    assert w["viewport_ok"] is True and w["mobil_befund"] == "Schriftgrösse zu klein"
    nur_ursprung = {**PSI_ANTWORT, "loadingExperience": {**PSI_ANTWORT["loadingExperience"], "origin_fallback": True}}
    assert G.messen(f"{D}/de/", "mobile", "k", holen=lambda: _Antwort(200, nur_ursprung))["inp_ms"] is None   # A14


def test_q2_pagespeed_fehlermeldungen():
    with pytest.raises(G.Fehler, match="SI_PAGESPEED_KEY in .env"):
        G.messen(f"{D}/de/", "mobile", "")
    with pytest.raises(G.Kontingent):
        G.messen(f"{D}/de/", "mobile", "k", holen=lambda: _Antwort(429, text="Quota exceeded"))
    with pytest.raises(G.Fehler, match="nicht aktiviert"):
        G.messen(f"{D}/de/", "mobile", "k", holen=lambda: _Antwort(403, text="PageSpeed API has not been used"))
    with pytest.raises(G.Fehler, match="Schlüssel ist ungültig"):
        G.messen(f"{D}/de/", "mobile", "k", holen=lambda: _Antwort(400, text="API key not valid"))


def test_q3_pagespeed_lauf(gecrawlt, konfig):
    ordner, _ = gecrawlt
    gemessen = []

    def messen(url, strategie):
        gemessen.append((url, strategie))
        return G.messen(url, strategie, "k", holen=lambda: _Antwort(200, PSI_ANTWORT))
    ok, meldung = L.ausfuehren("pagespeed", ordner, SO.replace(hour=2), True, protokoll=_still, uhr=lambda: SO,
                               env={"SI_PAGESPEED_KEY": "k"}, messen=messen)
    assert ok and meldung == f"{len(gemessen)} Messungen"
    urls = {u for u, _ in gemessen}
    assert f"{D}/de/spiel/bundesliga/a-b-1/" in urls                            # meistverlinkte Spielseite
    assert {s for _, s in gemessen} == {"mobile", "desktop"}
    b = stand.laden(ordner)
    pr = {p["id"]: p for p in b["pruefungen"]}
    assert pr["pagespeed"]["status"] == "warnung" and pr["cwv"]["status"] == "warnung"   # 87 < 90; LCP 2,65 s
    assert "INP 210 ms (Felddaten)" in pr["cwv"]["befund"]
    ok, meldung = L.ausfuehren("pagespeed", ordner, SO.replace(hour=3), True, protokoll=_still, env={})
    assert not ok and "SI_PAGESPEED_KEY" in meldung                             # ohne Schlüssel: klar gescheitert


class _Sitzung:
    """Search Console: Suchanalyse, Sitemaps, URL-Prüfung."""
    def __init__(self, tage=(), sperre=False):
        self.tage, self.sperre, self.anfragen = list(tage), sperre, []

    def post(self, url, json=None, timeout=None):  # noqa: A002 - wie requests
        self.anfragen.append((url, json))
        if self.sperre:
            return _Antwort(403, text="User does not have sufficient permission")
        if "searchAnalytics" in url:
            dims = json["dimensions"]
            zeilen = [{"keys": [t[0]] + ([t[1]] if len(dims) > 1 else []), "clicks": t[2], "impressions": t[3],
                       "position": t[4]} for t in self.tage]
            return _Antwort(200, {"rows": zeilen if json["startRow"] == 0 else []})
        return _Antwort(200, {"inspectionResult": {"indexStatusResult": {
            "verdict": "PASS", "coverageState": "Submitted and indexed", "pageFetchState": "SUCCESSFUL"}}})

    def get(self, url, timeout=None):
        return _Antwort(200, {"sitemap": [{"path": f"{D}/sitemap.xml", "errors": "0", "warnings": "1",
                                           "contents": [{"submitted": "120"}]}]})


def test_q4_search_console_gewichtete_position(tmp_path, konfig):
    tage = [("2026-12-13", f"{D}/de/", 3, 100, 2.0), ("2026-12-14", f"{D}/de/", 1, 300, 6.0)]
    s = _Sitzung(tage)
    ok, meldung = L.ausfuehren("search_console", tmp_path, datetime(2026, 12, 15, 7, 30), True, protokoll=_still,
                               sitzung_bauen=lambda: (s, "konto"))
    assert ok and meldung == "Daten bis 14.12.2026: 4 Klicks in 28 Tagen"
    db = S.verbinden(SE.ordner(tmp_path) / SE.DATENBANK)
    try:
        z = S.gsc_summen(db, "gsc_tage", "2026-12-13", "2026-12-14")
        assert (z["klicks"], z["impressionen"], z["position"], z["ctr"]) == (4, 400, 5.0, 1.0)   # (200+1800)/400
        assert S.gsc_sitemaps_letzte(db)[0]["warnungen"] == 1
    finally:
        db.close()
    pr = {p["id"]: p for p in stand.laden(tmp_path)["pruefungen"]}
    assert pr["klicktrend"]["status"] == "info"
    assert "searchAnalytics" in s.anfragen[0][0] and "https%3A%2F%2Fsoccer-intelligence.com%2F" in s.anfragen[0][0]


def test_q5_search_console_ohne_zugang(tmp_path):
    ok, meldung = L.ausfuehren("search_console", tmp_path, datetime(2026, 12, 15, 7, 30), True, protokoll=_still,
                               sitzung_bauen=lambda: (_Sitzung(sperre=True), "konto"))
    assert not ok and "Nutzer und Berechtigungen" in meldung and "6.10" in meldung


def test_q6_inspektion(gecrawlt, konfig):
    ordner, _ = gecrawlt
    assert G.abdeckung_deutsch("Crawled - currently not indexed") == "Gecrawlt – zurzeit nicht indexiert"
    assert G.abdeckung_deutsch("Excluded by ‘noindex’ tag") == "Durch „noindex“ ausgeschlossen"
    assert G.abdeckung_deutsch(None) == "ohne Angabe" and G.abdeckung_deutsch("Neu bei Google") == "Neu bei Google"
    geprueft = []

    def inspizieren(url):
        geprueft.append(url)
        if len(geprueft) == 4:
            raise G.Kontingent("URL-Prüfung: Kontingent erschöpft")
        return {"verdict": "PASS", "abdeckung": "Submitted and indexed"}
    einzeln = {**konfig, "inspektion": {**konfig["inspektion"], "parallel": 1}}   # seit 0.41 parallel: hier der Reihe nach
    ok, meldung = L.ausfuehren("inspektion", ordner, SO.replace(hour=5), True, protokoll=_still, konfig=einzeln,
                               inspizieren=inspizieren, schlafen=_still)
    assert ok and meldung.startswith("3 Adressen geprüft – Tageskontingent erschöpft")
    assert geprueft[:2] == [f"{D}/de/", f"{D}/de/methodik/"]                     # nie geprüfte Kernseiten zuerst
    b = stand.laden(ordner)
    assert b["kennzahlen"]["indexiert"] == 3 and b["kennzahlen"]["noch_nicht_geprueft"] == 5

    def kaputt(url):
        raise G.Fehler("URL-Prüfung: Kein Zugriff auf die Property.")
    ok, meldung = L.ausfuehren("inspektion", ordner, SO.replace(hour=6), True, protokoll=_still, inspizieren=kaputt)
    assert not ok and "Kein Zugriff" in meldung


def test_q7_kandidaten_reihenfolge(konfig):
    jetzt = datetime(2026, 12, 14, 5, 0)
    crawl = {"seiten": {f"{D}/de/": {"status": 200, "indexierbar": True, "art": "start"},
                        f"{D}/de/methodik/": {"status": 200, "indexierbar": True, "art": "methodik"},
                        f"{D}/de/spiel/bundesliga/a-1/": {"status": 200, "indexierbar": True, "art": "spiel"},
                        f"{D}/de/spiel/bundesliga/b-2/": {"status": 200, "indexierbar": True, "art": "spiel"},
                        f"{D}/de/kontakt/": {"status": 200, "indexierbar": False, "art": "kontakt"}}}
    letzte = {f"{D}/de/": {"zeit": "2026-12-01T05:00:00"},                       # Kernseite, älter als 6 Tage
              f"{D}/de/methodik/": {"zeit": "2026-12-13T05:00:00"},              # Kernseite, frisch
              f"{D}/de/spiel/bundesliga/a-1/": {"zeit": "2026-12-07T05:00:00"}}
    assert L.kandidaten(crawl, letzte, konfig, jetzt) == [                     # seit 0.41 ohne die frische Methodik
        f"{D}/de/spiel/bundesliga/b-2/", f"{D}/de/", f"{D}/de/spiel/bundesliga/a-1/"]


def test_q8_zugaenge_pruefen(konfig):
    zeilen = []
    rc = L.pruefen(konfig, env={}, holen=A.holer(), sitzung_bauen=lambda: (_Sitzung(), "ga4-leser@x"),
                   messen=lambda: {"leistung": 90, "seo": 100}, ausgabe=zeilen.append)
    assert rc == 1                                                               # Property nicht sichtbar
    assert zeilen[0].startswith("Website: in Ordnung")
    assert zeilen[1].startswith("FEHLER Search Console: Das Dienstkonto ga4-leser@x sieht die Property")

    class Mit(_Sitzung):
        def get(self, url, timeout=None):
            return _Antwort(200, {"siteEntry": [{"siteUrl": "https://soccer-intelligence.com/",
                                                 "permissionLevel": "siteRestrictedUser"}]})
    zeilen.clear()
    rc = L.pruefen(konfig, env={"SI_PAGESPEED_KEY": "k"}, holen=A.holer(), sitzung_bauen=lambda: (Mit(), "k@x"),
                   messen=lambda: {"leistung": 90, "seo": 100}, ausgabe=zeilen.append)
    assert rc == 0 and len(zeilen) == 5 and not any(z.startswith("FEHLER") for z in zeilen)   # 5.: OpenAI (0.41)
    assert "Eingereicht und indexiert" in zeilen[2]


# --- Zeitplan und Sperre -----------------------------------------------------------------------------------------------

def test_z1_regeln_und_termine():
    assert SE.regel("So,Mo 05:00") == (frozenset({6, 0}), datetime(2026, 1, 1, 5, 0).time())
    with pytest.raises(ValueError, match="Zeitplan nicht verständlich"):
        SE.regel("sonntags 5 Uhr")
    mo = datetime(2026, 12, 14, 4, 0)                                            # Montag 04:00
    assert SE.letzter_termin("So,Mo 05:00", mo) == datetime(2026, 12, 13, 5, 0)
    assert SE.naechster_termin("So,Mo 05:00", mo) == datetime(2026, 12, 14, 5, 0)
    assert SE.letzter_termin("täglich 07:30", mo) == datetime(2026, 12, 13, 7, 30)
    assert SE.haeufigkeit("So,Mo 05:00") == "Zweimal wöchentlich (So, Mo) 05:00"
    assert SE.haeufigkeit("täglich 07:30") == "Täglich 07:30"


def test_z2_faellig(konfig):
    jetzt = datetime(2026, 12, 15, 9, 0)                                         # Dienstag
    assert Z.faellig(konfig, {}, {}, jetzt) == ("crawler", datetime(2026, 12, 13, 1, 0))   # Nachholen nach dem Einspielen
    erledigt = {a: {"ok": True, "beginn": jetzt.isoformat()} for a in SE.AUFTRAEGE}
    assert Z.faellig(konfig, {}, erledigt, jetzt) is None
    zustand = {**erledigt, "crawler": {"ok": False, "beginn": "2026-12-15T08:00:00"}}
    plan = {"crawler": {"termin": "2026-12-13T01:00:00", "versuche": 1, "letzter": "2026-12-15T08:30:00"}}
    assert Z.faellig(konfig, plan, zustand, jetzt) is None                       # weniger als 60 min seit dem Versuch
    assert Z.faellig(konfig, plan, zustand, jetzt.replace(hour=10))[0] == "crawler"
    plan["crawler"]["versuche"] = 3
    assert Z.faellig(konfig, plan, zustand, jetzt.replace(hour=10)) is None      # höchstens drei Versuche je Termin
    zustand["crawler"] = {"ok": True, "beginn": "2026-12-14T12:00:00"}           # von Hand nach dem Termin: erledigt
    assert Z.faellig(konfig, {}, zustand, jetzt) is None
    zustand["search_console"] = {"ok": True, "beginn": "2026-12-14T07:30:00"}    # gestern: heute 07:30 fällig
    assert Z.faellig(konfig, {}, zustand, jetzt) == ("search_console", datetime(2026, 12, 15, 7, 30))


def test_z3_starten(tmp_path, konfig):
    gestartet = []

    class Prozess:
        def __init__(self, befehl, cwd=None, env=None):
            gestartet.append((befehl, env["SI_IMPORT_DIR"]))

        def poll(self):
            return None
    jetzt = datetime(2026, 12, 15, 9, 0)
    Z._PROZESSE.clear()
    try:
        assert Z.starten(tmp_path, jetzt, konfig, popen=Prozess, env={"SI_SEO_AGENT": "0"}) is None   # Notaus
        assert Z.starten(tmp_path, jetzt, konfig, popen=Prozess, env={}) == "crawler"
        assert gestartet[0][0][1:] == ["-m", "seo_agent.lauf", "crawler", "--geplant"]
        assert gestartet[0][1] == str(tmp_path)
        plan = json.loads((SE.ordner(tmp_path) / SE.ZEITPLAN).read_text(encoding="utf-8"))
        assert plan["crawler"] == {"termin": "2026-12-13T01:00:00", "versuche": 1, "letzter": "2026-12-15T09:00:00"}
        assert Z.starten(tmp_path, jetzt, konfig, popen=Prozess, env={}) is None   # einer läuft noch
    finally:
        Z._PROZESSE.clear()
    L.sperren(SE.ordner(tmp_path), "pagespeed", jetzt)                          # z. B. ein Lauf von Hand
    try:
        assert Z.starten(tmp_path, jetzt, konfig, popen=Prozess, env={}) is None
    finally:
        L.entsperren(SE.ordner(tmp_path))


def test_z4_sperre(tmp_path, monkeypatch):
    ordner, jetzt = SE.ordner(tmp_path), datetime(2026, 12, 15, 9, 0)
    assert L.sperren(ordner, "crawler", jetzt) is None
    assert L.sperren(ordner, "pagespeed", jetzt)["auftrag"] == "crawler"         # schon gesperrt
    ok, meldung = L.ausfuehren("pagespeed", tmp_path, jetzt, protokoll=_still)
    assert not ok and meldung.startswith("Es läuft bereits ein Auftrag: Website-Crawler")
    assert L.sperren(ordner, "pagespeed", jetzt + timedelta(hours=5)) is None   # älter als 4 Stunden: verwaist
    L.entsperren(ordner)
    (ordner / SE.SPERRE).write_text(json.dumps({"auftrag": "crawler", "pid": 0, "seit": jetzt.isoformat()}))
    assert L.sperren(ordner, "pagespeed", jetzt) is None                        # Prozess 0: nie gültig (Fehler 0.40)
    L.entsperren(ordner)
    (ordner / SE.SPERRE).write_text(json.dumps({"auftrag": "crawler", "seit": jetzt.isoformat()}))
    assert L.sperren(ordner, "pagespeed", jetzt) is None                        # ohne Prozessnummer: verwaist
    L.entsperren(ordner)
    monkeypatch.setattr(L, "prozess_lebt", lambda pid: False)
    (ordner / SE.SPERRE).write_text(json.dumps({"auftrag": "crawler", "pid": 4242, "seit": jetzt.isoformat()}))
    assert L.sperren(ordner, "pagespeed", jetzt) is None                        # Prozess lebt nicht mehr
    L.entsperren(ordner)
    assert not (ordner / SE.SPERRE).exists()


def test_z5_dienst_startet_agent(monkeypatch, tmp_path):
    import importer.dienst as dienst_modul
    quelle = Path(dienst_modul.__file__).read_text(encoding="utf-8")
    assert "seo_zeitplan.starten(base, local)" in quelle
    assert Z.eingeschaltet({}) and Z.eingeschaltet({"SI_SEO_AGENT": "1"}) and not Z.eingeschaltet({"SI_SEO_AGENT": "0"})


def test_z6_bericht_woche_und_vorwoche(gecrawlt, konfig):
    ordner, _ = gecrawlt
    mo = datetime(2026, 12, 14, 5, 45)
    ok, meldung = L.ausfuehren("bericht", ordner, mo, True, protokoll=_still, uhr=lambda: mo)
    assert ok and meldung == "Woche 2026-W51: Score 63"
    naechster = datetime(2026, 12, 21, 5, 45)
    ok, _ = L.ausfuehren("bericht", ordner, naechster, True, protokoll=_still, uhr=lambda: naechster)
    sc = stand.laden(ordner)["score"]
    assert (sc["vorwoche"], sc["veraenderung"]) == (63, 0)
    assert [w["woche"] for w in sc["verlauf"]] == ["2026-W51", "2026-W52"]


# --- Statusmail und Dashboard ------------------------------------------------------------------------------------------

def test_m1_statusmail(gecrawlt, tmp_path):
    ordner, b = gecrawlt
    assert stand.statusmail_zeilen(ordner) == [
        "- Qualitätsscore 63 (Mit Handlungsbedarf)", "- Prüfungen: 4 Fehler · 6 Warnungen · 7 Bestanden · 3 nicht geprüft",
        "- Alle Läufe in Ordnung (Crawler zuletzt 13.12. 01:00)."]
    b["laeufe"][1].update(ok=False, letzter="2026-12-13T02:01:00", ergebnis="PageSpeed: Schlüssel fehlt")
    b["score"].update(vorwoche=67, veraenderung=-4)
    P.schreiben(SE.ordner(ordner) / SE.BERICHT, b)
    zeilen = stand.statusmail_zeilen(ordner)
    assert zeilen[0] == "- Qualitätsscore 63 (Mit Handlungsbedarf), −4 gegenüber Vorwoche"
    assert zeilen[2] == "- Fehlgeschlagen: PageSpeed Insights (13.12. 02:01): PageSpeed: Schlüssel fehlt"
    text, ok = stand.kurz(ordner)
    assert not ok and "fehlgeschlagen: PageSpeed Insights" in text
    leer = tmp_path / "leer"
    assert stand.kurz(leer) == ("SEO-Agent: noch keine Ergebnisse", True)
    from betrieb import status
    _, mail = status.text(ordner, ordner, ordner / "backup", datetime(2026, 12, 14, 6, 0))
    assert "SEO-AGENT\n- Qualitätsscore 63" in mail


def test_m2_dashboard_reiter(gecrawlt):
    from views import datenimport
    from views import seo_agent as V
    ordner, b = gecrawlt
    assert 'class="di-wn">63 · Mit Handlungsbedarf' in V.score_box(b) and "noch 22" in V.score_box(b)
    t = V.pruefungen_tabelle(b)
    assert t.count("<tr>") == 23 and "Google-Suchleistung (nicht im Score)" in t
    assert '<span class="di-tag t-r">Fehler</span>' in t and f'href="{D}/de/kaputt/"' in t
    assert V.laeufe_tabelle(b).count("noch kein Lauf") == 4
    assert "Fehler 404: 1" in V.technik_html(b) and "Mehrere H1" in V.onpage_html(b)
    assert "SI_PAGESPEED_KEY" in V.performance_html(b) and "Search Console" in V.suche_html(b)
    assert "Durch" not in V.indexierung_html(b) and "noindex (beabsichtigt)" in V.indexierung_html(b)
    b["crawl_abgebrochen"] = "Höchstzahl 6000 Seiten erreicht"
    assert "abgebrochen" in V.stand_zeile(b)
    assert "SEO-Agent: Qualitätsscore 63" in datenimport.seo_zeile(ordner)
    app = (ROOT / "app/app.py").read_text(encoding="utf-8")
    nav = app[app.index("st.navigation(["):]
    assert nav.index('PAGES["datenimport"]') < nav.index('PAGES["seo_agent"]')
    assert 'url_path="seo-agent"' in app
