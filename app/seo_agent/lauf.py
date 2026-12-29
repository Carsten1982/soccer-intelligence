"""Aufträge des SEO-Agenten ausführen (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 6).

Jeder Auftrag läuft als eigener Prozess (vom Import-Dienst gestartet, siehe zeitplan.py, oder von Hand), damit lange
Läufe den Import-Dienst nie aufhalten. Es läuft immer nur ein Auftrag (Sperre /import/seo/laeuft.json). Nach jedem
Auftrag entsteht bericht.json neu; der wöchentliche Gesamtbericht hält zusätzlich die Wochenwerte fest und räumt auf.

Aufruf (im Container soccer-import; Befehle auch in docs/01_Technisches_Setup.md, Abschnitt 6.10):
    python -m seo_agent.lauf pruefen          Zugänge prüfen (Website, Search Console, URL-Prüfung, PageSpeed, OpenAI)
    python -m seo_agent.lauf crawler          ein Auftrag von Hand: crawler | pagespeed | inspektion |
                                              search_console | bericht
    python -m seo_agent.lauf alles            alle Aufträge nacheinander (ca. eine Stunde)
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import traceback
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from core import settings

from . import crawler as C
from . import einstellungen as E
from . import empfehlungen as EM
from . import google as G
from . import ki as K
from . import pruefungen as P
from . import speicher as S

SPERRE_HOECHSTENS = timedelta(hours=4)


def _jetzt() -> datetime:
    return datetime.now(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None, microsecond=0)


def _drucken(text: str) -> None:
    print(text, flush=True)


def lesen(pfad: Path) -> dict:
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def speichern(pfad: Path, daten: dict) -> None:
    pfad = Path(pfad)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_name(f".{pfad.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, pfad)


# --- Sperre -----------------------------------------------------------------------------------------------------

def prozess_lebt(pid: int) -> bool:
    if not isinstance(pid, int) or pid <= 0:          # 0 hiesse „eigene Prozessgruppe“ und lebte immer
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except (OSError, TypeError, ValueError):
        return False
    return True


def sperre_lesen(ordner: Path, jetzt: datetime) -> dict | None:
    """Die gültige Sperre oder None (eine Sperre ohne lebenden Prozess oder älter als 4 Stunden gilt nicht)."""
    s = lesen(ordner / E.SPERRE)
    if not s:
        return None
    try:
        alt = jetzt - datetime.fromisoformat(s["seit"]) > SPERRE_HOECHSTENS
    except (KeyError, ValueError):
        alt = True
    return None if alt or not prozess_lebt(int(s.get("pid") or 0)) else s


def sperren(ordner: Path, auftrag: str, jetzt: datetime) -> dict | None:
    """Sperre setzen. Gibt die fremde Sperre zurück, wenn schon ein Auftrag läuft, sonst None."""
    ordner.mkdir(parents=True, exist_ok=True)
    pfad = ordner / E.SPERRE
    for _ in range(2):
        try:
            fd = os.open(pfad, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            fremd = sperre_lesen(ordner, jetzt)
            if fremd:
                return fremd
            pfad.unlink(missing_ok=True)                    # verwaiste Sperre (Neustart, Absturz)
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"auftrag": auftrag, "pid": os.getpid(), "seit": jetzt.isoformat()}, fh)
        return None
    return {"auftrag": "?", "seit": jetzt.isoformat()}


def entsperren(ordner: Path) -> None:
    s = lesen(ordner / E.SPERRE)
    if s.get("pid") == os.getpid():
        (ordner / E.SPERRE).unlink(missing_ok=True)


# --- Aufträge ---------------------------------------------------------------------------------------------------

def auftrag_crawler(konfig, db, jetzt, holen=None, zertifikat=None, **_) -> str:
    k = konfig["crawler"]
    holen = holen or C.gedrosselt(C.http_holer(k["benutzerkennung"], k["zeitlimit_s"]), k["seiten_pro_sekunde"])
    ergebnis = C.crawlen(konfig, holen, jetzt, zertifikat=zertifikat or C.zertifikat_pruefen)
    S.crawl_speichern(db, ergebnis)
    n = len(ergebnis["seiten"])
    if n == 0:
        raise G.Fehler("Crawler: keine Seite gelesen – Website oder Sitemap nicht erreichbar.")
    return f"{n} Seiten geprüft" + (f" (abgebrochen: {ergebnis['abgebrochen']})" if ergebnis["abgebrochen"] else "")


def vertreter(crawl: dict, arten: list[str]) -> list[tuple[str, str, str]]:
    """Je Seitenart und Sprache eine Beispielseite (A13): → [(art, sprache, url)]. Spieltag und Archiv bevorzugt
    Bundesliga (neuester Spieltag), Spielseite die meistverlinkte."""
    seiten = {u: s for u, s in crawl.get("seiten", {}).items() if s.get("status") == 200 and "title" in s}
    inlinks = crawl.get("inlinks", {})

    def spieltag_rang(u):
        """Bundesliga vor anderen Ligen, dann neueste Saison, dann höchste Nummer am Ende der Adresse."""
        letzter = u.rstrip("/").split("/")[-1]
        nr = int(letzter) if letzter.isdigit() else 0
        return (seiten[u].get("liga") == "bundesliga", seiten[u].get("saison") or "", nr, u)

    out = []
    for art in arten:
        for lang in ("de", "en"):
            kand = [u for u, s in seiten.items() if s.get("art") == art and s.get("lang") == lang]
            if not kand:
                continue
            if art in ("spieltag", "archiv"):
                wahl = max(kand, key=spieltag_rang)
            elif art == "spiel":
                wahl = min(kand, key=lambda u: (-inlinks.get(u, 0), u))
            else:
                wahl = sorted(kand)[0]
            out.append((art, lang, wahl))
    return out


def auftrag_pagespeed(konfig, db, jetzt, env=None, messen=None, **_) -> str:
    k = konfig["pagespeed"]
    schluessel = G.psi_schluessel(env)
    if not schluessel:
        raise G.Fehler(f"PageSpeed: Schlüssel fehlt – {G.PSI_VAR} in .env eintragen ({G.ANLEITUNG}).")
    crawl = S.letzter_crawl(db)
    if not crawl:
        raise G.Fehler("PageSpeed: Noch kein Crawler-Lauf (die Beispielseiten kommen aus dem Crawler).")
    messen = messen or (lambda url, strategie: G.messen(url, strategie, schluessel, zeitlimit=k["zeitlimit_s"]))
    ok = fehler = 0
    for art, lang, url in vertreter(crawl, k["seitenarten"]):
        for strategie in k["strategien"]:
            try:
                w = messen(url, strategie)
                S.pagespeed_speichern(db, jetzt, url, art, lang, strategie, w)
                ok += 1
            except G.Kontingent:
                raise
            except G.Fehler as e:
                if ok == 0 and fehler >= 2:                    # gleich zu Beginn dreimal gescheitert: Zugang prüfen
                    raise
                S.pagespeed_speichern(db, jetzt, url, art, lang, strategie, {}, str(e))
                fehler += 1
    return f"{ok} Messungen" + (f", {fehler} gescheitert" if fehler else "")


def kandidaten(crawl: dict, letzte: dict, konfig: dict, jetzt: datetime) -> list[str]:
    """Reihenfolge der Indexierungsprüfung (Prüfstrategie, Briefing Abschnitt 6): 1. noch nie geprüft (Kernseiten
    zuerst), 2. Kernseiten, die älter als `kernseiten_alle_tage` sind, 3. alle übrigen, die älteste Prüfung zuerst.
    Seit 0.41 fallen Adressen weg, die jünger als `erneut_nach_tagen` geprüft sind: Der Montag prüft nur, was am
    Sonntag nicht drankam (vorher prüfte er dieselben Adressen ein zweites Mal)."""
    kern = set(konfig.get("kernseiten", []))
    tage = konfig["inspektion"]["kernseiten_alle_tage"]
    erneut = timedelta(days=konfig["inspektion"].get("erneut_nach_tagen", 0))
    seiten = {u: s for u, s in crawl.get("seiten", {}).items() if s.get("status") == 200 and s.get("indexierbar")}

    def rang(u):
        r = letzte.get(u)
        ist_kern = seiten[u].get("art") in kern
        if r is None:
            return (0, not ist_kern, "", u)
        alt = datetime.fromisoformat(r["zeit"])
        if ist_kern and jetzt - alt >= timedelta(days=tage):
            return (1, False, r["zeit"], u)
        return (2, False, r["zeit"], u)
    faellig = [u for u in seiten if u not in letzte or jetzt - datetime.fromisoformat(letzte[u]["zeit"]) >= erneut]
    return sorted(faellig, key=rang)


class Takt:
    """Gemeinsamer Takt für alle gleichzeitigen Anfragen: höchstens `pro_sekunde` Anfragen beginnen je Sekunde."""

    def __init__(self, pro_sekunde: float, schlafen=time.sleep, uhr=time.monotonic):
        self.abstand, self.schlafen, self.uhr = 1.0 / float(pro_sekunde), schlafen, uhr
        self.naechste = None
        self.sperre = threading.Lock()

    def warten(self) -> None:
        with self.sperre:
            jetzt = self.uhr()
            if self.naechste is not None and self.naechste > jetzt:
                self.schlafen(self.naechste - jetzt)
                jetzt = self.naechste
            self.naechste = jetzt + self.abstand


def auftrag_inspektion(konfig, db, jetzt, sitzung_bauen=None, inspizieren=None, schlafen=time.sleep, **_) -> str:
    """URL-Prüfung, seit 0.41 mit `parallel` gleichzeitigen Anfragen (Google antwortet langsam, ca. 7 s je Adresse).
    Jeder Arbeitsfaden hat eine eigene Sitzung; gespeichert wird nur im Hauptfaden. Die erste Abfrage läuft allein:
    scheitert sie, fehlt der Zugang und der Lauf bricht ab. Bei erschöpftem Kontingent beginnt keine neue Anfrage."""
    k = konfig["inspektion"]
    crawl = S.letzter_crawl(db)
    if not crawl:
        raise G.Fehler("URL-Prüfung: Noch kein Crawler-Lauf (die Adressen kommen aus dem Crawler).")
    liste = kandidaten(crawl, S.inspektion_letzte(db), konfig, jetzt)[: int(k["pro_lauf"])]
    if not liste:
        return "Alle Adressen sind aktuell geprüft"
    if inspizieren is None:
        lokal = threading.local()
        bauen = sitzung_bauen or G.sitzung

        def inspizieren(url):
            if not hasattr(lokal, "s"):
                lokal.s, _konto = bauen()
            return G.inspizieren(lokal.s, konfig["search_console_property"], url, k["sprache"])
    takt = Takt(k["pro_sekunde"], schlafen)
    stopp = threading.Event()

    def eine(url):
        if stopp.is_set():
            return url, None, "uebersprungen"
        takt.warten()
        try:
            return url, inspizieren(url), None
        except G.Kontingent:
            stopp.set()
            return url, None, "kontingent"
        except G.Fehler:
            return url, None, "fehler"

    takt.warten()
    try:
        e = inspizieren(liste[0])                          # G.Fehler geht weiter: Zugang fehlt, Lauf gescheitert
    except G.Kontingent:
        return "0 Adressen geprüft – Tageskontingent erschöpft, Rest am nächsten Termin"
    S.inspektion_speichern(db, liste[0], jetzt, e)
    n, gescheitert = 1, 0
    parallel = max(1, int(k.get("parallel", 1)))
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        offen = set()
        rest = iter(liste[1:])
        for url in rest:                                   # nicht alle auf einmal einreihen: Stopp greift sofort
            offen.add(pool.submit(eine, url))
            if len(offen) >= 2 * parallel:
                break
        while offen:
            fertig, offen = wait(offen, return_when=FIRST_COMPLETED)
            for f in fertig:
                url, e, fehler = f.result()
                if fehler is None:
                    S.inspektion_speichern(db, url, jetzt, e)
                    n += 1
                elif fehler == "fehler":
                    gescheitert += 1
                if not stopp.is_set():
                    naechste = next(rest, None)
                    if naechste is not None:
                        offen.add(pool.submit(eine, naechste))
    if stopp.is_set():
        return f"{n} Adressen geprüft – Tageskontingent erschöpft, Rest am nächsten Termin"
    return f"{n} Adressen geprüft" + (f", {gescheitert} gescheitert" if gescheitert else "")


def auftrag_search_console(konfig, db, jetzt, sitzung_bauen=None, **_) -> str:
    k = konfig["search_console"]
    s, _konto = (sitzung_bauen or G.sitzung)()
    site = konfig["search_console_property"]
    bis = jetzt.date()
    von = bis - timedelta(days=int(k["tage"]))
    for tabelle, dims, schluessel in (("gsc_tage", ["date"], None), ("gsc_seiten", ["date", "page"], "page"),
                                      ("gsc_begriffe", ["date", "query"], "query")):
        zeilen = G.suchanalyse(s, site, von, bis, dims, int(k["zeilen_hoechstens"]))
        S.gsc_speichern(db, tabelle, schluessel, zeilen, von.isoformat(), bis.isoformat())
    S.gsc_sitemaps_speichern(db, jetzt, G.sitemaps(s, site))
    letzter = S.gsc_letzter_tag(db)
    if not letzter:
        return "Noch keine Suchdaten bei Google (neue Property oder keine Impressionen)"
    z = S.gsc_summen(db, "gsc_tage", (datetime.fromisoformat(letzter) - timedelta(days=27)).date().isoformat(), letzter)
    return f"Daten bis {datetime.fromisoformat(letzter):%d.%m.%Y}: {P.zahl(z['klicks'])} Klicks in 28 Tagen"


def auftrag_bericht(konfig, db, jetzt, **_) -> str:
    """Wöchentlicher Gesamtbericht: Wochenwerte festhalten (Verlauf des Scores), alte Ergebnisse aufräumen."""
    b = P.erstellen(db, konfig, jetzt)
    a = konfig["aufbewahrung"]
    woche = S.woche_speichern(db, jetzt, b["score"]["gesamt"], {"teilwerte": b["score"]["teilwerte"],
                                                                 "zusammenfassung": b["zusammenfassung"]})
    S.aufraeumen(db, jetzt, a["url_ergebnisse_wochen"], a["search_console_monate"])
    gesamt = b["score"]["gesamt"]
    return f"Woche {woche}: Score {gesamt if gesamt is not None else '–'}"


AUFTRAG = {"crawler": auftrag_crawler, "pagespeed": auftrag_pagespeed, "inspektion": auftrag_inspektion,
           "search_console": auftrag_search_console, "bericht": auftrag_bericht}


# --- Ausführen --------------------------------------------------------------------------------------------------

def laeufe_liste(konfig: dict, db, jetzt: datetime, ordner: Path | None = None) -> list[dict]:
    """Für die Anzeige „Prüfläufe“: Quelle, Häufigkeit, letzter und nächster Lauf, Ergebnis."""
    letzte = S.letzte_laeufe(db)
    sperre = sperre_lesen(ordner, jetzt) if ordner else None
    if sperre and sperre.get("pid") == os.getpid():
        sperre = None                                     # der eigene Auftrag ist schon beendet (Bericht am Schluss)
    out = []
    for a in E.AUFTRAEGE:
        regel = konfig["zeitplan"][a]
        r = letzte.get(a) or {}
        out.append({"auftrag": a, "name": E.NAMEN[a], "haeufigkeit": E.haeufigkeit(regel),
                    "letzter": r.get("ende"), "ok": None if not r else bool(r.get("ok")), "ergebnis": r.get("meldung"),
                    "naechster": E.naechster_termin(regel, jetzt).isoformat(timespec="minutes"),
                    "laeuft_seit": sperre["seit"] if sperre and sperre.get("auftrag") == a else None})
    return out


def bericht_schreiben(konfig: dict, db, jetzt: datetime, ordner: Path, env=None, ki_senden=None) -> dict:
    """bericht.json neu schreiben, danach die Empfehlungen nachführen (seit 0.41, empfehlungen.json)."""
    b = P.erstellen(db, konfig, jetzt, laeufe_liste(konfig, db, jetzt, ordner))
    P.schreiben(ordner / E.BERICHT, b)
    try:
        EM.aktualisieren(db, konfig, b, jetzt, ordner, env=env, senden=ki_senden)
    except Exception:  # noqa: BLE001 - Empfehlungen scheitern: der Bericht bleibt gültig
        traceback.print_exc()
    return b


def ausfuehren(auftrag: str, base: Path | None = None, jetzt: datetime | None = None, geplant: bool = False,
               konfig: dict | None = None, protokoll=_drucken, uhr=_jetzt, **mittel) -> tuple[bool, str]:
    """Einen Auftrag ausführen: Sperre, Lauf, Ergebnis festhalten, Bericht neu schreiben. Wirft nie."""
    jetzt = jetzt or _jetzt()
    ordner = E.ordner(base)
    konfig = konfig or E.laden()
    fremd = sperren(ordner, auftrag, jetzt)
    if fremd:
        return False, f"Es läuft bereits ein Auftrag: {E.NAMEN.get(fremd.get('auftrag'), fremd.get('auftrag'))} seit {fremd.get('seit')}"
    try:
        db = S.verbinden(ordner / E.DATENBANK)
        try:
            lauf_id = S.lauf_beginn(db, auftrag, jetzt, geplant)
            protokoll(f"SEO-Agent: {E.NAMEN[auftrag]} beginnt ({jetzt:%d.%m.%Y %H:%M})")
            try:
                meldung, ok = AUFTRAG[auftrag](konfig, db, jetzt, **mittel), True
            except G.Kontingent as e:
                meldung, ok = str(e), True
            except G.Fehler as e:
                meldung, ok = str(e), False
            except Exception as e:  # noqa: BLE001 - jeder Fehler wird festgehalten, der Agent läuft weiter
                traceback.print_exc()
                meldung, ok = f"Unerwarteter Fehler ({type(e).__name__})", False
            ende = max(uhr(), jetzt)
            S.lauf_ende(db, lauf_id, ende, ok, meldung)
            zustand = lesen(ordner / E.ZUSTAND)
            zustand[auftrag] = {"beginn": jetzt.isoformat(), "ende": ende.isoformat(), "ok": ok, "meldung": meldung}
            speichern(ordner / E.ZUSTAND, zustand)
            protokoll(f"SEO-Agent: {E.NAMEN[auftrag]} {'fertig' if ok else 'FEHLER'} – {meldung}")
            try:
                bericht_schreiben(konfig, db, ende, ordner, env=mittel.get("env"), ki_senden=mittel.get("ki_senden"))
            except Exception:  # noqa: BLE001 - Bericht scheitert: Ergebnis des Auftrags bleibt gespeichert
                traceback.print_exc()
            return ok, meldung
        finally:
            db.close()
    finally:
        entsperren(ordner)


# --- Zugänge prüfen (beim Einspielen) ---------------------------------------------------------------------------

def pruefen(konfig: dict | None = None, env=None, holen=None, sitzung_bauen=None, messen=None,
            ausgabe=print, ki_senden=None) -> int:
    """Website, Search Console, URL-Prüfung, PageSpeed und OpenAI je mit einer kleinen Anfrage. 0 = alles in Ordnung.
    Fehlt der OpenAI-Schlüssel, ist das nur ein Hinweis (die Empfehlungen nutzen dann die Regeltexte)."""
    konfig = konfig or E.laden()
    domain = konfig["domain"].rstrip("/")
    site = konfig["search_console_property"]
    fehler = 0
    holen = holen or C.http_holer(konfig["crawler"]["benutzerkennung"], konfig["crawler"]["zeitlimit_s"])
    r, s = holen(f"{domain}/robots.txt"), holen(f"{domain}/sitemap.xml")
    if r.status == 200 and s.status == 200:
        ausgabe(f"Website: in Ordnung – robots.txt und Sitemap erreichbar ({domain}).")
    else:
        fehler += 1
        ausgabe(f"FEHLER Website: robots.txt {r.status or r.fehler}, Sitemap {s.status or s.fehler}.")
    try:
        sitzung, konto = sitzung_bauen() if sitzung_bauen else G.sitzung(env)
        props = G.properties(sitzung)
        eintrag = next((p for p in props if p["site"] == site), None)
        if eintrag is None:
            gesehen = ", ".join(p["site"] for p in props) or "keine"
            raise G.Fehler(f"Search Console: Das Dienstkonto {konto} sieht die Property {site} nicht (sichtbar: "
                           f"{gesehen}). In der Search Console als Nutzer eintragen ({G.ANLEITUNG}).")
        ausgabe(f"Search Console: in Ordnung – Property {site}, Berechtigung {eintrag['recht']}, Dienstkonto {konto}.")
        e = G.inspizieren(sitzung, site, f"{domain}/de/", konfig["inspektion"]["sprache"])
        ausgabe(f"URL-Prüfung: in Ordnung – Startseite /de/: {G.abdeckung_deutsch(e.get('abdeckung'))}.")
    except G.Fehler as e:
        fehler += 1
        ausgabe(f"FEHLER {e}")
    try:
        schluessel = G.psi_schluessel(env)
        w = (messen or (lambda: G.messen(f"{domain}/de/", "desktop", schluessel,
                                         zeitlimit=konfig["pagespeed"]["zeitlimit_s"])))()
        ausgabe(f"PageSpeed: in Ordnung – /de/ Desktop: Leistung {w.get('leistung')}, SEO {w.get('seo')}.")
    except G.Fehler as e:
        fehler += 1
        ausgabe(f"FEHLER {e}")
    schl, name = K.schluessel(env), K.modell(konfig, env)
    if not schl:
        ausgabe(f"OpenAI: nicht eingerichtet ({K.VAR} fehlt) – Empfehlungen mit den Regeltexten ({K.ANLEITUNG}).")
    else:
        try:
            K.modell_pruefen(name, schl, senden=ki_senden)
            ausgabe(f"OpenAI: in Ordnung – Modell {name} verfügbar.")
        except K.Fehler as e:
            fehler += 1
            ausgabe(f"FEHLER {e}")
    return 0 if fehler == 0 else 1


def main(argv: list[str]) -> int:
    befehl = argv[0] if argv else ""
    if befehl == "pruefen":
        return pruefen()
    if befehl == "alles":
        ergebnisse = [ausfuehren(a) for a in E.AUFTRAEGE]
        return 0 if all(ok for ok, _ in ergebnisse) else 1
    if befehl in E.AUFTRAEGE:
        ok, meldung = ausfuehren(befehl, geplant="--geplant" in argv)
        if not ok and "--geplant" not in argv:
            print(meldung)
        return 0 if ok else 1
    print("Aufruf: python -m seo_agent.lauf pruefen | alles | " + " | ".join(E.AUFTRAEGE))
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
