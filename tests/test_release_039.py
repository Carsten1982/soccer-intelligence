"""Version 0.39: Glossar je Themenbereich alphabetisch (Auftrag Carsten 13.12.2026).

G1 In jedem der vier Bereiche (Grundbegriffe, Kennzahlen, Spielstatus, Datenstand und Zeiten) stehen die Begriffe
   alphabetisch, je Sprache nach dem angezeigten Namen. Umlaute wie der Grundbuchstabe (Ä = A, Ü = U, ß = ss),
   Gross-/Kleinschreibung und Satzzeichen zählen nicht (DIN 5007-1).
G2 Keine Begriffe verloren: weiterhin 14 / 8 / 11 / 4 je Bereich.
"""

from __future__ import annotations

import re
from html import unescape

import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture

from website import vorschau

BEREICHE = ("grundbegriffe", "kennzahlen", "spielstatus", "datenstand")


def schluessel(name: str) -> str:
    s = name.casefold()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss"), ("é", "e")):
        s = s.replace(a, b)
    return re.sub(r"[^0-9a-z ]", "", s).strip()


@pytest.mark.parametrize("pfad", ["/vorschau/de/glossar/", "/vorschau/en/glossary/"])
def test_g1_g2_alphabetisch_je_bereich(dienst, pfad):
    vorschau.SEITEN.leeren()
    html = vorschau.beantworten(pfad, "", dienst).inhalt.decode()
    anzahl = []
    for bereich in BEREICHE:
        teil = html[html.index(f'<section class="ebene" id="{bereich}"'):]
        teil = teil[:teil.index("</section>")]
        namen = [unescape(n) for n in re.findall(r"<dt>(.*?)</dt>", teil)]
        assert namen == sorted(namen, key=schluessel), (bereich, namen)
        anzahl.append(len(namen))
    assert anzahl == [14, 8, 11, 4]
