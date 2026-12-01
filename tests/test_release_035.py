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
