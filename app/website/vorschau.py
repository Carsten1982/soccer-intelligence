"""Vorschau der Website unter https://soccer-intelligence.com/vorschau (Konzept 08, Abschnitte 3, 4 und 6; seit 0.21
Adressen /de/ und /en/ nach adressen.py, Sitemap und robots.txt nach sitemap.py).

Kleiner Webserver aus der Python-Standardbibliothek. Er erzeugt jede Seite beim Aufruf neu – nötig für die
Zeitreise (?datum=2026-10-03 oder ?datum=2026-10-03T16:00). Die Daten bleiben im Speicher, bis sich eine Datei
ändert. Zugang nur über Traefik mit Passwortabfrage (Container soccer-vorschau, docker-compose.yml); der Dienst
liest data/ und import/ nur.

Start im Container:   python -m website.vorschau
"""

from __future__ import annotations

import json
import mimetypes
import sys
import threading
import traceback
from collections import OrderedDict
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

from core import settings
from core.files import file_key

from . import adressen as AD
from . import einstellungen as W
from . import kontakt as KT
from . import lastmod as LM
from . import methodik as MT
from . import seo
from . import seoagent as SA
from . import showcase as SC
from . import sitemap as SM
from .daten import Daten, zeitreise
from .seiten import Kontext, archiv_html, cookie_html, fehlt_html, hinweis_html, inhalt_html, spiel_html, spieltag_html, start_html
from .spiel import spiel_daten
from .spieltag import archiv_daten, spieltag_daten
from .start import start_daten

KT_MAX_BYTES = 20_000             # Kontaktformular: grösste Anfrage (5'000 Zeichen Nachricht plus Felder)

DATEN = Daten()


def _csp(ga4: str) -> str:
    """Sicherheitsrichtlinie. Seit 0.28 mit Google Analytics (nur öffentliche Website mit Mess-ID): genau die Adressen,
    die Google für GA4 nennt (Skript, Messung, Pixel). Geladen wird trotzdem erst nach Zustimmung (site.js)."""
    google_skript = " https://*.googletagmanager.com" if ga4 else ""
    google_bild = " https://*.google-analytics.com https://*.googletagmanager.com" if ga4 else ""
    google_verbindung = (" https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com"
                         if ga4 else "")
    return (f"default-src 'self'; script-src 'self'{google_skript}; style-src 'self'; font-src 'self'; "
            f"img-src 'self' data:{google_bild}; connect-src 'self'{google_verbindung}; base-uri 'none'; "
            "form-action 'self'; frame-ancestors 'none'")


SICHERHEIT = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": _csp(W.GA4_ID),
    # seit 0.24 (Frontend-Review 19): Browser-Funktionen, die die Seite nie braucht, ausdrücklich abschalten
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
}
WURZEL = W.STATISCH / "wurzel"                  # Icons und og-image (im Livebetrieb im Hauptverzeichnis der Domain)
WURZEL_DATEIEN = {"favicon.ico": "image/x-icon", "favicon.svg": "image/svg+xml", "favicon-64.png": "image/png",
                  "apple-touch-icon.png": "image/png", "og-image.png": "image/png",
                  # seit 0.24: Icons des Web-App-Manifests (aus favicon.svg abgeleitet, Entscheid Carsten 24.11.2026)
                  "icon-192.png": "image/png", "icon-512.png": "image/png", "icon-maskable-512.png": "image/png"}
THEME_FARBE = "#0B3D2E"                         # Markengrün (--gruen), auch <meta name="theme-color">
HINTERGRUND = "#F4F7F2"                         # Seitenhintergrund (--bg)
SEITE_CACHE = "public, max-age=300"             # Browser 5 Minuten (Beschluss 19.11.2026); Vorschau ohne Cache
DATENSEITEN = ("start", "spieltag", "archiv", "spiel")
# Bilder aus website-bilder/ (nur auf dem Server, nie in Git): Foto der Startseite, seit 0.30 Foto und Linkvorschau
# des Showcase. Andere Dateinamen gibt es nicht (404).
BILDER = {W.FOTO: "image/jpeg", SC.FOTO: "image/webp", **{b: "image/jpeg" for b in SC.VORSCHAU_BILD.values()}}


