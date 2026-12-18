"""Crawler des SEO-Agenten (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 3.1).

Ablauf eines Laufs (wöchentlich, Sonntag 01:00):
1. robots.txt und Sitemap (Index und Teile) holen. Im Umfang (Entscheid A6): der Teil „seiten“ (feste Seiten und
   Spieltag je Liga) und je Liga der Teil der laufenden Saison (neueste Saison im Namen). Ältere Saisons nicht.
2. Seiten im Umfang besuchen (höchstens `seiten_pro_sekunde`), Weiterleitungen einzeln verfolgen (Kette, Schleife),
   HTML lesen: Title, Description, robots, canonical, hreflang, viewport, H1, Bilder ohne alt, Links, Sprungziele,
   gemischte Inhalte (http:// auf einer https-Seite).
3. Interne Links auf Seiten im Umfang führen weiter: feste Seiten, Archiv der laufenden Saison und Spielseiten, die
   von der Startseite, einer Spieltag- oder einer Archivseite verlinkt sind. Andere interne Ziele (z. B. ältere
   Saisons, die Startadresse „/“) prüft der Crawler nur auf ihren Status. /vorschau und /dashboard nie (A1).
4. Externe Ziele je einmal (HEAD, notfalls GET), Sprungmarken gegen die Kennungen (id) der Zielseite.
5. HTTPS: Weiterleitung von http auf https und Gültigkeit des Zertifikats.

Seit 0.43 zusätzlich: strukturierte Daten (`<script type="application/ld+json">`, gelesen und zerlegt) je Seite und
je Eintrag der Sitemap `lastmod` und die Sprachverweise (`xhtml:link hreflang`), für die Prüfungen „hreflang“,
„Strukturierte Daten“ und „Sitemap-Inhalt“.

Der Crawler liest nur; er ruft die öffentliche Adresse auf, wie eine Suchmaschine. Netzzugriffe kommen über die
Funktion `holen` (für die Tests austauschbar). Ergebnis: ein dict, das der Speicher als Ganzes ablegt.
"""

from __future__ import annotations

import json
import time
import xml.etree.ElementTree as ET
from collections import Counter, deque
from dataclasses import dataclass, field
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.robotparser import RobotFileParser

from . import einstellungen as E

WEITERLEITUNG = (301, 302, 303, 307, 308)
SPRUENGE_HOECHSTENS = 5
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
XHTML = "{http://www.w3.org/1999/xhtml}"
MAX_HTML = 5_000_000
MAX_JSONLD = 20_000                         # Zeichen je Block, die der Crawler aufbewahrt (die Website liefert ≈ 600)


@dataclass
class Antwort:
    """Antwort auf eine Anfrage ohne automatisches Folgen von Weiterleitungen."""
    url: str
    status: int | None                       # None = nicht erreichbar (Fehler steht in „fehler“)
    kopf: dict = field(default_factory=dict)  # Kopfzeilen mit kleingeschriebenen Namen
    text: str = ""                           # nur bei GET von HTML, XML oder Text
    fehler: str = ""


def http_holer(kennung: str, zeitlimit: float):
    """Echte Anfragen über requests (ein Sitzungsobjekt, Verbindungen werden wiederverwendet)."""
    import requests
    sitzung = requests.Session()
    sitzung.headers["User-Agent"] = kennung

    def holen(url: str, methode: str = "GET") -> Antwort:
        try:
            r = sitzung.request(methode, url, allow_redirects=False, timeout=zeitlimit)
        except requests.Timeout:
            return Antwort(url, None, fehler="Zeitüberschreitung")
        except requests.RequestException as e:
            return Antwort(url, None, fehler=f"nicht erreichbar ({type(e).__name__})")
        kopf = {k.lower(): v for k, v in r.headers.items()}
        typ = kopf.get("content-type", "")
        text = ""
        if methode == "GET" and any(x in typ for x in ("html", "xml", "text")) and len(r.content) <= MAX_HTML:
            text = r.content.decode("utf-8", "replace")
        return Antwort(url, r.status_code, kopf, text)
    return holen


