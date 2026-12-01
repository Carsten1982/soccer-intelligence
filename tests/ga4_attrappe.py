"""Nachgebaute GA4 Data API für die Tests des Besuchermonitorings (seit 0.33): beantwortet runReport-Anfragen mit
festen, kleinen Zahlen – so, wie GA4 sie liefert (Zeilen mit dimensionValues/metricValues, bei zwei Zeiträumen die
Dimension „dateRange“ mit den Namen a/v). Kein Netz."""

from __future__ import annotations

from datetime import date, timedelta

SUMMEN = {"a": [12, 15, 48, 1296, 9], "v": [4, 5, 11, 300, 2]}   # Besucher, Sitzungen, Aufrufe, Interaktion s, interaktive
REIHEN = {
    "newVsReturning": [("new", [9]), ("returning", [3])],
    "eventName": [("contact_form_success", [1]), ("methodik_read_half", [2])],
    "sessionDefaultChannelGroup": [("Direct", [9]), ("Organic Search", [4]), ("Organic Social", [1]), ("Unassigned", [1])],
    "deviceCategory": [("desktop", [8]), ("mobile", [4])],
    "languageCode": [("de-ch", [8]), ("en-us", [3]), ("fr", [1])],
}
LAENDER = [("CH", "Switzerland", 7), ("DE", "Germany", 3), ("US", "United States", 1), ("FR", "France", 1),
           ("AT", "Austria", 1), ("IT", "Italy", 1)]
SEITEN = [("/de/", 20, 300), ("/", 2, 10), ("/de/spieltag/bundesliga/", 10, 400), ("/en/match/serie-a/a-b-1/", 3, 90),
          ("/de/spiel/bundesliga/x-y-2/", 5, 200), ("/de/methodik/", 4, 500), ("/de/glossar/", 2, 60),
          ("/de/kontakt/", 2, 30), ("/de/spieltag/bundesliga/2026-27/10/", 1, 20)]
VERWEISE = [("/de/spiel/bundesliga/x-y-2/", "https://soccer-intelligence.com/de/spieltag/bundesliga/", 4),
            ("/en/match/serie-a/a-b-1/", "https://www.google.com/", 3),
            ("/de/glossar/", "https://soccer-intelligence.com/de/methodik/", 1)]


def _zeile(dims: list[str], werte: list[float]) -> dict:
    return {"dimensionValues": [{"value": d} for d in dims], "metricValues": [{"value": str(w)} for w in werte]}


def antwort(anfrage: dict) -> dict:
    dims = [d["name"] for d in anfrage.get("dimensions") or []]
    bereiche = [b.get("name", "a") for b in anfrage["dateRanges"]]
    zwei = len(bereiche) > 1
    kopf = dims + (["dateRange"] if zwei else [])
    rows = []
    if not dims:
        rows = [_zeile([b] if zwei else [], SUMMEN[b]) for b in bereiche]
    elif dims[0] in REIHEN:
        for b in bereiche:
            faktor = 1 if b == "a" else 0
            rows += [_zeile([k] + ([b] if zwei else []), [w * faktor for w in v]) for k, v in REIHEN[dims[0]] if faktor]
    elif dims == ["countryId", "country"]:
        rows = [_zeile([c, n], [w]) for c, n, w in LAENDER]
    elif dims == ["pagePath"]:
        rows = [_zeile([p], [w, s]) for p, w, s in SEITEN]
    elif dims == ["pagePath", "pageReferrer"]:
        rows = [_zeile([p, r], [w]) for p, r, w in VERWEISE]
    elif dims[0] in ("date", "isoYearIsoWeek", "yearMonth"):
        von = date.fromisoformat(anfrage["dateRanges"][0]["startDate"])
        bis = date.fromisoformat(anfrage["dateRanges"][0]["endDate"])
        d, schluessel = max(von, date(2026, 11, 26)), {}
        while d <= bis:
            k = (d.strftime("%Y%m%d") if dims[0] == "date" else
                 f"{d.isocalendar()[0]}{d.isocalendar()[1]:02d}" if dims[0] == "isoYearIsoWeek" else d.strftime("%Y%m"))
            schluessel[k] = schluessel.get(k, 0) + (d.day % 4 + 1)    # Tage ohne Besuch fehlen bei GA4 nicht hier
            d += timedelta(days=1)
        rows = [_zeile([k], [w]) for k, w in schluessel.items()]
    return {"dimensionHeaders": [{"name": n} for n in kopf], "rows": rows}


class Antwort:
    def __init__(self, daten: dict, status: int = 200):
        self.status_code, self._daten, self.text = status, daten, ""

    def json(self):
        return self._daten


class Sitzung:
    """Wie AuthorizedSession: post(url, json=…, timeout=…)."""

    def __init__(self):
        self.anfragen = []

    def post(self, url, json=None, timeout=None):
        self.anfragen.append(json)
        return Antwort(antwort(json))