class Antwort:
    def __init__(self, status: int, inhalt: bytes = b"", typ: str = "text/html; charset=utf-8", **kopf):
        self.status, self.inhalt, self.kopf = status, inhalt, {"Content-Type": typ, **kopf}
        self.cookies: list[str] = []          # seit 0.28: je Eintrag eine Kopfzeile Set-Cookie


def cookie_wahl(kopfzeile: str | None) -> str:
    """Gespeicherte Cookie-Wahl aus der Kopfzeile Cookie: „zugestimmt“, „abgelehnt“ oder leer (seit 0.28)."""
    try:
        c = SimpleCookie(kopfzeile or "")
    except CookieError:
        return ""
    wert = c[W.COOKIE_WAHL].value if W.COOKIE_WAHL in c else ""
    return wert if wert in ("zugestimmt", "abgelehnt") else ""


def _ga_cookies(kopfzeile: str | None) -> list[str]:
    """Namen der Analyse-Cookies (_ga, _ga_*) aus der Kopfzeile Cookie – zum Löschen beim Ablehnen."""
    namen = [t.split("=", 1)[0].strip() for t in (kopfzeile or "").split(";")]
    return sorted({n for n in namen if n == "_ga" or n.startswith("_ga_")})


def _html(status: int, text: str, vorschau: bool | None = None) -> Antwort:
    vorschau = W.VORSCHAU if vorschau is None else vorschau
    cache = "no-store" if vorschau or status >= 400 else SEITE_CACHE
    return Antwort(status, text.encode("utf-8"), **{"Cache-Control": cache})


def _json(daten: dict) -> Antwort:
    inhalt = json.dumps(daten, ensure_ascii=False, indent=1).encode("utf-8")
    return Antwort(200, inhalt, "application/json; charset=utf-8", **{"Cache-Control": "no-store"})


def _weiter(ziel: str, status: int, query: str = "") -> Antwort:
    """Weiterleitung in einem Schritt (301 dauerhaft, 302 vorübergehend); die Zeitreise (?datum=) bleibt erhalten."""
    return Antwort(status, b"", **{"Location": ziel + (f"?{query}" if query else ""), "Cache-Control": "no-store"})


def _datei(rest: str) -> Antwort:
    """Dateien aus statisch/ – nur von dort, keine Pfade nach oben. CSS und JS tragen eine Versionsnummer (?v=), darum
    30 Tage im Browser (Beschluss 19.11.2026)."""
    ziel = (W.STATISCH / rest).resolve()
    if W.STATISCH.resolve() not in ziel.parents or not ziel.is_file():
        return Antwort(404, b"nicht gefunden", "text/plain; charset=utf-8")
    typ = {".woff2": "font/woff2", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
           ".txt": "text/plain; charset=utf-8"}.get(ziel.suffix, mimetypes.guess_type(ziel.name)[0] or "application/octet-stream")
    return Antwort(200, ziel.read_bytes(), typ, **{"Cache-Control": "public, max-age=2592000"})


def _wurzel(name: str) -> Antwort:
    datei = WURZEL / name
    if not datei.is_file():
        return Antwort(404, b"nicht gefunden", "text/plain; charset=utf-8")
    return Antwort(200, datei.read_bytes(), WURZEL_DATEIEN[name], **{"Cache-Control": "public, max-age=2592000"})


