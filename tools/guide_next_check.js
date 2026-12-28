/* Dec 27: checks the "Found it? Next one" block (studio/guidenext.py) on the BUILT site in Chromium.
   node tools/guide_next_check.js <built site> [--shots dir] [--all]   -> last line = JSON {name: true | "what went wrong"}
   Served locally with the pages' own security policy. Cloudflare and /e/ never leave this machine (test runs are never
   counted). --shots: one single-spot and one several-spot guide per language, before and after a tap; --all: every guide
   with the block at phone width. */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const SITE = process.argv[2], arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : ''; };
const SHOTS = arg('--shots'), ALL = process.argv.includes('--all'), out = {};
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const KEY = 'vr-map-found', RARE = '/guides/gta-6-rare-car-locations/', JUG = '[data-spot="ocelot-jugular"]';
const HOUSE = '/guides/gta-6-christmas-house/', CASA = '/es/guias/casa-de-navidad-gta-6/', RAROS = '/es/guias/carros-raros-gta-6/';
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
  async function open(o = {}) {   // a fresh browser profile; o.before = saved values, o.width, o.init = code to run first
    const c = await browser.newContext({viewport: {width: o.width || 390, height: 844}, javaScriptEnabled: !o.noJs, serviceWorkers: o.sw ? 'allow' : 'block',
      reducedMotion: 'reduce'});
    c.setDefaultTimeout(6000); c.events = []; c.bad = [];
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => { c.events.push(new URL(r.request().url()).pathname); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html>'}); });
    if (o.noList) await c.route(/\/js\/spots-/, r => r.abort());
    if (o.before) { const p = await c.newPage(); await p.goto(BASE + '/favicon.png'); await p.evaluate(v => { for (const k in v) localStorage.setItem(k, v[k]); }, o.before); await p.close(); }
    if (o.init) await c.addInitScript(o.init);
    c.on('page', p => { p.on('pageerror', e => c.bad.push(e.message)); p.on('console', m => { if (/Content Security|Refused/.test(m.text())) c.bad.push(m.text()); }); });
    return c;
  }
  async function go(c, url, tapList = true) {
    const p = await c.newPage();
    await p.goto(BASE + url);
    if (tapList) { await p.locator('.vrn').scrollIntoViewIfNeeded(); await p.waitForTimeout(150); }
    return p;
  }
  const saved = p => p.evaluate(k => localStorage.getItem(k), KEY);
  const say = p => p.locator('.vrn-say').textContent();
  const pressed = (p, s) => p.locator(s).getAttribute('aria-pressed');
  async function check(name, o, fn) {
    if (arg('--only') && !RegExp(arg('--only')).test(name)) return;
    const c = await open(o);
    try { await fn(c); eq(c.bad, [], 'page errors'); out[name] = true; } catch (e) { out[name] = e.message.slice(0, 400); }
    await c.close();
  }

  await check('one progress with the map and the tracker, old entries kept', {before: {[KEY]: '{"egg-tower":1,"some-old-id":1}'}}, async c => {
    const p = await go(c, RARE);
    ok(await p.locator('.vrn-then').isHidden(), 'a next card before anything on this page is found');
    await p.click(JUG);
    await p.locator('.vrn-go').waitFor();
    eq(JSON.parse(await saved(p)), {'egg-tower': 1, 'some-old-id': 1, 'ocelot-jugular': 1}, 'saved after a tick');
    ok(/^2 of \d+ found on this device$/.test(await p.locator('.vrn-count span').textContent()), 'count line');
    ok(await p.locator('.vrn-first').isHidden(), 'the first-tick line only shows on the first tick ever');
    const t = await go(c, '/progress/', false);
    ok((await t.locator('#vrme-count').textContent()).startsWith('2 / '), 'the tracker counts it');
    const m = await go(c, '/guides/gta-6-map-leonida-places/#ocelot-jugular', false);
    await m.locator('.leaflet-popup .vrok, .leaflet-popup [data-found]').first().waitFor();
    ok(/found/i.test(await m.locator('.leaflet-popup').textContent()), 'the map shows it');
    eq(JSON.parse(await saved(p)), {'egg-tower': 1, 'some-old-id': 1, 'ocelot-jugular': 1}, 'saved after the map and tracker opened');
    await p.click(JUG);
    eq(JSON.parse(await saved(p)), {'egg-tower': 1, 'some-old-id': 1}, 'saved after undo');
    eq(await say(p), 'Unmarked.', 'undo is said');
    ok(await p.locator('.vrn-then').isHidden(), 'the card goes with the last tick');
    eq([...new Set(c.events)].filter(e => /mark|uncomp|next/.test(e)).sort(), ['/e/mark/', '/e/uncompleted/'], 'counted');
  });
  for (const bad of ['{oops', '[1,2]', '5', 'null'])
    await check('unreadable progress is left alone: ' + bad, {before: {[KEY]: bad}}, async c => {
      const p = await go(c, HOUSE);
      ok((await say(p)).startsWith("We couldn't read your saved progress") && await p.locator('.vrn-say').isVisible(), 'the message shows');
      eq(await p.locator('.vrn-b').getAttribute('aria-disabled'), 'true', 'button off');
      eq([await p.locator('.vrn-count a').isVisible(), await p.locator('.vrn-card').isVisible()], [true, false], 'the tracker link the message asks for, no next card');
      await p.locator('.vrn-b').focus();
      await p.keyboard.press('Enter');
      await p.waitForTimeout(100);
      eq(await saved(p), bad, 'saved value');
      eq(await pressed(p, '.vrn-b'), 'false', 'button');
      await p.evaluate(k => { localStorage.setItem(k, '{}'); dispatchEvent(new StorageEvent('storage', {key: k})); }, KEY);
      eq([await say(p), await p.locator('.vrn-b').getAttribute('aria-disabled'), await p.locator('.vrn-then').isHidden()], ['', 'false', true], 'works again once the value is readable');
    });
  await check('breaks between opening and tapping: still left alone', {}, async c => {
    const p = await go(c, HOUSE);
    await p.evaluate(k => localStorage.setItem(k, '{oops'), KEY);
    await p.click('.vrn-b');
    eq(await saved(p), '{oops', 'saved value');
    ok((await say(p)).startsWith("We couldn't read"), 'said');
  });
  const BLOCKED = {
    'full or read-only': () => { Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError'); }; },
    'switched off': () => { Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('no', 'SecurityError'); }}); }};
  for (const k in BLOCKED)
    await check('storage ' + k + ': unticked and said', {init: BLOCKED[k]}, async c => {
      const p = await go(c, CASA);
      await p.click('.vrn-b');
      eq(await pressed(p, '.vrn-b'), 'false', 'button');
      ok((await say(p)).startsWith('Este navegador no está guardando') && await p.locator('.vrn-say').isVisible(), 'said');
      ok(await p.locator('.vrn-then').isHidden(), 'no next card');
    });
  await check('storage we can only write to: nothing is written over', {before: {[KEY]: '{"egg-tower":1}'}}, async c => {
    const p = await go(c, HOUSE);
    await p.evaluate(() => { window.real = Storage.prototype.getItem; Storage.prototype.getItem = () => { throw new DOMException('no', 'SecurityError'); }; });
    await p.click('.vrn-b');
    ok((await say(p)).startsWith("This browser isn't saving"), 'said');
    await p.evaluate(() => { Storage.prototype.getItem = window.real; });
    eq([await saved(p), await pressed(p, '.vrn-b')], ['{"egg-tower":1}', 'false'], 'saved value, button');
  });
  for (const [url, width] of [[HOUSE, 390], [CASA, 390], [CASA, 320], [HOUSE, 1280]])
    await check(`one spot: nothing above the count moves on a tap ${url} ${width}`, {width}, async c => {
      const p = await go(c, url), at = () => p.evaluate(() => ['.vrn-b', '.vrn-one a'].map(s => { const r = document.querySelector(s).getBoundingClientRect();
        return [r.left, r.top, r.width, r.height].map(Math.round); }));
      const was = await at();
      await p.click('.vrn-b'); await p.locator('.vrn-go').waitFor();
      eq(await at(), was, 'button and map link');
    });
  await check('two tabs and the back button agree', {}, async c => {
    const a = await go(c, RARE), b = await go(c, '/guides/gta-6-garage-codes/');
    await a.click('[data-spot="1010-cheetah-garage"]');
    await b.waitForTimeout(200);
    eq(await pressed(b, '[data-spot="1010-cheetah-garage"]'), 'true', 'other tab');
    await a.locator('.vrn-go').click();
    await a.waitForURL(u => !u.href.includes('rare-car'));
    await b.click('[data-spot="1010-cheetah-garage"]');
    await a.goBack();
    await a.waitForTimeout(300);
    eq(await pressed(a, '[data-spot="1010-cheetah-garage"]'), 'false', 'after going back');
  });
  await check('spot list missing: ticking works, a map link instead', {noList: true}, async c => {
    const p = await go(c, HOUSE);
    await p.click('.vrn-b');
    await p.locator('.vrn-pick a').waitFor();
    eq(await p.locator('.vrn-pick a').getAttribute('href'), '/guides/gta-6-map-leonida-places/', 'link');
    eq([await pressed(p, '.vrn-b'), await say(p), await p.locator('.vrn-card').isHidden()], ['true', 'Marked as found.', true], 'state');
  });
  for (const [url, map, me] of [[HOUSE, '/guides/gta-6-map-leonida-places/#christmas-house', '/progress/'], [CASA, '/es/guias/mapa-gta-6/#christmas-house', '/es/progreso/']])
    await check('no JavaScript: two links, no dead button ' + url, {noJs: true}, async c => {
      const p = await go(c, url, false), hrefs = [];
      for (const a of await p.locator('.vrn a:visible').all()) hrefs.push(await a.getAttribute('href'));
      eq(hrefs, [map, me], 'links');
      eq(await p.locator('.vrn button:visible').count(), 0, 'buttons');
    });
  await check('script missing: the same plain line', {}, async c => {
    await c.route(/vr-next\.js/, r => r.abort());
    const p = await go(c, RARE, false);
    eq([await p.locator('.vrn button:visible').count(), await p.locator('.vrn-plain a:visible').count()], [0, 2], 'buttons, links');
  });
  await check('keyboard, focus and one announcement per tap', {}, async c => {
    const p = await go(c, HOUSE);
    await p.evaluate(() => { window.said = []; new MutationObserver(() => { const t = document.querySelector('.vrn-say').textContent; if (t) said.push(t); })
      .observe(document.querySelector('.vrn-say'), {childList: true, characterData: true, subtree: true}); });
    const focus = () => p.evaluate(() => document.activeElement.className);
    await p.locator('.vrn-b').focus();
    await p.keyboard.press('Space');
    await p.locator('.vrn-go').waitFor();
    eq(await focus(), 'vrn-b', 'focus after a tick');
    ok(await p.locator('.vrn-first').isVisible(), 'first tick says where it is saved');
    await p.keyboard.press('Enter'); await p.waitForTimeout(80);
    await p.keyboard.press('Enter'); await p.waitForTimeout(80);
    for (let i = 0; i < 4; i++) await p.keyboard.press('Tab');
    eq(await focus(), 'vrn-more', 'Tab: map link, tracker, Take me there, Another one');
    const names = [await p.locator('.vrn-card .vrn-name').textContent()];
    for (let i = 0; i < 5; i++) { await p.keyboard.press('Enter'); names.push(await p.locator('.vrn-card .vrn-name').textContent()); }
    eq(await focus(), 'vrn-more', 'focus after Another one');
    eq([new Set(names).size, names[5]], [5, names[0]], 'five different spots, then the first again');
    const said = await p.evaluate(() => said);
    eq(said.length, 8, 'announcements for 8 taps: ' + said.join(' | '));
    ok(/^Marked as found\. 1 of \d+\. Next: .+, .+\.$/.test(said[0]) && said[1] === 'Unmarked.', 'words: ' + said.slice(0, 2));
    await p.keyboard.press('Shift+Tab');
    const href = await p.locator('.vrn-go').getAttribute('href');
    await p.keyboard.press('Enter');
    await p.waitForURL(BASE + href);
    eq(c.events.filter(e => e === '/e/next/').length, 1, 'the next count');
  });
  await check("don't count my visits: nothing is counted", {before: {'vr-no-count': '1'}}, async c => {
    const p = await go(c, HOUSE);
    await p.click('.vrn-b'); await p.locator('.vrn-go').waitFor();
    await p.click('.vrn-b'); await p.click('.vrn-b');
    await p.click('.vrn-go');
    await p.waitForURL(u => !u.href.includes('christmas'));
    eq(c.events, [], 'counted');
  });
  await check('chapter and found spots are respected, chapter never written', {before: {'vr-map-chapter': '1'}}, async c => {
    const p = await go(c, HOUSE);
    const rows = JSON.parse(fs.readFileSync(path.join(SITE, 'js/spots-en.json'))).spots;
    await p.evaluate(([k, ids]) => localStorage.setItem(k, JSON.stringify(Object.fromEntries(ids.map(i => [i, 1])))), [KEY, rows.filter(r => !(r[6] > 1) && r[1] !== 'christmas-house').map(r => r[1])]);
    await p.click('.vrn-b');
    await p.locator('.vrn-end').waitFor();
    ok((await say(p)).endsWith("You've found every spot we can suggest."), 'all done is said');
    eq(await p.evaluate(() => localStorage.getItem('vr-map-chapter') + localStorage.getItem('vr-map-saved')), '1null', 'other keys');
  });
  const pages = [...new Set(['guides', 'es/guias'].flatMap(d => fs.readdirSync(path.join(SITE, d)).filter(s => {
    const f = path.join(SITE, d, s, 'index.html'); return fs.existsSync(f) && fs.readFileSync(f, 'utf8').includes('<!--NEXT-->'); }).map(s => `/${d}/${s}/`)))];
  for (const width of [320, 390, 1280])
    await check(`sizes at ${width} px on ${pages.length} guides`, {width}, async c => {
      ok(pages.length, 'no guide has the block');
      const p = await c.newPage(), bad = [];
      for (const url of pages) {
        await p.goto(BASE + url);
        const shift = () => p.evaluate(() => new Promise(go => { let s = 0; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) s += e.value; }))
          .observe({type: 'layout-shift', buffered: true}); setTimeout(() => go(s), 60); }));
        const cls = await shift();
        await p.locator('.vrn-b').first().scrollIntoViewIfNeeded();
        await p.locator('.vrn-b').first().click();
        await p.locator('.vrn-go').waitFor();
        const small = await p.evaluate(() => [...document.querySelectorAll('.vrn a, .vrn button')].filter(e => e.offsetParent && getComputedStyle(e).visibility !== 'hidden')
          .map(e => [e.className || e.textContent, e.getBoundingClientRect()]).filter(([, r]) => r.height < 44 || r.width < 44).map(([n, r]) => `${n} ${r.width}x${r.height}`));
        const wide = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        if (cls > 0.02 || small.length || wide > 0) bad.push(`${url} shift ${cls.toFixed(3)} small ${small} wider ${wide}`);
        if (ALL && SHOTS && width === 390) await p.locator('.vrn').screenshot({path: path.join(SHOTS, 'all-' + url.split('/').at(-2) + '.png')});
        await p.evaluate(() => localStorage.clear());
      }
      eq(bad, [], 'pages');
    });
  // Dec 27 review: the one page with both the map and this block. A tap in one shows in the other, a button does what it
  // says, and one page view still counts each action once.
  await check('two tools on one page: the map and the block agree', {width: 1280}, async c => {
    const p = await c.newPage(); await p.goto(BASE + '/es/guias/secretos-gta-6/');
    const id = await p.locator('.vrn-b').first().getAttribute('data-spot'), b = p.locator(`.vrn-b[data-spot="${id}"]`), pin = p.locator(`.leaflet-popup [data-found="${id}"]`);
    const open = async () => { await p.evaluate(() => { location.hash = ''; }); await p.evaluate(h => { location.hash = h; }, id); await pin.waitFor(); };
    await open(); await pin.evaluate(e => e.click());
    eq(await b.getAttribute('aria-pressed'), 'true', 'the block after a mark in the map');
    ok(/1\/\d+/.test(await p.locator('.vrlegend .vrcount').textContent()), 'the map counts it');
    await b.click(); eq(JSON.parse(await saved(p)), {}, 'saved after the block takes it off');
    ok(/0\/\d+/.test(await p.locator('.vrlegend .vrcount').textContent()), 'the map hears the block');
    await b.click(); eq(Object.keys(JSON.parse(await saved(p))), [id], 'saved after marking in the block');
    await open(); await pin.evaluate(e => e.click()); eq(await b.getAttribute('aria-pressed'), 'false', 'the block after the map takes it off');
    await p.waitForTimeout(200);
    eq(c.events.filter(e => /mark|uncomp/.test(e)).sort(), ['/e/mark/', '/e/uncompleted/'], 'counted once each');
  });
  await check('one spot marked elsewhere: a button does what it says', {}, async c => {
    const p = await go(c, HOUSE), id = await p.locator('.vrn-b').getAttribute('data-spot');
    await p.evaluate(([k, i]) => localStorage.setItem(k, JSON.stringify({[i]: 1})), [KEY, id]);   // saved, the page was not told
    await p.click('.vrn-b'); eq(Object.keys(JSON.parse(await saved(p))), [id], '"Mark as found" never unmarks');
  });
  await check('offline after a visit with a tap', {sw: true}, async c => {
    const p = await go(c, HOUSE);
    await p.evaluate(() => navigator.serviceWorker.ready); await p.waitForTimeout(300);
    await p.reload(); await p.locator('.vrn').scrollIntoViewIfNeeded(); await p.waitForTimeout(300);
    await p.click('.vrn-b'); await p.locator('.vrn-go').waitFor(); await p.waitForTimeout(300);
    await c.setOffline(true); server.closeAllConnections();
    await p.reload();
    eq(await pressed(p, '.vrn-b'), 'true', 'tick kept');
    await p.click('.vrn-b'); await p.click('.vrn-b');
    await p.locator('.vrn-go').waitFor();
    ok(/Next: /.test(await p.locator('.vrn-card .vrn-name').textContent()), 'next spot offline');
  });
  if (SHOTS) for (const [name, url, spot] of [['single-en', HOUSE], ['single-es', CASA], ['many-en', RARE, JUG], ['many-es', RAROS, JUG]])
    for (const width of [390, 1280]) {
      const c = await open({width}), p = await go(c, url);
      const shot = s => p.locator('.vrn').screenshot({path: path.join(SHOTS, `${name}-${width}-${s}.png`)});
      await shot('before');
      await p.click(spot || '.vrn-b'); await p.locator('.vrn-go').waitFor(); await p.waitForTimeout(100);
      await shot('after');
      if (width === 390) await p.screenshot({path: path.join(SHOTS, `${name}-screen.png`)});
      await c.close();
    }
  await browser.close(); server.closeAllConnections(); server.close();
  console.log(JSON.stringify(out));
  process.exit(Object.values(out).every(v => v === true) ? 0 : 1);
})().catch(e => { console.error(e.message); process.exit(3); });
