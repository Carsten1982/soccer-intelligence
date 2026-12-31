"""Version 0.45 – Sicherheit (S1–S4, Sicherheitsprüfung 29.12.2026) und UX-Review Release_27 (U1–U3).

S1  Erfundene Angaben in der Adresse (?x=1, ?x=2, …) rechnen eine Seite nicht neu; Anfragebremse der Website 10/50.
S2  Die Datensätze /daten/… gibt es nur in der Vorschau, auf der öffentlichen Website 404.
S3  einspielen.sh fragt nach, bevor es Dateien übernimmt, die den Server steuern (ohne git übersprungen, 0.45.1).
S4  Formulare (Cookie-Wahl, Kontakt) nur von der eigenen Website.
U1  „Nicht eingestuft“ (Fall C): Wert und Pfeil grau, Balken schraffiert; „Keine Auffälligkeit“ (Fall B) unverändert.
U2  „Nicht auffällig“ in der Legende des Spieltags in Chip-Form, ohne Quadrat.
U3  Teamnamen nur an weichen Trennstellen getrennt (website.toml, [trennstellen]); nie in Title, JSON-LD, Adresse.
"""

from __future__ import annotations

import http.client
import json
import re
import shutil
import threading
from datetime import date
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest
from test_anzeige import game, plan
from test_einspielen import Umgebung
from test_website import HIGH, FakeDaten, kpi, match, zp
from test_website_021 import dienst  # noqa: F401 - Fixture

from website import einstellungen as W
from website import namen as N
from website import seiten, spiel, spieltag
from website import vorschau as V

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "app" / "website" / "statisch" / "site.css").read_text(encoding="utf-8")
BL = W.liga_aus_slug("bundesliga")
WEICH = "\u00ad"


@pytest.fixture
def oeffentlich(monkeypatch):
    """Wie die öffentliche Website: ohne Präfix, ohne Vorschau."""
    monkeypatch.setattr(W, "VORSCHAU", False)
    monkeypatch.setattr(W, "PREFIX", "")
    V.SEITEN.leeren()
    yield
    V.SEITEN.leeren()


# --- S1 Zwischenspeicher nur nach den Angaben, die die Seite nutzt --------------------------------------------------

def test_s1_erfundene_angaben_rechnen_nicht_neu(dienst, oeffentlich, monkeypatch):
    gerechnet = []
    echt = V.start_html
    monkeypatch.setattr(V, "start_html", lambda *a, **k: gerechnet.append(1) or echt(*a, **k))
    seiten_html = {V.beantworten("/de/", f"x={i}", dienst).inhalt for i in range(20)}
    seiten_html.add(V.beantworten("/de/", "", dienst).inhalt)
    seiten_html.add(V.beantworten("/de/", "datum=2026-10-03", dienst).inhalt)   # Zeitreise gibt es hier nicht
    assert len(gerechnet) == 1 and len(seiten_html) == 1                        # bis 0.44: 22-mal gerechnet
    assert len(V.SEITEN._seiten) == 1


def test_s1_vorschau_unterscheidet_weiter_die_zeitreise(dienst, monkeypatch):
    monkeypatch.setattr(W, "VORSCHAU", True)
    monkeypatch.setattr(W, "PREFIX", "/vorschau")
    V.SEITEN.leeren()
    gerechnet = []
    echt = V.start_html
    monkeypatch.setattr(V, "start_html", lambda *a, **k: gerechnet.append(1) or echt(*a, **k))
    for q in ("datum=2026-11-21", "datum=2026-11-21&x=1", "datum=2026-11-22", "x=1", ""):
        assert V.beantworten("/vorschau/de/", q, dienst).status == 200
    assert len(gerechnet) == 3                     # 21.11. (zweimal derselbe Stand), 22.11., echter Stand
    V.SEITEN.leeren()


def test_s1_anfragebremse_der_website():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    block = compose.split("\n  soccer-website:\n", 1)[1].split("\n  soccer-placeholder:\n", 1)[0]
    assert "soccerweb-ratelimit.ratelimit.average=10" in block and "soccerweb-ratelimit.ratelimit.burst=50" in block
    # Dashboard und Vorschau unverändert (eine Seite des Dashboards lädt rund 30 Dateien auf einmal)
    assert "soccerintel-ratelimit.ratelimit.average=30" in compose and "soccerintel-ratelimit.ratelimit.burst=100" in compose