class Seitenspeicher:
    """Fertige Seiten (nur Status 200) für kurze Zeit. Bei gleichzeitigen Aufrufen derselben neuen Seite rechnet nur
    einer; die anderen warten kurz und bekommen dasselbe Ergebnis.

    Seit 0.47 (Code-Prüfung Paket 2, Befund 9): eine Sperre je Schlüssel statt einer für alle Seiten – eine langsame
    Seite hält keine anderen mehr auf (höchstens GLEICHZEITIG Rechnungen zugleich). Ist der Speicher voll, fallen die am längsten nicht genutzten Seiten weg
    (vorher wurde er ganz geleert, auch die oft besuchten Seiten)."""
    MAX_EINTRAEGE = 500                                  # rund 10 MB bei ≈ 20 KB je Seite
    GLEICHZEITIG = 4                                     # höchstens so viele Rechnungen zugleich (1 vCPU, Speicher)

    def __init__(self) -> None:
        self._seiten: OrderedDict = OrderedDict()
        self._plaetze = threading.BoundedSemaphore(self.GLEICHZEITIG)
        self._sperre = threading.Lock()                  # schützt die beiden Wörterbücher (nur kurz gehalten)
        self._rechnend: dict = {}                        # Schlüssel → Sperre der laufenden Rechnung

    def holen(self, schluessel, rechnen) -> Antwort:
        with self._sperre:
            a = self._seiten.get(schluessel)
            if a is not None:
                self._seiten.move_to_end(schluessel)
                return a
            sperre = self._rechnend.setdefault(schluessel, threading.Lock())
        with sperre:
            with self._sperre:
                a = self._seiten.get(schluessel)
            if a is not None:                            # ein anderer Aufruf hat die Seite inzwischen gerechnet
                return a
            try:
                with self._plaetze:
                    a = rechnen()
            except BaseException:
                self._fertig(schluessel, sperre, None)
                raise
            self._fertig(schluessel, sperre, a)
            return a

    def _fertig(self, schluessel, sperre, a: Antwort | None) -> None:
        """Ergebnis ablegen (nur Status 200) und die Sperre der Rechnung freigeben – in einem Schritt, damit ein neuer
        Aufruf entweder die fertige Seite findet oder selbst rechnet, nie dazwischen."""
        with self._sperre:
            if a is not None and a.status == 200:
                self._seiten[schluessel] = a
                while len(self._seiten) > self.MAX_EINTRAEGE:
                    self._seiten.popitem(last=False)
            if self._rechnend.get(schluessel) is sperre:
                del self._rechnend[schluessel]

    def leeren(self) -> None:
        with self._sperre:
            self._seiten.clear()


SEITEN = Seitenspeicher()
# Seit 0.40.1: eigener Speicher für die Sitemap, damit ihre Rechnung keine Seite aufhält (eigene Sperre)
SITEMAPS = Seitenspeicher()


def _manifest(prefix: str) -> Antwort:
    """Web-App-Manifest (seit 0.24, Frontend-Review Punkt 10; Entscheid Carsten 24.11.2026): „Zum Home-Bildschirm“
    mit Icon und Namen. display „browser“ statt „standalone“, damit der Zurück-Knopf des Browsers bleibt."""
    daten = {"name": "Soccer Intelligence", "short_name": "Soccer Intel", "lang": "de",
             "start_url": f"{prefix}/", "scope": f"{prefix}/", "display": "browser",
             "theme_color": THEME_FARBE, "background_color": HINTERGRUND,
             "icons": [{"src": f"{prefix}/icon-192.png", "sizes": "192x192", "type": "image/png"},
                       {"src": f"{prefix}/icon-512.png", "sizes": "512x512", "type": "image/png"},
                       {"src": f"{prefix}/icon-maskable-512.png", "sizes": "512x512", "type": "image/png",
                        "purpose": "maskable"}]}
    return Antwort(200, json.dumps(daten, ensure_ascii=False).encode("utf-8"), "application/manifest+json",
                   **{"Cache-Control": "public, max-age=86400"})


