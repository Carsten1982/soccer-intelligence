"""Einstellungen des SEO-Agenten (seit 0.40): Konfiguration, Pfade, Seitenarten, Zeitplan-Regeln.

Grenzwerte, Mengen und Zeiten stehen in app/config/seo.toml (docs/10_SEO_Agent.md, Abschnitt 4 und 6), nicht im Code.
"""

from __future__ import annotations

import os
import re
import tomllib
from datetime import datetime, time, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from core import settings

KONFIG_DATEI = settings.CONFIG_DIR / "seo.toml"
IMPORT_DIR = Path(os.environ.get("SI_IMPORT_DIR", "/import"))
ORDNER = "seo"                                   # unter /import
DATENBANK = "seo.sqlite"
BERICHT = "bericht.json"                         # das Einzige, was Website und Dashboard lesen
ZUSTAND = "zustand.json"                         # vom Auftrag geschrieben: Ergebnis je Auftrag
ZEITPLAN = "zeitplan.json"                       # vom Import-Dienst geschrieben: Versuche je Termin
SPERRE = "laeuft.json"                           # es läuft immer nur ein Auftrag

AUFTRAEGE = ("crawler", "pagespeed", "inspektion", "search_console", "bericht")   # Reihenfolge = Vorrang
NAMEN = {"crawler": "Website-Crawler", "pagespeed": "PageSpeed Insights", "inspektion": "Indexierungsprüfung",
         "search_console": "Google Search Console", "bericht": "SEO-Gesamtbericht"}
TAGE = {"Mo": 0, "Di": 1, "Mi": 2, "Do": 3, "Fr": 4, "Sa": 5, "So": 6}
TAG_NAMEN = {v: k for k, v in TAGE.items()}
FESTE_SEITEN = ("start", "spieltag", "methodik", "glossar", "kontakt", "impressum", "datenschutz", "cookie")


def ordner(base: Path | None = None) -> Path:
    return Path(base or IMPORT_DIR) / ORDNER


def laden(pfad: Path | None = None) -> dict:
    """seo.toml lesen. Fehlt sie oder ist sie ungültig, gibt es eine verständliche Ausnahme (kein Raten)."""
    p = Path(pfad or KONFIG_DATEI)
    try:
        return tomllib.loads(p.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise ValueError(f"Konfiguration des SEO-Agenten nicht lesbar ({p.name}): {e}") from None


# --- Seitenarten -----------------------------------------------------------------------------------------------

def seitenart(url: str, domain: str) -> dict:
    """Art einer Adresse der eigenen Website (start, spieltag, archiv, spiel, methodik, glossar, kontakt, impressum,
    datenschutz, cookie) mit Sprache, Liga und Saison-Slug; „sonstige“ für alles andere (z. B. /, /showcase).
    Nutzt die Adress-Erkennung der Website selbst, damit beide nie auseinanderlaufen."""
    from website import adressen
    teile = urlsplit(url)
    if f"{teile.scheme}://{teile.netloc}" != domain.rstrip("/"):
        return {"art": "extern", "lang": None, "liga": None, "saison": None}
    erkannt = adressen.erkennen(teile.path or "/")
    z = erkannt.ziel
    if z is None or erkannt.status == 404:
        return {"art": "sonstige", "lang": None, "liga": None, "saison": None}
    saison = adressen.saison_slug(z.saison) if z.saison else None
    return {"art": z.art, "lang": z.lang, "liga": z.liga or None, "saison": saison}


SITEMAP_TEIL = re.compile(r"/sitemaps/(?P<liga>[a-z0-9-]+?)-(?P<saison>\d{4}-\d{2})\.xml$")


# --- Zeitplan -------------------------------------------------------------------------------------------------

def regel(text: str) -> tuple[frozenset[int], time]:
    """„So 01:00“, „So,Mo 05:00“, „täglich 07:30“ → (Wochentage 0=Mo…6=So, Uhrzeit)."""
    try:
        tage_text, zeit_text = text.strip().split()
        stunde, minute = (int(x) for x in zeit_text.split(":"))
        if tage_text.lower() == "täglich":
            tage = frozenset(range(7))
        else:
            tage = frozenset(TAGE[t.strip()] for t in tage_text.split(","))
        return tage, time(stunde, minute)
    except (ValueError, KeyError):
        raise ValueError(f"Zeitplan nicht verständlich: „{text}“ (Beispiel: „So,Mo 05:00“ oder „täglich 07:30“)") from None


def letzter_termin(text: str, jetzt: datetime) -> datetime | None:
    """Letzter Termin der Regel, der nicht nach „jetzt“ liegt (höchstens 7 Tage zurück)."""
    tage, um = regel(text)
    for zurueck in range(8):
        tag = (jetzt - timedelta(days=zurueck)).date()
        t = datetime.combine(tag, um)
        if tag.weekday() in tage and t <= jetzt:
            return t
    return None


def naechster_termin(text: str, jetzt: datetime) -> datetime:
    """Nächster Termin der Regel nach „jetzt“."""
    tage, um = regel(text)
    for vor in range(8):
        tag = (jetzt + timedelta(days=vor)).date()
        t = datetime.combine(tag, um)
        if tag.weekday() in tage and t > jetzt:
            return t
    raise ValueError(f"Kein Termin in der Regel „{text}“")


def haeufigkeit(text: str) -> str:
    """Für die Anzeige: „Täglich 07:30“, „Wöchentlich (So) 01:00“, „Zweimal wöchentlich (So, Mo) 05:00“."""
    tage, um = regel(text)
    if len(tage) == 7:
        return f"Täglich {um:%H:%M}"
    namen = ", ".join(TAG_NAMEN[t] for t in sorted(tage, key=lambda t: (t != 6, t)))
    art = "Wöchentlich" if len(tage) == 1 else ("Zweimal wöchentlich" if len(tage) == 2 else f"{len(tage)}× wöchentlich")
    return f"{art} ({namen}) {um:%H:%M}"
