"""Showcase-Seite „SEO-Agent“ (seit 0.42; Release_25 des Design-Chats, Entwurf Showcase_G_SEO_Agent; docs/10_SEO_Agent.md,
Abschnitt 9.3).

Öffentlich, mit echten Daten, nur lesend (Entscheid A1): Die Seite liest bericht.json und empfehlungen.json, die der
SEO-Agent im Container soccer-import schreibt (/import/seo, in den Website-Containern nur lesbar). Sie ändert nichts;
der Status einer Empfehlung wird nur im internen Dashboard gesetzt. Notizen aus dem Dashboard erscheinen nie.

Ohne JavaScript (Entscheid A2): Bereiche, Filter, Blättern und die Detailspalte einer URL sind Links mit
Abfrageparametern (?bereich=, ?filter=, ?seite=, ?url= …). Alle Parameter werden hier geprüft und auf erlaubte Werte
zurückgeführt (parameter); unbekannte Werte fallen auf den Standard zurück. Je Liste höchstens 50 Zeilen (A18).

Sprache (A7): Deutsch mit ß (Entscheid T5), Englisch. Die Befundsätze im Bericht gibt es nur auf Deutsch; Englisch
zeigt dafür die Regeltexte der Empfehlungen (empfehlungen.REGELN) oder eine kurze Angabe zum Status.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from seo_agent.pruefungen import dezimal

from .texte import t

BEREICHE = ("uebersicht", "indexierung", "technik", "onpage", "suche", "performance", "empfehlungen")
SCORE_BEREICHE = ("indexierung", "technik", "onpage", "performance")
INDEX_STATUS = ("nicht_indexiert", "nicht_indexierbar", "wartet", "ungeprueft", "indexiert", "beabsichtigt")
SCHWERE = ("hoch", "mittel", "niedrig")
ONP = ("t_fehlt", "t_doppelt", "t_laenge", "d_fehlt", "d_doppelt", "d_laenge", "h1_fehlt", "h1_mehrere", "alt")
PSI_STUFEN = ("gut", "mittel", "schlecht")
EMP_STATUS = ("offen", "in_arbeit", "belassen", "erledigt")
ZEITRAEUME = ("7", "28", "90")
PRO_SEITE = 50                                   # Zeilen je Seite einer Liste (Entscheid A18)
FILTER = {"indexierung": ("alle",) + INDEX_STATUS, "technik": ("alle",) + SCHWERE, "onpage": ("alle",) + ONP,
          "performance": ("alle",) + PSI_STUFEN}
STANDARD = {"bereich": "uebersicht", "filter": "alle", "prio": "alle", "status": "aktiv", "grund": "", "seite": "1",
            "bseite": "1", "zeitraum": "28", "url": ""}
# Reihenfolge der Parameter in den Links (stabil, damit gleiche Ansichten gleiche Adressen haben)
REIHENFOLGE = ("bereich", "filter", "prio", "status", "grund", "zeitraum", "seite", "bseite", "url")

# Farbklassen der Chips (Entwurf: ok, bad, warn, info, mute)
TON_PRUEFUNG = {"bestanden": "ok", "warnung": "warn", "fehler": "bad", "nicht_geprueft": "mute", "info": "info"}
TON_INDEX = {"indexiert": "ok", "nicht_indexiert": "bad", "nicht_indexierbar": "bad", "wartet": "warn",
             "ungeprueft": "mute", "beabsichtigt": "info"}
TON_SCHWERE = {"hoch": "bad", "mittel": "warn", "niedrig": "mute"}
TON_EMP = {"offen": "mute", "in_arbeit": "info", "erledigt": "ok", "belassen": "mute"}
TON_PSI = {"gut": "ok", "mittel": "warn", "schlecht": "bad", None: "mute"}

# Problemarten des Berichts (technik.probleme) auf Englisch
ART_EN = {"Defekter interner Link": "Broken internal link", "Defekter externer Link": "Broken external link",
          "Defekte Sprungmarke": "Broken anchor link", "Weiterleitungskette": "Redirect chain",
          "Weiterleitung": "Linked redirect", "Verwaiste Seite": "Orphan page", "HTTPS": "HTTPS",
          "Gemischte Inhalte": "Mixed content", "Sitemap": "Sitemap", "robots.txt": "robots.txt",
          "Canonical": "Canonical", "Nicht erreichbar": "Not reachable", "hreflang": "hreflang",
          "Strukturierte Daten": "Structured data"}
# Ausschlussgründe von Google (Deutsch im Bericht) zurück auf Englisch (Begriffe der Search Console)
GRUND_EN = {"Eingereicht und indexiert": "Submitted and indexed",
            "Indexiert, nicht in der Sitemap eingereicht": "Indexed, not submitted in sitemap",
            "Indexiert, obwohl durch robots.txt blockiert": "Indexed, though blocked by robots.txt",
            "Gecrawlt – zurzeit nicht indexiert": "Crawled – currently not indexed",
            "Gefunden – zurzeit nicht indexiert": "Discovered – currently not indexed",
            "Google unbekannt": "URL is unknown to Google", "Durch „noindex“ ausgeschlossen": "Excluded by ‘noindex’ tag",
            "Durch robots.txt blockiert": "Blocked by robots.txt", "Seite mit Weiterleitung": "Page with redirect",
            "Nicht gefunden (404)": "Not found (404)", "Serverfehler (5xx)": "Server error (5xx)", "Soft 404": "Soft 404",
            "Duplikat ohne vom Nutzer festgelegte kanonische Seite": "Duplicate without user-selected canonical",
            "Duplikat – Google hat eine andere kanonische Seite gewählt":
                "Duplicate, Google chose different canonical than user",
            "Alternative Seite mit richtigem kanonischen Tag": "Alternate page with proper canonical tag",
            "Blockiert wegen nicht autorisierter Anfrage (401)": "Blocked due to unauthorised request (401)",
            "Blockiert wegen verbotenem Zugriff (403)": "Blocked due to access forbidden (403)",
            "Weiterleitungsfehler": "Redirect error", "noindex (beabsichtigt)": "noindex (intended)",
            "Weiterleitung": "Redirect", "ohne Angabe": "not specified"}
# Der Bericht schreibt Schweizer „ss“ (Dashboard); die Website schreibt ß (Entscheid T5). Nur bekannte Wörter.
SZ = {"ausserhalb": "außerhalb", "Ausserhalb": "Außerhalb", "gross": "groß", "Gross": "Groß", "grösser": "größer",
      "Grösse": "Größe", "Massnahme": "Maßnahme"}


def _json(p: Path):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def laden(import_dir: Path) -> tuple[dict | None, dict | None]:
    """bericht.json und empfehlungen.json aus /import/seo (None, wenn noch nicht vorhanden oder nicht lesbar)."""
    from seo_agent import einstellungen as SE
    ordner = SE.ordner(Path(import_dir))
    return _json(ordner / SE.BERICHT), _json(ordner / "empfehlungen.json")


# --- Parameter ------------------------------------------------------------------------------------------------------

def _zahl_param(wert: str, hoechstens: int = 10000) -> str:
    return wert if wert.isdigit() and 1 <= int(wert) <= hoechstens else "1"


def parameter(werte: dict) -> dict:
    """Abfrageparameter (parse_qs) → geprüfte Werte. Nur erlaubte Werte; alles andere fällt auf den Standard zurück,
    damit beliebige Adressen weder Fehler noch neue Einträge im Seitenspeicher erzeugen."""
    roh = {k: ((werte.get(k) or [""])[0] or "").strip() for k in STANDARD}
    p = dict(STANDARD)
    p["bereich"] = roh["bereich"] if roh["bereich"] in BEREICHE else STANDARD["bereich"]
    erlaubt = FILTER.get(p["bereich"], ("alle",))
    p["filter"] = roh["filter"] if roh["filter"] in erlaubt else "alle"
    if p["bereich"] == "empfehlungen":
        p["prio"] = roh["prio"] if roh["prio"] in ("alle",) + SCHWERE else "alle"
        p["status"] = roh["status"] if roh["status"] in ("aktiv", "alle") + EMP_STATUS else "aktiv"
    if p["bereich"] == "indexierung" and roh["grund"].isdigit() and int(roh["grund"]) < 100:
        p["grund"] = roh["grund"]
    if p["bereich"] == "suche":
        p["zeitraum"] = roh["zeitraum"] if roh["zeitraum"] in ZEITRAEUME else "28"
        p["bseite"] = _zahl_param(roh["bseite"])
    p["seite"] = _zahl_param(roh["seite"])
    u = roh["url"]
    if u.startswith("/") and len(u) <= 300 and all(c.isalnum() or c in "/-_.~%" for c in u):
        p["url"] = u
    return p


# Seit 0.47 (Code-Prüfung Paket 2, Befund 1): bekannte Adressen und Seitenzahlen des aktuellen Berichts, je Dateistand
# einmal gelesen. Vorher erzeugte jede erfundene Adresse (?url=/x1 …) und jede Seitenzahl bis 10’000 einen eigenen
# Eintrag im Seitenspeicher und eine eigene Rechnung.
_GRENZEN: tuple = (None, (frozenset(), {}))


def _dateistand(p: Path) -> tuple | None:
    try:
        s = p.stat()
    except OSError:
        return None
    return s.st_mtime_ns, s.st_size


def _seitenzahl(n: int) -> int:
    return max(1, -(-n // PRO_SEITE))


def grenzen(import_dir: Path) -> tuple[frozenset, dict]:
    """(bekannte URL-Pfade, höchste Seitenzahl je Liste) aus bericht.json und empfehlungen.json. Die Seitenzahl gilt
    für die ungefilterte Liste; ein Filter kann sie nur verkleinern (blaettern zeigt dann die letzte Seite)."""
    global _GRENZEN
    from seo_agent import einstellungen as SE
    ordner = SE.ordner(Path(import_dir))
    stand = (_dateistand(ordner / SE.BERICHT), _dateistand(ordner / "empfehlungen.json"))
    if _GRENZEN[0] == stand:
        return _GRENZEN[1]
    b, e = laden(import_dir)
    b = b or {}
    idx = (b.get("indexierung") or {}).get("urls") or []
    technik = (b.get("technik") or {}).get("probleme") or []
    onp = [u for u in (b.get("onpage") or {}).get("urls") or [] if u.get("probleme")]
    messungen = (b.get("performance") or {}).get("messungen") or []
    suche = b.get("suche") or {}
    urls = ([u.get("url") for u in idx] + [u.get("url") for u in onp] + [m.get("url") for m in messungen]
            + [x.get("url") for x in technik] + [r.get("seite") for r in suche.get("seiten") or []])
    bekannt = frozenset(pfad(u) for u in urls if isinstance(u, str) and u)
    seiten = {"indexierung": _seitenzahl(len(idx)), "technik": _seitenzahl(len(technik)),
              "onpage": _seitenzahl(len(onp)),
              "performance": _seitenzahl(len({m.get("url") for m in messungen if m.get("leistung") is not None})),
              "empfehlungen": _seitenzahl(len((e or {}).get("liste") or [])),
              "suche": _seitenzahl(len(suche.get("seiten") or [])),
              "suche_begriffe": _seitenzahl(len(suche.get("begriffe") or []))}
    _GRENZEN = (stand, (bekannt, seiten))
    return _GRENZEN[1]


def eingrenzen(p: dict, import_dir: Path) -> dict:
    """Geprüfte Parameter (parameter) an den aktuellen Bericht anpassen: url nur, wenn die Adresse im Bericht vorkommt;
    seite/bseite höchstens bis zur letzten Seite der Liste; die Übersicht hat keine Seiten. So gibt es je Datenstand nur
    endlich viele Ansichten (Schlüssel im Seitenspeicher), egal welche Adressen aufgerufen werden."""
    bekannt, seiten = grenzen(import_dir)
    q = dict(p)
    if q["url"] and q["url"] not in bekannt:
        q["url"] = ""
    q["seite"] = str(min(int(q["seite"]), seiten.get(q["bereich"], 1)))
    q["bseite"] = str(min(int(q["bseite"]), seiten["suche_begriffe"])) if q["bereich"] == "suche" else "1"
    return q


def abfrage(p: dict, **neu) -> str:
    """Link („<basis>?bereich=…“) aus den aktuellen Parametern mit Änderungen; die Adresse der Seite steht in
    p["_basis"] (nur beim Erzeugen der Seite, nie im Schlüssel des Seitenspeichers). Wechselt der
    Bereich, beginnen Filter und Blättern von vorn; die Detailspalte schliesst sich, wenn url="" gesetzt ist."""
    q = dict(p)
    if "bereich" in neu and neu["bereich"] != p["bereich"]:
        q = dict(STANDARD, _basis=p.get("_basis", ""))
    if any(k in neu for k in ("filter", "prio", "status", "grund", "zeitraum")):
        q["seite"] = q["bseite"] = "1"
    q.update(neu)
    paare = [(k, q[k]) for k in REIHENFOLGE if q.get(k) and q[k] != STANDARD[k]]
    return q.get("_basis", "") + (("?" + urlencode(paare, safe="/")) if paare else "")


# --- Formate -------------------------------------------------------------------------------------------------------

def zahl(n, lang: str, stellen: int = 0) -> str:
    """Zahl in der Schreibweise der Sprache, kaufmännisch gerundet (seit 0.44; vorher rundete round() 2,5 auf 2)."""
    if n is None:
        return "–"
    text = f"{dezimal(n, stellen):,}"
    if lang == "de":
        return text.replace(",", "’").replace(".", ",")
    return text


def prozent(n, lang: str, stellen: int = 1) -> str:
    if n is None:
        return "–"
    return zahl(n, lang, stellen) + (" %" if lang == "de" else "%")


def veraenderung(jetzt, vorher, lang: str) -> tuple[str, str]:
    """Veränderung in Prozent mit Vorzeichen (−, ±, +) und Farbton; ohne Vorzeitraum „–“."""
    if not vorher or jetzt is None:
        return "–", "mute"
    d = (Fraction(jetzt) / Fraction(vorher) - 1) * 100        # seit 0.44 exakt: 1’025 statt 1’000 ist +3 %, nicht +2 %
    if d > 0.5:
        zeichen = "+"
    elif d < -0.5:
        zeichen = "−"
    else:
        zeichen = "±"
    if d > 1:
        ton = "ok"
    elif d < -1:
        ton = "bad"
    else:
        ton = "mute"
    return zeichen + prozent(abs(d), lang, 0), ton


def zeit_text(iso: str | None, lang: str, uhr: bool = True) -> str:
    if not iso:
        return "–"
    try:
        z = datetime.fromisoformat(iso)
    except ValueError:
        return "–"
    from .showcase import datum
    text = datum(z.date(), lang)
    return f"{text}, {z:%H:%M}" if uhr else text


def pfad(url: str | None) -> str:
    """Nur der Pfad einer Adresse der eigenen Website (die Domain steht nicht in jeder Zeile)."""
    if not url:
        return "–"
    s = urlsplit(url)
    return (s.path or "/") + (f"#{s.fragment}" if s.fragment else "")


def hochdeutsch(text: str) -> str:
    for alt, neu in SZ.items():
        text = text.replace(alt, neu)
    return text


def breite(wert, gesamt=100) -> int:
    """Balkenbreite 0–100 (CSS-Klasse bw-N; die Sicherheitsrichtlinie erlaubt keine eingebetteten Stile)."""
    if not gesamt or wert is None:
        return 0
    return max(0, min(100, round(100 * wert / gesamt)))


def ton_score(wert) -> str:
    if wert is None:
        return "mute"
    if wert >= 80:
        return "ok"
    return "warn" if wert >= 60 else "bad"


def _psi_stufe(leistung) -> str | None:
    """Stufe der PageSpeed-Leistung (0–100): gut ab 90, mittel ab 50, sonst schlecht; None ohne Messung."""
    if leistung is None:
        return None
    if leistung >= 90:
        return "gut"
    return "mittel" if leistung >= 50 else "schlecht"


def blaettern(liste: list, seite: str) -> tuple[list, dict]:
    """Eine Seite einer Liste (50 Zeilen) und die Angaben zum Blättern."""
    n = len(liste)
    seiten = max(1, -(-n // PRO_SEITE))
    s = min(int(seite), seiten)
    von = (s - 1) * PRO_SEITE
    return liste[von:von + PRO_SEITE], {"seite": s, "seiten": seiten, "von": von + 1 if n else 0,
                                        "bis": min(von + PRO_SEITE, n), "n": n}


# --- Texte aus Bericht und Regeln ---------------------------------------------------------------------------------

def grund_text(grund: str, lang: str) -> str:
    if not grund:
        return "–"
    if lang == "de":
        return grund
    if grund in GRUND_EN:
        return GRUND_EN[grund]
    if " – Stand von Google vom " in grund:                       # wartet auf Google (Regel B5)
        vorne, hinten = grund.split(" – Stand von Google vom ", 1)
        tag = hinten.split(",", 1)[0]
        try:
            from .showcase import datum
            tag = datum(datetime.strptime(tag, "%d.%m.%Y").date(), "en")
        except ValueError:
            pass
        return f"{GRUND_EN.get(vorne, vorne)} – Google’s data from {tag}, indexable today"
    return grund.replace("Fehler", "Error")


def art_text(art: str, lang: str) -> str:
    if lang == "de":
        return art
    if art.startswith("Fehler "):
        return "Error " + art.removeprefix("Fehler ")
    return ART_EN.get(art, art)


def regel_texte(p: dict, lang: str, domain: str = "") -> tuple[str, str]:
    """(Befund, Maßnahme) eines Einzelbefunds: Deutsch der genaue Befund des Berichts und die Maßnahme der Regel,
    Englisch beides aus der Regel."""
    from seo_agent import empfehlungen as EM
    r = EM.REGELN.get(EM.regel_fuer(p) or "")
    ohne = lambda text: text if "{" not in text else ""     # noqa: E731 - Regeltext mit Platzhaltern: hier ohne Werte
    befund = hochdeutsch(p.get("befund") or "") if lang == "de" else (ohne(r["en"][0]) if r else "")
    if domain:                                              # Adressen der eigenen Website nur als Pfad
        befund = befund.replace(domain.rstrip("/") + "/", "/")
    return befund, ohne(r[lang][1]) if r else ""


def seitentyp(art: str | None, lang: str) -> str:
    from seo_agent import empfehlungen as EM
    if not art:
        return "–"
    return EM.ART.get(art, (art, art))[0 if lang == "de" else 1]


# --- Ansicht ------------------------------------------------------------------------------------------------------

ICONS = {"uebersicht": "M3 11l9-8 9 8M5 9.5V20h14V9.5", "indexierung": "M6 3h9l4 4v14H6zM14 3v5h5",
         "technik": "M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.4 2.4-2.6-.6-.6-2.6z",
         "onpage": "M4 5h16M4 10h10M4 15h16M4 20h8", "suche": "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4",
         "performance": "M4 17a8 8 0 0 1 16 0M12 17l4-5",
         "empfehlungen": "M9 18h6M10 21h4M12 3a6 6 0 0 0-3 11c.6.5 1 1.3 1 2h4c0-.7.4-1.5 1-2a6 6 0 0 0-3-11z"}


def ansicht(import_dir: Path, lang: str, p: dict, jetzt: datetime, basis: str = "") -> dict:
    """Alle Werte der Seite für die Vorlage showcase/seo.html. basis: Adresse der Seite (für die Links)."""
    b, e = laden(import_dir)
    p = {**p, "_basis": basis, "_domain": (b or {}).get("domain") or ""}
    tx = lambda k, **w: t(f"showcase.seo.{k}", lang, **w)   # noqa: E731
    v: dict = {"p": p, "leer": b is None}
    if b is None:
        return v
    sc = b.get("score") or {}
    k = b.get("kennzahlen") or {}
    idx = b.get("indexierung") or {}
    technik = (b.get("technik") or {}).get("probleme") or []
    onp_urls = [u for u in (b.get("onpage") or {}).get("urls") or [] if u.get("probleme")]
    messungen = (b.get("performance") or {}).get("messungen") or []
    suche = b.get("suche")
    liste = list((e or {}).get("liste") or [])
    aktiv = [x for x in liste if x["status"] in ("offen", "in_arbeit")]
    bekannt = frozenset(pfad(u["url"]) for u in idx.get("urls") or [])

    # Performance je URL (mobil und Desktop zusammen)
    psi: dict[str, dict] = {}
    for m in messungen:
        if m.get("leistung") is None:
            continue
        r = psi.setdefault(m["url"], {"url": m["url"], "art": m.get("art")})
        r["mobil" if m.get("strategie") == "mobile" else "desktop"] = m
    for r in psi.values():
        r["stufe"] = _psi_stufe((r.get("mobil") or {}).get("leistung"))

    # Kopf und Seitenleiste
    laeufe = b.get("laeufe") or []
    gesamt = next((x for x in laeufe if x.get("auftrag") == "bericht"), {})
    v["stand"] = zeit_text(b.get("zeit"), lang)
    v["letzter"] = zeit_text(gesamt.get("letzter") or b.get("zeit"), lang)
    v["naechster"] = zeit_text(gesamt.get("naechster"), lang, uhr=False)
    zaehler = {"indexierung": (k.get("nicht_indexiert") or 0) + (k.get("nicht_indexierbar") or 0),
               "technik": len(technik), "onpage": len(onp_urls),
               "performance": sum(1 for r in psi.values() if r["stufe"] in ("mittel", "schlecht")),
               "empfehlungen": len(aktiv)}
    v["nav"] = [{"id": n, "icon": ICONS[n], "text": tx(f"nav_{n}"), "zahl": zahl(zaehler[n], lang) if zaehler.get(n) else "",
                 "aktiv": p["bereich"] == n, "href": abfrage(p, bereich=n)} for n in BEREICHE]
    v["titel"], v["unter"] = tx(f"t_{p['bereich']}"), tx(f"u_{p['bereich']}")

    # Score
    g = sc.get("gesamt")
    ziel = sc.get("ziel") or 85
    if g is None:
        ziel_text = tx("ziel_offen", ziel=ziel)
    elif sc.get("bis_ziel"):
        ziel_text = tx("ziel_fehlt", n=sc.get("bis_ziel"), ziel=ziel)
    else:
        ziel_text = tx("ziel_erreicht", ziel=ziel)
    v["score"] = {"wert": g if g is not None else "–", "ton": ton_score(g),
                  "text": tx(f"einstufung_{sc.get('einstufung')}") if sc.get("einstufung") else tx("score_offen"),
                  "strich": f"{339.29 * (g or 0) / 100:.2f}", "rest": "339.29", "breite": breite(g),
                  "ziel": ziel, "ziel_breite": breite(ziel), "ziel_text": ziel_text,
                  "delta": "" if sc.get("veraenderung") is None else tx(
                      "delta", d=f"{sc['veraenderung']:+d}".replace("-", "−").replace("+0", "±0"))}
    teil = sc.get("teilwerte") or {}
    v["teile"] = [{"text": tx(f"teil_{x}"), "wert": teil.get(x) if teil.get(x) is not None else "–",
                   "breite": breite(teil.get(x)), "ton": ton_score(teil.get(x)), "href": abfrage(p, bereich=x)}
                  for x in SCORE_BEREICHE]
    v["teile"].append({"text": tx("teil_sichtbarkeit"), "wert": None, "info": tx("nicht_im_score"),
                       "href": abfrage(p, bereich="suche")})

    # Kennzahlen der Übersicht
    je_schwere = {s: sum(1 for x in technik if x.get("schweregrad") == s) for s in SCHWERE}
    ohne_meta = sum(1 for u in onp_urls if {"t_fehlt", "d_fehlt"} & set(u["probleme"]))
    geprueft = sum(1 for u in idx.get("urls") or [] if u.get("geprueft"))      # von Google (URL Inspection) geprüft
    v["kpis"] = [
        {"text": tx("k_urls"), "wert": zahl(k.get("gepruefte_urls"), lang),
         "unter": tx("k_urls_u", n=zahl(geprueft, lang), m=zahl(k.get("noch_nicht_geprueft"), lang)),
         "href": abfrage(p, bereich="indexierung")},
        {"text": tx("k_indexiert"), "wert": zahl(k.get("indexiert"), lang),
         "unter": tx("k_indexiert_u", p=prozent(100 * (k.get("indexiert") or 0) / k["gepruefte_urls"], lang, 0)
                     if k.get("gepruefte_urls") else "–"),
         "href": abfrage(p, bereich="indexierung", filter="indexiert")},
        {"text": tx("k_nicht"), "wert": zahl(k.get("nicht_indexiert"), lang),
         "unter": tx("k_nicht_u", w=zahl(k.get("wartet_auf_google") or 0, lang), b=zahl(k.get("beabsichtigt") or 0, lang)),
         "href": abfrage(p, bereich="indexierung", filter="nicht_indexiert")},
        {"text": tx("k_technik"), "wert": zahl(len(technik), lang),
         "unter": tx("k_technik_u", h=je_schwere["hoch"], m=je_schwere["mittel"], n=je_schwere["niedrig"]),
         "href": abfrage(p, bereich="technik")},
        {"text": tx("k_meta"), "wert": zahl(k.get("meta_probleme"), lang), "unter": tx("k_meta_u", n=ohne_meta),
         "href": abfrage(p, bereich="onpage")},
        {"text": tx("k_psi"), "wert": zahl(k.get("pagespeed_mobil"), lang),
         "unter": tx("k_psi_u", n=zahl(k.get("pagespeed_desktop"), lang)), "href": abfrage(p, bereich="performance")}]

    # Prüfungen (22) und Läufe
    zus = b.get("zusammenfassung") or {}
    v["zus"] = [{"text": f"{zus.get(s, 0)} {tx('pz_' + s)}", "ton": TON_PRUEFUNG[s]}
                for s in ("fehler", "warnung", "bestanden", "nicht_geprueft") if zus.get(s)]
    v["pruefungen"] = [_pruefung(x, lang, p, tx) for x in b.get("pruefungen") or []]
    v["pruefung_datum"] = zeit_text(b.get("zeit"), lang, uhr=False)
    v["laeufe"] = [_lauf(x, lang, tx) for x in laeufe]

    # Empfehlungen
    v["emp_zahl"] = {"aktiv": len(aktiv), "hoch": sum(1 for x in aktiv if x["dringlichkeit"] == "hoch")}
    v["top"] = [_empfehlung(x, lang, p, tx, bekannt) for x in aktiv[:5]]
    v["ki"] = _ki_hinweis(liste, tx)

    # Klicks (Übersicht: 28 Tage; Bereich Suche: gewählter Zeitraum)
    v["suche"] = _suche(suche, lang, p, tx)

    bereich = p["bereich"]
    if bereich == "indexierung":
        v["idx"] = _indexierung(b, idx, lang, p, tx)
    elif bereich == "technik":
        v["tech"] = _technik(b, technik, lang, p, tx)
    elif bereich == "onpage":
        v["onp"] = _onpage(b, onp_urls, lang, p, tx)
    elif bereich == "performance":
        v["perf"] = _performance(psi, k, lang, p, tx)
    elif bereich == "empfehlungen":
        v["emp"] = _empfehlungen(e, liste, lang, p, tx, bekannt)

    v["detail"] = None
    if p["url"]:
        v["detail"] = _detail(p["url"], b, idx, technik, onp_urls, psi, suche, liste, lang, p, tx)
    return v


def _haeufigkeit(text: str, lang: str) -> str:
    if lang == "de":
        return text
    for alt, neu in (("Zweimal wöchentlich", "Twice weekly"), ("Wöchentlich", "Weekly"), ("Täglich", "Daily"),
                     ("So", "Sun"), ("Mo", "Mon"), ("Di", "Tue"), ("Mi", "Wed"), ("Do", "Thu"), ("Fr", "Fri"),
                     ("Sa", "Sat")):
        text = text.replace(alt, neu)
    return text


def _lauf(x: dict, lang: str, tx) -> dict:
    """Ein Prüflauf: Name, Häufigkeit, letzter und nächster Lauf, Status (ohne Lauf, in Ordnung, gescheitert)."""
    if x.get("ok") is None:
        ton, chip = "mute", tx("lauf_offen")
    elif x["ok"]:
        ton, chip = "ok", tx("lauf_ok")
    else:
        ton, chip = "bad", tx("lauf_fehler")
    return {"name": tx(f"lauf_{x['auftrag']}") if lang == "en" else x.get("name"),
            "wie": _haeufigkeit(x.get("haeufigkeit") or "", lang),
            "letzter": zeit_text(x.get("letzter"), lang), "naechster": zeit_text(x.get("naechster"), lang),
            "ton": ton, "chip": chip,
            # Ergebnis nur bei Erfolg und nur Deutsch (Fehlertexte erscheinen im Showcase nie)
            "ergebnis": hochdeutsch(x.get("ergebnis") or "") if x.get("ok") and lang == "de" else ""}


def _pruefung(x: dict, lang: str, p: dict, tx) -> dict:
    ziel = "suche" if x["bereich"] == "sichtbarkeit" else x["bereich"]
    if lang == "de":
        ergebnis = hochdeutsch(x.get("befund") or "")
    elif x["status"] == "bestanden":
        ergebnis = tx("pr_ok")
    elif x["status"] == "nicht_geprueft":
        ergebnis = tx("pr_offen")
    elif x["status"] == "info":
        ergebnis = tx("pr_info")
    else:
        n = len(x.get("probleme") or []) or len(x.get("urls") or [])
        ergebnis = tx("pr_betroffen", n=n) if n else tx("pr_siehe")
    return {"name": x["name"] if lang == "de" else tx(f"pr_{x['id']}"), "ton": TON_PRUEFUNG.get(x["status"], "mute"),
            "status": tx(f"pz1_{x['status']}"), "ergebnis": ergebnis, "href": abfrage(p, bereich=ziel)}


def _beispiele(urls: list[str], anzahl: int, lang: str, tx) -> str:
    gezeigt = [pfad(u) for u in urls[:2]]
    mehr = anzahl - len(gezeigt)
    return ", ".join(gezeigt) + (" " + tx("weitere", n=zahl(mehr, lang)) if mehr > 0 else "")


def _empfehlung(x: dict, lang: str, p: dict, tx, bekannt: set | frozenset = frozenset()) -> dict:
    texte = (x.get("texte") or {}).get(lang) or {}
    beispiele = x.get("beispiele") or []
    # Link zur Detailspalte nur für geprüfte Seiten der Website (nicht für defekte oder externe Ziele)
    href = ""
    if beispiele and pfad(beispiele[0]) in bekannt and beispiele[0].startswith(p.get("_domain") or "\0"):
        href = abfrage(p, url=pfad(beispiele[0]))
    return {"prio": tx(f"prio_{x['dringlichkeit']}"), "prio_ton": TON_SCHWERE.get(x["dringlichkeit"], "mute"),
            "status": tx(f"st_{x['status']}"), "status_ton": TON_EMP.get(x["status"], "mute"),
            "titel": texte.get("befund") or "", "massnahme": texte.get("massnahme") or "",
            "bereich": tx(f"teil_{x['bereich']}") if x.get("bereich") in SCORE_BEREICHE else "",
            "art": x.get("art_text") if lang == "de" else x.get("art_text_en"),
            "anzahl": x.get("anzahl") or 0, "orte": _beispiele(beispiele, x.get("anzahl") or 0, lang, tx),
            "href": href, "ki": x.get("formuliert") == "openai",
            "erledigt": zeit_text(x.get("behoben") or x.get("status_zeit"), lang, uhr=False)
            if x["status"] == "erledigt" else ""}


def _ki_hinweis(liste: list, tx) -> str:
    """Wie viele Empfehlungen OpenAI formuliert hat; Meldungen zum Zugang erscheinen im Showcase nie."""
    n = sum(1 for x in liste if x.get("formuliert") == "openai")
    return tx("ki_ja", n=n, m=len(liste)) if n else tx("ki_nein")


def _pfad_kurven(punkte: list[int], hoch: float, b: int = 640, h: int = 200) -> str:
    if len(punkte) < 2 or not hoch:
        return ""
    schritt = b / (len(punkte) - 1)
    return " ".join(f"{'M' if i == 0 else 'L'}{i * schritt:.1f} {h - 6 - (w / hoch) * (h - 16):.1f}"
                    for i, w in enumerate(punkte))


def _suche(s: dict | None, lang: str, p: dict, tx) -> dict | None:
    if not s:
        return None
    zr = p["zeitraum"] if p["bereich"] == "suche" else "28"
    z = (s.get("zeitraeume") or {}).get(zr) or {}
    a, vo = z.get("aktuell") or {}, z.get("vorher") or {}
    reihe = {r["datum"]: r["klicks"] for r in s.get("verlauf") or []}
    n = int(zr)
    jetzt, vorher = [], []
    try:
        bis = date.fromisoformat(s["bis"])
        for i in range(n):
            jetzt.append(reihe.get((bis - timedelta(days=n - 1 - i)).isoformat(), 0))
            vorher.append(reihe.get((bis - timedelta(days=2 * n - 1 - i)).isoformat(), 0))
    except (KeyError, ValueError):
        pass
    hoch = max(jetzt + vorher + [1]) * 1.1
    d_klicks = veraenderung(a.get("klicks"), vo.get("klicks"), lang)
    d_impr = veraenderung(a.get("impressionen"), vo.get("impressionen"), lang)
    out = {"bis": zeit_text(s.get("bis"), lang, uhr=False), "zr": zr,
           "zeitraeume": [{"text": tx("tage", n=x), "aktiv": x == zr, "href": abfrage(p, zeitraum=x)} for x in ZEITRAEUME],
           "klicks": zahl(a.get("klicks"), lang), "d_klicks": d_klicks[0], "d_klicks_ton": d_klicks[1],
           "linie": _pfad_kurven(jetzt, hoch), "vorlinie": _pfad_kurven(vorher, hoch),
           "achse": [zahl(hoch * f, lang) for f in (1, 0.66, 0.33)],
           "kpis": [
               {"text": tx("g_klicks"), "wert": zahl(a.get("klicks"), lang), "d": d_klicks[0], "ton": d_klicks[1]},
               {"text": tx("g_impr"), "wert": zahl(a.get("impressionen"), lang), "d": d_impr[0], "ton": d_impr[1]},
               {"text": tx("g_ctr"), "wert": prozent(a.get("ctr"), lang), "d": tx("vorher_wert", w=prozent(vo.get("ctr"), lang)),
                "ton": "mute"},
               {"text": tx("g_pos"), "wert": zahl(a.get("position"), lang, 1),
                "d": tx("vorher_wert", w=zahl(vo.get("position"), lang, 1)), "ton": "mute"}]}
    out["area"] = out["linie"] + " L640 200 L0 200 Z" if out["linie"] else ""
    if p["bereich"] == "suche":
        seiten, out["seiten_blatt"] = blaettern(s.get("seiten") or [], p["seite"])
        out["seiten"] = [{"pfad": pfad(r["seite"]), "href": abfrage(p, url=pfad(r["seite"])), "klicks": zahl(r["klicks"], lang),
                          "impr": zahl(r["impressionen"], lang), "ctr": prozent(r.get("ctr"), lang),
                          "pos": zahl(r.get("position"), lang, 1),
                          "d": veraenderung(r["klicks"], r.get("klicks_vorher"), lang)} for r in seiten]
        begriffe, out["begriffe_blatt"] = blaettern(s.get("begriffe") or [], p["bseite"])
        out["begriffe"] = [{"begriff": r["begriff"], "klicks": zahl(r["klicks"], lang), "impr": zahl(r["impressionen"], lang),
                            "ctr": prozent(r.get("ctr"), lang), "pos": zahl(r.get("position"), lang, 1)} for r in begriffe]
    return out


def _filterliste(p: dict, werte: list[tuple[str, str, int | None]], schluessel: str = "filter") -> list[dict]:
    return [{"text": text, "zahl": n, "aktiv": p[schluessel] == wert, "href": abfrage(p, **{schluessel: wert})}
            for wert, text, n in werte]


def _indexierung(b: dict, idx: dict, lang: str, p: dict, tx) -> dict:
    urls = idx.get("urls") or []
    anzahl = idx.get("anzahl") or {}
    gesamt = len(urls)
    gruende = list(idx.get("gruende") or [])
    gewaehlt = gruende[int(p["grund"])] if p["grund"] and int(p["grund"]) < len(gruende) else None
    zeilen = [u for u in urls if (p["filter"] == "alle" or u["status"] == p["filter"])
              and (gewaehlt is None or (u.get("grund") or "ohne Angabe") == gewaehlt["grund"])]
    teil, blatt = blaettern(zeilen, p["seite"])
    balken = [{"status": s, "text": tx(f"ix_{s}"), "n": anzahl.get(s, 0), "breite": breite(anzahl.get(s, 0), gesamt),
               "href": abfrage(p, filter=s, grund="")} for s in INDEX_STATUS if anzahl.get(s)]
    return {
        "balken": balken, "gesamt": zahl(gesamt, lang),
        "gruende": [{"text": grund_text(g["grund"], lang), "n": zahl(g["anzahl"], lang),
                     "tag": tx("gr_beabsichtigt") if g.get("beabsichtigt") else tx("gr_pruefen"),
                     "ton": "info" if g.get("beabsichtigt") else "warn", "aktiv": p["grund"] == str(i),
                     "href": abfrage(p, grund="" if p["grund"] == str(i) else str(i), filter="alle")}
                    for i, g in enumerate(gruende)],
        "filter": _filterliste(p, [("alle", tx("alle"), gesamt)]
                               + [(s, tx(f"ix_{s}"), anzahl.get(s, 0)) for s in INDEX_STATUS if anzahl.get(s)]),
        "grund_aktiv": grund_text(gewaehlt["grund"], lang) if gewaehlt else "",
        "grund_weg": abfrage(p, grund=""),
        "zeilen": [{"pfad": pfad(u["url"]), "href": abfrage(p, url=pfad(u["url"])), "typ": seitentyp(u.get("art"), lang),
                    "status": tx(f"ix_{u['status']}"), "ton": TON_INDEX.get(u["status"], "mute"),
                    "grund": grund_text(u.get("grund") or "", lang), "geprueft": zeit_text(u.get("geprueft"), lang, uhr=False),
                    "rat": tx(f"ixr_{u['status']}"), "gewaehlt": pfad(u["url"]) == p["url"]} for u in teil],
        "blatt": blatt}


def _technik(b: dict, technik: list[dict], lang: str, p: dict, tx) -> dict:
    arten = (b.get("technik") or {}).get("arten") or {}
    zeilen = [x for x in technik if p["filter"] == "alle" or x.get("schweregrad") == p["filter"]]
    teil, blatt = blaettern(zeilen, p["seite"])
    bekannt = {pfad(u["url"]) for u in (b.get("indexierung") or {}).get("urls") or []}
    out_zeilen = []
    for x in teil:
        befund, massnahme = regel_texte(x, lang, b.get("domain") or "")
        intern = x.get("url", "").startswith(b.get("domain") or "https://") and pfad(x["url"]) in bekannt
        out_zeilen.append({"art": art_text(x.get("art") or "", lang), "schwere": tx(f"prio_{x.get('schweregrad')}"),
                           "ton": TON_SCHWERE.get(x.get("schweregrad"), "mute"),
                           "ort": pfad(x["url"]) if x.get("url", "").startswith(b.get("domain") or "\0") else x.get("url", "–"),
                           "href": abfrage(p, url=pfad(x["url"])) if intern else "", "befund": befund,
                           "massnahme": massnahme})
    return {"arten": [{"text": art_text(a, lang), "n": zahl(n, lang)} for a, n in sorted(arten.items(), key=lambda z: -z[1])],
            "filter": _filterliste(p, [("alle", tx("alle"), len(technik))]
                                   + [(s, tx(f"prio_{s}"), sum(1 for x in technik if x.get("schweregrad") == s))
                                      for s in SCHWERE]),
            "zeilen": out_zeilen, "blatt": blatt}


def _onp_probleme(u: dict, lang: str, tx) -> list[str]:
    return [tx(f"onp_{k}") for k in ONP if k in u.get("probleme", [])]


def _onpage(b: dict, onp_urls: list[dict], lang: str, p: dict, tx) -> dict:
    kat = (b.get("onpage") or {}).get("kategorien") or {}
    zeilen = [u for u in onp_urls if p["filter"] == "alle" or p["filter"] in u["probleme"]]
    teil, blatt = blaettern(zeilen, p["seite"])
    return {"filter": _filterliste(p, [("alle", tx("alle"), len(onp_urls))]
                                   + [(k, tx(f"onpk_{k}"), kat.get(k, 0)) for k in ONP]),
            "zeilen": [{"pfad": pfad(u["url"]), "href": abfrage(p, url=pfad(u["url"])), "typ": seitentyp(u.get("art"), lang),
                        "probleme": _onp_probleme(u, lang, tx),
                        "t": u.get("title_laenge"), "t_ton": "warn" if {"t_laenge", "t_fehlt"} & set(u["probleme"]) else "ok",
                        "d": u.get("description_laenge"),
                        "d_ton": "warn" if {"d_laenge", "d_fehlt"} & set(u["probleme"]) else "ok"} for u in teil],
            "blatt": blatt}


def _ms(wert, lang: str, einheit: str) -> str:
    if wert is None:
        return "–"
    if einheit == "s":
        return zahl(wert / 1000, lang, 1) + " s"
    if einheit == "cls":
        return zahl(wert, lang, 2)
    return zahl(wert, lang) + " ms"


def _psi_zeile(r: dict, lang: str, p: dict) -> dict:
    m, d = r.get("mobil") or {}, r.get("desktop") or {}
    amp = m.get("ampeln") or {}
    return {"pfad": pfad(r["url"]), "href": abfrage(p, url=pfad(r["url"])), "typ": seitentyp(r.get("art"), lang),
            "mobil": zahl(m.get("leistung"), lang), "mobil_ton": TON_PSI[_psi_stufe(m.get("leistung"))],
            "desktop": zahl(d.get("leistung"), lang), "desktop_ton": TON_PSI[_psi_stufe(d.get("leistung"))],
            "lcp": _ms(m.get("lcp_ms"), lang, "s"), "lcp_ton": TON_PSI.get(amp.get("lcp"), "mute"),
            "inp": _ms(m.get("inp_ms"), lang, "ms"), "inp_ton": TON_PSI.get(amp.get("inp"), "mute"),
            "cls": _ms(m.get("cls"), lang, "cls"), "cls_ton": TON_PSI.get(amp.get("cls"), "mute")}


def _performance(psi: dict, k: dict, lang: str, p: dict, tx) -> dict:
    alle = sorted(psi.values(), key=lambda r: ((r.get("mobil") or {}).get("leistung") or 0, r["url"]))
    zeilen = [r for r in alle if p["filter"] == "alle" or r["stufe"] == p["filter"]]
    teil, blatt = blaettern(zeilen, p["seite"])
    return {"mobil": zahl(k.get("pagespeed_mobil"), lang), "desktop": zahl(k.get("pagespeed_desktop"), lang),
            "filter": _filterliste(p, [("alle", tx("alle"), len(alle))]
                                   + [(s, tx(f"psi_{s}"), sum(1 for r in alle if r["stufe"] == s)) for s in PSI_STUFEN]),
            "zeilen": [_psi_zeile(r, lang, p) for r in teil], "blatt": blatt}


def _empfehlungen(e: dict | None, liste: list[dict], lang: str, p: dict, tx, bekannt: frozenset) -> dict:
    def passt_status(x):
        return (p["status"] == "alle" or (p["status"] == "aktiv" and x["status"] in ("offen", "in_arbeit"))
                or x["status"] == p["status"])
    zeilen = [x for x in liste if passt_status(x) and (p["prio"] == "alle" or x["dringlichkeit"] == p["prio"])]
    teil, blatt = blaettern(zeilen, p["seite"])
    basis = [x for x in liste if passt_status(x)]
    return {"prio": _filterliste(p, [("alle", tx("alle"), len(basis))]
                                 + [(s, tx(f"prio_{s}"), sum(1 for x in basis if x["dringlichkeit"] == s)) for s in SCHWERE],
                                 "prio"),
            "status": _filterliste(p, [("aktiv", tx("st_aktiv"), sum(1 for x in liste if x["status"] in ("offen", "in_arbeit")))]
                                   + [(s, tx(f"st_{s}"), sum(1 for x in liste if x["status"] == s)) for s in EMP_STATUS]
                                   + [("alle", tx("alle"), len(liste))], "status"),
            "karten": [_empfehlung(x, lang, p, tx, bekannt) for x in teil], "blatt": blatt,
            "stand": zeit_text((e or {}).get("zeit"), lang)}


def _detail(url_pfad: str, b: dict, idx: dict, technik, onp_urls, psi, suche, liste, lang: str, p: dict, tx) -> dict | None:
    eintrag = next((u for u in idx.get("urls") or [] if pfad(u["url"]) == url_pfad), None)
    zu = abfrage(p, url="")
    if eintrag is None:
        return {"fehlt": True, "pfad": url_pfad, "zu": zu, "typ": ""}
    voll = eintrag["url"]
    d = {"fehlt": False, "pfad": url_pfad, "zu": zu, "typ": seitentyp(eintrag.get("art"), lang),
         "status": tx(f"ix_{eintrag['status']}"), "ton": TON_INDEX.get(eintrag["status"], "mute"),
         "grund": grund_text(eintrag.get("grund") or "", lang), "geprueft": zeit_text(eintrag.get("geprueft"), lang, uhr=False),
         "rat": tx(f"ixr_{eintrag['status']}")}
    d["technik"] = []
    for x in technik:
        if x.get("url") == voll:
            befund, massnahme = regel_texte(x, lang, b.get("domain") or "")
            d["technik"].append({"art": art_text(x.get("art") or "", lang), "schwere": tx(f"prio_{x.get('schweregrad')}"),
                                 "ton": TON_SCHWERE.get(x.get("schweregrad"), "mute"), "befund": befund,
                                 "massnahme": massnahme})
    onp = next((u for u in onp_urls if u["url"] == voll), None)
    d["onpage"] = _onp_probleme(onp, lang, tx) if onp else []
    d["psi"] = _psi_zeile(psi[voll], lang, p) if voll in psi else None
    g = next((r for r in (suche or {}).get("seiten") or [] if r["seite"] == voll), None)
    d["suche"] = None if g is None else {
        "klicks": zahl(g["klicks"], lang), "impr": zahl(g["impressionen"], lang), "ctr": prozent(g.get("ctr"), lang),
        "pos": zahl(g.get("position"), lang, 1), "d": veraenderung(g["klicks"], g.get("klicks_vorher"), lang)}
    d["empfehlungen"] = [_empfehlung(x, lang, p, tx) for x in liste if voll in (x.get("beispiele") or [])]
    return d