def beantworten(pfad: str, query: str, daten: Daten = DATEN, cookies: str | None = None,
                sprachen: str | None = None) -> Antwort:
    """Antwort für einen Aufruf (ohne Netzwerk testbar)."""
    prefix = W.PREFIX.rstrip("/")
    if pfad == f"{prefix}/_gesund":
        return Antwort(200, b"ok", "text/plain; charset=utf-8")
    if pfad != prefix and not pfad.startswith(prefix + "/"):
        return Antwort(404, b"nicht gefunden", "text/plain; charset=utf-8")
    rest = pfad[len(prefix):] or "/"
    if rest.startswith("/statisch/"):
        return _datei(rest[len("/statisch/"):])
    if rest.lstrip("/") in WURZEL_DATEIEN:
        return _wurzel(rest.lstrip("/"))
    if rest == "/manifest.webmanifest":
        return _manifest(prefix)
    if rest == "/robots.txt":
        return Antwort(200, SM.robots().encode("utf-8"), "text/plain; charset=utf-8", **{"Cache-Control": "public, max-age=3600"})
    if rest == "/sitemap.xml" or rest.startswith("/sitemaps/"):
        return _sitemap(rest, daten)
    bild = BILDER.get(rest.removeprefix("/bilder/")) if rest.startswith("/bilder/") else None
    if bild:                                                # Fotos nur vom Server (Q6; seit 0.30 auch Showcase)
        foto = W.BILDER / rest.removeprefix("/bilder/")
        if not foto.is_file():
            return Antwort(404, b"nicht gefunden", "text/plain; charset=utf-8")
        return Antwort(200, foto.read_bytes(), bild, **{"Cache-Control": "public, max-age=3600"})

    werte = parse_qs(query)
    # Zeitreise (?datum=) nur in der Vorschau; die öffentliche Website zeigt immer den echten Stand (seit 0.27, Livegang)
    datum = ((werte.get("datum") or [None])[0] or None) if W.VORSCHAU else None
    echt = daten.zeitpunkt()
    zp, ungueltig = zeitreise(datum, echt)
    k = Kontext(datum=None if ungueltig else datum, ungueltig=ungueltig, jetzt=zp.jetzt, zeitreise=zp.zeitreise,
                vorschau=W.VORSCHAU)
    stand = zp.stand.isoformat(timespec="minutes") if zp.stand else None
    q = f"datum={quote(datum)}" if datum and not ungueltig else ""

    if rest.startswith("/daten/"):                           # Datensätze als JSON (Prüfung, Vorschau)
        if not W.VORSCHAU:                                   # seit 0.45 (Sicherheitsprüfung, S2): nur in der Vorschau
            return _html(404, fehlt_html(k.mit(lang="de"), stand))
        return _daten_json(rest, daten, zp)

    datei = MT.download_sprache(rest)                       # Excel-Datei der Methodik (seit 0.21)
    if datei:
        # Seit 0.47 (Code-Prüfung Paket 2, Befund 3): einmal je Sprache und Stand der Schwellendatei erzeugen und im
        # Seitenspeicher halten; vorher baute jeder Aufruf die Datei neu (rechenintensiv, ohne Bremse).
        def excel() -> Antwort:
            return Antwort(200, MT.excel(datei), MT.XLSX, **{
                "Cache-Control": "no-store" if W.VORSCHAU else "public, max-age=86400",
                "Content-Disposition": f'attachment; filename="{MT.DATEI[datei]}"'})
        return SEITEN.holen(("methodik-excel", datei, file_key(settings.THRESHOLDS_FILE), W.VORSCHAU), excel)

    sc = SC.erkennen(rest)                                   # Showcase (seit 0.30): nie im Index, nie zwischen Nutzern
    if sc:                                                   # unterschiedlich; höchstens 1 Minute alt
        seite, lang = sc
        zr = ((werte.get("zeitraum") or [""])[0] or "") if seite == "besucher" else ""   # seit 0.33: 30 / 90 / 365
        zr = zr if zr in ("30", "90", "365") else ""
        seo_p = SA.parameter(werte) if seite == "seo" else None   # seit 0.42: nur geprüfte Werte (Bereich, Filter, …)
        if seo_p is not None:                                # seit 0.47: nur Adressen und Seiten, die es im Bericht gibt
            from importer.einstellungen import IMPORT_DIR
            seo_p = SA.eingrenzen(seo_p, Path(getattr(daten, "import_dir", None) or IMPORT_DIR))
        if seite == "prognose":                              # seit 0.46: Liga und Zeile (nur geprüfte Werte)
            from . import prognose as PC
            seo_p = PC.parameter(werte)
        schluessel = ("showcase", id(daten), seite, lang, zr, tuple(sorted((seo_p or {}).items())),
                      zp.jetzt.replace(second=0, microsecond=0), W.VORSCHAU,
                      (W.BILDER / SC.FOTO).is_file(), (W.BILDER / SC.VORSCHAU_BILD[lang]).is_file())
        a = SEITEN.holen(schluessel, lambda: _html(200, SC.html(seite, lang, k, daten, zp.jetzt, zr, seo_p)))
        kopf = {**a.kopf, "X-Robots-Tag": "noindex, nofollow"}
        if not W.VORSCHAU:
            kopf["Cache-Control"] = "public, max-age=60"
        b = Antwort(a.status, a.inhalt, **kopf)
        return b

    if not [t for t in rest.split("/") if t]:
        # Seit 0.34 (Entscheid Carsten 01.12.2026): / leitet nach der Browsersprache auf /de/ oder /en/ weiter –
        # vorübergehend (302), weil das Ziel je Besucher verschieden ist (Vary: Accept-Language).
        a = _weiter(f"{prefix}/{AD.browser_sprache(sprachen)}/", 302, q)
        a.kopf["Vary"] = "Accept-Language"
        return a
    erk = AD.erkennen(rest)
    if erk.weiter and erk.status in (301, 302) and (erk.ziel is None or erk.ziel.art != "spiel"):
        return _weiter(prefix + erk.weiter, erk.status, q)
    if erk.status == 404 or erk.ziel is None:
        return _html(404, fehlt_html(k.mit(lang=erk.lang), stand))
    z = erk.ziel
    k = k.mit(lang=z.lang)
    if z.art in DATENSEITEN and daten.bestand().gesperrt:     # Dateifehler: 503 mit Retry-After, nie zwischengespeichert
        return Antwort(503, hinweis_html("daten", k, stand).encode("utf-8"),
                       **{"Cache-Control": "no-store", "Retry-After": "600"})

    if z.art == "cookie":                                    # seit 0.28: zeigt die eigene Wahl, nie zwischenspeichern
        return Antwort(200, cookie_html(k, stand, cookie_wahl(cookies)).encode("utf-8"), **{"Cache-Control": "no-store"})

    if z.art == "kontakt":                                   # seit 0.23: Formular mit Sicherheitsfrage, nie zwischenspeichern
        # seit 0.32: Merkmal für das GA4-Ereignis nur mit frischem, signiertem Kennzeichen aus der Weiterleitung
        f = KT.leer(gesendet="gesendet" in werte, ereignis=KT.erfolg_frisch((werte.get("gesendet") or [""])[0]))
        return Antwort(200, inhalt_html(z.art, k, stand, f=f).encode("utf-8"), **{"Cache-Control": "no-store"})

    # Seit 0.24 (Frontend- und Backend-Review, Messung 24.11.2026): fertige Seite je Adresse, Datenstand und Minute
    # zwischenspeichern. Vorher rechnete jeder Aufruf alles neu (Startseite ≈ 0,4 s; 10 gleichzeitige ≈ 7,6 s).
    # Der Inhalt ist innerhalb einer Minute derselbe; ein Statuswechsel (z. B. „Gespielt“) erscheint höchstens
    # eine Minute später. Die Rechnung selbst bleibt unverändert.
    def rechnen() -> Antwort:
        if z.art == "start":
            foto = f"{prefix}/bilder/{W.FOTO}" if (W.BILDER / W.FOTO).is_file() else None
            return _html(200, start_html(start_daten(daten, zp), k, foto))
        if z.art == "spieltag":
            return _html(200, spieltag_html(spieltag_daten(daten, W.liga_aus_slug(z.liga), zp), k))
        if z.art == "archiv":
            seite = archiv_daten(daten, W.liga_aus_slug(z.liga), z.saison, z.nr, zp) if seo.saison_hat_seiten(z.saison) else None
            if seite is None:
                return _html(404, fehlt_html(k, stand))
            return _html(200, archiv_html(seite, k))
        if z.art == "spiel":
            return _spiel(z, rest, daten, zp, k, stand, prefix, q)
        return _html(200, inhalt_html(z.art, k, stand))

    foto_da = (W.BILDER / W.FOTO).is_file()
    stand_daten = daten.dateistand() if hasattr(daten, "dateistand") else None     # Test-Attrappen haben keinen
    # Seit 0.45 (Sicherheitsprüfung, S1): im Schlüssel nur die Angaben, die die Seite wirklich nutzt (Zeitreise der
    # Vorschau), nicht die ganze Adresszeile – sonst rechnete jede erfundene Angabe (?x=1, ?x=2, …) die Seite neu.
    schluessel = (id(daten), rest, q, ungueltig, stand_daten, zp.stand, zp.jetzt.replace(second=0, microsecond=0),
                  foto_da, W.VORSCHAU)
    return SEITEN.holen(schluessel, rechnen)


