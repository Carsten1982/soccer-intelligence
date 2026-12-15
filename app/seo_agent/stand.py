"""Kurzer Stand des SEO-Agenten für Statusmail und Reiter „Datenimport/API“ (seit 0.40, Entscheid A20: kein Alarm,
eine Zeile in Statusmail und Dashboard). Liest nur /import/seo/bericht.json."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from . import einstellungen as E


def laden(base: Path) -> dict | None:
    try:
        return json.loads((E.ordner(base) / E.BERICHT).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _zeit(iso: str | None) -> str:
    try:
        return f"{datetime.fromisoformat(iso):%d.%m. %H:%M}" if iso else "–"
    except ValueError:
        return "–"


def zusammenfassung(b: dict) -> str:
    z = b.get("zusammenfassung") or {}
    text = f"{z.get('fehler', 0)} Fehler · {z.get('warnung', 0)} Warnungen · {z.get('bestanden', 0)} Bestanden"
    return text + (f" · {z['nicht_geprueft']} nicht geprüft" if z.get("nicht_geprueft") else "")


def score_text(b: dict) -> str:
    sc = b.get("score") or {}
    if sc.get("gesamt") is None:
        return "Qualitätsscore noch offen"
    text = f"Qualitätsscore {sc['gesamt']} ({sc.get('einstufung_text')})"
    if sc.get("veraenderung") is not None:
        zahl = f"{sc['veraenderung']:+d}".replace("-", "−")
        text += f", {zahl} gegenüber Vorwoche"
    return text


def gescheitert(b: dict) -> list[dict]:
    return [lauf for lauf in b.get("laeufe") or [] if lauf.get("ok") is False]


def statusmail_zeilen(base: Path) -> list[str]:
    b = laden(base)
    if not b:
        return ["- Noch keine Ergebnisse (der Agent startet nach dem Einspielen von selbst; docs/10_SEO_Agent.md)."]
    zeilen = [f"- {score_text(b)}", f"- Prüfungen: {zusammenfassung(b)}"]
    fehl = gescheitert(b)
    for lauf in fehl:
        zeilen.append(f"- Fehlgeschlagen: {lauf['name']} ({_zeit(lauf.get('letzter'))}): {lauf.get('ergebnis')}")
    if not fehl:
        zeilen.append(f"- Alle Läufe in Ordnung (Crawler zuletzt {_zeit(b.get('crawl_zeit'))}).")
    return zeilen


def kurz(base: Path) -> tuple[str, bool]:
    """Eine Zeile für den Reiter Datenimport/API: (Text, alles in Ordnung?)."""
    b = laden(base)
    if not b:
        return "SEO-Agent: noch keine Ergebnisse", True
    fehl = gescheitert(b)
    text = f"SEO-Agent: {score_text(b)} · {zusammenfassung(b)}"
    if fehl:
        text += " · fehlgeschlagen: " + ", ".join(f"{lauf['name']} ({lauf.get('ergebnis')})" for lauf in fehl)
    return text, not fehl
