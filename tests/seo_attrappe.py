"""Nachgebaute Website und Google-Antworten für die Tests des SEO-Agenten (seit 0.40). Kein Netz.

Die Website hat bewusst Fehler, die der Agent finden muss: ein defekter interner Link (404), eine Weiterleitungskette,
eine verwaiste Seite, eine noindex-Seite in der Sitemap, eine indexierbare Seite ausserhalb der Sitemap, eine fehlende
Description, zwei H1, ein Bild ohne alt, eine kaputte Sprungmarke, ein defekter externer Link.

Seit 0.43 tragen Seiten mit Canonical korrekte hreflang-Angaben (de, en, x-default) und strukturierte Daten wie die
echte Website (Startseite Organization + WebSite, sonst BreadcrumbList + WebPage); die Tests von 0.43 bauen die
Fehler dazu gezielt ein (tests/test_release_043.py).
"""

from __future__ import annotations

import json
from urllib.parse import urlsplit

from seo_agent.crawler import Antwort

D = "https://soccer-intelligence.com"


def sprachen(canonical: str) -> dict:
    """hreflang wie die Website: de, en, x-default (= de) zur Adresse."""
    pfad = canonical.removeprefix(D)
    de = pfad.replace("/en/", "/de/", 1) if pfad.startswith("/en/") else pfad
    en = pfad.replace("/de/", "/en/", 1) if pfad.startswith("/de/") else pfad
    return {"de": D + de, "en": D + en, "x-default": D + de}


def strukturiert(canonical: str, titel: str) -> dict:
    """JSON-LD wie die Website (website/seo.py)."""
    if canonical.removeprefix(D) in ("/de/", "/en/"):
        teile = [{"@type": "Organization", "@id": f"{D}/#org", "name": "Soccer Intelligence", "url": f"{D}/"},
                 {"@type": "WebSite", "@id": f"{D}/#website", "name": "Soccer Intelligence", "url": canonical}]
    else:
        start = D + ("/en/" if "/en/" in canonical else "/de/")
        teile = [{"@type": "BreadcrumbList", "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "Start", "item": start},
                     {"@type": "ListItem", "position": 2, "name": titel, "item": canonical}]},
                 {"@type": "WebPage", "@id": canonical, "url": canonical, "name": titel}]
    return {"@context": "https://schema.org", "@graph": teile}


def html(title="Soccer Intelligence – Fussball-Analysen mit Statistik", desc=None, canonical=None, links=(), h1=1,
         robots="index,follow", bilder=(), viewport=True, ids=(), svg_title=False, hreflang=None, jsonld=None) -> str:
    """hreflang/jsonld: None = wie die Website (nur mit Canonical), {} bzw. "" = keine, sonst die Angabe selbst."""
    if hreflang is None:
        hreflang = sprachen(canonical) if canonical else {}
    if jsonld is None:
        jsonld = json.dumps(strukturiert(canonical, title or ""), ensure_ascii=False) if canonical else ""
    desc = desc if desc is not None else ("Statistische Auffälligkeiten der Bundesliga, Premier League, Serie A und "
                                         "LaLiga verständlich erklärt – jede Woche neu für alle Spiele.")
    kopf = [f"<title>{title}</title>" if title is not None else "",
            f'<meta name="description" content="{desc}">' if desc else "",
            f'<meta name="robots" content="{robots}">' if robots else "",
            f'<link rel="canonical" href="{canonical}">' if canonical else "",
            '<meta name="viewport" content="width=device-width, initial-scale=1">' if viewport else ""]
    kopf += [f'<link rel="alternate" hreflang="{c}" href="{h}">' for c, h in hreflang.items()]
    if jsonld:
        kopf.append(f'<script type="application/ld+json">{jsonld}</script>')
    rumpf = ["<h1>Titel</h1>" * h1]
    if svg_title:
        rumpf.append("<svg><title>Logo</title></svg>")
    rumpf += [f'<a href="{h}">x</a>' for h in links]
    rumpf += [f'<img src="{b}">' for b in bilder] + ['<img src="/ok.png" alt="">']
    rumpf += [f'<div id="{i}"></div>' for i in ids]
    return f"<!doctype html><html><head>{''.join(kopf)}</head><body>{''.join(rumpf)}</body></html>"


LASTMOD = "2026-12-12T10:00:00+01:00"              # seit 0.43: wie die Website (gemessen, vor dem Crawler-Lauf)


def urlset(pfade, lastmod: str | None = LASTMOD) -> str:
    lm = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
    return ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{D}{p}</loc>{lm}</url>" for p in pfade) + "</urlset>")


