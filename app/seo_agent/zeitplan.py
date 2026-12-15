"""Zeitplan des SEO-Agenten (seit 0.40; docs/10_SEO_Agent.md, Abschnitt 6).

Der Import-Dienst ruft `starten` jede Minute auf. Ein Auftrag ist fällig, wenn sein letzter Termin (seo.toml,
[zeitplan]) noch nicht erfolgreich erledigt ist – auch ein von Hand gestarteter Lauf nach dem Termin zählt. So holt
der Agent einen verpassten Termin (Server aus, Neustart) einmal nach; direkt nach dem ersten Einspielen laufen darum
alle Aufträge einmal nacheinander. Nach einem Fehlschlag frühestens `neuer_versuch_min` später erneut, höchstens
dreimal je Termin; danach erst am nächsten Termin (oder von Hand).

Der Auftrag läuft als eigener Prozess (python -m seo_agent.lauf <auftrag> --geplant): Der Import-Dienst wartet nie
auf ihn, und es läuft immer nur ein Auftrag. Fehler hier halten den Import-Dienst nie an.
"""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from . import einstellungen as E
from . import lauf as L

VERSUCHE_HOECHSTENS = 3
APP_DIR = Path(__file__).resolve().parents[1]
_PROZESSE: dict[str, subprocess.Popen] = {}


def faellig(konfig: dict, plan: dict, zustand: dict, jetzt: datetime) -> tuple[str, datetime] | None:
    """Erster fälliger Auftrag (Reihenfolge E.AUFTRAEGE) mit seinem Termin, sonst None."""
    z = konfig["zeitplan"]
    pause = timedelta(minutes=int(z.get("neuer_versuch_min", 60)))
    for a in E.AUFTRAEGE:
        termin = E.letzter_termin(z[a], jetzt)
        if termin is None:
            continue
        erg = zustand.get(a) or {}
        try:
            erledigt = erg.get("ok") and datetime.fromisoformat(erg["beginn"]) >= termin
        except (KeyError, ValueError):
            erledigt = False
        if erledigt:
            continue
        p = plan.get(a) or {}
        if p.get("termin") == termin.isoformat():
            if int(p.get("versuche") or 0) >= VERSUCHE_HOECHSTENS:
                continue
            try:
                if jetzt - datetime.fromisoformat(p["letzter"]) < pause:
                    continue
            except (KeyError, ValueError):
                pass
        return a, termin
    return None


def _aufraeumen() -> None:
    """Beendete Prozesse abholen (sonst bleiben Zombies im Container)."""
    for a, p in list(_PROZESSE.items()):
        if p.poll() is not None:
            del _PROZESSE[a]


def eingeschaltet(env=None) -> bool:
    """SI_SEO_AGENT=0 schaltet den Zeitplan aus (Tests; im Betrieb als Notaus über .env und docker-compose.yml)."""
    env = os.environ if env is None else env
    return (env.get("SI_SEO_AGENT") or "1").strip() != "0"


def starten(base: Path, jetzt: datetime, konfig: dict | None = None, popen=None, env=None) -> str | None:
    """Fälligen Auftrag als eigenen Prozess starten. Gibt den Auftrag zurück oder None."""
    if not eingeschaltet(env):
        return None
    _aufraeumen()
    if _PROZESSE:
        return None
    ordner = E.ordner(base)
    if L.sperre_lesen(ordner, jetzt):
        return None                                         # z. B. ein Lauf von Hand
    konfig = konfig or E.laden()
    plan = L.lesen(ordner / E.ZEITPLAN)
    wahl = faellig(konfig, plan, L.lesen(ordner / E.ZUSTAND), jetzt)
    if wahl is None:
        return None
    auftrag, termin = wahl
    alt = plan.get(auftrag) or {}
    versuche = int(alt.get("versuche") or 0) if alt.get("termin") == termin.isoformat() else 0
    plan[auftrag] = {"termin": termin.isoformat(), "versuche": versuche + 1, "letzter": jetzt.isoformat()}
    L.speichern(ordner / E.ZEITPLAN, plan)
    env = {**os.environ, "SI_IMPORT_DIR": str(base)}
    _PROZESSE[auftrag] = (popen or subprocess.Popen)(
        [sys.executable, "-m", "seo_agent.lauf", auftrag, "--geplant"], cwd=str(APP_DIR), env=env)
    print(f"{jetzt.isoformat(timespec='seconds')} SEO-Agent: {E.NAMEN[auftrag]} gestartet (Termin "
          f"{termin:%d.%m. %H:%M}, Versuch {versuche + 1})", flush=True)
    return auftrag
