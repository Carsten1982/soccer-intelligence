"""Google-Schnittstellen des SEO-Agenten (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 3.2–3.4).

- **Search Console API** (Suchleistung je Tag, Seite und Suchbegriff; eingereichte Sitemaps). Daten kommen mit 2–3
  Tagen Verzögerung; seltene Suchbegriffe lässt Google aus Datenschutzgründen weg.
- **URL Inspection API** (Indexierungsstatus einer Adresse): 2'000 Abfragen je Tag und Property, 600 je Minute.
- **PageSpeed Insights API** (Lighthouse: Leistung, SEO, Barrierefreiheit, Best Practices; Labormesswerte; INP nur
  aus Felddaten, die es bei wenig Besuchen nicht gibt).

Zugang: das Dienstkonto `ga4-leser` (gleicher Schlüssel wie das Besuchermonitoring, nur lesender Bereich
`webmasters.readonly`) als Nutzer der Search-Console-Property; für PageSpeed ein API-Schlüssel nur in `.env`
(`SI_PAGESPEED_KEY`). Der Schlüssel geht im Kopf der Anfrage mit (`X-goog-api-key`), nie in der Adresse, und
erscheint in keiner Meldung. Einrichtung: docs/01_Technisches_Setup.md, Abschnitt 6.10.
"""

from __future__ import annotations

import os
from datetime import date
from urllib.parse import quote

BEREICH = "https://www.googleapis.com/auth/webmasters.readonly"
GSC = "https://searchconsole.googleapis.com/webmasters/v3/sites/{site}"
INSPEKTION = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"
PSI = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
PSI_VAR = "SI_PAGESPEED_KEY"
ZEITLIMIT_S = 60
ANLEITUNG = "01, Abschnitt 6.10"


class Fehler(Exception):
    """Verständliche Meldung für Carsten (ohne Schlüssel, ohne Token)."""


class Kontingent(Fehler):
    """Tageskontingent erschöpft: Lauf geordnet beenden, am nächsten Termin weiter."""


def sitzung(env=None):
    """Angemeldete Sitzung mit dem Dienstkonto (gleiche Prüfungen der Schlüsseldatei wie das Besuchermonitoring)."""
    from betrieb import besucher
    try:
        s, konto = besucher.sitzung(besucher.schluessel_pfad(env), BEREICH)
    except besucher.Fehler as e:
        raise Fehler(str(e)) from None
    return s, konto


def _meldung(dienst: str, status: int, text: str) -> Fehler:
    """HTTP-Fehler in eine Handlungsanweisung übersetzen."""
    t = text.lower()
    if status == 429 or "quota" in t or "rate limit" in t or "ratelimitexceeded" in t:
        return Kontingent(f"{dienst}: Kontingent erschöpft – es geht am nächsten Termin weiter.")
    if status == 403 and ("has not been used" in t or "is disabled" in t or "service_disabled" in t):
        api = "PageSpeed Insights API" if dienst == "PageSpeed" else "Google Search Console API"
        return Fehler(f"{dienst}: Die {api} ist im Cloud-Projekt nicht aktiviert ({ANLEITUNG}).")
    if dienst == "PageSpeed":
        if "api key not valid" in t or "api_key_invalid" in t:
            return Fehler(f"PageSpeed: Der Schlüssel ist ungültig. Neuen Schlüssel erstellen ({ANLEITUNG}).")
        if status == 403 and ("blocked" in t or "api_key_service_blocked" in t):
            return Fehler(f"PageSpeed: Der Schlüssel ist für die PageSpeed Insights API nicht freigegeben "
                          f"(API-Einschränkungen des Schlüssels, {ANLEITUNG}).")
        if status in (400, 500) and ("lighthouse" in t or "failed_document_request" in t or "errored_document" in t):
            return Fehler("PageSpeed: Google konnte die Seite für die Messung nicht laden.")
    else:
        if status == 403:
            return Fehler(f"{dienst}: Kein Zugriff auf die Property. Das Dienstkonto muss in der Search Console unter "
                          f"Einstellungen → Nutzer und Berechtigungen eingetragen sein ({ANLEITUNG}).")
        if status == 404:
            return Fehler(f"{dienst}: Property unbekannt – search_console_property in app/config/seo.toml prüfen.")
    if status == 401:
        return Fehler(f"{dienst}: Anmeldung abgelehnt (Schlüssel gelöscht oder ungültig).")
    return Fehler(f"{dienst}: Unerwartete Antwort (HTTP {status}).")