def index(teile) -> str:
    return ('<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<sitemap><loc>{D}/sitemaps/{t}.xml</loc></sitemap>" for t in teile) + "</sitemapindex>")


NAV = ["/de/", "/de/spieltag/bundesliga/", "/de/methodik/", "/en/"]


def website() -> dict:
    """Pfad → (Status, Kopfzeilen, Inhalt)."""
    H = {"content-type": "text/html; charset=utf-8"}
    X = {"content-type": "application/xml"}
    s = {
        "/robots.txt": (200, {"content-type": "text/plain"}, f"User-agent: *\nAllow: /\n\nSitemap: {D}/sitemap.xml\n"),
        "/sitemap.xml": (200, X, index(["seiten", "bundesliga-2026-27", "bundesliga-2025-26"])),
        "/sitemaps/seiten.xml": (200, X, urlset(["/de/", "/en/", "/de/methodik/", "/de/spieltag/bundesliga/",
                                                 "/de/kontakt/"])),
        "/sitemaps/bundesliga-2026-27.xml": (200, X, urlset(["/de/spiel/bundesliga/a-b-1/",
                                                              "/de/spieltag/bundesliga/2026-27/1/",
                                                              "/de/spiel/bundesliga/verwaist-9/"])),
        "/sitemaps/bundesliga-2025-26.xml": (200, X, urlset(["/de/spiel/bundesliga/alt-5/"])),
        "/de/": (200, H, html(canonical=f"{D}/de/", svg_title=True, links=NAV + [
            "/de/methodik/#teil-2", "/de/methodik/#fehlt", "/de/kaputt/", "https://example.org/ok",
            "https://example.org/weg", "/vorschau/de/", "mailto:info@example.org", "/de/spiel/bundesliga/c-d-2/"])),
        "/en/": (200, H, html(title="Soccer Intelligence – football analytics with statistics",
                              canonical=f"{D}/en/", links=NAV)),
        "/de/spieltag/bundesliga/": (200, H, html(title="Bundesliga – aktueller Spieltag | Soccer Intelligence",
                                                  canonical=f"{D}/de/spieltag/bundesliga/",
                                                  links=NAV + ["/de/spiel/bundesliga/a-b-1/", "/de/weiter/",
                                                               "/de/spieltag/bundesliga/2026-27/1/",
                                                               "/de/spieltag/bundesliga/2025-26/34/"])),
        "/de/methodik/": (200, H, html(title="Methodik: So erkennen wir Auffälligkeiten | Soccer Intelligence",
                                       canonical=f"{D}/de/methodik/", links=NAV, ids=["teil-2"], h1=2,
                                       bilder=["/grafik.png"])),
        "/de/kontakt/": (200, H, html(title="Kontakt | Soccer Intelligence", canonical=f"{D}/de/kontakt/", links=NAV,
                                      robots="noindex,follow")),
        "/de/spieltag/bundesliga/2026-27/1/": (200, H, html(
            title="Bundesliga 1. Spieltag 2026/27 – Auswertung | Soccer Intelligence", desc="",
            canonical=f"{D}/de/spieltag/bundesliga/2026-27/1/", links=NAV + ["/de/spiel/bundesliga/a-b-1/"])),
        "/de/spiel/bundesliga/a-b-1/": (200, H, html(title="A – B · Bundesliga, 1. Spieltag 2026/27 | Soccer Intelligence",
                                                     canonical=f"{D}/de/spiel/bundesliga/a-b-1/", links=NAV)),
        "/de/spiel/bundesliga/c-d-2/": (200, H, html(title="C – D · Bundesliga, 2. Spieltag 2026/27 | Soccer Intelligence",
                                                     canonical=f"{D}/de/spiel/bundesliga/c-d-2/", links=NAV)),
        "/de/spiel/bundesliga/verwaist-9/": (200, H, html(title="E – F · Bundesliga, 9. Spieltag 2026/27 | Soccer Intelligence",
                                                          canonical=f"{D}/de/spiel/bundesliga/verwaist-9/", links=NAV)),
        "/de/weiter/": (301, {"location": f"{D}/de/weiter2/"}, ""),
        "/de/weiter2/": (301, {"location": f"{D}/de/methodik/"}, ""),
        "/de/spieltag/bundesliga/2025-26/34/": (200, H, html(robots="noindex,follow")),
        "/de/spiel/bundesliga/alt-5/": (200, H, html()),
    }
    return s


EXTERN = {"https://example.org/ok": 200, "https://example.org/weg": 404}


def holer(seite: dict | None = None, protokoll: list | None = None, http_weiter=301):
    """holen(url, methode) wie crawler.http_holer, aber aus dem dict."""
    seite = seite if seite is not None else website()

    def holen(url: str, methode: str = "GET") -> Antwort:
        if protokoll is not None:
            protokoll.append((methode, url))
        if url in EXTERN:
            return Antwort(url, EXTERN[url], {"content-type": "text/html"}, "")
        teile = urlsplit(url)                         # Host genau vergleichen, nicht als Textanfang
        if teile.netloc != "soccer-intelligence.com":
            return Antwort(url, None, fehler="nicht erreichbar (ConnectionError)")
        if teile.scheme == "http":
            return Antwort(url, http_weiter, {"location": teile._replace(scheme="https").geturl()})
        pfad = teile.path or "/"
        if pfad == "/":
            return Antwort(url, 301, {"location": f"{D}/de/"})
        status, kopf, inhalt = seite.get(pfad, (404, {"content-type": "text/html"}, "<h1>Nicht gefunden</h1>"))
        return Antwort(url, status, dict(kopf), inhalt if methode == "GET" else "")
    return holen


def zertifikat(host, jetzt):
    return {"gueltig": True, "bis": "2027-02-01", "tage": 48, "fehler": ""}


KONFIG_TEST = None
