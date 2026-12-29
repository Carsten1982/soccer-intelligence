"""Empfehlungen des SEO-Agenten (seit 0.41; docs/10_SEO_Agent.md, Abschnitt 9).

Aus den Befunden der Prüfungen entstehen Empfehlungen nach festen Regeln (Entscheid A5, A15):
- **je Befund und Seitentyp gebündelt** (z. B. „Title zu lang“ für alle Spielseiten = eine Empfehlung),
- **Dringlichkeit aus den Regeln:** hoch = verhindert Erreichbarkeit oder Indexierung (Fehler), mittel =
  Qualitätsmangel (Warnung), niedrig = Warnung mit geringer Wirkung (externe Links, Sprungmarken, verwaiste Seiten,
  Google-Stand veraltet),
- **Text aus den Regeln** (Deutsch und Englisch, unten); OpenAI darf ihn nur neu formulieren (ki.py). Status,
  Dringlichkeit, Anzahl und Beispiele kommen nie von der KI.
- **Status:** Offen, In Arbeit, Erledigt, Bewusst belassen. Der Agent setzt „Erledigt (behoben erkannt am …)“ selbst,
  wenn ein Befund in neuen Daten fehlt, und öffnet die Empfehlung wieder, wenn er in neueren Daten zurückkommt
  (auch nach „Erledigt“ von Hand). Carsten ändert den Status im internen Reiter; der Reiter schreibt nur eine Anfrage
  nach /import/anfragen/, der Import-Dienst trägt sie ein (A16).

Deutsche Texte stehen hier mit „ß“, weil sie ab 0.42 auch auf der öffentlichen Website erscheinen (dort gilt „ß“,
Entscheid T5); das Dashboard zeigt sie mit „ss“ (`schweiz()`).

Gespeichert wird in seo.sqlite (Tabellen empfehlungen, empfehlung_verlauf, ki_texte); Dashboard und Website lesen nur
/import/seo/empfehlungen.json.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

from . import einstellungen as E
from . import speicher as S

DATEI = "empfehlungen.json"
STATUS = {"offen": "Offen", "in_arbeit": "In Arbeit", "erledigt": "Erledigt", "belassen": "Bewusst belassen"}
STATUS_EN = {"offen": "Open", "in_arbeit": "In progress", "erledigt": "Done", "belassen": "Deliberately kept"}
STATUS_REIHENFOLGE = ("offen", "in_arbeit", "belassen", "erledigt")
DRINGLICHKEIT = ("hoch", "mittel", "niedrig")
DRINGLICHKEIT_EN = {"hoch": "high", "mittel": "medium", "niedrig": "low"}
BEISPIELE = 5
TEXTVERSION = 1                                 # erhöhen, wenn sich die Regeltexte grundlegend ändern

ART = {"start": ("Startseite", "Home page"), "spieltag": ("Spieltag", "Matchday"), "archiv": ("Archiv", "Archive"),
       "spiel": ("Spielseite", "Match page"), "methodik": ("Methodik", "Methodology"),
       "glossar": ("Glossar", "Glossary"), "kontakt": ("Kontakt", "Contact"), "impressum": ("Impressum", "Legal notice"),
       "datenschutz": ("Datenschutz", "Privacy policy"), "cookie": ("Cookie-Hinweis", "Cookie notice"),
       "sonstige": ("Übrige Seiten", "Other pages"), "extern": ("Externe Ziele", "External targets"),
       "website": ("Ganze Website", "Whole website")}

# Regel → Bereich, Quelle der Daten, Dringlichkeit (None = aus dem Einzelbefund), Texte (Befund, Massnahme) DE/EN.
# Platzhalter in {} kommen aus „detail“ (z. B. Grenzen und gefundene Längen).
REGELN: dict[str, dict] = {
    # --- Indexierung (Quelle: URL-Prüfung) ---
    "index_blocker": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="hoch", de=(
        "Google sieht eine Sperre (noindex oder robots.txt), obwohl die Seiten indexiert werden sollen.",
        "Seite im Browser öffnen und Quelltext sowie Kopfzeilen prüfen (meta robots, X-Robots-Tag, robots.txt). Sperre "
        "entfernen und danach in der Search Console „Indexierung beantragen“."), en=(
        "Google sees a block (noindex or robots.txt) although the pages should be indexed.",
        "Open the page and check the source and headers (meta robots, X-Robots-Tag, robots.txt). Remove the block, then "
        "use “Request indexing” in Search Console.")),
    "index_abruf": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="hoch", de=(
        "Google kann die Seiten nicht abrufen (z. B. Soft 404, nicht gefunden, Serverfehler).",
        "Seite im Browser prüfen. Liefert sie Inhalt mit HTTP 200, in der Search Console „Live-URL testen“ und "
        "„Indexierung beantragen“; sonst den Fehler beheben."), en=(
        "Google cannot fetch the pages (e.g. soft 404, not found, server error).",
        "Check the page in a browser. If it returns content with HTTP 200, run “Test live URL” and “Request indexing” "
        "in Search Console; otherwise fix the error.")),
    "index_kern": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="hoch", de=(
        "Eine Kernseite ist nicht in Google indexiert.",
        "In der Search Console die URL-Prüfung öffnen, „Live-URL testen“ und danach „Indexierung beantragen“. Bleibt "
        "die Seite draußen, den Grund in der URL-Prüfung lesen."), en=(
        "A core page is not indexed by Google.",
        "Open URL Inspection in Search Console, run “Test live URL” and then “Request indexing”. If the page stays "
        "out, read the reason in the inspection result.")),
    "index_wartet": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="niedrig", de=(
        "Google kennt noch einen alten Stand mit Sperre; heute sind die Seiten indexierbar.",
        "Nichts ändern: Google besucht die Seiten von selbst erneut, danach verschwindet der Befund. Für wichtige "
        "Seiten beschleunigt „Indexierung beantragen“ in der Search Console den Besuch."), en=(
        "Google still holds an outdated state with a block; the pages are indexable today.",
        "No change needed: Google will revisit the pages on its own and the finding will disappear. For important "
        "pages, “Request indexing” in Search Console speeds up the visit.")),
    "index_nicht": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="mittel", de=(
        "Google hat die Seiten gefunden oder gecrawlt, aber (noch) nicht indexiert.",
        "Bei neuen Seiten abwarten. Jede Seite braucht eigenständigen Inhalt mit eigenem Title und eigener "
        "Description, interne Links und einen Eintrag in der Sitemap; was in den Index kommt, entscheidet Google."), en=(
        "Google has discovered or crawled the pages but not indexed them (yet).",
        "Give new pages time. Each page needs distinct content with its own title and description, internal links "
        "and an entry in the sitemap; Google decides what goes into the index.")),
    # --- Sitemap, robots.txt, Canonical (Quelle: Crawler) ---
    "sitemap_fehler": dict(bereich="indexierung", quelle="crawl", dringlichkeit="hoch", de=(
        "Sitemap-Dateien sind nicht lesbar oder enthalten fehlerhafte Adressen.",
        "Sitemap-Datei bzw. Adresse im Browser aufrufen; den Fehler beheben oder die Adresse aus der Sitemap nehmen."),
        en=("Sitemap files cannot be read or contain broken addresses.",
            "Open the sitemap file or address in a browser; fix the error or remove the address from the sitemap.")),
    "sitemap_gsc": dict(bereich="indexierung", quelle="crawl", dringlichkeit=None, de=(
        "Die Search Console meldet Fehler oder Warnungen zur Sitemap.",
        "In der Search Console unter „Sitemaps“ die Meldung lesen und die Ursache beheben."), en=(
        "Search Console reports errors or warnings for the sitemap.",
        "Read the message under “Sitemaps” in Search Console and fix the cause.")),
    "sitemap_fehlt": dict(bereich="indexierung", quelle="crawl", dringlichkeit="mittel", de=(
        "Indexierbare Seiten fehlen in der Sitemap.",
        "Prüfen, warum die Seiten nicht in der Sitemap stehen (z. B. Zeitüberschreitung beim Erzeugen eines "
        "Sitemap-Teils), und sie aufnehmen."), en=(
        "Indexable pages are missing from the sitemap.",
        "Find out why the pages are not listed (e.g. a timeout while generating a sitemap part) and add them.")),
    "sitemap_unpassend": dict(bereich="indexierung", quelle="crawl", dringlichkeit="mittel", de=(
        "Die Sitemap enthält Weiterleitungen, noindex-Seiten oder Seiten mit fremdem Canonical.",
        "Nur indexierbare Zieladressen in die Sitemap aufnehmen."), en=(
        "The sitemap lists redirects, noindex pages or pages with a foreign canonical.",
        "List only indexable final addresses in the sitemap.")),
    "robots": dict(bereich="indexierung", quelle="crawl", dringlichkeit=None, de=(
        "Die robots.txt ist nicht erreichbar, sperrt Seiten oder verweist nicht auf die Sitemap.",
        "robots.txt prüfen: erreichbar, keine Sperre für Seiten der Sitemap, Zeile „Sitemap:“ mit /sitemap.xml."), en=(
        "robots.txt is unreachable, blocks pages or does not point to the sitemap.",
        "Check robots.txt: reachable, no block for sitemap pages, a “Sitemap:” line with /sitemap.xml.")),
    "canonical": dict(bereich="indexierung", quelle="crawl", dringlichkeit=None, de=(
        "Canonical-Angaben fehlen, sind mehrfach oder zeigen auf eine andere Adresse.",
        "Jede indexierbare Seite verweist mit genau einem Canonical auf sich selbst; ein abweichendes Ziel muss "
        "erreichbar und gewollt sein."), en=(
        "Canonical tags are missing, duplicated or point to another address.",
        "Every indexable page points to itself with exactly one canonical; a different target must be reachable and "
        "intended.")),
    "canonical_google": dict(bereich="indexierung", quelle="inspektion", dringlichkeit="mittel", de=(
        "Google wählt eine andere kanonische Adresse als die Seite selbst angibt.",
        "Inhalte der beiden Adressen vergleichen; Dubletten vermeiden oder die Seiten bewusst zusammenführen."), en=(
        "Google picks a different canonical address than the page declares.",
        "Compare the content of both addresses; avoid duplicates or merge the pages deliberately.")),
    # --- seit 0.43: lastmod, hreflang (Quelle: Crawler) ---
    "sitemap_lastmod": dict(bereich="indexierung", quelle="crawl", dringlichkeit="niedrig", de=(
        "In der Sitemap fehlt bei Adressen das Änderungsdatum (lastmod) oder es liegt in der Zukunft.",
        "Prüfen, ob der stündliche Messlauf für lastmod läuft (Container soccer-import, Datei import/seo/lastmod.json) "
        "und ob die Uhr des Servers stimmt. lastmod nie von Hand setzen."), en=(
        "Sitemap entries lack a modification date (lastmod) or it lies in the future.",
        "Check that the hourly lastmod run is working (container soccer-import, file import/seo/lastmod.json) and that "
        "the server clock is correct. Never set lastmod by hand.")),
    "hreflang_ziel": dict(bereich="indexierung", quelle="crawl", dringlichkeit=None, de=(
        "Sprachverweise (hreflang) zeigen auf Seiten, die nicht erreichbar sind, weiterleiten oder nicht indexiert "
        "werden sollen.",
        "hreflang nur auf die endgültige, indexierbare Adresse der anderen Sprachfassung setzen."), en=(
        "Language references (hreflang) point to pages that are unreachable, redirect or should not be indexed.",
        "Point hreflang only to the final, indexable address of the other language version.")),
    "hreflang_rueckverweis": dict(bereich="indexierung", quelle="crawl", dringlichkeit="hoch", de=(
        "Sprachfassungen verweisen nicht gegenseitig aufeinander; Google verwirft solche hreflang-Angaben.",
        "Jede Sprachfassung nennt alle Fassungen, auch sich selbst, mit denselben Adressen."), en=(
        "Language versions do not reference each other; Google ignores such hreflang annotations.",
        "Every language version lists all versions, including itself, with identical addresses.")),
    "hreflang_unvollstaendig": dict(bereich="indexierung", quelle="crawl", dringlichkeit="mittel", de=(
        "hreflang-Angaben sind unvollständig, ungültig oder weichen zwischen Seite und Sitemap ab.",
        "Im Kopf jeder Seite de, en und x-default angeben, den Verweis auf sich selbst nicht vergessen und in der "
        "Sitemap dieselben Ziele nennen."), en=(
        "hreflang annotations are incomplete, invalid or differ between page and sitemap.",
        "List de, en and x-default in every page head, include the self-reference and use the same targets in the "
        "sitemap.")),
    # --- Technik (Quelle: Crawler) ---
    "http_fehler": dict(bereich="technik", quelle="crawl", dringlichkeit="hoch", de=(
        "Interne Adressen antworten mit einem Fehler (z. B. 404) oder gar nicht.",
        "Adresse aufrufen. Fehlt die Seite zu Recht, Verweise darauf entfernen oder dauerhaft (301) auf eine passende "
        "Seite umleiten; sonst den Fehler beheben."), en=(
        "Internal addresses respond with an error (e.g. 404) or not at all.",
        "Open the address. If the page is gone on purpose, remove references or redirect permanently (301) to a "
        "suitable page; otherwise fix the error.")),
    "link_intern": dict(bereich="technik", quelle="crawl", dringlichkeit="hoch", de=(
        "Interne Links führen auf fehlerhafte Seiten.",
        "Link auf der verlinkenden Seite (siehe Technische SEO) korrigieren oder entfernen."), en=(
        "Internal links lead to broken pages.",
        "Fix or remove the link on the linking page (see Technical SEO).")),
    "link_extern": dict(bereich="technik", quelle="crawl", dringlichkeit="niedrig", de=(
        "Externe Links führen ins Leere.",
        "Link auf eine gültige Adresse ändern oder entfernen."), en=(
        "External links lead nowhere.", "Change the link to a valid address or remove it.")),
    "sprungmarke": dict(bereich="technik", quelle="crawl", dringlichkeit="niedrig", de=(
        "Sprungmarken (#…) zeigen auf ein Ziel, das es auf der Seite nicht gibt.",
        "Ziel-ID auf der Seite ergänzen oder den Link anpassen."), en=(
        "Anchor links (#…) point to a target that does not exist on the page.",
        "Add the target ID to the page or adjust the link.")),
    "weiterleitungskette": dict(bereich="technik", quelle="crawl", dringlichkeit="mittel", de=(
        "Weiterleitungen laufen über mehrere Sprünge oder im Kreis.",
        "Die erste Adresse direkt auf das Endziel weiterleiten; Schleifen auflösen."), en=(
        "Redirects take several hops or loop.", "Redirect the first address straight to the final target; break "
        "loops.")),
    "weiterleitung_verlinkt": dict(bereich="technik", quelle="crawl", dringlichkeit="niedrig", de=(
        "Interne Links zeigen auf Adressen, die weiterleiten.",
        "Links direkt auf die Zieladresse setzen."), en=(
        "Internal links point to addresses that redirect.", "Point the links straight to the target address.")),
    "verwaist": dict(bereich="technik", quelle="crawl", dringlichkeit="niedrig", de=(
        "Seiten der Sitemap sind nirgends intern verlinkt.",
        "Die Seiten von passender Stelle aus verlinken oder, falls überflüssig, aus der Sitemap nehmen."), en=(
        "Sitemap pages are not linked internally anywhere.",
        "Link the pages from a suitable place or, if no longer needed, remove them from the sitemap.")),
    # --- OnPage (Quelle: Crawler) ---
    "onp_t_fehlt": dict(bereich="onpage", quelle="crawl", dringlichkeit="hoch", de=(
        "Seiten haben keinen Title.",
        "In der Vorlage des Seitentyps einen eindeutigen Title mit {min}–{max} Zeichen ergänzen."), en=(
        "Pages have no title.", "Add a unique title of {min}–{max} characters to the page type’s template.")),
    "onp_t_laenge": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Titles sind zu lang oder zu kurz (Ziel {min}–{max} Zeichen, gefunden {kuerzest}–{laengst}).",
        "Textvorlage des Seitentyps so anpassen, dass der Title {min}–{max} Zeichen hat; die wichtigsten Begriffe "
        "nach vorn, den Markennamen ans Ende oder weglassen."), en=(
        "Titles are too long or too short (target {min}–{max} characters, found {kuerzest}–{laengst}).",
        "Adjust the page type’s text template so the title has {min}–{max} characters; key terms first, brand name "
        "last or dropped.")),
    "onp_t_doppelt": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Mehrere Seiten derselben Sprache haben denselben Title.",
        "Den Title je Seite unterscheidbar machen (z. B. Liga, Spieltag, Saison oder Paarung aufnehmen)."), en=(
        "Several pages in the same language share one title.",
        "Make each title distinct (e.g. include league, matchday, season or fixture).")),
    "onp_d_fehlt": dict(bereich="onpage", quelle="crawl", dringlichkeit="hoch", de=(
        "Seiten haben keine Meta-Description.",
        "In der Vorlage des Seitentyps eine Description mit {min}–{max} Zeichen ergänzen."), en=(
        "Pages have no meta description.", "Add a description of {min}–{max} characters to the page type’s "
        "template.")),
    "onp_d_laenge": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Meta-Descriptions sind zu lang oder zu kurz (Ziel {min}–{max} Zeichen, gefunden {kuerzest}–{laengst}).",
        "Textvorlage des Seitentyps so anpassen, dass die Description {min}–{max} Zeichen hat und den Inhalt der "
        "Seite in einem Satz zusammenfasst."), en=(
        "Meta descriptions are too long or too short (target {min}–{max} characters, found {kuerzest}–{laengst}).",
        "Adjust the page type’s text template so the description has {min}–{max} characters and sums up the page in "
        "one sentence.")),
    "onp_d_doppelt": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Mehrere Seiten derselben Sprache haben dieselbe Meta-Description.",
        "Die Description je Seite unterscheidbar machen (z. B. mit Liga, Spieltag oder Paarung)."), en=(
        "Several pages in the same language share one meta description.",
        "Make each description distinct (e.g. with league, matchday or fixture).")),
    "onp_h1_fehlt": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Seiten haben keine H1-Überschrift.", "Genau eine H1 mit dem Hauptthema der Seite ergänzen."), en=(
        "Pages have no H1 heading.", "Add exactly one H1 stating the page’s main topic.")),
    "onp_h1_mehrere": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Seiten haben mehr als eine H1-Überschrift.", "Nur die Hauptüberschrift als H1 auszeichnen, weitere als H2."),
        en=("Pages have more than one H1 heading.", "Mark only the main heading as H1 and the others as H2.")),
    "onp_alt": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Bilder haben keinen Alt-Text.",
        "Inhaltliche Bilder kurz beschreiben (alt); rein schmückende Bilder mit leerem alt=\"\" kennzeichnen."), en=(
        "Images have no alt text.",
        "Describe content images briefly (alt); mark purely decorative images with an empty alt=\"\".")),
    # --- seit 0.43: strukturierte Daten (Quelle: Crawler bzw. URL-Prüfung) ---
    "jsonld_ungueltig": dict(bereich="onpage", quelle="crawl", dringlichkeit="hoch", de=(
        "Strukturierte Daten (JSON-LD) sind nicht lesbar; Google ignoriert sie.",
        "Den Block <script type=\"application/ld+json\"> mit einem JSON-Prüfer oder dem Rich-Results-Test von Google "
        "prüfen und den Fehler beheben."), en=(
        "Structured data (JSON-LD) cannot be parsed; Google ignores it.",
        "Check the <script type=\"application/ld+json\"> block with a JSON validator or Google’s Rich Results Test and "
        "fix the error.")),
    "jsonld_typ": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "Erwartete strukturierte Daten fehlen (z. B. Navigationspfad oder Seitenbeschreibung).",
        "Die fehlenden Typen ergänzen (Liste je Seitenart in seo.toml, Abschnitt [strukturierte_daten])."), en=(
        "Expected structured data is missing (e.g. breadcrumb or page description).",
        "Add the missing types (list per page type in seo.toml, section [strukturierte_daten]).")),
    "jsonld_angaben": dict(bereich="onpage", quelle="crawl", dringlichkeit="mittel", de=(
        "In den strukturierten Daten fehlen Pflichtfelder oder Adressen passen nicht zur Seite.",
        "Pflichtfelder füllen (name, url; im Navigationspfad position, name, item), nur Adressen der eigenen Domain "
        "verwenden und den Navigationspfad mit der Seite selbst enden lassen."), en=(
        "Structured data lacks required fields or contains addresses that do not match the page.",
        "Fill the required fields (name, url; in breadcrumbs position, name, item), use only own-domain addresses and "
        "end the breadcrumb with the page itself.")),
    "jsonld_google": dict(bereich="onpage", quelle="inspektion", dringlichkeit=None, de=(
        "Google meldet Probleme in den strukturierten Daten (Rich Results).",
        "Die Meldung in der Search Console unter „Verbesserungen“ bzw. in der URL-Prüfung lesen, beheben und danach "
        "„Korrektur prüfen“ wählen."), en=(
        "Google reports issues in the structured data (rich results).",
        "Read the message under “Enhancements” or in the URL inspection in Search Console, fix it and then choose "
        "“Validate fix”.")),
    # --- Performance (Quelle: Crawler bzw. PageSpeed) ---
    "https": dict(bereich="performance", quelle="crawl", dringlichkeit=None, de=(
        "HTTPS ist nicht vollständig in Ordnung (Weiterleitung von http:// oder Zertifikat).",
        "http:// dauerhaft (301) auf https:// umleiten und das Zertifikat rechtzeitig erneuern (Traefik)."), en=(
        "HTTPS is not fully in order (redirect from http:// or certificate).",
        "Redirect http:// permanently (301) to https:// and renew the certificate in time (Traefik).")),
    "gemischt": dict(bereich="performance", quelle="crawl", dringlichkeit="hoch", de=(
        "Seiten laden Inhalte über unverschlüsseltes http://.",
        "Alle eingebundenen Inhalte (Bilder, Skripte, Schriften) über https:// laden."), en=(
        "Pages load content over unencrypted http://.",
        "Load all embedded content (images, scripts, fonts) over https://.")),
    "mobil_viewport": dict(bereich="performance", quelle="crawl", dringlichkeit="hoch", de=(
        "Seiten haben keine viewport-Angabe für Mobilgeräte.",
        "In der Vorlage <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"> ergänzen."), en=(
        "Pages lack a viewport tag for mobile devices.",
        "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"> to the template.")),
    "mobil_befund": dict(bereich="performance", quelle="pagespeed", dringlichkeit="mittel", de=(
        "PageSpeed meldet Mängel der mobilen Darstellung.",
        "Befund in PageSpeed Insights (mobil) öffnen und Schriftgrößen bzw. Abstände der Bedienelemente anpassen."),
        en=("PageSpeed reports issues with the mobile layout.",
            "Open the finding in PageSpeed Insights (mobile) and adjust font sizes or tap target spacing.")),
    "pagespeed": dict(bereich="performance", quelle="pagespeed", dringlichkeit=None, de=(
        "Die mobile Ladezeit liegt unter dem Zielwert ({ziel} von 100).",
        "In PageSpeed Insights die größten Bremsen ansehen (Bilder, Schriften, Skripte) und diese verkleinern oder "
        "verzögert laden."), en=(
        "Mobile performance is below the target ({ziel} out of 100).",
        "Look at the biggest bottlenecks in PageSpeed Insights (images, fonts, scripts) and shrink or defer them.")),
    "cwv": dict(bereich="performance", quelle="pagespeed", dringlichkeit=None, de=(
        "Core Web Vitals (LCP, CLS, TBT/INP) liegen außerhalb des guten Bereichs.",
        "Den schlechtesten Wert in PageSpeed Insights ansehen: großes erstes Element schneller laden (LCP), Platz für "
        "nachladende Elemente reservieren (CLS), Skripte verkürzen (TBT/INP)."), en=(
        "Core Web Vitals (LCP, CLS, TBT/INP) are outside the good range.",
        "Check the worst value in PageSpeed Insights: load the largest element faster (LCP), reserve space for late "
        "elements (CLS), shorten scripts (TBT/INP).")),
}

# Einzelbefund (Art) → Regel, wo die Prüfung keine eigene Regel mitgibt
ART_REGEL = {"robots.txt": "robots", "Defekter interner Link": "link_intern", "Defekter externer Link": "link_extern",
             "Defekte Sprungmarke": "sprungmarke", "Weiterleitungskette": "weiterleitungskette",
             "Weiterleitung": "weiterleitung_verlinkt", "Verwaiste Seite": "verwaist", "HTTPS": "https",
             "Gemischte Inhalte": "gemischt", "Sitemap": "sitemap_fehler"}
GANZE_WEBSITE = {"robots", "https", "sitemap_gsc"}
STATUS_DRINGLICHKEIT = {"fehler": "hoch", "warnung": "mittel"}


def regel_fuer(p: dict) -> str | None:
    """Regel eines Einzelbefunds aus den Prüfungen."""
    if p.get("regel"):
        return p["regel"]
    art = p["art"]
    if art.startswith("Fehler ") or art == "Nicht erreichbar":
        return "http_fehler"
    if art == "Canonical":
        return "canonical_google" if p["befund"].startswith("Google wählt") else "canonical"
    return ART_REGEL.get(art)


def schweiz(text: str) -> str:
    """Schweizer Schreibweise für das Dashboard (ß → ss)."""
    return (text or "").replace("ß", "ss")


class _Vorgabe(dict):
    def __missing__(self, key):
        return "?"


def _text(vorlage: str, detail: dict) -> str:
    return vorlage.format_map(_Vorgabe(detail or {}))


def regeltexte(e: dict) -> dict:
    """Befund und Massnahme aus der Regel, Deutsch (mit ß) und Englisch."""
    r = REGELN[e["regel"]]
    return {lang: {"befund": _text(r[lang][0], e.get("detail")), "massnahme": _text(r[lang][1], e.get("detail"))}
            for lang in ("de", "en")}


def text_hash(e: dict) -> str:
    """Kennung der Fakten, die eine Formulierung bestimmen. Anzahl und Beispiele gehören nicht dazu (sie stehen
    daneben und ändern sich jede Woche); so wird nur neu formuliert, wenn sich Regel, Seitentyp, Dringlichkeit oder
    Einzelheiten ändern."""
    fakten = {"v": TEXTVERSION, "regel": e["regel"], "art": e["art"], "dringlichkeit": e["dringlichkeit"],
              "detail": e.get("detail") or {}, "texte": regeltexte(e)}
    return hashlib.sha256(json.dumps(fakten, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:32]


# --- Aus den Befunden ableiten ----------------------------------------------------------------------------------

def _neueste(ergebnisse) -> str | None:
    """Späteste Zeit („zeit“) der Ergebnisse einer Quelle; None, wenn keines eine Zeit hat."""
    return max((r["zeit"] for r in ergebnisse if r.get("zeit")), default=None)


def quellen(crawl, insp, psi) -> dict:
    """Stand je Datenquelle. Nur wenn eine Quelle vollständig vorliegt, darf der Agent Empfehlungen aus ihr als
    behoben erkennen (ein abgebrochener Crawler-Lauf schliesst nichts)."""
    return {"crawl": None if not crawl or crawl.get("abgebrochen") else crawl.get("zeit"),
            "inspektion": _neueste(insp.values()), "pagespeed": _neueste(psi)}


def ableiten(crawl, insp, psi, pr, probleme_alle, konfig, onpage=None) -> list[dict]:
    """Die Befunde, gebündelt je Regel und Seitentyp, mit Dringlichkeit, Anzahl, Beispielen und Einzelheiten."""
    from . import pruefungen as P
    domain = konfig["domain"]
    seiten = (crawl or {}).get("seiten", {})
    crawl_zeit = (crawl or {}).get("zeit")
    psi_zeit = _neueste(psi)
    gruppen: dict[tuple[str, str], dict] = {}

    def art_von(url: str, regel: str) -> str:
        if regel in GANZE_WEBSITE or url.endswith(".xml"):
            return "website"
        if url in seiten and seiten[url].get("art"):
            return seiten[url]["art"]
        return E.seitenart(url, domain)["art"]

    def dazu(regel: str, url: str, dringlichkeit: str | None, stand: str | None) -> None:
        r = REGELN[regel]
        art = art_von(url, regel)
        g = gruppen.setdefault((regel, art), {"id": f"{regel}|{art}", "regel": regel, "art": art,
                                              "bereich": r["bereich"], "quelle": r["quelle"], "urls": [],
                                              "dringlichkeit": None, "stand": None})
        if url not in g["urls"]:
            g["urls"].append(url)
        d = r["dringlichkeit"] or dringlichkeit or "mittel"
        if g["dringlichkeit"] is None or DRINGLICHKEIT.index(d) < DRINGLICHKEIT.index(g["dringlichkeit"]):
            g["dringlichkeit"] = d
        if stand and (g["stand"] is None or stand > g["stand"]):
            g["stand"] = stand

    # Einzelbefunde der Prüfungen (Technik, Sitemap, robots, Canonical, HTTPS)
    links_kaputt = {p["url"] for p in probleme_alle if regel_fuer(p) == "link_intern"}
    for p in probleme_alle:
        regel = regel_fuer(p)
        if regel is None or (regel == "http_fehler" and p["url"] in links_kaputt):
            continue                         # ein verlinktes kaputtes Ziel: eine Empfehlung („Interne Links“) genügt
        if regel in ("canonical_google", "jsonld_google"):
            stand = (insp.get(p["url"]) or {}).get("zeit")
        else:
            stand = crawl_zeit
        dazu(regel, p["url"], p["schweregrad"], stand)

    # Indexierung (URL-Prüfung): Ursache je Seite (Regel B5 für veraltete Angaben von Google)
    status = {x["id"]: x["status"] for x in pr}
    einteilung = P.index_einteilung(crawl, insp, konfig)
    for teil, regel in (("blocker", "index_blocker"), ("abruf", "index_abruf"), ("kern", "index_kern"),
                        ("wartet", "index_wartet"), ("uebrige", "index_nicht")):
        if teil == "uebrige" and status.get("indexierungsstatus") == "bestanden":
            continue                         # Anteil indexiert über dem Grenzwert: Google entscheidet, kein Befund
        for u in einteilung[teil]:
            dazu(regel, u, None, (insp.get(u) or {}).get("zeit"))

    # OnPage
    g = konfig["grenzwerte"]
    befunde = onpage if onpage is not None else (P.onpage_befunde(crawl, konfig) if crawl else {})
    for u, kategorien in sorted(befunde.items()):
        for k in kategorien:
            dazu(f"onp_{k}", u, None, crawl_zeit)

    # Performance ohne Einzelbefunde: Mobile Darstellung, PageSpeed, Core Web Vitals
    for x in pr:
        if x["status"] not in STATUS_DRINGLICHKEIT:
            continue
        if x["id"] == "mobil":
            regel = "mobil_viewport" if x["befund"].endswith("ohne viewport-Angabe") else "mobil_befund"
        elif x["id"] in ("pagespeed", "cwv"):
            regel = x["id"]
        else:
            continue
        for u in x["urls"]:
            dazu(regel, u, STATUS_DRINGLICHKEIT[x["status"]], crawl_zeit if regel == "mobil_viewport" else psi_zeit)

    out = []
    for (regel, art), grp in gruppen.items():
        detail: dict = {}
        if regel in ("onp_t_fehlt", "onp_t_laenge"):
            detail = {"min": g["title_min"], "max": g["title_max"]}
        elif regel in ("onp_d_fehlt", "onp_d_laenge"):
            detail = {"min": g["description_min"], "max": g["description_max"]}
        elif regel == "pagespeed":
            detail = {"ziel": g["pagespeed_gut"]}
        if regel in ("onp_t_laenge", "onp_d_laenge"):
            feld = "title" if regel == "onp_t_laenge" else "description"
            laengen = [len(seiten[u].get(feld) or "") for u in grp["urls"] if u in seiten]
            detail.update(kuerzest=min(laengen), laengst=max(laengen))
        urls = sorted(grp["urls"])
        out.append({"id": grp["id"], "regel": regel, "art": art, "bereich": grp["bereich"], "quelle": grp["quelle"],
                    "dringlichkeit": grp["dringlichkeit"], "anzahl": len(urls), "beispiele": urls[:BEISPIELE],
                    "detail": detail, "stand": grp["stand"]})
    return sorted(out, key=_reihenfolge)


def _reihenfolge(e: dict):
    return (STATUS_REIHENFOLGE.index(e.get("status") or "offen"), DRINGLICHKEIT.index(e["dringlichkeit"]),
            -e["anzahl"], e["id"])


# --- Status -----------------------------------------------------------------------------------------------------

def _z(jetzt: datetime) -> str:
    return jetzt.replace(tzinfo=None).isoformat(timespec="seconds")


def abgleichen(db, befunde: list[dict], quellen_stand: dict, jetzt: datetime) -> dict:
    """Empfehlungen in der Datenbank nachführen (in einer Schreibsperre aufrufen). → Anzahl neu, wieder offen,
    behoben."""
    z = _z(jetzt)
    alt = S.empfehlungen_alle(db)
    zaehler = {"neu": 0, "wieder": 0, "behoben": 0}
    gesehen = set()
    for b in befunde:
        gesehen.add(b["id"])
        e = alt.get(b["id"])
        if e is None:
            e = {"status": "offen", "status_zeit": z, "status_quelle": "Agent", "notiz": "", "erstmals": z,
                 "behoben": None}
            S.verlauf_eintragen(db, z, b["id"], None, "offen", "Agent", "neu erkannt")
            zaehler["neu"] += 1
        elif e["status"] == "erledigt" and (b.get("stand") or "") > (e.get("status_zeit") or ""):
            # in Daten, die neuer sind als „Erledigt“: wieder offen (auch nach „Erledigt“ von Hand)
            S.verlauf_eintragen(db, z, b["id"], "erledigt", "offen", "Agent", "wieder aufgetreten")
            e.update(status="offen", status_zeit=z, status_quelle="Agent", behoben=None, notiz="")
            zaehler["wieder"] += 1
        e.update({k: b[k] for k in ("id", "regel", "art", "bereich", "quelle", "dringlichkeit", "anzahl", "beispiele",
                                    "detail", "stand")}, hash=text_hash(b), zuletzt=z)
        S.empfehlung_schreiben(db, e)
    for eid, e in alt.items():
        if eid in gesehen or e["status"] == "erledigt" or not quellen_stand.get(e["quelle"]):
            continue
        S.verlauf_eintragen(db, z, eid, e["status"], "erledigt", "Agent", "behoben erkannt")
        e.update(status="erledigt", status_zeit=z, status_quelle="Agent", behoben=z)
        S.empfehlung_schreiben(db, e)
        zaehler["behoben"] += 1
    return zaehler


def status_setzen(db, eid: str, status: str, notiz: str, jetzt: datetime, quelle: str = "Dashboard") -> str:
    """Status von Hand ändern (in einer Schreibsperre aufrufen). → Meldung für das Protokoll."""
    if status not in STATUS:
        return f"unbekannter Status „{status}“ – nichts geändert"
    e = S.empfehlungen_alle(db).get(eid)
    if e is None:
        return f"unbekannte Empfehlung „{eid}“ – nichts geändert"
    notiz = " ".join(str(notiz or "").split())[:300]
    if e["status"] == status and (e.get("notiz") or "") == notiz:
        return "unverändert"
    z = _z(jetzt)
    S.verlauf_eintragen(db, z, eid, e["status"], status, quelle, notiz)
    e.update(status=status, status_zeit=z, status_quelle=quelle, notiz=notiz, behoben=None)
    S.empfehlung_schreiben(db, e)
    return f"{eid}: {STATUS[status]}"


# --- Ausgabe ----------------------------------------------------------------------------------------------------

def liste_bauen(db, jetzt: datetime) -> dict:
    """Inhalt von empfehlungen.json: alle Empfehlungen mit Status und Text (OpenAI, sonst Regel), KI-Stand, Verlauf."""
    from .pruefungen import BEREICHE
    liste = []
    for e in S.empfehlungen_alle(db).values():
        if e["regel"] not in REGELN:
            continue                                      # Regel entfallen: nur noch im Verlauf
        ki = S.ki_text(db, e["hash"]) if e.get("hash") else None
        texte = {k: ki[k] for k in ("de", "en")} if ki else regeltexte(e)
        art_de, art_en = ART.get(e["art"], (e["art"], e["art"]))
        liste.append({
            "id": e["id"], "regel": e["regel"], "bereich": e["bereich"], "bereich_text": BEREICHE.get(e["bereich"]),
            "art": e["art"], "art_text": art_de, "art_text_en": art_en,
            "dringlichkeit": e["dringlichkeit"], "anzahl": e["anzahl"], "beispiele": e["beispiele"],
            "status": e["status"], "status_text": STATUS[e["status"]], "status_zeit": e["status_zeit"],
            "status_quelle": e["status_quelle"], "notiz": e.get("notiz") or "", "behoben": e.get("behoben"),
            "erstmals": e["erstmals"], "stand": e.get("stand"), "texte": texte,
            "formuliert": "openai" if ki else "regel", "modell": ki["modell"] if ki else None})
    liste.sort(key=_reihenfolge)
    offen = [x for x in liste if x["status"] != "erledigt"]
    return {"version": 1, "zeit": _z(jetzt), "ki": S.wert(db, "ki"), "liste": liste,
            "zusammenfassung": {d: sum(1 for x in offen if x["dringlichkeit"] == d) for d in DRINGLICHKEIT}
            | {s: sum(1 for x in liste if x["status"] == s) for s in STATUS},
            "verlauf": S.verlauf(db)}


def datei_schreiben(ordner: Path, daten: dict) -> None:
    pfad = Path(ordner) / DATEI
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_name(f".{pfad.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, pfad)


def veroeffentlichen(db, ordner: Path, jetzt: datetime) -> dict:
    """empfehlungen.json aus der Datenbank neu schreiben (unter der Schreibsperre: nie eine ältere Fassung über eine
    neuere)."""
    with S.schreibsperre(db):
        daten = liste_bauen(db, jetzt)
        datei_schreiben(ordner, daten)
    return daten


def aktualisieren(db, konfig: dict, bericht: dict, jetzt: datetime, ordner: Path, env=None, senden=None) -> dict:
    """Nach jedem Auftrag: Befunde abgleichen, neue Fakten mit OpenAI formulieren lassen, Datei schreiben."""
    from . import ki
    b = bericht.get("befunde") or {}
    with S.schreibsperre(db):
        zaehler = abgleichen(db, b.get("liste") or [], b.get("quellen") or {}, jetzt)
    ki.formulieren_offene(db, konfig, jetzt, env=env, senden=senden)     # ausserhalb der Sperre (dauert)
    veroeffentlichen(db, ordner, jetzt)
    return zaehler


def status_anfrage(base: Path, anfrage: dict, jetzt: datetime) -> str:
    """Anfrage „seo_status“ aus dem Dashboard eintragen (Import-Dienst). sqlite3.OperationalError (Datenbank gerade
    belegt) geht an den Aufrufer: die Anfrage bleibt liegen und wird eine Minute später erneut versucht."""
    ordner = E.ordner(base)
    if not (ordner / E.DATENBANK).exists():
        return "noch keine Datenbank des SEO-Agenten – nichts geändert"
    db = S.verbinden(ordner / E.DATENBANK, timeout=5)
    try:
        with S.schreibsperre(db):
            meldung = status_setzen(db, str(anfrage.get("empfehlung") or ""), str(anfrage.get("status") or ""),
                                    str(anfrage.get("notiz") or ""), jetzt)
            datei_schreiben(ordner, liste_bauen(db, jetzt))
        return meldung
    finally:
        db.close()


def laden(base: Path) -> dict | None:
    try:
        return json.loads((E.ordner(base) / DATEI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
