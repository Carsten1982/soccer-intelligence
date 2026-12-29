"""Anzeigenamen der Vereine je Sprache (seit 0.21; Glossar Abschnitt 11, Konzept 08, Abschnitt 4.1).

Grundlage ist die Tabelle app/config/teamnamen_anzeige.csv (Liga; Name der Datenquelle; Deutsch; Englisch). Der Name der
Datenquelle bleibt in Datenbank, Spielplan, Schnappschuss und Adresse (Slug) unverändert; nur die Anzeige wechselt.
Fehlt ein Verein in der Tabelle (z. B. ein Aufsteiger), erscheint der Name der Datenquelle; welche fehlen, zeigt
fehlende() (Meldung im Reiter Datenimport/API). Die Veröffentlichung wird dadurch nicht blockiert.
"""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from pathlib import Path

from core.files import file_key

from . import einstellungen as W


@lru_cache(maxsize=4)
def _tabelle(pfad: str, schluessel: tuple) -> dict[tuple[str, str], dict[str, str]]:  # noqa: ARG001 - Cache-Schlüssel
    text = Path(pfad).read_text(encoding="utf-8")
    zeilen = [z for z in text.splitlines() if z.strip() and not z.lstrip().startswith("#")]
    out = {}
    for r in csv.DictReader(io.StringIO("\n".join(zeilen)), delimiter=";"):
        out[(r["liga"].strip(), r["name"].strip())] = {"de": r["de"].strip(), "en": r["en"].strip()}
    return out


def tabelle(pfad: Path | None = None) -> dict[tuple[str, str], dict[str, str]]:
    pfad = Path(pfad or W.TEAMNAMEN)
    try:
        return _tabelle(str(pfad), file_key(pfad))
    except (OSError, KeyError, csv.Error):
        return {}


def anzeige(liga: str, name: str, lang: str) -> str:
    """Anzeigename in der Sprache; ohne Eintrag der Name der Datenquelle."""
    eintrag = tabelle().get((liga, name))
    return (eintrag.get(lang) or name) if eintrag else name


WEICH = "\u00ad"                                  # weiche Trennstelle (soft hyphen), unsichtbar ausser beim Umbruch


@lru_cache(maxsize=4)
def _trennstellen(pfad: str, schluessel: tuple) -> tuple[tuple[str, str], ...]:  # noqa: ARG001 - Cache-Schlüssel
    import tomllib
    tab = tomllib.loads(Path(pfad).read_text(encoding="utf-8")).get("trennstellen") or {}
    return tuple((str(wort), str(mit).replace("|", WEICH)) for wort, mit in tab.items()
                 if str(mit).replace("|", "") == str(wort))


def trennbar(name: str, pfad: Path | None = None) -> str:
    """Seit 0.45 (UX-Review Release_27, Punkt 3): Teamname mit den weichen Trennstellen aus website.toml
    ([trennstellen]); nur für den sichtbaren Text (Jinja-Filter „trennbar“), nie für Title, JSON-LD oder Adressen.
    Ein Eintrag, dessen Trennung andere Buchstaben hätte als das Wort, wird nicht verwendet."""
    pfad = Path(pfad or W.WEBSITE_KONFIG)
    try:
        stellen = _trennstellen(str(pfad), file_key(pfad))
    except (OSError, ValueError):
        return name
    for wort, mit in stellen:
        name = name.replace(wort, mit)
    return name


def fehlende(paare) -> list[tuple[str, str]]:
    """(Liga, Name) aus paare, für die noch kein Anzeigename festgelegt ist, sortiert."""
    t = tabelle()
    return sorted({(liga, name) for liga, name in paare if (liga, name) not in t})
