"""Version 0.41: SEO-Agent, Etappe 2 „Empfehlungen“ (docs/10_SEO_Agent.md, Abschnitt 9 und 11). Kein Netz: OpenAI und
Google sind Attrappen."""

from __future__ import annotations

import json
import re
import sqlite3
import threading
import time
from datetime import datetime
from pathlib import Path

import pytest
import seo_attrappe as A

from seo_agent import einstellungen as SE
from seo_agent import empfehlungen as EM
from seo_agent import google as G
from seo_agent import ki as K
from seo_agent import lauf as L
from seo_agent import pruefungen as P
from seo_agent import speicher as S
from seo_agent import stand

ROOT = Path(__file__).resolve().parents[1]
D = A.D
SO = datetime(2026, 12, 13, 1, 0)                      # Sonntag, Crawler
MO = datetime(2026, 12, 14, 5, 45)                     # Montag, Gesamtbericht


def _still(*_a, **_k):
    return None


@pytest.fixture(autouse=True)
def ohne_openai(monkeypatch):
    monkeypatch.delenv("SI_OPENAI_KEY", raising=False)
    monkeypatch.delenv("SI_OPENAI_MODELL", raising=False)


@pytest.fixture
def konfig():
    return SE.laden()


def _crawl_lauf(ordner, jetzt=SO, seite=None, **mittel):
    ok, meldung = L.ausfuehren("crawler", ordner, jetzt, True, protokoll=_still, uhr=lambda: jetzt,
                               holen=A.holer(seite), zertifikat=A.zertifikat, **mittel)
    assert ok, meldung
    return EM.laden(ordner)


def _db(ordner):
    return S.verbinden(SE.ordner(ordner) / SE.DATENBANK)


# --- B5: veraltete Angaben von Google --------------------------------------------------------------------------------

def _seiten(*urls):
    return {u: {"status": 200, "indexierbar": True, "art": "spiel"} for u in urls}


def test_b5_google_stand_veraltet(konfig):
    """Google meldet noindex, war aber vor dem eigenen Crawler-Lauf zuletzt auf der Seite, und der Crawler findet sie
    indexierbar → Warnung „wartet auf erneuten Besuch“ statt Fehler (Befund 13 des ersten Laufs: 647 Spielseiten)."""
    a, b, c = (f"{D}/de/spiel/bundesliga/{x}/" for x in ("a-1", "b-2", "c-3"))
    kern = f"{D}/de/"
    crawl = {"zeit": "2026-12-13T01:00:00", "seiten": {**_seiten(a, b, c), kern: {"status": 200, "indexierbar": True,
                                                                                   "art": "start"}}}
    alt = {"verdict": "FAIL", "indexierung": "BLOCKED_BY_META_TAG", "abdeckung": "Excluded by ‘noindex’ tag",
           "letzter_crawl": "2026-11-20T08:00:00Z", "zeit": "2026-12-13T05:00:00"}
    ok = {"verdict": "PASS", "zeit": "2026-12-13T05:00:00"}
    insp = {kern: ok, a: ok, b: alt, c: ok}
    r = P.p_indexierungsstatus(crawl, insp, konfig)
    assert r["status"] == "warnung" and "1 warten auf erneuten Besuch von Google" in r["befund"]
    # Google war nach dem Crawler da (13.12. 00:30 UTC = 01:30 Schweizer Zeit) und sieht noindex: echter Blocker
    insp[b] = {**alt, "letzter_crawl": "2026-12-13T00:30:00Z"}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "fehler"
    # 23:30 UTC am Vortag = 00:30 Schweizer Zeit, vor dem Crawler: veraltet (Zeitzone richtig umgerechnet)
    insp[b] = {**alt, "letzter_crawl": "2026-12-12T23:30:00Z"}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "warnung"
    assert not P.google_veraltet({**alt, "letzter_crawl": None}, crawl["zeit"])          # ohne Besuchsdatum: Blocker
    assert not P.google_veraltet({**alt, "abruf": "SOFT_404"}, crawl["zeit"])            # Abruf gescheitert: Blocker
    # Liste und Kennzahlen: eigener Status „wartet“
    idx = {x["url"]: x for x in P.indexierung_liste(crawl, {**insp, b: alt}, konfig)}
    assert idx[b]["status"] == "wartet" and "Stand von Google vom 20.11.2026" in idx[b]["grund"]
    # Kernseite mit veraltetem Stand bleibt ein Fehler (Kernseite nicht indexiert)
    insp = {kern: alt, a: ok, b: ok, c: ok}
    assert P.p_indexierungsstatus(crawl, insp, konfig)["status"] == "fehler"
    assert P.index_einteilung(crawl, insp, konfig)["kern"] == [kern]


