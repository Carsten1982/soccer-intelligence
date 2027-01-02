"""Version 0.47: Befunde 1–9 der Code-Prüfung Paket 2 (Website und Betrieb, 31.12.2026).

B1 SEO-Agent-Seite: erfundene Adressen (?url=) und Seitenzahlen erzeugen keine eigenen Einträge im Seitenspeicher.
B2 Rückfrage beim Einspielen auch für die Module aus app/betrieb/, die die Server-Überwachung als root lädt.
B3 Excel-Datei der Methodik einmal je Sprache und Stand der Schwellendatei, nicht bei jedem Aufruf.
B4 Gescheiterte Mail „Stufe gestiegen“ wird nachgeholt.
B5 Gescheiterte Mail „BEHOBEN“ wird nachgeholt (ausser der Alarm ist wieder da).
B6 Marke eines abgebrochenen Einspielens verschwindet nach dem Rückweg bzw. beim nächsten „Nichts Neues“.
B7 Hart beendete Rechnung des Prognose-Controllings startet nicht jede Minute neu.
B8 GA4-Abruf des Besuchermonitorings als eigener Prozess (hält den Import-Dienst nicht auf).
B9 Seitenspeicher: eine Sperre je Seite, die ältesten Seiten fallen weg statt aller.
R29 Texte des Design-Chats vom 02.01.2027 (Release_29, Teil B) und Zurück-Link des Prognose-Controllings (Teil A).
"""

from __future__ import annotations

import json
import re
import shutil
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import seo_attrappe as A
from test_einspielen import Umgebung
from test_website_021 import dienst  # noqa: F401 - Fixture

from betrieb import alarme
from betrieb import besucher as BB
from betrieb import prognose as BP
from core import settings
from seo_agent import lauf as L
from website import methodik as MT
from website import seoagent as SA
from website import vorschau
from website.vorschau import Antwort, Seitenspeicher

ROOT = Path(__file__).resolve().parents[1]
OHNE_GIT = pytest.mark.skipif(not (shutil.which("git") and shutil.which("bash")), reason="git oder bash fehlt")
T0 = datetime(2027, 1, 2, 9, 0)


# --- B1 SEO-Agent: nur Adressen und Seiten aus dem Bericht ---------------------------------------------------------

SO = datetime(2026, 12, 13, 1, 0)
MO = datetime(2026, 12, 14, 5, 45)
SEO_DE = "/vorschau/showcase/ki-automation/seo-agent"


@pytest.fixture
def agent(tmp_path, monkeypatch):
    monkeypatch.delenv("SI_OPENAI_KEY", raising=False)
    still = lambda *_a, **_k: None                                               # noqa: E731
    assert L.ausfuehren("crawler", tmp_path, SO, True, protokoll=still, uhr=lambda: SO, holen=A.holer(),
                        zertifikat=A.zertifikat)[0]
    assert L.ausfuehren("bericht", tmp_path, MO, True, protokoll=still, uhr=lambda: MO)[0]
    return tmp_path


def test_b1_eingrenzen(agent):
    bekannt, seiten = SA.grenzen(agent)
    assert "/de/methodik/" in bekannt and all(n >= 1 for n in seiten.values())
    p = SA.parameter({"bereich": ["technik"], "url": ["/de/methodik/"], "seite": ["9999"]})
    q = SA.eingrenzen(p, agent)
    assert q["url"] == "/de/methodik/" and q["seite"] == str(seiten["technik"])     # letzte echte Seite
    q = SA.eingrenzen(SA.parameter({"url": ["/de/gibt-es-nicht/"], "seite": ["7"], "bseite": ["3"]}), agent)
    assert q["url"] == "" and q["seite"] == "1" and q["bseite"] == "1"             # Übersicht: keine Seiten
    q = SA.eingrenzen(SA.parameter({"bereich": ["suche"], "bseite": ["500"]}), agent)
    assert q["bseite"] == str(seiten["suche_begriffe"])


def test_b1_erfundene_adressen_fuellen_den_speicher_nicht(dienst, agent):  # noqa: F811
    dienst.import_dir = agent
    vorschau.SEITEN.leeren()
    for i in range(40):
        a = vorschau.beantworten(SEO_DE, f"bereich=technik&url=/x{i}/&seite={1000 + i}", dienst)
        assert a.status == 200 and '<aside class="sq-detail"' not in a.inhalt.decode()
    seo = [s for s in vorschau.SEITEN._seiten if s[0] == "showcase" and s[2] == "seo"]
    assert len(seo) == 1                                                  # vorher 40 Einträge und 40 Rechnungen