def _senden(dienst: str, aufruf):
    """Eine Anfrage; Netzfehler ohne Adresse melden (die Adresse könnte bei anderen APIs Schlüssel enthalten)."""
    import requests
    from google.auth.exceptions import GoogleAuthError
    try:
        r = aufruf()
    except GoogleAuthError:
        raise Fehler(f"{dienst}: Anmeldung bei Google gescheitert (Schlüssel gelöscht, deaktiviert oder ungültig).") from None
    except requests.Timeout:
        raise Fehler(f"{dienst}: Zeitüberschreitung.") from None
    except requests.RequestException as e:
        raise Fehler(f"{dienst}: Google ist nicht erreichbar ({type(e).__name__}).") from None
    if r.status_code != 200:
        raise _meldung(dienst, r.status_code, r.text[:3000])
    try:
        return r.json()
    except ValueError:
        raise Fehler(f"{dienst}: Antwort ist kein JSON.") from None


# --- Search Console ---------------------------------------------------------------------------------------------

def properties(s) -> list[dict]:
    """Alle Properties, die das Dienstkonto sieht (für die Zugriffsprüfung)."""
    j = _senden("Search Console", lambda: s.get("https://searchconsole.googleapis.com/webmasters/v3/sites",
                                                  timeout=ZEITLIMIT_S))
    return [{"site": e.get("siteUrl"), "recht": e.get("permissionLevel")} for e in j.get("siteEntry") or []]


def suchanalyse(s, site: str, von: date, bis: date, dimensionen: list[str], zeilen_max: int = 25000) -> list[dict]:
    """Search Analytics: alle Zeilen (seitenweise). → [{keys…, clicks, impressions, ctr, position}]"""
    url = GSC.format(site=quote(site, safe="")) + "/searchAnalytics/query"
    out, start = [], 0
    while True:
        anfrage = {"startDate": von.isoformat(), "endDate": bis.isoformat(), "dimensions": dimensionen,
                   "rowLimit": zeilen_max, "startRow": start}
        j = _senden("Search Console", lambda a=anfrage: s.post(url, json=a, timeout=ZEITLIMIT_S))
        zeilen = j.get("rows") or []
        for z in zeilen:
            eintrag = dict(zip(dimensionen, z.get("keys") or [], strict=False))
            eintrag.update({k: float(z.get(k) or 0) for k in ("clicks", "impressions", "ctr", "position")})
            out.append(eintrag)
        if len(zeilen) < zeilen_max:
            return out
        start += zeilen_max


def sitemaps(s, site: str) -> list[dict]:
    """Eingereichte Sitemaps mit Fehlern und Warnungen, wie Google sie zuletzt verarbeitet hat."""
    url = GSC.format(site=quote(site, safe="")) + "/sitemaps"
    j = _senden("Search Console", lambda: s.get(url, timeout=ZEITLIMIT_S))
    out = []
    for e in j.get("sitemap") or []:
        eingereicht = sum(int(c.get("submitted") or 0) for c in e.get("contents") or [])
        out.append({"pfad": e.get("path"), "fehler": int(e.get("errors") or 0), "warnungen": int(e.get("warnings") or 0),
                    "geladen": e.get("lastDownloaded"), "ausstehend": bool(e.get("isPending")),
                    "eingereicht": eingereicht})
    return out


# --- URL Inspection ---------------------------------------------------------------------------------------------

# Antworttexte von Google (languageCode en-US) → Deutsch (Begriffe wie im Bericht „Seiten“ der Search Console)
ABDECKUNG = {
    "submitted and indexed": "Eingereicht und indexiert",
    "indexed, not submitted in sitemap": "Indexiert, nicht in der Sitemap eingereicht",
    "indexed, though blocked by robots.txt": "Indexiert, obwohl durch robots.txt blockiert",
    "crawled - currently not indexed": "Gecrawlt – zurzeit nicht indexiert",
    "discovered - currently not indexed": "Gefunden – zurzeit nicht indexiert",
    "url is unknown to google": "Google unbekannt",
    "excluded by ‘noindex’ tag": "Durch „noindex“ ausgeschlossen",
    "excluded by 'noindex' tag": "Durch „noindex“ ausgeschlossen",
    "blocked by robots.txt": "Durch robots.txt blockiert",
    "page with redirect": "Seite mit Weiterleitung",
    "not found (404)": "Nicht gefunden (404)",
    "server error (5xx)": "Serverfehler (5xx)",
    "soft 404": "Soft 404",
    "duplicate without user-selected canonical": "Duplikat ohne vom Nutzer festgelegte kanonische Seite",
    "duplicate, google chose different canonical than user": "Duplikat – Google hat eine andere kanonische Seite gewählt",
    "alternate page with proper canonical tag": "Alternative Seite mit richtigem kanonischen Tag",
    "blocked due to unauthorized request (401)": "Blockiert wegen nicht autorisierter Anfrage (401)",
    "blocked due to access forbidden (403)": "Blockiert wegen verbotenem Zugriff (403)",
    "redirect error": "Weiterleitungsfehler",
}


