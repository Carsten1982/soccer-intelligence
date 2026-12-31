"""Showcase-Dashboard „Besuchermonitoring“ (seit 0.33; Release_21 des Design-Chats, Entscheide Carsten 28./29.11.2026,
docs/08_Website.md, Abschnitt 13).

Liest nur /import/besucher/besucher.json (täglicher Abruf aus GA4 im Import-Dienst, betrieb/besucher.py) und den Zähler
der Kontaktanfragen (/import/besucher/kontaktanfragen.jsonl, Server). Fragt nie selbst bei Google an.

Regeln (Release_21 §5 und §8, Entscheide V1–V10):
- Zeiträume nur 30 Tage, 90 Tage, 12 Monate (bis gestern), Vergleich mit dem gleich langen Vorzeitraum. Beginnt der
  Vorzeitraum vor dem Messbeginn, gibt es keinen Vergleich („–“ und Hinweis) – nie geschätzt.
- Geringe Fallzahl: Veränderung in Prozent nur, wenn der Vorzeitraum mindestens BASIS (50) als Grundlage hat; sonst als
  absolute Zahl mit Hinweis. Anteile (Herkunft, Geräte, Ligen, Länder, Sprache, Wiederkehrende) bei einer Gesamtbasis
  unter 50 als absolute Zahlen. Raten (Interaktionsrate, Conversion-Rate) ändern sich immer in Prozentpunkten.
- Fehlende Werte sind nie 0: Vor dem Messbeginn gibt es keine Werte; ohne Daten erscheint der Leerzustand.
"""

from __future__ import annotations

import json
import math
from datetime import date, timedelta
from pathlib import Path

from .texte import t

BASIS = 50
ZEITRAEUME = ("30", "90", "365")
STANDARD = "30"
KANAELE = (("s1", ("Organic Search",)), ("s2", ("Direct",)), ("s3", ("Referral",)),
           ("s4", ("Organic Social", "Paid Social")))                # alles andere: s5 „Sonstige“
GERAETE = (("mobile", "d1", "#0B3D2E"), ("desktop", "d2", "#7CCB1F"), ("tablet", "d3", "#C6F26B"))
SEITEN = (("start", "pg1"), ("spieltag", "pg2"), ("spiele", "pg3"), ("methodik", "pg4"), ("glossar", "pg5"),
          ("archiv", "pg6"))
LIGEN = {"bundesliga": "Bundesliga", "premier-league": "Premier League", "serie-a": "Serie A", "laliga": "LaLiga"}
LAND_DE = {"CH": "Schweiz", "DE": "Deutschland", "AT": "Österreich", "LI": "Liechtenstein", "GB": "Vereinigtes Königreich",
           "US": "Vereinigte Staaten", "FR": "Frankreich", "IT": "Italien", "ES": "Spanien", "NL": "Niederlande",
           "BE": "Belgien", "LU": "Luxemburg", "PL": "Polen", "PT": "Portugal", "IE": "Irland", "SE": "Schweden",
           "NO": "Norwegen", "DK": "Dänemark", "FI": "Finnland", "CZ": "Tschechien", "HU": "Ungarn", "HR": "Kroatien",
           "RS": "Serbien", "RO": "Rumänien", "GR": "Griechenland", "TR": "Türkei", "UA": "Ukraine", "CA": "Kanada",
           "AU": "Australien", "IN": "Indien", "BR": "Brasilien", "CN": "China", "JP": "Japan", "SG": "Singapur"}
UMFANG = 2 * math.pi * 70                                            # Ring der Geräte (Entwurf: r = 70)
DIAGRAMM = {"links": 52, "rechts": 622, "oben": 30, "unten": 272}    # Verlauf (Entwurf: viewBox 640 × 316; links
#                                                                   seit 0.46 Platz für die y-Achse, Release 28 §10)
MONATE = {"de": ("Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"),
          "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")}


def _json(p: Path):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _zahl(n: float | None, lang: str) -> str:
    if n is None:
        return "–"
    return f"{int(round(n)):,}".replace(",", "’" if lang == "de" else ",")


def _prozent(p: float | None, lang: str, stellen: int = 0) -> str:
    """Anteil 0–1 als Prozent (kaufmännisch gerundet)."""
    if p is None:
        return "–"
    wert = round(p * 100 + 1e-9, stellen)
    text = f"{wert:.{stellen}f}"
    return text.replace(".", ",") + " %" if lang == "de" else text + "%"


def _dauer(sekunden: float | None) -> str:
    if sekunden is None:
        return "–"
    s = int(round(sekunden))
    return f"{s // 60}:{s % 60:02d}"


