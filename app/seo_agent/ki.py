"""Formulierung der Empfehlungen mit OpenAI (seit 0.41; docs/10_SEO_Agent.md, Abschnitt 2.2 und 9).

Regeln (Entscheid Carsten 15.12.2026):
- Die KI **formuliert nur** Befund und Massnahme neu (Deutsch und Englisch). Status, Dringlichkeit, Anzahl und
  Beispiele kommen immer aus den Regeln (empfehlungen.py) und werden nie von der KI übernommen.
- Fällt die KI aus (kein Schlüssel, Fehler, unbrauchbare Antwort), gelten die Regeltexte.
- Neu formuliert wird nur, wenn sich die Fakten einer Empfehlung ändern (Kennung `hash`), höchstens
  `[ki] hoechstens_je_lauf` Anfragen je Lauf.
- Schlüssel nur in `.env` (`SI_OPENAI_KEY`), Modell aus seo.toml (`[ki] modell`), überschreibbar mit `SI_OPENAI_MODELL`.
  Der Schlüssel geht nur im Kopf der Anfrage mit und erscheint in keiner Meldung.
- An OpenAI gehen nur die Regel, der Seitentyp, öffentliche Adressen der Website und die Regeltexte – keine
  Personendaten, keine Server-Einzelheiten.

Schnittstelle: Chat Completions (`POST /v1/chat/completions`) mit JSON-Antwort, ohne `temperature` (die neueren
Modelle lassen nur den Standardwert zu). Die Zugangsprüfung beim Einspielen fragt nur das Modell ab
(`GET /v1/models/{modell}`) und kostet nichts.
"""

from __future__ import annotations

import json
import os
from datetime import datetime

from . import speicher as S

VAR = "SI_OPENAI_KEY"
VAR_MODELL = "SI_OPENAI_MODELL"
URL = "https://api.openai.com/v1/chat/completions"
URL_MODELL = "https://api.openai.com/v1/models/{modell}"
ANLEITUNG = "01, Abschnitt 6.10"
LAENGE_HOECHSTENS = 700                    # Zeichen je Text; längere Antworten gelten als unbrauchbar

SYSTEM = (
    "Du formulierst Empfehlungen eines SEO-Prüfwerkzeugs für den Betreiber einer Website mit Fußball-Statistiken "
    "(soccer-intelligence.com, Deutsch und Englisch). Du erhältst einen Befund mit festen Fakten und einem Regeltext. "
    "Formuliere den Befund in einem Satz und die Maßnahme in ein bis drei Sätzen: sachlich, konkret, ohne Übertreibung, "
    "auf den Seitentyp bezogen. Deutsch in Standardschreibweise (mit ß), Englisch in britischer Schreibweise. "
    "Ändere nie Dringlichkeit oder Fakten, erfinde nichts, nenne keine Anzahl betroffener Seiten (sie steht daneben) "
    "und keine Adressen. Antworte nur mit JSON: "
    '{"de": {"befund": "...", "massnahme": "..."}, "en": {"befund": "...", "massnahme": "..."}}')


class Fehler(Exception):
    """Verständliche Meldung (ohne Schlüssel)."""


class Abbruch(Fehler):
    """Weitere Anfragen in diesem Lauf sinnlos (Schlüssel, Modell, Guthaben, Limit)."""


def schluessel(env=None) -> str:
    env = os.environ if env is None else env
    return (env.get(VAR) or "").strip()


def modell(konfig: dict, env=None) -> str:
    env = os.environ if env is None else env
    return (env.get(VAR_MODELL) or "").strip() or konfig["ki"]["modell"]


def _meldung(status: int, text: str, name: str) -> Fehler:
    t = text.lower()
    if status == 401:
        return Abbruch(f"OpenAI: Der Schlüssel ist ungültig oder gelöscht. Neuen Projektschlüssel als {VAR} in .env "
                       f"eintragen ({ANLEITUNG}).")
    if status == 404 or "model_not_found" in t or "does not exist" in t:
        return Abbruch(f"OpenAI: Das Modell „{name}“ ist unbekannt oder für das Projekt nicht freigegeben "
                       f"([ki] modell in seo.toml oder {VAR_MODELL} in .env, {ANLEITUNG}).")
    if status == 403:
        return Abbruch(f"OpenAI: Kein Zugriff (Projekt oder Modell gesperrt, {ANLEITUNG}).")
    if status == 429 and ("insufficient_quota" in t or "billing" in t or "quota" in t):
        return Abbruch("OpenAI: Guthaben oder Monatslimit des Projekts erschöpft – es gelten die Regeltexte.")
    if status == 429:
        return Abbruch("OpenAI: Anfragelimit erreicht – der Rest folgt beim nächsten Lauf.")
    return Fehler(f"OpenAI: Unerwartete Antwort (HTTP {status}).")


def _senden_standard(url: str, kopf: dict, daten: dict | None, zeitlimit: float):
    import requests
    if daten is None:
        return requests.get(url, headers=kopf, timeout=zeitlimit)
    return requests.post(url, headers=kopf, json=daten, timeout=zeitlimit)


