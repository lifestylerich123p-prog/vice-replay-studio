/* Dec 28: checks the challenge list (studio/challenges.py) on the BUILT site in Chromium.
   node tools/challenges_check.js <built site> [--shots dir]   -> last line = JSON {name: true | "what went wrong"}
   Served locally with the pages' own security policy. Cloudflare and /e/ never leave this machine (test runs are never
   counted). */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const SITE = process.argv[2], at = process.argv.indexOf('--shots'), SHOTS = at > 0 ? process.argv[at + 1] : '', out = {};
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const EN = '/guides/gta-6-challenges/', ES = '/es/guias/desafios-gta-6/', KEY = 'vr-challenges';
const server = http.createServer((q, r) => {
  let f = path.join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'no-cache'});
  r.end(fs.readFileSync(f));
});
const eq = (a, b, what) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(`${what}: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`); };
const ok = (v, what) => { if (!v) throw Error(what); };

(async () => {
  await new Promise(go => server.listen(0, '127.0.0.1', go));
  const BASE = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch();
  async function open(o = {}) {
    const c = await browser.newContext({viewport: {width: o.width || 390, height: 844}, javaScriptEnabled: !o.noJs, serviceWorkers: 'block',
      reducedMotion: 'reduce', forcedColors: o.forced ? 'active' : 'none', acceptDownloads: true});
    c.setDefaultTimeout(6000); c.events = []; c.bad = [];
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => { c.events.push(new URL(r.request().url()).pathname); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html><title>e</title>'}); });
    if (o.noScript) await c.route(/\/js\/vr-challenges\.js/, r => r.abort());
    if (o.before) { const p = await c.newPage(); await p.goto(BASE + '/favicon.png'); await p.evaluate(v => { for (const k in v) localStorage.setItem(k, v[k]); }, o.before); await p.close(); }
    if (o.init) await c.addInitScript(o.init);
    c.on('page', p => { p.on('pageerror', e => c.bad.push(e.message)); p.on('console', m => { if (/Content Security|Refused/.test(m.text())) c.bad.push(m.text()); }); });
    return c;
  }
  const go = async (c, url = EN) => { const p = await c.newPage(); await p.goto(BASE + url); return p; };
  const saved = p => p.evaluate(k => localStorage.getItem(k), KEY), text = async l => (await l.textContent()).trim();
  const box = (p, n) => p.locator('.ch-list input').nth(n), idOf = (p, n) => p.locator('.ch-list > li').nth(n).evaluate(e => e.id.replace('challenge-', ''));
  const seen = p => p.locator('.ch-list > li:visible').count();
  async function check(name, o, fn) {
    if (typeof o === 'function') { fn = o; o = {}; }
    const c = await open(o);
    try { await fn(c); eq(c.bad, [], 'errors on the page'); out[name] = true; } catch (e) { out[name] = String(e.message).split('\n')[0].slice(0, 300); }
    await c.close();
  }

  for (const [url, words] of [[EN, '80'], [ES, '80']]) await check('80 boxes, all empty: ' + url, async c => {
    const p = await go(c, url); eq(await p.locator('.ch-list input[type=checkbox]').count(), 80, 'boxes'); eq(await p.locator('.ch-list input:checked').count(), 0, 'ticked');
    ok((await text(p.locator('.ch-n'))).includes(words), 'total'); eq(await p.locator('.ch-bar').evaluate(e => [e.value, e.max]), [0, 80], 'bar'); eq(await saved(p), null, 'nothing saved by looking'); eq(c.events, [], 'nothing counted by looking');
  });
  await check('tick: saved, counted once, there after a reload, off again', async c => {
    const p = await go(c), id = await idOf(p, 3); await box(p, 3).check(); await box(p, 4).check();
    eq(Object.keys(JSON.parse(await saved(p))), [id, await idOf(p, 4)], 'saved'); ok((await text(p.locator('.ch-n'))).startsWith('2 '), 'counter');
    ok(/^48 /.test(await text(p.locator('.ch-next'))), 'to the first goal'); ok((await text(p.locator('.ch-of').first())).startsWith('2 / 10'), 'category counter');
    await p.waitForTimeout(200); eq(c.events, ['/e/challenges/'], 'counts'); await p.reload(); ok(await box(p, 3).isChecked(), 'still ticked'); await box(p, 3).uncheck();
    eq(Object.keys(JSON.parse(await saved(p))), [await idOf(p, 4)], 'one left');
  });
  await check('the name ticks too, and the keyboard works', async c => {
    const p = await go(c); await p.locator('.ch-list label b').nth(0).click(); ok(await box(p, 0).isChecked(), 'by name');
    await box(p, 1).focus(); await p.keyboard.press('Space'); ok(await box(p, 1).isChecked(), 'by space');
    const n = await box(p, 1).evaluate(e => [e.labels[0].textContent, document.getElementById(e.getAttribute('aria-describedby')).textContent.length > 5]); ok(n[0].length > 2 && n[1], 'name and rule read aloud');
  });
  await check('to do and done views; a ticked row stays until the view is chosen again', async c => {
    const p = await go(c); await box(p, 0).check(); await p.click('[data-show=todo]'); eq(await seen(p), 79, 'to do'); await p.locator('.ch-list > li:visible input').first().check(); eq(await seen(p), 79, 'row stays');
    await p.click('[data-show=done]'); eq(await seen(p), 2, 'done'); ok(await p.locator('.ch-none:visible').count() === 7, 'says so where nothing is done');
    await p.click('[data-show=all]'); eq([await seen(p), await p.locator('.ch-none:visible').count()], [80, 0], 'all');
  });
  await check('all 80 done', async c => {
    const p = await go(c); await p.evaluate(k => localStorage.setItem(k, JSON.stringify(Object.fromEntries([...document.querySelectorAll('.ch-list > li')].map(l => [l.id.replace('challenge-', ''), 1])))), KEY);
    await p.reload(); ok(/80/.test(await text(p.locator('.ch-next'))), 'finished line'); await p.click('[data-show=todo]'); eq([await seen(p), await p.locator('.ch-none:visible').count()], [0, 8], 'nothing left');
  });
  await check('an id this page does not know is kept', {before: {[KEY]: '{"from-later":1}'}}, async c => {
    const p = await go(c); await box(p, 0).check(); eq(Object.keys(JSON.parse(await saved(p))), ['from-later', await idOf(p, 0)], 'both'); ok((await text(p.locator('.ch-n'))).startsWith('1 '), 'not counted');
  });
  for (const bad of ['{oops', '[1]', '"x"']) await check('damaged data is never overwritten: ' + bad, {before: {[KEY]: bad}}, async c => {
    const p = await go(c); ok((await text(p.locator('.ch-msg'))).length > 20, 'message'); await box(p, 0).check(); eq(await saved(p), bad, 'untouched'); ok(await box(p, 0).isChecked(), 'works until the page closes');
  });
  await check('storage blocked', {init: `Object.defineProperty(window,'localStorage',{get(){throw new DOMException('no','SecurityError')}})`}, async c => {
    const p = await go(c); ok((await text(p.locator('.ch-msg'))).length > 20, 'message'); await box(p, 0).check(); ok((await text(p.locator('.ch-n'))).startsWith('1 '), 'still counts'); eq(c.events, [], 'nothing sent');
  });
  await check('another tab', async c => { const a = await go(c), b = await go(c); await box(a, 5).check(); await b.waitForFunction(() => document.querySelectorAll('.ch-list input')[5].checked); });
  await check('do not count me', {before: {'vr-no-count': '1'}}, async c => { const p = await go(c); await box(p, 0).check(); await p.waitForTimeout(200); eq(c.events, [], 'nothing sent'); });
  await check('both languages share the ticks', async c => { const p = await go(c); await box(p, 7).check(); const e = await go(c, ES); ok(await box(e, 7).isChecked(), 'ticked in Spanish'); });
  await check('without JavaScript: the list and no dead buttons', {noJs: true}, async c => { const p = await go(c); eq([await seen(p), await p.locator('.ch button:visible').count()], [80, 0], 'rows, buttons'); });
  await check('script missing: it says so and the list stays', {noScript: true}, async c => { const p = await go(c); eq(await seen(p), 80, 'rows'); await p.waitForFunction(() => getComputedStyle(document.querySelector('.ch-late')).opacity === '1', null, {timeout: 12000}); });
  await check('nothing moves while the script loads', async c => {
    await c.addInitScript(() => { window.cls = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.cls += e.value; }).observe({type: 'layout-shift', buffered: true}); });
    const p = await go(c); await p.locator('#challenge-list').scrollIntoViewIfNeeded(); await p.waitForTimeout(400); const v = await p.evaluate(() => window.cls); ok(v < 0.02, 'shift ' + v);
  });
  await check('backup: out of one browser, into another', async c => {
    const p = await go(c); await box(p, 2).check(); await box(p, 9).check(); const want = Object.keys(JSON.parse(await saved(p)));
    await p.goto(BASE + '/progress/'); await p.locator('details:has(#vrme-export)').evaluate(d => { d.open = true; }); const [d] = await Promise.all([p.waitForEvent('download'), p.click('#vrme-export')]); const file = JSON.parse(fs.readFileSync(await d.path(), 'utf8')); eq(file.challenges, want, 'in the file');
    const c2 = await open({before: {[KEY]: '{"' + want[0] + '":1,"other":1}'}}), q = await go(c2, '/progress/');
    await q.setInputFiles('#vrme-import', {name: 'b.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify({...file, challenges: [...want, '<b>', 7]}))});
    await q.waitForFunction(k => Object.keys(JSON.parse(localStorage.getItem(k))).length === 3, KEY); eq(Object.keys(JSON.parse(await saved(q))).sort(), [...want, 'other'].sort(), 'merged, junk left out'); await c2.close();
  });
  await check('Back shows what is saved, not the old ticks', async c => {
    const p = await go(c); await box(p, 0).check(); await p.goto(BASE + ES); await box(p, 0).uncheck(); await box(p, 4).check(); await p.goBack(); await p.waitForSelector('.ch-live');
    eq(await p.locator('.ch-list input').evaluateAll(l => l.map((e, i) => e.checked ? i : -1).filter(i => i >= 0)), [4], 'ticked'); ok((await text(p.locator('.ch-n'))).startsWith('1 '), 'counter');
  });
  await check('a full browser: the warning stays until every tick is saved', async c => {
    const p = await go(c); await box(p, 1).check(); await p.evaluate(() => { const set = Storage.prototype.setItem; window.full = true; Storage.prototype.setItem = function (k, v) { if (window.full) throw new DOMException('full', 'QuotaExceededError'); return set.call(this, k, v); }; });
    await box(p, 3).check(); await box(p, 1).uncheck(); ok((await text(p.locator('.ch-msg'))).length > 20, 'warning'); await p.evaluate(() => dispatchEvent(new StorageEvent('storage', {key: 'vr-challenges'})));
    ok(await box(p, 3).isChecked() && (await text(p.locator('.ch-msg'))).length > 20, 'kept after a change in another tab'); await p.evaluate(() => { window.full = false; }); await box(p, 6).check();
    eq([await text(p.locator('.ch-msg')), Object.keys(JSON.parse(await saved(p)))], ['', [await idOf(p, 3), await idOf(p, 6)]], 'all saved');
  });
  await check('a link to a hidden row shows it', async c => {
    const p = await go(c); await box(p, 10).check(); await p.click('[data-show=todo]'); const id = await idOf(p, 10); await p.evaluate(i => { location.hash = 'challenge-' + i; }, id);
    await p.waitForFunction(i => { const r = document.getElementById('challenge-' + i).getBoundingClientRect(); return r.height > 0 && r.top >= -1 && r.top < innerHeight; }, id);
  });
  for (const [url, home, said] of [[EN, '/progress/', /challenges: 2/], [ES, '/es/progreso/', /desafíos(?: nuevos)?: 2/]]) await check('the panel link opens the backup, which counts the ticks ' + home, async c => {
    const p = await go(c, url); await box(p, 2).check(); await box(p, 9).check(); await p.click('#challenge-list .ch-intro a'); await p.waitForFunction(() => { const b = document.getElementById('vrme-export'), r = b && b.getBoundingClientRect(); return r && r.height > 0 && r.top >= 0 && r.bottom <= innerHeight; });
    const [d] = await Promise.all([p.waitForEvent('download'), p.click('#vrme-export')]); ok(said.test(await text(p.locator('#vrme-msg'))), await text(p.locator('#vrme-msg'))); const file = await d.path();
    const c2 = await open({}), q = await go(c2, home); await q.setInputFiles('#vrme-import', {name: 'b.json', mimeType: 'application/json', buffer: fs.readFileSync(file)}); await q.waitForFunction(() => document.getElementById('vrme-msg').textContent); const t = await text(q.locator('#vrme-msg')); ok(said.test(t), t); await c2.close();
  });
  for (const width of [320, 390, 768, 1280]) for (const url of [EN, ES]) await check(`sizes ${width} ${url}`, {width}, async c => {
    const p = await go(c, url); eq(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0, 'wider than the screen');
    const small = await p.locator('.ch button').evaluateAll(l => l.filter(e => e.offsetHeight < 44 || e.offsetWidth < 44).length); eq(small, 0, 'small buttons'); eq(await p.locator('.ch-jump a').evaluateAll(l => l.filter(e => e.getBoundingClientRect().height < 44 || e.getBoundingClientRect().width < 44).length), 0, 'small category links');
    const over = await p.evaluate(() => [...document.querySelectorAll('.ch-list > li')].filter(l => l.querySelector('input').getBoundingClientRect().right > l.querySelector('b').getBoundingClientRect().left).length); eq(over, 0, 'box over the name');
    if (SHOTS) { await box(p, 0).check(); await box(p, 2).check(); await p.locator('#challenge-list').scrollIntoViewIfNeeded(); await p.locator('#challenge-list').evaluate(e => window.scrollBy(0, e.getBoundingClientRect().top - 90)); await p.screenshot({path: `${SHOTS}/ch-${width}-${url === EN ? 'en' : 'es'}.png`}); }
  });
  await browser.close(); server.close(); console.log(JSON.stringify(out));
})();