# --- A1: Empfehlungen aus Regeln -------------------------------------------------------------------------------------

def test_a1_empfehlungen_aus_regeln(tmp_path):
    e = _crawl_lauf(tmp_path)
    ids = {x["id"]: x for x in e["liste"]}
    assert len(ids) == 18
    assert ids["link_intern|sonstige"]["dringlichkeit"] == "hoch"                       # /de/kaputt/ (404)
    assert "http_fehler|sonstige" not in ids                                            # verlinkt: nur eine Empfehlung
    assert ids["onp_d_fehlt|archiv"]["dringlichkeit"] == "hoch"
    assert ids["onp_t_laenge|spiel"]["anzahl"] == 3 and ids["onp_d_doppelt|spiel"]["anzahl"] == 3   # je Seitentyp gebündelt
    assert ids["weiterleitungskette|sonstige"]["dringlichkeit"] == "mittel"
    assert ids["link_extern|extern"]["dringlichkeit"] == "niedrig"
    assert {x["status"] for x in e["liste"]} == {"offen"} and len(e["verlauf"]) == 18
    # Reihenfolge: Dringlichkeit, dann Anzahl
    assert [x["dringlichkeit"] for x in e["liste"]] == sorted((x["dringlichkeit"] for x in e["liste"]),
                                                             key=EM.DRINGLICHKEIT.index)
    t = ids["onp_t_laenge|spiel"]["texte"]
    assert t["de"]["befund"] == "Titles sind zu lang oder zu kurz (Ziel 30–60 Zeichen, gefunden 61–61)."
    assert t["en"]["befund"].startswith("Titles are too long or too short (target 30–60 characters")
    assert ids["onp_t_laenge|spiel"]["formuliert"] == "regel"
    b = stand.laden(tmp_path)
    assert b["befunde"]["quellen"]["crawl"] == "2026-12-13T01:00:00"


def test_a1_regeltexte_vollstaendig():
    """Jede Regel hat Befund und Massnahme auf Deutsch und Englisch, alle Platzhalter werden gefüllt."""
    beispiel = {"min": 30, "max": 60, "kuerzest": 20, "laengst": 85, "ziel": 90}
    for regel, r in EM.REGELN.items():
        assert r["bereich"] in P.SCORE_BEREICHE and r["quelle"] in ("crawl", "inspektion", "pagespeed")
        assert r["dringlichkeit"] in (None, *EM.DRINGLICHKEIT)
        t = EM.regeltexte({"regel": regel, "detail": beispiel})
        for lang in ("de", "en"):
            for feld in ("befund", "massnahme"):
                assert len(t[lang][feld]) > 15 and "{" not in t[lang][feld] and "?" not in t[lang][feld], (regel, lang)
    assert EM.schweiz("Maßnahme außerhalb") == "Massnahme ausserhalb"
    assert set(EM.ART) >= set(SE.FESTE_SEITEN) | {"archiv", "spiel", "sonstige", "extern", "website"}


# --- A3: Status (Agent und Dashboard) --------------------------------------------------------------------------------

def _befund(eid="onp_t_laenge|spiel", stand_zeit="2026-12-13T01:00:00", quelle="crawl"):
    regel, art = eid.split("|")
    return {"id": eid, "regel": regel, "art": art, "bereich": "onpage", "quelle": quelle, "dringlichkeit": "mittel",
            "anzahl": 3, "beispiele": [f"{D}/de/spiel/x/"], "detail": {"min": 30, "max": 60, "kuerzest": 61,
                                                                       "laengst": 85}, "stand": stand_zeit}


