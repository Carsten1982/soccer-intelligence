"""Version 0.42: Showcase-Seite „SEO-Agent“ (Release_25, docs/10_SEO_Agent.md, Abschnitt 9.3 und 11) und Methodik-Text
(Release_26). Daten aus einem echten Lauf des Agenten gegen die Attrappe der Website (tests/seo_attrappe.py)."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import pytest
import seo_attrappe as A
from test_website_021 import dienst  # noqa: F401 - Fixture

from seo_agent import einstellungen as SE
from seo_agent import lauf as L
from website import seoagent as SA
from website import showcase as SC
from website import vorschau
from website.texte import t

ROOT = Path(__file__).resolve().parents[1]
SO = datetime(2026, 12, 13, 1, 0)
MO = datetime(2026, 12, 14, 5, 45)
DE = "/showcase/ki-automation/seo-agent"
EN = "/en/showcase/ai-automation/seo-agent"


def _still(*_a, **_k):
    return None


@pytest.fixture(autouse=True)
def ohne_openai(monkeypatch):
    monkeypatch.delenv("SI_OPENAI_KEY", raising=False)
    monkeypatch.delenv("SI_OPENAI_MODELL", raising=False)


@pytest.fixture
def agent(tmp_path):
    """Crawler am Sonntag, Gesamtbericht am Montag → /import/seo/bericht.json und empfehlungen.json."""
    assert L.ausfuehren("crawler", tmp_path, SO, True, protokoll=_still, uhr=lambda: SO, holen=A.holer(),
                        zertifikat=A.zertifikat)[0]
    assert L.ausfuehren("bericht", tmp_path, MO, True, protokoll=_still, uhr=lambda: MO)[0]
    return tmp_path


def _seite(d, pfad, query=""):
    vorschau.SEITEN.leeren()
    a = vorschau.beantworten("/vorschau" + pfad, query, d)
    assert a.status == 200
    return a


def _html(d, pfad, query=""):
    return _seite(d, pfad, query).inhalt.decode()


# --- S1 Adressen, Rahmen, Karte 03 ----------------------------------------------------------------------------------

def test_s1_adressen_und_rahmen(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    assert SC.erkennen(DE) == ("seo", "de") and SC.erkennen(EN + "/") == ("seo", "en")
    for pfad, lang in ((DE, "de"), (EN, "en")):
        a = _seite(dienst, pfad)
        html = a.inhalt.decode()
        assert a.kopf["X-Robots-Tag"] == "noindex, nofollow" and '<meta name="robots" content="noindex, nofollow">' in html
        assert f'<h1 class="sq-h1">{t("showcase.seo.h1", lang)}</h1>' in html and "showcase-seo.css" in html
        assert t("showcase.seo.lead2", lang) in html                              # ehrlicher Hinweis: nicht Rankings
        assert 'hreflang="de" href="https://soccer-intelligence.com/showcase/ki-automation/seo-agent"' in html
        # A2: ohne eigenes Skript (nur site.js für das Sprachmenü), ohne eingebettete Stile (Sicherheitsrichtlinie)
        assert re.findall(r"<script[^>]*>", html, re.IGNORECASE) == [f'<script src="{re.search(r"/vorschau/statisch/site.js[^\"]*", html).group(0)}" defer>']
        assert " style=" not in html and "<style" not in html
        # A1: keine Beispielwerte, kein Prototyp-Band, keine Bedienung
        for verboten in ("Beispielwerte", "Sample values", "Prototyp", "vormerken", "<form", "<button"):
            assert verboten not in html, verboten


def test_s1_karte_03_verlinkt(dienst):  # noqa: F811
    for pfad, lang in (("/showcase/ki-automation", "de"), ("/en/showcase/ai-automation", "en")):
        ki = _html(dienst, pfad)
        ziel = "/vorschau" + (DE if lang == "de" else EN)
        assert f'<a id="seo-agent" class="sg-card sx-108" href="{ziel}">' in ki
        assert "sc-ohne-link" not in ki                                       # seit 0.46 auch Karte 04 verlinkt
    assert SC.STATUS["s3"] == "live"


# --- S2 Parameter -------------------------------------------------------------------------------------------------

def test_s2_parameter_gepruefte_werte():
    p = SA.parameter({"bereich": ["indexierung"], "filter": ["wartet"], "seite": ["3"], "url": ["/de/methodik/"]})
    assert (p["bereich"], p["filter"], p["seite"], p["url"]) == ("indexierung", "wartet", "3", "/de/methodik/")
    # Unbekannte Werte fallen auf den Standard zurück (kein Fehler, kein neuer Eintrag im Seitenspeicher)
    p = SA.parameter({"bereich": ["<script>"], "filter": ["hoch"], "seite": ["0"], "url": ["https://evil.example/"],
                      "zeitraum": ["7"], "status": ["erledigt"]})
    assert p == SA.STANDARD
    assert SA.parameter({"bereich": ["technik"], "filter": ["wartet"]})["filter"] == "alle"   # Filter je Bereich
    assert SA.parameter({"url": ['/de/"onmouseover=x']})["url"] == ""
    assert SA.parameter({"seite": ["99999999"]})["seite"] == "1"
    # Links: Reihenfolge fest, Standardwerte entfallen, Bereichswechsel beginnt von vorn
    p = {**SA.parameter({"bereich": ["technik"], "filter": ["hoch"], "seite": ["2"]}), "_basis": "/x"}
    assert SA.abfrage(p) == "/x?bereich=technik&filter=hoch&seite=2"
    assert SA.abfrage(p, filter="mittel") == "/x?bereich=technik&filter=mittel"            # Filter → Seite 1
    assert SA.abfrage(p, bereich="onpage") == "/x?bereich=onpage"
    assert SA.abfrage(p, url="/de/") == "/x?bereich=technik&filter=hoch&seite=2&url=/de/"
    assert SA.abfrage(p, bereich="uebersicht") == "/x"


def test_s2_ungueltige_parameter_wie_standard(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    assert _html(dienst, DE, "bereich=xyz&filter=1&url=javascript:1") == _html(dienst, DE)


# --- S3 Bereiche, beide Sprachen ------------------------------------------------------------------------------------

@pytest.mark.parametrize("lang", ["de", "en"])
def test_s3_alle_bereiche(dienst, agent, lang):  # noqa: F811
    dienst.import_dir = agent
    pfad = DE if lang == "de" else EN
    for bereich in SA.BEREICHE:
        html = _html(dienst, pfad, f"bereich={bereich}")
        assert f'<h2 class="sq-h2">{t("showcase.seo.t_" + bereich, lang)}</h2>' in html, bereich
        assert html.count('aria-current="page"') == 2                          # Reiter im Kopf und Bereich links
        if lang == "en":
            assert "ß" not in html and "Prüfung" not in html and "Massnahme" not in html, bereich
        else:
            assert "Massnahme" not in html and "ausserhalb" not in html, bereich  # Website schreibt ß (T5)


def test_s3_uebersicht_werte(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    html = _html(dienst, DE)
    b = json.loads((SE.ordner(agent) / SE.BERICHT).read_text(encoding="utf-8"))
    assert b["score"]["gesamt"] == 63
    assert '<div class="sq-ring-zahl"><b>63</b>' in html and 'stroke-dasharray="213.75 339.29"' in html
    assert "Noch 22 Punkte bis zum Zielwert 85." in html and "qm-85" in html
    assert html.count('class="sq-pruefung"') == 22                              # alle 22 Prüfungen (seit 0.43)
    assert "Sichtbarkeit" in html and "nicht im Score" in html
    assert html.count('class="sq-rec"') == 5                                     # wichtigste fünf Empfehlungen
    assert "18 offen, davon 2 mit hoher Priorität." in html
    assert "5 Seite(n) mit Länge außerhalb 30–60 Zeichen" in html


def test_s3_notizen_nie_oeffentlich(dienst, agent):  # noqa: F811
    """Notizen aus dem Dashboard bleiben intern (A1); Fehlertexte der Läufe erscheinen nie."""
    datei = SE.ordner(agent) / "empfehlungen.json"
    e = json.loads(datei.read_text(encoding="utf-8"))
    e["liste"][0]["notiz"] = "GEHEIME-NOTIZ"
    datei.write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")
    b = json.loads((SE.ordner(agent) / SE.BERICHT).read_text(encoding="utf-8"))
    b["laeufe"][1].update(ok=False, ergebnis="Traceback /import/seo geheim")
    (SE.ordner(agent) / SE.BERICHT).write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    dienst.import_dir = agent
    for bereich in ("uebersicht", "empfehlungen"):
        html = _html(dienst, DE, f"bereich={bereich}&status=alle")
        assert "GEHEIME-NOTIZ" not in html and "Traceback" not in html and "/import/" not in html
    assert "Fehlgeschlagen" in _html(dienst, DE)


# --- S4 Filter und Blättern (A18) -----------------------------------------------------------------------------------

def test_s4_blaettern_50_zeilen(dienst, agent):  # noqa: F811
    datei = SE.ordner(agent) / SE.BERICHT
    b = json.loads(datei.read_text(encoding="utf-8"))
    for i in range(120):
        b["indexierung"]["urls"].append({"url": f"{b['domain']}/de/spiel/bundesliga/x-{i}/", "art": "spiel",
                                         "status": "indexiert", "grund": "Eingereicht und indexiert",
                                         "geprueft": "2026-12-14T05:00:00"})
    b["indexierung"]["anzahl"]["indexiert"] = 120
    datei.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    dienst.import_dir = agent
    eins = _html(dienst, DE, "bereich=indexierung")
    assert eins.count('<td class="sq-url">') == 50 and "Einträge 1–50 von 129" in eins
    assert 'href="/vorschau/showcase/ki-automation/seo-agent?bereich=indexierung&amp;seite=2"' in eins
    drei = _html(dienst, DE, "bereich=indexierung&seite=3")
    assert drei.count('<td class="sq-url">') == 29 and "Einträge 101–129 von 129" in drei and "Weiter" not in drei
    # zu grosse Seitenzahl: letzte Seite
    assert _html(dienst, DE, "bereich=indexierung&seite=9").count('<td class="sq-url">') == 29
    gefiltert = _html(dienst, DE, "bereich=indexierung&filter=beabsichtigt")
    assert gefiltert.count('<td class="sq-url">') == 1 and "/de/kontakt/" in gefiltert


def test_s4_filter_technik_und_empfehlungen(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    hoch = _html(dienst, DE, "bereich=technik&filter=hoch")
    assert hoch.count('<td class="sq-url">') == 2 and "Empfehlung:" in hoch
    assert "https://soccer-intelligence.com/de/" not in hoch                   # eigene Adressen nur als Pfad
    emp = _html(dienst, DE, "bereich=empfehlungen&prio=hoch")
    assert emp.count('<article class="sq-karte">') == 2
    assert t("showcase.seo.nur_lesen", "de") in emp


# --- S5 Detailspalte einer URL --------------------------------------------------------------------------------------

def test_s5_detail(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    html = _html(dienst, DE, "bereich=technik&url=/de/methodik/")
    assert '<aside class="sq-detail"' in html and '<h3 class="sq-detail-pfad">/de/methodik/</h3>' in html
    assert "Bilder ohne Alt-Text" in html and "Mehrere H1" in html
    # Schliessen: dieselbe Ansicht ohne url
    assert 'href="/vorschau/showcase/ki-automation/seo-agent?bereich=technik" aria-label="Details schließen"' in html
    fremd = _html(dienst, DE, "url=/de/gibt-es-nicht/")
    # seit 0.47 (Befund 1): unbekannte Adressen fallen auf die Ansicht ohne Detailspalte zurück (kein eigener Eintrag
    # im Seitenspeicher); bis 0.46 stand hier der Hinweis „gehört nicht zu den geprüften Seiten“
    assert '<aside class="sq-detail"' not in fremd and t("showcase.seo.detail_fehlt", "de") not in fremd
    en = _html(dienst, EN, "url=/de/methodik/")
    assert "Images without alt text" in en and "Close details" in en


# --- S6 Leerzustand -----------------------------------------------------------------------------------------------

def test_s6_ohne_bericht(dienst, tmp_path):  # noqa: F811
    dienst.import_dir = tmp_path
    for pfad, lang in ((DE, "de"), (EN, "en")):
        html = _html(dienst, pfad)
        assert t("showcase.seo.leer", lang) in html and "sq-leiste" not in html


# --- S7 Texte -------------------------------------------------------------------------------------------------------

def test_s7_texte_vollstaendig():
    de = json.loads((ROOT / "app/website/texte/de.json").read_text(encoding="utf-8"))["showcase"]["seo"]
    en = json.loads((ROOT / "app/website/texte/en.json").read_text(encoding="utf-8"))["showcase"]["seo"]
    assert set(de) == set(en)
    vorlage = (ROOT / "app/website/vorlagen/showcase/seo.html").read_text(encoding="utf-8") + \
        (ROOT / "app/website/vorlagen/showcase/seo_grafik.html").read_text(encoding="utf-8")
    code = (ROOT / "app/website/seoagent.py").read_text(encoding="utf-8")
    fest = set(re.findall(r"s\('([a-z0-9_]+)'", vorlage)) | set(re.findall(r'tx\("([a-z0-9_]+)"', code))
    assert fest <= set(de), fest - set(de)
    familien = {"nav_": SA.BEREICHE, "t_": SA.BEREICHE, "u_": SA.BEREICHE, "ix_": SA.INDEX_STATUS,
                "ixr_": SA.INDEX_STATUS, "prio_": SA.SCHWERE, "st_": SA.EMP_STATUS, "onp_": SA.ONP, "onpk_": SA.ONP,
                "psi_": SA.PSI_STUFEN, "teil_": SA.SCORE_BEREICHE + ("sichtbarkeit",),
                "pz1_": ("bestanden", "warnung", "fehler", "nicht_geprueft", "info"),
                "lauf_": ("crawler", "pagespeed", "inspektion", "search_console", "bericht"),
                "einstufung_": ("gut", "handlungsbedarf", "kritisch")}
    for vor, werte in familien.items():
        for w in werte:
            assert vor + w in de, vor + w
    # Deutsch mit ß (T5), Englisch britisch
    alle_de = " ".join(de.values())
    assert "Maßnahme" in alle_de and "regelmäßig" in alle_de and "Massnahme" not in alle_de
    assert "optimisation" in en["eyebrow"] and "Centre" in en["cc"]


def test_s7_englische_pruefungsnamen(agent):
    b = json.loads((SE.ordner(agent) / SE.BERICHT).read_text(encoding="utf-8"))
    for p in b["pruefungen"]:
        assert t(f"showcase.seo.pr_{p['id']}", "de") == p["name"]
        assert t(f"showcase.seo.pr_{p['id']}", "en") != p["name"] or p["id"] in ("robots", "cwv", "hreflang")


def test_s7_gruende_englisch():
    from seo_agent.google import ABDECKUNG
    for deutsch in set(ABDECKUNG.values()):
        assert SA.grund_text(deutsch, "en") != deutsch or deutsch == "Soft 404", deutsch
    assert SA.grund_text("Gecrawlt – zurzeit nicht indexiert – Stand von Google vom 01.12.2026, heute indexierbar",
                         "en") == "Crawled – currently not indexed – Google’s data from 1 Dec 2026, indexable today"


# --- M1 Methodik (Release_26) ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("pfad, ende, weg", [
    ("/de/methodik/", "Deshalb haben wir für jeden untersuchten Wert eigene Schwellen festgelegt.</p>", "hängen davon ab"),
    ("/en/methodology/", "That is why we have set separate thresholds for each statistic.</p>", "They depend on")])
def test_m1_methodik_satz_entfernt(dienst, pfad, ende, weg):  # noqa: F811
    html = _html(dienst, pfad)
    ebene1 = html[html.index('id="ebene1"'):html.index('id="ebene2"')]
    assert ende in ebene1 and weg not in html