def beantworten_post(pfad: str, inhalt: bytes, ip: str, daten: Daten = DATEN, senden=None,
                     cookies: str | None = None) -> Antwort:
    """POST: Kontaktformular (seit 0.23) und Cookie-Einstellungen ohne Skript (seit 0.28). Kontakt: Erfolg -> 303 auf
    die Seite mit ?gesendet=<Kennzeichen> (kein doppeltes Senden beim Neuladen; seit 0.32 signiert, für das
    GA4-Ereignis); Fehler -> Seite mit Eingaben und Fehlern je Feld."""
    prefix = W.PREFIX.rstrip("/")
    rest = pfad[len(prefix):] if pfad.startswith(prefix + "/") else None
    erk = AD.erkennen(rest) if rest else None
    if erk is None or erk.ziel is None or erk.ziel.art not in ("kontakt", "cookie") or erk.weiter:
        return Antwort(405, b"nicht erlaubt", "text/plain; charset=utf-8", **{"Allow": "GET, HEAD"})
    if len(inhalt) > KT_MAX_BYTES:
        return Antwort(413, b"zu gross", "text/plain; charset=utf-8")
    form = parse_qs(inhalt.decode("utf-8", errors="replace"), keep_blank_values=True)
    if erk.ziel.art == "cookie":
        return _cookie_speichern(pfad, (form.get("wahl") or [""])[0], cookies)
    k = Kontext(vorschau=W.VORSCHAU).mit(lang=erk.ziel.lang)
    f = KT.bearbeiten(form, ip, erk.ziel.lang, senden=senden)
    if f is None:
        return _weiter(pfad, 303, "gesendet=" + KT.erfolg_kennzeichen())
    zp = daten.zeitpunkt()
    k = k.mit(jetzt=zp.jetzt)
    stand = zp.stand.isoformat(timespec="minutes") if zp.stand else None
    return Antwort(200, inhalt_html("kontakt", k, stand, f=f).encode("utf-8"), **{"Cache-Control": "no-store"})


