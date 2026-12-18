"""`lastmod` der Sitemap (seit 0.43; Konzept 08, Abschnitt 10, Variante B „Fingerabdruck“, Entscheid Carsten 18.12.2026).

`lastmod` sagt Google, wann sich der **sichtbare Hauptinhalt** einer Adresse zuletzt geändert hat. Google nutzt die
Angabe nur, wenn sie nachweislich stimmt – darum wird sie gemessen, nicht geschätzt:

1. Der Container `soccer-import` startet nach jedem stündlichen Schnappschuss-Lauf `python -m website.lastmod`
   (eigener Prozess, damit der Dienst die Daten der Website nicht dauerhaft im Speicher hält).
2. Für jede Adresse der Sitemap (beide Sprachen) wird die Seite mit denselben Funktionen wie auf der Website
   erzeugt und ein Fingerabdruck (SHA-256) ihres Hauptinhalts `<main id="inhalt">…</main>` gebildet. Kopf, Fuss,
   Navigation und Versionsnummern der Dateien (`?v=…`) zählen nicht.
3. Weicht der Fingerabdruck vom gespeicherten ab (oder ist die Adresse neu), gilt der Zeitpunkt dieses Laufs als
   neuer `lastmod`. Speicher: `import/seo/lastmod.json` – nur `soccer-import` schreibt, die Website liest.

Die Website (sitemap.py) setzt `lastmod` nur, wenn die Datei die Adresse kennt; sonst bleibt der Eintrag ohne
(nie geraten). Erster Lauf: alle Adressen mit dem Zeitpunkt des ersten Laufs.

Aufruf: python -m website.lastmod     ein Lauf sofort
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import adressen as A
from . import einstellungen as W

DATEI = Path("seo") / "lastmod.json"
VERSION = 1
TZ = ZoneInfo("Europe/Zurich")
MAIN = re.compile(r'<main id="inhalt">(.*?)</main>', re.S)
DATEI_VERSION = re.compile(r"\?v=[0-9a-f]+")


# --- Fingerabdruck ---------------------------------------------------------------------------------------------

def hauptinhalt(html: str) -> str:
    """Der Teil der Seite, der zählt: <main id="inhalt">, ohne Versionsnummern der Dateien."""
    m = MAIN.search(html or "")
    return DATEI_VERSION.sub("", m.group(1) if m else "")


def fingerabdruck(html: str) -> str:
    return hashlib.sha256(hauptinhalt(html).encode("utf-8")).hexdigest()


def _kontakt_formular():
    """Kontakt: Formular ohne Rechenaufgabe und Token (die wechseln bei jedem Aufruf) – sonst „ändert“ sich die
    Seite stündlich, ohne dass sich am Inhalt etwas geändert hat."""
    from .kontakt import Formular
    return Formular(aktiv=True)


def rendern(ziel: A.Ziel, daten, zp) -> str | None:
    """HTML einer Adresse der Sitemap, wie die öffentliche Website sie zeigt (ohne Vorschau-Präfix). None, wenn die
    Seite gerade nicht existiert."""
    from .seiten import Kontext, archiv_html, inhalt_html, spiel_html, spieltag_html, start_html
    from .spiel import spiel_daten
    from .spieltag import archiv_daten, spieltag_daten
    from .start import start_daten
    k = Kontext(prefix="", vorschau=False, jetzt=zp.jetzt, lang=ziel.lang, ziel=ziel)
    if ziel.art == "start":
        return start_html(start_daten(daten, zp), k, None)
    if ziel.art == "spieltag":
        return spieltag_html(spieltag_daten(daten, W.liga_aus_slug(ziel.liga), zp), k)
    if ziel.art == "archiv":
        seite = archiv_daten(daten, W.liga_aus_slug(ziel.liga), ziel.saison, ziel.nr, zp)
        return archiv_html(seite, k) if seite is not None else None
    if ziel.art == "spiel":
        seite = spiel_daten(daten, ziel.spiel_id, zp)
        return spiel_html(seite, k) if seite is not None else None
    werte = {"f": _kontakt_formular()} if ziel.art == "kontakt" else {}
    return inhalt_html(ziel.art, k, None, **werte)


def berechnen(daten, zp) -> dict[str, tuple[str, str]]:
    """Je absolute Adresse der Sitemap: (Teil der Sitemap, Fingerabdruck)."""
    from . import sitemap as SM
    out: dict[str, tuple[str, str]] = {}
    for teil, ziele in SM.ziele_je_teil(daten).items():
        for z in ziele:
            for lang in W.SPRACHEN:
                zl = z.in_sprache(lang)
                html = rendern(zl, daten, zp)
                if html is not None:
                    out[W.DOMAIN + A.pfad(zl)] = (teil, fingerabdruck(html))
    return out


# --- Speicher --------------------------------------------------------------------------------------------------

def _pfad(import_dir) -> Path:
    return Path(import_dir) / DATEI


def datei_lesen(import_dir) -> dict:
    """Inhalt von import/seo/lastmod.json; {} wenn die Datei fehlt oder nicht lesbar ist."""
    try:
        d = json.loads(_pfad(import_dir).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) and d.get("version") == VERSION else {}


def zeit_text(jetzt: datetime) -> str:
    """W3C-Datum mit Uhrzeit und Zeitzone (Schweizer Zeit), auf die Minute: 2026-12-18T14:00:00+01:00."""
    t = jetzt.replace(tzinfo=TZ) if jetzt.tzinfo is None else jetzt.astimezone(TZ)
    return t.replace(second=0, microsecond=0).isoformat(timespec="seconds")


def aktualisieren(import_dir, daten, jetzt: datetime, uhr=time.monotonic) -> dict:
    """Ein Lauf: Fingerabdrücke rechnen, mit dem Speicher vergleichen, Datei neu schreiben. Adressen, die nicht mehr
    in der Sitemap stehen, fallen weg (kommen sie zurück, gilt ihr Wiedereintritt als Änderung). Bei gesperrten
    Daten (Fehler in den Dateien, die Seiten zeigen nur einen Hinweis) bleibt die Datei unverändert."""
    start = uhr()
    if daten.bestand().gesperrt:
        return {"lauf": zeit_text(jetzt), "fehler": "Daten gesperrt – lastmod unverändert", "geschrieben": False}
    alt = datei_lesen(import_dir).get("adressen", {})
    neu = berechnen(daten, daten.zeitpunkt())
    zeit = zeit_text(jetzt)
    adressen, geaendert = {}, 0
    for url, (teil, fp) in sorted(neu.items()):
        vorher = alt.get(url) or {}
        if vorher.get("fp") == fp and vorher.get("lastmod"):
            adressen[url] = {"teil": teil, "fp": fp, "lastmod": vorher["lastmod"]}
        else:
            adressen[url] = {"teil": teil, "fp": fp, "lastmod": zeit}
            geaendert += 1
    stand = {"version": VERSION, "lauf": zeit, "anzahl": len(adressen), "geaendert": geaendert,
             "entfernt": len(set(alt) - set(adressen)), "dauer_s": round(uhr() - start, 1), "adressen": adressen}
    pfad = _pfad(import_dir)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_name(f".{pfad.name}.tmp")
    tmp.write_text(json.dumps(stand, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, pfad)
    return {k: v for k, v in stand.items() if k != "adressen"} | {"fehler": None, "geschrieben": True}


# --- Lesen auf der Website -------------------------------------------------------------------------------------

_LESEN = threading.Lock()
_ZWISCHEN: dict = {"schluessel": None, "daten": {}}


def stand(import_dir) -> tuple:
    """Schlüssel des Dateistands (für den Sitemap-Speicher in vorschau.py)."""
    try:
        st = _pfad(import_dir).stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return (None, None)


def adressen(import_dir) -> dict[str, dict]:
    """Adresse → {teil, lastmod}; einmal je Dateistand gelesen."""
    schluessel = (str(import_dir), *stand(import_dir))
    with _LESEN:
        if _ZWISCHEN["schluessel"] != schluessel:
            _ZWISCHEN["daten"] = datei_lesen(import_dir).get("adressen", {})
            _ZWISCHEN["schluessel"] = schluessel
        return _ZWISCHEN["daten"]


def je_teil(import_dir) -> dict[str, str]:
    """Teil der Sitemap → spätester lastmod seiner Einträge (für den Sitemap-Index)."""
    out: dict[str, str] = {}
    for e in adressen(import_dir).values():
        if e.get("teil") and e.get("lastmod"):
            t = e["teil"]
            if t not in out or datetime.fromisoformat(e["lastmod"]) > datetime.fromisoformat(out[t]):
                out[t] = e["lastmod"]
    return out


# --- Lauf von Hand / aus dem Import-Dienst ---------------------------------------------------------------------

def main() -> int:
    from importer.einstellungen import IMPORT_DIR

    from .daten import Daten
    try:
        rep = aktualisieren(IMPORT_DIR, Daten(IMPORT_DIR), datetime.now(TZ).replace(tzinfo=None))
    except Exception:  # noqa: BLE001 - Lauf gescheitert: die bisherige Datei bleibt, die Sitemap läuft weiter
        traceback.print_exc()
        print("lastmod: Lauf fehlgeschlagen – Datei unverändert", flush=True)
        return 1
    if rep["fehler"]:
        print(f"lastmod: {rep['fehler']}", flush=True)
        return 1
    print(f"lastmod: {rep['anzahl']} Adressen, {rep['geaendert']} geändert, {rep['entfernt']} entfernt "
          f"({rep['dauer_s']} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
