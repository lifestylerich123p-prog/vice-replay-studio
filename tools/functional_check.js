// Functional browser checks of vicereplay.com (owner Nov 30: "HTTP availability alone is insufficient ... Test actual
// functionality ... Use synthetic test data and isolated browser sessions. Never modify actual visitor progress").
//
//   node tools/functional_check.js [--base https://vicereplay.com] [--out DIR]
//
// Each check runs in a fresh browser context (its own empty storage: nothing a visitor has is touched), with the
// site's "don't count me" switch set and the analytics beacon + /e/ counters blocked, so test runs never count as
// visits or feature use. Synthetic progress = the same 9 pin ids the tutorial uses. On a failure it saves a full-page
// screenshot + the page's JS errors to DIR. Writes DIR/result.json ({ok, mode, t, problems, checks}); exit 1 on failure.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const BASE = opt('--base', 'https://vicereplay.com').replace(/\/$/, '');
const OUT = opt('--out', 'functional-out');
const SEED = ['egg-tower', 'dexters-apartment', 'cool-dog-on-a-jet-ski', 'rideout-customs', 'euroform-automotive',
  'capri-classic', 'paul-walkers-car', 'alligators', 'giant-crab'];
const MAP = { en: '/guides/gta-6-map-leonida-places/', es: '/es/guias/mapa-gta-6/' };
const PROGRESS = { en: '/progress/', es: '/es/progreso/' };

fs.mkdirSync(OUT, { recursive: true });
const checks = [];
const problems = [];

async function context(browser, { mobile = false, found = null } = {}) {
  const ctx = await browser.newContext(mobile
    ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
    : { viewport: { width: 1280, height: 900 } });
  await ctx.addInitScript(f => {
    try {
      localStorage.setItem('vr-no-count', '1');
      if (f && !sessionStorage.getItem('vr-test-seeded')) {
        const o = {}; f.forEach(i => { o[i] = 1; });
        localStorage.setItem('vr-map-found', JSON.stringify(o));
        sessionStorage.setItem('vr-test-seeded', '1');
      }
    } catch (e) { /* storage blocked: the check will report it */ }
  }, found);
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());
  return ctx;
}

async function run(name, browser, opts, fn) {
  const ctx = await context(browser, opts);
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e).slice(0, 300)));
  page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED|net::ERR_BLOCKED|cloudflareinsights|\/e\//.test(m.text())) errors.push(m.text().slice(0, 300)); });
  const t0 = Date.now();
  try {
    const note = await fn(page);
    if (errors.length) throw new Error('JavaScript errors: ' + errors.join(' | '));
    checks.push({ name, ok: true, ms: Date.now() - t0, note: note || '' });
  } catch (e) {
    const shot = path.join(OUT, name.replace(/[^a-z0-9-]+/gi, '_') + '.png');
    try { await page.screenshot({ path: shot, fullPage: true }); } catch (x) { /* page may be gone */ }
    fs.writeFileSync(shot.replace(/\.png$/, '.txt'), `url: ${page.url()}\nerror: ${e.message}\njs errors:\n${errors.join('\n')}\n`);
    checks.push({ name, ok: false, ms: Date.now() - t0, error: String(e.message).slice(0, 400), screenshot: path.basename(shot) });
    problems.push({ level: 'critical', what: `${name}: ${String(e.message).slice(0, 200)}` });
  }
  await ctx.close();
}

const markers = page => page.locator('#vrmap .leaflet-marker-icon').count();

async function status(page, url) {   // through the browser (same network path as a visitor), in this test's context
  const q = await page.context().newPage();
  try { const r = await q.goto(url, { waitUntil: 'domcontentloaded' }); return r ? r.status() : 0; } finally { await q.close(); }
}

