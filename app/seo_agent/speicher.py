"""Verlauf des SEO-Agenten in SQLite (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 5): /import/seo/seo.sqlite.

Nur der Container soccer-import schreibt hier. Website und Dashboard lesen nie die Datenbank, sondern bericht.json.

Aufbewahrung (Entscheid A19, Carsten 15.12.2026): Wochenwerte (Score, Prüfungen), Läufe, Empfehlungen und ihre
Statusänderungen (seit 0.41) unbefristet; Ergebnisse je
URL (Crawler, Indexierungsprüfung, PageSpeed) 12 Wochen – von der Indexierungsprüfung bleibt das letzte Ergebnis je
URL immer; Search-Console-Daten 16 Monate (wie bei Google). Werte aus seo.toml, [aufbewahrung].
"""

from __future__ import annotations

import json
import sqlite3
import zlib
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS laeufe (id INTEGER PRIMARY KEY, auftrag TEXT, beginn TEXT, ende TEXT, ok INTEGER,
    meldung TEXT, geplant INTEGER);
CREATE TABLE IF NOT EXISTS crawls (id INTEGER PRIMARY KEY, zeit TEXT, daten BLOB);
CREATE TABLE IF NOT EXISTS inspektion (url TEXT, zeit TEXT, verdict TEXT, abdeckung TEXT, indexierung TEXT,
    abruf TEXT, robots TEXT, google_canonical TEXT, eigener_canonical TEXT, letzter_crawl TEXT,
    PRIMARY KEY (url, zeit));
CREATE TABLE IF NOT EXISTS pagespeed (zeit TEXT, url TEXT, art TEXT, sprache TEXT, strategie TEXT, leistung INTEGER,
    seo INTEGER, barrierefreiheit INTEGER, praxis INTEGER, lcp_ms REAL, cls REAL, tbt_ms REAL, inp_ms REAL,
    viewport_ok INTEGER, mobil_befund TEXT, fehler TEXT, PRIMARY KEY (zeit, url, strategie));
CREATE TABLE IF NOT EXISTS gsc_tage (datum TEXT PRIMARY KEY, klicks REAL, impressionen REAL, position REAL);
CREATE TABLE IF NOT EXISTS gsc_seiten (datum TEXT, seite TEXT, klicks REAL, impressionen REAL, position REAL,
    PRIMARY KEY (datum, seite));
CREATE TABLE IF NOT EXISTS gsc_begriffe (datum TEXT, begriff TEXT, klicks REAL, impressionen REAL, position REAL,
    PRIMARY KEY (datum, begriff));
CREATE TABLE IF NOT EXISTS gsc_sitemaps (zeit TEXT, pfad TEXT, fehler INTEGER, warnungen INTEGER, geladen TEXT,
    ausstehend INTEGER, eingereicht INTEGER, PRIMARY KEY (zeit, pfad));
CREATE TABLE IF NOT EXISTS wochen (woche TEXT PRIMARY KEY, zeit TEXT, score INTEGER, daten TEXT);
CREATE TABLE IF NOT EXISTS empfehlungen (id TEXT PRIMARY KEY, regel TEXT, art TEXT, bereich TEXT, quelle TEXT,
    dringlichkeit TEXT, anzahl INTEGER, beispiele TEXT, detail TEXT, hash TEXT, stand TEXT, status TEXT,
    status_zeit TEXT, status_quelle TEXT, notiz TEXT, erstmals TEXT, zuletzt TEXT, behoben TEXT);
CREATE TABLE IF NOT EXISTS empfehlung_verlauf (nr INTEGER PRIMARY KEY, zeit TEXT, empfehlung TEXT, alt TEXT,
    neu TEXT, quelle TEXT, notiz TEXT);
