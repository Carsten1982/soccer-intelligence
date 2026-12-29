"""Bereich „SEO-Agent“ (intern, seit 0.40 „Messung“, seit 0.41 „Empfehlungen“; docs/10_SEO_Agent.md, Abschnitt 9).

Zeigt den Bericht des SEO-Agenten aus /import/seo/bericht.json und die Empfehlungen aus /import/seo/empfehlungen.json
(nur lesend): Qualitätsscore mit Teilwerten, Kennzahlen, Empfehlungen mit Status, die 22 Prüfungen (seit 0.43; bis 0.42: 20), die Prüfläufe,
die Einzelheiten je Bereich und den Verlauf. Beide Dateien schreibt der Container soccer-import; das Dashboard
rechnet nichts selbst. Einen Status ändert der Reiter nur über eine Anfrage nach /import/anfragen/ (A16), die der
Import-Dienst innerhalb einer Minute einträgt. Die öffentliche Showcase-Seite gibt es seit 0.42 (website/seoagent.py).

Alle Teile sind reine HTML-Funktionen (Eingabe: Bericht bzw. Empfehlungen), damit sie ohne Streamlit getestet werden
können.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime
from html import escape
from pathlib import Path

import streamlit as st

from importer import einstellungen as IE
from seo_agent import empfehlungen as EM
from seo_agent import stand
from seo_agent.pruefungen import BEREICHE, SCORE_BEREICHE, zahl
from views import components as ui
from views.datenimport import CSS, _table, _when, write_request

TAG = {"bestanden": "t-ok", "warnung": "t-w", "fehler": "t-r", "nicht_geprueft": "t-g", "info": "t-b"}
EINSTUFUNG_CSS = {"gut": "di-ok", "handlungsbedarf": "di-wn", "kritisch": "di-bad"}
INDEX_TEXT = {"indexiert": "Indexiert", "nicht_indexiert": "Nicht indexiert", "nicht_indexierbar": "Nicht indexierbar",
              "ungeprueft": "Noch nicht geprüft", "beabsichtigt": "Beabsichtigt ausgeschlossen",
              "wartet": "Wartet auf Google"}
INDEX_TAG = {"indexiert": "t-ok", "nicht_indexiert": "t-r", "nicht_indexierbar": "t-w", "ungeprueft": "t-g",
             "beabsichtigt": "t-b", "wartet": "t-w"}
STATUS_TAG = {"offen": "t-b", "in_arbeit": "t-w", "erledigt": "t-ok", "belassen": "t-g"}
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
    if v is None:
        vor = "<b>–</b><small>noch kein Wert der Vorwoche</small>"
    else:
        if v > 0:
            farbe = "di-ok"
        elif v < 0:
            farbe = "di-bad"
        else:
            farbe = ""
        vor = f'<b class="{farbe}">{f"{v:+d}".replace("-", "−")}</b><small>Vorwoche {sc.get("vorwoche")}</small>'
    teil = sc.get("teilwerte") or {}
    teile = " · ".join(f'<span style="white-space:nowrap">{escape(BEREICHE[k])} {"–" if teil.get(k) is None else teil[k]}'
                       "</span>" for k in SCORE_BEREICHE)          # seit 0.41: „Performance 100“ bricht nicht um
    return (f'<div class="di-st"><div><small>Qualitätsscore (0–100)</small>{haupt}</div>'
            f'<div><small>Veränderung zur Vorwoche</small>{vor}</div>'
            f'<div><small>Prüfungen im Score ({sc.get("bewertet", 0)} bewertet)</small><b>'
            f'<span class="di-bad">{z.get("fehler", 0)} Fehler</span> · <span class="di-wn">{z.get("warnung", 0)} '
            f'Warnungen</span></b><small>{z.get("bestanden", 0)} bestanden · {z.get("nicht_geprueft", 0)} nicht geprüft'
            f'</small></div>'
            f'<div><small>Teilwerte</small><b style="font-size:.85rem">{teile}</b>'
            f'<small>Bestanden 100 · Warnung 50 · Fehler 0</small></div></div>')


def kennzahlen_box(b: dict) -> str:
    k = b.get("kennzahlen") or {}
    wartet = k.get("wartet_auf_google") or 0
    werte = [("Geprüfte URLs", zahl(k.get("gepruefte_urls"))), ("Indexiert", zahl(k.get("indexiert"))),
             ("Nicht indexiert" + (f" (davon {zahl(wartet)} warten auf Google)" if wartet else ""),
              zahl(k.get("nicht_indexiert"))), ("Technische Probleme", zahl(k.get("technische_fehler"))),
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
        n = {s: sum(1 for u in urls if u["status"] == s) for s in INDEX_TEXT}      # seit 0.41: Aufteilung wie oben
        teile = ", ".join(f"{zahl(n[s])} {INDEX_TEXT[s].lower()}" for s in
                          ("nicht_indexiert", "wartet", "nicht_indexierbar", "ungeprueft", "beabsichtigt") if n[s])
        out += (f'<div class="di-h">Seiten ohne Indexierung ({zahl(len(urls))}: {escape(teile)}; Probleme zuerst, '
                f'höchstens {LISTE_HOECHSTENS} angezeigt)</div><div class="di-scroll">' + _table(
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


def _ctr(wert) -> str:
    """Klickrate wie „2,5 %“, ohne Wert „–“ (die Position braucht das nicht: zahl() zeigt None selbst als „–“)."""
    return "–" if wert is None else zahl(wert, 1) + " %"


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
                       zahl(v["impressionen"]), _ctr(a["ctr"]), zahl(a["position"], 1)])
    out = (f'<p class="di-note">Nur zur Information, nicht im Score (Entscheid A4). Daten bis {escape(s["bis"])}.</p>'
           + _table(["Zeitraum", "Klicks", "Vorzeitraum", "Impressionen", "Vorzeitraum", "CTR", "Ø Position"], zeilen))
    if s.get("seiten"):
        out += '<div class="di-h">Seiten (28 Tage)</div><div class="di-scroll">' + _table(
            ["Seite", "Klicks", "Impressionen", "CTR", "Ø Position"],
            [[_link(r["seite"]), zahl(r["klicks"]), zahl(r["impressionen"]), _ctr(r["ctr"]), zahl(r["position"], 1)]
             for r in s["seiten"][:LISTE_HOECHSTENS]]) + "</div>"
    if s.get("begriffe"):
        out += '<div class="di-h">Suchbegriffe (28 Tage)</div><div class="di-scroll">' + _table(
            ["Suchbegriff", "Klicks", "Impressionen", "CTR", "Ø Position"],
            [[escape(r["begriff"]), zahl(r["klicks"]), zahl(r["impressionen"]), _ctr(r["ctr"]), zahl(r["position"], 1)]
             for r in s["begriffe"][:LISTE_HOECHSTENS]]) + "</div>"
    return out


# --- Empfehlungen (seit 0.41) -----------------------------------------------------------------------------------

def _status_chip(x: dict) -> str:
    text = x["status_text"]
    if x["status"] == "erledigt" and x.get("behoben"):
        text = f"Erledigt (behoben erkannt am {datetime.fromisoformat(x['behoben']):%d.%m.%Y})"
    return _tag(text, STATUS_TAG.get(x["status"], "t-g"))


def ki_hinweis(e: dict) -> str:
    """Hinweis „Formuliert mit OpenAI“ bzw. warum die Regeltexte gelten (A2)."""
    ki = e.get("ki") or {}
    mit = [x for x in e.get("liste") or [] if x.get("formuliert") == "openai"]
    if mit:
        modelle = ", ".join(sorted({x["modell"] for x in mit if x.get("modell")}))
        text = f"Formuliert mit OpenAI ({escape(modelle)}); Status, Dringlichkeit und Anzahl kommen aus den Regeln."
    else:
        text = "Texte aus den Regeln des Agenten."
    if ki.get("meldung") and (ki.get("ok") is False or not ki.get("eingerichtet")):
        text += f' <b class="di-wn">{escape(ki["meldung"])}</b>'
    return f'<p class="di-note">{text}</p>'


def empfehlungen_kopf(e: dict) -> str:
    z = e.get("zusammenfassung") or {}
    return (f'<p class="di-note">Offen oder in Arbeit nach Dringlichkeit: <b class="di-bad">{z.get("hoch", 0)} hoch</b> · '
            f'<b class="di-wn">{z.get("mittel", 0)} mittel</b> · {z.get("niedrig", 0)} niedrig – '
            f'{z.get("offen", 0)} offen, {z.get("in_arbeit", 0)} in Arbeit, {z.get("belassen", 0)} bewusst belassen, '
            f'{z.get("erledigt", 0)} erledigt</p>')


def empfehlungen_tabelle(liste: list[dict]) -> str:
    zeilen = []
    for x in liste:
        t = x["texte"]["de"]
        bsp = "<br>".join(_link(u) if u.startswith("http") else escape(u) for u in x["beispiele"][:3])
        notiz = f'<br><small>Notiz: {escape(EM.schweiz(x["notiz"]))}</small>' if x.get("notiz") else ""
        zeilen.append([_tag(x["dringlichkeit"], SCHWERE_TAG.get(x["dringlichkeit"], "t-g")),
                       escape(x.get("bereich_text") or ""), escape(EM.schweiz(x["art_text"])),
                       escape(EM.schweiz(t["befund"])), zahl(x["anzahl"]), escape(EM.schweiz(t["massnahme"])),
                       f'<small>{bsp}</small>', _status_chip(x) + notiz])
    return '<div class="di-scroll">' + _table(["Dringlichkeit", "Bereich", "Seitentyp", "Befund", "Seiten",
                                               "Was tun", "Beispiele", "Status"], zeilen, (1, 2, 3, 5, 6)) + "</div>"


def empfehlungen_html(e: dict | None) -> str:
    if not e:
        return '<p class="di-note">Noch keine Empfehlungen (entstehen nach dem nächsten Lauf des Agenten).</p>'
    if not e.get("liste"):
        return '<p class="di-note">Keine Empfehlungen – der Agent hat keinen Befund gefunden.</p>'
    aktiv = [x for x in e["liste"] if x["status"] in ("offen", "in_arbeit")]
    out = empfehlungen_kopf(e) + ki_hinweis(e)
    return out + (empfehlungen_tabelle(aktiv) if aktiv else '<p class="di-note">Nichts offen.</p>')


def abgeschlossen_html(e: dict | None) -> str:
    rest = [x for x in (e or {}).get("liste") or [] if x["status"] in ("belassen", "erledigt")]
    if not rest:
        return '<p class="di-note">Noch keine erledigten oder bewusst belassenen Empfehlungen.</p>'
    return empfehlungen_tabelle(rest[:LISTE_HOECHSTENS])


def auswahl_text(x: dict) -> str:
    return EM.schweiz(f"{x['status_text']} · {x['dringlichkeit']} · {x['art_text']} · {x['texte']['de']['befund']}")[:150]


def wartende(base: Path) -> list[dict]:
    """Statusänderungen, die der Import-Dienst noch nicht übernommen hat."""
    out = []
    for p in sorted((Path(base) / "anfragen").glob("*_seo_status.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return out


def verlauf_html(b: dict, e: dict | None) -> str:
    """Verlauf (A4, unbefristet): Score je Woche und Statusänderungen der Empfehlungen."""
    out = ""
    wochen = list(reversed(b.get("wochen") or []))
    if wochen:
        out += '<div class="di-h">Qualitätsscore je Woche</div><div class="di-scroll">' + _table(
            ["Woche", "Score", *[BEREICHE[k] for k in SCORE_BEREICHE], "Fehler", "Warnungen"],
            [[escape(w["woche"]), zahl(w["score"]), *[zahl((w.get("teilwerte") or {}).get(k)) for k in SCORE_BEREICHE],
              zahl((w.get("zusammenfassung") or {}).get("fehler")), zahl((w.get("zusammenfassung") or {}).get("warnung"))]
             for w in wochen]) + "</div>"
    else:
        out += '<p class="di-note">Noch kein Wochenwert (SEO-Gesamtbericht, montags 05:45).</p>'
    namen = {x["id"]: f"{x['art_text']}: {x['texte']['de']['befund']}" for x in (e or {}).get("liste") or []}
    v = (e or {}).get("verlauf") or []
    if v:
        out += (f'<div class="di-h">Statusänderungen (letzte {zahl(min(len(v), LISTE_HOECHSTENS))})</div>'
                '<div class="di-scroll">' + _table(
                    ["Zeit", "Empfehlung", "Änderung", "Durch", "Notiz"],
                    [[_when(r["zeit"]), escape(EM.schweiz(namen.get(r["empfehlung"], r["empfehlung"])))[:160],
                      escape(f"{EM.STATUS.get(r['alt'], 'neu') if r['alt'] else 'neu'} → {EM.STATUS.get(r['neu'], r['neu'])}"),
                      escape(r.get("quelle") or ""), escape(EM.schweiz(r.get("notiz") or ""))]
                     for r in v[:LISTE_HOECHSTENS]], (1, 4)) + "</div>")
    return out


# --- CSV (seit 0.41): vollständige Listen zum Herunterladen -------------------------------------------------------

def _csv(kopf: list[str], zeilen) -> bytes:
    """Semikolon und UTF-8 mit BOM: so öffnet Excel (Schweizer Einstellungen) die Datei mit Umlauten richtig."""
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\r\n")
    w.writerow(kopf)
    w.writerows(zeilen)
    return f.getvalue().encode("utf-8-sig")


def csv_indexierung(b: dict) -> bytes:
    return _csv(["URL", "Seitentyp", "Sprache", "Status", "Grund", "Geprüft", "Letzter Besuch von Google"],
                ([u["url"], u.get("art") or "", u.get("lang") or "", INDEX_TEXT.get(u["status"], u["status"]),
                  u.get("grund") or "", u.get("geprueft") or "", u.get("letzter_crawl") or ""]
                 for u in (b.get("indexierung") or {}).get("urls") or []))


def csv_technik(b: dict) -> bytes:
    return _csv(["Schwere", "Art", "URL", "Befund"], ([p["schweregrad"], p["art"], p["url"], p["befund"]]
                                                       for p in (b.get("technik") or {}).get("probleme") or []))


def csv_onpage(b: dict) -> bytes:
    from seo_agent.pruefungen import ONP_KATEGORIEN
    return _csv(["URL", "Seitentyp", "Sprache", "Befunde", "Title", "Title-Länge", "Description-Länge", "H1"],
                ([u["url"], u.get("art") or "", u.get("lang") or "",
                  ", ".join(ONP_KATEGORIEN.get(k, k) for k in u["probleme"]), u.get("title") or "",
                  u.get("title_laenge"), u.get("description_laenge"), u.get("h1")]
                 for u in (b.get("onpage") or {}).get("urls") or []))


def csv_empfehlungen(e: dict) -> bytes:
    return _csv(["Status", "Dringlichkeit", "Bereich", "Seitentyp", "Befund", "Was tun", "Seiten", "Beispiele",
                 "Notiz", "Erstmals", "Formuliert"],
                ([x["status_text"], x["dringlichkeit"], x.get("bereich_text") or "", EM.schweiz(x["art_text"]),
                  EM.schweiz(x["texte"]["de"]["befund"]), EM.schweiz(x["texte"]["de"]["massnahme"]), x["anzahl"],
                  " ".join(x["beispiele"]), x.get("notiz") or "", x.get("erstmals") or "",
                  "OpenAI" if x.get("formuliert") == "openai" else "Regel"] for x in (e or {}).get("liste") or []))


LEER = ("Noch keine Ergebnisse. Der SEO-Agent startet nach dem Einspielen von selbst und führt alle Läufe einmal aus "
        "(rund eine Stunde). Zugänge prüfen auf dem Server mit `docker exec soccer-import python -m seo_agent.lauf "
        "pruefen` (01, Abschnitt 6.10).")


CSS_SEO = "<style>.di-t td .di-tag{white-space:nowrap}</style>"   # Status-Chips nicht umbrechen


def status_formular(e: dict) -> None:
    """Status einer Empfehlung ändern: schreibt nur eine Anfrage nach /import/anfragen/ (A16)."""
    liste = e.get("liste") or []
    if not liste:
        return
    namen = {x["id"]: auswahl_text(x) for x in liste}
    with st.form("seo_status", clear_on_submit=True):
        wahl = st.selectbox("Empfehlung", list(namen), format_func=namen.get)
        status = st.radio("Neuer Status", list(EM.STATUS), format_func=EM.STATUS.get, horizontal=True)
        notiz = st.text_input("Notiz (freiwillig, z. B. Grund für „Bewusst belassen“)", max_chars=300)
        if st.form_submit_button("Status speichern"):
            write_request(IE.IMPORT_DIR, None, "seo_status", empfehlung=wahl, status=status, notiz=notiz)
            st.success("Gespeichert. Der Import-Dienst übernimmt die Änderung innerhalb einer Minute.")
    warten = wartende(IE.IMPORT_DIR)
    if warten:
        st.caption(f"{len(warten)} Statusänderung(en) warten auf die Übernahme durch den Import-Dienst.")


def render() -> None:
    st.markdown(CSS + CSS_SEO, unsafe_allow_html=True)
    ui.header(subtitle="SEO-Agent")
    b = stand.laden(IE.IMPORT_DIR)
    if not b:
        st.info(LEER)
        ui.footer()
        return
    e = EM.laden(IE.IMPORT_DIR)
    st.markdown(stand_zeile(b), unsafe_allow_html=True)
    st.markdown(score_box(b), unsafe_allow_html=True)
    st.markdown(kennzahlen_box(b), unsafe_allow_html=True)
    st.markdown('<div class="di-h">Empfehlungen</div>' + empfehlungen_html(e), unsafe_allow_html=True)
    if e:
        with st.expander("Status einer Empfehlung ändern"):
            status_formular(e)
        with st.expander("Erledigt und bewusst belassen"):
            st.markdown(abgeschlossen_html(e), unsafe_allow_html=True)
    st.markdown('<div class="di-h">Prüfungen</div>' + pruefungen_tabelle(b), unsafe_allow_html=True)
    st.markdown('<div class="di-h">Prüfläufe</div>' + laeufe_tabelle(b), unsafe_allow_html=True)
    for titel, teil, herunter in (
            ("Indexierung", indexierung_html, ("seo-indexierung.csv", csv_indexierung)),
            ("Technische SEO", technik_html, ("seo-technik.csv", csv_technik)),
            ("OnPage SEO", onpage_html, ("seo-onpage.csv", csv_onpage)),
            ("Performance", performance_html, None), ("Google-Suchleistung (Info)", suche_html, None),
            ("Verlauf", lambda x: verlauf_html(x, e), None)):
        with st.expander(titel):
            st.markdown(teil(b), unsafe_allow_html=True)
            if herunter:
                st.download_button("Vollständige Liste als CSV", herunter[1](b), file_name=herunter[0],
                                   mime="text/csv", key=herunter[0])
    if e and e.get("liste"):
        st.download_button("Alle Empfehlungen als CSV", csv_empfehlungen(e), file_name="seo-empfehlungen.csv",
                           mime="text/csv", key="seo-empfehlungen.csv")
    st.caption("Öffentliche Showcase-Seite seit 0.42: /showcase/ki-automation/seo-agent (docs/10_SEO_Agent.md, "
               "Abschnitt 9.3).")
    ui.footer()
