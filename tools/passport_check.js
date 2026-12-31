/* Dec 28: checks the Leonida Passport (studio/passport.py) on the BUILT site in Chromium, together with the tracker and
   the map it reads from.
   node tools/passport_check.js <built site> [--shots dir] [--only regex] [--day 2027-01-02]   -> last line = JSON {name: true | "what went wrong"}
   Served locally with the pages' own security policy. Cloudflare and /e/ never leave this machine. */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const SITE = process.argv[2], arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : ''; };
const SHOTS = arg('--shots'), out = {}, EN = '/progress/', ES = '/es/progreso/', MAP = '/guides/gta-6-map-leonida-places/';
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const server = http.createServer((q, r) => {
  let f = path.join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'no-cache'});
  r.end(fs.readFileSync(f));
});
const eq = (a, b, what) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(`${what}: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`); };
const ok = (v, what) => { if (!v) throw Error(what); };
const FOUND = 'vr-map-found', OWN = 'vr-passport', SHOPS = ['flip-flop-house-shoe-store', 'chucks-tackle-shot-first-mask', 'the-inked-mermaid-tattoo-shop'];
const J = JSON.stringify, FULL = () => { Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); }; };
const BLOCKED = () => { Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('blocked', 'SecurityError'); }}); };

(async () => {
  await new Promise(go => server.listen(0, '127.0.0.1', go));
  const BASE = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch();
  async function open(o = {}) {   // a fresh browser profile; o.before = saved values, o.init = code to run first
    const c = await browser.newContext({viewport: {width: o.width || 390, height: o.height || 844}, javaScriptEnabled: !o.noJs, deviceScaleFactor: SHOTS ? 2 : 1,
      serviceWorkers: o.sw ? 'allow' : 'block', reducedMotion: o.motion ? 'no-preference' : 'reduce'});
    c.setDefaultTimeout(6000); c.events = []; c.bad = [];
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => { c.events.push(new URL(r.request().url()).pathname); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html>'}); });
    if (o.before) { const p = await c.newPage(); await p.goto(BASE + '/favicon.png'); await p.evaluate(v => { for (const k in v) localStorage.setItem(k, v[k]); }, o.before); await p.close(); }
    if (o.init) await c.addInitScript(o.init);
    if (arg('--day')) await c.clock.setFixedTime(new Date(arg('--day') + 'T17:00:00Z'));   // another "Today's spot"
    c.on('page', p => { p.on('pageerror', e => c.bad.push(e.message)); p.on('console', m => { if (/Content Security|Refused/.test(m.text())) c.bad.push(m.text()); }); });
    return c;
  }
  const go = async (c, url) => { const p = await c.newPage(); await p.goto(BASE + url); return p; };
  const on = p => p.$$eval('.vpp-st.vpp-on', e => e.map(x => x.dataset.id));
  const say = async p => { await p.waitForTimeout(150); return p.locator('.vpp-say').textContent(); };
  // What marking today's spot must earn, from the page's lists (Dec 31: 58 spots and 2 stamps were typed here; five new
  // pins and a day whose spot is also a night secret, the UFO, broke the check while the page was right).
  const today = p => p.evaluate(() => {
    const D = JSON.parse(document.querySelector('.vpp-data').textContent), id = document.querySelector('#vrme-today .vrme-mark').dataset.id;
    return {count: '1 / ' + D.spots.length, stamps: 2 + (D.secrets.some(s => s[1] === id) ? 1 : 0)}; });   // first find, first of its kind, first night secret
  const get = (p, k) => p.evaluate(x => localStorage.getItem(x), k);
  const shot = async (p, n) => { if (SHOTS) await p.locator('#passport').screenshot({path: path.join(SHOTS, n + '.png')}); };
  async function check(name, o, fn) {
    if (arg('--only') && !RegExp(arg('--only')).test(name)) return;
    const c = await open(o);
    try { await fn(c); eq(c.bad, [], 'page errors'); out[name] = true; } catch (e) { out[name] = e.message.slice(0, 1200); }
    await c.close();
  }

  for (const [url, lang, first, count, w, h] of [[EN, 'en', 'Tourist', '0 of 28 stamps', 390, 844], [ES, 'es', 'Turista', '0 de 28 sellos', 390, 844],
    [ES, 'es', 'Turista', '0 de 28 sellos', 320, 640], [EN, 'en', 'Tourist', '0 of 28 stamps', 800, 304], [ES, 'es', 'Turista', '0 de 28 sellos', 1280, 900]]) {
    await check(`sizes ${lang} ${w}: new visitor, short list, targets, contrast`, {width: w, height: h}, async c => {
      const p = await go(c, url);
      eq([await p.textContent('.vpp-lvname'), await p.textContent('.vpp-count')], [first, count], 'level and count');
      eq([await p.locator('.vpp-st:visible').count(), await say(p)], [6, ''], 'stamps shown, nothing announced');
      ok((await p.getAttribute('.vpp-next a', 'href')) === (lang === 'en' ? MAP : '/es/guias/mapa-gta-6/'), 'first step goes to the map');
      ok((await p.locator('#passport').boundingBox()).height < (w < 360 ? 1000 : 900), 'the passport pushes the tracker away');
      const look = () => p.evaluate(() => {
        const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
        const rgb = s => s.match(/[\d.]+/g).map(Number), bad = [];
        document.querySelectorAll('#passport h2,#passport p,#passport span,#passport a,#passport button,#passport b').forEach(e => {
          if (!e.offsetParent || !e.textContent.trim()) return;
          // see-through backgrounds are laid over what is behind them, as the eye sees them (Dec 28: the 12% cyan under a pointer was read as solid cyan)
          let o = 1, bg = null; const over = []; for (let n = e; n; n = n.parentElement) { o *= +getComputedStyle(n).opacity; const b = rgb(getComputedStyle(n).backgroundColor), a = b[3] === undefined ? 1 : b[3]; if (!bg && a === 1) bg = b.slice(0, 3); else if (!bg && a > 0) over.unshift(b); }
          bg = over.reduce((under, b) => under.map((x, i) => b[i] * b[3] + x * (1 - b[3])), bg || [255, 255, 255]);
          if (e.closest('.vpp-on')) bg = [66, 22, 57];   // the lightest part of an earned stamp
          const f = rgb(getComputedStyle(e).color).slice(0, 3).map((x, i) => x * o + bg[i] * (1 - o)), a = lum(f), b = lum(bg), r = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
          if (r < 4.5) bad.push([e.className, +r.toFixed(2)]);
        });
        document.querySelectorAll('#passport a,#passport button').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.height < 44 || r.width < 44)) bad.push([e.className || 'a', r.height]); });
        document.querySelectorAll('#passport .vpp-name').forEach(e => { if (e.offsetParent && e.scrollWidth > e.parentElement.clientWidth) bad.push([e.textContent, 'cut off']); });
        if (document.documentElement.scrollWidth > innerWidth) bad.push(['sideways scroll', document.documentElement.scrollWidth]);
        return bad;
      });
      eq(await look(), [], 'contrast, 44 px and width');
      await shot(p, `${lang}-${w}-new`);
      await p.evaluate(s => { localStorage.setItem('vr-map-found', JSON.stringify(s)); localStorage.setItem('vr-cheat-fav', '{"urdluldr":1}'); localStorage.setItem('vr-night-clock', '{"v":1,"g":300,"r":1,"p":0}'); }, SHOPS);
      await p.reload(); await p.click('.vpp-all');
      eq([await p.locator('.vpp-st:visible').count(), await p.getAttribute('.vpp-all', 'aria-expanded')], [28, 'true'], 'whole passport open');
      eq(await look(), [], 'contrast, 44 px and width, open');
      await p.hover('.vpp-all'); ok(await p.evaluate(() => getComputedStyle(document.querySelector('.vpp-all')).backgroundColor !== 'rgba(0, 0, 0, 0)'), 'no answer to a pointer');
      eq(await look(), [], 'contrast, 44 px and width, under a pointer');
      await shot(p, `${lang}-${w}-all`); await p.click('.vpp-all'); await shot(p, `${lang}-${w}-some`);
    });
  }

  const BEFORE = {[FOUND]: J(SHOPS.slice(0, 2)), 'vr-cheat-fav': '{"urdluldr":1}', 'vr-night-clock': '{"v":1,"g":300,"r":1,"p":0}'};
  await check('first visit: stamps for earlier progress, silently, other entries untouched', {before: BEFORE}, async c => {
    const p = await go(c, EN);
    eq(await on(p), ['map-first', 'cat-shops-1', 'cheat-first', 'night-clock'], 'stamps');
    eq([await say(p), await p.locator('.vpp-new').count()], ['', 0], 'no fanfare');
    eq(JSON.parse(await get(p, OWN)), {off: false, seen: ['map-first', 'cat-shops-1', 'cheat-first', 'night-clock']}, 'own note');
    for (const k in BEFORE) eq(await get(p, k), BEFORE[k], k);
    eq(c.events, [], 'nothing counted');
  });
  await check('a mark on this page counts at once, once', {}, async c => {
    const p = await go(c, EN);
    const id = await p.getAttribute('#vrme-today .vrme-mark', 'data-id'), t = await today(p);
    await p.click('#vrme-today .vrme-mark');
    eq([(await on(p)).length, await p.textContent('#vrme-count')], [t.stamps, t.count], 'stamps and tracker');
    ok(new RegExp(`^${t.stamps} stamps earned: .+ and ${t.stamps - 1} more$`).test(await say(p)), 'announced: ' + await say(p));
    await p.click('.vrme-own >> nth=0');
    eq([(await on(p)).includes('veh-first'), await say(p)], [true, 'Stamp earned: First ride logged'], 'vehicle');
    ok(await p.evaluate(() => document.activeElement.className === 'vrme-own'), 'focus stays on the button');
    await p.evaluate(i => { const b = document.createElement('button'); b.className = 'vrme-mark'; b.id = 'again'; b.dataset.id = i; b.setAttribute('aria-pressed', 'true'); document.getElementById('vr-me').appendChild(b); }, id);
    await p.click('#again'); eq((await on(p)).length, 1, 'unmarked'); const t2 = await today(p);
    await p.click(`#vrme-today .vrme-mark`);
    eq([(await on(p)).length, await say(p)], [t2.stamps + 1, 'Stamp earned: First ride logged'], 'not announced twice');
    await p.reload(); eq([await say(p), await p.locator('.vpp-new').count()], ['', 0], 'nothing again on the next visit');
  });
  await check('backup: the stamps come back silently on another device', {}, async c => {
    const p = await go(c, ES);
    await p.setInputFiles('#vrme-import', {name: 'b.json', mimeType: 'application/json', buffer: Buffer.from(J({app: 'vicereplay-progress', v: 2, found: SHOPS, saved: [], chapter: 2, vehicles: []}))});
    await p.waitForFunction(() => document.querySelectorAll('.vpp-on').length === 3);
    eq([await say(p), JSON.parse(await get(p, OWN)).seen.length], ['', 3], 'silent, remembered');
    await p.reload(); eq(await say(p), '', 'next visit');
  });
  await check('map reset: the spot stamps leave and can be earned again; the rest stays', {before: {[FOUND]: J({[SHOPS[0]]: 1}), 'vr-cheat-fav': '{"urdluldr":1}',
    [OWN]: '{"off":false,"seen":["map-first","cat-shops-1","cheat-first"],"later":7}'}}, async c => {
    const m = await go(c, MAP); m.on('dialog', d => d.accept());
    await m.waitForSelector('[data-reset]', {state: 'attached'}); await m.evaluate(() => document.querySelector('[data-reset]').click());
    eq(await get(m, FOUND), '{}', 'map reset');
    await m.goto(BASE + EN);
    eq([await on(m), await say(m)], [['cheat-first'], ''], 'after the reset');
    const t = await today(m); await m.click('#vrme-today .vrme-mark');
    ok((await say(m)).startsWith(`${t.stamps} stamps earned`), 'earned again');
    ok(JSON.parse(await get(m, OWN)).later === 7, 'unknown fields in our own note are kept');
  });
  await check('back from the map: its new marks count', {}, async c => {
    const p = await go(c, EN);
    await p.evaluate(s => { localStorage.setItem('vr-map-found', JSON.stringify({[s]: 1})); dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true})); }, SHOPS[0]);
    eq((await on(p)).length, 2, 'stamps'); ok(await say(p), 'announced');
  });
  await check('two tabs agree and announce', {}, async c => {
    const a = await go(c, EN), b = await go(c, ES);
    const t = await today(a); await a.click('#vrme-today .vrme-mark'); await b.waitForFunction(n => document.querySelectorAll('.vpp-on').length === n, t.stamps);
    await b.click('.vpp-off'); await a.waitForFunction(() => document.querySelector('.vpp-body').hidden);
  });
  await check('old pin names count under the new ones', {before: {[FOUND]: '["egg-old","egg-tower"]'}}, async c => {
    await c.route(BASE + EN, async r => {   // no pin has an old name today, so this page gives one an old name
      const a = await r.fetch(), t = (await a.text()).replace('["egg-tower","eggs",0,[]]', '["egg-tower","eggs",0,["egg-old"]]'); ok(t.includes('egg-old'), 'the spot list changed'); return r.fulfill({response: a, body: t}); });
    const p = await go(c, EN);
    eq([(await on(p)).length, await p.textContent('.vpp-st[data-id="map-10"] .vpp-num')], [2, '1 / 10'], 'one spot, counted once');
  });
  await check('chapter: a stamp that needs later chapters is never suggested', {before: {'vr-map-chapter': '1'}}, async c => {
    const p = await go(c, EN);
    const r = await p.evaluate(() => {   // everything open in chapter 1 is found: nothing left in the map's lists can be finished
      const D = JSON.parse(document.querySelector('.vpp-data').textContent), o = {}; D.spots.forEach(s => { if (!(s[2] > 1)) o[s[0]] = 1; });
      localStorage.setItem('vr-map-found', JSON.stringify(o)); return D.spots.filter(s => s[2] > 1).length; });
    ok(r > 0, 'no later spots to test with'); await p.reload();
    ok(!/map-leonida/.test(await p.getAttribute('.vpp-next a', 'href')), 'suggests ' + await p.textContent('.vpp-next'));
  });

  await check('the other tools: what they really save earns its stamp', {before: {[OWN]: '{"off":false,"seen":[]}'}}, async c => {
    const p = await go(c, '/guides/gta-6-cheats/');
    await p.locator('button[class*="fav"],button[class*="star"]').first().click(); ok(await get(p, 'vr-cheat-fav'), 'no cheat saved');
    await p.goto(BASE + '/night/'); await p.locator('#nc-dial').focus(); await p.keyboard.press('ArrowRight');
    await p.locator('.nc-mark:visible').first().click();
    if (!await get(p, 'vr-night-clock')) await p.locator('#nc button:visible', {hasText: /start|set/i}).first().click();
    await p.goto(BASE + '/es/guias/' + fs.readdirSync(path.join(SITE, 'es/guias')).find(d => /barco-fantasma/.test(d)) + '/');
    const n = await p.locator('main li input[type=checkbox]:visible').count(); for (let i = 0; i < n; i++) await p.locator('main li input[type=checkbox]:visible').nth(i).check();
    await p.goto(BASE + EN);
    const got = await on(p); for (const id of ['cheat-first', 'night-clock', 'night-secret-1', 'night-steps']) ok(got.includes(id), id + ' missing: ' + got + ' / ' + await get(p, 'vr-night-steps'));
    await p.evaluate(() => localStorage.setItem('vr-night-steps', '{}')); await p.reload(); ok((await on(p)).includes('night-steps'), 'starting a guide over takes the stamp away');
  });

  await check('damaged entries: kept as they are, copied once, said plainly', {before: {[FOUND]: '{broken', 'vr-night-steps': '5'}}, async c => {
    const p = await go(c, EN);
    eq([await get(p, FOUND), await get(p, FOUND + '-unreadable')], ['{broken', J('{broken')], 'text and copy');
    ok(await p.isVisible('.vpp-unread'), 'said'); eq(await p.textContent('.vpp-st[data-id="map-first"] .vpp-num'), 'Paused', 'stamp');
    await p.reload(); eq(await get(p, FOUND), '{broken', 'still there');
  });
  await check('damaged own note: copied once, then hide works again', {before: {[OWN]: '{oops', 'vr-cheat-fav': '{"urdluldr":1}'}}, async c => {
    const p = await go(c, EN);
    eq([await get(p, OWN + '-unreadable'), await say(p), JSON.parse(await get(p, OWN)).seen], [J('{oops'), '', ['cheat-first']], 'copy, silence, new note');
    await p.click('.vpp-off'); await p.reload(); ok(await p.isHidden('.vpp-body'), 'hide is remembered');
  });
  for (const [what, init] of [['full', FULL], ['blocked', BLOCKED]])
    await check(`storage ${what}: agrees with the tracker, celebrates nothing, hide holds for the visit`, {init}, async c => {
      const p = await go(c, EN), t = await today(p);
      await p.click('#vrme-today .vrme-mark');
      eq([await p.textContent('#vrme-count'), (await on(p)).length], [t.count, t.stamps], 'tracker and stamps');
      eq([await say(p), await p.locator('.vpp-new').count()], ['', 0], 'no fanfare');
      await p.click('.vpp-off'); await p.click('#vrme-today .vrme-mark'); ok(await p.isHidden('.vpp-body'), 'stays hidden');
      await p.click('.vpp-off'); ok(await p.isVisible('.vpp-body'), 'shown again');
    });

  await check('keyboard: open the list, hide, show; earned while hidden is not announced later', {}, async c => {
    const p = await go(c, EN);
    await p.focus('.vpp-next a'); await p.keyboard.press('Tab'); await p.keyboard.press('Enter');
    eq(await p.locator('.vpp-st:visible').count(), 28, 'open');
    await p.keyboard.press('Tab'); await p.keyboard.press('Space');
    eq([await p.isHidden('.vpp-body'), await p.isHidden('.vpp-all'), await p.isVisible('.vpp-hid'), await p.evaluate(() => document.activeElement.textContent)], [true, true, true, 'Show stamps'], 'hidden');
    await p.reload(); ok(await p.isHidden('.vpp-body'), 'remembered');
    const t = await today(p); await p.click('#vrme-today .vrme-mark'); await p.click('.vpp-off');
    eq([(await on(p)).length, await say(p)], [t.stamps, ''], 'shown quietly'); await p.reload(); eq(await say(p), '', 'and next time');
    eq(await p.locator('.vpp-off').getAttribute('aria-pressed'), null, 'one state only: the words change');
  });
  const NEW = {'vr-cheat-fav': '{"urdluldr":1}', [OWN]: '{"off":false,"seen":[]}'}, anim = p => p.$eval('.vpp-st[data-id="cheat-first"] .vpp-ic', e => getComputedStyle(e).animationName);
  await check('motion: the stamp drops when it is on the screen', {before: NEW, motion: true}, async c => {
    const p = await go(c, EN); await p.waitForTimeout(200);
    eq(await p.locator('.vpp-new').count(), 0, 'played below the screen');
    await p.locator('.vpp-grid').scrollIntoViewIfNeeded(); await p.waitForSelector('.vpp-new'); eq(await anim(p), 'vpp-stamp', 'animation');
  });
  await check('motion: none with reduced motion', {before: NEW}, async c => {
    const p = await go(c, EN); await p.locator('.vpp-grid').scrollIntoViewIfNeeded(); await p.waitForSelector('.vpp-new'); eq(await anim(p), 'none', 'animation');
  });
  await check('without JavaScript the section is not there', {noJs: true}, async c => { const p = await go(c, EN); ok(await p.isHidden('#passport'), 'visible'); });
  await check('offline: the page and its stamps open from the copy', {sw: true}, async c => {
    const p = await go(c, EN); await p.evaluate(() => navigator.serviceWorker.ready); await p.reload(); await p.waitForTimeout(800);
    await c.setOffline(true); await p.reload(); eq(await p.locator('.vpp-st:visible').count(), 6, 'stamps offline');
  });

  await browser.close(); server.close();
  for (const k in out) console.log(out[k] === true ? 'ok   ' : 'FAIL ', k, out[k] === true ? '' : out[k]);
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e.message); process.exit(/Executable|browserType/.test(e.message) ? 3 : 1); });
