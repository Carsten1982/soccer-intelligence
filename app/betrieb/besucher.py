"""Besuchermonitoring: Zugriff auf Google Analytics 4 über die GA4 Data API (seit 0.32; docs/08_Website.md, Abschnitt 13).

Teil 1 (0.32): Verbindungstest. Teil 2 (0.33): täglicher Abruf für das Dashboard „Besuchermonitoring“ im Showcase.

Abruf (aktualisieren, fällig einmal am Tag ab 05:30; seit 0.47 als eigener Prozess, den der Import-Dienst jede Minute
bei Bedarf startet – starten –, damit ein langsames GA4 den Dienst nicht aufhält): Für die drei Zeiträume
30 Tage, 90 Tage und 12 Monate (jeweils bis gestern) und ihre gleich langen Vorzeiträume fragt er GA4 direkt nach den
Summen des ganzen Zeitraums – so sind Besucher und Wiederkehrende exakt (sie lassen sich nicht aus Tageswerten
addieren). Dazu Verlauf, Herkunft, Geräte, Länder, Sprachen, Seiten, Ligen und Nutzung. Ergebnis: nur zusammengefasste
Werte in /import/besucher/besucher.json; die Website liest nur diese Datei. GA4 korrigiert Werte bis zu drei Tage
rückwirkend – weil jeden Tag die ganzen Zeiträume neu abgefragt werden, gleicht sich das von selbst aus. Scheitert der
Abruf, bleibt der letzte Stand stehen (mit Fehler und Zeit des Versuchs); neuer Versuch nach einer Stunde.

- Zugang: Dienstkonto `ga4-leser` (Google-Cloud-Projekt `soccer-intelligence-ga`) mit der Rolle „Betrachter“ in der
  GA4-Property. Der Schlüssel liegt nur auf dem Server (`geheim/ga4-dienstkonto.json`, nie in Git) und ist nur im
  Container `soccer-import` lesbar eingebunden (`/geheim`, nur lesen). Er wird nie ausgegeben oder protokolliert.
- Property-ID (keine Mess-ID, nicht geheim) aus `app/config/website.toml` (`ga4_property`).
- Abfrage über REST (`google-auth` für die Anmeldung, `requests` für die Anfrage); nur lesender Bereich
  `analytics.readonly`.

Aufruf auf dem Server (docs/01_Technisches_Setup.md, Abschnitt 6.8):
    docker exec soccer-import python -m betrieb.besucher pruefen
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tomllib
from datetime import date, datetime, time, timedelta
from pathlib import Path

from core import settings

SCHLUESSEL_VAR = "SI_GA4_SCHLUESSEL"
SCHLUESSEL_STANDARD = "/geheim/ga4-dienstkonto.json"
BEREICH = "https://www.googleapis.com/auth/analytics.readonly"
API = "https://analyticsdata.googleapis.com/v1beta/properties/{pid}:runReport"
ZEITLIMIT_S = 30
EIGENE_EREIGNISSE = ("contact_form_success", "cta_click", "methodik_read_half")   # seit 0.32 aus site.js


class Fehler(Exception):
    """Verständliche Meldung für Carsten (ohne Schlüssel, ohne Token)."""


def property_id(konfig: Path | None = None) -> str:
    """Property-ID aus website.toml; leer, wenn sie fehlt oder keine reine Zahl ist."""
    pfad = konfig or settings.CONFIG_DIR / "website.toml"
    try:
        wert = str(tomllib.loads(Path(pfad).read_text(encoding="utf-8")).get("ga4_property", "")).strip()
    except (OSError, ValueError):
        return ""
    return wert if re.fullmatch(r"\d{6,15}", wert) else ""


def schluessel_pfad(env=None) -> Path:
    env = os.environ if env is None else env
    return Path((env.get(SCHLUESSEL_VAR) or SCHLUESSEL_STANDARD).strip())


def sitzung(pfad: Path, bereich: str = BEREICH):
    """Angemeldete HTTP-Sitzung für die Data API. Prüft die Schlüsseldatei, bevor Google gefragt wird.
    Seit 0.40 auch für den SEO-Agenten (gleiches Dienstkonto, Bereich webmasters.readonly)."""
    if not pfad.is_file():
        raise Fehler(f"Schlüsseldatei fehlt: {pfad}. Sie gehört nach /docker/football-dashboard/geheim/"
                     "ga4-dienstkonto.json (01, Abschnitt 6.8).")
    try:
        inhalt = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Fehler("Schlüsseldatei ist nicht lesbar oder kein JSON. Neuen Schlüssel erstellen (01, Abschnitt 6.8).") from None
    if inhalt.get("type") != "service_account" or not inhalt.get("client_email"):
        raise Fehler("Die Datei ist kein Schlüssel eines Dienstkontos (Typ service_account erwartet).")
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    try:
        zugang = service_account.Credentials.from_service_account_info(inhalt, scopes=[bereich])
    except ValueError:
        raise Fehler("Der Schlüssel ist unvollständig. Neuen Schlüssel erstellen (01, Abschnitt 6.8).") from None
    return AuthorizedSession(zugang), inhalt["client_email"]


def _meldung(status: int, text: str) -> str:
    """HTTP-Fehler der Data API in eine Handlungsanweisung übersetzen."""
    t = text.lower()
    if status == 403 and ("has not been used" in t or "is disabled" in t or "service_disabled" in t):
        return "Die Google Analytics Data API ist im Cloud-Projekt nicht aktiviert (Schritt 3 der Einrichtung)."
    if status == 403:
        return ("Kein Zugriff auf die Property: Das Dienstkonto muss in GA4 unter Property-Zugriffsverwaltung als "
                "„Betrachter“ eingetragen sein (Schritt 6), und die Property-ID muss stimmen.")
    if status in (400, 404):
        return "Die Property-ID wird nicht erkannt. ga4_property in app/config/website.toml prüfen (Zahl, nicht G-…)."
    if status == 401:
        return "Anmeldung abgelehnt: Der Schlüssel wurde gelöscht oder ist ungültig. Neuen Schlüssel erstellen."
    if status == 429:
        return "Tageskontingent der Data API erschöpft. Morgen erneut versuchen."
    return f"Unerwartete Antwort der Data API (HTTP {status})."


def bericht(session, pid: str, anfrage: dict) -> dict:
    """Ein runReport-Aufruf. Wirft Fehler mit verständlicher Meldung."""
    import requests
    from google.auth.exceptions import GoogleAuthError
    try:
        r = session.post(API.format(pid=pid), json=anfrage, timeout=ZEITLIMIT_S)
    except GoogleAuthError:
        raise Fehler("Anmeldung bei Google gescheitert: Schlüssel gelöscht, deaktiviert oder ungültig.") from None
    except requests.RequestException as e:
        raise Fehler(f"Google ist nicht erreichbar ({type(e).__name__}). Netz des Servers prüfen.") from None
    if r.status_code != 200:
        raise Fehler(_meldung(r.status_code, r.text[:2000]))
    return r.json()


def _zahl(zeile: dict, i: int) -> int:
    try:
        return int(float(zeile["metricValues"][i]["value"]))
    except (KeyError, IndexError, ValueError, TypeError):
        return 0


def pruefen(pid: str, session) -> list[str]:
    """Verbindungstest: Summen der letzten 7 Tage und die gemessenen Ereignisse. Gibt die Ausgabezeilen zurück."""
    zeitraum = [{"startDate": "7daysAgo", "endDate": "today"}]
    summe = bericht(session, pid, {"dateRanges": zeitraum, "metrics": [
        {"name": "activeUsers"}, {"name": "sessions"}, {"name": "screenPageViews"}]})
    z = (summe.get("rows") or [{}])[0]
    zeilen = [f"Letzte 7 Tage (inkl. heute): {_zahl(z, 0)} Besucher, {_zahl(z, 1)} Sitzungen, {_zahl(z, 2)} Seitenaufrufe."]
    ereignisse = bericht(session, pid, {"dateRanges": zeitraum, "dimensions": [{"name": "eventName"}],
                                        "metrics": [{"name": "eventCount"}]})
    gezaehlt = {(r.get("dimensionValues") or [{}])[0].get("value", ""): _zahl(r, 0) for r in ereignisse.get("rows") or []}
    zeilen.append("Ereignisse: " + (", ".join(f"{k} {v}" for k, v in sorted(gezaehlt.items())) or "keine"))
    zeilen.append("Eigene Ereignisse (seit 0.32): " + ", ".join(
        f"{k} {'✓' if gezaehlt.get(k) else 'noch nicht erfasst'}" for k in EIGENE_EREIGNISSE))
    return zeilen


# --- Täglicher Abruf (seit 0.33) ---------------------------------------------------------------------------------

DATEI = Path("besucher") / "besucher.json"          # unter /import
ZEITRAEUME = (30, 90, 365)
FAELLIG_AB = time(5, 30)                             # nach dem Kontrolllauf 04:00; GA4 hat den Vortag dann weitgehend
NEUER_VERSUCH = timedelta(hours=1)
STUFE = {30: "date", 90: "isoYearIsoWeek", 365: "yearMonth"}    # Verlauf: Tage, Wochen, Monate (Release_21 §5)
SEITEN_RE = "^/(de/spiel|en/match|de/glossar|en/glossary)/.*"     # Seiten, bei denen die Herkunftsseite zählt


def messbeginn(konfig: Path | None = None, schluessel: str = "ga4_messbeginn") -> date | None:
    """Beginn der Messung mit GA4 (website.toml, ga4_messbeginn). Davor gibt es keine Werte – nie als 0 zählen.
    Mit schluessel="ga4_vergleich_ab" (seit 0.34): ab wann der Hinweis zur Messdauer verschwindet."""
    pfad = konfig or settings.CONFIG_DIR / "website.toml"
    try:
        return date.fromisoformat(str(tomllib.loads(Path(pfad).read_text(encoding="utf-8")).get(schluessel, "")))
    except (OSError, ValueError):
        return None


def zeitraum(n: int, bis: date) -> dict:
    """n Tage bis einschliesslich „bis“ und der gleich lange Zeitraum unmittelbar davor (Release_21 §5)."""
    von = bis - timedelta(days=n - 1)
    vor_bis = von - timedelta(days=1)
    return {"von": von.isoformat(), "bis": bis.isoformat(), "vor_von": (vor_bis - timedelta(days=n - 1)).isoformat(),
            "vor_bis": vor_bis.isoformat()}


def seitengruppe(pfad: str) -> str | None:
    """Pfad der Website → Gruppe der Tabelle „Beliebteste Seiten“ (Entwurf: Startseite, Spieltag, Spielseiten,
    Methodik, Glossar, Archiv). Andere Seiten (Kontakt, Impressum …) gehören zu keiner Gruppe."""
    p = (pfad or "").split("?")[0].lower()
    if re.fullmatch(r"/((de|en)/?)?", p):
        return "start"
    if re.fullmatch(r"/(de/spieltag|en/matchday)/[^/]+/?", p):
        return "spieltag"
    if re.fullmatch(r"/(de/spieltag|en/matchday)/[^/]+/[^/]+/\d+/?", p):
        return "archiv"
    if re.match(r"/(de/spiel|en/match)/[^/]+/", p):
        return "spiele"
    if re.fullmatch(r"/(de/methodik|en/methodology)/?", p):
        return "methodik"
    if re.fullmatch(r"/(de/glossar|en/glossary)/?", p):
        return "glossar"
    return None


def liga(pfad: str) -> str | None:
    """Liga (Adressteil, z. B. „bundesliga“) einer Spielseite, sonst None."""
    m = re.match(r"/(?:de/spiel|en/match)/([^/]+)/", (pfad or "").lower())
    return m.group(1) if m else None


def _zeilen(antwort: dict) -> list[tuple[dict, list[float]]]:
    """Antwort der Data API → [(Dimensionen nach Name, Messwerte)]. Mit zwei Zeiträumen steht deren Name (a/v) in der
    Dimension „dateRange“."""
    namen = [h.get("name") for h in antwort.get("dimensionHeaders") or []]
    out = []
    for r in antwort.get("rows") or []:
        dims = {n: (v.get("value") or "") for n, v in zip(namen, r.get("dimensionValues") or [])}
        werte = []
        for v in r.get("metricValues") or []:
            try:
                werte.append(float(v.get("value")))
            except (TypeError, ValueError):
                werte.append(0.0)
        out.append((dims, werte))
    return out


def _bereiche(z: dict, beide: bool) -> list[dict]:
    b = [{"startDate": z["von"], "endDate": z["bis"], "name": "a"}]
    return b + [{"startDate": z["vor_von"], "endDate": z["vor_bis"], "name": "v"}] if beide else b


def _abfrage(session, pid: str, z: dict, beide: bool, dims: list[str], mets: list[str], **mehr) -> list:
    anfrage = {"dateRanges": _bereiche(z, beide), "dimensions": [{"name": d} for d in dims],
               "metrics": [{"name": m} for m in mets], "limit": 10000, **mehr}
    return _zeilen(bericht(session, pid, anfrage))


def _buckets(stufe: str, von: date, bis: date) -> list[str]:
    """Alle Schlüssel des Verlaufs von „von“ bis „bis“ (GA4 lässt Zeilen mit 0 weg; diese Tage sind echte Nullen)."""
    keys, d = [], von
    while d <= bis:
        if stufe == "date":
            k = d.strftime("%Y%m%d")
        elif stufe == "isoYearIsoWeek":
            j, w, _ = d.isocalendar()
            k = f"{j}{w:02d}"
        else:
            k = d.strftime("%Y%m")
        if not keys or keys[-1] != k:
            keys.append(k)
        d += timedelta(days=1)
    return keys


def abrufen(session, pid: str, heute: date, beginn: date | None) -> dict:
    """Alle Werte für das Dashboard (drei Zeiträume). Wirft Fehler bei Problemen mit GA4."""
    bis = heute - timedelta(days=1)
    out: dict = {"bis": bis.isoformat(), "messbeginn": beginn.isoformat() if beginn else None, "zeitraeume": {}}
    for n in ZEITRAEUME:
        z = zeitraum(n, bis)
        r: dict = dict(z)
        summen = {"a": {}, "v": {}}
        for dims, w in _abfrage(session, pid, z, True, [], ["activeUsers", "sessions", "screenPageViews",
                                                           "userEngagementDuration", "engagedSessions"]):
            summen[dims.get("dateRange", "a")] = dict(zip(("besucher", "sitzungen", "seitenaufrufe", "interaktion_s",
                                                         "interaktive_sitzungen"), w))
        for dims, w in _abfrage(session, pid, z, True, ["newVsReturning"], ["activeUsers"]):
            if dims.get("newVsReturning") == "returning":
                summen[dims.get("dateRange", "a")]["wiederkehrende"] = w[0]
        filt = {"dimensionFilter": {"filter": {"fieldName": "eventName", "inListFilter": {
            "values": ["contact_form_success", "methodik_read_half"]}}}}
        for dims, w in _abfrage(session, pid, z, True, ["eventName"], ["eventCount"], **filt):
            summen[dims.get("dateRange", "a")][dims["eventName"]] = w[0]
        r["summen"] = summen
        r["herkunft"] = {d["sessionDefaultChannelGroup"]: w[0] for d, w in
                         _abfrage(session, pid, z, False, ["sessionDefaultChannelGroup"], ["sessions"])}
        r["geraete"] = {d["deviceCategory"]: w[0] for d, w in
                        _abfrage(session, pid, z, False, ["deviceCategory"], ["activeUsers"])}
        r["laender"] = sorted(([d["countryId"], d["country"], w[0]] for d, w in
                               _abfrage(session, pid, z, False, ["countryId", "country"], ["activeUsers"])),
                              key=lambda x: (-x[2], x[1]))
        sprachen: dict = {}
        for d, w in _abfrage(session, pid, z, False, ["languageCode"], ["activeUsers"]):
            k = (d["languageCode"] or "")[:2].lower()
            k = k if k in ("de", "en") else "sonstige"
            sprachen[k] = sprachen.get(k, 0) + w[0]
        r["sprachen"] = sprachen
        seiten: dict = {}
        ligen: dict = {}
        for d, w in _abfrage(session, pid, z, False, ["pagePath"], ["screenPageViews", "userEngagementDuration"]):
            g = seitengruppe(d["pagePath"])
            if g:
                alt = seiten.get(g, [0, 0])
                seiten[g] = [alt[0] + w[0], alt[1] + w[1]]
            lg = liga(d["pagePath"])
            if lg:
                ligen[lg] = ligen.get(lg, 0) + w[0]
        r["seiten"], r["ligen"] = seiten, ligen
        vom_spieltag = aus_methodik = 0.0
        filt = {"dimensionFilter": {"filter": {"fieldName": "pagePath", "stringFilter": {
            "matchType": "FULL_REGEXP", "value": SEITEN_RE}}}}
        for d, w in _abfrage(session, pid, z, False, ["pagePath", "pageReferrer"], ["screenPageViews"], **filt):
            g, ref = seitengruppe(d["pagePath"]), d.get("pageReferrer", "").lower()
            if g == "spiele" and ("/de/spieltag/" in ref or "/en/matchday/" in ref):
                vom_spieltag += w[0]
            if g == "glossar" and ("/de/methodik/" in ref or "/en/methodology/" in ref):
                aus_methodik += w[0]
        r["nutzung"] = {"spiele_vom_spieltag": vom_spieltag, "glossar_aus_methodik": aus_methodik}
        stufe = STUFE[n]
        start = max(date.fromisoformat(z["von"]), beginn) if beginn else date.fromisoformat(z["von"])
        werte = {d[stufe]: w[0] for d, w in _abfrage(session, pid, z, False, [stufe], ["activeUsers"])}
        r["verlauf"] = {"stufe": stufe, "punkte": [[k, werte.get(k, 0.0)] for k in _buckets(stufe, start, bis)]
                        if start <= bis else []}
        out["zeitraeume"][str(n)] = r
    return out


def faellig(stand: dict, jetzt: datetime) -> bool:
    """Einmal am Tag ab 05:30; nach einem Fehlversuch frühestens eine Stunde später erneut."""
    if jetzt.time() < FAELLIG_AB or stand.get("tag") == jetzt.date().isoformat():
        return False
    versuch = stand.get("versuch")
    try:
        return not versuch or jetzt - datetime.fromisoformat(versuch) >= NEUER_VERSUCH
    except ValueError:
        return True


def aktualisieren(base: Path, jetzt: datetime, env=None, sitzung_bauen=None, erzwingen: bool = False) -> bool:
    """Vom Import-Dienst jede Minute aufgerufen (erzwingen: von Hand, ohne Zeitplan). Gibt zurück, ob neue Werte
    geschrieben wurden. Wirft nie."""
    from . import alarme
    pfad = Path(base) / DATEI
    try:
        alt = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        alt = {}
    if not erzwingen and not faellig(alt, jetzt):
        return False
    pid = property_id()
    try:
        if not pid:
            raise Fehler("ga4_property fehlt in app/config/website.toml.")
        session, _ = (sitzung_bauen or sitzung)(schluessel_pfad(env))
        neu = abrufen(session, pid, jetzt.date(), messbeginn())
    except Exception as e:  # noqa: BLE001 - der Import-Dienst darf nie stehen bleiben
        text = str(e) if isinstance(e, Fehler) else f"Unerwarteter Fehler ({type(e).__name__})"
        alarme.speichern(pfad, {**alt, "versuch": jetzt.isoformat(timespec="seconds"), "fehler": text})
        print(f"Besuchermonitoring: Abruf gescheitert – {text}", flush=True)
        return False
    alarme.speichern(pfad, {"tag": jetzt.date().isoformat(), "zeit": jetzt.isoformat(timespec="seconds"),
                            "property": pid, **neu, "versuch": None, "fehler": None})
    print(f"Besuchermonitoring: Werte bis {neu['bis']} gespeichert", flush=True)
    return True


_PROZESS: dict = {"p": None, "start": None}      # laufender Abruf und Zeit seines Starts (seit 0.47)


def _stand(base: Path) -> dict:
    try:
        return json.loads((Path(base) / DATEI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def starten(base: Path, jetzt: datetime, popen=None, env=None) -> bool:
    """Seit 0.47 (Code-Prüfung Paket 2, Befund 8): vom Import-Dienst jede Minute aufgerufen; ist der Abruf fällig,
    läuft er als eigener Prozess (python -m betrieb.besucher taeglich), wie Prognose-Controlling und SEO-Agent. Vorher
    lief er in der Minutenschleife des Dienstes mit (rund 33 Anfragen mit je 30 s Zeitlimit) und konnte ihn bei einem
    langsamen GA4 bis etwa eine Viertelstunde aufhalten. Nie doppelt; nach einem Start frühestens nach einer Stunde
    erneut (auch wenn der Prozess hart beendet wurde und keinen Fehler schreiben konnte). SI_BESUCHER=0 schaltet ab."""
    env = os.environ if env is None else env
    if (env.get("SI_BESUCHER") or "1").strip() == "0":
        return False
    p = _PROZESS["p"]
    if p is not None and p.poll() is None:            # läuft noch; poll() holt einen beendeten Prozess ab
        return False
    _PROZESS["p"] = None
    if _PROZESS["start"] is not None and jetzt - _PROZESS["start"] < NEUER_VERSUCH:
        return False
    if not faellig(_stand(base), jetzt):
        return False
    _PROZESS["start"] = jetzt
    _PROZESS["p"] = (popen or subprocess.Popen)(
        [sys.executable, "-m", "betrieb.besucher", "taeglich"], cwd=str(Path(__file__).resolve().parents[1]),
        env={**os.environ, "SI_IMPORT_DIR": str(base)})
    return True


def main(argv: list[str]) -> int:
    if argv[:1] == ["taeglich"]:                      # seit 0.47: vom Import-Dienst gestartet (starten), nach Zeitplan
        from zoneinfo import ZoneInfo

        from importer.einstellungen import IMPORT_DIR
        jetzt = datetime.now(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None, microsecond=0)
        return 0 if aktualisieren(Path(os.environ.get("SI_IMPORT_DIR") or IMPORT_DIR), jetzt) else 1
    if argv[:1] == ["abrufen"]:                       # von Hand: sofort abrufen (z. B. nach dem Einspielen)
        from zoneinfo import ZoneInfo

        from importer.einstellungen import IMPORT_DIR
        jetzt = datetime.now(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None, microsecond=0)
        ok = aktualisieren(Path(IMPORT_DIR), jetzt, erzwingen=True)
        try:
            stand = json.loads((Path(IMPORT_DIR) / DATEI).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            stand = {}
        print(f"Abruf in Ordnung: Werte bis {stand.get('bis')}." if ok else f"FEHLER: {stand.get('fehler') or 'kein Abruf'}")
        return 0 if ok else 1
    if argv[:1] != ["pruefen"]:
        print("Aufruf: python -m betrieb.besucher pruefen | abrufen | taeglich")
        return 2
    pid = property_id()
    if not pid:
        print("FEHLER: ga4_property fehlt in app/config/website.toml.")
        return 1
    try:
        session, konto = sitzung(schluessel_pfad())
        zeilen = pruefen(pid, session)
    except Fehler as e:
        print(f"FEHLER: {e}")
        return 1
    print(f"GA4-Zugriff in Ordnung: Property {pid}, Dienstkonto {konto}.")
    for z in zeilen:
        print("  " + z)
    print("Hinweis: GA4 meldet neue Werte mit einigen Stunden Verzögerung; die Echtzeit-Ansicht in GA4 ist schneller.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