def _status(db, eid="onp_t_laenge|spiel"):
    return S.empfehlungen_alle(db)[eid]


def test_a3_status_lebenszyklus(tmp_path):
    db = S.verbinden(tmp_path / "seo.sqlite")
    q = {"crawl": "2026-12-13T01:00:00"}
    with S.schreibsperre(db):
        assert EM.abgleichen(db, [_befund()], q, datetime(2026, 12, 13, 1, 13)) == {"neu": 1, "wieder": 0, "behoben": 0}
    assert _status(db)["status"] == "offen"
    # Carsten: in Arbeit; der Befund bleibt → Status bleibt
    with S.schreibsperre(db):
        assert EM.status_setzen(db, "onp_t_laenge|spiel", "in_arbeit", "  Vorlage   kürzen ", datetime(2026, 12, 15, 9))
        EM.abgleichen(db, [_befund()], q, datetime(2026, 12, 15, 7, 30))
    e = _status(db)
    assert (e["status"], e["notiz"], e["status_quelle"]) == ("in_arbeit", "Vorlage kürzen", "Dashboard")
    # Befund fehlt im neuen Crawl → Erledigt (behoben erkannt), vom Agenten
    with S.schreibsperre(db):
        z = EM.abgleichen(db, [], {"crawl": "2026-12-20T01:00:00"}, datetime(2026, 12, 20, 1, 13))
    e = _status(db)
    assert z["behoben"] == 1 and (e["status"], e["status_quelle"], e["behoben"]) == ("erledigt", "Agent",
                                                                                     "2026-12-20T01:13:00")
    # kommt in neueren Daten zurück → wieder offen
    with S.schreibsperre(db):
        z = EM.abgleichen(db, [_befund(stand_zeit="2026-12-27T01:00:00")], {"crawl": "2026-12-27T01:00:00"},
                          datetime(2026, 12, 27, 1, 13))
    assert z["wieder"] == 1 and _status(db)["status"] == "offen" and _status(db)["behoben"] is None
    # „Erledigt“ von Hand: bleibt, solange nur die alten Daten den Befund zeigen …
    with S.schreibsperre(db):
        EM.status_setzen(db, "onp_t_laenge|spiel", "erledigt", "", datetime(2026, 12, 28, 10))
        EM.abgleichen(db, [_befund(stand_zeit="2026-12-27T01:00:00")], q, datetime(2026, 12, 29, 7, 30))
    assert _status(db)["status"] == "erledigt"
    # … und öffnet sich wieder, wenn der nächste Crawl ihn noch findet
    with S.schreibsperre(db):
        EM.abgleichen(db, [_befund(stand_zeit="2027-01-03T01:00:00")], q, datetime(2027, 1, 3, 1, 13))
    assert _status(db)["status"] == "offen"
    # Bewusst belassen bleibt; ein abgebrochener Crawl (Quelle fehlt) erklärt nichts für behoben
    with S.schreibsperre(db):
        EM.status_setzen(db, "onp_t_laenge|spiel", "belassen", "Textentscheid", datetime(2027, 1, 4))
        EM.abgleichen(db, [], {"crawl": None}, datetime(2027, 1, 10, 1, 13))
    assert _status(db)["status"] == "belassen"
    verlauf = [(v["alt"], v["neu"], v["quelle"]) for v in reversed(S.verlauf(db))]
    assert verlauf == [(None, "offen", "Agent"), ("offen", "in_arbeit", "Dashboard"), ("in_arbeit", "erledigt", "Agent"),
                       ("erledigt", "offen", "Agent"), ("offen", "erledigt", "Dashboard"),
                       ("erledigt", "offen", "Agent"), ("offen", "belassen", "Dashboard")]
    with S.schreibsperre(db):
        assert "unbekannter Status" in EM.status_setzen(db, "onp_t_laenge|spiel", "weg", "", datetime(2027, 1, 5))
        assert "unbekannte Empfehlung" in EM.status_setzen(db, "x|y", "offen", "", datetime(2027, 1, 5))
    db.close()