def gedrosselt(holen, pro_sekunde: float, uhr=time.monotonic, schlafen=time.sleep):
    """Höchstens `pro_sekunde` Anfragen je Sekunde (auch jede Weiterleitung zählt)."""
    abstand = 1.0 / pro_sekunde if pro_sekunde and pro_sekunde > 0 else 0.0
    letzte = [None]

    def h(url: str, methode: str = "GET") -> Antwort:
        if abstand and letzte[0] is not None:
            warten = abstand - (uhr() - letzte[0])
            if warten > 0:
                schlafen(warten)
        letzte[0] = uhr()
        return holen(url, methode)
    return h


def mit_kette(holen, url: str, methode: str = "GET") -> tuple[Antwort, list, str]:
    """Weiterleitungen einzeln verfolgen. Gibt die letzte Antwort, die Kette [[Adresse, Status], …] und einen Befund
    („Schleife“, „zu viele Weiterleitungen“) zurück."""
    kette: list = []
    aktuell = url
    a = Antwort(url, None, fehler="keine Anfrage")
    for _ in range(SPRUENGE_HOECHSTENS + 1):
        a = holen(aktuell, methode)
        if a.status in (405, 501) and methode == "HEAD":          # HEAD nicht unterstützt: mit GET
            a = holen(aktuell, "GET")
        if a.status in WEITERLEITUNG and a.kopf.get("location"):
            kette.append([aktuell, a.status])
            ziel = urljoin(aktuell, a.kopf["location"])
            if ziel == url or ziel in (k[0] for k in kette):
                return a, kette, "Schleife"
            aktuell = ziel
            continue
        return a, kette, ""
    return a, kette, "zu viele Weiterleitungen"


# --- HTML lesen -----------------------------------------------------------------------------------------------