def abdeckung_deutsch(text: str | None) -> str:
    if not text:
        return "ohne Angabe"
    return ABDECKUNG.get(text.strip().lower(), text.strip())


def inspizieren(s, site: str, url: str, sprache: str = "en-US") -> dict:
    """Indexierungsstatus einer Adresse. Wirft Kontingent bei erschöpftem Tageskontingent."""
    anfrage = {"inspectionUrl": url, "siteUrl": site, "languageCode": sprache}
    j = _senden("URL-Prüfung", lambda: s.post(INSPEKTION, json=anfrage, timeout=ZEITLIMIT_S))
    ergebnis = j.get("inspectionResult") or {}
    r = ergebnis.get("indexStatusResult") or {}
    return {"verdict": r.get("verdict"), "abdeckung": r.get("coverageState"), "indexierung": r.get("indexingState"),
            "abruf": r.get("pageFetchState"), "robots": r.get("robotsTxtState"),
            "google_canonical": r.get("googleCanonical"), "eigener_canonical": r.get("userCanonical"),
            "letzter_crawl": r.get("lastCrawlTime"), "rich": rich_results(ergebnis.get("richResultsResult"))}


def rich_results(r: dict | None) -> dict | None:
    """Seit 0.43: Ergebnis der Rich-Results-Prüfung aus derselben Antwort der URL-Prüfung (kein zusätzlicher Aufruf).
    → {verdict, typen, fehler, warnungen} oder None, wenn Google nichts dazu meldet."""
    if not r:
        return None
    typen, fehler, warnungen = [], [], []
    for d in r.get("detectedItems") or []:
        typ = d.get("richResultType") or "?"
        typen.append(typ)
        for item in d.get("items") or []:
            for i in item.get("issues") or []:
                text = f"{typ}: {i.get('issueMessage') or 'ohne Angabe'}"
                (fehler if i.get("severity") == "ERROR" else warnungen).append(text)
    return {"verdict": r.get("verdict"), "typen": typen, "fehler": fehler, "warnungen": warnungen}


# --- PageSpeed Insights ----------------------------------------------------------------------------------------

def psi_schluessel(env=None) -> str:
    env = os.environ if env is None else env
    return (env.get(PSI_VAR) or "").strip()


MOBIL_AUDITS = ("viewport", "font-size", "tap-targets")


def messen(url: str, strategie: str, schluessel: str, holen=None, zeitlimit: float = 90) -> dict:
    """Eine Messung (mobil oder Desktop). → Werte 0–100 je Kategorie, Labormesswerte, INP aus Felddaten (falls da)."""
    if not schluessel:
        raise Fehler(f"PageSpeed: Schlüssel fehlt – {PSI_VAR} in .env eintragen ({ANLEITUNG}).")
    import requests
    parameter = [("url", url), ("strategy", strategie), ("locale", "de")] + [
        ("category", c) for c in ("performance", "seo", "accessibility", "best-practices")]
    holen = holen or (lambda: requests.get(PSI, params=parameter, headers={"X-goog-api-key": schluessel},
                                           timeout=zeitlimit))
    j = _senden("PageSpeed", holen)
    lh = j.get("lighthouseResult") or {}
    kat = lh.get("categories") or {}
    audits = lh.get("audits") or {}

    def punkte(name):
        wert = (kat.get(name) or {}).get("score")
        return None if wert is None else round(float(wert) * 100)

    def zahl(name):
        wert = (audits.get(name) or {}).get("numericValue")
        return None if wert is None else float(wert)

    mobil = [audits[a].get("title") or a for a in MOBIL_AUDITS
             if a in audits and audits[a].get("score") is not None and float(audits[a]["score"]) < 1]
    feld = j.get("loadingExperience") or {}
    inp = ((feld.get("metrics") or {}).get("INTERACTION_TO_NEXT_PAINT") or {}).get("percentile")
    return {"leistung": punkte("performance"), "seo": punkte("seo"), "barrierefreiheit": punkte("accessibility"),
            "praxis": punkte("best-practices"), "lcp_ms": zahl("largest-contentful-paint"),
            "cls": zahl("cumulative-layout-shift"), "tbt_ms": zahl("total-blocking-time"),
            "inp_ms": float(inp) if inp is not None and not feld.get("origin_fallback") else None,
            "viewport_ok": None if "viewport" not in audits else (audits["viewport"].get("score") == 1),
            "mobil_befund": "; ".join(mobil)}