def fremde_herkunft(kopf) -> bool:
    """Seit 0.45 (Sicherheitsprüfung, S4): Kommt ein Formular (Cookie-Wahl, Kontakt) von einer fremden Website? Der
    Browser meldet das mit Sec-Fetch-Site bzw. Origin. Ohne beide Angaben (ältere Browser, Werkzeuge) gilt es als eigen –
    die Sicherheitsfrage und die Bremse des Kontaktformulars bleiben ohnehin."""
    seite = str(kopf.get("Sec-Fetch-Site") or "").strip().lower()
    if seite:
        return seite == "cross-site"
    herkunft = str(kopf.get("Origin") or "").strip().rstrip("/").lower()
    if not herkunft:
        return False
    eigen = W.DOMAIN.rstrip("/").lower()
    return herkunft not in (eigen, eigen.replace("://", "://www.", 1))


def _cookie_speichern(pfad: str, wahl: str, cookies: str | None) -> Antwort:
    """Cookie-Einstellungen ohne Skript (seit 0.28): Wahl speichern (6 Monate), beim Ablehnen die Analyse-Cookies
    löschen, dann 303 zurück auf die Seite (zeigt die neue Wahl)."""
    if wahl not in ("zugestimmt", "abgelehnt"):
        return Antwort(400, b"ungueltige Wahl", "text/plain; charset=utf-8")
    a = _weiter(pfad, 303)
    a.cookies.append(f"{W.COOKIE_WAHL}={wahl}; Max-Age={W.COOKIE_TAGE * 86400}; Path={W.PREFIX.rstrip('/')}/; "
                     "SameSite=Lax; Secure")
    if wahl == "abgelehnt":
        domain = W.DOMAIN.split("://", 1)[1]
        for name in _ga_cookies(cookies):
            a.cookies.append(f"{name}=; Max-Age=0; Path=/; Domain={domain}")
    return a