def test_b1_grenzen_je_dateistand_neu(agent):
    vorher = SA.grenzen(agent)
    assert SA.grenzen(agent) is vorher                                     # gleicher Stand: nicht neu gelesen
    bericht = agent / "seo" / "bericht.json"
    b = json.loads(bericht.read_text(encoding="utf-8"))
    b["indexierung"]["urls"].append({"url": "https://soccer-intelligence.com/de/neu/", "status": "ungeprueft"})
    bericht.write_text(json.dumps(b), encoding="utf-8")
    assert "/de/neu/" in SA.grenzen(agent)[0]


# --- B2 Rückfrage auch für die Module der Server-Überwachung --------------------------------------------------------

def _steuerung() -> re.Pattern:
    zeile = next(z for z in (ROOT / "tools" / "einspielen.sh").read_text(encoding="utf-8").splitlines()
                 if z.strip().startswith("STEUERUNG="))
    return re.compile(re.search(r"grep -E '([^']+)'", zeile).group(1))


def test_b2_alle_module_der_ueberwachung_erfasst():
    """Jedes Modul aus app/, das tools/ueberwachen.py (root-cron) lädt, braucht die Rückfrage."""
    quelle = (ROOT / "tools" / "ueberwachen.py").read_text(encoding="utf-8")
    module = ["__init__"] + [m.strip() for z in re.findall(r"^from betrieb import (.+?)(?:\s+#.*)?$", quelle, re.M)
                             for m in z.split(",")]
    assert {"alarme", "mail"} <= set(module)
    muster = _steuerung()
    for m in module:
        assert muster.search(f"app/betrieb/{m}.py"), m
    assert not muster.search("app/betrieb/besucher.py")                     # läuft nur im Container
    assert not muster.search("app/website/vorschau.py")


@OHNE_GIT
def test_b2_mail_modul_nur_nach_bestaetigung(tmp_path):
    u = Umgebung(tmp_path)
    vorher = u.kopf(u.server)
    u.neu_auf_github("app/betrieb/mail.py", "geaendert\n")
    r = u.lauf("einspielen.sh", "github", antwort="n")
    assert r.returncode != 0 and u.kopf(u.server) == vorher
    assert "ACHTUNG" in r.stdout and "app/betrieb/mail.py" in r.stdout


# --- B3 Excel der Methodik ----------------------------------------------------------------------------------------

def test_b3_excel_einmal_je_stand(dienst, tmp_path, monkeypatch):  # noqa: F811
    schwellen = tmp_path / "schwellen.toml"
    schwellen.write_text("eins", encoding="utf-8")
    monkeypatch.setattr(settings, "THRESHOLDS_FILE", schwellen)
    aufrufe = []
    monkeypatch.setattr(MT, "excel", lambda lang: aufrufe.append(lang) or b"XLSX-" + lang.encode())
    vorschau.SEITEN.leeren()
    pfad = "/vorschau" + MT.download_pfad("de")
    for _ in range(5):
        a = vorschau.beantworten(pfad, "", dienst)
        assert a.status == 200 and a.inhalt == b"XLSX-de" and a.kopf["Content-Type"] == MT.XLSX
        assert 'filename="soccer-intelligence-schwellen.xlsx"' in a.kopf["Content-Disposition"]
    assert aufrufe == ["de"]                                               # vorher fünfmal gebaut
    vorschau.beantworten("/vorschau" + MT.download_pfad("en"), "", dienst)
    assert aufrufe == ["de", "en"]
    schwellen.write_text("zwei, länger", encoding="utf-8")                 # neue Schwellen → neue Datei
    vorschau.beantworten(pfad, "", dienst)
    assert aufrufe == ["de", "en", "de"]


# --- B4/B5 Alarm-Mails nachholen ------------------------------------------------------------------------------------

class Post:
    """Versand-Attrappe: ok=False simuliert einen gestörten Versand."""

    def __init__(self):
        self.ok = True
        self.betreffs: list[str] = []                 # alle Versuche
        self.gesendet: list[str] = []                 # nur die gelungenen

    def __call__(self, betreff, text):
        self.betreffs.append(betreff)
        self.text = text
        if self.ok:
            self.gesendet.append(betreff)
        return (True, "gesendet") if self.ok else (False, "SMTP gestört")


def _befund(stufe: str) -> alarme.Befund:
    return alarme.Befund("festplatte", stufe, "Festplatte fast voll", "Bitte aufräumen.")


