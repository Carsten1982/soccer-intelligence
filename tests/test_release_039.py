"""Version 0.39: Glossar je Themenbereich alphabetisch (Auftrag Carsten 13.12.2026).

G1 In jedem der vier Bereiche (Grundbegriffe, Kennzahlen, Spielstatus, Datenstand und Zeiten) stehen die Begriffe
   alphabetisch, je Sprache nach dem angezeigten Namen. Umlaute wie der Grundbuchstabe (Ä = A, Ü = U, ß = ss),
   Gross-/Kleinschreibung und Satzzeichen zählen nicht (DIN 5007-1).
G2 Keine Begriffe verloren: weiterhin 14 / 8 / 11 / 4 je Bereich.

Release_24 des Design-Chats (Version 613, 13.12.2026; Entscheide Carsten 13.12.2026):
R1 Startseite „Wir markieren“ / „We flag“: neuer Text, Link am Ende, Punkt ausserhalb des Links.
R2 Englisch „flag“ statt „highlight“ (Startseite, Spieltag, Methodik); „Highlighted tiles“ und die markierten
   Formularfelder bleiben (optische Hervorhebung).
R3 Methodik Ebene 1: neuer Abschnitt „Wann gilt ein Wert als auffällig?“ mit drei Absätzen (Liga genannt, „mehr als
   15 %“ bzw. „mehr als 10 %“ passend zur Schwellendatei), neue drei Schritte, „Abweichungen“ statt „Kombinationen“
   (auch im Absatz „Nicht eingestuft“), kein „prognostiziert“.
R4 Rechenbeispiel: Abweichung +23,27 % = 11,55 : 9,37 − 1.
"""

from __future__ import annotations

import re
from html import unescape

import pytest
from test_website_021 import dienst  # noqa: F401 - Fixture

from website import vorschau

ROOT = __import__('pathlib').Path(__file__).resolve().parents[1]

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


def _seite(dienst, pfad):
    vorschau.SEITEN.leeren()
    return unescape(re.sub(r"\s+", " ", vorschau.beantworten(pfad, "", dienst).inhalt.decode()))


@pytest.mark.parametrize("pfad, titel, text, link", [
    ("/vorschau/de/", "Wir markieren", "Wir markieren deutliche Abweichungen nur dann, wenn vergleichbare Auffälligkeiten "
     "durch historische Spieldaten bestätigt werden.", "Unsere Methodik im Detail"),
    ("/vorschau/en/", "We flag", "We only flag unusual match patterns when historical data confirms similar trends.",
     "Learn more about our methodology")])
def test_r1_karte_wir_markieren(dienst, pfad, titel, text, link):
    html = _seite(dienst, pfad)
    assert f"<h3>{titel}</h3><p>{text} <a href=" in html
    assert re.search(r'<a href="[^"]*/(methodik|methodology)/">' + re.escape(link) + r"</a>\.</p>", html)


def test_r2_englisch_flag_statt_highlight():
    import json
    def strings(x):
        if isinstance(x, dict):
            for v in x.values():
                yield from strings(v)
        elif isinstance(x, str):
            yield x
    treffer = [t for t in strings(json.load(open(ROOT / "app/website/texte/en.json", encoding="utf-8")))
               if "highlight" in t.lower()]
    erlaubt = ("Highlighted tiles:", "Please check the highlighted fields.")
    assert [t for t in treffer if t not in erlaubt and "Soccer Intelligence analyses matches from four" not in t] == []
    assert "highlight" not in (ROOT / "app/website/vorlagen/inhalt/methodik.en.html").read_text(encoding="utf-8").lower()


@pytest.mark.parametrize("pfad, titel, absaetze, beispiel", [
    ("/vorschau/de/methodik/", "Wann gilt ein Wert als auffällig?",
     ["Nicht jede Abweichung ist automatisch auffällig.", "eigene Schwellen festgelegt.</p>",  # seit 0.42 (Release_26)
      "Daraus ergibt sich die <b>Signalqualität</b>: stark, mittel oder gering."],
     "mehr als 15 % über oder mehr als 10 % unter dem Ligadurchschnitt"),
    ("/vorschau/en/methodology/", "When is a value considered a standout?",
     ["Not every deviation is automatically a standout.", "separate thresholds for each statistic.</p>",  # seit 0.42
      "This gives us the <b>signal quality</b>: high, medium or low."],
     "more than 15% above or more than 10% below the league average")])
def test_r3_methodik_ebene1(dienst, pfad, titel, absaetze, beispiel):
    html = _seite(dienst, pfad)
    ebene1 = html[html.index('id="ebene1"'):html.index('id="ebene2"')]
    assert f"<h3>{titel}</h3>" in ebene1 and beispiel in ebene1
    assert all(a in ebene1 for a in absaetze)
    assert ebene1.index(titel) < ebene1.index("Abweichung finden" if "/de/" in pfad else "Find the deviation")
    for alt in ("ombination", "prognostiz", "forecast", "Weicht ein Wert deutlich ab"):
        assert alt not in html, alt
    # Das Beispiel passt zur Schwellendatei (Bundesliga, Schüsse aufs Tor)
    import tomllib
    s = {(x["richtung"]): x["schwelle"] for x in tomllib.loads((ROOT / "app/config/schwellen.toml").read_text())["schwelle"]
         if x["liga"] == "Bundesliga" and x["kpi"] == "kpi09"}
    assert s == {"mehr": 15, "weniger": 10}


@pytest.mark.parametrize("pfad, wert", [("/vorschau/de/methodik/", "+23,27 %"), ("/vorschau/en/methodology/", "+23.27%")])
def test_r4_rechenbeispiel(dienst, pfad, wert):
    from decimal import ROUND_HALF_UP, Decimal
    assert (Decimal("11.55") / Decimal("9.37") * 100 - 100).quantize(Decimal("0.01"), ROUND_HALF_UP) == Decimal("23.27")
    html = _seite(dienst, pfad)
    assert wert in html and "23,31" not in html and "23.31" not in html
