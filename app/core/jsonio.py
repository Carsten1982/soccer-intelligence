"""Gemeinsame Lesehilfe für JSON-Dateien (seit 0.48, Code-Review 02.01.2027, A1).

Vorher hatten vier Module je eine gleiche Funktion `_json`. Verhalten wie bisher: UTF-8 lesen, `json.loads`; fehlt
die Datei oder ist sie unlesbar (OSError, ValueError), kommt der Ersatzwert zurück. Gültige Werte wie `0`, `false`,
`null` oder `[]` werden unverändert zurückgegeben (nur ein Fehler führt zum Ersatzwert).
"""

from __future__ import annotations

import json
from pathlib import Path


def lesen(pfad, ersatz=None):
    """Inhalt der JSON-Datei; bei fehlender oder unlesbarer Datei der Ersatzwert (Standard None)."""
    try:
        return json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ersatz