def test_a3_anfrage_ueber_import_dienst(tmp_path, monkeypatch):
    """Der Reiter schreibt nur eine Anfrage; der Import-Dienst trägt sie ein und schreibt empfehlungen.json neu.
    Ist die Datenbank belegt, bleibt die Anfrage liegen (nächster Versuch eine Minute später)."""
    from importer import dienst
    from views import datenimport
    _crawl_lauf(tmp_path)
    datenimport.write_request(tmp_path, None, "seo_status", empfehlung="onp_alt|methodik", status="belassen",
                              notiz="Schmuckbild")
    from views import seo_agent as V
    assert len(V.wartende(tmp_path)) == 1
    jetzt = datetime(2026, 12, 15, 10, 0).astimezone()
    sperre = sqlite3.connect(str(SE.ordner(tmp_path) / SE.DATENBANK), timeout=1)
    sperre.execute("BEGIN IMMEDIATE")                                   # z. B. ein Lauf schreibt gerade
    monkeypatch.setattr(S, "verbinden", lambda pfad, timeout=60: sqlite3.connect(str(pfad), timeout=0.1))
    dienst.process_requests(tmp_path, tmp_path / "data", tmp_path / "backup", jetzt)
    assert len(V.wartende(tmp_path)) == 1                               # liegen geblieben
    sperre.rollback()
    sperre.close()
    monkeypatch.undo()
    dienst.process_requests(tmp_path, tmp_path / "data", tmp_path / "backup", jetzt)
    assert V.wartende(tmp_path) == []
    x = {e["id"]: e for e in EM.laden(tmp_path)["liste"]}["onp_alt|methodik"]
    assert (x["status"], x["notiz"], x["status_quelle"]) == ("belassen", "Schmuckbild", "Dashboard")
    # der nächste Lauf behält den Status von Hand
    _crawl_lauf(tmp_path, datetime(2026, 12, 20, 1, 0))
    x = {e["id"]: e for e in EM.laden(tmp_path)["liste"]}["onp_alt|methodik"]
    assert x["status"] == "belassen"


def test_a3_behoben_nach_korrektur(tmp_path):
    """Website korrigiert (kein defekter Link mehr) → der nächste Crawl setzt „Erledigt (behoben erkannt am …)“."""
    _crawl_lauf(tmp_path)
    seite = A.website()
    status, kopf, html = seite["/de/"]
    seite["/de/"] = (status, kopf, html.replace('<a href="/de/kaputt/">x</a>', ""))
    e = _crawl_lauf(tmp_path, datetime(2026, 12, 20, 1, 0), seite)
    x = {e["id"]: e for e in e["liste"]}["link_intern|sonstige"]
    assert (x["status"], x["behoben"]) == ("erledigt", "2026-12-20T01:00:00")
    from views import seo_agent as V
    assert "Erledigt (behoben erkannt am 20.12.2026)" in V.abgeschlossen_html(e)
    assert "Interne Links" not in V.empfehlungen_html(e)


# --- A2: OpenAI formuliert nur ---------------------------------------------------------------------------------------

class _Antwort:
    def __init__(self, status_code=200, daten=None, text=""):
        self.status_code, self._daten, self.text = status_code, daten, text or json.dumps(daten or {})

    def json(self):
        return self._daten


def _ki_antwort(nr=1):
    inhalt = {"de": {"befund": f"Die Titel der Spielseiten sind zu lang ({nr}).",
                     "massnahme": "Kürze die Vorlage und stelle Paarung und Liga nach vorn."},
              "en": {"befund": f"Match page titles are too long ({nr}).",
                     "massnahme": "Shorten the template and put fixture and league first."}}
    return _Antwort(200, {"choices": [{"message": {"content": json.dumps(inhalt, ensure_ascii=False)}}]})


class _OpenAI:
    def __init__(self, antworten=None):
        self.anfragen, self.antworten = [], antworten

    def __call__(self, url, kopf, daten, zeitlimit):
        self.anfragen.append((url, kopf, daten))
        if self.antworten is not None:
            a = self.antworten.pop(0) if self.antworten else _ki_antwort(len(self.anfragen))
            if isinstance(a, Exception):
                raise a
            return a
        return _ki_antwort(len(self.anfragen))