def _spiel(z: AD.Ziel, rest: str, daten: Daten, zp, k: Kontext, stand, prefix: str, q: str) -> Antwort:
    """Spielseite: unbekannte ID → 404; ältere Saisons ohne Seiten → 404; abweichende Adresse → 301 auf die richtige."""
    treffer = daten.spiel(z.spiel_id)
    if treffer is None:
        return _html(404, fehlt_html(k, stand))
    liga, row = treffer
    web = next((lg for lg in W.LIGEN if lg.name == liga), None)
    if web is None or not seo.saison_hat_seiten(row.saison):
        return _html(404, fehlt_html(k, stand))
    richtig = AD.pfad(AD.Ziel("spiel", z.lang, liga=web.slug, slug=AD.spiel_slug(row.heim, row.gast, z.spiel_id)))
    if rest != richtig:
        return _weiter(prefix + richtig, 301, q)
    seite = spiel_daten(daten, z.spiel_id, zp)
    if seite is None:
        return _html(404, fehlt_html(k, stand))
    return _html(200, spiel_html(seite, k))


def _daten_json(rest: str, daten: Daten, zp) -> Antwort:
    teile = [x for x in rest.split("/") if x]
    if teile == ["daten", "start.json"]:
        return _json(start_daten(daten, zp))
    if len(teile) == 3 and teile[1] == "spieltag" and teile[2].endswith(".json"):
        web = W.liga_aus_slug(teile[2][:-5])
        return _json(spieltag_daten(daten, web, zp)) if web else Antwort(404, b"{}", "application/json")
    if len(teile) == 3 and teile[1] == "spiel" and teile[2].endswith(".json") and teile[2][:-5].isdigit():
        seite = spiel_daten(daten, int(teile[2][:-5]), zp)
        return _json(seite) if seite is not None else Antwort(404, b"{}", "application/json")
    return Antwort(404, b"{}", "application/json")


def _sitemap(rest: str, daten: Daten) -> Antwort:
    """Seit 0.40.1 bleibt die fertige Sitemap im Speicher, bis sich die Daten ändern, höchstens bis zur nächsten vollen
    Stunde (wie Cache-Control). Ein Spiel, das indexierbar wird, erscheint so spätestens eine Stunde später. Seit 0.43
    auch neu, sobald die Datei mit den lastmod-Angaben neu geschrieben ist."""
    def rechnen() -> Antwort:
        xml = SM.sitemap(rest, daten)
        if xml is None:
            return Antwort(404, b"nicht gefunden", "text/plain; charset=utf-8")
        return Antwort(200, xml.encode("utf-8"), "application/xml; charset=utf-8",
                       **{"Cache-Control": "public, max-age=3600"})
    zp = daten.zeitpunkt()
    stand_daten = daten.dateistand() if hasattr(daten, "dateistand") else None     # Test-Attrappen haben keinen
    lm = LM.stand(daten.import_dir) if hasattr(daten, "import_dir") else None    # seit 0.43: neue lastmod-Datei
    schluessel = ("sitemap", id(daten), rest, stand_daten, zp.stand,
                  zp.jetzt.replace(minute=0, second=0, microsecond=0), W.VORSCHAU, lm)
    return SITEMAPS.holen(schluessel, rechnen)


