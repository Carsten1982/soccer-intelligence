"""Die 22 Prüfungen (seit 0.43; bis 0.42: 20), der Qualitätsscore und der Bericht des SEO-Agenten (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 4).

Grundregel (Entscheid A12, Carsten 15.12.2026):
- **Fehler** = etwas verhindert Erreichbarkeit oder Indexierung,
- **Warnung** = Qualitätsmangel,
- **Bestanden** = nichts gefunden,
- **Nicht geprüft** = die Quelle fehlt noch (z. B. Zugang nicht eingerichtet); zählt nicht im Score,
- **Info** = Sichtbarkeit (Klicktrend, Klickrate): nur zur Information, nie Warnung oder Fehler, nie im Score
  (Entscheide A4 und 15.12.2026; mit [sichtbarkeit] bewerten = true in seo.toml umstellbar).

Qualitätsscore (A3): je Prüfung Bestanden 100, Warnung 50, Fehler 0; Teilwert = Mittel der Prüfungen eines Bereichs;
Gesamt = Mittel der Teilwerte der vier Bereiche Indexierung, Technik, OnPage, Performance (20 Prüfungen). Gerechnet
wird mit Brüchen, gerundet erst am Schluss kaufmännisch auf eine ganze Zahl.

Alle Grenzwerte aus app/config/seo.toml, [grenzwerte], [sichtbarkeit], [score].
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from urllib.parse import urlsplit
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from core import settings

from . import einstellungen as E

BEREICHE = {"indexierung": "Indexierung", "technik": "Technische SEO", "onpage": "OnPage SEO",
            "performance": "Performance", "sichtbarkeit": "Google-Suchleistung"}
SCORE_BEREICHE = ("indexierung", "technik", "onpage", "performance")
PUNKTE = {"bestanden": 100, "warnung": 50, "fehler": 0}
STATUS_TEXT = {"bestanden": "Bestanden", "warnung": "Warnung", "fehler": "Fehler", "nicht_geprueft": "Nicht geprüft",
               "info": "Info"}
EINSTUFUNG = {"gut": "Gut", "handlungsbedarf": "Mit Handlungsbedarf", "kritisch": "Kritisch"}
SCHWERE = ("hoch", "mittel", "niedrig")
HOECHSTENS_JE_ART = 1000                    # Einträge je Problemart im Bericht (Anzahl immer vollständig; seit 0.41 1000)
BLOCKIERT_INDEX = {"BLOCKED_BY_META_TAG", "BLOCKED_BY_HTTP_HEADER", "BLOCKED_BY_ROBOTS_TXT"}
BLOCKIERT_ABRUF = {"SOFT_404", "BLOCKED_ROBOTS_TXT", "NOT_FOUND", "ACCESS_DENIED", "SERVER_ERROR", "REDIRECT_ERROR",
                   "ACCESS_FORBIDDEN", "BLOCKED_4XX", "INVALID_URL"}
ONP_KATEGORIEN = {"t_fehlt": "Title fehlt", "t_doppelt": "Title doppelt", "t_laenge": "Title zu lang oder zu kurz",
                  "d_fehlt": "Description fehlt", "d_doppelt": "Description doppelt",
                  "d_laenge": "Description zu lang oder zu kurz", "h1_fehlt": "H1 fehlt", "h1_mehrere": "Mehrere H1",
                  "alt": "Bilder ohne Alt-Text"}


def runden(wert: Fraction | float | None) -> int | None:
    """Kaufmännisch auf eine ganze Zahl (Dezimalarithmetik, keine Binärrundung)."""
    if wert is None:
        return None
    f = Fraction(wert)
    return int((Decimal(f.numerator) / Decimal(f.denominator)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def dezimal(n: Fraction | float | int, stellen: int = 0) -> Decimal:
    """Seit 0.44: kaufmännisch auf `stellen` Nachkommastellen (Dezimalarithmetik), für alle Zahlen der SEO-Anzeigen.
    Eine Fraction gilt exakt; ein float so, wie er im JSON steht (kürzeste Dezimaldarstellung): 2.675 ist 2,675 und
    wird zu 2,68 – nicht der Binärwert 2,67499…, den das Python-Format (und round()) zu 2,67 macht."""
    if isinstance(n, float):
        wert = Decimal(repr(n))
    else:
        f = Fraction(n)
        wert = Decimal(f.numerator) / Decimal(f.denominator)
    gerundet = wert.quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_HALF_UP)
    return abs(gerundet) if gerundet == 0 else gerundet                 # nie „−0“


def zahl(n: float | int | None, stellen: int = 0) -> str:
    """Schweizer Schreibweise, kaufmännisch gerundet: 1’234 und 2,5."""
    if n is None:
        return "–"
    if stellen == 0:
        return f"{runden(n):,}".replace(",", "’")
    return f"{dezimal(n, stellen):,}".replace(",", "’").replace(".", ",")


def _pruefung(pid, bereich, name, status, befund, urls=None, probleme=None) -> dict:
    return {"id": pid, "bereich": bereich, "name": name, "status": status, "status_text": STATUS_TEXT[status],
            "befund": befund, "urls": list(urls or [])[:20], "probleme": probleme or []}


def _problem(art, schwere, url, befund, regel=None) -> dict:
    """Ein Einzelbefund. `regel` (seit 0.41) nennt die Empfehlungsregel, wo sie nicht aus der Art folgt
    (empfehlungen.py)."""
    p = {"art": art, "schweregrad": schwere, "url": url, "befund": befund}
    if regel:
        p["regel"] = regel
    return p


def _ohne_crawl(pid, bereich, name) -> dict:
    """„Nicht geprüft“ für eine Prüfung auf Daten des Crawlers, solange es noch keinen Crawler-Lauf gibt."""
    return _pruefung(pid, bereich, name, "nicht_geprueft", "Noch kein Crawler-Lauf.")


def _stufe(fehler, warnung) -> str:
    """Status aus den Befunden: Fehler vor Warnung, sonst bestanden."""
    if fehler:
        return "fehler"
    return "warnung" if warnung else "bestanden"


def _fehlerstatus(s: dict | None) -> bool:
    return s is not None and (s.get("status") is None or s["status"] >= 400)


def _status_text(s: dict) -> str:
    return f"HTTP {s['status']}" if s.get("status") else (s.get("fehler") or "nicht erreichbar")


# --- Indexierung ------------------------------------------------------------------------------------------------

def _indexierbar(crawl: dict) -> dict[str, dict]:
    return {u: s for u, s in (crawl or {}).get("seiten", {}).items() if s.get("status") == 200 and s.get("indexierbar")}


def _schweizer_zeit(text: str | None) -> datetime | None:
    """ISO-Zeit (auch mit Z oder Zeitzone) → Schweizer Zeit ohne Zeitzone; None, wenn nicht lesbar."""
    if not text:
        return None
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is not None:
        from zoneinfo import ZoneInfo
        t = t.astimezone(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None)
    return t


def google_besuch(r: dict) -> datetime | None:
    """Letzter Besuch von Google (lastCrawlTime, UTC) in Schweizer Zeit ohne Zeitzone, wie die eigenen Zeiten."""
    return _schweizer_zeit((r or {}).get("letzter_crawl"))


def google_veraltet(r: dict, crawl_zeit: str | None) -> bool:
    """Regel B5 (seit 0.41): Google meldet eine Sperre (noindex, X-Robots-Tag, robots.txt), hat die Seite aber
    zuletzt **vor** dem letzten eigenen Crawler-Lauf besucht, und dieser fand sie indexierbar (das prüft der Aufrufer).
    Dann ist der Stand bei Google veraltet: Warnung „wartet auf erneuten Besuch von Google“ statt Fehler."""
    if not crawl_zeit or (r or {}).get("indexierung") not in BLOCKIERT_INDEX or r.get("abruf") in BLOCKIERT_ABRUF:
        return False
    besuch = google_besuch(r)
    try:
        return besuch is not None and besuch < datetime.fromisoformat(crawl_zeit)
    except ValueError:
        return False


def index_einteilung(crawl, insp, konfig) -> dict[str, list[str]]:
    """Geprüfte, indexierbare Seiten ohne Indexierung nach Ursache: blocker (eigene Sperre), abruf (Google kann die
    Seite nicht abrufen), kern (Kernseite aus anderem Grund), wartet (Regel B5), uebrige (Google entscheidet)."""
    kandidaten = _indexierbar(crawl) if crawl else {u: {} for u in insp}
    crawl_zeit = (crawl or {}).get("zeit")
    kern = set(konfig.get("kernseiten", []))
    out: dict[str, list[str]] = {"blocker": [], "abruf": [], "kern": [], "wartet": [], "uebrige": []}
    for u in kandidaten:
        r = insp.get(u)
        if not r or r.get("verdict") == "PASS":
            continue
        veraltet = google_veraltet(r, crawl_zeit)
        if r.get("indexierung") in BLOCKIERT_INDEX and not veraltet:
            out["blocker"].append(u)
        elif r.get("abruf") in BLOCKIERT_ABRUF:
            out["abruf"].append(u)
        elif (kandidaten[u].get("art") or E.seitenart(u, konfig["domain"])["art"]) in kern:
            out["kern"].append(u)
        elif veraltet:
            out["wartet"].append(u)
        else:
            out["uebrige"].append(u)
    return out


def p_indexierungsstatus(crawl, insp, konfig) -> dict:
    g = konfig["grenzwerte"]
    kandidaten = _indexierbar(crawl) if crawl else {u: {} for u in insp}
    geprueft = {u: insp[u] for u in kandidaten if u in insp}
    name = "Indexierungsstatus"
    if not geprueft:
        return _pruefung("indexierungsstatus", "indexierung", name, "nicht_geprueft",
                         "Noch keine Indexierungsprüfung (URL Inspection API).")
    indexiert = [u for u, r in geprueft.items() if r.get("verdict") == "PASS"]
    nicht = [u for u in geprueft if u not in indexiert]
    offen = len(kandidaten) - len(geprueft)
    e = index_einteilung(crawl, insp, konfig)
    blocker = e["blocker"] + e["abruf"]
    kern = set(konfig.get("kernseiten", []))
    kern_nicht = [u for u in nicht if (kandidaten[u].get("art") or E.seitenart(u, konfig["domain"])["art"]) in kern]
    anteil = Fraction(len(indexiert), len(geprueft)) * 100
    befund = (f"{zahl(len(indexiert))} von {zahl(len(geprueft))} geprüften Seiten indexiert ({runden(anteil)} %)"
              + (f", {zahl(offen)} noch nicht geprüft" if offen else ""))
    if e["wartet"]:
        befund += f"; {zahl(len(e['wartet']))} warten auf erneuten Besuch von Google (Stand bei Google veraltet)"
    if kern_nicht or blocker:
        teile = []
        if kern_nicht:
            teile.append(f"{len(kern_nicht)} Kernseite(n) nicht indexiert")
        if blocker:
            teile.append(f"{len(blocker)} durch einen eigenen Blocker")
        return _pruefung("indexierungsstatus", "indexierung", name, "fehler", befund + "; " + ", ".join(teile),
                         kern_nicht + blocker)
    if e["wartet"] or anteil < g["indexiert_mindestens_prozent"]:
        return _pruefung("indexierungsstatus", "indexierung", name, "warnung", befund, e["wartet"] + e["uebrige"])
    return _pruefung("indexierungsstatus", "indexierung", name, "bestanden", befund)


def sitemap_gelesen(gsc_sitemaps) -> datetime | None:
    """Seit 0.43: wann Google die Sitemap zuletzt gelesen hat (lastDownloaded, spätester Wert), in Schweizer Zeit."""
    zeiten = (_schweizer_zeit(s.get("geladen")) for s in gsc_sitemaps or [])
    return max((t for t in zeiten if t), default=None)


def p_sitemap_erreichbar(crawl, gsc_sitemaps) -> dict:
    name = "Sitemap erreichbar"
    if not crawl:
        return _ohne_crawl("sitemap_erreichbar", "indexierung", name)
    teile = [t for t in crawl.get("sitemaps", []) if t.get("im_umfang")]
    kaputt = [t for t in teile if t.get("status") != 200 or t.get("fehler")]
    probleme = [_problem("Sitemap", "hoch", t["url"], f"nicht lesbar: {t.get('fehler') or 'HTTP ' + str(t.get('status'))}",
                         "sitemap_fehler") for t in kaputt]
    adressen = len(crawl.get("sitemap_urls", []))
    befund = f"/sitemap.xml erreichbar, {len(teile) - 1} Teile im Umfang, {zahl(adressen)} Adressen"
    fehler_gsc = sum(s.get("fehler") or 0 for s in gsc_sitemaps)
    warn_gsc = sum(s.get("warnungen") or 0 for s in gsc_sitemaps)
    if gsc_sitemaps:
        befund += f"; Search Console: {fehler_gsc} Fehler, {warn_gsc} Warnungen"
        gelesen = sitemap_gelesen(gsc_sitemaps)
        if gelesen:
            befund += f", von Google zuletzt gelesen am {gelesen:%d.%m.%Y}"
    if fehler_gsc:
        probleme.append(_problem("Sitemap", "hoch", crawl["sitemaps"][0]["url"], f"Search Console meldet {fehler_gsc} Fehler",
                                 "sitemap_gsc"))
    if kaputt or fehler_gsc:
        if kaputt:
            befund = f"{len(kaputt)} Sitemap-Datei(en) nicht lesbar" + (f"; Search Console: {fehler_gsc} Fehler" if fehler_gsc else "")
        return _pruefung("sitemap_erreichbar", "indexierung", name, "fehler", befund, [t["url"] for t in kaputt], probleme)
    if warn_gsc:
        probleme.append(_problem("Sitemap", "mittel", crawl["sitemaps"][0]["url"], f"Search Console meldet {warn_gsc} Warnungen",
                                 "sitemap_gsc"))
        return _pruefung("sitemap_erreichbar", "indexierung", name, "warnung", befund, [], probleme)
    return _pruefung("sitemap_erreichbar", "indexierung", name, "bestanden", befund)


def lastmod_befunde(crawl, vorher: dict | None) -> list[dict]:
    """Seit 0.43: `lastmod` in der Zukunft (später als der Crawler-Lauf) oder fehlend bei einer Adresse, die schon im
    vorigen Crawler-Lauf in der Sitemap stand (neue Adressen bekommen ihren Wert erst mit dem nächsten Messlauf)."""
    angaben = crawl.get("sitemap_angaben") or {}
    lauf = _schweizer_zeit(crawl.get("zeit"))
    frueher = set((vorher or {}).get("sitemap_urls", []))
    out = []
    for u in crawl.get("sitemap_urls", []):
        lm = (angaben.get(u) or {}).get("lastmod")
        if lm:
            t = _schweizer_zeit(lm if "T" in lm else lm + "T00:00:00")
            if t is None:
                out.append(_problem("Sitemap", "niedrig", u, f"lastmod nicht lesbar ({lm})", "sitemap_lastmod"))
            elif lauf is not None and t > lauf:
                out.append(_problem("Sitemap", "niedrig", u, f"lastmod in der Zukunft ({lm})", "sitemap_lastmod"))
        elif u in frueher:
            out.append(_problem("Sitemap", "niedrig", u, "lastmod fehlt", "sitemap_lastmod"))
    return out


def p_sitemap_inhalt(crawl, vorher: dict | None = None) -> dict:
    name = "Sitemap-Inhalt"
    if not crawl:
        return _ohne_crawl("sitemap_inhalt", "indexierung", name)
    seiten = crawl.get("seiten", {})
    fehler, warn = [], []
    for u in crawl.get("sitemap_urls", []):
        s = seiten.get(u)
        if s is None:
            continue                                            # nicht besucht (Laufzeit): nicht bewerten
        if _fehlerstatus(s):
            fehler.append(_problem("Sitemap", "hoch", u, f"in der Sitemap, aber {_status_text(s)}", "sitemap_fehler"))
        elif s.get("kette"):
            warn.append(_problem("Sitemap", "mittel", u, "in der Sitemap, leitet aber weiter", "sitemap_unpassend"))
        elif s.get("noindex"):
            warn.append(_problem("Sitemap", "mittel", u, "in der Sitemap, aber noindex", "sitemap_unpassend"))
        elif s.get("canonical") and s["canonical"] != u:
            warn.append(_problem("Sitemap", "mittel", u, f"in der Sitemap, Canonical zeigt auf {s['canonical']}",
                                 "sitemap_unpassend"))
    for u, s in _indexierbar(crawl).items():
        if not s.get("in_sitemap") and s.get("canonical") in (None, u) and s.get("art") != "cookie":
            warn.append(_problem("Sitemap", "mittel", u, "indexierbar, fehlt aber in der Sitemap", "sitemap_fehlt"))
    lm = lastmod_befunde(crawl, vorher) if crawl.get("sitemap_angaben") is not None else []
    teile = []
    if fehler:
        teile.append(f"{len(fehler)} Adresse(n) mit Fehler")
    n_fehlt = sum(1 for p in warn if p["befund"].startswith("indexierbar, fehlt"))
    if n_fehlt:
        teile.append(f"{zahl(n_fehlt)} indexierbare Seite(n) fehlen")
    if len(warn) - n_fehlt:
        teile.append(f"{zahl(len(warn) - n_fehlt)} Adresse(n) mit Weiterleitung, noindex oder fremdem Canonical")
    if lm:
        teile.append(f"{zahl(len(lm))} Adresse(n) mit fehlendem oder unplausiblem lastmod")
    warn += lm
    befund = "; ".join(teile) or f"Alle {zahl(len(crawl.get('sitemap_urls', [])))} Adressen in Ordnung"
    status = _stufe(fehler, warn)
    return _pruefung("sitemap_inhalt", "indexierung", name, status, befund, [p["url"] for p in fehler + warn],
                     fehler + warn)


def p_robots(crawl) -> dict:
    name = "robots.txt"
    if not crawl:
        return _ohne_crawl("robots", "indexierung", name)
    r = crawl.get("robots", {})
    url = crawl["domain"] + "/robots.txt"
    if r.get("status") is None or r["status"] >= 500:
        return _pruefung("robots", "indexierung", name, "fehler", f"nicht erreichbar ({_status_text(r)})", [url],
                         [_problem("robots.txt", "hoch", url, "nicht erreichbar")])
    gesperrt = r.get("gesperrt") or []
    if gesperrt:
        return _pruefung("robots", "indexierung", name, "fehler", f"sperrt {len(gesperrt)} Adresse(n) aus der Sitemap",
                         gesperrt, [_problem("robots.txt", "hoch", u, "durch robots.txt gesperrt") for u in gesperrt])
    if r["status"] != 200 or not r.get("sitemap_zeilen"):
        grund = "nicht vorhanden (HTTP 404)" if r["status"] == 404 else "ohne Verweis auf die Sitemap"
        return _pruefung("robots", "indexierung", name, "warnung", grund, [url],
                         [_problem("robots.txt", "niedrig", url, grund)])
    return _pruefung("robots", "indexierung", name, "bestanden", "erreichbar, sperrt nichts, verweist auf die Sitemap")


def p_canonical(crawl, insp, konfig) -> dict:
    name = "Canonical-Tags"
    if not crawl:
        return _ohne_crawl("canonical", "indexierung", name)
    seiten = _indexierbar(crawl)
    alle = _verlinkt(crawl)
    abw, kaputt, google = [], [], []
    for u, s in seiten.items():
        c = s.get("canonical")
        if c is None:
            abw.append(_problem("Canonical", "mittel", u, "Canonical fehlt"))
        elif s.get("canonicals", 1) > 1:
            abw.append(_problem("Canonical", "mittel", u, f"{s['canonicals']} Canonical-Angaben"))
        elif c != u:
            ziel = alle.get(c)
            if _fehlerstatus(ziel):
                kaputt.append(_problem("Canonical", "hoch", u, f"Canonical zeigt auf {c} ({_status_text(ziel)})"))
            else:
                abw.append(_problem("Canonical", "mittel", u, f"Canonical zeigt auf {c}"))
        r = insp.get(u) or {}
        if r.get("google_canonical") and r["google_canonical"] != u and r.get("verdict") == "PASS":
            google.append(_problem("Canonical", "mittel", u, f"Google wählt {r['google_canonical']}"))
    n = len(seiten) or 1
    grenze = konfig["grenzwerte"]["anteil_fehler_prozent"]
    alle_probleme = kaputt + abw + google
    if kaputt or Fraction(len(abw), n) * 100 > grenze:
        status = "fehler"
    elif abw or google:
        status = "warnung"
    else:
        status = "bestanden"
    teile = []
    if kaputt:
        teile.append(f"{len(kaputt)} zeigen auf eine fehlerhafte Seite")
    if abw:
        teile.append(f"{zahl(len(abw))} fehlen oder weichen ab")
    if google:
        teile.append(f"{len(google)}× wählt Google eine andere Adresse")
    befund = "; ".join(teile) or f"Alle {zahl(len(seiten))} indexierbaren Seiten verweisen auf sich selbst"
    return _pruefung("canonical", "indexierung", name, status, befund, [p["url"] for p in alle_probleme], alle_probleme)


SPRACHCODE = re.compile(r"^(x-default|[a-z]{2,3}(-[a-z0-9]{2,8})?)$")


def p_hreflang(crawl, konfig) -> dict:
    """Seit 0.43 (Prüfung 21): Sprachverweise der indexierbaren Seiten im Kopf und in der Sitemap. Google verwirft
    Angaben ohne Rückverweis; Ziele, die der Crawler nicht besucht hat, werden nicht bewertet."""
    name = "hreflang"
    if not crawl:
        return _ohne_crawl("hreflang", "indexierung", name)
    pflicht = [c.lower() for c in konfig.get("hreflang", {}).get("sprachen", ["de", "en", "x-default"])]
    seiten = _indexierbar(crawl)
    alle = _verlinkt(crawl)
    angaben = crawl.get("sitemap_angaben") or {}
    fehler, warn = [], []
    for u, s in seiten.items():
        hl = {k.lower(): v for k, v in (s.get("hreflang") or {}).items()}
        fehlt = [c for c in pflicht if c not in hl]
        if fehlt:
            warn.append(_problem("hreflang", "mittel", u, "fehlt: " + ", ".join(fehlt), "hreflang_unvollstaendig"))
        falsch = [c for c in hl if not SPRACHCODE.match(c)]
        if falsch:
            warn.append(_problem("hreflang", "mittel", u, "ungültiger Sprachcode: " + ", ".join(falsch),
                                 "hreflang_unvollstaendig"))
        if hl and u not in hl.values():
            warn.append(_problem("hreflang", "mittel", u, "kein Verweis auf die Seite selbst", "hreflang_unvollstaendig"))
        sm = (angaben.get(u) or {}).get("hreflang")
        if sm and hl and {k.lower(): v for k, v in sm.items()} != hl:          # ohne Angaben in der Sitemap: nichts
            warn.append(_problem("hreflang", "mittel", u, "Kopf und Sitemap nennen verschiedene Ziele",
                                 "hreflang_unvollstaendig"))
        for code, ziel in sorted(hl.items()):
            if ziel == u:
                continue
            z = alle.get(ziel)
            if z is None:
                continue                                   # nicht besucht: nicht bewerten
            if _fehlerstatus(z):
                fehler.append(_problem("hreflang", "hoch", u, f"Ziel „{code}“ {ziel}: {_status_text(z)}", "hreflang_ziel"))
            elif z.get("kette"):
                warn.append(_problem("hreflang", "mittel", u, f"Ziel „{code}“ {ziel} leitet weiter", "hreflang_ziel"))
            elif z.get("noindex"):
                warn.append(_problem("hreflang", "mittel", u, f"Ziel „{code}“ {ziel} ist noindex", "hreflang_ziel"))
            elif z.get("canonical") and z["canonical"] != ziel:
                warn.append(_problem("hreflang", "mittel", u, f"Ziel „{code}“ {ziel} hat einen fremden Canonical",
                                     "hreflang_ziel"))
            elif code != "x-default" and z.get("status") == 200 and z.get("hreflang") is not None \
                    and u not in {v for v in z["hreflang"].values()}:
                fehler.append(_problem("hreflang", "hoch", u, f"Rückverweis fehlt: {ziel} („{code}“) nennt diese Seite "
                                       "nicht", "hreflang_rueckverweis"))
    teile = []
    n_rueck = sum(1 for p in fehler if p.get("regel") == "hreflang_rueckverweis")
    if n_rueck:
        teile.append(f"{zahl(n_rueck)}× fehlt der Rückverweis")
    if len(fehler) - n_rueck:
        teile.append(f"{zahl(len(fehler) - n_rueck)} Ziel(e) nicht erreichbar")
    if warn:
        teile.append(f"{zahl(len({p['url'] for p in warn}))} Seite(n) mit unvollständigen oder unpassenden Angaben")
    befund = "; ".join(teile) or (f"Alle {zahl(len(seiten))} indexierbaren Seiten verweisen gegenseitig auf ihre "
                                  "Sprachfassungen")
    status = _stufe(fehler, warn)
    return _pruefung("hreflang", "indexierung", name, status, befund, [p["url"] for p in fehler + warn], fehler + warn)


# --- Technik ----------------------------------------------------------------------------------------------------

def _verlinkt(crawl) -> dict[str, dict]:
    """Alle internen Adressen mit Status: Seiten im Umfang und weitere verlinkte Ziele."""
    return {**crawl.get("status_ziele", {}), **crawl.get("seiten", {})}


def p_http_status(crawl) -> dict:
    name = "HTTP-Statuscodes"
    if not crawl:
        return _ohne_crawl("http_status", "technik", name)
    verlinkt = _verlinkt(crawl)
    fehler = {u: s for u, s in verlinkt.items() if _fehlerstatus(s)}
    if not fehler:
        return _pruefung("http_status", "technik", name, "bestanden",
                         f"Alle {zahl(len(verlinkt))} internen Adressen erreichbar")
    je = Counter(str(s.get("status") or "ohne Antwort") for s in fehler.values())
    befund = ", ".join(f"{n}× " + (f"Fehler {c}" if c.isdigit() else c) for c, n in sorted(je.items()))
    probleme = [_problem(f"Fehler {s['status']}" if s.get("status") else "Nicht erreichbar", "hoch", u,
                         _status_text(s) + (f", verlinkt z. B. von {s['von']}" if s.get("von") else ""))
                for u, s in fehler.items()]
    return _pruefung("http_status", "technik", name, "fehler", befund, list(fehler), probleme)


def _extern_kaputt(e: dict) -> bool:
    s = e.get("status")
    return s is None or s in (404, 410) or s >= 500


def p_links(crawl) -> dict:
    name = "Interne und externe Links"
    if not crawl:
        return _ohne_crawl("links", "technik", name)
    inlinks, beispiele = crawl.get("inlinks", {}), crawl.get("inlink_beispiele", {})
    intern = [(u, s) for u, s in _verlinkt(crawl).items() if _fehlerstatus(s) and inlinks.get(u)]
    extern = [(u, e) for u, e in crawl.get("externe", {}).items() if _extern_kaputt(e)]
    anker = crawl.get("kaputte_anker", [])
    probleme = [_problem("Defekter interner Link", "hoch", u, f"{_status_text(s)}, verlinkt von {inlinks[u]} Seite(n), "
                         f"z. B. {(beispiele.get(u) or ['?'])[0]}") for u, s in intern]
    probleme += [_problem("Defekter externer Link", "niedrig", u, f"{_status_text(e)}, verlinkt z. B. von {e.get('von')}")
                 for u, e in extern]
    probleme += [_problem("Defekte Sprungmarke", "niedrig", a["von"], f"#{a['anker']} fehlt auf {a['nach']}") for a in anker]
    teile = []
    if intern:
        teile.append(f"{len(intern)} defekte interne Link-Ziele")
    if extern:
        teile.append(f"{len(extern)} defekte externe Links")
    if anker:
        teile.append(f"{len(anker)} defekte Sprungmarken")
    befund = "; ".join(teile) or (f"Keine defekten Links ({zahl(len(crawl.get('externe', {})))} externe Ziele geprüft)")
    status = _stufe(intern, extern or anker)
    return _pruefung("links", "technik", name, status, befund, [p["url"] for p in probleme], probleme)


def p_weiterleitungen(crawl) -> dict:
    name = "Weiterleitungen"
    if not crawl:
        return _ohne_crawl("weiterleitungen", "technik", name)
    inlinks = crawl.get("inlinks", {})
    ketten, einfach = [], []
    for u, s in _verlinkt(crawl).items():
        k = s.get("kette") or []
        if len(k) >= 2 or s.get("fehler") in ("Schleife", "zu viele Weiterleitungen"):
            ketten.append(_problem("Weiterleitungskette", "mittel", u,
                                   s.get("fehler") or f"{len(k)} Sprünge: " + " → ".join(str(x[1]) for x in k)))
        elif k and inlinks.get(u):
            einfach.append(_problem("Weiterleitung", "niedrig", u,
                                    f"intern verlinkt ({inlinks[u]} Seite(n)), leitet weiter ({k[0][1]})"))
    teile = []
    if ketten:
        teile.append(f"{len(ketten)} Kette(n) oder Schleife(n)")
    if einfach:
        teile.append(f"{len(einfach)} intern verlinkte Weiterleitung(en)")
    befund = "; ".join(teile) or "Keine internen Links auf Weiterleitungen"
    status = _stufe(ketten, einfach)
    return _pruefung("weiterleitungen", "technik", name, status, befund, [p["url"] for p in ketten + einfach],
                     ketten + einfach)


def p_verwaist(crawl) -> dict:
    name = "Verwaiste Seiten"
    if not crawl:
        return _ohne_crawl("verwaist", "technik", name)
    inlinks, seiten = crawl.get("inlinks", {}), crawl.get("seiten", {})
    verwaist = [u for u in crawl.get("sitemap_urls", []) if u in seiten and not inlinks.get(u)]
    if not verwaist:
        return _pruefung("verwaist", "technik", name, "bestanden", "Jede Seite der Sitemap ist intern verlinkt")
    return _pruefung("verwaist", "technik", name, "warnung", f"{zahl(len(verwaist))} Seite(n) ohne interne Links",
                     verwaist, [_problem("Verwaiste Seite", "niedrig", u, "in der Sitemap, aber nirgends verlinkt")
                                for u in verwaist])


# --- OnPage -----------------------------------------------------------------------------------------------------

def onpage_befunde(crawl, konfig) -> dict[str, list[str]]:
    """Je indexierbarer Seite die OnPage-Kategorien (ONP_KATEGORIEN)."""
    g = konfig["grenzwerte"]
    seiten = _indexierbar(crawl)
    out: dict[str, list[str]] = defaultdict(list)
    titel, besch = defaultdict(list), defaultdict(list)
    for u, s in seiten.items():
        t, d = s.get("title"), s.get("description")
        if not t:
            out[u].append("t_fehlt")
        else:
            titel[(s.get("lang"), t)].append(u)
            if not g["title_min"] <= len(t) <= g["title_max"]:
                out[u].append("t_laenge")
        if not d:
            out[u].append("d_fehlt")
        else:
            besch[(s.get("lang"), d)].append(u)
            if not g["description_min"] <= len(d) <= g["description_max"]:
                out[u].append("d_laenge")
        if s.get("h1", 0) == 0:
            out[u].append("h1_fehlt")
        elif s.get("h1", 0) > 1:
            out[u].append("h1_mehrere")
        if s.get("ohne_alt_anzahl"):
            out[u].append("alt")
    for gruppe, key in ((titel, "t_doppelt"), (besch, "d_doppelt")):
        for urls in gruppe.values():
            if len(urls) > 1:
                for u in urls:
                    out[u].append(key)
    return dict(out)


def _onp(pid, name, crawl, befunde, fehler_key, warn_keys, warn_text, ok_text, fehler_text="") -> dict:
    """Eine OnPage-Prüfung: Fehler, wenn eine Seite `fehler_key` hat; Warnung bei einem der `warn_keys`."""
    if not crawl:
        return _ohne_crawl(pid, "onpage", name)
    f = [u for u, k in befunde.items() if fehler_key and fehler_key in k]
    w = [u for u, k in befunde.items() if set(k) & set(warn_keys) and u not in f]
    teile = [f"{zahl(len(f))} Seite(n) {fehler_text}"] if f else []
    if w:
        teile.append(f"{zahl(len(w))} Seite(n) {warn_text}")
    return _pruefung(pid, "onpage", name, _stufe(f, w), "; ".join(teile) or ok_text, f + w)


def p_onpage(crawl, konfig) -> list[dict]:
    befunde = onpage_befunde(crawl, konfig) if crawl else {}
    g = konfig["grenzwerte"]
    t_bereich = f"{g['title_min']}–{g['title_max']}"
    d_bereich = f"{g['description_min']}–{g['description_max']}"
    return [
        _onp("title", "Title-Tags", crawl, befunde, "t_fehlt", ["t_laenge"], f"mit Länge ausserhalb {t_bereich} Zeichen",
             f"Alle vorhanden, {t_bereich} Zeichen", "ohne Title"),
        _onp("description", "Meta-Descriptions", crawl, befunde, "d_fehlt", ["d_laenge"],
             f"mit Länge ausserhalb {d_bereich} Zeichen", f"Alle vorhanden, {d_bereich} Zeichen", "ohne Description"),
        _onp("dubletten", "Doppelte Titles und Descriptions", crawl, befunde, None, ["t_doppelt", "d_doppelt"],
             "mit doppeltem Title oder doppelter Description (je Sprache)", "Keine Dubletten gefunden (je Sprache)"),
        _onp("h1", "H1-Überschriften", crawl, befunde, None, ["h1_fehlt", "h1_mehrere"], "ohne genau eine H1",
             "Jede Seite hat genau eine H1"),
        _onp("alt", "Alt-Texte", crawl, befunde, None, ["alt"], "mit Bildern ohne Alt-Text", "Alle Bilder beschrieben"),
    ]


PFLICHTFELDER = {"Organization": ("name", "url"), "WebSite": ("name", "url"), "WebPage": ("name", "url"),
                 "ContactPage": ("name", "url")}


def _typen(obj: dict) -> set[str]:
    """Die Typen eines JSON-LD-Objekts: „@type“ als Text oder Liste (andere Einträge zählen nicht)."""
    t = obj.get("@type")
    if isinstance(t, str):
        return {t}
    if isinstance(t, list):
        return {x for x in t if isinstance(x, str)}
    return set()


def jsonld_objekte(bloecke: list[dict]) -> list[dict]:
    """Alle Objekte der lesbaren JSON-LD-Blöcke einer Seite (auch in @graph und Listen)."""
    out = []
    for b in bloecke or []:
        d = b.get("daten") if b.get("ok") else None
        stapel = d if isinstance(d, list) else [d]
        for x in stapel:
            if isinstance(x, dict):
                if isinstance(x.get("@graph"), list):
                    out += [g for g in x["@graph"] if isinstance(g, dict)]
                else:
                    out.append(x)
    return out


def _erwartet(art: str | None, konfig) -> list[str]:
    k = konfig.get("strukturierte_daten", {})
    return list(k.get(art or "", k.get("standard", ["BreadcrumbList", "WebPage"])))


def _eigene_domain(url, domain: str) -> bool:
    return isinstance(url, str) and urlsplit(url).netloc == urlsplit(domain).netloc


def jsonld_befunde(u: str, s: dict, konfig) -> tuple[list[dict], list[dict]]:
    """(Fehler, Warnungen) des eigenen Crawlers für eine Seite."""
    domain = konfig["domain"]
    bloecke = s.get("jsonld")
    if bloecke is None:                                   # Crawl vor 0.43: nicht bewerten
        return [], []
    fehler = [_problem("Strukturierte Daten", "hoch", u, f"JSON-LD nicht lesbar: {b.get('fehler')}", "jsonld_ungueltig")
              for b in bloecke if not b.get("ok")]
    warn = []
    objekte = jsonld_objekte(bloecke)
    vorhanden = set().union(*(_typen(o) for o in objekte)) if objekte else set()
    fehlt = [t for t in _erwartet(s.get("art"), konfig) if t not in vorhanden]
    if fehlt:
        warn.append(_problem("Strukturierte Daten", "mittel", u, "erwarteter Typ fehlt: " + ", ".join(fehlt), "jsonld_typ"))
    for o in objekte:
        typen = _typen(o)
        for t in sorted(typen & set(PFLICHTFELDER)):
            leer = [f for f in PFLICHTFELDER[t] if not o.get(f)]
            if leer:
                warn.append(_problem("Strukturierte Daten", "mittel", u, f"{t}: Pflichtfeld fehlt ({', '.join(leer)})",
                                     "jsonld_angaben"))
            if o.get("url") and not _eigene_domain(o["url"], domain):
                warn.append(_problem("Strukturierte Daten", "mittel", u, f"{t}: url nicht auf der eigenen Domain",
                                     "jsonld_angaben"))
        if "BreadcrumbList" in typen:
            punkte = o.get("itemListElement") if isinstance(o.get("itemListElement"), list) else []
            if not punkte:
                warn.append(_problem("Strukturierte Daten", "mittel", u, "BreadcrumbList ohne Einträge", "jsonld_angaben"))
                continue
            unvollstaendig = [i for i in punkte if not isinstance(i, dict) or not all(i.get(f) for f in ("position", "name", "item"))]
            if unvollstaendig:
                warn.append(_problem("Strukturierte Daten", "mittel", u,
                                     "BreadcrumbList: Eintrag ohne position, name oder item", "jsonld_angaben"))
            fremd = [i for i in punkte if isinstance(i, dict) and i.get("item") and not _eigene_domain(i["item"], domain)]
            if fremd:
                warn.append(_problem("Strukturierte Daten", "mittel", u, "BreadcrumbList: item nicht auf der eigenen Domain",
                                     "jsonld_angaben"))
            letzter = punkte[-1].get("item") if isinstance(punkte[-1], dict) else None
            if letzter and letzter != (s.get("canonical") or u):
                warn.append(_problem("Strukturierte Daten", "mittel", u,
                                     f"letzter Navigationspunkt {letzter} ist nicht die Seite selbst", "jsonld_angaben"))
    return fehler, warn


def p_strukturierte_daten(crawl, insp, konfig) -> dict:
    """Seit 0.43 (Prüfung 22): JSON-LD der indexierbaren Seiten (eigener Crawler) und das Ergebnis der
    Rich-Results-Prüfung von Google (aus der URL-Prüfung, kein zusätzlicher Aufruf)."""
    name = "Strukturierte Daten"
    if not crawl:
        return _ohne_crawl("strukturierte_daten", "onpage", name)
    seiten = _indexierbar(crawl)
    fehler, warn = [], []
    google_geprueft = 0
    for u, s in seiten.items():
        f, w = jsonld_befunde(u, s, konfig)
        fehler += f
        warn += w
        rich = (insp.get(u) or {}).get("rich")
        if rich:
            google_geprueft += 1
            fehler += [_problem("Strukturierte Daten", "hoch", u, f"Google: {t}", "jsonld_google") for t in rich.get("fehler", [])]
            warn += [_problem("Strukturierte Daten", "mittel", u, f"Google: {t}", "jsonld_google")
                     for t in rich.get("warnungen", [])]
    teile = []
    if fehler:
        teile.append(f"{zahl(len({p['url'] for p in fehler}))} Seite(n) mit Fehlern")
    if warn:
        teile.append(f"{zahl(len({p['url'] for p in warn}))} Seite(n) mit fehlenden oder unpassenden Angaben")
    befund = "; ".join(teile) or f"Alle {zahl(len(seiten))} indexierbaren Seiten mit gültigen strukturierten Daten"
    befund += (f"; Google: {zahl(google_geprueft)} Seite(n) geprüft" if google_geprueft
               else "; Google: noch keine Angaben (folgen mit der nächsten Indexierungsprüfung)")
    status = _stufe(fehler, warn)
    return _pruefung("strukturierte_daten", "onpage", name, status, befund, [p["url"] for p in fehler + warn], fehler + warn)


# --- Performance ------------------------------------------------------------------------------------------------

def p_https(crawl, konfig) -> dict:
    name = "HTTPS und Zertifikat"
    if not crawl:
        return _ohne_crawl("https", "performance", name)
    h = crawl.get("https", {})
    z = h.get("zertifikat") or {}
    fehler, warn = [], []
    if z.get("gueltig") is False or (z.get("tage") is not None and z["tage"] < 0):
        fehler.append(z.get("fehler") or "Zertifikat abgelaufen")
    elif z.get("tage") is not None and z["tage"] < konfig["grenzwerte"]["zertifikat_warnung_tage"]:
        warn.append(f"Zertifikat nur noch {z['tage']} Tage gültig")
    if h.get("http_status") not in (301, 308) or not str(h.get("http_ziel") or "").startswith("https://"):
        fehler.append(f"http:// leitet nicht dauerhaft auf https:// weiter (HTTP {h.get('http_status')})")
    gemischt = [u for u, s in crawl.get("seiten", {}).items() if s.get("gemischt")]
    if gemischt:
        fehler.append(f"{len(gemischt)} Seite(n) laden Inhalte über http://")
    probleme = [_problem("HTTPS", "hoch", crawl["domain"] + "/", f) for f in fehler]
    probleme += [_problem("HTTPS", "mittel", crawl["domain"] + "/", w) for w in warn]
    probleme += [_problem("Gemischte Inhalte", "hoch", u, ", ".join(crawl["seiten"][u]["gemischt"][:3])) for u in gemischt]
    if fehler:
        return _pruefung("https", "performance", name, "fehler", "; ".join(fehler), gemischt, probleme)
    if warn:
        return _pruefung("https", "performance", name, "warnung", "; ".join(warn), [], probleme)
    if z.get("bis"):
        gueltig = f", Zertifikat gültig bis {date.fromisoformat(z['bis']):%d.%m.%Y}"
    elif z.get("fehler"):
        gueltig = f", Zertifikat {z['fehler']}"
    else:
        gueltig = ""
    return _pruefung("https", "performance", name, "bestanden",
                     f"Alle {zahl(len(crawl.get('seiten', {})))} Seiten über HTTPS" + gueltig)


def p_mobil(crawl, psi) -> dict:
    name = "Mobile Darstellung"
    mobil = [r for r in psi if r.get("strategie") == "mobile" and not r.get("fehler")]
    if not crawl and not mobil:
        return _pruefung("mobil", "performance", name, "nicht_geprueft", "Noch kein Crawler- oder PageSpeed-Lauf.")
    ohne = [u for u, s in (crawl or {}).get("seiten", {}).items() if s.get("status") == 200 and "title" in s
            and not s.get("viewport")]
    befunde = [r for r in mobil if r.get("mobil_befund") or r.get("viewport_ok") == 0]
    if ohne:
        return _pruefung("mobil", "performance", name, "fehler", f"{len(ohne)} Seite(n) ohne viewport-Angabe", ohne)
    if befunde:
        return _pruefung("mobil", "performance", name, "warnung",
                         f"{len(befunde)} Messung(en) mit Befund: {befunde[0].get('mobil_befund') or 'viewport'}",
                         [r["url"] for r in befunde])
    return _pruefung("mobil", "performance", name, "bestanden", "viewport überall vorhanden"
                     + (", Lighthouse-Prüfungen für Mobil bestanden" if mobil else ""))


def ampel(wert, gut, schlecht, kleiner_besser: bool = True) -> str | None:
    if wert is None:
        return None
    if kleiner_besser:
        return "gut" if wert <= gut else ("schlecht" if wert > schlecht else "mittel")
    return "gut" if wert >= gut else ("schlecht" if wert < schlecht else "mittel")


def p_pagespeed(psi, konfig) -> dict:
    name = "PageSpeed mobil"
    werte = [r["leistung"] for r in psi if r.get("strategie") == "mobile" and r.get("leistung") is not None]
    if not werte:
        return _pruefung("pagespeed", "performance", name, "nicht_geprueft", "Noch keine PageSpeed-Messung.")
    g = konfig["grenzwerte"]
    mittel = Fraction(sum(werte), len(werte))
    a = ampel(mittel, g["pagespeed_gut"], g["pagespeed_schlecht"], kleiner_besser=False)
    status = {"gut": "bestanden", "mittel": "warnung", "schlecht": "fehler"}[a]
    schwach = [r["url"] for r in psi if r.get("strategie") == "mobile" and (r.get("leistung") or 100) < g["pagespeed_gut"]]
    return _pruefung("pagespeed", "performance", name, status, f"Ø {runden(mittel)} von 100 ({len(werte)} Seiten)", schwach)


def cwv_ampeln(r: dict, g: dict) -> dict:
    return {"lcp": ampel(None if r.get("lcp_ms") is None else r["lcp_ms"] / 1000, g["lcp_gut_s"], g["lcp_schlecht_s"]),
            "cls": ampel(r.get("cls"), g["cls_gut"], g["cls_schlecht"]),
            "tbt": ampel(r.get("tbt_ms"), g["tbt_gut_ms"], g["tbt_schlecht_ms"]),
            "inp": ampel(r.get("inp_ms"), g["inp_gut_ms"], g["inp_schlecht_ms"])}


def p_cwv(psi, konfig) -> dict:
    name = "Core Web Vitals"
    mobil = [r for r in psi if r.get("strategie") == "mobile" and r.get("lcp_ms") is not None]
    if not mobil:
        return _pruefung("cwv", "performance", name, "nicht_geprueft", "Noch keine PageSpeed-Messung.")
    g = konfig["grenzwerte"]
    stufen = [cwv_ampeln(r, g) for r in mobil]
    alle = [s for st in stufen for s in st.values() if s]
    status = "fehler" if "schlecht" in alle else ("warnung" if "mittel" in alle else "bestanden")
    lcp = max(r["lcp_ms"] for r in mobil) / 1000
    cls = max(r.get("cls") or 0 for r in mobil)
    tbt = max(r.get("tbt_ms") or 0 for r in mobil)
    inp = [r["inp_ms"] for r in mobil if r.get("inp_ms") is not None]
    befund = (f"Höchstwerte (Labor, mobil): LCP {zahl(lcp, 1)} s, CLS {zahl(cls, 2)}, TBT {zahl(tbt)} ms; "
              + (f"INP {zahl(max(inp))} ms (Felddaten)" if inp else "INP: keine Felddaten"))
    betroffen = [r["url"] for r, st in zip(mobil, stufen, strict=True) if {"mittel", "schlecht"} & set(st.values())]
    return _pruefung("cwv", "performance", name, status, befund, betroffen)


# --- Sichtbarkeit (nur Info) -----------------------------------------------------------------------------------

def p_sichtbarkeit(suche: dict | None, konfig) -> list[dict]:
    sk = konfig["sichtbarkeit"]
    if not suche or not suche.get("bis"):
        return [_pruefung("klicktrend", "sichtbarkeit", "Klicktrend (28 Tage)", "nicht_geprueft",
                          "Noch keine Daten der Search Console."),
                _pruefung("ctr", "sichtbarkeit", "Klickrate (CTR)", "nicht_geprueft", "Noch keine Daten der Search Console.")]
    z = suche["zeitraeume"]["28"]
    k, kv = z["aktuell"]["klicks"], z["vorher"]["klicks"]
    veraenderung = None if not kv else (k - kv) / kv * 100
    befund = f"{zahl(k)} Klicks in 28 Tagen (Vorzeitraum {zahl(kv)}" + (
        f", {'+' if veraenderung >= 0 else '−'}{zahl(abs(veraenderung))} %)" if veraenderung is not None else ")")
    status = "info"
    if sk.get("bewerten"):
        if k + kv < sk["mindestklicks"]:
            befund += " – zu wenig Daten"
        elif veraenderung is not None and veraenderung < sk["klicktrend_fehler_prozent"]:
            status = "fehler"
        elif veraenderung is not None and veraenderung < sk["klicktrend_warnung_prozent"]:
            status = "warnung"
        else:
            status = "bestanden"
    trend = _pruefung("klicktrend", "sichtbarkeit", "Klicktrend (28 Tage)", status, befund)
    schwach = [s for s in suche.get("seiten", []) if s["impressionen"] >= sk["ctr_min_impressionen"]
               and s["position"] is not None and s["position"] <= sk["ctr_max_position"]
               and (s["ctr"] or 0) < sk["ctr_warnung_prozent"]]
    viele = [s for s in suche.get("seiten", []) if s["impressionen"] >= sk["ctr_min_impressionen"]]
    if not viele:
        befund = f"Keine Seite mit mindestens {sk['ctr_min_impressionen']} Impressionen in 28 Tagen"
    else:
        befund = (f"{len(schwach)} Seite(n) mit vielen Impressionen und niedriger CTR" if schwach
                  else f"{len(viele)} Seite(n) mit vielen Impressionen, CTR in Ordnung")
    status = "info"
    if sk.get("bewerten") and viele:
        status = "warnung" if schwach else "bestanden"
    return [trend, _pruefung("ctr", "sichtbarkeit", "Klickrate (CTR)", status, befund, [s["seite"] for s in schwach])]


# --- Score ------------------------------------------------------------------------------------------------------

def score(pruefungen: list[dict], konfig) -> dict:
    """Teilwerte je Bereich und Gesamt (A3). Bereiche ohne bewertete Prüfung bleiben leer und zählen nicht."""
    teil: dict[str, Fraction | None] = {}
    for b in SCORE_BEREICHE:
        punkte = [PUNKTE[p["status"]] for p in pruefungen if p["bereich"] == b and p["status"] in PUNKTE]
        teil[b] = Fraction(sum(punkte), len(punkte)) if punkte else None
    werte = [v for v in teil.values() if v is not None]
    gesamt = sum(werte, Fraction(0)) / len(werte) if werte else None
    g = runden(gesamt)
    s = konfig["score"]
    if g is None:
        einstufung = None
    elif g >= s["gut_ab"]:
        einstufung = "gut"
    elif g >= s["handlungsbedarf_ab"]:
        einstufung = "handlungsbedarf"
    else:
        einstufung = "kritisch"
    return {"gesamt": g, "einstufung": einstufung, "einstufung_text": EINSTUFUNG.get(einstufung),
            "teilwerte": {b: runden(v) for b, v in teil.items()}, "ziel": s["ziel"],
            "bis_ziel": None if g is None else max(0, s["ziel"] - g),
            "bewertet": sum(1 for p in pruefungen if p["status"] in PUNKTE and p["bereich"] in SCORE_BEREICHE)}


# --- Suchleistung (Search Console) -----------------------------------------------------------------------------

def suchleistung(db, speicher) -> dict | None:
    """Zeiträume 7, 28, 90 Tage bis zum letzten Tag mit Daten, je mit gleich langem Vorzeitraum."""
    bis_text = speicher.gsc_letzter_tag(db)
    if not bis_text:
        return None
    bis = date.fromisoformat(bis_text)
    out: dict = {"bis": bis_text, "zeitraeume": {}}
    for n in (7, 28, 90):
        von = bis - timedelta(days=n - 1)
        vb, vv = von - timedelta(days=1), von - timedelta(days=n)
        a = speicher.gsc_summen(db, "gsc_tage", von.isoformat(), bis_text)
        v = speicher.gsc_summen(db, "gsc_tage", vv.isoformat(), vb.isoformat())
        out["zeitraeume"][str(n)] = {"von": von.isoformat(), "aktuell": a, "vorher": v,
                                     "vorher_von": vv.isoformat(), "vorher_bis": vb.isoformat()}
    z = out["zeitraeume"]["28"]
    seiten_a = {r["seite"]: r for r in speicher.gsc_summen(db, "gsc_seiten", z["von"], bis_text, "seite")}
    seiten_v = {r["seite"]: r for r in speicher.gsc_summen(db, "gsc_seiten", z["vorher_von"], z["vorher_bis"], "seite")}
    out["seiten"] = sorted(({"seite": s, "klicks": r["klicks"], "impressionen": r["impressionen"], "ctr": r["ctr"],
                             "position": r["position"], "klicks_vorher": (seiten_v.get(s) or {}).get("klicks", 0)}
                            for s, r in seiten_a.items()), key=lambda x: (-x["klicks"], -x["impressionen"], x["seite"]))[:200]
    out["begriffe"] = sorted(({"begriff": r["begriff"], "klicks": r["klicks"], "impressionen": r["impressionen"],
                               "ctr": r["ctr"], "position": r["position"]}
                              for r in speicher.gsc_summen(db, "gsc_begriffe", z["von"], bis_text, "begriff")),
                             key=lambda x: (-x["klicks"], -x["impressionen"], x["begriff"]))[:200]
    von90 = bis - timedelta(days=179)
    out["verlauf"] = [{"datum": r["datum"], "klicks": r["klicks"], "impressionen": r["impressionen"]}
                      for r in speicher.gsc_reihe(db, von90.isoformat(), bis_text)]
    return out


# --- Bericht ----------------------------------------------------------------------------------------------------

def _gekappt(probleme: list[dict]) -> tuple[list[dict], dict]:
    je = Counter(p["art"] for p in probleme)
    gesehen: Counter = Counter()
    out = []
    for p in sorted(probleme, key=lambda p: (SCHWERE.index(p["schweregrad"]), p["art"], p["url"])):
        gesehen[p["art"]] += 1
        if gesehen[p["art"]] <= HOECHSTENS_JE_ART:
            out.append(p)
    return out, dict(je)


def indexierung_liste(crawl, insp, konfig) -> list[dict]:
    """Je Seite im Umfang: Status (indexiert, nicht indexiert, wartet auf Google, beabsichtigt, noch nicht geprüft),
    Grund, Prüfdatum."""
    from .google import abdeckung_deutsch
    out = []
    crawl_zeit = (crawl or {}).get("zeit")
    for u, s in (crawl or {}).get("seiten", {}).items():
        r = insp.get(u)
        if s.get("status") == 200 and s.get("noindex"):
            st, grund = "beabsichtigt", "noindex (beabsichtigt)"
        elif r and r.get("verdict") == "PASS":
            st, grund = "indexiert", abdeckung_deutsch(r.get("abdeckung"))
        elif r and s.get("status") == 200 and s.get("indexierbar") and google_veraltet(r, crawl_zeit):
            besuch = google_besuch(r)
            st, grund = "wartet", (f"{abdeckung_deutsch(r.get('abdeckung'))} – Stand von Google vom {besuch:%d.%m.%Y}, "
                                   "heute indexierbar")
        elif r:
            st, grund = "nicht_indexiert", abdeckung_deutsch(r.get("abdeckung"))
        elif s.get("status") == 200 and s.get("indexierbar"):
            st, grund = "ungeprueft", ""
        else:
            st, grund = "nicht_indexierbar", _status_text(s) if _fehlerstatus(s) else ("Weiterleitung" if s.get("kette") else "")
        out.append({"url": u, "art": s.get("art"), "lang": s.get("lang"), "status": st, "grund": grund,
                    "geprueft": (r or {}).get("zeit"), "letzter_crawl": (r or {}).get("letzter_crawl")})
    return sorted(out, key=lambda x: (INDEX_REIHENFOLGE.index(x["status"]), x["url"]))


INDEX_REIHENFOLGE = ("nicht_indexiert", "nicht_indexierbar", "wartet", "ungeprueft", "indexiert", "beabsichtigt")


def _psi_mittel(psi: list[dict], strategie: str) -> int | None:
    """Mittlere Leistung (0–100) einer Strategie über alle Messungen des letzten PageSpeed-Laufs."""
    werte = [r["leistung"] for r in psi if r["strategie"] == strategie and r.get("leistung") is not None]
    return runden(Fraction(sum(werte), len(werte))) if werte else None


def erstellen(db, konfig: dict, jetzt: datetime, laeufe: list[dict] | None = None) -> dict:
    """Alle Prüfungen aus dem gespeicherten Verlauf rechnen und den Bericht für die Anzeige zusammenstellen."""
    from . import speicher
    crawl = speicher.letzter_crawl(db)
    insp = speicher.inspektion_letzte(db)
    psi = speicher.pagespeed_letzter_lauf(db)
    gsc_sm = speicher.gsc_sitemaps_letzte(db)
    suche = suchleistung(db, speicher)
    vorher = speicher.vorletzter_crawl(db) if crawl else None
    pr = [p_indexierungsstatus(crawl, insp, konfig), p_sitemap_erreichbar(crawl, gsc_sm), p_sitemap_inhalt(crawl, vorher),
          p_robots(crawl), p_canonical(crawl, insp, konfig), p_hreflang(crawl, konfig), p_http_status(crawl),
          p_links(crawl), p_weiterleitungen(crawl), p_verwaist(crawl), *p_onpage(crawl, konfig),
          p_strukturierte_daten(crawl, insp, konfig), p_https(crawl, konfig),
          p_mobil(crawl, psi), p_pagespeed(psi, konfig), p_cwv(psi, konfig), *p_sichtbarkeit(suche, konfig)]
    sc = score(pr, konfig)
    hist = speicher.wochen(db, 12)
    woche = "{}-W{:02d}".format(*jetzt.isocalendar()[:2])
    vorwoche = next((w for w in reversed(hist) if w["woche"] < woche and w["score"] is not None), None)
    sc["vorwoche"] = vorwoche["score"] if vorwoche else None
    sc["veraenderung"] = None if sc["gesamt"] is None or vorwoche is None else sc["gesamt"] - vorwoche["score"]
    sc["verlauf"] = [{"woche": w["woche"], "score": w["score"]} for w in hist]

    probleme_alle = [p for x in pr for p in x.pop("probleme")]
    technik, technik_arten = _gekappt(probleme_alle)
    idx = indexierung_liste(crawl, insp, konfig)
    n_idx = Counter(x["status"] for x in idx)
    gruende = Counter((x["grund"].split(" – Stand von Google")[0] + (" (wartet auf erneuten Besuch)" if x["status"] == "wartet" else ""),
                       x["status"]) for x in idx if x["status"] in ("nicht_indexiert", "wartet", "beabsichtigt"))
    befunde = onpage_befunde(crawl, konfig) if crawl else {}
    from . import empfehlungen
    befunde_liste = empfehlungen.ableiten(crawl, insp, psi, pr, probleme_alle, konfig, befunde)
    seiten = (crawl or {}).get("seiten", {})
    onp_gruppen = Counter((k, seiten[u].get("art")) for u, ks in befunde.items() for k in ks)
    beispiele: dict = defaultdict(list)
    for u, ks in sorted(befunde.items()):
        for k in ks:
            gruppe = beispiele[(k, seiten[u].get("art"))]
            if len(gruppe) < 5:
                gruppe.append(u)
    sitemap_google = sitemap_gelesen(gsc_sm)
    g = konfig["grenzwerte"]
    bericht = {
        "version": 1, "zeit": jetzt.isoformat(timespec="seconds"), "domain": konfig["domain"],
        "crawl_zeit": (crawl or {}).get("zeit"), "crawl_abgebrochen": (crawl or {}).get("abgebrochen"),
        "sitemap_google": sitemap_google.isoformat(timespec="minutes") if sitemap_google else None,
        "score": sc,
        "pruefungen": pr,
        "zusammenfassung": {k: sum(1 for p in pr if p["status"] == k and p["bereich"] in SCORE_BEREICHE)
                            for k in ("fehler", "warnung", "bestanden", "nicht_geprueft")},
        "kennzahlen": {
            "gepruefte_urls": len(seiten), "indexiert": n_idx["indexiert"],
            "nicht_indexiert": n_idx["nicht_indexiert"] + n_idx["wartet"], "wartet_auf_google": n_idx["wartet"],
            "nicht_indexierbar": n_idx["nicht_indexierbar"],
            "beabsichtigt": n_idx["beabsichtigt"], "noch_nicht_geprueft": n_idx["ungeprueft"],
            "technische_fehler": sum(technik_arten.values()), "meta_probleme": sum(
                1 for ks in befunde.values() if {"t_fehlt", "t_laenge", "t_doppelt", "d_fehlt", "d_laenge", "d_doppelt"} & set(ks)),
            "pagespeed_mobil": _psi_mittel(psi, "mobile"), "pagespeed_desktop": _psi_mittel(psi, "desktop")},
        "indexierung": {"urls": idx, "anzahl": {k: n_idx[k] for k in INDEX_REIHENFOLGE},
                        "gruende": [{"grund": gr or "ohne Angabe", "anzahl": n, "beabsichtigt": st == "beabsichtigt"}
                                    for (gr, st), n in gruende.most_common()]},
        "technik": {"probleme": technik, "arten": technik_arten},
        "onpage": {"kategorien": {k: sum(1 for ks in befunde.values() if k in ks) for k in ONP_KATEGORIEN},
                   "gruppen": [{"kategorie": k, "kategorie_text": ONP_KATEGORIEN[k], "art": a, "anzahl": n,
                                "beispiele": beispiele[(k, a)]} for (k, a), n in onp_gruppen.most_common()],
                   "urls": [{"url": u, "art": seiten[u].get("art"), "lang": seiten[u].get("lang"), "probleme": ks,
                             "title": seiten[u].get("title"), "title_laenge": len(seiten[u].get("title") or ""),
                             "description_laenge": len(seiten[u].get("description") or ""), "h1": seiten[u].get("h1")}
                            for u, ks in sorted(befunde.items())]},
        "performance": {"messungen": [{**r, "ampeln": cwv_ampeln(r, g)} for r in psi]},
        "suche": suche,
        "laeufe": laeufe or [],
        "wochen": speicher.wochen_alle(db),                     # Verlauf, unbefristet (A19)
        "befunde": {"liste": befunde_liste, "quellen": empfehlungen.quellen(crawl, insp, psi)},
    }
    return bericht


def schreiben(pfad: Path, bericht: dict) -> None:
    pfad = Path(pfad)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_name(f".{pfad.name}.tmp")
    tmp.write_text(json.dumps(bericht, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, pfad)