def test_a2_openai_formuliert(tmp_path, konfig):
    ki = _OpenAI()
    env = {"SI_OPENAI_KEY": "sk-test-geheim-1234567890abcdef"}
    e = _crawl_lauf(tmp_path, env=env, ki_senden=ki)
    assert len(ki.anfragen) == 18 and all(x["formuliert"] == "openai" for x in e["liste"])
    url, kopf, daten = ki.anfragen[0]
    assert url == "https://api.openai.com/v1/chat/completions"
    assert kopf["Authorization"] == "Bearer sk-test-geheim-1234567890abcdef"
    assert "sk-test" not in json.dumps(daten) and "temperature" not in daten
    assert daten["model"] == "gpt-5.4-mini" and daten["response_format"] == {"type": "json_object"}
    fakten = json.loads(daten["messages"][1]["content"])
    assert set(fakten) == {"bereich", "seitentyp", "dringlichkeit", "einzelheiten", "beispiele", "regeltext"}
    x = {i["id"]: i for i in e["liste"]}["onp_t_laenge|spiel"]
    assert x["dringlichkeit"] == "mittel" and x["anzahl"] == 3 and x["modell"] == "gpt-5.4-mini"   # aus den Regeln
    assert x["texte"]["de"]["befund"].startswith("Die Titel der Spielseiten")
    assert e["ki"]["eingerichtet"] and e["ki"]["ok"] and e["ki"]["formuliert"] == 18
    from views import seo_agent as V
    assert "Formuliert mit OpenAI (gpt-5.4-mini)" in V.ki_hinweis(e)
    # gleiche Fakten (auch bei anderer Anzahl): keine neue Anfrage
    _crawl_lauf(tmp_path, datetime(2026, 12, 20, 1, 0), env=env, ki_senden=ki)
    assert len(ki.anfragen) == 18
    # Schlüssel erscheint nirgends in den Dateien
    for name in (SE.BERICHT, EM.DATEI, SE.ZUSTAND):
        assert "sk-test" not in (SE.ordner(tmp_path) / name).read_text(encoding="utf-8")
    # anderes Modell aus .env
    assert K.modell(konfig, {"SI_OPENAI_MODELL": "gpt-5.4-nano"}) == "gpt-5.4-nano" and K.modell(konfig, {}) == "gpt-5.4-mini"


def test_a2_openai_faellt_aus(tmp_path, konfig):
    env = {"SI_OPENAI_KEY": "sk-x"}
    ki = _OpenAI([_Antwort(401, text='{"error": {"code": "invalid_api_key"}}')])
    e = _crawl_lauf(tmp_path, env=env, ki_senden=ki)
    assert len(ki.anfragen) == 1                                       # ungültiger Schlüssel: kein weiterer Versuch
    assert all(x["formuliert"] == "regel" for x in e["liste"])         # Regeltexte gelten
    assert not e["ki"]["ok"] and "Schlüssel ist ungültig" in e["ki"]["meldung"]
    from views import seo_agent as V
    assert "Texte aus den Regeln" in V.ki_hinweis(e) and "Schlüssel ist ungültig" in V.ki_hinweis(e)
    # unbrauchbare Antwort (fehlendes Feld, zu lang) → Regeltext für diese Empfehlung
    db = _db(tmp_path)
    try:
        roh = _Antwort(200, {"choices": [{"message": {"content": json.dumps({"de": {"befund": "x" * 900}})}}]})
        n = K.formulieren_offene(db, {**konfig, "ki": {**konfig["ki"], "hoechstens_je_lauf": 2}}, MO, env,
                                 _OpenAI([roh, _ki_antwort()]))
        assert n["formuliert"] == 1 and "1 Antwort(en) unbrauchbar" in n["meldung"] and "16 folgen" in n["meldung"]
    finally:
        db.close()
    assert K.pruefen_antwort({"de": {"befund": "kurz", "massnahme": "x" * 20}}) is None
    assert K._meldung(429, '{"error":{"code":"insufficient_quota"}}', "m").args[0].startswith("OpenAI: Guthaben")
    assert isinstance(K._meldung(404, "model_not_found", "gpt-x"), K.Abbruch)