def test_b4_gescheiterte_mail_stufe_gestiegen_wird_nachgeholt(tmp_path):
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.verarbeiten(pfad, [_befund("warnung")], T0, post)
    assert post.betreffs == ["WARNUNG: Festplatte fast voll"]
    post.ok = False
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=1), post)    # scheitert
    post.ok = True
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=5), post)    # Pause nach dem Fehler
    assert len(post.betreffs) == 2
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=17), post)   # nachgeholt
    assert post.betreffs[-1] == "KRITISCH: Festplatte fast voll (Stufe gestiegen)"       # vorher: erst nach 24 h
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=18), post)
    assert len(post.betreffs) == 3                                                       # nur einmal


def test_b4_wechsel_der_stufe_wie_bisher(tmp_path):
    """Kritisch → Warnung → Kritisch meldet den erneuten Anstieg wie vor 0.47 (höchstens 3 Mails)."""
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0, post)
    alarme.verarbeiten(pfad, [_befund("warnung")], T0 + timedelta(minutes=1), post)
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=2), post)
    assert post.betreffs == ["KRITISCH: Festplatte fast voll", "KRITISCH: Festplatte fast voll (Stufe gestiegen)"]


def test_b5_gescheiterte_entwarnung_wird_nachgeholt(tmp_path):
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0, post)
    post.ok = False
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=30), post)                     # behoben, Mail scheitert
    assert "festplatte" in alarme.laden(pfad)["entwarnungen"]
    post.ok = True
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=35), post)                     # Pause
    assert len(post.betreffs) == 2
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=46), post)
    assert post.betreffs[-1] == "BEHOBEN: Festplatte fast voll"
    assert "(0 h 30 min)" in post.text                                                  # Dauer bis zur Behebung
    assert alarme.laden(pfad)["entwarnungen"] == {}
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=47), post)
    assert len(post.betreffs) == 3                                                       # nur einmal


def test_b5_entwarnung_entfaellt_wenn_der_alarm_wiederkommt(tmp_path):
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.verarbeiten(pfad, [_befund("warnung")], T0, post)
    post.ok = False
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=10), post)
    post.ok = True
    alarme.verarbeiten(pfad, [_befund("warnung")], T0 + timedelta(minutes=30), post)   # wieder da (gedrosselt)
    z = alarme.laden(pfad)
    assert z["entwarnungen"] == {} and "festplatte" in z["aktiv"]
    assert not any(b.startswith("BEHOBEN") for b in post.gesendet)


def test_b5_entwarnung_hoechstens_sieben_tage(tmp_path):
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.verarbeiten(pfad, [_befund("warnung")], T0, post)
    post.ok = False
    alarme.verarbeiten(pfad, [], T0 + timedelta(minutes=10), post)
    alarme.verarbeiten(pfad, [], T0 + timedelta(days=7, minutes=10), post)
    assert alarme.laden(pfad)["entwarnungen"] == {}


def test_b4_b5_alter_zustand_ohne_neue_felder(tmp_path):
    """Zustand aus 0.46 (ohne „gemeldet“ und „entwarnungen“) wird weiter gelesen."""
    pfad, post = tmp_path / "alarme.json", Post()
    alarme.speichern(pfad, {"aktiv": {"festplatte": {"titel": "Festplatte fast voll", "stufe": "warnung",
                                                     "hoechste": "warnung", "seit": T0.isoformat(), "mails": 1,
                                                     "letzte_mail": T0.isoformat(), "text": "x"}}})
    alarme.verarbeiten(pfad, [_befund("kritisch")], T0 + timedelta(minutes=1), post)
    assert post.betreffs == ["KRITISCH: Festplatte fast voll (Stufe gestiegen)"]


# --- B6 Marke eines abgebrochenen Einspielens -----------------------------------------------------------------------

@OHNE_GIT
def test_b6_rueckweg_entfernt_die_marke(tmp_path):
    u = Umgebung(tmp_path)
    u.neu_auf_github("app/app.py", "print('v2')\n")
    r = u.lauf("einspielen.sh", "github", TESTS_ROT="1")                          # bricht in Schritt 4 ab
    assert r.returncode == 1 and (u.server / "backup" / "EINSPIELEN_OFFEN").exists()
    r = u.lauf("zurueck.sh")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (u.server / "backup" / "EINSPIELEN_OFFEN").exists()               # vorher blieb sie liegen
    r = u.lauf("einspielen.sh", "github")
    assert r.returncode == 0 and "Nichts Neues auf GitHub" in r.stdout


