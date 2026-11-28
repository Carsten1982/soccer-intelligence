"""Besuchermonitoring: Zugriff auf Google Analytics 4 über die GA4 Data API (seit 0.32; docs/08_Website.md, Abschnitt 13).

Teil 1 (0.32) enthält nur den Verbindungstest. Der tägliche Abruf und das Dashboard folgen mit Teil 2.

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
import sys
import tomllib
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


def sitzung(pfad: Path):
    """Angemeldete HTTP-Sitzung für die Data API. Prüft die Schlüsseldatei, bevor Google gefragt wird."""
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
        zugang = service_account.Credentials.from_service_account_info(inhalt, scopes=[BEREICH])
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


def main(argv: list[str]) -> int:
    if argv[:1] != ["pruefen"]:
        print("Aufruf: python -m betrieb.besucher pruefen")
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