def test_a2_zugangspruefung_openai(konfig):
    def pruefen(env, ki_senden=None):
        zeilen = []
        rc = L.pruefen(konfig, env=env, holen=A.holer(), sitzung_bauen=lambda: (_Sitzung(), "k@x"),
                       messen=lambda: {"leistung": 90, "seo": 100}, ausgabe=zeilen.append, ki_senden=ki_senden)
        return rc, zeilen[-1]
    rc, zeile = pruefen({"SI_PAGESPEED_KEY": "k"})
    assert rc == 0 and zeile.startswith("OpenAI: nicht eingerichtet")              # nur Hinweis
    ki = _OpenAI([_Antwort(200, {"id": "gpt-5.4-mini"})])
    rc, zeile = pruefen({"SI_PAGESPEED_KEY": "k", "SI_OPENAI_KEY": "sk-x"}, ki)
    assert rc == 0 and zeile == "OpenAI: in Ordnung – Modell gpt-5.4-mini verfügbar."
    assert ki.anfragen[0][0] == "https://api.openai.com/v1/models/gpt-5.4-mini" and ki.anfragen[0][2] is None
    rc, zeile = pruefen({"SI_PAGESPEED_KEY": "k", "SI_OPENAI_KEY": "sk-x"}, _OpenAI([_Antwort(401)]))
    assert rc == 1 and zeile.startswith("FEHLER OpenAI: Der Schlüssel ist ungültig") and "sk-x" not in zeile


class _Sitzung:
    def get(self, url, timeout=None):
        return _Antwort(200, {"siteEntry": [{"siteUrl": "https://soccer-intelligence.com/",
                                             "permissionLevel": "siteOwner"}]})

    def post(self, url, json=None, timeout=None):  # noqa: A002 - wie requests
        return _Antwort(200, {"inspectionResult": {"indexStatusResult": {"verdict": "PASS",
                                                                         "coverageState": "Submitted and indexed"}}})


# --- B6: schnellere URL-Prüfung --------------------------------------------------------------------------------------

def test_b6_parallele_url_pruefung(tmp_path, konfig):
    _crawl_lauf(tmp_path)
    gleichzeitig, hoechst, sperre = [0], [0], threading.Lock()
    faeden = set()

    def inspizieren(url):
        with sperre:
            gleichzeitig[0] += 1
            hoechst[0] = max(hoechst[0], gleichzeitig[0])
            faeden.add(threading.get_ident())
        time.sleep(0.05)
        with sperre:
            gleichzeitig[0] -= 1
        return {"verdict": "PASS", "abdeckung": "Submitted and indexed"}
    k = {**konfig, "inspektion": {**konfig["inspektion"], "parallel": 3}}
    ok, meldung = L.ausfuehren("inspektion", tmp_path, SO.replace(hour=5), True, protokoll=_still, konfig=k,
                               inspizieren=inspizieren, schlafen=_still)
    assert ok and meldung == "8 Adressen geprüft" and hoechst[0] == 3 and len(faeden) >= 2
    assert stand.laden(tmp_path)["kennzahlen"]["indexiert"] == 8
    # Montag: alles am Sonntag geprüft → nichts zu tun (vorher ein zweiter Durchgang)
    ok, meldung = L.ausfuehren("inspektion", tmp_path, SO.replace(day=14, hour=5), True, protokoll=_still, konfig=k,
                               inspizieren=inspizieren, schlafen=_still)
    assert ok and meldung == "Alle Adressen sind aktuell geprüft"
    # eine Woche später wieder alle
    ok, meldung = L.ausfuehren("inspektion", tmp_path, SO.replace(day=20, hour=5), True, protokoll=_still, konfig=k,
                               inspizieren=inspizieren, schlafen=_still)
    assert meldung == "8 Adressen geprüft"


