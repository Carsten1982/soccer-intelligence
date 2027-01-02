"""Laufzeiten gebuchter Dienste seit 0.23 (docs/09_Betrieb_EMail.md, Abschnitt 5).

Quelle: app/config/laufzeiten.toml (VPS, Domain, Postfach) und das Abo von API-Football aus dem letzten Bericht.
Ohne automatische Verlängerung: 30 Tage vorher Warnung, 7 Tage vorher kritisch. Mit automatischer Verlängerung:
14 Tage vorher Warnung „prüfen und nachtragen“ (die Datei kennt eine Verlängerung nicht von selbst).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from core import settings

DATEI = settings.CONFIG_DIR / "laufzeiten.toml"


@dataclass
class Laufzeit:
    name: str
    bis: date
    automatisch: bool

    def rest(self, heute: date) -> int:
        return (self.bis - heute).days

    def stufe(self, heute: date) -> str | None:
        """None (in Ordnung), „warnung“ oder „kritisch“."""
        r = self.rest(heute)
        if self.automatisch:
            return "kritisch" if r < 0 else "warnung" if r <= 14 else None
        return "kritisch" if r <= 7 else "warnung" if r <= 30 else None

    def farbe(self, heute: date) -> str:
        return {None: "ok", "warnung": "wn", "kritisch": "bad"}[self.stufe(heute)]


def _datum(x) -> date | None:
    """Datum aus der Datei: TOML-Datum, Datum mit Uhrzeit oder Text „JJJJ-MM-TT“ (seit 0.48); sonst None."""
    if isinstance(x, datetime):
        return x.date()
    if isinstance(x, date):
        return x
    try:
        return date.fromisoformat(str(x).strip())
    except ValueError:
        return None


def laden(datei: Path = DATEI, abo: dict | None = None) -> list[Laufzeit]:
    """Einträge der Datei, dazu das API-Abo aus dem Bericht ({"plan": …, "bis": "JJJJ-MM-TT"}).

    Seit 0.48: Ein Datum in Anführungszeichen wird gelesen; ein unlesbarer Eintrag wird übersprungen und im Protokoll
    gemeldet, statt Alarme, Statusmail und Dashboard zu stoppen.
    """
    out = []
    if Path(datei).exists():
        try:
            eintraege = tomllib.loads(Path(datei).read_text(encoding="utf-8")).get("dienst", [])
        except (OSError, ValueError) as e:
            print(f"Laufzeiten: {Path(datei).name} nicht lesbar ({type(e).__name__}) – übersprungen", flush=True)
            eintraege = []
        for d in eintraege if isinstance(eintraege, list) else []:
            bis = _datum(d.get("bis")) if isinstance(d, dict) else None
            if bis is None or not d.get("name"):
                print(f"Laufzeiten: Eintrag ohne lesbaren Namen oder Datum übersprungen: {str(d)[:80]}", flush=True)
                continue
            out.append(Laufzeit(str(d["name"]), bis, bool(d.get("automatisch", False))))
    if abo and abo.get("bis"):
        try:
            out.append(Laufzeit(f"API-Football ({abo.get('plan', 'Abo')})", date.fromisoformat(abo["bis"]), False))
        except ValueError:
            pass
    return sorted(out, key=lambda x: x.bis)