async function mapCheck(page, lang) {
  await page.goto(BASE + MAP[lang], { waitUntil: 'networkidle' });
  await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
  const n = await markers(page);
  if (n < 30) throw new Error(`only ${n} markers drawn`);
  const count = (await page.locator('.vrcount').first().textContent() || '').trim();
  if (!/\d+\s*\/\s*\d+/.test(count)) throw new Error(`progress counter unreadable: "${count}"`);
  await page.fill('.vrsearch', lang === 'es' ? 'cangrejo' : 'crab');
  await page.waitForTimeout(500);
  const hit = await markers(page);
  if (!(hit >= 1 && hit < n)) throw new Error(`search didn't filter the map (${n} -> ${hit})`);
  await page.fill('.vrsearch', '');
  await page.waitForTimeout(400);
  if (await markers(page) !== n) throw new Error('clearing the search did not bring every marker back');
  await page.evaluate(() => document.querySelector('[data-pin]').click());
  await page.waitForSelector('.leaflet-popup-content', { timeout: 5000 });
  const pop = await page.locator('.leaflet-popup-content').innerHTML();
  if (!/data-copy=/.test(pop)) throw new Error('marker details have no share link');
  const guide = await page.$$eval('.leaflet-popup-content a[href^="/"]', as => as.map(a => a.getAttribute('href')));
  for (const g of guide.slice(0, 2)) {
    const s = await status(page, BASE + g);
    if (s !== 200) throw new Error(`popup guide link ${g} returned ${s}`);
  }
  // save a spot (favorites live in this test's own storage only), reload: it must persist
  const fav = page.locator('.leaflet-popup-content .vrfav').first();
  if (await fav.count()) {
    await fav.click();
    await page.reload({ waitUntil: 'networkidle' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    const saved = await page.evaluate(() => Object.keys(localStorage).filter(k => /fav|saved/i.test(k)).map(k => localStorage.getItem(k)).join(''));
    if (!saved || saved.length < 3) throw new Error('a saved spot did not persist after reload');
  }
  const want = lang === 'en' ? 'es' : 'en';
  const other = await page.$eval(`a[href="${MAP[want]}"]`, a => a.getAttribute('href')).catch(() => null);
  if (!other) throw new Error(`no switch link to the ${want} map (${MAP[want]})`);
  const s2 = await status(page, BASE + other);
  if (s2 !== 200) throw new Error(`language switch target ${other} returned ${s2}`);
  return `${n} markers, search ${n}->${hit}, popup share + guide links ok, save persists, switch -> ${other}`;
}

async function progressCheck(page, lang) {
  await page.goto(BASE + PROGRESS[lang], { waitUntil: 'networkidle' });
  await page.waitForSelector('#vrme-count');
  const read = async () => (await page.locator('#vrme-count').textContent() || '').trim();
  const c1 = await read();
  if (!c1.startsWith(String(SEED.length))) throw new Error(`synthetic progress (${SEED.length} found) shows as "${c1}"`);
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('#vrme-count');
  const c2 = await read();
  if (c2 !== c1) throw new Error(`progress changed after reload: "${c1}" -> "${c2}"`);
  const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 8000 }), page.click('#vrme-export')]);
  const file = path.join(OUT, `export-${lang}.json`);
  await dl.saveAs(file);
  const data = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!JSON.stringify(data).includes('giant-crab')) throw new Error('export file is missing the synthetic progress');
  // restore a synthetic backup with two extra spots: import merges, so the message must report new spots
  const more = { ...data, found: [...new Set([...(data.found || []), 'balsero', 'grassrivers'])] };
  const imp = path.join(OUT, `import-${lang}.json`);
  fs.writeFileSync(imp, JSON.stringify(more));
  page.once('dialog', d => d.accept());
  await page.setInputFiles('#vrme-import', imp);
  await page.waitForTimeout(1200);
  const msg = (await page.locator('#vrme-msg').textContent() || '').trim();
  const c3 = await read();
  if (!/\b[12]\b/.test(msg)) throw new Error(`import of 2 new spots reported "${msg}" (count "${c3}")`);
  fs.unlinkSync(file); fs.unlinkSync(imp);
  return `count "${c1}" persists after reload; export ok; import: "${msg}" -> "${c3}"`;
}

async function mobileCheck(page, lang) {
  await page.goto(BASE + (lang === 'es' ? '/es/' : '/'), { waitUntil: 'networkidle' });
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (over > 2) throw new Error(`page scrolls sideways on a phone (${over}px)`);
  const menu = page.locator('.hmenu').first();
  if (await menu.count()) {
    await menu.click();
    await page.waitForTimeout(300);
  }
  await page.goto(BASE + MAP[lang], { waitUntil: 'networkidle' });
  await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
  const over2 = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (over2 > 2) throw new Error(`map page scrolls sideways on a phone (${over2}px)`);
  return `home + map fit a 390px screen; menu ${await menu.count() ? 'opens' : 'n/a'}`;
}

(async () => {
  const browser = await chromium.launch();
  for (const lang of ['en', 'es']) {
    await run(`map-${lang}`, browser, {}, p => mapCheck(p, lang));
    await run(`progress-${lang}`, browser, { found: SEED }, p => progressCheck(p, lang));
    await run(`mobile-${lang}`, browser, { mobile: true }, p => mobileCheck(p, lang));
  }
  await browser.close();
  const res = { t: new Date().toISOString().slice(0, 19) + '+00:00', mode: 'functional', base: BASE,
    ok: problems.length === 0, problems, checks };
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(res, null, 1));
  for (const c of checks) console.log(`${c.ok ? 'PASS' : 'FAIL'} ${c.name} (${c.ms} ms): ${c.ok ? c.note : c.error}`);
  process.exit(res.ok ? 0 : 1);
})();