def test_b6_kontingent_und_zugang(tmp_path, konfig):
    _crawl_lauf(tmp_path)
    k = {**konfig, "inspektion": {**konfig["inspektion"], "parallel": 2}}
    n = [0]

    def kontingent(url):
        n[0] += 1
        if n[0] >= 3:
            raise G.Kontingent("URL-Prüfung: Kontingent erschöpft")
        return {"verdict": "PASS"}
    ok, meldung = L.ausfuehren("inspektion", tmp_path, SO.replace(hour=5), True, protokoll=_still, konfig=k,
                               inspizieren=kontingent, schlafen=_still)
    assert ok and meldung.startswith("2 Adressen geprüft – Tageskontingent erschöpft") and n[0] <= 4

    def kaputt(url):
        raise G.Fehler("URL-Prüfung: Kein Zugriff auf die Property.")
    ok, meldung = L.ausfuehren("inspektion", tmp_path, SO.replace(day=21, hour=5), True, protokoll=_still, konfig=k,
                               inspizieren=kaputt, schlafen=_still)
    assert not ok and "Kein Zugriff" in meldung


def test_b6_takt():
    """Höchstens pro_sekunde Anfragen beginnen je Sekunde, über alle Fäden hinweg."""
    uhr, geschlafen = [100.0], []

    def schlafen(s):
        geschlafen.append(round(s, 3))
        uhr[0] += s
    t = L.Takt(5, schlafen, uhr=lambda: uhr[0])
    for _ in range(4):
        t.warten()
    assert geschlafen == [0.2, 0.2, 0.2]


# --- B7 und Reiter ---------------------------------------------------------------------------------------------------

def test_b7_reiter(tmp_path):
    from views import seo_agent as V
    e = _crawl_lauf(tmp_path)
    b = stand.laden(tmp_path)
    box = V.score_box(b)
    assert '<span style="white-space:nowrap">Performance 100</span>' in box
    html = V.empfehlungen_html(e)
    assert html.count('<span class="di-tag t-b">Offen</span>') == 18 and "2 hoch</b>" in html
    assert "Massnahme" not in html and "ß" not in html                               # Schweizer Schreibweise
    assert "Seiten ohne Indexierung (" in V.indexierung_html(b) and "beabsichtigt ausgeschlossen" in V.indexierung_html(b)
    assert V.auswahl_text(e["liste"][0]).startswith("Offen · hoch · ")
    roh = V.csv_onpage(b)
    assert roh.startswith(b"\xef\xbb\xbfURL;Seitentyp;") and roh.decode("utf-8-sig").count("\r\n") == len(b["onpage"]["urls"]) + 1
    assert V.csv_indexierung(b).decode("utf-8-sig").count("\r\n") == len(b["indexierung"]["urls"]) + 1
    assert "Interne Links führen auf fehlerhafte Seiten." in V.csv_empfehlungen(e).decode("utf-8-sig")
    assert V.csv_technik(b).decode("utf-8-sig").startswith("Schwere;Art;URL;Befund")
    # Verlauf: Wochenwerte und Statusänderungen
    ok, _ = L.ausfuehren("bericht", tmp_path, MO, True, protokoll=_still, uhr=lambda: MO)
    b = stand.laden(tmp_path)
    assert b["wochen"][0]["woche"] == "2026-W51" and b["wochen"][0]["teilwerte"]["onpage"] == 40
    v = V.verlauf_html(b, EM.laden(tmp_path))
    assert "Qualitätsscore je Woche" in v and "2026-W51" in v and "neu → Offen" in v
    quelle = (ROOT / "app/views/seo_agent.py").read_text(encoding="utf-8")
    assert 'write_request(IE.IMPORT_DIR, None, "seo_status"' in quelle               # nur Anfragen (A16)


def test_s_compose_und_geheimnisse():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    block = compose[compose.index("soccer-import:"):compose.index("soccer-vorschau:")]
    assert "- SI_OPENAI_KEY=${SI_OPENAI_KEY:-}" in block and "- SI_OPENAI_MODELL=${SI_OPENAI_MODELL:-}" in block
    dashboard = compose[compose.index("football-dashboard:"):compose.index("soccer-import:")]
    assert "SI_OPENAI_KEY" not in dashboard                                          # nur der Import-Container
    k = (ROOT / "app/seo_agent/ki.py").read_text(encoding="utf-8")
    assert '"Authorization": f"Bearer {schl}"' in k and "temperature" not in k.split('"""', 2)[2]
    assert not re.search(r"sk-[0-9A-Za-z_-]{20,}", (ROOT / "app/config/seo.toml").read_text(encoding="utf-8"))
