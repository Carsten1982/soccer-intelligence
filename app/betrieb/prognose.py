"""Prognose-Controlling: Berechnung für den Showcase (seit 0.46; KPI-Regelwerk 11.6, docs/09_Betrieb_EMail.md, Abschnitt 4.2).

Der Import-Dienst prüft jede Minute (betrieb_pruefen), ob neu zu rechnen ist: wenn sich Datenbank, Schwellen oder
Ligen geändert haben oder der Aufbau der Datei (core/prognose.FASSUNG) neu ist. Dann startet er einen eigenen Prozess
(python -m betrieb.prognose), damit der Dienst nicht wartet und die Spiele nicht dauerhaft im Speicher hält. Ergebnis:
/import/prognose.json (nur Zahlen, keine Texte); die Website liest nur diese Datei. Scheitert die Rechnung, bleibt der
letzte Stand stehen (mit Fehler und Zeit des Versuchs); neuer Versuch frühestens nach einer Stunde. Seit 0.47 gilt das
auch, wenn der Prozess hart beendet wird (z. B. Speicher voll): Dann schreibt starten() den Fehler selbst.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import traceback
from datetime import datetime, timedelta
from pathlib import Path

from core import settings
from core.files import file_key

from . import alarme

DATEI = "prognose.json"
NEUER_VERSUCH = timedelta(hours=1)
_PROZESS: dict = {"p": None, "start": None}      # laufender Prozess; Schlüssel und Zeit seines Starts


def schluessel() -> list:
    """Dateistand, von dem das Ergebnis abhängt (Datenbank, Schwellen, Ligen) und Fassung der Berechnung."""
    from core.prognose import FASSUNG
    return [FASSUNG] + [list(file_key(Path(f))) for f in (settings.DATABASE_FILE, settings.THRESHOLDS_FILE,
                                                          settings.LEAGUES_FILE)]


def laden(base: Path) -> dict:
    try:
        return json.loads((Path(base) / DATEI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def faellig(base: Path, jetzt: datetime) -> bool:
    alt = laden(base)
    s = schluessel()
    if alt.get("schluessel") == s:
        return False
    fehler = alt.get("fehler") or {}
    if fehler.get("schluessel") == s:
        try:
            return jetzt - datetime.fromisoformat(fehler["zeit"]) >= NEUER_VERSUCH
        except (KeyError, ValueError):
            return True
    return True


def rechnen(base: Path, jetzt: datetime) -> bool:
    """Neu rechnen und schreiben. Gibt zurück, ob es gelungen ist."""
    from core.config import load_leagues
    from core.loader import load_database
    from core.prognose import aus_datenbank
    from core.thresholds import load_thresholds
    s = schluessel()                                  # vor dem Lesen: Ändert sich die Datei währenddessen, rechnet
    try:                                              # der nächste Aufruf noch einmal
        ligen = [lg for lg in load_leagues(settings.LEAGUES_FILE) if lg.aktiv]
        db = load_database(settings.DATABASE_FILE)
        if db.has_errors:
            raise RuntimeError("Datenbank mit Fehlern (Datenprüfung)")
        cfg = load_thresholds(settings.THRESHOLDS_FILE, [lg.name for lg in ligen])
        ergebnis = aus_datenbank(db, ligen, cfg)
    except Exception as exc:  # noqa: BLE001 - der letzte Stand bleibt stehen
        traceback.print_exc()
        alt = laden(base)
        alt["fehler"] = {"zeit": jetzt.replace(microsecond=0).isoformat(), "schluessel": s,
                         "meldung": type(exc).__name__}
        alarme.speichern(Path(base) / DATEI, alt)
        return False
    alarme.speichern(Path(base) / DATEI, {"zeit": jetzt.replace(microsecond=0).isoformat(), "schluessel": s,
                                          **ergebnis})
    return True


def starten(base: Path, jetzt: datetime, popen=None, env=None) -> bool:
    """Vom Import-Dienst jede Minute aufgerufen: bei Bedarf die Rechnung als eigenen Prozess starten (nie doppelt).
    SI_PROGNOSE=0 schaltet das ab (Tests, wie SI_SEO_AGENT)."""
    env = os.environ if env is None else env
    if (env.get("SI_PROGNOSE") or "1").strip() == "0":
        return False
    p = _PROZESS["p"]
    if p is not None:
        code = p.poll()                               # poll() holt einen beendeten Prozess ab
        if code is None:                              # läuft noch
            return False
        if code != 0:
            abbruch_merken(base, _PROZESS.get("start"), code)
    _PROZESS["p"] = None
    if not faellig(base, jetzt):
        return False
    _PROZESS["start"] = (schluessel(), jetzt.replace(microsecond=0).isoformat())
    _PROZESS["p"] = (popen or subprocess.Popen)(
        [sys.executable, "-m", "betrieb.prognose"], cwd=str(Path(__file__).resolve().parents[1]),
        env={**os.environ, "SI_IMPORT_DIR": str(base)})
    return True


def abbruch_merken(base: Path, start: tuple | None, code: int) -> None:
    """Seit 0.47 (Code-Prüfung Paket 2, Befund 7): Endete die Rechnung ohne Erfolg und ohne eigenen Fehlereintrag
    (hart beendet, z. B. vom Kernel bei vollem Speicher), den Fehler hier festhalten – mit der Startzeit. Sonst wäre
    die Rechnung weiter fällig und startete jede Minute neu."""
    if not start:
        return
    s, zeit = start
    alt = laden(base)
    f = alt.get("fehler") or {}
    if f.get("schluessel") == s and str(f.get("zeit") or "") >= zeit:     # rechnen() hat den Fehler schon geschrieben
        return
    alt["fehler"] = {"zeit": zeit, "schluessel": s, "meldung": f"Prozess beendet (Code {code})"}
    alarme.speichern(Path(base) / DATEI, alt)


def main() -> int:
    from zoneinfo import ZoneInfo

    from importer.einstellungen import IMPORT_DIR
    jetzt = datetime.now(ZoneInfo(settings.TIMEZONE)).replace(tzinfo=None)      # Ortszeit wie die übrigen Dateien
    ok = rechnen(Path(os.environ.get("SI_IMPORT_DIR") or IMPORT_DIR), jetzt)
    print("Prognose-Controlling:", "berechnet" if ok else "fehlgeschlagen", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