@OHNE_GIT
def test_b6_alte_marke_wird_beim_naechsten_lauf_entfernt(tmp_path):
    u = Umgebung(tmp_path)
    (u.server / "backup").mkdir()
    (u.server / "backup" / "EINSPIELEN_OFFEN").write_text("0" * 40 + "\n")      # verworfener Stand
    r = u.lauf("einspielen.sh", "github")
    assert r.returncode == 0 and "Nichts Neues auf GitHub" in r.stdout and "Alte Marke" in r.stdout
    assert not (u.server / "backup" / "EINSPIELEN_OFFEN").exists()


# --- B7 Prognose-Controlling nach hartem Abbruch --------------------------------------------------------------------

class _Prozess:
    def __init__(self):
        self.ende = None

    def poll(self):
        return self.ende


@pytest.fixture
def prognose_dateien(tmp_path, monkeypatch):
    for name, attr in (("db.xlsx", "DATABASE_FILE"), ("schwellen.toml", "THRESHOLDS_FILE"),
                       ("ligen.toml", "LEAGUES_FILE")):
        p = tmp_path / "cfg" / name
        p.parent.mkdir(exist_ok=True)
        p.write_text("eins", encoding="utf-8")
        monkeypatch.setattr(settings, attr, p)
    imp = tmp_path / "import"
    imp.mkdir()
    monkeypatch.setitem(BP._PROZESS, "p", None)
    monkeypatch.setitem(BP._PROZESS, "start", None)
    return imp


def test_b7_harter_abbruch_wartet_eine_stunde(prognose_dateien):
    imp, prozesse = prognose_dateien, []

    def popen(args, cwd, env):
        prozesse.append(_Prozess())
        return prozesse[-1]
    assert BP.starten(imp, T0, popen=popen, env={}) is True
    prozesse[-1].ende = -9                                             # vom Kernel beendet, kein Fehlereintrag
    assert BP.starten(imp, T0 + timedelta(minutes=1), popen=popen, env={}) is False and len(prozesse) == 1
    f = BP.laden(imp)["fehler"]
    assert f["zeit"] == T0.isoformat() and f["schluessel"] == BP.schluessel() and "Code -9" in f["meldung"]
    assert BP.starten(imp, T0 + timedelta(minutes=59), popen=popen, env={}) is False and len(prozesse) == 1
    assert BP.starten(imp, T0 + timedelta(hours=1), popen=popen, env={}) is True and len(prozesse) == 2


def test_b7_eigener_fehlereintrag_bleibt(prognose_dateien):
    imp, prozess = prognose_dateien, _Prozess()
    assert BP.starten(imp, T0, popen=lambda *a, **k: prozess, env={}) is True
    eigen = {"zeit": (T0 + timedelta(seconds=20)).isoformat(), "schluessel": BP.schluessel(), "meldung": "ValueError"}
    (imp / BP.DATEI).write_text(json.dumps({"fehler": eigen}), encoding="utf-8")
    prozess.ende = 1                                                   # rechnen() hat den Fehler selbst geschrieben
    assert BP.starten(imp, T0 + timedelta(minutes=1), popen=lambda *a, **k: prozess, env={}) is False
    assert BP.laden(imp)["fehler"] == eigen


# --- B8 Besuchermonitoring als eigener Prozess ----------------------------------------------------------------------

@pytest.fixture
def besucher_leer(monkeypatch):
    monkeypatch.setitem(BB._PROZESS, "p", None)
    monkeypatch.setitem(BB._PROZESS, "start", None)


def test_b8_abruf_als_eigener_prozess(tmp_path, besucher_leer):
    aufrufe, prozess = [], _Prozess()

    def popen(args, cwd, env):
        aufrufe.append((args, cwd, env))
        return prozess
    frueh, faellig = datetime(2027, 1, 2, 5, 0), datetime(2027, 1, 2, 5, 31)
    assert BB.starten(tmp_path, faellig, popen=popen, env={"SI_BESUCHER": "0"}) is False           # Notaus
    assert BB.starten(tmp_path, frueh, popen=popen, env={}) is False and not aufrufe              # vor 05:30
    assert BB.starten(tmp_path, faellig, popen=popen, env={}) is True
    args, cwd, env = aufrufe[0]
    assert args[1:] == ["-m", "betrieb.besucher", "taeglich"] and Path(cwd) == ROOT / "app"
    assert env["SI_IMPORT_DIR"] == str(tmp_path)
    assert BB.starten(tmp_path, faellig + timedelta(minutes=1), popen=popen, env={}) is False     # läuft noch
    prozess.ende = -9                                                  # hart beendet, nichts geschrieben
    assert BB.starten(tmp_path, faellig + timedelta(minutes=30), popen=popen, env={}) is False
    assert BB._PROZESS["p"] is None and len(aufrufe) == 1               # abgeholt, aber erst nach 1 h erneut
    assert BB.starten(tmp_path, faellig + timedelta(hours=1), popen=popen, env={}) is True


