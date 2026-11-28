// Browser-Test der eigenen GA4-Ereignisse (seit 0.32, tests/test_besucher_032.py startet ihn): prüft im echten Browser
// (Chromium über Playwright), welche Ereignisse site.js an Google Analytics übergibt. Gelesen wird die Warteschlange
// window.dataLayer; alle Anfragen ausser an den lokalen Testserver werden abgebrochen (nichts geht ins Internet).
// Aufruf: node tests/browser/ereignisse.js http://localhost:PORT/vorschau KENNZEICHEN  → JSON mit den Beobachtungen.
const { chromium } = require('playwright');

(async () => {
  const basis = process.argv[2];
  const kennzeichen = process.argv[3];
  const host = new URL(basis).hostname;
  const browser = await chromium.launch();
  const aus = {};

  async function kontext(wahl) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 600 } });
    await ctx.route('**/*', (route) => (route.request().url().startsWith(basis.split('/vorschau')[0])
      ? route.continue() : route.abort()));
    if (wahl) { await ctx.addCookies([{ name: 'cookie_wahl', value: wahl, domain: host, path: '/' }]); }
    return ctx;
  }
  // Ereignisse aus der Warteschlange: [Name, Parameter]
  const ereignisse = (seite) => seite.evaluate(() => (window.dataLayer || [])
    .map((a) => Array.prototype.slice.call(a)).filter((a) => a[0] === 'event').map((a) => [a[1], a[2]]));
  const namen = async (seite) => (await ereignisse(seite)).map((e) => e[0]);

  // 1. Ohne Zustimmung: Google wird nicht geladen, keine Warteschlange, auch nicht nach dem Erfolg
  const ohne = await kontext('');
  const s0 = await ohne.newPage();
  await s0.goto(basis + '/de/kontakt/?gesendet=' + kennzeichen, { waitUntil: 'load' });
  aus.ohne_zustimmung = { dataLayer: await s0.evaluate(() => 'dataLayer' in window) };
  await ohne.close();

  // 2. Mit Zustimmung: Erfolg genau einmal, Adresse danach gekürzt, Neuladen zählt nicht noch einmal
  const ctx = await kontext('zugestimmt');
  const seite = await ctx.newPage();
  await seite.goto(basis + '/de/kontakt/?gesendet=' + kennzeichen, { waitUntil: 'load' });
  aus.erfolg = await namen(seite);
  aus.erfolg_adresse = seite.url();
  aus.erfolg_meldung = await seite.isVisible('.formular-meldung.ok');
  await seite.reload({ waitUntil: 'load' });
  aus.neu_geladen = await namen(seite);

  // 3. Klick auf „Kontakt“ im Kopf (Navigation im Test verhindert, damit die Warteschlange lesbar bleibt)
  await seite.goto(basis + '/de/', { waitUntil: 'load' });
  await seite.evaluate(() => document.querySelector('[data-cta="kontakt_kopf"]')
    .addEventListener('click', (e) => e.preventDefault()));
  await seite.click('[data-cta="kontakt_kopf"]');
  aus.cta = await ereignisse(seite);

  // 4. Methodik: erst nach dem Scrollen über die halbe Seite
  await seite.goto(basis + '/de/methodik/', { waitUntil: 'load' });
  await seite.waitForTimeout(200);
  aus.methodik_vor_dem_scrollen = await namen(seite);
  await seite.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight * 0.6));
  await seite.waitForTimeout(300);
  await seite.evaluate(() => window.scrollBy(0, 50));
  await seite.waitForTimeout(300);
  aus.methodik = await namen(seite);

  // 5. Nach dem Widerruf auf derselben Seite: nichts mehr
  await seite.goto(basis + '/de/', { waitUntil: 'load' });
  await seite.evaluate(() => {
    document.cookie = 'cookie_wahl=abgelehnt; Path=/';
    document.querySelector('[data-cta="kontakt_fuss"]').addEventListener('click', (e) => e.preventDefault());
  });
  await seite.click('[data-cta="kontakt_fuss"]');
  aus.widerruf = await namen(seite);
  await ctx.close();

  await browser.close();
  console.log(JSON.stringify(aus));
})().catch((e) => { console.error(e); process.exit(1); });
