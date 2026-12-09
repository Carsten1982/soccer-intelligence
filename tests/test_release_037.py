"""Version 0.37: Zurück-Link „Zurück zur Übersichtsseite“ auf den Showcase-Seiten KI und Projekt (Release_23 des
Design-Chats, Entwurf 598, Auftrag Carsten 02.12.2026).

Z1 Link im Kopfbereich beider Seiten (DE und EN), über der kleinen Überschrift, Ziel Showcase-Startseite der Sprache.
Z2 Nicht auf der Showcase-Startseite und nicht auf den Dashboards (dort gibt es den Link zur KI-Seite).
Z3 Darstellung wie der Zurück-Link der Dashboards; Kopfbereich nicht höher (Link nutzt den oberen Innenabstand).
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture

from website import vorschau

CSS = Path(__file__).resolve().parents[1] / "app" / "website" / "statisch" / "showcase-entwurf.css"


@pytest.mark.parametrize("pfad, text, ziel, eyebrow", [
    ("/vorschau/showcase/ki-automation", "Zurück zur Übersichtsseite", "/vorschau/showcase", "Soccer Intelligence"),
    ("/vorschau/showcase/project", "Zurück zur Übersichtsseite", "/vorschau/showcase", "Digitales Projekt-Showcase"),
    ("/vorschau/en/showcase/ai-automation", "Back to overview page", "/vorschau/en/showcase", "Soccer Intelligence"),
    ("/vorschau/en/showcase/project", "Back to overview page", "/vorschau/en/showcase", None)])
def test_z1_link_auf_ki_und_projekt(dienst, pfad, text, ziel, eyebrow):
    vorschau.SEITEN.leeren()
    html = vorschau.beantworten(pfad, "", dienst).inhalt.decode()
    assert html.count('class="sx-ov"') == 1 and f'{text}</a>' in html
    a = html[html.index('class="sx-ov"'):]
    assert a.startswith(f'class="sx-ov" href="{ziel}"') and 'aria-hidden="true"' in a[:a.index("</a>")]
    rest = a[a.index("</a>"):]
    assert rest.index('class="sx-7"') < rest.index("<h1")                  # über der kleinen Überschrift
    if eyebrow:
        assert f'class="sx-7">{eyebrow}<' in rest


@pytest.mark.parametrize("pfad", ["/vorschau/showcase", "/vorschau/en/showcase", "/vorschau/showcase/ki-automation/data",
                                  "/vorschau/showcase/ki-automation/visitors"])
def test_z2_nicht_auf_start_und_dashboards(dienst, pfad):
    vorschau.SEITEN.leeren()
    resp = vorschau.beantworten(pfad, "datum=2026-12-01", dienst)
    html = resp.inhalt.decode()
    assert 'class="sx-ov"' not in html and "Zurück zur Übersichtsseite" not in html


def test_z3_darstellung_wie_dashboards():
    css = CSS.read_text(encoding="utf-8")
    ov = css[css.index(".sx-ov{"):].split("}")[0]
    for teil in ("font-size:17px", "font-weight:600", "color:#E3EEE6", "text-decoration:none", "min-height:36px",
                 "margin:-14px 0 10px"):
        assert teil in ov, teil
    assert ".sx-ov:focus-visible{" in css                                    # sichtbarer Fokus auf Dunkelgrün