def test_b8_nach_erfolg_erst_am_naechsten_tag(tmp_path, besucher_leer):
    prozess = _Prozess()
    tag = datetime(2027, 1, 2, 6, 0)
    assert BB.starten(tmp_path, tag, popen=lambda *a, **k: prozess, env={}) is True
    (tmp_path / BB.DATEI).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / BB.DATEI).write_text(json.dumps({"tag": "2027-01-02"}), encoding="utf-8")
    prozess.ende = 0
    assert BB.starten(tmp_path, tag + timedelta(hours=3), popen=lambda *a, **k: prozess, env={}) is False
    assert BB.starten(tmp_path, tag + timedelta(days=1), popen=lambda *a, **k: _Prozess(), env={}) is True


def test_b8_import_dienst_wartet_nicht_auf_ga4(tmp_path, monkeypatch):
    from betrieb import pruefungen
    from importer import dienst as ID
    monkeypatch.setattr(pruefungen, "befunde", lambda *a: [])
    monkeypatch.setattr(ID, "fehlende_namen", lambda d: [])
    gestartet = []
    monkeypatch.setattr(BB, "starten", lambda base, jetzt: gestartet.append(base))

    def verboten(*_a, **_k):
        raise AssertionError("GA4-Abruf im Import-Dienst")
    monkeypatch.setattr(BB, "aktualisieren", verboten)
    tz = ID.ZoneInfo("Europe/Zurich")
    ID.betrieb_pruefen(tmp_path, tmp_path, datetime(2027, 1, 2, 6, 0, tzinfo=tz), senden=lambda b, t: (True, ""))
    assert gestartet == [tmp_path]


def test_b8_aufruf_taeglich(tmp_path, monkeypatch):
    gerufen = []
    monkeypatch.setenv("SI_IMPORT_DIR", str(tmp_path))
    monkeypatch.setattr(BB, "aktualisieren", lambda base, jetzt, **k: gerufen.append((base, k)) or True)
    assert BB.main(["taeglich"]) == 0
    assert gerufen == [(tmp_path, {})]                                  # nach Zeitplan (nicht erzwungen)


# --- B9 Seitenspeicher ----------------------------------------------------------------------------------------------

def _seite(text: str, status: int = 200) -> Antwort:
    return Antwort(status, text.encode())


def test_b9_langsame_seite_haelt_andere_nicht_auf():
    sp, frei, ergebnis = Seitenspeicher(), threading.Event(), {}

    def langsam():
        frei.wait(5)
        return _seite("langsam")
    t = threading.Thread(target=lambda: ergebnis.setdefault("a", sp.holen("a", langsam)))
    t.start()
    time.sleep(0.05)
    beginn = time.monotonic()
    assert sp.holen("b", lambda: _seite("schnell")).inhalt == b"schnell"
    assert time.monotonic() - beginn < 1                                # vorher: wartete auf die langsame Seite
    frei.set()
    t.join(5)
    assert ergebnis["a"].inhalt == b"langsam"


def test_b9_gleiche_seite_nur_einmal_gerechnet():
    sp, frei, zaehler = Seitenspeicher(), threading.Event(), []

    def rechnen():
        zaehler.append(1)
        frei.wait(5)
        return _seite("x")
    faeden = [threading.Thread(target=sp.holen, args=("k", rechnen)) for _ in range(5)]
    for f in faeden:
        f.start()
    time.sleep(0.1)
    frei.set()
    for f in faeden:
        f.join(5)
    assert len(zaehler) == 1


def test_b9_aelteste_seiten_fallen_weg():
    sp = Seitenspeicher()
    sp.MAX_EINTRAEGE = 3
    for k in "abc":
        sp.holen(k, lambda k=k: _seite(k))
    sp.holen("a", lambda: _seite("neu"))                                # a benutzt → bleibt
    sp.holen("d", lambda: _seite("d"))
    assert list(sp._seiten) == ["c", "a", "d"]                          # b fällt weg, nicht alle (wie bis 0.46)