# --- S2 Datensätze nur in der Vorschau --------------------------------------------------------------------------------

@pytest.mark.parametrize("pfad", ["/daten/start.json", "/daten/spieltag/bundesliga.json", "/daten/spiel/1.json"])
def test_s2_daten_nur_in_der_vorschau(dienst, oeffentlich, pfad):
    a = V.beantworten(pfad, "", dienst)
    assert a.status == 404 and a.kopf["Content-Type"].startswith("text/html")
    assert b'"start"' not in a.inhalt and b"kennzahlen" not in a.inhalt


def test_s2_vorschau_liefert_die_daten_weiter(dienst, monkeypatch):
    monkeypatch.setattr(W, "VORSCHAU", True)
    monkeypatch.setattr(W, "PREFIX", "/vorschau")
    a = V.beantworten("/vorschau/daten/start.json", "", dienst)
    assert a.status == 200 and a.kopf["Content-Type"].startswith("application/json")
    json.loads(a.inhalt)


# --- S3 Rückfrage beim Einspielen ---------------------------------------------------------------------------------------

# Wie tests/test_einspielen.py: im Test-Container auf dem Server gibt es kein git (0.45.1, Tests brachen dort ab)
OHNE_GIT = pytest.mark.skipif(not (shutil.which("git") and shutil.which("bash")), reason="git oder bash fehlt")


@pytest.fixture
def u(tmp_path):
    return Umgebung(tmp_path)


@OHNE_GIT
@pytest.mark.parametrize("datei", ["docker-compose.yml", "Dockerfile", "tools/neu.sh", "requirements.txt",
                                   ".github/workflows/tests.yml"])
def test_s3_steuerdateien_nur_nach_bestaetigung(u, datei):
    vorher = u.kopf(u.server)
    u.neu_auf_github(datei, "geaendert\n")
    r = u.lauf("einspielen.sh", "github", antwort="n")
    assert r.returncode != 0 and u.kopf(u.server) == vorher                        # nichts übernommen
    assert "ACHTUNG" in r.stdout and datei in r.stdout and "Abgebrochen auf Wunsch" in r.stdout + r.stderr
    r = u.lauf("einspielen.sh", "github", antwort="j\nj")
    assert r.returncode == 0, r.stdout + r.stderr
    assert u.kopf(u.server) == u.kopf(u.github, "main")


@OHNE_GIT
def test_s3_ohne_steuerdateien_keine_rueckfrage(u):
    u.neu_auf_github("app/website/neu.py", "x = 1\n")
    r = u.lauf("einspielen.sh", "github")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ACHTUNG" not in r.stdout and "Übernehmen? (j/n)" not in r.stdout + r.stderr


# --- S4 Formulare nur von der eigenen Website ---------------------------------------------------------------------------

@pytest.mark.parametrize("kopf, fremd", [
    ({"Sec-Fetch-Site": "cross-site"}, True),
    ({"Sec-Fetch-Site": "cross-site", "Origin": "https://soccer-intelligence.com"}, True),
    ({"Sec-Fetch-Site": "same-origin"}, False),
    ({"Sec-Fetch-Site": "same-site"}, False),                     # www.soccer-intelligence.com
    ({"Sec-Fetch-Site": "none"}, False),                          # vom Nutzer selbst (Lesezeichen)
    ({"Origin": "https://angreifer.example"}, True),
    ({"Origin": "null"}, True),
    ({"Origin": "https://soccer-intelligence.com"}, False),
    ({"Origin": "https://www.soccer-intelligence.com/"}, False),
    ({}, False),                                                  # ältere Browser, Werkzeuge
])
def test_s4_herkunft(kopf, fremd):
    assert V.fremde_herkunft(kopf) is fremd


def _post(server, pfad: str, kopf: dict, daten: str) -> http.client.HTTPResponse:
    verbindung = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
    verbindung.request("POST", pfad, body=daten.encode(), headers={
        "Content-Type": "application/x-www-form-urlencoded", **kopf})
    return verbindung.getresponse()