class Leser(HTMLParser):
    """Sammelt, was die Prüfungen brauchen. <title> in eingebetteten SVG-Grafiken zählt nicht."""

    GEMISCHT = {"script": "src", "img": "src", "iframe": "src", "source": "src", "audio": "src", "video": "src",
                "embed": "src"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.svg = 0
        self.im_title = False
        self.titles: list[str] = []
        self.descriptions: list[str] = []
        self.robots: list[str] = []
        self.canonicals: list[str] = []
        self.hreflang: dict[str, str] = {}
        self.viewport = False
        self.h1 = 0
        self.bilder = 0
        self.ohne_alt: list[str] = []
        self.links: list[str] = []
        self.ids: set[str] = set()
        self.gemischt: list[str] = []
        self.basis: str | None = None
        self.jsonld: list[str] = []                   # seit 0.43: Inhalt je <script type="application/ld+json">
        self.im_jsonld = False

    def handle_starttag(self, tag, attrs):  # noqa: C901 - eine Stelle je Element ist hier am klarsten
        a = {k.lower(): (v or "") for k, v in attrs}
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag == "svg":
            self.svg += 1
        if self.svg:
            return
        if tag == "title":
            self.im_title = True
            self.titles.append("")
        elif tag == "base" and a.get("href") and self.basis is None:
            self.basis = a["href"]
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.descriptions.append(a.get("content", ""))
            elif name in ("robots", "googlebot"):
                self.robots.append(a.get("content", "").lower())
            elif name == "viewport" and a.get("content"):
                self.viewport = True
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(a.get("href", ""))
            elif "alternate" in rel and a.get("hreflang"):
                self.hreflang[a["hreflang"].lower()] = a.get("href", "")
            if "stylesheet" in rel and a.get("href", "").startswith("http://"):
                self.gemischt.append(a["href"])
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.bilder += 1
            if "alt" not in a:
                self.ohne_alt.append(a.get("src", ""))
        elif tag == "a" and a.get("href") is not None:
            self.links.append(a["href"].strip())
        elif tag == "script" and a.get("type", "").strip().lower() == "application/ld+json":
            self.im_jsonld = True
            self.jsonld.append("")
        if tag in self.GEMISCHT and a.get(self.GEMISCHT[tag], "").startswith("http://"):
            self.gemischt.append(a[self.GEMISCHT[tag]])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag == "svg":
            self.svg -= 1

    def handle_endtag(self, tag):
        if tag == "svg" and self.svg:
            self.svg -= 1
        elif tag == "title":
            self.im_title = False
        elif tag == "script":
            self.im_jsonld = False

    def handle_data(self, data):
        if self.im_title and not self.svg and self.titles:
            self.titles[-1] += data
        if self.im_jsonld and self.jsonld:
            self.jsonld[-1] += data


def lesen(html: str) -> Leser:
    leser = Leser()
    try:
        leser.feed(html)
        leser.close()
    except Exception:  # noqa: BLE001 - kaputtes HTML: lesen, was ging
        pass
    return leser


def _norm(text: str) -> str:
    return " ".join((text or "").split())


def jsonld_lesen(bloecke: list[str]) -> list[dict]:
    """Seit 0.43: je Block {"ok": True, "daten": …} oder {"ok": False, "fehler": „…“}. Zu grosse Blöcke werden
    nicht aufbewahrt (nur „ok“)."""
    out = []
    for text in bloecke:
        try:
            daten = json.loads(text)
        except ValueError as e:
            out.append({"ok": False, "fehler": f"ungültiges JSON ({e.msg}, Zeichen {e.pos})"})
            continue
        out.append({"ok": True, "daten": daten if len(text) <= MAX_JSONLD else None})
    return out


# --- Sitemap ----------------------------------------------------------------------------------------------------

def sitemap_lesen(xml: str) -> tuple[str, list[str]]:
    """→ („index“ | „urlset“, [loc …]). Wirft ValueError bei ungültigem XML."""
    try:
        wurzel = ET.fromstring(xml.encode("utf-8") if isinstance(xml, str) else xml)
    except ET.ParseError as e:
        raise ValueError(f"ungültiges XML ({e})") from None
    art = wurzel.tag.replace(NS, "")
    if art == "sitemapindex":
        return "index", [(s.findtext(f"{NS}loc") or "").strip() for s in wurzel.findall(f"{NS}sitemap")]
    if art == "urlset":
        return "urlset", [(u.findtext(f"{NS}loc") or "").strip() for u in wurzel.findall(f"{NS}url")]
    raise ValueError(f"unbekanntes Sitemap-Format <{art}>")


def sitemap_angaben(xml: str) -> dict[str, dict]:
    """Seit 0.43: je Eintrag eines Sitemap-Teils `lastmod` (Text oder None) und die Sprachverweise
    {hreflang: Adresse}. Ungültiges XML → {} (das meldet sitemap_lesen)."""
    try:
        wurzel = ET.fromstring(xml.encode("utf-8") if isinstance(xml, str) else xml)
    except ET.ParseError:
        return {}
    out: dict[str, dict] = {}
    for u in wurzel.findall(f"{NS}url"):
        loc = (u.findtext(f"{NS}loc") or "").strip()
        if not loc:
            continue
        lm = (u.findtext(f"{NS}lastmod") or "").strip() or None
        alt = {(x.get("hreflang") or "").lower(): (x.get("href") or "") for x in u.findall(f"{XHTML}link")
               if (x.get("rel") or "") == "alternate" and x.get("hreflang")}
        out[loc] = {"lastmod": lm, "hreflang": alt}
    return out


def laufende_saisons(teile: list[str]) -> dict[str, str]:
    """Je Liga die neueste Saison unter den Sitemap-Teilen (Name „<liga>-<JJJJ-JJ>.xml“)."""
    out: dict[str, str] = {}
    for t in teile:
        m = E.SITEMAP_TEIL.search(urlsplit(t).path)
        if m and m["saison"] > out.get(m["liga"], ""):
            out[m["liga"]] = m["saison"]
    return out


# --- Umfang -----------------------------------------------------------------------------------------------------

def im_umfang(art: dict, von_art: str | None, saisons: dict[str, str]) -> bool:
    """Gehört eine interne Seite zum Umfang (wird gelesen und bewertet)? Entscheid A6: laufende Saison + feste Seiten."""
    if art["art"] in E.FESTE_SEITEN:
        return True
    if art["art"] == "archiv":
        return art["saison"] is not None and saisons.get(art["liga"]) == art["saison"]
    if art["art"] == "spiel":
        return von_art in ("start", "spieltag", "archiv")
    return False


def _ausgeschlossen(url: str, praefixe: list[str]) -> bool:
    pfad = urlsplit(url).path or "/"
    return any(pfad == p or pfad.startswith(p.rstrip("/") + "/") for p in praefixe)


# --- Zertifikat -------------------------------------------------------------------------------------------------

def zertifikat_pruefen(host: str, jetzt: datetime, zeitlimit: float = 15) -> dict:
    """Gültigkeit des TLS-Zertifikats (Ablaufdatum, verbleibende Tage). Fehler = ungültig oder nicht erreichbar."""
    import socket
    import ssl
    try:
        ctx = ssl.create_default_context()
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2          # nie TLS 1.0/1.1 (CodeQL, 0.40)
        with socket.create_connection((host, 443), timeout=zeitlimit) as roh, ctx.wrap_socket(roh, server_hostname=host) as s:
            bis = datetime.strptime(s.getpeercert()["notAfter"], "%b %d %H:%M:%S %Y %Z")
    except ssl.SSLCertVerificationError as e:
        return {"gueltig": False, "fehler": f"Zertifikat ungültig ({e.verify_message})"}
    except (OSError, ValueError, KeyError) as e:
        return {"gueltig": None, "fehler": f"nicht prüfbar ({type(e).__name__})"}
    return {"gueltig": True, "bis": bis.date().isoformat(), "tage": (bis - jetzt).days, "fehler": ""}


# --- Lauf -------------------------------------------------------------------------------------------------------

def crawlen(konfig: dict, holen, jetzt: datetime, zertifikat=zertifikat_pruefen, uhr=time.monotonic,
            protokoll=print) -> dict:
    """Ein vollständiger Lauf. `holen` ist schon gedrosselt. Wirft nie wegen einzelner Seiten."""
    k = konfig.get("crawler", {})
    domain = konfig["domain"].rstrip("/")
    ausschluss = list(k.get("ausschliessen", []))
    hoechstens = int(k.get("hoechstens_seiten", 6000))
    ende = uhr() + 60 * float(k.get("laufzeit_hoechstens_min", 120))
    out: dict = {"zeit": jetzt.isoformat(timespec="seconds"), "domain": domain, "abgebrochen": None, "anfragen": 0}
    zaehler = Counter()

    def zaehlend(url, methode="GET"):
        zaehler["n"] += 1
        return holen(url, methode)

    # 1 robots.txt
    r = zaehlend(f"{domain}/robots.txt")
    robots = {"status": r.status, "fehler": r.fehler, "sitemap_zeilen": [], "text": r.text[:5000] if r.status == 200 else ""}
    parser = RobotFileParser()
    if r.status == 200:
        zeilen = r.text.splitlines()
        parser.parse(zeilen)
        robots["sitemap_zeilen"] = [z.split(":", 1)[1].strip() for z in zeilen if z.lower().startswith("sitemap:")]
    else:
        parser.parse([])                                       # 4xx: alles erlaubt (wie Google); 5xx wertet die Prüfung
    out["robots"] = robots

    # 2 Sitemap
    sitemaps: list[dict] = []
    index = zaehlend(f"{domain}/sitemap.xml")
    eintrag = {"url": f"{domain}/sitemap.xml", "status": index.status, "art": None, "anzahl": 0,
               "fehler": index.fehler, "im_umfang": True}
    teile: list[str] = []
    if index.status == 200:
        try:
            art, locs = sitemap_lesen(index.text)
            eintrag["art"], eintrag["anzahl"] = art, len(locs)
            teile = locs if art == "index" else [eintrag["url"]]
        except ValueError as e:
            eintrag["fehler"] = str(e)
    sitemaps.append(eintrag)
    saisons = laufende_saisons(teile)
    seeds: list[str] = []
    sitemap_urls: set[str] = set()
    sm_angaben: dict[str, dict] = {}                        # seit 0.43: lastmod und hreflang je Eintrag
    for t in teile:
        m = E.SITEMAP_TEIL.search(urlsplit(t).path)
        umfang = not m or saisons.get(m["liga"]) == m["saison"]
        if t == eintrag["url"]:                               # einfache Sitemap ohne Index
            _, locs = sitemap_lesen(index.text)
            sitemaps[0]["im_umfang"] = True
            xml_teil = index.text
        else:
            a = zaehlend(t)
            te = {"url": t, "status": a.status, "art": None, "anzahl": 0, "fehler": a.fehler, "im_umfang": umfang}
            sitemaps.append(te)
            if a.status != 200:
                continue
            try:
                te["art"], locs = sitemap_lesen(a.text)
                te["anzahl"] = len(locs)
            except ValueError as e:
                te["fehler"] = str(e)
                continue
            xml_teil = a.text
        if umfang:
            sm_angaben.update(sitemap_angaben(xml_teil))
            for u in locs:
                if u and u not in sitemap_urls:
                    sitemap_urls.add(u)
                    seeds.append(u)
    out["sitemaps"], out["saisons"] = sitemaps, saisons
    out["robots"]["gesperrt"] = [u for u in seeds if not parser.can_fetch("Googlebot", u)][:200]

    # 3 Seiten im Umfang
    seiten: dict[str, dict] = {}
    nur_status: dict[str, str] = {}                     # Ziel → erste Seite, die darauf verlinkt
    umfang_set: set[str] = set(seeds)
    queue = deque(seeds)
    ids: dict[str, set] = {}
    inlinks: Counter = Counter()
    beispiele: dict[str, list] = {}
    anker: dict[tuple, str] = {}
    extern: dict[str, str] = {}
    hoechst_extern = int(k.get("externe_links_hoechstens", 200))
    while queue:
        if len(seiten) >= hoechstens:
            out["abgebrochen"] = f"mehr als {hoechstens} Seiten"
            break
        if uhr() > ende:
            out["abgebrochen"] = "Laufzeit überschritten"
            break
        url = queue.popleft()
        art = E.seitenart(url, domain)
        a, kette, befund = mit_kette(zaehlend, url)
        s = {"status": a.status, "fehler": a.fehler or befund, "kette": kette, "art": art["art"], "lang": art["lang"],
             "liga": art["liga"], "saison": art["saison"], "in_sitemap": url in sitemap_urls}
        seiten[url] = s
        if a.status != 200 or "html" not in a.kopf.get("content-type", ""):
            continue
        le = lesen(a.text)
        robots_meta = ",".join(le.robots)
        x_robots = a.kopf.get("x-robots-tag", "").lower()
        angaben = {t.strip() for t in f"{robots_meta},{x_robots}".split(",")}
        s.update({
            "endadresse": a.url if kette else url,
            "title": _norm(le.titles[0]) if le.titles else None, "titles": len(le.titles),
            "description": _norm(le.descriptions[0]) if le.descriptions else None, "descriptions": len(le.descriptions),
            "robots": robots_meta, "x_robots": x_robots,
            "noindex": bool(angaben & {"noindex", "none"}),
            "canonical": urljoin(a.url, le.canonicals[0]) if le.canonicals else None, "canonicals": len(le.canonicals),
            "hreflang": le.hreflang, "viewport": le.viewport, "h1": le.h1, "bilder": le.bilder,
            "ohne_alt": le.ohne_alt[:10], "ohne_alt_anzahl": len(le.ohne_alt),
            "gemischt": le.gemischt[:10] if a.url.startswith("https://") else [],
            "jsonld": jsonld_lesen(le.jsonld),
        })
        s["indexierbar"] = not kette and not s["noindex"]
        ids[url] = le.ids
        basis = urljoin(a.url, le.basis) if le.basis else a.url
        n_int = n_ext = 0
        gezaehlt: set[str] = set()                         # je Quellseite zählt ein Ziel einmal (verwaiste Seiten)
        for href in le.links:
            if not href or href.lower().startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            voll = urljoin(basis, href)
            ziel, frag = urldefrag(voll)
            teile_z = urlsplit(ziel)
            if teile_z.scheme not in ("http", "https"):
                continue
            if f"{teile_z.scheme}://{teile_z.netloc}" != domain:
                if teile_z.netloc == urlsplit(domain).netloc:      # http:// auf die eigene Domain
                    nur_status.setdefault(ziel, url)
                else:
                    n_ext += 1
                    if ziel not in extern and len(extern) < hoechst_extern:
                        extern[ziel] = url
                continue
            if _ausgeschlossen(ziel, ausschluss):
                continue
            n_int += 1
            if frag:
                anker.setdefault((ziel, frag), url)
            if ziel != url and ziel not in gezaehlt:
                gezaehlt.add(ziel)
                inlinks[ziel] += 1
                if len(beispiele.setdefault(ziel, [])) < 3:
                    beispiele[ziel].append(url)
            if ziel in umfang_set or ziel in nur_status:
                continue
            if im_umfang(E.seitenart(ziel, domain), art["art"], saisons):
                umfang_set.add(ziel)
                queue.append(ziel)
            else:
                nur_status[ziel] = url
        s["links_intern"], s["links_extern"] = n_int, n_ext

    # Status der übrigen internen Ziele
    status_ziele: dict[str, dict] = {}
    for ziel, von in nur_status.items():
        if uhr() > ende:
            out["abgebrochen"] = out["abgebrochen"] or "Laufzeit überschritten"
            break
        a, kette, befund = mit_kette(zaehlend, ziel, "HEAD")
        status_ziele[ziel] = {"status": a.status, "kette": kette, "fehler": a.fehler or befund, "von": von,
                              "art": E.seitenart(ziel, domain)["art"]}
    # 4 Externe Ziele
    externe: dict[str, dict] = {}
    for ziel, von in extern.items():
        if uhr() > ende:
            out["abgebrochen"] = out["abgebrochen"] or "Laufzeit überschritten"
            break
        a, kette, befund = mit_kette(zaehlend, ziel, "HEAD")
        if a.status in (403, 404) and not kette:               # manche Server lehnen HEAD ab: einmal mit GET
            a, kette, befund = mit_kette(zaehlend, ziel, "GET")
        externe[ziel] = {"status": a.status, "fehler": a.fehler or befund, "von": von, "kette": len(kette)}
    # Sprungmarken
    kaputte_anker = []
    for (ziel, frag), von in anker.items():
        if ziel in ids and frag not in ids[ziel]:
            kaputte_anker.append({"von": von, "nach": ziel, "anker": frag})

    # 5 HTTPS
    host = urlsplit(domain).netloc
    a, kette, befund = mit_kette(zaehlend, f"http://{host}/", "HEAD")
    out["https"] = {"http_status": kette[0][1] if kette else a.status,            # erste Antwort auf http://
                    "http_ziel": (kette[1][0] if len(kette) > 1 else a.url) if kette else None,
                    "fehler": a.fehler or befund, "zertifikat": zertifikat(host, jetzt)}

    out.update({"seiten": seiten, "status_ziele": status_ziele, "externe": externe, "kaputte_anker": kaputte_anker[:500],
                "inlinks": dict(inlinks), "inlink_beispiele": beispiele, "sitemap_urls": sorted(sitemap_urls),
                "sitemap_angaben": {u: sm_angaben[u] for u in sorted(sm_angaben) if u in sitemap_urls},
                "anfragen": zaehler["n"]})
    protokoll(f"Crawler: {len(seiten)} Seiten, {len(status_ziele)} weitere interne Ziele, {len(externe)} externe, "
              f"{zaehler['n']} Anfragen" + (f" – abgebrochen: {out['abgebrochen']}" if out["abgebrochen"] else ""))
    return out
