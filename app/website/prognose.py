"""Showcase-Dashboard „Prognose-Controlling“ (seit 0.46; Release_28 des Design-Chats, KPI-Regelwerk 11.6,
docs/08_Website.md, Abschnitt 14).

Liest nur /import/prognose.json (vom Import-Dienst nach jeder neuen Fassung der Datenbank gerechnet, betrieb/prognose.py)
und bereitet die Werte für die Vorlage auf. Rechnet keine Status selbst – die kommen aus dem Rechenkern
(core/prognose.py). Ohne Skript: Liga und Zeile werden über die Adresse gewählt (?liga=…&zeile=kpi09-mehr), die
Erklärung der Spanne ist ein <details>-Element.

Abweichungen vom Entwurf (Entscheide Carsten 31.12.2026, RELEASE 0.46): keine Prototyp-Leiste und kein Entwurfsband;
Statuspille mit der Zeit der letzten Berechnung statt „nach Spieltag …“ (Spieltage je Liga verschieden); Vorjahre mit
weniger als 20 Voraussagen im Diagramm hell und ohne Punkt im Vergleichsstreifen (R1); Zeiträume aus den Daten.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from core import prognose as P

from .texte import t

DATEI = "prognose.json"
LIGEN = {"bundesliga": "Bundesliga", "premier-league": "Premier League", "serie-a": "Serie A", "laliga": "LaLiga"}
SLUG = {v: k for k, v in LIGEN.items()}
ZEILE = re.compile(r"^(kpi0[2-9])-(mehr|weniger)$")
BALKEN = {"stark": 3, "mittel": 2, "gering": 1}
FARBE = {P.UEBER: "#1F5FA8", P.RAHMEN: "#1F5FA8", P.BEOBACHTEN: "#C98A00", P.HANDLUNG: "#A0245A", P.WENIG: "#9AA9A0"}
ZAHLWORT = {"de": {2: "zwei", 3: "drei", 4: "vier", 5: "fünf", 6: "sechs"},
            "en": {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}}
STREIFEN = (35, 85, 188)        # Vergleichsstreifen: 35 % … 85 % auf 188 Einheiten (Entwurf)


# --- Formate -----------------------------------------------------------------------------------------------------------

def _d(x) -> Decimal:
    return x if isinstance(x, Decimal) else Decimal(repr(float(x)))


def pz(x, lang: str, stellen: int = 0) -> str:
    """Prozent, kaufmännisch gerundet: Deutsch „57 %“ (geschütztes Leerzeichen, Komma), Englisch „57%“."""
    if x is None:
        return "–"
    text = str(_d(x).quantize(Decimal(1).scaleb(-stellen), rounding=ROUND_HALF_UP))
    return text.replace(".", ",") + "\u00a0%" if lang == "de" else text + "%"


def zahl(x, lang: str, stellen: int = 0) -> str:
    """Wie pz, aber ohne Prozentzeichen (erster Wert einer Spanne „31–69 %“)."""
    return pz(x, lang, stellen).replace("\u00a0%", "").rstrip("%")


def pp(x, lang: str) -> str:
    """Prozentpunkte mit Vorzeichen und einer Stelle: „+6,7 Pp.“ / „+6.7 pp“; unter 0,05 „±0“."""
    if x is None:
        return "–"
    v = _d(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    zahl = "±0" if v == 0 else ("−" if v < 0 else "+") + str(abs(v))
    zahl = zahl.replace(".", ",") if lang == "de" else zahl
    return zahl + ("\u00a0Pp." if lang == "de" else " pp")


def tausend(n: int, lang: str) -> str:
    return f"{n:,}".replace(",", "’" if lang == "de" else ",")


def saison_kurz(s: str | None) -> str:
    """„2026/2027“ → „2026/27“."""
    return f"{s[:4]}/{s[-2:]}" if s else "–"


def _datum(iso: str | None, lang: str) -> str:
    if not iso:
        return "–"
    d = date.fromisoformat(iso[:10])
    from .showcase import datum
    return datum(d, lang)


# --- Parameter ---------------------------------------------------------------------------------------------------------

def parameter(werte: dict) -> dict:
    """Nur geprüfte Werte aus der Adresse: liga (Kürzel) und zeile (kpiNN-mehr/weniger); sonst leer."""
    liga = ((werte.get("liga") or [""])[0] or "").strip().lower()
    zeile = ((werte.get("zeile") or [""])[0] or "").strip().lower()
    return {"liga": liga if liga in LIGEN else "", "zeile": zeile if ZEILE.match(zeile) else ""}


def abfrage(basis: str, liga: str = "", zeile: str = "", anker: bool = True) -> str:
    teile = [f"liga={liga}"] if liga else []
    teile += [f"zeile={zeile}"] if zeile else []
    return basis + ("?" + "&".join(teile) if teile else "") + ("#ergebnisse" if anker and teile else "")


# --- Ansicht -----------------------------------------------------------------------------------------------------------

def laden(import_dir: Path) -> dict:
    try:
        return json.loads((Path(import_dir) / DATEI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _x(v: float) -> str:
    lo, hi, breite = STREIFEN
    return f"{max(4.0, min(breite - 4.0, (float(v) - lo) / (hi - lo) * breite)):.1f}"


def _skala(werte: list[float]) -> tuple[int, int]:
    """y-Bereich der Diagramme in 10er-Schritten: mindestens 30–80 % wie im Entwurf, erweitert, wenn Werte ausserhalb
    liegen (z. B. 12 von 12 = 100 %)."""
    lo = min([30.0] + werte)
    hi = max([80.0] + werte)
    return int(lo // 10 * 10), min(100, int(-(-hi // 10) * 10))


def ansicht(import_dir: Path, lang: str, p: dict, basis: str, jetzt_text) -> dict:
    """Alle Werte der Seite. p: parameter(); basis: Adresse der Seite ohne Abfrage; jetzt_text(iso) formatiert Zeiten."""
    tx = lambda k, **w: t(f"showcase.prognose.{k}", lang, **w)    # noqa: E731
    d = laden(import_dir)
    zeilen = d.get("zeilen")
    if not isinstance(zeilen, list) or not d.get("saison"):
        return {"daten": False, "pill": tx("pill_leer"), "stand": tx("stand_leer"), "legende": _legende(tx),
                "w4t": tx("w4t_leer"), "fehler": None}
    kname = lambda kpi: t(f"kennzahl.{kpi}.name", lang)            # noqa: E731
    rname = lambda r: tx("dirMore" if r == "mehr" else "dirLess")   # noqa: E731
    vj = d.get("vorjahre") or []
    von, bis = (saison_kurz(vj[0]), saison_kurz(vj[-1])) if vj else ("–", "–")
    ligen = [n for n in LIGEN.values() if n in (d.get("ligen") or {})]
    info = d.get("ligen") or {}
    bis_alle = max([v.get("bis") for v in info.values() if v.get("bis")] or [None])
    m: dict = {"daten": True, "pill": tx("pill", zeit=jetzt_text(d["zeit"])) if d.get("zeit") else tx("pill_leer"),
               "stand": tx("stand", saison=saison_kurz(d["saison"]), datum=_datum(bis_alle, lang)),
               "fehler": tx("fehler", zeit=jetzt_text(d["fehler"]["zeit"])) if (d.get("fehler") or {}).get("zeit") else None,
               "legende": _legende(tx), "w4t": tx("w4t", von=von, bis=bis),
               "dsub": tx("dSub", saison=saison_kurz(d["saison"]))}     # seit 0.47: laufende Saison aus den Daten
    ligen_text = tx("ligen_alle", n=ZAHLWORT[lang].get(len(ligen), len(ligen)))

    # Kacheln
    g = d.get("gesamt") or {}
    ch, cn = (g.get("laufend") or [0, 0])
    ph, pn = (g.get("vorjahre") or [0, 0])
    q, avg = g.get("trefferquote"), g.get("durchschnitt")
    m["k1"] = {"titel": tx("k1", saison=saison_kurz(d["saison"])), "wert": pz(q, lang),
               "delta": tx("delta", pp=pp(_d(q) - _d(avg), lang)) if q is not None and avg is not None else None,
               "sub": tx("k_sub", h=tausend(ch, lang), n=tausend(cn, lang), ligen=ligen_text) if cn else tx("k_keine")}
    m["k2"] = {"titel": tx("k2", von=von, bis=bis), "wert": pz(avg, lang),
               "sub": tx("k_sub", h=tausend(ph, lang), n=tausend(pn, lang), ligen=ligen_text)}

    # Der Stand in Kürze
    zaehl = {s: sum(1 for z in zeilen if z["status"] == s) for s in P.REIHENFOLGE}
    m["agenda"] = [{"n": zaehl[s], "wort": tx("stNoun1" if zaehl[s] == 1 else "stNounN"), "text": tx(f"ag_{s}"),
                    **_chip(s, tx)} for s in P.REIHENFOLGE if zaehl[s]]
    m["warnungen"] = [{"liga": n, "text": tx("warn", n=info[n].get("spieltage", 0))} for n in ligen
                      if info[n].get("spieltage", 0) < P.MIN_SPIELTAGE]

    # Reiter und Tabelle
    gewaehlt = LIGEN.get(p.get("liga")) if p.get("liga") in LIGEN and LIGEN[p["liga"]] in ligen else (ligen[0] if ligen else None)
    m["reiter"] = []
    for n in ligen:
        eigene = [z for z in zeilen if z["liga"] == n]
        auffaellig = sum(1 for z in eigene if z["status"] in (P.HANDLUNG, P.BEOBACHTEN))
        m["reiter"].append({"name": n, "url": abfrage(basis, SLUG[n]), "aktiv": n == gewaehlt,
                            "wenig": info[n].get("spieltage", 0) < P.MIN_SPIELTAGE, "n": auffaellig,
                            "handlung": any(z["status"] == P.HANDLUNG for z in eigene)})
    li = info.get(gewaehlt) or {}
    sp = li.get("spieltage", 0)
    m["liga"] = {"name": gewaehlt, "tage": tx("lgDays1") if sp == 1 else tx("lgDays", n=sp),
                 "stand": tx("lgStand", datum=_datum(li.get("bis"), lang)),
                 "warnung": tx("warn", n=sp) if sp < P.MIN_SPIELTAGE else None}
    eigene = sorted([z for z in zeilen if z["liga"] == gewaehlt],
                    key=lambda z: (P.REIHENFOLGE.index(z["status"]), -z["laufend"][1]))
    wahl = p.get("zeile") or ""
    if not any(f"{z['kpi']}-{z['richtung']}" == wahl for z in eigene):
        wahl = f"{eigene[0]['kpi']}-{eigene[0]['richtung']}" if eigene else ""
    m["zeilen"] = []
    gewaehlte_zeile = None
    for z in eigene:
        key = f"{z['kpi']}-{z['richtung']}"
        wenig = z["status"] == P.WENIG
        h, n = z["laufend"]
        lo, hi = z["spanne"]
        je = z.get("vorjahre_je_saison") or {}
        punkte = [P.quote(a, b) for a, b in je.values() if b >= P.MIN_VORAUSSAGEN]
        zeile = {"key": key, "url": abfrage(basis, SLUG[gewaehlt], key), "aktiv": key == wahl,
                 "name": kname(z["kpi"]), "richtung": tx("dir", r=rname(z["richtung"])), "status": z["status"],
                 "stufe": tx(z["stufe"]), "balken": BALKEN.get(z["stufe"], 0), "von": tx("von", h=h, n=n),
                 "quote": pz(z["trefferquote"], lang, 1), "avg": pz(z["durchschnitt"], lang),
                 "min": pz(z["schwaechstes"], lang), "dev": "–" if wenig else pp(z["abweichung"], lang),
                 "ci": None if wenig or lo is None else {"x": _x(lo), "w": f"{max(6.0, float(_x(hi)) - float(_x(lo))):.1f}"},
                 "punkte": [_x(v) for v in punkte], "avg_x": _x(z["durchschnitt"]) if z["durchschnitt"] is not None else None,
                 "cur_x": _x(z["trefferquote"]) if z["trefferquote"] is not None else None,
                 "cur_farbe": FARBE[z["status"]], **_chip(z["status"], tx)}
        m["zeilen"].append(zeile)
        if key == wahl:
            gewaehlte_zeile = z
    m["kein_signal"] = [f"{kname(k['kpi'])} · {rname(k['richtung'])}" for k in d.get("kein_signal") or []
                        if k.get("liga") == gewaehlt]
    m["auswahl"] = _auswahl(gewaehlte_zeile, gewaehlt, d["saison"], lang, tx, kname, rname) if gewaehlte_zeile else None

    # Empfehlungen
    titel = lambda z: f"{z['liga']} · {kname(z['kpi'])} · {rname(z['richtung'])}"   # noqa: E731

    def grund(z: dict) -> str:
        h, n = z["laufend"]
        lo, hi = z["spanne"]
        text = tx("reason", q=pz(z["trefferquote"], lang), h=h, n=n, avg=pz(z["durchschnitt"], lang),
                  min=pz(z["schwaechstes"], lang))
        rest = tx("reasonAct" if z["status"] == P.HANDLUNG else "reasonObs", lo=zahl(lo, lang), hi=pz(hi, lang))
        return f"{text} {rest}"

    nach_abstand = lambda z: _d(z["abweichung"] or 0)   # noqa: E731
    m["handlung"] = [{"titel": titel(z), "grund": grund(z), **_vorschlag(z.get("vorschlag"), lang, tx), **_chip(z["status"], tx)}
                     for z in sorted([z for z in zeilen if z["status"] == P.HANDLUNG], key=nach_abstand)]
    m["beobachten"] = [{"titel": titel(z), "grund": grund(z), "hinweis": tx("obsHint"), **_chip(z["status"], tx)}
                       for z in sorted([z for z in zeilen if z["status"] == P.BEOBACHTEN], key=nach_abstand)]
    gut = [z for z in zeilen if z["status"] in (P.UEBER, P.RAHMEN)]
    gut.sort(key=lambda z: (z["status"] != P.UEBER, -nach_abstand(z)))
    m["gut"] = [{"titel": titel(z), "wert": tx("goodVal", q=pz(z["trefferquote"], lang), avg=pz(z["durchschnitt"], lang)),
                 **_chip(z["status"], tx)} for z in gut]
    m["frueh"] = bool(zeilen) and all(z["status"] == P.WENIG for z in zeilen)
    m["alles_gut"] = not m["handlung"] and not m["beobachten"] and not m["frueh"]

    # Auswertung je Signalstufe
    stufen = d.get("stufen") or {}
    m["stufen"] = []
    for st in P.STUFEN:
        s = stufen.get(st) or {}
        if not s.get("zeilen"):
            continue
        sq, sa = s.get("trefferquote"), s.get("durchschnitt")
        m["stufen"].append({"name": tx(st), "balken": BALKEN[st], "quote": pz(sq, lang), "n": tx("lvN", n=tausend(s["laufend"][1], lang)),
                            "breite": max(2, min(100, round(float(sq)))) if sq is not None else 0,
                            "avg_links": min(100, round(float(sa))) if sa is not None else None,
                            "avg": tx("lvAvg", avg=pz(sa, lang), pp=pp(_d(sq) - _d(sa), lang) if sq is not None and sa is not None else "–"),
                            "_q": sq, "_n": s["laufend"][1]})
    if not m["stufen"] or any(s["_n"] < P.MIN_VORAUSSAGEN for s in m["stufen"]):
        m["stufen_text"] = tx("lvYoung")
    elif len(m["stufen"]) == 3 and m["stufen"][0]["_q"] > m["stufen"][1]["_q"] > m["stufen"][2]["_q"]:
        m["stufen_text"] = tx("lvYes", s=m["stufen"][0]["quote"], m=m["stufen"][1]["quote"], g=m["stufen"][2]["quote"])
    else:
        m["stufen_text"] = tx("lvNo")
    return m


def _chip(status: str, tx) -> dict:
    return {"chip_klasse": f"pc-st-{status}", "chip_text": tx(f"st_{status}"), "chip_status": status}


def _legende(tx) -> list[dict]:
    return [{"text": tx(f"sd_{s}"), **_chip(s, tx)} for s in (*P.REIHENFOLGE[:4], P.WENIG, P.KEIN)]


def _vorschlag(v: dict | None, lang: str, tx) -> dict:
    """R2: Kopf und Text des Vorschlags (Regelwerk 11.6)."""
    art = (v or {}).get("art", "stufe")
    if art == "schwelle":
        return {"vorschlag_kopf": tx("propSchwelleH"),
                "vorschlag": tx("propSchwelle", neu=pz(v["neu"], lang), alt=pz(v["alt"], lang))}
    if art == "signal":
        return {"vorschlag_kopf": tx("propSignalH"), "vorschlag": tx("propSignal")}
    return {"vorschlag_kopf": tx("propStufeH"), "vorschlag": tx("propStufe")}


def _auswahl(z: dict, liga: str, saison: str, lang: str, tx, kname, rname) -> dict:
    """Satz zur Spanne und die zwei Diagramme der gewählten Zeile (Entwurf: viewBox 640 × 270)."""
    name = f"{liga} · {kname(z['kpi'])} · {rname(z['richtung'])}"
    h, n = z["laufend"]
    lo, hi = z["spanne"]
    q, avg, schwach = z["trefferquote"], z["durchschnitt"], z["schwaechstes"]
    if not n:
        satz = tx("selNone")
    elif z["status"] == P.WENIG:
        satz = tx("selFew", n=n)
    else:
        rel = "selBelow" if hi < avg else "selAbove" if lo > avg else "selReach"
        satz = tx("selSpan", n=n, lo=pz(lo, lang), hi=pz(hi, lang)) + " " + tx(rel, avg=pz(avg, lang))
    je = z.get("vorjahre_je_saison") or {}
    saisons = sorted(je)
    werte = [float(P.quote(*je[s])) for s in saisons]
    verlauf = [(gd, float(P.quote(a, b))) for gd, a, b in z.get("verlauf") or [] if b]
    alle = werte + ([float(q)] if q is not None else []) + [v for _, v in verlauf] + ([float(avg)] if avg is not None else [])
    unten, oben = _skala(alle)
    y = lambda v: 220 - (float(v) - unten) / (oben - unten) * 200   # noqa: E731
    gitter = [{"y": f"{y(v):.1f}", "ty": f"{y(v) + 5:.1f}", "text": f"{v}{chr(160) + '%' if lang == 'de' else '%'}"}
              for v in range(unten, oben + 1, 10)]
    k = len(saisons) + (1 if q is not None else 0)
    bw = min(52.0, 580 / max(k, 1) * 0.68)
    lucke = (580 - k * bw) / max(k, 1)
    balken = []
    for i, s in enumerate(saisons):
        x = 52 + lucke / 2 + i * (bw + lucke)
        balken.append({"x": f"{x:.1f}", "y": f"{min(y(werte[i]), 218):.1f}", "w": f"{bw:.1f}",
                       "h": f"{max(2.0, 220 - y(werte[i])):.1f}", "cx": f"{x + bw / 2:.1f}",
                       "text": f"{s[2:4]}/{s[7:9]}", "klein": je[s][1] < P.MIN_VORAUSSAGEN, "aktuell": False})
    whisker = None
    if q is not None:
        x = 52 + lucke / 2 + len(saisons) * (bw + lucke)
        balken.append({"x": f"{x:.1f}", "y": f"{min(y(q), 218):.1f}", "w": f"{bw:.1f}", "h": f"{max(2.0, 220 - y(q)):.1f}",
                       "cx": f"{x + bw / 2:.1f}", "text": f"{saison[2:4]}/{saison[7:9]}",
                       "klein": False, "aktuell": True, "farbe": FARBE[z["status"]]})
        if lo is not None and z["status"] != P.WENIG:
            cx = x + bw / 2
            whisker = {"x": f"{cx:.1f}", "x1": f"{cx - 8:.1f}", "x2": f"{cx + 8:.1f}", "y1": f"{y(hi):.1f}", "y2": f"{y(lo):.1f}"}
    linie = None
    if verlauf:
        t0 = len(verlauf)
        px = lambda i: 52 + (290 if t0 == 1 else i / (t0 - 1) * 560)   # noqa: E731
        linie = {"pfad": " ".join(f"{'L' if i else 'M'}{px(i):.1f} {y(v):.1f}" for i, (_, v) in enumerate(verlauf)),
                 "x": f"{px(t0 - 1):.1f}", "y": f"{y(verlauf[-1][1]):.1f}", "farbe": FARBE[z["status"]],
                 "ticks": [{"x": f"{px(i):.1f}", "text": tx("md", n=verlauf[i][0])}
                           for i in sorted({0, (t0 - 1) // 2, t0 - 1})]}
    return {"name": name, "satz": satz, "gitter": gitter, "balken": balken, "whisker": whisker, "linie": linie,
            "avg_y": f"{y(avg):.1f}" if avg is not None else None, "min_y": f"{y(schwach):.1f}" if schwach is not None else None,
            "klein": any(b["klein"] for b in balken),
            "aria1": tx("selAria1", name=name, q=pz(q, lang, 1), avg=pz(avg, lang)),
            "aria2": tx("selAria2", name=name, n=len(verlauf), q=pz(q, lang, 1))}


def zeit_text(iso: str, lang: str) -> str:
    z = datetime.fromisoformat(iso)
    from .showcase import datum
    return f"{datum(z.date(), lang)} · {t('showcase.daten.uhr', lang, zeit=f'{z:%H:%M}')}"