def _anfrage(senden, url: str, schl: str, daten: dict | None, zeitlimit: float, name: str) -> dict:
    import requests
    kopf = {"Authorization": f"Bearer {schl}", "Content-Type": "application/json"}
    try:
        r = (senden or _senden_standard)(url, kopf, daten, zeitlimit)
    except requests.Timeout:
        raise Fehler("OpenAI: Zeitüberschreitung.") from None
    except requests.RequestException as e:
        raise Fehler(f"OpenAI: nicht erreichbar ({type(e).__name__}).") from None
    if r.status_code != 200:
        raise _meldung(r.status_code, (r.text or "")[:2000], name)
    try:
        return r.json()
    except ValueError:
        raise Fehler("OpenAI: Antwort ist kein JSON.") from None


def modell_pruefen(name: str, schl: str, senden=None, zeitlimit: float = 30) -> None:
    """Zugangsprüfung: gibt es das Modell für diesen Schlüssel? Wirft Fehler mit Handlungsanweisung."""
    if not schl:
        raise Fehler(f"OpenAI: Schlüssel fehlt – {VAR} in .env eintragen ({ANLEITUNG}).")
    _anfrage(senden, URL_MODELL.format(modell=name), schl, None, zeitlimit, name)


def pruefen_antwort(daten) -> dict | None:
    """Die Antwort der KI nur übernehmen, wenn sie vollständig und kurz genug ist."""
    if not isinstance(daten, dict):
        return None
    out = {}
    for lang in ("de", "en"):
        teil = daten.get(lang)
        if not isinstance(teil, dict):
            return None
        out[lang] = {}
        for feld in ("befund", "massnahme"):
            text = teil.get(feld)
            if not isinstance(text, str) or not 10 <= len(text.strip()) <= LAENGE_HOECHSTENS:
                return None
            out[lang][feld] = " ".join(text.split())
    return out


def formulieren(e: dict, regeltexte: dict, name: str, schl: str, konfig: dict, senden=None) -> dict | None:
    """Eine Empfehlung formulieren lassen. → Texte oder None (unbrauchbare Antwort). Wirft Fehler/Abbruch."""
    from .empfehlungen import ART
    from .pruefungen import BEREICHE
    k = konfig["ki"]
    fakten = {"bereich": BEREICHE.get(e["bereich"]), "seitentyp": ART.get(e["art"], (e["art"],))[0],
              "dringlichkeit": e["dringlichkeit"], "einzelheiten": e.get("detail") or {},
              "beispiele": (e.get("beispiele") or [])[:3], "regeltext": regeltexte}
    daten = {"model": name, "response_format": {"type": "json_object"},
             "max_completion_tokens": int(k["max_tokens"]),
             "messages": [{"role": "system", "content": SYSTEM},
                          {"role": "user", "content": json.dumps(fakten, ensure_ascii=False)}]}
    j = _anfrage(senden, URL, schl, daten, float(k["zeitlimit_s"]), name)
    try:
        inhalt = j["choices"][0]["message"]["content"]
        return pruefen_antwort(json.loads(inhalt))
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def formulieren_offene(db, konfig: dict, jetzt: datetime, env=None, senden=None) -> dict:
    """Alle nicht erledigten Empfehlungen ohne Formulierung zu ihren aktuellen Fakten formulieren lassen (höchstens
    `hoechstens_je_lauf`). Hält den Stand in der Datenbank fest (Anzeige „Formuliert mit OpenAI“)."""
    from .empfehlungen import regeltexte
    schl = schluessel(env)
    name = modell(konfig, env)
    z = jetzt.replace(tzinfo=None).isoformat(timespec="seconds")
    if not schl:
        stand = {"eingerichtet": False, "modell": None, "zeit": z, "ok": None, "formuliert": 0,
                 "meldung": f"OpenAI nicht eingerichtet ({VAR} fehlt) – Regeltexte"}
        S.wert_speichern(db, "ki", stand)
        return stand
    offen = [e for e in S.empfehlungen_alle(db).values()
             if e["status"] != "erledigt" and e.get("hash") and S.ki_text(db, e["hash"]) is None]
    hoechstens = int(konfig["ki"]["hoechstens_je_lauf"])
    n = unbrauchbar = 0
    meldung, ok = "", True
    for e in offen[:hoechstens]:
        try:
            texte = formulieren(e, regeltexte(e), name, schl, konfig, senden)
        except Abbruch as f:
            meldung, ok = str(f), False
            break
        except Fehler as f:
            meldung, ok = str(f), False
            if n == 0:                                    # gleich die erste Anfrage gescheitert: nicht weiter versuchen
                break
            continue
        if texte is None:
            unbrauchbar += 1
            continue
        S.ki_text_speichern(db, e["hash"], jetzt, name, texte)
        n += 1
    rest = max(0, len(offen) - hoechstens)
    alt = S.wert(db, "ki")
    if not offen and alt.get("eingerichtet") and alt.get("modell") == name:
        return alt                                       # nichts zu tun: letzten Stand behalten
    teile = [f"{n} neu formuliert"] if offen else ["alle Texte aktuell"]
    if unbrauchbar:
        teile.append(f"{unbrauchbar} Antwort(en) unbrauchbar (Regeltext)")
    if rest:
        teile.append(f"{rest} folgen beim nächsten Lauf")
    stand = {"eingerichtet": True, "modell": name, "zeit": z, "ok": ok, "formuliert": n,
             "meldung": meldung or ", ".join(teile)}
    S.wert_speichern(db, "ki", stand)
    return stand
