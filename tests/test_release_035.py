"""Version 0.35: Spielseiten der ganzen Saison 2026/27 im Index (S1)."""

from __future__ import annotations


# --- 0.35 S: Spielseiten der ganzen Saison 2026/27 im Index (Entscheid Carsten 01.12.2026) ---------------------------

def test_s1_ganze_saison_indexierbar():
    from datetime import datetime
    from website import seo
    k = seo.Konfig(index_ab=datetime(2026, 11, 26), spiele_index_saison="2026/2027")
    def seite(**kw):
        s = {"saison": "2026/2027", "anstoss_zeit": "2026-11-22T15:30", "zustand": "gespielt", "im_fenster": False,
             "bewertung": "auffaellig", "anzahl_gewertet": 8}
        s.update(kw)
        return s
    assert seo.spiel_indexierbar(seite(), k)                                      # vor dem Livegang, laufende Saison
    assert seo.spiel_indexierbar(seite(anstoss_zeit="2026-08-15T15:30"), k)       # Saisonbeginn
    assert not seo.spiel_indexierbar(seite(saison="2025/2026", anstoss_zeit="2026-05-10T15:30"), k)   # Vorsaison
    assert not seo.spiel_indexierbar(seite(anzahl_gewertet=5), k)                 # übrige Bedingungen bleiben
    assert not seo.spiel_indexierbar(seite(bewertung="werte_ab"), k)
    assert not seo.spiel_indexierbar(seite(zustand="offen", im_fenster=False), k)
    ohne = seo.Konfig(index_ab=datetime(2026, 11, 26))
    assert not seo.spiel_indexierbar(seite(), ohne)                               # ohne Schlüssel wie bis 0.34
    assert seo.konfig().spiele_index_saison == "2026/2027"


# --- C Container ohne root, Platzhalterseite nur für den Rückweg (Backend-Review C, Entscheid Carsten 24.11.2026) ----

def test_c1_container_ohne_root():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    docker = (root / "Dockerfile").read_text(encoding="utf-8")
    assert "useradd --uid 10001" in docker and docker.rstrip().splitlines()[-1].startswith("CMD")
    assert "\nUSER 10001\n" in docker and docker.index("USER 10001") > docker.index("COPY app/")
    skript = (root / "tools" / "einspielen.sh").read_text(encoding="utf-8")
    zeile = skript.index('chown -R 10001:10001 "$ORDNER"')
    assert zeile < skript.index("docker compose up -d --build")                 # vor dem Neubau
    assert "for ORDNER in data import backup geheim" in skript and "chmod 700 geheim" in skript
    assert 'if [ "$(id -u)" = 0 ]; then' in skript                              # ohne root (GitHub) übersprungen
    assert "chmod -R a+rX website-bilder" in skript


def test_c2_platzhalter_nur_im_rueckweg():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    compose = (root / "docker-compose.yml").read_text(encoding="utf-8")
    block = compose.split("\n  soccer-placeholder:\n", 1)[1]
    assert 'profiles: ["rueckweg"]' in block
    assert "docker compose --profile rueckweg up -d soccer-placeholder" in (root / "tools" / "zurueck.sh").read_text(
        encoding="utf-8")
    assert "docker compose stop soccer-placeholder" in (root / "tools" / "einspielen.sh").read_text(encoding="utf-8")