CREATE TABLE IF NOT EXISTS ki_texte (hash TEXT PRIMARY KEY, zeit TEXT, modell TEXT, daten TEXT);
CREATE TABLE IF NOT EXISTS werte (name TEXT PRIMARY KEY, daten TEXT);
"""


def verbinden(pfad: Path, timeout: float = 60) -> sqlite3.Connection:
    Path(pfad).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(pfad), timeout=timeout)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    spalten = {r["name"] for r in db.execute("PRAGMA table_info(inspektion)")}
    if "rich" not in spalten:                       # seit 0.43: Rich-Results-Ergebnis der URL-Prüfung (JSON)
        with db:
            db.execute("ALTER TABLE inspektion ADD COLUMN rich TEXT")
    return db


# --- Läufe ------------------------------------------------------------------------------------------------------

def lauf_beginn(db, auftrag: str, beginn: datetime, geplant: bool) -> int:
    with db:
        c = db.execute("INSERT INTO laeufe (auftrag, beginn, geplant) VALUES (?, ?, ?)",
                       (auftrag, beginn.isoformat(timespec="seconds"), int(geplant)))
    return int(c.lastrowid)


def lauf_ende(db, lauf_id: int, ende: datetime, ok: bool, meldung: str) -> None:
    with db:
        db.execute("UPDATE laeufe SET ende = ?, ok = ?, meldung = ? WHERE id = ?",
                   (ende.isoformat(timespec="seconds"), int(ok), meldung[:500], lauf_id))


def letzte_laeufe(db) -> dict[str, dict]:
    """Je Auftrag der letzte beendete Lauf (spätere Läufe überschreiben frühere)."""
    return {r["auftrag"]: dict(r) for r in db.execute("SELECT * FROM laeufe WHERE ende IS NOT NULL ORDER BY id")}


# --- Crawler ----------------------------------------------------------------------------------------------------

def crawl_speichern(db, ergebnis: dict) -> None:
    with db:
        db.execute("INSERT INTO crawls (zeit, daten) VALUES (?, ?)",
                   (ergebnis["zeit"], zlib.compress(json.dumps(ergebnis, ensure_ascii=False).encode("utf-8"))))


def _crawl_daten(r) -> dict | None:
    """Ein gespeicherter Lauf (zlib-komprimiertes JSON) oder None."""
    return json.loads(zlib.decompress(r["daten"]).decode("utf-8")) if r else None


def letzter_crawl(db) -> dict | None:
    return _crawl_daten(db.execute("SELECT daten FROM crawls ORDER BY id DESC LIMIT 1").fetchone())


def vorletzter_crawl(db) -> dict | None:
    """Seit 0.43: der Lauf vor dem letzten (Prüfung „Sitemap-Inhalt“: stand die Adresse schon damals in der Sitemap?)."""
    return _crawl_daten(db.execute("SELECT daten FROM crawls ORDER BY id DESC LIMIT 1 OFFSET 1").fetchone())


# --- Indexierungsprüfung -----------------------------------------------------------------------------------------

def inspektion_speichern(db, url: str, zeit: datetime, e: dict) -> None:
    with db:
        db.execute("INSERT OR REPLACE INTO inspektion (url, zeit, verdict, abdeckung, indexierung, abruf, robots, "
                   "google_canonical, eigener_canonical, letzter_crawl, rich) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                   (url, zeit.isoformat(timespec="seconds"), e.get("verdict"), e.get("abdeckung"), e.get("indexierung"),
                    e.get("abruf"), e.get("robots"), e.get("google_canonical"), e.get("eigener_canonical"),
                    e.get("letzter_crawl"), json.dumps(e["rich"], ensure_ascii=False) if e.get("rich") else None))


def inspektion_letzte(db) -> dict[str, dict]:
    """Je URL das letzte Ergebnis."""
    out = {}
    for r in db.execute("SELECT * FROM inspektion ORDER BY zeit"):
        e = dict(r)
        try:
            e["rich"] = json.loads(e["rich"]) if e.get("rich") else None
        except ValueError:
            e["rich"] = None
        out[r["url"]] = e
    return out


# --- PageSpeed --------------------------------------------------------------------------------------------------

def pagespeed_speichern(db, zeit: datetime, url: str, art: str, sprache: str, strategie: str, w: dict,
                        fehler: str = "") -> None:
    with db:
        db.execute("INSERT OR REPLACE INTO pagespeed VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (zeit.isoformat(timespec="seconds"), url, art, sprache, strategie, w.get("leistung"), w.get("seo"),
                    w.get("barrierefreiheit"), w.get("praxis"), w.get("lcp_ms"), w.get("cls"), w.get("tbt_ms"),
                    w.get("inp_ms"), None if w.get("viewport_ok") is None else int(w["viewport_ok"]),
                    w.get("mobil_befund") or "", fehler))


def pagespeed_letzter_lauf(db) -> list[dict]:
    """Alle Messungen des letzten PageSpeed-Laufs (gleiche Startzeit des Laufs, siehe lauf.pagespeed)."""
    r = db.execute("SELECT MAX(zeit) AS z FROM pagespeed").fetchone()
    if not r or not r["z"]:
        return []
    return [dict(x) for x in db.execute("SELECT * FROM pagespeed WHERE zeit = ? ORDER BY art, sprache, strategie",
                                        (r["z"],))]


# --- Search Console ---------------------------------------------------------------------------------------------

def gsc_speichern(db, tabelle: str, schluessel: str, zeilen: list[dict], von: str, bis: str) -> None:
    """Zeitraum von–bis ersetzen (Google korrigiert die letzten Tage noch). tabelle: gsc_tage, gsc_seiten, gsc_begriffe."""
    assert tabelle in ("gsc_tage", "gsc_seiten", "gsc_begriffe")
    with db:
        db.execute(f"DELETE FROM {tabelle} WHERE datum BETWEEN ? AND ?", (von, bis))  # noqa: S608 - feste Namen
        for z in zeilen:
            werte = (z["date"], z["clicks"], z["impressions"], z["position"])
            if tabelle == "gsc_tage":
                db.execute("INSERT OR REPLACE INTO gsc_tage VALUES (?,?,?,?)", werte)
            else:
                db.execute(f"INSERT OR REPLACE INTO {tabelle} VALUES (?,?,?,?,?)",  # noqa: S608
                           (z["date"], z[schluessel], z["clicks"], z["impressions"], z["position"]))


def gsc_sitemaps_speichern(db, zeit: datetime, eintraege: list[dict]) -> None:
    with db:
        for e in eintraege:
            db.execute("INSERT OR REPLACE INTO gsc_sitemaps VALUES (?,?,?,?,?,?,?)",
                       (zeit.isoformat(timespec="seconds"), e["pfad"], e["fehler"], e["warnungen"], e["geladen"],
                        int(e["ausstehend"]), e["eingereicht"]))


def gsc_sitemaps_letzte(db) -> list[dict]:
    r = db.execute("SELECT MAX(zeit) AS z FROM gsc_sitemaps").fetchone()
    if not r or not r["z"]:
        return []
    return [dict(x) for x in db.execute("SELECT * FROM gsc_sitemaps WHERE zeit = ?", (r["z"],))]


def gsc_summen(db, tabelle: str, von: str, bis: str, spalte: str | None = None) -> dict | list:
    """Klicks, Impressionen, CTR und mittlere Position (nach Impressionen gewichtet) im Zeitraum; mit „spalte“ je
    Seite bzw. Suchbegriff."""
    gruppe = f", {spalte}" if spalte else ""
    sql = (f"SELECT SUM(klicks) AS k, SUM(impressionen) AS i, SUM(position * impressionen) AS pi{gruppe} "  # noqa: S608
           f"FROM {tabelle} WHERE datum BETWEEN ? AND ?" + (f" GROUP BY {spalte}" if spalte else ""))
    zeilen = [dict(r) for r in db.execute(sql, (von, bis))]
    for z in zeilen:
        k, i = z.get("k") or 0, z.get("i") or 0
        z["klicks"], z["impressionen"] = k, i
        z["ctr"] = (k * 100 / i) if i else None   # seit 0.44 zuerst mal 100: 29 / 400 ergibt 7,25 statt 7,2499…
        z["position"] = (z["pi"] / i) if i else None
    if spalte:
        return zeilen
    return zeilen[0] if zeilen else {"klicks": 0, "impressionen": 0, "ctr": None, "position": None}


def gsc_reihe(db, von: str, bis: str) -> list[dict]:
    return [dict(r) for r in db.execute("SELECT * FROM gsc_tage WHERE datum BETWEEN ? AND ? ORDER BY datum", (von, bis))]


def gsc_letzter_tag(db) -> str | None:
    r = db.execute("SELECT MAX(datum) AS d FROM gsc_tage").fetchone()
    return r["d"] if r else None


# --- Wochen -----------------------------------------------------------------------------------------------------

def woche_speichern(db, jetzt: datetime, score: int | None, daten: dict) -> str:
    woche = "{}-W{:02d}".format(*jetzt.isocalendar()[:2])
    with db:
        db.execute("INSERT OR REPLACE INTO wochen VALUES (?,?,?,?)",
                   (woche, jetzt.isoformat(timespec="seconds"), score, json.dumps(daten, ensure_ascii=False)))
    return woche


def wochen_alle(db) -> list[dict]:
    """Alle Wochenwerte mit Teilwerten und Zusammenfassung (Verlauf, unbefristet), älteste zuerst."""
    out = []
    for r in db.execute("SELECT woche, zeit, score, daten FROM wochen ORDER BY woche"):
        try:
            d = json.loads(r["daten"] or "{}")
        except ValueError:
            d = {}
        out.append({"woche": r["woche"], "zeit": r["zeit"], "score": r["score"], "teilwerte": d.get("teilwerte") or {},
                    "zusammenfassung": d.get("zusammenfassung") or {}})
    return out


def wochen(db, anzahl: int = 12) -> list[dict]:
    """Die letzten Wochenwerte, älteste zuerst."""
    zeilen = [dict(r) for r in db.execute("SELECT woche, zeit, score FROM wochen ORDER BY woche DESC LIMIT ?", (anzahl,))]
    return list(reversed(zeilen))


# --- Empfehlungen (seit 0.41; Statusänderungen unbefristet, A19) --------------------------------------------------

@contextmanager
def schreibsperre(db):
    """Eine Transaktion mit sofortiger Schreibsperre: Agent und Import-Dienst ändern Empfehlungen und schreiben
    empfehlungen.json nie gleichzeitig (sonst überschriebe eine ältere Fassung eine neuere)."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield db
    except BaseException:
        db.rollback()
        raise
    db.commit()


