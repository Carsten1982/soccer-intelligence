"""Prognose-Controlling (seit 0.46; KPI-Regelwerk 11.6, Testfälle docs/tests/test_prognose_controlling.md).

Vergleicht, wie oft die Voraussagen der laufenden Saison eintreffen, mit den Vorjahren – je Liga, KPI und Richtung.
Gerechnet wird wie in der Sensitivitätsanalyse (core/simulation.build_cases: Stichtag = Spieldatum, ohne vorläufige
Werte; nur abgeschlossene Spieltage) mit den heutigen Schwellen aus schwellen.toml. Die Vorjahre sind die Saisons der
Herleitung ([grundlage] saisons). Ändert nie Schwellen oder Signalqualität; Vorschläge sind Hinweise für Carsten.

Regeln (Entscheide Carsten 30./31.12.2026, R1 und R2 bestätigt 31.12.2026):
- Voraussage = Spiel mit gerundeter Abweichung über der Schwelle; gezählt werden nur Voraussagen mit bekanntem Ergebnis.
- Ø Vorjahre gepoolt (alle eingetroffenen ÷ alle Voraussagen der Vorjahre); schwächstes/bestes Vorjahr nur aus Saisons
  mit mindestens 20 Voraussagen (R1), ohne solche Saison gilt dieser Teil der Regel als erfüllt.
- Status (erste zutreffende Regel): zu wenige Daten (< 20) · Handlungsbedarf · beobachten · über den Vorjahren ·
  im Rahmen. Alle Vergleiche mit den auf zwei Stellen gerundeten Werten (Dezimalarithmetik).
- Empfehlung bei Handlungsbedarf (R2): Schwellenvorschlag der Sensitivitätsanalyse mit Vorjahren plus laufender Saison.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from .sensitivity import MATCH_KEY, proposal, wilson
from .simulation import TOP_KPIS
from .thresholds import ThresholdConfig

MIN_VORAUSSAGEN = 20          # darunter „zu wenige Daten“; auch Mindestgrösse eines Vorjahres für R1
MIN_SPIELTAGE = 12            # darunter Warnhinweis je Liga
GRENZE_PP = Decimal(5)        # Abstand zum Ø in Prozentpunkten (beobachten / über den Vorjahren)
RICHTUNGEN = ("mehr", "weniger")
EREIGNIS = {"mehr": "up", "weniger": "down"}

HANDLUNG, BEOBACHTEN, UEBER, RAHMEN, WENIG, KEIN = "handlung", "beobachten", "ueber", "rahmen", "wenig", "kein"
REIHENFOLGE = (HANDLUNG, BEOBACHTEN, UEBER, RAHMEN, WENIG)          # „Der Stand in Kürze“, Sortierung der Tabellen
STUFEN = ("stark", "mittel", "gering")
FASSUNG = 1                   # Aufbau der Datei prognose.json; bei Änderungen erhöhen (der Import-Dienst rechnet neu)

_HUNDERTSTEL = Decimal("0.01")


def runden(wert: Decimal) -> Decimal:
    return wert.quantize(_HUNDERTSTEL, rounding=ROUND_HALF_UP)


def quote(treffer: int, n: int) -> Decimal | None:
    """Trefferquote in %, exakt gerechnet und kaufmännisch auf zwei Stellen gerundet; None ohne Voraussagen."""
    return runden(Decimal(treffer * 100) / Decimal(n)) if n else None


def spanne(treffer: int, n: int) -> tuple[Decimal, Decimal] | None:
    """Wilson-Intervall 95 % in %, auf zwei Stellen gerundet (wie die Sensitivitätsanalyse)."""
    if not n:
        return None
    lo, hi = wilson(treffer, n)
    return runden(Decimal(repr(lo * 100))), runden(Decimal(repr(hi * 100)))


def saisons_aus(text: str) -> list[str]:
    """„2019/2020-2025/2026“ → ["2019/2020", …, "2025/2026"] (Format von [grundlage] saisons)."""
    teile = [t.strip() for t in str(text or "").split("-") if t.strip()]
    if not teile:
        return []
    try:
        von, bis = int(teile[0][:4]), int(teile[-1][:4])
    except ValueError:
        return []
    return [f"{j}/{j + 1}" for j in range(von, bis + 1)]


def status(n: int, q: Decimal | None, schnitt: Decimal | None, schwaechstes: Decimal | None,
           bestes: Decimal | None, rechts: Decimal | None) -> str:
    """Status einer Zeile mit Signal (Regelwerk 11.6, Tabelle; die erste zutreffende Regel gilt)."""
    if n < MIN_VORAUSSAGEN or q is None or schnitt is None:
        return WENIG
    abweichung = q - schnitt
    if (schwaechstes is None or q < schwaechstes) and abweichung <= -GRENZE_PP:
        return HANDLUNG if rechts is not None and rechts < schnitt else BEOBACHTEN
    if (bestes is None or q > bestes) and abweichung >= GRENZE_PP:
        return UEBER
    return RAHMEN


def _f(x: Decimal | None) -> float | None:
    return None if x is None else float(x)


def _vorschlag(rows: pd.DataFrame, tage: pd.DataFrame, liga: str, kpi: str, richtung: str, schwelle: Decimal) -> dict:
    """R2: Schwellenvorschlag der Sensitivitätsanalyse für diese Zeile mit Vorjahren plus laufender Saison."""
    df = proposal(rows, tage, [liga], [kpi])
    neu = df[df["richtung"] == richtung]
    if neu.empty:
        return {"art": "signal"}
    r = neu.iloc[0]
    if Decimal(int(r["schwelle"])) != schwelle:
        return {"art": "schwelle", "neu": int(r["schwelle"]), "alt": _f(schwelle), "stufe": r["signalqualitaet"]}
    return {"art": "stufe", "stufe": r["signalqualitaet"]}


def berechnen(cases: pd.DataFrame, matchdays: pd.DataFrame, cfg: ThresholdConfig, ligen: list[str],
              vorschlaege: bool = True) -> dict:
    """Alle Werte des Prognose-Controllings (JSON-tauglich). cases/matchdays: build_cases / closed_matchdays aller
    Ligen; cfg: gültige Schwellen mit [grundlage]; ligen: Reihenfolge der Anzeige."""
    vorjahre = saisons_aus(cfg.saisons)
    tage = matchdays.drop_duplicates(MATCH_KEY)
    geschlossen = cases.merge(tage, on=MATCH_KEY)                    # nur abgeschlossene Spieltage (wie 11.2)
    saison = max(cases["season"]) if len(cases) else None
    out: dict = {"fassung": FASSUNG, "saison": saison, "vorjahre": vorjahre, "ligen": {}, "zeilen": [],
                 "kein_signal": []}
    for liga in ligen:
        md = tage[(tage["league"] == liga) & (tage["season"] == saison)]["gameday"]
        out["ligen"][liga] = {"spieltage": int(len(md)), "letzter": int(md.max()) if len(md) else None}
    if saison is None:
        return out
    signale = {(lg, kpi, ri): s for lg, kpi, ri, s in cfg.entries()}
    for liga in ligen:
        for kpi in TOP_KPIS:
            for ri in RICHTUNGEN:
                s = signale.get((liga, kpi, ri))
                if s is None:
                    out["kein_signal"].append({"liga": liga, "kpi": kpi, "richtung": ri})
                    continue
                x = geschlossen[(geschlossen["league"] == liga) & (geschlossen["kpi"] == kpi)]
                h = int(s.schwelle * 100)
                ev = EREIGNIS[ri]
                treffer = x[((x["dev"] > h) if ri == "mehr" else (x["dev"] < -h)) & x[ev].notna()]
                vj = treffer[treffer["season"].isin(vorjahre)]
                lauf = treffer[treffer["season"] == saison]
                je = {sn: [int(g[ev].sum()), int(len(g))] for sn, g in vj.groupby("season")}
                ph, pn = int(vj[ev].sum()), int(len(vj))
                schnitt = quote(ph, pn)
                gueltig = [quote(a, b) for a, b in je.values() if b >= MIN_VORAUSSAGEN]
                schwach, best = (min(gueltig), max(gueltig)) if gueltig else (None, None)
                ch, cn = int(lauf[ev].sum()), int(len(lauf))
                q, sp = quote(ch, cn), spanne(ch, cn)
                st = status(cn, q, schnitt, schwach, best, sp[1] if sp else None)
                verlauf, kh, kn = [], 0, 0
                for gd, g in lauf.groupby("gameday"):
                    kh, kn = kh + int(g[ev].sum()), kn + int(len(g))
                    verlauf.append([int(gd), kh, kn])
                zeile = {"liga": liga, "kpi": kpi, "richtung": ri, "stufe": s.signalqualitaet,
                         "schwelle": _f(s.schwelle), "vorjahre_je_saison": je, "vorjahre": [ph, pn],
                         "durchschnitt": _f(schnitt), "schwaechstes": _f(schwach), "bestes": _f(best),
                         "laufend": [ch, cn], "trefferquote": _f(q), "spanne": [_f(sp[0]), _f(sp[1])] if sp else [None, None],
                         "abweichung": _f(q - schnitt) if q is not None and schnitt is not None else None,
                         "status": st, "verlauf": verlauf, "vorschlag": None}
                if st == HANDLUNG and vorschlaege:
                    rows = cases[(cases["league"] == liga) & (cases["kpi"] == kpi)
                                 & cases["season"].isin(vorjahre + [saison])]
                    zeile["vorschlag"] = _vorschlag(rows, tage[tage["league"] == liga], liga, kpi, ri, s.schwelle)
                out["zeilen"].append(zeile)
    out["gesamt"] = _summe(out["zeilen"])
    out["stufen"] = {st: _summe([z for z in out["zeilen"] if z["stufe"] == st]) for st in STUFEN}
    return out


def _summe(zeilen: list[dict]) -> dict:
    """Gepoolt über Zeilen: Vorjahre und laufende Saison getrennt."""
    ph = sum(z["vorjahre"][0] for z in zeilen)
    pn = sum(z["vorjahre"][1] for z in zeilen)
    ch = sum(z["laufend"][0] for z in zeilen)
    cn = sum(z["laufend"][1] for z in zeilen)
    return {"zeilen": len(zeilen), "vorjahre": [ph, pn], "durchschnitt": _f(quote(ph, pn)),
            "laufend": [ch, cn], "trefferquote": _f(quote(ch, cn))}


def aus_datenbank(db, leagues, cfg: ThresholdConfig) -> dict:
    """Aus der geladenen Datenbank (core.loader) rechnen; leagues: aktive Ligen (core.config.League)."""
    from .kpis import prepare_league
    from .simulation import build_cases, closed_matchdays
    cases, tage, stand = [], [], {}
    for lg in leagues:
        if lg.name not in db.leagues:
            continue
        p = prepare_league(db.leagues[lg.name])
        cases.append(build_cases(p, lg))
        tage.append(closed_matchdays(p, lg))
        if len(p):
            stand[lg.name] = max(p["date"]).isoformat()
    c = pd.concat(cases, ignore_index=True) if cases else pd.DataFrame(columns=["league", "season", "gameday", "kpi",
                                                                                "dev", "up", "down"])
    d = pd.concat(tage, ignore_index=True) if tage else pd.DataFrame(columns=MATCH_KEY)
    out = berechnen(c, d, cfg, [lg.name for lg in leagues if lg.name in db.leagues])
    for name, iso in stand.items():
        out["ligen"].setdefault(name, {})["bis"] = iso
    return out


__all__ = ["BEOBACHTEN", "HANDLUNG", "KEIN", "MIN_SPIELTAGE", "MIN_VORAUSSAGEN", "RAHMEN", "REIHENFOLGE", "UEBER",
           "WENIG", "aus_datenbank", "berechnen", "quote", "saisons_aus", "spanne", "status"]