def test_s4_fremde_formulare_werden_abgewiesen(monkeypatch):
    monkeypatch.setattr(W, "PREFIX", "/vorschau")
    server = ThreadingHTTPServer(("127.0.0.1", 0), V.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        cookie = "/vorschau/de/cookie-einstellungen/"
        r = _post(server, cookie, {"Origin": "https://angreifer.example", "Sec-Fetch-Site": "cross-site"},
                  "wahl=zugestimmt")
        assert r.status == 403 and r.getheader("Set-Cookie") is None             # bis 0.44: 303 mit Cookie
        r = _post(server, "/vorschau/de/kontakt/", {"Sec-Fetch-Site": "cross-site"}, "name=x")
        assert r.status == 403
        r = _post(server, cookie, {"Origin": "https://soccer-intelligence.com", "Sec-Fetch-Site": "same-origin"},
                  "wahl=abgelehnt")
        assert r.status == 303 and "cookie_wahl=abgelehnt" in (r.getheader("Set-Cookie") or "")
    finally:
        server.shutdown()
        server.server_close()


# --- U1 „Nicht eingestuft“ grau -------------------------------------------------------------------------------------------

def _spielseite(monkeypatch=None, signal=None) -> str:
    fx = plan(game(10, date(2026, 11, 21), "18:30", "E", "F"))
    fx["api_id"] = [5]
    d = FakeDaten({"Bundesliga": fx}, {"E": match(kpi03=kpi(HIGH, 44), kpi05=kpi(abw=-12.5))})
    if monkeypatch is not None:
        monkeypatch.setattr(spiel, "_signal", lambda r, abw: signal)
    return seiten.spiel_html(spiel.spiel_daten(d, 5, zp("2026-11-20T10:00")), seiten.Kontext())


def test_u1_nicht_eingestuft_wieder_rot_gruen():
    """0.45 machte Fall C grau und schraffiert; 0.46 nimmt das zurück (Entscheid Carsten 31.12.2026, Release 27
    Punkt 1). Chip „Nicht eingestuft“ und Hinweis bleiben (test_release_046.py prüft den Rückbau ausführlich)."""
    html = _spielseite()
    klassen = re.findall(r'class="gross ([^"]*)"', html)
    assert klassen[0] == "farbe-hoch" and set(klassen[1:]) <= {"normal-hoch", "normal-tief"}     # Fall A, sonst Fall C
    assert "neutral" not in klassen and not re.findall(r'class="fuell (?:hoch|tief) f-schraffiert', html)
    assert "Nicht eingestuft" in html
    assert ".neutral" not in CSS


def test_u1_keine_auffaelligkeit_bleibt_rot_gruen(monkeypatch):
    from types import SimpleNamespace
    html = _spielseite(monkeypatch, signal=SimpleNamespace(schwelle=10))           # Schwelle vorhanden: Fall B
    klassen = re.findall(r'class="gross ([^"]*)"', html)
    assert "neutral" not in klassen and "normal-hoch" in klassen and "normal-tief" in klassen
    assert "f-normal-hoch" in html and "f-normal-tief" in html
    assert seiten.balken_daten({"abweichung": 20, "stufe": "normal", "fall": "B"})["klasse"] == "f-normal-hoch"
    assert seiten.balken_daten({"abweichung": 20, "stufe": "normal", "fall": "C"})["klasse"] == "f-normal-hoch"


# --- U2 Legende „Nicht auffällig“ -------------------------------------------------------------------------------------------

def test_u2_nicht_auffaellig_als_chip(dienst):
    html = seiten.spieltag_html(spieltag.spieltag_daten(dienst, BL, zp("2026-11-16T10:00")), seiten.Kontext())
    assert '<span class="leg-na">Nicht auffällig</span>' in html and 'class="muster"' not in html
    regel = re.search(r"\n\.leg-na \{([^}]*)\}", CSS).group(1)
    for teil in ("min-height: 28px", "padding: 0 12px", "border-radius: 8px", "background: #FFFFFF",
                 "border: 1.5px solid #9DBBA6", "font-size: 14px", "font-weight: 600", "color: #3E5247"):
        assert teil in regel, teil


# --- U3 Teamnamen -------------------------------------------------------------------------------------------------------------

def test_u3_trennstellen_nur_bei_langen_woertern(tmp_path):
    assert N.trennbar("Borussia Mönchengladbach") == f"Borussia Mönchen{WEICH}gladbach"
    assert N.trennbar("Wolverhampton Wanderers") == f"Wolver{WEICH}hampton Wanderers"
    for name in ("Udinese Calcio", "Frosinone Calcio", "Bayern München", "Bournemouth"):
        assert N.trennbar(name) == name
    falsch = tmp_path / "w.toml"                     # Eintrag mit anderen Buchstaben wird nicht verwendet
    falsch.write_text('[trennstellen]\n"Wolverhampton" = "Wolfer|hampton"\n', encoding="utf-8")
    assert N.trennbar("Wolverhampton", falsch) == "Wolverhampton"
    assert N.trennbar("Wolverhampton", tmp_path / "fehlt.toml") == "Wolverhampton"


def test_u3_keine_automatische_trennung_mehr():
    for regel in (r"\n\.kachel \.team \{([^}]*)\}", r"\n\.sb-name \{([^}]*)\}", r"\n\.kg-name \{([^}]*)\}"):
        inhalt = re.search(regel, CSS).group(1)
        assert "hyphens: manual" in inhalt and "-webkit-hyphens: manual" in inhalt and "hyphens: auto" not in inhalt
        assert "overflow-wrap: break-word" in inhalt
    # Auswertung unter 1100 px untereinander wie die Spielseite, Namen gross
    assert re.search(r"@media \(max-width: 1100px\) \{ \.a-teams \{ grid-template-columns: minmax\(0, 1fr\);", CSS)


def test_u3_trennstelle_nur_im_sichtbaren_text(monkeypatch):
    fx = plan(game(10, date(2026, 11, 21), "18:30", "Borussia Mönchengladbach", "F"),
              game(10, date(2026, 11, 22), "15:30", "G", "H"))
    fx["api_id"] = [5, 6]
    d = FakeDaten({"Bundesliga": fx}, {})
    z = zp("2026-11-20T10:00")
    html = seiten.spiel_html(spiel.spiel_daten(d, 5, z), seiten.Kontext())
    sichtbar = re.findall(r'<div class="sb-name">([^<]*)</div>', html)
    assert sichtbar[0] == f"Borussia Mönchen{WEICH}gladbach"
    kopf = html.split("<body", 1)[0]
    assert "Mönchengladbach" in kopf and WEICH not in kopf                             # Title, Description, JSON-LD
    assert html.count(WEICH) == html.count(f"Mönchen{WEICH}gladbach")
    for teil in re.findall(r'aria-label="([^"]*)"', html) + re.findall(r'<h1[^>]*>(.*?)</h1>', html):
        assert WEICH not in teil
    kachel = seiten.spieltag_html(spieltag.spieltag_daten(d, BL, z), seiten.Kontext())
    assert f'<span class="team">Borussia Mönchen{WEICH}gladbach</span>' in kachel
    assert "monchengladbach" in kachel or "moenchengladbach" in kachel               # Adresse ohne Trennstelle
    assert all(WEICH not in href for href in re.findall(r'href="([^"]*)"', kachel))


def test_0451_git_tests_werden_ohne_git_uebersprungen():
    """0.45.1: Die S3-Tests brachen auf dem Server ab (Test-Container ohne git). Jede Testdatei, die das Einspiel-Skript
    mit git nachstellt, muss sich ohne git überspringen."""
    for datei in sorted((ROOT / "tests").glob("test_*.py")):
        text = datei.read_text(encoding="utf-8")
        if "Umgebung(" in text:
            assert 'shutil.which("git")' in text, datei.name
    assert all(any(m.name == "skipif" for m in getattr(f, "pytestmark", []))
               for f in (test_s3_steuerdateien_nur_nach_bestaetigung, test_s3_ohne_steuerdateien_keine_rueckfrage))