def empfehlungen_alle(db) -> dict[str, dict]:
    out = {}
    for r in db.execute("SELECT * FROM empfehlungen ORDER BY id"):
        e = dict(r)
        e["beispiele"] = json.loads(e["beispiele"] or "[]")
        e["detail"] = json.loads(e["detail"] or "{}")
        out[e["id"]] = e
    return out


def empfehlung_schreiben(db, e: dict) -> None:
    felder = ("id", "regel", "art", "bereich", "quelle", "dringlichkeit", "anzahl", "beispiele", "detail", "hash",
              "stand", "status", "status_zeit", "status_quelle", "notiz", "erstmals", "zuletzt", "behoben")
    werte = [json.dumps(e.get(f) or ([] if f == "beispiele" else {}), ensure_ascii=False)
             if f in ("beispiele", "detail") else e.get(f) for f in felder]
    db.execute(f"INSERT OR REPLACE INTO empfehlungen ({', '.join(felder)}) VALUES ({', '.join('?' * len(felder))})",  # noqa: S608
               werte)


def verlauf_eintragen(db, zeit: str, empfehlung: str, alt: str | None, neu: str, quelle: str, notiz: str = "") -> None:
    db.execute("INSERT INTO empfehlung_verlauf (zeit, empfehlung, alt, neu, quelle, notiz) VALUES (?,?,?,?,?,?)",
               (zeit, empfehlung, alt, neu, quelle, notiz))


