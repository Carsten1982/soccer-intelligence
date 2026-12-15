"""Bereich „SEO-Agent“ (intern, seit 0.40 „Messung“; docs/10_SEO_Agent.md, Abschnitt 8).

Zeigt den Bericht des SEO-Agenten aus /import/seo/bericht.json (nur lesend): Qualitätsscore mit Teilwerten,
Kennzahlen, die 20 Prüfungen, die Prüfläufe und die Einzelheiten je Bereich. Den Bericht schreibt der Container
soccer-import nach jedem Lauf; das Dashboard rechnet nichts selbst. Die Bearbeitung von Empfehlungen folgt mit 0.41,
die öffentliche Showcase-Seite mit 0.42.

Alle Teile sind reine HTML-Funktionen (Eingabe: der Bericht), damit sie ohne Streamlit getestet werden können.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from importer import einstellungen as IE
from seo_agent import stand
from seo_agent.pruefungen import BEREICHE, SCORE_BEREICHE, zahl
from views import components as ui
from views.datenimport import CSS, _table, _when

TAG = {"bestanden": "t-ok", "warnung": "t-w", "fehler": "t-r", "nicht_geprueft": "t-g", "info": "t-b"}
EINSTUFUNG_CSS = {"gut": "di-ok", "handlungsbedarf": "di-wn", "kritisch": "di-bad"}
INDEX_TEXT = {"indexiert": "Indexiert", "nicht_indexiert": "Nicht indexiert", "nicht_indexierbar": "Nicht indexierbar",
              "ungeprueft": "Noch nicht geprüft", "beabsichtigt": "Beabsichtigt ausgeschlossen"}
INDEX_TAG = {"indexiert": "t-ok", "nicht_indexiert": "t-r", "nicht_indexierbar": "t-w", "ungeprueft": "t-g",
             "beabsichtigt": "t-b"}
SCHWERE_TAG = {"hoch": "t-r", "mittel": "t-w", "niedrig": "t-g"}
AMPEL_TAG = {"gut": "t-ok", "mittel": "t-w", "schlecht": "t-r"}
LISTE_HOECHSTENS = 100                       # Zeilen je Liste im Reiter (die Zahlen darüber sind immer vollständig)


def _tag(text: str, css: str) -> str:
    return f'<span class="di-tag {css}">{escape(text)}</span>'


def _link(url: str) -> str:
    return f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(url)}</a>'


def stand_zeile(b: dict) -> str:
    teile = [f"Bericht vom {_when(b.get('zeit'))}", f"letzter Crawler-Lauf {_when(b.get('crawl_zeit'))}",
             f"Domain {escape(b.get('domain') or '–')}"]
    out = '<p class="di-note">' + " · ".join(teile) + "</p>"
    if b.get("crawl_abgebrochen"):
        out += (f'<p class="di-note"><b class="di-wn">Der letzte Crawler-Lauf wurde abgebrochen '
                f'({escape(str(b["crawl_abgebrochen"]))}); die Prüfungen beruhen auf den bis dahin gelesenen Seiten.</b></p>')
    return out


def score_box(b: dict) -> str:
    sc = b.get("score") or {}
    z = b.get("zusammenfassung") or {}
    g = sc.get("gesamt")
    css = EINSTUFUNG_CSS.get(sc.get("einstufung"), "")
    if g is None:
        haupt = "<b>–</b><small>noch keine bewertete Prüfung</small>"
    else:
        haupt = (f'<b class="{css}">{g} · {escape(sc.get("einstufung_text") or "")}</b>'
                 f'<small>Ziel {sc.get("ziel")} · {"erreicht" if not sc.get("bis_ziel") else "noch " + str(sc["bis_ziel"])}'
                 "</small>")
    v = sc.get("veraenderung")
    vor = ("<b>–</b><small>noch kein Wert der Vorwoche</small>" if v is None else
           f'<b class="{"di-ok" if v > 0 else "di-bad" if v < 0 else ""}">{f"{v:+d}".replace("-", "−")}</b>'
           f'<small>Vorwoche {sc.get("vorwoche")}</small>')
    teil = sc.get("teilwerte") or {}
    teile = " · ".join(f"{BEREICHE[k]} {'–' if teil.get(k) is None else teil[k]}" for k in SCORE_BEREICHE)
    return (f'<div class="di-st"><div><small>Qualitätsscore (0–100)</small>{haupt}</div>'
            f'<div><small>Veränderung zur Vorwoche</small>{vor}</div>'
            f'<div><small>Prüfungen im Score ({sc.get("bewertet", 0)} bewertet)</small><b>'
            f'<span class="di-bad">{z.get("fehler", 0)} Fehler</span> · <span class="di-wn">{z.get("warnung", 0)} '
            f'Warnungen</span></b><small>{z.get("bestanden", 0)} bestanden · {z.get("nicht_geprueft", 0)} nicht geprüft'
            f'</small></div>'
            f'<div><small>Teilwerte</small><b style="font-size:.85rem">{escape(teile)}</b>'
            f'<small>Bestanden 100 · Warnung 50 · Fehler 0</small></div></div>')


def kennzahlen_box(b: dict) -> str:
    k = b.get("kennzahlen") or {}
    werte = [("Geprüfte URLs", zahl(k.get("gepruefte_urls"))), ("Indexiert", zahl(k.get("indexiert"))),
             ("Nicht indexiert", zahl(k.get("nicht_indexiert"))), ("Technische Probleme", zahl(k.get("technische_fehler"))),
             ("Seiten mit Meta-Problemen", zahl(k.get("meta_probleme"))),
             ("PageSpeed mobil / Desktop", f'{zahl(k.get("pagespeed_mobil"))} / {zahl(k.get("pagespeed_desktop"))}'),
             ("Noch nicht auf Indexierung geprüft", zahl(k.get("noch_nicht_geprueft"))),
             ("Beabsichtigt ausgeschlossen", zahl(k.get("beabsichtigt")))]
    return ('<div class="di-kp" style="grid-template-columns:repeat(4,1fr)">'
            + "".join(f"<div><b>{escape(w)}</b><small>{escape(t)}</small></div>" for t, w in werte) + "</div>")


def pruefungen_tabelle(b: dict) -> str:
    zeilen = []
    for p in b.get("pruefungen") or []:
        bereich = BEREICHE.get(p["bereich"], p["bereich"])
        if p["bereich"] not in SCORE_BEREICHE:
            bereich += " (nicht im Score)"
        urls = ""
        if p.get("urls") and p["status"] in ("fehler", "warnung"):
            urls = "<br><small>z. B. " + ", ".join(_link(u) for u in p["urls"][:3]) + "</small>"
        zeilen.append([escape(bereich), escape(p["name"]), _tag(p["status_text"], TAG.get(p["status"], "t-g")),
                       escape(p.get("befund") or "") + urls])
    return _table(["Bereich", "Prüfung", "Status", "Befund"], zeilen, (0, 1, 3))


def laeufe_tabelle(b: dict) -> str:
    zeilen = []
    for r in b.get("laeufe") or []:
        if r.get("laeuft_seit"):
            erg = _tag("läuft seit " + _when(r["laeuft_seit"]).split(", ")[-1], "t-b")
        elif r.get("ok") is None:
            erg = _tag("noch kein Lauf", "t-g")
        else:
            erg = _tag("OK" if r["ok"] else "Fehlgeschlagen", "t-ok" if r["ok"] else "t-r")
        zeilen.append([escape(r["name"]), escape(r.get("haeufigkeit") or ""), _when(r.get("letzter")), erg,
                       escape(r.get("ergebnis") or ""), _when(r.get("naechster"))])
    return _table(["Quelle", "Häufigkeit", "Letzter Lauf", "Status", "Ergebnis", "Nächster Lauf"], zeilen, (0, 1, 4))


def indexierung_html(b: dict) -> str:
    idx = b.get("indexierung") or {}
    out = ""
    if idx.get("gruende"):
        out += '<div class="di-h">Gründe (Search Console, URL-Prüfung)</div>' + _table(
            ["Grund", "Seiten", "Art"], [[escape(g["grund"]), zahl(g["anzahl"]),
                                         "beabsichtigt" if g["beabsichtigt"] else "zu prüfen"] for g in idx["gruende"]])
    urls = [u for u in idx.get("urls") or [] if u["status"] != "indexiert"]
    if urls:
        out += (f'<div class="di-h">Seiten ohne Indexierung ({zahl(len(urls))}, Probleme zuerst; höchstens '
                f'{LISTE_HOECHSTENS} angezeigt)</div><div class="di-scroll">' + _table(
                    ["URL", "Seitentyp", "Status", "Grund", "Geprüft"],
                    [[_link(u["url"]), escape(u.get("art") or ""), _tag(INDEX_TEXT[u["status"]], INDEX_TAG[u["status"]]),
                      escape(u.get("grund") or ""), _when(u.get("geprueft"))] for u in urls[:LISTE_HOECHSTENS]],
                    (0, 1, 3)) + "</div>")
    return out or '<p class="di-note">Keine Seite ohne Indexierung.</p>'


def technik_html(b: dict) -> str:
    t = b.get("technik") or {}
    if not t.get("arten"):
        return '<p class="di-note">Keine technischen Probleme gefunden.</p>'
    out = '<p class="di-note">' + " · ".join(f"{escape(a)}: {zahl(n)}" for a, n in sorted(t["arten"].items())) + "</p>"
    return out + '<div class="di-scroll">' + _table(
        ["Schwere", "Art", "URL", "Befund"],
        [[_tag(p["schweregrad"], SCHWERE_TAG.get(p["schweregrad"], "t-g")), escape(p["art"]), _link(p["url"]),
          escape(p["befund"])] for p in (t.get("probleme") or [])[:LISTE_HOECHSTENS]], (1, 2, 3)) + "</div>"


def onpage_html(b: dict) -> str:
    o = b.get("onpage") or {}
    if not o.get("gruppen"):
        return '<p class="di-note">Keine OnPage-Probleme gefunden.</p>'
    return '<div class="di-scroll">' + _table(
        ["Befund", "Seitentyp", "Seiten", "Beispiele"],
        [[escape(g["kategorie_text"]), escape(g.get("art") or ""), zahl(g["anzahl"]),
          "<br>".join(_link(u) for u in g["beispiele"][:3])] for g in o["gruppen"]], (0, 1, 3)) + "</div>"


def performance_html(b: dict) -> str:
    m = (b.get("performance") or {}).get("messungen") or []
    if not m:
        return ('<p class="di-note">Noch keine PageSpeed-Messung (wöchentlich sonntags 02:00; braucht den Schlüssel '
                '<code>SI_PAGESPEED_KEY</code>, 01, Abschnitt 6.10).</p>')

    def wert(r, feld, ampel, text):
        return _tag(text, AMPEL_TAG.get((r.get("ampeln") or {}).get(ampel), "t-g")) if r.get(feld) is not None else "–"

    zeilen = []
    for r in m:
        if r.get("fehler"):
            zeilen.append([_link(r["url"]), escape(r.get("art") or ""), escape(r["strategie"]),
                           f'<b class="di-bad">{escape(r["fehler"])}</b>', "", "", "", "", ""])
            continue
        zeilen.append([_link(r["url"]), escape(r.get("art") or ""), escape(r["strategie"]), zahl(r.get("leistung")),
                       zahl(r.get("seo")), wert(r, "lcp_ms", "lcp", f'{zahl((r.get("lcp_ms") or 0) / 1000, 1)} s'),
                       wert(r, "cls", "cls", zahl(r.get("cls"), 2)), wert(r, "tbt_ms", "tbt", f'{zahl(r.get("tbt_ms"))} ms'),
                       wert(r, "inp_ms", "inp", f'{zahl(r.get("inp_ms"))} ms') if r.get("inp_ms") is not None
                       else "keine Felddaten"])
    return ('<p class="di-note">Je Seitentyp eine typische Seite, Labormessung von PageSpeed Insights; INP nur aus '
            'Felddaten echter Besucher.</p>' + _table(["URL", "Seitentyp", "Gerät", "Leistung", "SEO", "LCP", "CLS",
                                                        "TBT", "INP"], zeilen, (0, 1, 2)))


def suche_html(b: dict) -> str:
    s = b.get("suche")
    if not s:
        return ('<p class="di-note">Noch keine Daten der Search Console (täglich 07:30; braucht den Zugang des '
                'Dienstkontos, 01, Abschnitt 6.10).</p>')
    zeilen = []
    for n in ("7", "28", "90"):
        z = s["zeitraeume"][n]
        a, v = z["aktuell"], z["vorher"]
        zeilen.append([f"{n} Tage", zahl(a["klicks"]), zahl(v["klicks"]), zahl(a["impressionen"]),
                       zahl(v["impressionen"]), "–" if a["ctr"] is None else zahl(a["ctr"], 1) + " %",
                       "–" if a["position"] is None else zahl(a["position"], 1)])
    out = (f'<p class="di-note">Nur zur Information, nicht im Score (Entscheid A4). Daten bis {escape(s["bis"])}.</p>'
           + _table(["Zeitraum", "Klicks", "Vorzeitraum", "Impressionen", "Vorzeitraum", "CTR", "Ø Position"], zeilen))
    if s.get("seiten"):
        out += '<div class="di-h">Seiten (28 Tage)</div><div class="di-scroll">' + _table(
            ["Seite", "Klicks", "Impressionen", "CTR", "Ø Position"],
            [[_link(r["seite"]), zahl(r["klicks"]), zahl(r["impressionen"]),
              "–" if r["ctr"] is None else zahl(r["ctr"], 1) + " %",
              "–" if r["position"] is None else zahl(r["position"], 1)] for r in s["seiten"][:LISTE_HOECHSTENS]]) + "</div>"
    if s.get("begriffe"):
        out += '<div class="di-h">Suchbegriffe (28 Tage)</div><div class="di-scroll">' + _table(
            ["Suchbegriff", "Klicks", "Impressionen", "CTR", "Ø Position"],
            [[escape(r["begriff"]), zahl(r["klicks"]), zahl(r["impressionen"]),
              "–" if r["ctr"] is None else zahl(r["ctr"], 1) + " %",
              "–" if r["position"] is None else zahl(r["position"], 1)] for r in s["begriffe"][:LISTE_HOECHSTENS]]) + "</div>"
    return out


LEER = ("Noch keine Ergebnisse. Der SEO-Agent startet nach dem Einspielen von selbst und führt alle Läufe einmal aus "
        "(rund eine Stunde). Zugänge prüfen auf dem Server mit `docker exec soccer-import python -m seo_agent.lauf "
        "pruefen` (01, Abschnitt 6.10).")


CSS_SEO = "<style>.di-t td .di-tag{white-space:nowrap}</style>"   # Status-Chips nicht umbrechen


def render() -> None:
    st.markdown(CSS + CSS_SEO, unsafe_allow_html=True)
    ui.header(subtitle="SEO-Agent")
    b = stand.laden(IE.IMPORT_DIR)
    if not b:
        st.info(LEER)
        ui.footer()
        return
    st.markdown(stand_zeile(b), unsafe_allow_html=True)
    st.markdown(score_box(b), unsafe_allow_html=True)
    st.markdown(kennzahlen_box(b), unsafe_allow_html=True)
    st.markdown('<div class="di-h">Prüfungen</div>' + pruefungen_tabelle(b), unsafe_allow_html=True)
    st.markdown('<div class="di-h">Prüfläufe</div>' + laeufe_tabelle(b), unsafe_allow_html=True)
    for titel, teil in (("Indexierung", indexierung_html), ("Technische SEO", technik_html), ("OnPage SEO", onpage_html),
                        ("Performance", performance_html), ("Google-Suchleistung (Info)", suche_html)):
        with st.expander(titel):
            st.markdown(teil(b), unsafe_allow_html=True)
    st.caption("Empfehlungen und ihre Bearbeitung folgen mit 0.41, die öffentliche Showcase-Seite mit 0.42 "
               "(docs/10_SEO_Agent.md).")
    ui.footer()
