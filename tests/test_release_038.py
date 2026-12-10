"""Version 0.38: Befunde aus dem Betrieb (Entscheide Carsten 10.12.2026).

S1 Server-Überwachung in Schweizer Zeit (der Server läuft in UTC; bis 0.37 galt die Messung im Dashboard als „älter als
   5 Minuten“). Beim Wechsel beginnen laufende Dauern neu.
S2 Kontaktformular: vom Mailserver als Spam abgelehnte Nachrichten (554 5.7.1 Spam …) sind nur ein Hinweis, kein Alarm.
   Andere Fehler (auch 5.7.1 ohne „Spam“) bleiben eine Warnung.
S3 Server-Updates sichtbar: bereit / Sicherheit (apt-check), Livepatch (pro status), „Neustart nötig“ seit; Warnung erst,
   wenn ein Neustart länger als 14 Tage aussteht. Zeilen im Dashboard und in der Statusmail.
S4 Bedingter Neustart (Dienstag früh): nur wenn nötig und kein Einspielen läuft oder offen ist; Eintrag in neustart.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from betrieb import pruefungen, status

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ueberwachen as U  # noqa: E402

T0 = datetime(2026, 12, 10, 14, 0)


def _lauf(stdout="", stderr="", rc=0):
    return subprocess.CompletedProcess([], rc, stdout, stderr)


# --- S1 Schweizer Zeit -------------------------------------------------------------------------------------------

def test_s1_schweizer_zeit():
    jetzt = datetime.now(ZoneInfo("Europe/Zurich")).replace(tzinfo=None)
    assert abs((U.schweizer_zeit() - jetzt).total_seconds()) < 5
    ts = datetime(2026, 12, 10, 12, 0, tzinfo=ZoneInfo("UTC")).timestamp()
    assert U.ortszeit(ts) == datetime(2026, 12, 10, 13, 0)           # Winter: UTC+1
    ts = datetime(2026, 7, 1, 12, 0, tzinfo=ZoneInfo("UTC")).timestamp()
    assert U.ortszeit(ts) == datetime(2026, 7, 1, 14, 0)             # Sommer: UTC+2


def test_s1_wechsel_setzt_dauern_zurueck(tmp_path, monkeypatch):
    (tmp_path / "import").mkdir()
    zust = tmp_path / "import" / "ueberwachung_messung.json"
    zust.write_text(json.dumps({"seit": {"speicher": "2026-12-10T12:00:00"}}))
    monkeypatch.setattr(U, "messen", lambda projekt, z, now: {"zeit": now.isoformat()})
    monkeypatch.setattr(U, "server_json", lambda *a: None)
    monkeypatch.setattr(U, "auswerten", lambda m, z, now: [])
    monkeypatch.setattr(U.alarme, "verarbeiten", lambda *a, **k: [])
    U.pruefen(tmp_path, T0, senden=lambda *a: None)
    gespeichert = json.loads(zust.read_text())
    assert gespeichert.get("zone") == "Europe/Zurich" and "speicher" not in (gespeichert.get("seit") or {})


# --- S2 Spam ------------------------------------------------------------------------------------------------------

def _meldung(base, zeit, text):
    (base / "meldungen").mkdir(exist_ok=True)
    (base / "meldungen" / f"kontakt_{zeit:%Y%m%d_%H%M%S}.json").write_text(
        json.dumps({"zeit": zeit.isoformat(), "meldung": text}))


def _kontakt(base, now):
    return [b for b in pruefungen.befunde(base, base / "fehlt", now) if b.schluessel == "kontakt"]


def test_s2_spam_nur_hinweis(tmp_path):
    _meldung(tmp_path, T0 - timedelta(hours=1), "SMTPDataError: (554, b'5.7.1 Spam message rejected')")
    assert pruefungen.ist_spam("SMTPDataError: (554, b'5.7.1 Spam message rejected')")
    assert _kontakt(tmp_path, T0) == []
    hinweis = pruefungen.spam_hinweis(tmp_path, T0)
    assert hinweis and "1 Nachricht " in hinweis and "10.12.2026 13:00" in hinweis
    assert pruefungen.spam_hinweis(tmp_path, T0 + timedelta(days=8)) is None


def test_s2_andere_fehler_bleiben_warnung(tmp_path):
    _meldung(tmp_path, T0 - timedelta(hours=2), "SMTPDataError: (554, b'5.7.1 Spam message rejected')")
    _meldung(tmp_path, T0 - timedelta(hours=3), "SMTPRecipientsRefused: 5.7.1 Relaying denied")
    assert not pruefungen.ist_spam("5.7.1 Relaying denied")
    k = _kontakt(tmp_path, T0)
    assert len(k) == 1 and k[0].stufe == "warnung" and "Relaying denied" in k[0].text
    assert pruefungen.spam_hinweis(tmp_path, T0) is not None


# --- S3 Updates -----------------------------------------------------------------------------------------------------

def test_s3_updates_abfragen(monkeypatch, tmp_path):
    check = tmp_path / "apt-check"
    check.write_text("")
    monkeypatch.setattr(U, "APT_CHECK", check)
    pro = json.dumps({"services": [{"name": "esm-infra", "status": "enabled"},
                                   {"name": "livepatch", "status": "enabled"}]})

    def lauf(befehl, timeout=60):
        return _lauf(stderr="12;5") if befehl[0] == str(check) else _lauf(stdout=pro)
    assert U.updates_abfragen(lauf) == {"bereit": 12, "sicherheit": 5, "livepatch": True}
    # Ubuntu Pro nicht eingerichtet (pro meldet Fehler), apt-check fehlt
    monkeypatch.setattr(U, "APT_CHECK", tmp_path / "fehlt")
    assert U.updates_abfragen(lambda b, timeout=60: _lauf(rc=1)) == {"bereit": None, "sicherheit": None, "livepatch": False}
    # pro gibt es gar nicht
    assert U.updates_abfragen(lambda b, timeout=60: None)["livepatch"] is None


def test_s3_updates_einmal_pro_stunde(monkeypatch):
    aufrufe = []
    monkeypatch.setattr(U, "APT_CHECK", Path("/fehlt"))
    lauf = lambda b, timeout=60: aufrufe.append(b) or None  # noqa: E731
    z = {}
    U.updates(z, T0, lauf)
    U.updates(z, T0 + timedelta(minutes=30), lauf)
    assert len(aufrufe) == 1
    U.updates(z, T0 + timedelta(minutes=60), lauf)
    assert len(aufrufe) == 2


def test_s3_neustart_noetig(tmp_path):
    datei = tmp_path / "reboot-required"
    assert U.neustart_noetig(datei) is None
    datei.write_text("*** System restart required ***\n")
    (tmp_path / "reboot-required.pkgs").write_text("linux-base\nlibc6\nlinux-base\n")
    n = U.neustart_noetig(datei)
    assert n["pakete"] == ["libc6", "linux-base"] and datetime.fromisoformat(n["seit"])


def test_s3_warnung_nach_14_tagen():
    m = {"updates": {"neustart": {"seit": (T0 - timedelta(days=13)).isoformat(), "pakete": []}}}
    assert "neustart" not in {b.schluessel for b in U.auswerten({**_basis(), **m}, {}, T0)}
    m["updates"]["neustart"]["seit"] = (T0 - timedelta(days=14)).isoformat()
    b = [b for b in U.auswerten({**_basis(), **m}, {}, T0) if b.schluessel == "neustart"]
    assert len(b) == 1 and b[0].stufe == "warnung" and "14 Tagen" in b[0].titel and "6.9" in b[0].text


def _basis():
    return {"zeit": T0.isoformat(), "festplatte": 30.0, "speicher": 40.0, "cpu": 5.0,
            "container": {n: {"status": "running", "neustarts": 0, "health": ""} for n in U.CONTAINER},
            "website": {}}


def test_s3_zeilen_statusmail():
    u = {"bereit": 7, "sicherheit": 3, "livepatch": False, "neustart": {"seit": "2026-12-08T06:12:00"}}
    z = status.update_zeilen(u, {"zeit": "2026-12-08T02:30:00", "grund": "verschoben: Einspielen offen"})
    assert z[0].startswith("- Updates: 7 bereit (davon 3 Sicherheit)")
    assert z[1] == "- Neustart nötig seit 08.12. 06:12" and z[2].startswith("- Livepatch aus")
    assert z[3] == "- Bedingter Neustart: zuletzt 08.12. 02:30 – verschoben: Einspielen offen"
    assert status.update_zeilen(None, None) == []
    assert status.update_zeilen({"bereit": 0, "livepatch": True}, None) == [
        "- Updates: keine bereit", "- Kein Neustart nötig", "- Livepatch aktiv"]


def test_s3_zeilen_dashboard():
    from views import datenimport as D
    html = D.server_updates({"updates": {"bereit": 2, "sicherheit": 1, "livepatch": True,
                                         "neustart": {"seit": "2026-12-08T06:12:00"},
                                         "gestartet": "2026-12-01T03:00:00"}},
                            {"zeit": "2026-12-08T02:30:00", "grund": "ausgeführt"})
    assert "Updates: 2 bereit (davon 1 Sicherheit)" in html and "Neustart nötig seit Di 08.12.2026, 06:12" in html
    assert "Livepatch aktiv" in html and "Server gestartet Di 01.12.2026, 03:00" in html and "ausgeführt" in html
    assert D.server_updates({}, None) == ""


# --- S4 Bedingter Neustart ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("noetig, offen, laeuft, grund", [
    (False, False, False, "nicht nötig"),
    (True, True, False, "verschoben: Einspielen offen"),
    (True, False, True, "verschoben: Einspielen läuft"),
    (True, False, False, "ausgeführt")])
def test_s4_bedingter_neustart(tmp_path, monkeypatch, noetig, offen, laeuft, grund):
    (tmp_path / "import").mkdir()
    (tmp_path / "backup").mkdir()
    if offen:
        (tmp_path / "backup" / "EINSPIELEN_OFFEN").write_text("x")
    datei = tmp_path / "reboot-required"
    if noetig:
        datei.write_text("x")
    monkeypatch.setattr(U, "NEUSTART_DATEI", datei)
    gestartet = []
    assert U.neustart_wenn_noetig(tmp_path, T0, neustarten=lambda: gestartet.append(1),
                                  laeuft=lambda: laeuft) == grund
    assert gestartet == ([1] if grund == "ausgeführt" else [])
    eintrag = json.loads((tmp_path / "import" / "neustart.json").read_text())
    assert eintrag["grund"] == grund and eintrag["zeit"] == T0.isoformat()
    ev = [json.loads(z) for z in (tmp_path / "import" / "ereignisse.jsonl").read_text().splitlines()]
    assert ev[-1]["art"] == "neustart" and ev[-1]["quelle"] == "server"


def test_s4_main_kennt_aufruf(monkeypatch):
    monkeypatch.setattr(U, "neustart_wenn_noetig", lambda: "nicht nötig")
    assert U.main(["--neustart-wenn-noetig"]) == 0


# --- 0.38.1 Lebenszeichen ----------------------------------------------------------------------------------------

def test_s5_lebenszeichen_in_schweizer_zeit(tmp_path, monkeypatch):
    """Fehlalarm 10.12.2026: Schweizer Zeit gegen die Server-Uhr (UTC) verglichen → Lebenszeichen 60 Minuten zu alt."""
    datei = tmp_path / "lebenszeichen"
    datei.write_text("")
    assert abs(U.lebenszeichen_min(datei, U.schweizer_zeit())) < 1
    import os
    vor = datetime(2026, 7, 1, 10, 0, tzinfo=ZoneInfo("Europe/Zurich")).timestamp()
    os.utime(datei, (vor, vor))
    assert U.lebenszeichen_min(datei, datetime(2026, 7, 1, 10, 20)) == 20.0          # Sommerzeit
    vor = datetime(2026, 12, 10, 8, 50, tzinfo=ZoneInfo("Europe/Zurich")).timestamp()
    os.utime(datei, (vor, vor))
    assert U.lebenszeichen_min(datei, datetime(2026, 12, 10, 9, 0)) == 10.0          # Winterzeit
    assert U.lebenszeichen_min(tmp_path / "fehlt", T0) is None
    # Unabhängig von der Zeitzone des Rechners (Server läuft in UTC)
    import time
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    try:
        datei.touch()
        assert abs(U.lebenszeichen_min(datei, U.schweizer_zeit())) < 1
    finally:
        monkeypatch.undo()
        time.tzset()