def verlauf(db, anzahl: int = 300) -> list[dict]:
    """Die letzten Statusänderungen, neueste zuerst."""
    return [dict(r) for r in db.execute("SELECT * FROM empfehlung_verlauf ORDER BY nr DESC LIMIT ?", (anzahl,))]


def ki_text(db, schluessel: str) -> dict | None:
    r = db.execute("SELECT * FROM ki_texte WHERE hash = ?", (schluessel,)).fetchone()
    return {**json.loads(r["daten"]), "modell": r["modell"], "zeit": r["zeit"]} if r else None


def ki_text_speichern(db, schluessel: str, zeit: datetime, modell: str, texte: dict) -> None:
    with db:
        db.execute("INSERT OR REPLACE INTO ki_texte VALUES (?,?,?,?)",
                   (schluessel, zeit.isoformat(timespec="seconds"), modell, json.dumps(texte, ensure_ascii=False)))


def wert(db, name: str) -> dict:
    r = db.execute("SELECT daten FROM werte WHERE name = ?", (name,)).fetchone()
    return json.loads(r["daten"]) if r else {}


def wert_speichern(db, name: str, daten: dict) -> None:
    with db:
        db.execute("INSERT OR REPLACE INTO werte VALUES (?, ?)", (name, json.dumps(daten, ensure_ascii=False)))


# --- Aufräumen --------------------------------------------------------------------------------------------------

def aufraeumen(db, jetzt: datetime, url_wochen: int = 12, gsc_monate: int = 16) -> None:
    grenze = (jetzt - timedelta(weeks=url_wochen)).isoformat(timespec="seconds")
    gsc_grenze = (jetzt - timedelta(days=round(gsc_monate * 30.44))).date().isoformat()
    with db:
        db.execute("DELETE FROM crawls WHERE zeit < ? AND id <> (SELECT MAX(id) FROM crawls)", (grenze,))
        db.execute("DELETE FROM pagespeed WHERE zeit < ?", (grenze,))
        db.execute("DELETE FROM inspektion WHERE zeit < ? AND zeit <> (SELECT MAX(zeit) FROM inspektion i2 "
                   "WHERE i2.url = inspektion.url)", (grenze,))
        db.execute("DELETE FROM gsc_sitemaps WHERE zeit < ?", (grenze,))
        for t in ("gsc_tage", "gsc_seiten", "gsc_begriffe"):
            db.execute(f"DELETE FROM {t} WHERE datum < ?", (gsc_grenze,))  # noqa: S608 - feste Namen