def test_b9_fehler_und_andere_status():
    sp = Seitenspeicher()

    def kaputt():
        raise RuntimeError("Rechnung scheitert")
    with pytest.raises(RuntimeError):
        sp.holen("k", kaputt)
    assert sp._rechnend == {}
    assert sp.holen("k", lambda: _seite("fehlt", 404)).status == 404    # nur 200 wird gespeichert
    assert sp.holen("k", lambda: _seite("da")).inhalt == b"da"
    assert sp.holen("k", lambda: _seite("nie")).inhalt == b"da"


def test_b9_hoechstens_vier_rechnungen_zugleich():
    sp, frei, laufend, spitze = Seitenspeicher(), threading.Event(), [0], [0]
    sperre = threading.Lock()

    def rechnen():
        with sperre:
            laufend[0] += 1
            spitze[0] = max(spitze[0], laufend[0])
        frei.wait(5)
        with sperre:
            laufend[0] -= 1
        return _seite("x")
    faeden = [threading.Thread(target=sp.holen, args=(i, rechnen)) for i in range(8)]
    for f in faeden:
        f.start()
    time.sleep(0.2)
    frei.set()
    for f in faeden:
        f.join(5)
    assert spitze[0] == Seitenspeicher.GLEICHZEITIG == 4


# --- R29 Texte (Release_29) ----------------------------------------------------------------------------------------

def _showcase(d, pfad: str) -> str:
    vorschau.SEITEN.leeren()
    a = vorschau.beantworten("/vorschau" + pfad, "", d)
    assert a.status == 200
    return a.inhalt.decode()


@pytest.mark.parametrize("pfad, lang", [("/showcase", "de"), ("/showcase/project", "de"), ("/en/showcase", "en"),
                                        ("/en/showcase/project", "en")])
def test_r29_b1_einleitung(dienst, pfad, lang):  # noqa: F811
    html = _showcase(dienst, pfad)
    satz = {"de": "um statistische Auffälligkeiten zu erkennen und daraus mögliche Spielverläufe zu prognostizieren.",
            "en": "to identify standout statistics and forecast possible match developments."}[lang]
    assert satz in html and "besser einzuschätzen" not in html and "gain a better understanding" not in html


def test_r29_b2_produkt(dienst):  # noqa: F811
    de, en = _showcase(dienst, "/showcase/project"), _showcase(dienst, "/en/showcase/project")
    assert "Fussballspiele analysieren. Statistische Auffälligkeiten erkennen. Mögliche Spielverläufe prognostizieren." in de
    assert "Daraus entstehen datenbasierte Einschätzungen" in de
    assert "Analyse matches. Identify standout statistics. Forecast possible match developments." in en
    assert "This produces data-based assessments" in en


def test_r29_b3_prognose_saison_aus_den_daten(dienst, tmp_path):  # noqa: F811
    from test_release_046 import _prognose
    _prognose(tmp_path, saison="2027/2028")
    dienst.import_dir = tmp_path
    de = _showcase(dienst, "/showcase/ki-automation/forecast")
    en = _showcase(dienst, "/en/showcase/ai-automation/forecast")
    assert "Hier sehen Sie, wie erfolgreich die Prognosen der einzelnen Kennzahlen bisher waren" in de
    assert "Trefferquote der Prognosen je Liga" in de and "in der laufenden Saison 2027/28 eingetroffen sind" in de
    assert "12 von 21" not in de and "2026/27 eingetroffen" not in de                  # keine feste Saison im Text
    assert "in the current 2027/28 season" in en and "Success rate of the forecasts by league" in en
    assert '<span>KI-Agenten &amp; Automatisierung</span>' in de and '<span>AI agents &amp; automation</span>' in en
    assert "Zurück zur Übersichtsseite" not in de


def test_r29_b4_einwilligung(dienst):  # noqa: F811
    de = _showcase(dienst, "/showcase/ki-automation/visitors")
    en = _showcase(dienst, "/en/showcase/ai-automation/visitors")
    assert "Gezählt werden nur Besucher, die der Verwendung von Analyse-Cookies zugestimmt haben." in de
    assert "Only visitors who have agreed to the use of analytics cookies are counted." in en


def test_doku_erwaehnt_0_47():
    setup = (ROOT / "docs" / "01_Technisches_Setup.md").read_text(encoding="utf-8")
    assert "| 0.47 |" in setup