def _datum(iso: str, lang: str, jahr: bool = True) -> str:
    d = date.fromisoformat(iso)
    if lang == "de":                                         # seit 0.34 mit führenden Nullen (Release_21 Nachtrag 2)
        return f"{d:%d.%m.%Y}" if jahr else f"{d:%d.%m.}"
    return f"{d.day} {MONATE['en'][d.month - 1]} {d.year}" if jahr else f"{d.day} {MONATE['en'][d.month - 1]}"


def kontaktanfragen(import_dir: Path, von: str, bis: str) -> int:
    """Erfolgreiche Kontaktanfragen laut Server-Zähler (seit 0.32) im Zeitraum (Tage einschliesslich)."""
    n = 0
    try:
        zeilen = (Path(import_dir) / "besucher" / "kontaktanfragen.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        return 0
    for z in zeilen:
        try:
            tag = json.loads(z)["zeit"][:10]
        except (ValueError, KeyError, TypeError):
            continue
        n += von <= tag <= bis
    return n


# --- Veränderung zum Vorzeitraum -----------------------------------------------------------------------------------

def _pfeil(diff: float) -> str:
    return "▲" if diff > 0 else "▼" if diff < 0 else "±"


def veraenderung(a: float | None, v: float | None, vergleich: bool, lang: str, art: str = "zahl",
                 basis: float | None = None) -> tuple[str, bool]:
    """Text der Veränderung und ob die Regel „geringe Fallzahl“ gegriffen hat.
    art: „zahl“ (Prozent ab Basis 50, sonst absolut), „sekunden“ (dito, absolut in s), „rate“ (immer Prozentpunkte),
    „rate1“ (Prozentpunkte mit einer Nachkommastelle). basis: Grundlage im Vorzeitraum, wenn nicht v selbst
    (Verweildauer: Besucher im Vorzeitraum)."""
    if not vergleich or a is None or v is None:
        return "–", False
    vs = t("showcase.besucher.b_vs", lang)
    if art.startswith("rate"):
        stellen = 1 if art == "rate1" else 0
        diff = round((a - v) * 100, stellen)
        text = f"{abs(diff):.{stellen}f}".replace(".", "," if lang == "de" else ".")
        return f"{_pfeil(diff)} {text} {t('showcase.besucher.pp', lang)} {vs}", False
    if (v if basis is None else basis) < BASIS or not v:
        diff = round(a - v)
        betrag = f"{abs(diff)} s" if art == "sekunden" else _zahl(abs(diff), lang)
        return f"{_pfeil(diff)} {betrag} {vs}", True
    diff = round((a - v) / v * 100)
    return f"{_pfeil(diff)} {abs(diff)}{' %' if lang == 'de' else '%'} {vs}", False


# --- Anteile (Herkunft, Geräte, Ligen, Länder) ---------------------------------------------------------------------

def anteile(paare: list[tuple[str, float]], lang: str) -> list[dict]:
    """[(Name, Wert)] → Zeilen mit Text (Prozent ab Gesamtbasis 50, sonst absolut) und Balkenbreite 0–100."""
    gesamt = sum(w for _, w in paare)
    zeilen = []
    for name, w in paare:
        anteil = w / gesamt if gesamt else 0.0
        zeilen.append({"name": name, "wert": _prozent(anteil, lang) if gesamt >= BASIS else _zahl(w, lang),
                       "breite": int(round(anteil * 100)), "anzahl": w})
    return zeilen


# --- Verlauf --------------------------------------------------------------------------------------------------------

def _label(stufe: str, key: str, lang: str) -> str:
    if stufe == "date":
        return _datum(f"{key[:4]}-{key[4:6]}-{key[6:8]}", lang, jahr=False)
    if stufe == "isoYearIsoWeek":
        return t("showcase.besucher.kw", lang, n=int(key[4:]))
    return f"{MONATE[lang][int(key[4:6]) - 1]} {key[2:4]}"


def achse(hoechster: float) -> tuple[int, int]:
    """y-Achse (seit 0.46, Release 28 §10, Entscheid E3): bis zum Doppelten des höchsten Werts, runde Schritte (1, 2, 5
    oder 10 mal eine Zehnerpotenz, höchstens 6 Schritte), nur ganze Besucher. Gibt (Schritt, oberes Ende) zurück;
    Beispiel: höchster Wert 5 → Schritt 2, Achse bis 10."""
    roh = 2 * max(1.0, float(hoechster))
    mag = 10.0 ** math.floor(math.log10(roh / 5))
    schritt = next(m * mag for m in (1, 2, 5, 10) if roh / (m * mag) <= 6)
    schritt = max(1, int(round(schritt)))
    return schritt, schritt * math.ceil(roh / schritt)


def verlauf(v: dict | None, lang: str) -> dict | None:
    """SVG-Koordinaten des Verlaufs wie im Entwurf (Fläche, Linie, Endpunkt, höchstens 5 Beschriftungen, y-Achse)."""
    punkte = (v or {}).get("punkte") or []
    if not punkte or not any(w for _, w in punkte):
        return None
    stufe = v.get("stufe", "date")
    d = DIAGRAMM
    schritt, hoch = achse(max(w for _, w in punkte))
    py = lambda w: d["unten"] - (d["unten"] - d["oben"]) * (w / hoch)    # noqa: E731
    gitter = [{"y": f"{py(k * schritt):.1f}", "ty": f"{py(k * schritt) + 4.5:.1f}", "text": _zahl(k * schritt, lang)}
              for k in range(hoch // schritt + 1)]
    n = len(punkte)
    xs = [d["links"] + (i * (d["rechts"] - d["links"]) / (n - 1) if n > 1 else (d["rechts"] - d["links"]) / 2)
          for i in range(n)]
    ys = [py(w) for _, w in punkte]
    linie = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    flaeche = (f"M{xs[0]:.1f},{d['unten']} L" + " L".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys))
               + f" L{xs[-1]:.1f},{d['unten']} Z")
    k = min(5, n)
    idx = sorted({round(i * (n - 1) / (k - 1)) for i in range(k)}) if k > 1 else [0]
    return {"linie": linie, "flaeche": flaeche, "x": f"{xs[-1]:.1f}", "y": f"{ys[-1]:.1f}",
            "labels": [{"x": f"{xs[i]:.1f}", "text": _label(stufe, punkte[i][0], lang)} for i in idx],
            "stufe": stufe, "einzeln": n == 1, "gitter": gitter}


# --- Ring der Geräte ------------------------------------------------------------------------------------------------

def ring(werte: list[float]) -> list[dict]:
    """Segmente wie im Entwurf: Länge proportional, 2 Einheiten Abstand, Start oben."""
    gesamt = sum(werte)
    seg, start = [], 0.0
    for w in werte:
        teil = UMFANG * w / gesamt if gesamt else 0.0
        strich = max(teil - 2, 0) if teil else 0.0
        seg.append({"strich": f"{strich:.2f}", "rest": f"{UMFANG - strich:.2f}", "versatz": f"{-start:.2f}"})
        start += teil
    return seg


# --- Gesamte Ansicht ------------------------------------------------------------------------------------------------

def messdauer(beginn: str | None, heute: date | None, lang: str) -> dict | None:
    """Hinweis zur Messdauer (seit 0.34, Release_21 Nachtrag 2): bis zum Datum ga4_vergleich_ab (website.toml) ein
    Streifen „Analytics ist noch neu – Vergleiche folgen“ mit Messtagen bis gestern (einschliesslich Starttag) und
    Fortschritt bis zum Vergleichsdatum; danach None. Hängt nur am Datum, nicht an der Datenlage."""
    from betrieb.besucher import messbeginn
    ab = messbeginn(schluessel="ga4_vergleich_ab")
    if not beginn or not heute or not ab or heute >= ab:
        return None
    start = date.fromisoformat(beginn)
    tage = max((heute - timedelta(days=1) - start).days + 1, 0)
    gesamt = max((ab - start).days, 1)
    tx = lambda k, **w: t(f"showcase.besucher.{k}", lang, **w)   # noqa: E731
    return {"titel": tx("mess_titel"),
            "text": tx("mess_text", datum=_datum(beginn, lang), tage=tx("mess_tag" if tage == 1 else "mess_tage", n=tage),
                       ab=_datum(ab.isoformat(), lang)),
            "von": _datum(beginn, lang), "bis": _datum(ab.isoformat(), lang),
            "breite": min(100, max(0, round(tage / gesamt * 100)))}


def ansicht(import_dir: Path, lang: str, zr: str, jetzt_text, heute: date | None = None) -> dict:
    """Alle Werte der Seite für den Zeitraum zr („30“, „90“, „365“). jetzt_text(datetime-iso) formatiert den Stand;
    heute: Tag der Anzeige (für den Hinweis zur Messdauer, seit 0.34)."""
    tx = lambda k, **w: t(f"showcase.besucher.{k}", lang, **w)   # noqa: E731
    zr = zr if zr in ZEITRAEUME else STANDARD
    daten = _json(Path(import_dir) / "besucher" / "besucher.json") or {}
    z = (daten.get("zeitraeume") or {}).get(zr)
    if not daten.get("messbeginn"):                          # noch kein Abruf: Messbeginn aus website.toml
        from betrieb.besucher import messbeginn
        mb = messbeginn()
        daten["messbeginn"] = mb.isoformat() if mb else None
    beginn = daten.get("messbeginn")
    m: dict = {"zr": zr, "stand": tx("stand", zeit=jetzt_text(daten["zeit"])) if daten.get("zeit") else tx("stand_fehlt"),
               "leer": tx("leer", datum=_datum(beginn, lang) if beginn else "–"), "hinweise": []}
    if not z:                                                # noch kein Abruf: überall der Leerzustand
        m.update(daten=False, messdauer=None, kpis=[], zeile=None, einwilligung=tx("einwilligung"), verlauf=None, herkunft=[],
                 geraete=None, seiten=[], ligen=[], laender=[], sprachen=[], nutzung=None)
        return m
    a = z["summen"].get("a") or {}
    v = z["summen"].get("v") or {}
    vergleich = bool(beginn) and z["vor_von"] >= beginn and bool(v)
    m["daten"] = bool(a.get("besucher"))
    m["zeile"] = {"wahl": tx(f"r{zr}"), "zeitraum": f"{_datum(z['von'], lang)} – {_datum(z['bis'], lang)}",
                  "vergleich": tx("cmp", von=_datum(z["vor_von"], lang), bis=_datum(z["vor_bis"], lang))}
    # Seit 0.34 (Nachtrag 2): Solange der Hinweis zur Messdauer steht, keine Veränderungen („–“ grau), Zeile
    # „noch nicht möglich“ und keine Hinweise „Geringe Fallzahl“ / „Kein Vergleich“ (sonst doppelt). Im Leerzustand
    # erscheint der Hinweis nicht.
    m["messdauer"] = messdauer(beginn, heute, lang) if m["daten"] else None
    if m["messdauer"]:
        vergleich = False
        m["zeile"]["vergleich"] = tx("cmp_noch_nicht")
    elif not vergleich:
        m["hinweise"].append(tx("kein_vergleich"))

    def rate(werte: dict, zaehler: str) -> float | None:
        return werte.get(zaehler, 0.0) / werte["sitzungen"] if werte.get("sitzungen") else None

    def dauer(werte: dict) -> float | None:
        return werte.get("interaktion_s", 0.0) / werte["besucher"] if werte.get("besucher") else None

    gering = False
    kpis = []
    for key, wert, alt, art, basis, text in (
            ("k1", a.get("besucher"), v.get("besucher"), "zahl", None, _zahl(a.get("besucher"), lang)),
            ("k2", a.get("sitzungen"), v.get("sitzungen"), "zahl", None, _zahl(a.get("sitzungen"), lang)),
            ("k3", a.get("seitenaufrufe"), v.get("seitenaufrufe"), "zahl", None, _zahl(a.get("seitenaufrufe"), lang)),
            ("k4", dauer(a), dauer(v), "sekunden", v.get("besucher", 0.0),
             f"{_dauer(dauer(a))} {tx('b_min')}" if dauer(a) is not None else "–"),
            ("k5", rate(a, "interaktive_sitzungen"), rate(v, "interaktive_sitzungen"), "rate", None,
             _prozent(rate(a, "interaktive_sitzungen"), lang)),
            ("k6", rate(a, "contact_form_success"), rate(v, "contact_form_success"), "rate1", None,
             _prozent(rate(a, "contact_form_success"), lang, 1))):
        aenderung, g = veraenderung(wert, alt, vergleich, lang, art, basis)
        gering |= g
        kpis.append({"key": key, "label": tx(key), "wert": text, "aenderung": aenderung})
    # Wiederkehrende: Anteil an den Besuchern ab Basis 50, sonst Anzahl (Release_21 §8)
    wa, wv = a.get("wiederkehrende", 0.0), v.get("wiederkehrende", 0.0)
    if a.get("besucher", 0) >= BASIS:
        text = _prozent(wa / a["besucher"], lang)
        aenderung, g = (veraenderung(wa / a["besucher"], wv / v["besucher"], vergleich, lang, "rate")
                        if vergleich and v.get("besucher", 0) >= BASIS else
                        veraenderung(wa, wv, vergleich, lang, "zahl"))
    else:
        text = _zahl(wa, lang) if a else "–"
        aenderung, g = veraenderung(wa, wv, vergleich, lang, "zahl")
    gering |= g
    kpis.append({"key": "k7", "label": tx("k7"), "wert": text, "aenderung": aenderung})
    m["kpis"] = kpis
    if gering and not m["messdauer"]:
        m["hinweise"].append(tx("gering"))
    m["einwilligung"] = tx("einwilligung")

    # Verlauf
    vl = verlauf(z.get("verlauf"), lang)
    if vl:
        stufe = {"date": "d", "isoYearIsoWeek": "w", "yearMonth": "m"}[vl["stufe"]]
        punkte = z["verlauf"]["punkte"]
        vl["notiz"] = tx("p1n" if stufe == "d" else f"p1n_{stufe}")
        vl["achse"] = tx(f"p1alt_{stufe}")              # Titel der y-Achse: Besucher pro Tag / Woche / Monat
        vl["alt"] = tx("p1alt", einheit=tx(f"p1alt_{stufe}"), von=_label(vl["stufe"], punkte[0][0], lang),
                       bis=_label(vl["stufe"], punkte[-1][0], lang))
    m["verlauf"] = vl

    # Herkunft (Sitzungen je Kanal)
    herkunft = z.get("herkunft") or {}
    paare, bekannt = [], set()
    for key, gruppen in KANAELE:
        paare.append((tx(key), sum(herkunft.get(g, 0.0) for g in gruppen)))
        bekannt |= set(gruppen)
    paare.append((tx("s5"), sum(w for k, w in herkunft.items() if k not in bekannt)))
    m["herkunft"] = anteile(paare, lang) if sum(w for _, w in paare) else []

    # Geräte (Besucher je Gerät)
    geraete = z.get("geraete") or {}
    werte = [geraete.get(k, 0.0) for k, _, _ in GERAETE]
    if sum(werte):
        zeilen = anteile([(tx(t_key), w) for (_, t_key, _), w in zip(GERAETE, werte)], lang)
        for zeile, segment, (_, _, farbe) in zip(zeilen, ring(werte), GERAETE):
            zeile.update(segment, farbe=farbe)
        m["geraete"] = {"zeilen": zeilen, "mitte": _zahl(a.get("besucher") or sum(werte), lang), "alt": tx("p3alt")}
    else:
        m["geraete"] = None

    # Beliebteste Seiten (Gruppen, Ø Zeit je Aufruf)
    seiten = z.get("seiten") or {}
    zeilen = [(tx(t_key), seiten[g][0], seiten[g][1]) for g, t_key in SEITEN if seiten.get(g) and seiten[g][0]]
    zeilen.sort(key=lambda x: -x[1])
    m["seiten"] = [{"name": n, "aufrufe": _zahl(w, lang), "zeit": _dauer(s / w)} for n, w, s in zeilen]

    # Beliebteste Ligen (Anteil der Aufrufe von Spielseiten)
    ligen = z.get("ligen") or {}
    paare = sorted(((LIGEN[k], w) for k, w in ligen.items() if k in LIGEN and w), key=lambda x: (-x[1], x[0]))
    m["ligen"] = anteile(paare, lang) if paare else []

    # Länder (vier grösste + Sonstige) und Sprache
    laender = [x for x in z.get("laender") or [] if x[2]]
    oben = laender[:4]
    paare = [((LAND_DE.get(c) or n) if lang == "de" else n, w) for c, n, w in oben]
    rest = sum(w for _, _, w in laender[4:])
    if rest:
        paare.append((tx("c5"), rest))
    m["laender"] = anteile(paare, lang) if paare else []
    sprachen = z.get("sprachen") or {}
    sp = [(tx("l1"), sprachen.get("de", 0.0)), (tx("l2"), sprachen.get("en", 0.0))]
    gesamt = sum(sprachen.values())
    m["sprachen"] = [{"text": f"{n} {_prozent(w / gesamt, lang) if gesamt >= BASIS else _zahl(w, lang)}"}
                     for n, w in sp] if gesamt else []

    # Nutzung der Plattform
    nutzung = z.get("nutzung") or {}
    m["nutzung"] = {"e1": _zahl(nutzung.get("spiele_vom_spieltag"), lang) if nutzung else "–",
                    "e2": _zahl(a.get("methodik_read_half", 0.0), lang),
                    "e3": _zahl(nutzung.get("glossar_aus_methodik"), lang) if nutzung else "–",
                    "e4": _zahl(kontaktanfragen(import_dir, z["von"], z["bis"]), lang)}
    return m