class Handler(BaseHTTPRequestHandler):
    server_version = "SoccerIntelligence"
    sys_version = ""
    # seit 0.24 (Backend-Review A1/A2): Wer 20 Sekunden lang nichts schickt, wird getrennt – ein langsamer oder hängender
    # Aufruf belegt so nicht dauerhaft einen Thread (die Seite selbst ist in Millisekunden bis 1 Sekunde fertig).
    timeout = 20

    def _senden(self, kopf_nur: bool = False) -> None:
        teile = urlsplit(self.path)
        try:
            a = beantworten(teile.path, teile.query, cookies=self.headers.get("Cookie"),
                            sprachen=self.headers.get("Accept-Language"))
        except Exception:  # noqa: BLE001 - jede Störung als Hinweisseite, Einzelheiten nur im Protokoll
            traceback.print_exc()
            try:
                a = Antwort(503, hinweis_html("daten", Kontext()).encode("utf-8"),
                            **{"Cache-Control": "no-store", "Retry-After": "600"})
            except Exception:  # noqa: BLE001
                a = Antwort(503, b"Daten werden gerade geprueft.", "text/plain; charset=utf-8")
        self.send_response(a.status)
        for name, wert in {**SICHERHEIT, **a.kopf, "Content-Length": str(len(a.inhalt))}.items():
            self.send_header(name, wert)
        for wert in a.cookies:
            self.send_header("Set-Cookie", wert)
        self.end_headers()
        if not kopf_nur:
            self.wfile.write(a.inhalt)

    def do_GET(self) -> None:  # noqa: N802 - Name von BaseHTTPRequestHandler
        self._senden()

    def do_HEAD(self) -> None:  # noqa: N802
        self._senden(kopf_nur=True)

    def do_POST(self) -> None:  # noqa: N802 - nur das Kontaktformular (seit 0.23)
        # Länge streng prüfen (seit 0.24, Backend-Review A4): eine negative Angabe hätte bis zum Verbindungsende gelesen
        try:
            laenge = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            laenge = -1
        if not 0 <= laenge <= KT_MAX_BYTES:
            self.send_error(413 if laenge > KT_MAX_BYTES else 400)
            return
        inhalt = self.rfile.read(laenge) if laenge else b""
        if fremde_herkunft(self.headers):                    # seit 0.45 (S4): nur Formulare der eigenen Seite
            a = Antwort(403, b"nicht erlaubt", "text/plain; charset=utf-8", **{"Cache-Control": "no-store"})
            self.send_response(a.status)
            for name, wert in {**SICHERHEIT, **a.kopf, "Content-Length": str(len(a.inhalt))}.items():
                self.send_header(name, wert)
            self.end_headers()
            self.wfile.write(a.inhalt)
            return
        # Absender-Adresse für die Anfragebremse: der letzte Eintrag stammt von Traefik (nicht vom Besucher fälschbar)
        weiter = [x.strip() for x in (self.headers.get("X-Forwarded-For") or "").split(",") if x.strip()]
        ip = weiter[-1] if weiter else self.client_address[0]
        try:
            a = beantworten_post(urlsplit(self.path).path, inhalt, ip, cookies=self.headers.get("Cookie"))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            a = Antwort(503, b"Bitte spaeter noch einmal versuchen.", "text/plain; charset=utf-8")
        self.send_response(a.status)
        for name, wert in {**SICHERHEIT, **a.kopf, "Content-Length": str(len(a.inhalt))}.items():
            self.send_header(name, wert)
        for wert in a.cookies:
            self.send_header("Set-Cookie", wert)
        self.end_headers()
        self.wfile.write(a.inhalt)

    def log_message(self, fmt, *args) -> None:  # kurzes Protokoll ohne Adresse des Besuchers
        sys.stdout.write("%s %s\n" % (self.log_date_time_string(), fmt % args))
        sys.stdout.flush()


def vorladen(daten: Daten = DATEN) -> None:
    """Beim Start alles einmal rechnen (Daten, Startseite, Spieltag je Liga), damit schon der erste Aufruf schnell
    ist. Fehler hier stoppen den Dienst nicht; die Seite meldet sie dann selbst."""
    try:
        zp = daten.zeitpunkt()
        start_daten(daten, zp)
        for web in W.LIGEN:
            spieltag_daten(daten, web, zp)
        print("Vorschau: Daten vorgeladen", flush=True)
    except Exception:  # noqa: BLE001
        traceback.print_exc()


def main() -> None:
    threading.Thread(target=vorladen, daemon=True).start()            # Daten im Hintergrund vorladen
    server = ThreadingHTTPServer(("0.0.0.0", W.PORT), Handler)
    print(f"Vorschau läuft auf Port {W.PORT} unter {W.PREFIX}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
