"""Besuchermonitoring, Teil 1: Messung (seit 0.32; Release_21 des Design-Chats, Entscheide Carsten 28.11.2026,
docs/08_Website.md, Abschnitt 13). Testfälle V1–V7:

V1 Server-Zähler: Jeder erfolgreiche Versand ergibt genau eine Zeile (Zeit, Sprache) – nie Name, Adresse, Inhalt, IP.
   Bot, Eingabefehler, Bremse, gescheiterter Versand und fehlende Einrichtung zählen nicht. Ohne SI_KONTAKT_ZAEHLER
   (Vorschau) wird nicht gezählt. Schreibfehler stören das Formular nicht.
V2 Kennzeichen nach dem Erfolg: signiert, 2 Minuten gültig; nur dann trägt die Bestätigung das Merkmal für
   contact_form_success. Alte, gefälschte oder „1“-Adressen zeigen die Bestätigung ohne Merkmal.
V3 Klick-Merkmale data-cta: Kontakt im Kopf und im Footer, Excel-Download der Methodik, E-Mail im Impressum.
V4 site.js: Ereignisse nur, wenn GA nach der Zustimmung geladen ist; Browser-Test (Chromium, wo vorhanden): mit
   Zustimmung genau einmal contact_form_success, cta_click mit Namen, methodik_read_half nach halber Seite; ohne
   Zustimmung nichts.
V5 GA4-Verbindungstest (betrieb/besucher.py): Property-ID aus website.toml, verständliche Fehler, nie der Schlüssel in
   der Ausgabe; Abfrage nur lesend.
V6 Konfiguration: Schlüssel nur in soccer-import und nur lesend, Zähler nur in soccer-website, geheim/ nie in Git,
   google-auth mit fester Version, Einspiel-Skript prüft den Zugriff (nur Hinweis).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import threading
from datetime import datetime
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

import pytest
from test_betrieb_023 import ENV, _form
from test_website_021 import dienst  # noqa: F401 - Fixture (Spielplan mit Spieltag 10/11)

from betrieb import besucher as B
from website import einstellungen as W
from website import kontakt as KT
from website import vorschau

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "app" / "website" / "statisch" / "site.js").read_text(encoding="utf-8")
GESENDET = lambda b, t, a: (True, "gesendet")       # noqa: E731
GESCHEITERT = lambda b, t, a: (False, "SMTPException: x")   # noqa: E731


@pytest.fixture
def zaehler(monkeypatch, tmp_path):
    monkeypatch.setattr(KT, "BREMSE", KT.Bremse())
    monkeypatch.setattr(KT, "MELDUNGEN", tmp_path / "meldungen")
    return tmp_path / "besucher" / "kontaktanfragen.jsonl"


def _zeilen(pfad: Path) -> list[dict]:
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()] if pfad.exists() else []


# --- V1 Server-Zähler ------------------------------------------------------------------------------------------------

def test_v1_erfolg_zaehlt_eine_zeile_ohne_personendaten(zaehler):
    env = {**ENV, KT.ZAEHLER_VAR: str(zaehler)}
    assert KT.bearbeiten(_form(KT, 1000.0), "9.9.9.9", "en", env=env, senden=GESENDET, jetzt=1000.0) is None
    zeilen = _zeilen(zaehler)
    assert len(zeilen) == 1 and set(zeilen[0]) == {"zeit", "sprache"} and zeilen[0]["sprache"] == "en"
    assert zeilen[0]["zeit"] == datetime.fromtimestamp(1000.0).isoformat(timespec="seconds")
    roh = zaehler.read_text(encoding="utf-8")
    for geheim in ("max@example.com", "Methodik", "9.9.9.9", "Max"):
        assert geheim not in roh, geheim


def test_v1_nur_erfolg_zaehlt(zaehler):
    env = {**ENV, KT.ZAEHLER_VAR: str(zaehler)}
    assert KT.bearbeiten(_form(KT, website="http://spam"), "8.8.8.8", "de", env=env, senden=GESENDET) is None  # Bot
    assert KT.bearbeiten({"email": ["x"]}, "8.8.8.8", "de", env=env, senden=GESENDET).fehler                 # Eingabe
    assert KT.bearbeiten(_form(KT), "7.7.7.7", "de", env=env, senden=GESCHEITERT).status == "versand_fehler"
    assert KT.bearbeiten(_form(KT), "6.6.6.6", "de", env={KT.ZAEHLER_VAR: str(zaehler)}, senden=GESENDET) is not None
    assert _zeilen(zaehler) == []
    for _ in range(3):
        KT.bearbeiten(_form(KT, 1000.0), "5.5.5.5", "de", env=env, senden=GESENDET, jetzt=1000.0)
    assert KT.bearbeiten(_form(KT, 1000.0), "5.5.5.5", "de", env=env, senden=GESENDET, jetzt=1000.0).status == "zu_viele"
    assert len(_zeilen(zaehler)) == 3                                                    # Bremse zählt nicht


def test_v1_ohne_variable_kein_zaehler_und_schreibfehler_stoert_nicht(zaehler, tmp_path, capsys):
    assert KT.bearbeiten(_form(KT), "4.4.4.4", "de", env=dict(ENV), senden=GESENDET) is None
    assert not zaehler.exists() and not list(tmp_path.rglob("*.jsonl"))
    sperre = tmp_path / "datei"
    sperre.write_text("x")
    env = {**ENV, KT.ZAEHLER_VAR: str(sperre / "unmoeglich.jsonl")}                      # Elternteil ist eine Datei
    assert KT.bearbeiten(_form(KT), "3.3.3.3", "de", env=env, senden=GESENDET) is None
    assert "Zähler nicht geschrieben" in capsys.readouterr().out


def test_v1_vorschau_zaehlt_nicht_oeffentlich_schon():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    dienste = re.split(r"\n  (?=[\w-]+:\n)", compose)
    mit = [d.split(":")[0] for d in dienste if "SI_KONTAKT_ZAEHLER=" in d]
    assert mit == ["soccer-website"]
    web = next(d for d in dienste if d.startswith("soccer-website:"))
    assert "SI_KONTAKT_ZAEHLER=/besucher/kontaktanfragen.jsonl" in web and "- ./import/besucher:/besucher " in web


# --- V2 Kennzeichen und Merkmal ------------------------------------------------------------------------------------

def test_v2_kennzeichen_signiert_und_kurzlebig():
    k = KT.erfolg_kennzeichen(5000.0)
    assert re.fullmatch(r"5000\.[0-9a-f]{20}", k)
    assert KT.erfolg_frisch(k, 5000.0) and KT.erfolg_frisch(k, 5000.0 + KT.ERFOLG_GUELTIG_S)
    assert not KT.erfolg_frisch(k, 5000.0 + KT.ERFOLG_GUELTIG_S + 1) and not KT.erfolg_frisch(k, 4999.0)
    assert not KT.erfolg_frisch("5000." + "0" * 20, 5000.0) and not KT.erfolg_frisch("1", 5000.0)
    assert not KT.erfolg_frisch("", 5000.0) and not KT.erfolg_frisch("a.b", 5000.0)
    _, aufgabe = KT.neue_aufgabe(5000.0)                                    # Token der Rechenaufgabe passt nicht
    assert not KT.erfolg_frisch(aufgabe.split(".", 1)[1], 5000.0)


@pytest.mark.parametrize("lang,pfad", [("de", "/vorschau/de/kontakt/"), ("en", "/vorschau/en/contact/")])
def test_v2_merkmal_nur_direkt_nach_dem_erfolg(dienst, monkeypatch, zaehler, lang, pfad):
    monkeypatch.setenv("SI_SMTP_USER", ENV["SI_SMTP_USER"])
    monkeypatch.setenv("SI_SMTP_PASSWORT", ENV["SI_SMTP_PASSWORT"])
    body = urlencode({k: v[0] for k, v in _form(KT).items()}).encode()
    antwort = vorschau.beantworten_post(pfad, body, "1.1.1.1", daten=dienst, senden=GESENDET)
    ort = antwort.kopf["Location"]
    assert antwort.status == 303 and ort.startswith(pfad + "?gesendet=")
    frisch = vorschau.beantworten(pfad, ort.split("?", 1)[1], dienst).inhalt.decode()
    merkmal = 'data-ereignis="contact_form_success"'
    assert frisch.count(merkmal) == 1 and 'class="formular-meldung ok"' in frisch
    for query in ("gesendet=1", "gesendet=" + KT.erfolg_kennzeichen(1000.0), "gesendet=123.abc"):
        alt = vorschau.beantworten(pfad, query, dienst).inhalt.decode()
        assert merkmal not in alt and 'class="formular-meldung ok"' in alt, query
    assert merkmal not in vorschau.beantworten(pfad, "", dienst).inhalt.decode()


# --- V3 Klick-Merkmale -----------------------------------------------------------------------------------------------

def test_v3_cta_merkmale(dienst, monkeypatch):
    start = vorschau.beantworten("/vorschau/de/", "", dienst).inhalt.decode()
    assert re.search(r'<a href="/vorschau/de/kontakt/" data-cta="kontakt_kopf"', start)
    assert re.search(r'<a href="/vorschau/de/kontakt/" data-cta="kontakt_fuss"', start)
    methodik = vorschau.beantworten("/vorschau/en/methodology/", "", dienst).inhalt.decode()
    assert re.search(r'<a class="knopf-voll gross" href="[^"]+\.xlsx" download="[^"]+" data-cta="excel_download"', methodik)
    monkeypatch.setattr(W, "KONTAKT_EMAIL", "info@example.org")
    vorschau.SEITEN.leeren()
    impressum = vorschau.beantworten("/vorschau/de/impressum/", "", dienst).inhalt.decode()
    vorschau.SEITEN.leeren()
    assert '<a href="mailto:info@example.org" data-cta="email">' in impressum
    namen = set(re.findall(r'data-cta="(\w+)"', start + methodik + impressum))
    assert namen == {"kontakt_kopf", "kontakt_fuss", "excel_download", "email"}


# --- V4 site.js ------------------------------------------------------------------------------------------------------

def test_v4_ereignisse_nur_nach_zustimmung_im_code():
    teil = JS[JS.index("function ereignis("):]
    assert "if (!ga || !geladen || wahl() !== 'zugestimmt' || window['ga-disable-' + ga]) { return false; }" in teil
    for name in ("contact_form_success", "cta_click", "methodik_read_half"):
        assert f"'{name}'" in teil, name
    assert teil.count("window.gtag(") == 1                              # nur über ereignis()
    assert "location.pathname + '?gesendet=1'" in teil                  # Adresse gekürzt: Neuladen zählt nicht
    assert "{ passive: true }" in teil


def _playwright() -> bool:
    if not shutil.which("node"):
        return False
    return subprocess.run(["node", "-e", "require('playwright')"], capture_output=True).returncode == 0


@pytest.mark.skipif(not _playwright(), reason="Node mit Playwright fehlt (z. B. auf GitHub)")
def test_v4_browser_ereignisse(dienst, monkeypatch):
    monkeypatch.setattr(W, "GA4_ID", "G-TEST12345")
    monkeypatch.setitem(vorschau.SICHERHEIT, "Content-Security-Policy", vorschau._csp("G-TEST12345"))
    original = vorschau.beantworten
    monkeypatch.setattr(vorschau, "beantworten", lambda p, q, daten=None, cookies=None, **kw: original(p, q, dienst, cookies, **kw))
    vorschau.SEITEN.leeren()
    server = ThreadingHTTPServer(("127.0.0.1", 0), vorschau.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        aus = subprocess.run(["node", str(ROOT / "tests" / "browser" / "ereignisse.js"),
                              f"http://localhost:{server.server_address[1]}/vorschau", KT.erfolg_kennzeichen()],
                             capture_output=True, text=True, timeout=120)
    finally:
        server.shutdown()
        vorschau.SEITEN.leeren()
    assert aus.returncode == 0, aus.stderr
    r = json.loads(aus.stdout)
    assert r["ohne_zustimmung"] == {"dataLayer": False}
    assert r["erfolg"] == ["contact_form_success"] and r["erfolg_adresse"].endswith("/de/kontakt/?gesendet=1")
    assert r["erfolg_meldung"] and r["neu_geladen"] == []
    assert r["cta"] == [["cta_click", {"cta": "kontakt_kopf"}]]
    assert r["methodik_vor_dem_scrollen"] == [] and r["methodik"] == ["methodik_read_half"]
    assert r["widerruf"] == []


# --- V5 GA4-Verbindungstest -------------------------------------------------------------------------------------------

class Antwort:
    def __init__(self, status: int, daten: dict | None = None, text: str = ""):
        self.status_code, self._daten, self.text = status, daten or {}, text

    def json(self):
        return self._daten


class Sitzung:
    def __init__(self, *antworten):
        self.antworten, self.anfragen = list(antworten), []

    def post(self, url, json=None, timeout=None):
        self.anfragen.append((url, json, timeout))
        return self.antworten.pop(0)


def _wert(*zahlen):
    return {"metricValues": [{"value": str(z)} for z in zahlen]}


def test_v5_property_id_aus_der_konfiguration(tmp_path):
    assert B.property_id() == "565372051"
    for wert, erwartet in (('"G-9XH0LGQLQ7"', ""), ('""', ""), ('"123456789"', "123456789"), ('"12 34"', "")):
        datei = tmp_path / "w.toml"
        datei.write_text(f"ga4_property = {wert}\n", encoding="utf-8")
        assert B.property_id(datei) == erwartet, wert
    assert B.property_id(tmp_path / "fehlt.toml") == ""


def test_v5_pruefen_liest_summen_und_ereignisse():
    s = Sitzung(Antwort(200, {"rows": [_wert(12, 15, 48)]}),
                Antwort(200, {"rows": [{"dimensionValues": [{"value": "page_view"}], **_wert(48)},
                                       {"dimensionValues": [{"value": "cta_click"}], **_wert(2)}]}))
    zeilen = B.pruefen("565372051", s)
    assert zeilen[0] == "Letzte 7 Tage (inkl. heute): 12 Besucher, 15 Sitzungen, 48 Seitenaufrufe."
    assert zeilen[1] == "Ereignisse: cta_click 2, page_view 48"
    assert zeilen[2] == ("Eigene Ereignisse (seit 0.32): contact_form_success noch nicht erfasst, cta_click ✓, "
                         "methodik_read_half noch nicht erfasst")
    url, anfrage, zeit = s.anfragen[0]
    assert url == "https://analyticsdata.googleapis.com/v1beta/properties/565372051:runReport" and zeit == B.ZEITLIMIT_S
    assert anfrage["dateRanges"] == [{"startDate": "7daysAgo", "endDate": "today"}]
    leer = B.pruefen("1", Sitzung(Antwort(200, {}), Antwort(200, {})))
    assert leer[0].startswith("Letzte 7 Tage (inkl. heute): 0 Besucher") and leer[1] == "Ereignisse: keine"


@pytest.mark.parametrize("status,text,teil", [
    (403, "Google Analytics Data API has not been used in project 1 before or it is disabled", "nicht aktiviert"),
    (403, "User does not have sufficient permissions for this property.", "Betrachter"),
    (400, "Invalid property", "Property-ID"),
    (404, "", "Property-ID"),
    (401, "", "Schlüssel"),
    (429, "", "kontingent"),
    (500, "", "HTTP 500")])
def test_v5_fehler_verstaendlich(status, text, teil):
    with pytest.raises(B.Fehler, match=teil):
        B.bericht(Sitzung(Antwort(status, text=text)), "1", {})


def test_v5_schluesseldatei_geprueft_und_nie_ausgegeben(tmp_path, monkeypatch, capsys):
    with pytest.raises(B.Fehler, match="Schlüsseldatei fehlt"):
        B.sitzung(tmp_path / "fehlt.json")
    kaputt = tmp_path / "kaputt.json"
    kaputt.write_text("{nicht json", encoding="utf-8")
    with pytest.raises(B.Fehler, match="kein JSON"):
        B.sitzung(kaputt)
    falsch = tmp_path / "falsch.json"
    falsch.write_text(json.dumps({"type": "authorized_user", "client_email": "x"}), encoding="utf-8")
    with pytest.raises(B.Fehler, match="kein Schlüssel eines Dienstkontos"):
        B.sitzung(falsch)
    halb = tmp_path / "halb.json"
    halb.write_text(json.dumps({"type": "service_account", "client_email": "a@b.iam.gserviceaccount.com",
                                "private_key": "GEHEIMER-TEST-SCHLUESSEL"}), encoding="utf-8")
    monkeypatch.setenv(B.SCHLUESSEL_VAR, str(halb))
    assert B.main(["pruefen"]) == 1
    aus = capsys.readouterr().out
    assert aus.startswith("FEHLER: ") and "GEHEIMER" not in aus
    assert B.main([]) == 2
    assert B.schluessel_pfad({}) == Path("/geheim/ga4-dienstkonto.json")


def test_v5_main_erfolg(monkeypatch, capsys):
    monkeypatch.setattr(B, "sitzung", lambda pfad: (Sitzung(Antwort(200, {"rows": [_wert(1, 2, 3)]}), Antwort(200, {})),
                                                    "ga4-leser@soccer-intelligence-ga.iam.gserviceaccount.com"))
    assert B.main(["pruefen"]) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("GA4-Zugriff in Ordnung: Property 565372051, Dienstkonto ga4-leser@")
    assert "1 Besucher, 2 Sitzungen, 3 Seitenaufrufe" in aus


def test_v5_nur_lesender_zugriff():
    assert B.BEREICH == "https://www.googleapis.com/auth/analytics.readonly"
    quelle = (ROOT / "app" / "betrieb" / "besucher.py").read_text(encoding="utf-8")
    assert ":runReport" in quelle and not re.search(r"\.(put|patch|delete)\(", quelle)


# --- V6 Konfiguration ------------------------------------------------------------------------------------------------

def test_v6_schluessel_nur_im_import_dienst_und_nur_lesend():
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    dienste = re.split(r"\n  (?=[\w-]+:\n)", compose)
    mit = [d.split(":")[0] for d in dienste if "/geheim" in d]
    assert mit == ["soccer-import"]
    imp = next(d for d in dienste if d.startswith("soccer-import:"))
    assert "- ./geheim:/geheim:ro" in imp and "SI_GA4_SCHLUESSEL=/geheim/ga4-dienstkonto.json" in imp


def test_v6_git_requirements_und_einspielen():
    # Nur die Zeile prüfen: Beim Einspielen laufen die Tests in einem Container ohne git, in dem geheim/ sichtbar ist.
    # Die Tests lesen geheim/ nie.
    assert re.search(r"^geheim/$", (ROOT / ".gitignore").read_text(encoding="utf-8"), re.M)
    assert "google-auth==2.62.2" in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    skript = (ROOT / "tools" / "einspielen.sh").read_text(encoding="utf-8")
    assert "docker exec soccer-import python -m betrieb.besucher pruefen" in skript
    assert 'info "Hinweis: Google Analytics 4 nicht lesbar' in skript                 # nur Hinweis, kein Abbruch
