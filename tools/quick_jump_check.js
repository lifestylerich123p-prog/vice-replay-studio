/* Dec 28: checks Quick jump (studio/quickjump.py), the search in every page's menu, on the BUILT site in Chromium.
   node tools/quick_jump_check.js <built site> [--only regexp]   -> last line = JSON {name: true | "what went wrong"}
   Served locally with the pages' own security policy. Cloudflare and /e/ never leave this machine. */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const SITE = process.argv[2], arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : ''; }, out = {};
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const server = http.createServer((q, r) => {
  let f = path.join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (server.down) return q.socket.destroy();   // no connection at all, for the page and for its background worker
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'no-cache'});
  r.end(fs.readFileSync(f));
});
const eq = (a, b, what) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(`${what}: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`); };
const ok = (v, what) => { if (!v) throw Error(what); };
const EN = '/guides/gta-6-ghost-ship/', ES = '/es/guias/barco-fantasma-gta-6/', MAP = '/guides/gta-6-map-leonida-places/', CHEATS = '/guides/gta-6-cheats/';
const ASK = {en: ['crab', 'cheats', 'cheat codes', 'garage', 'cars', 'where is the ghost ship', 'how much space', 'jugular', 'stroe', 'peluqueria', 'money', 'zzzz', 'gta 6', 'ps5 pro'],
  es: ['cangrejo', 'trucos', 'cochera', 'garaje', 'carro', 'coche', 'cuánto pesa', 'cuanto pesa', 'peluquería', 'cangreho', 'dinero', 'zzzz', 'gta 6', 'tienda de zapatos']};

(async () => {
  await new Promise(go => server.listen(0, '127.0.0.1', go));
  const BASE = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch();
  async function start(o = {}) {   // a fresh browser profile
    const c = await browser.newContext({viewport: {width: o.width || 1280, height: 800}, isMobile: !!o.touch, hasTouch: !!o.touch, javaScriptEnabled: !o.noJs,
      serviceWorkers: o.sw ? 'allow' : 'block', reducedMotion: 'reduce'});
    c.setDefaultTimeout(6000); c.bad = []; c.asked = [];
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => { c.asked.push(new URL(r.request().url()).pathname); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html>'}); });
    if (o.broken) await c.route(/\/js\/search-/, r => c.fixed ? r.continue() : r.fulfill({status: 503, body: ''}));
    c.on('page', p => { p.on('pageerror', e => c.bad.push(e.message)); p.on('console', m => { if (/Content Security|Refused/.test(m.text())) c.bad.push(m.text()); });
      p.on('request', r => { if (/\/js\/search-/.test(r.url())) c.asked.push(new URL(r.url()).pathname); }); });
    return c;
  }
  const go = async (c, url) => { const p = await c.newPage(); await p.goto(BASE + url); return p; };
  const shown = p => p.evaluate(() => !!document.querySelector('.vrj-d[open]'));
  const say = p => p.locator('.vrj-say').textContent();
  const at = p => p.evaluate(() => { const a = document.activeElement; return a.className || a.tagName; });
  const here = p => p.evaluate(() => location.pathname + location.hash);
  async function type(p, q) {   // types and waits until the box has answered
    await p.fill('.vrj-d input', q);
    await p.waitForTimeout(200);
    await until(p, () => !/…$/.test(document.querySelector('.vrj-say').textContent));
  }
  // Waits for the right end state (up to 5 s) instead of a fixed pause, which a busy machine outlasts; a wrong end state still fails
  async function soon(read, want, what) { let v; for (let t = 0; t < 50; t++) { v = await read(); if (JSON.stringify(v) === JSON.stringify(want)) return; await new Promise(go => setTimeout(go, 100)); } eq(v, want, what); }
  // Asks again from out here: Playwright 1.49's own wait needs eval in the page, which our security policy rightly blocks
  async function until(p, fn, what) { for (let t = 0; t < 60; t++) { if (await p.evaluate(fn).catch(() => false)) return; await new Promise(go => setTimeout(go, 100)); } throw Error('never: ' + (what || fn)); }
  const hits = p => p.locator('.vrj-list a').evaluateAll(as => as.map(a => a.getAttribute('href')));
  async function check(name, o, fn) {
    if (arg('--only') && !RegExp(arg('--only')).test(name)) return;
    const c = await start(o);
    try { await fn(c); eq(c.bad, [], 'page errors'); out[name] = true; } catch (e) { out[name] = e.message.slice(0, 1400); }
    server.down = false; await c.close();
  }

  for (const [lang, url, n] of [['en', EN, 6], ['es', ES, 6]])
    await check('open: nothing loads before, quick links and the list after ' + lang, {}, async c => {
      const p = await go(c, url);
      await p.waitForTimeout(300);
      eq(c.asked, [], 'before the tap');
      await p.click('.vrj');
      await soon(async () => [await shown(p), await at(p)], [true, 'INPUT'], 'open, typing goes in the box');
      await soon(() => c.asked, [`/js/search-${lang}.json`], 'after the tap'); await p.waitForTimeout(200);
      eq(c.asked, [`/js/search-${lang}.json`], 'only that');
      const h = await hits(p);
      ok(h.length >= n - 1 && h.every(u => fs.existsSync(path.join(SITE, u, 'index.html'))), 'quick links ' + h);
      eq(h.every(u => u.startsWith('/es/') === (lang === 'es')), true, 'language');
      eq(await say(p), '', 'nothing to say yet');
    });
  for (const lang of ['en', 'es'])
    await check('same results as the home search ' + lang, {}, async c => {
      const home = await go(c, lang === 'en' ? '/' : '/es/'), p = await go(c, lang === 'en' ? EN : ES);
      await p.click('.vrj');
      for (const q of ASK[lang]) {
        await home.fill('#vs', ''); await home.waitForTimeout(150); await home.fill('#vs', q); await home.waitForTimeout(300);
        const first = () => home.locator('#vs-out a').evaluateAll(as => as.map(x => x.getAttribute('href') + ' ' + x.querySelector('b').textContent + ' ' + (x.querySelector('.vs-a') || {textContent: ''}).textContent));
        await type(p, q);
        const second = () => p.locator('.vrj-list h2 ~ ul a').evaluateAll(as => as.map(x => x.getAttribute('href') + ' ' + x.querySelector('b').textContent + ' ' + (x.querySelector('span') || {textContent: ''}).textContent));
        const none = q === 'zzzz' || q === 'gta 6'; let a, b;
        for (let t = 0; t < 50; t++) { a = await first(); b = await second(); if ((a.length > 0) !== none && String(a.slice().sort()) === String(b.slice().sort())) break; await p.waitForTimeout(100); }
        eq(b.slice().sort(), a.slice().sort(), q);
        eq(b[0], a[0], 'first for ' + q);
        const n = a.length;
        if (none) eq(n, 0, q); else ok(n > 0, 'nothing for ' + q);
        const s = await say(p);
        if (n) ok(n === 12 ? /12/.test(s) : s.startsWith(n + ' '), `${q}: "${s}" with ${n} results`);
      }
    });
  await check('keys open it: / and Ctrl+K, and say so to a mouse and keyboard', {}, async c => {
    const p = await go(c, EN);
    for (const k of ['/', 'Control+k', 'Meta+k']) {
      await p.keyboard.press(k);
      await soon(async () => [k, await shown(p), await p.inputValue('.vrj-d input')], [k, true, ''], 'opened');
      await p.keyboard.press('Escape');
      await soon(async () => [k, await shown(p), await at(p)], [k, false, 'vrj'], 'closed, focus on the button');
      await soon(() => p.evaluate(() => !(history.state && history.state.vrj)), true, 'the box has left the history');   // closing goes one step back; a busy machine takes a moment
    }
    ok(await p.getAttribute('.vrj', 'aria-keyshortcuts') && /\//.test(await p.getAttribute('.vrj', 'title')), 'shortcut on the button');
    await p.keyboard.press(' ');
    await soon(async () => [await shown(p), await p.locator('.vrj-tip').isVisible()], [true, true], 'space on the button opens it; the hint shows');
  });
  await check('keys: the home page has them too', {}, async c => {
    const p = await go(c, '/');
    eq(await p.locator('main .vrj').count(), 0, 'no second button beside the search box');   // the header has one (studio/skin/menu.py)
    await p.keyboard.press('/'); ok(await shown(p), 'open');
    await p.keyboard.press('Escape'); await p.waitForTimeout(80); await p.focus('#vs'); await p.keyboard.type('a/b');
    eq([await shown(p), await p.inputValue('#vs')], [false, 'a/b'], 'typing in the home search');
  });
  await check('keys stay with a field, the map, the cheat finder and the dial', {}, async c => {
    const quiet = async (p, what) => { for (const k of ['/', 'Control+k']) { await p.keyboard.press(k); eq(await shown(p), false, what + ' ' + k); } };
    let p = await go(c, '/guides/');
    await p.focus('#q'); await quiet(p, 'guide search'); eq(await p.inputValue('#q'), '/', 'the letter goes in the field');
    p = await go(c, MAP); await p.locator('#vrmap .leaflet-marker-icon').first().waitFor();
    await p.focus('#vrmap .leaflet-marker-icon'); await quiet(p, 'map pin');
    await p.evaluate(() => { document.activeElement.blur(); document.querySelector('#vrmap').classList.add('vrfull'); }); await quiet(p, 'map on the full screen');
    p = await go(c, CHEATS); await p.locator('.ct-live, .ct').first().waitFor();
    await p.focus('.ct input'); await quiet(p, 'cheat search'); await p.focus('.ct-find [data-k]'); await quiet(p, 'cheat arrows');
    await p.evaluate(() => { document.activeElement.blur(); const d = document.createElement('dialog'); document.body.appendChild(d); d.showModal(); }); await quiet(p, 'another box is open');
    p = await go(c, '/night/'); await p.focus('input[type=range]'); await quiet(p, 'night dial');
  });
  await check('arrows, Enter and the count', {}, async c => {
    const p = await go(c, EN), row = () => p.evaluate(() => [].indexOf.call(document.querySelectorAll('.vrj-list a'), document.activeElement));
    await p.click('.vrj'); await type(p, 'ghost ship');
    eq(await p.locator('.vrj-say').getAttribute('role'), 'status', 'said out loud');
    const h = await hits(p); ok(h.length > 3, 'results');
    await p.keyboard.press('ArrowDown'); await soon(row, 0, 'down'); await p.keyboard.press('ArrowDown'); await soon(row, 1, 'down again');
    await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowUp'); await soon(() => at(p), 'INPUT', 'up, back in the box');
    await p.keyboard.press('ArrowDown'); await p.keyboard.type('s'); eq(await p.inputValue('.vrj-d input'), 'ghost ships', 'typing on goes in the box');
    await p.evaluate(() => document.querySelector('.vrj-d input').dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowDown', bubbles: true, cancelable: true}))); await p.waitForTimeout(400); eq(await row(), 0, 'down right after typing: still on the first result once the new list stands');
    for (let i = 0; i < 30; i++) await p.keyboard.press('ArrowDown');
    ok(await row() === (await hits(p)).length - 1, 'stops at the last');
    await p.focus('.vrj-d input'); await type(p, ''); eq((await hits(p)).length >= 5, true, 'empty box: the quick links');
    await p.keyboard.press('Enter'); await p.waitForTimeout(150); eq(await shown(p), true, 'Enter in an empty box opens nothing');
    await p.fill('.vrj-d input', 'cheats'); await p.keyboard.press('Enter');   // faster than the list
    await p.waitForURL('**' + CHEATS);
  });
  await check('Back from a result returns to the page, one step', {}, async c => {
    const p = await go(c, '/about/'); await p.goto(BASE + EN);
    await p.click('.vrj'); await type(p, 'cheats'); await p.keyboard.press('Enter'); await p.waitForURL('**' + CHEATS);
    await p.goBack(); eq([await here(p), await shown(p)], [EN, false], 'back once');
    await p.goBack(); eq(await here(p), '/about/', 'back twice');
  });
  await check('Escape, Close, a tap beside it and Back close it, focus on the button, the history stays right', {}, async c => {
    const p = await go(c, '/about/'); await p.goto(BASE + EN); await p.evaluate(() => scrollTo(0, 0));
    for (const [k, f] of [['Escape', () => p.keyboard.press('Escape')], ['Close', () => p.click('.vrj-top button')], ['beside', () => p.mouse.click(20, 500)], ['Back', () => p.goBack()]]) {
      await p.click('.vrj'); await type(p, 'crab'); await f(); await p.waitForTimeout(150);
      eq([k, await shown(p), await at(p), await here(p), await p.evaluate(() => history.state)], [k, false, 'vrj', EN, null], 'closed');
    }
    await p.goBack(); eq(await here(p), '/about/', 'then Back leaves the page');
    await p.goForward(); await p.click('.vrj'); await p.reload(); await p.locator('.vrj-d[open]').waitFor();
    await p.goBack(); await p.waitForTimeout(100); eq([await here(p), await shown(p)], [EN, false], 'a reload with the box open');
  });
  await check('a map spot opens on the map, also from the map itself', {}, async c => {
    const p = await go(c, EN);
    await p.click('.vrj'); await type(p, 'giant crab'); await p.locator('.vrj-list a[href*="#"][href^="/guides/gta-6-map"]').first().click();
    await p.waitForURL('**' + MAP + '#*'); await p.locator('.leaflet-popup').waitFor(); ok(/crab/i.test(await p.locator('.leaflet-popup').textContent()), 'popup');
    for (const [q, w] of [['ghost ship', /ghost/i], ['giant crab', /crab/i]]) {
      await p.click('.vrj'); await type(p, q);
      const a = p.locator(`.vrj-list a[href^="${MAP}#"]`).first();
      await a.click(); await p.waitForTimeout(500);
      eq(await shown(p), false, 'closed'); ok(w.test(await p.locator('.leaflet-popup').last().textContent()), 'popup for ' + q);
    }
    await p.click('.vrj'); await type(p, 'giant crab'); await p.locator('.leaflet-popup-close-button').evaluate(b => b.click()); await p.waitForTimeout(400);
    await p.locator(`.vrj-list a[href^="${MAP}#"]`).first().click(); await p.locator('.leaflet-popup').waitFor();   // the same spot again
  });
  await check('the page we are on already: it opens without the box', {}, async c => {
    const p = await go(c, '/about/'); await p.goto(BASE + '/progress/'); await p.click('.vrj'); await p.waitForTimeout(150);
    await p.evaluate(() => { window.old = 1; }); await p.click('.vrj-list a[href="/progress/"]'); await until(p, () => !window.old && document.readyState === 'complete');
    await p.waitForTimeout(200); eq([await shown(p), await here(p), await p.evaluate(() => history.state)], [false, '/progress/', null], 'box closed');
  });
  await check('nothing found: said, with the map and the guides', {}, async c => {
    const p = await go(c, ES); await p.click('.vrj'); await type(p, '<b>zzzz');
    ok((await say(p)).includes('“<b>zzzz”'), await say(p));
    eq(await hits(p), ['/es/guias/mapa-gta-6/', '/es/guias/'], 'links');
    await p.keyboard.press('Enter'); await p.waitForTimeout(200); eq(await here(p), ES, 'Enter goes nowhere');
  });
  await check('an answer shows its text and is counted like on the home page', {}, async c => {
    const p = await go(c, EN); await p.click('.vrj'); await type(p, 'how much space');
    const a = p.locator('.vrj-list a:has(span)').first(); ok((await a.locator('span').textContent()).length > 20, 'text');
    const u = await a.getAttribute('href'); await a.click(); await p.waitForURL('**' + u); await p.waitForTimeout(300);
    eq(c.asked.filter(x => x.startsWith('/e/')), ['/e/answer/'], 'counts');
  });
  await check('the list does not load: said, and typing tries again', {broken: true}, async c => {
    const p = await go(c, EN); await p.click('.vrj'); await p.waitForTimeout(200);
    ok(/isn't loading/.test(await say(p)) && (await hits(p)).length >= 5, 'said, quick links still there: ' + await say(p));
    c.fixed = true; await type(p, 'crab'); ok(/^\d+ results?$/.test(await say(p)), await say(p));
  });
  await check('offline: the saved list works, without one it says so', {sw: true}, async c => {
    const p = await go(c, EN); await p.evaluate(() => navigator.serviceWorker.ready); await until(p, () => navigator.serviceWorker.controller); await p.waitForTimeout(600);
    server.down = true; await c.setOffline(true); await p.click('.vrj'); await until(p, () => document.querySelector('.vrj-say').textContent);
    ok(/offline/.test(await say(p)) && (await hits(p)).length >= 5, 'without a copy: ' + await say(p));
    await p.keyboard.press('Escape'); server.down = false; await c.setOffline(false); await p.waitForTimeout(100);
    await p.click('.vrj'); await type(p, 'crab'); await p.waitForTimeout(400); ok(/result/.test(await say(p)), 'online again: ' + await say(p));
    await p.keyboard.press('Escape'); await p.waitForTimeout(100);
    server.down = true; await c.setOffline(true); await p.reload(); await p.click('.vrj'); await type(p, 'crab'); ok(/result/.test(await say(p)), 'with a copy: ' + await say(p));
  });
  await check('without JavaScript it is a link to the search box', {noJs: true}, async c => {
    for (const [url, home] of [[EN, '/'], [ES, '/es/'], ['/gear/', '/']]) {
      const p = await go(c, url); await p.click('.vrj');
      eq(await here(p), home + '#vs', 'goes to'); ok(await p.locator('#vs').count() === 1, 'the box is there');
    }
  });
  await check('the page in the experiment is untouched', {}, async c => {
    const p = await go(c, '/guides/gta-6-ps5-pro-worth-it/'); await p.keyboard.press('/');
    eq([await p.locator('.vrj').count(), await shown(p), (await p.content()).includes('vr-jump')], [0, false, false], 'button, box, file');
  });
  for (const [lang, urls] of [['en', [EN, '/links/', '/gear/']], ['es', [ES, '/es/', '/es/equipo/']]])
    await check('sizes: the menu never grows ' + lang, {}, async c => {
      for (const url of urls) {
        const p = await go(c, url); await p.evaluate(() => document.fonts.ready);
        for (let w = 320; w <= 1300; w += w < 1000 ? 5 : 50) {
          await p.setViewportSize({width: w, height: 800});
          const m = await p.evaluate(() => {
            const b = document.querySelector('.vrj'), top = document.querySelector('.banner,h1').getBoundingClientRect.bind(document.querySelector('.banner,h1')), css = [...document.querySelectorAll('style')].find(s => /\.vrj\{/.test(s.textContent));
            const r = b.getBoundingClientRect(), a = getComputedStyle(b, '::after'), size = [r.width + 2 * -parseFloat(a.left) - 2, r.height + 2 * -parseFloat(a.top) - 2], y = top().top;
            const cover = [...document.querySelectorAll('nav a:not(.vrj),.brand')].some(x => { const g = document.createRange(); g.selectNodeContents(x); const q = g.getBoundingClientRect(); return q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top; });
            const side = document.documentElement.scrollWidth - innerWidth, inside = r.right <= innerWidth;
            b.style.display = 'none'; css.disabled = true; const was = top().top; b.style.display = ''; css.disabled = false;
            return {grew: Math.max(0, Math.round((y - was) * 10) / 10), side, inside, cover, small: Math.min(...size) < 43.9 && size};
          });
          eq(m, {grew: 0, side: 0, inside: true, cover: false, small: false}, `${url} ${w}`);
        }
        await p.close();
      }
    });
  for (const [url, q, width] of [[EN, 'giant crab', 320], [ES, 'carros raros', 320], [ES, 'cochera', 390]])
    await check(`sizes: the box on a phone ${url} ${width}`, {width, touch: true}, async c => {
      const p = await go(c, url); await p.tap('.vrj'); await type(p, q);
      const m = await p.evaluate(() => ({side: document.documentElement.scrollWidth - innerWidth, box: document.querySelector('.vrj-list').scrollWidth - innerWidth,
        low: [...document.querySelectorAll('.vrj-list a,.vrj-top button')].filter(a => a.getBoundingClientRect().height < 44).length, over: document.querySelector('.vrj-d').getBoundingClientRect().bottom > innerHeight + 1}));
      eq(m, {side: 0, box: 0, low: 0, over: false}, 'fits');
      eq([await p.getAttribute('.vrj', 'title'), await p.getAttribute('.vrj', 'aria-keyshortcuts'), await p.locator('.vrj-tip').isVisible()], [null, null, false], 'no keyboard talk on a phone');
      await p.tap('.vrj-list a'); await p.waitForTimeout(300); ok(await here(p) !== url, 'a tap opens it');
    });
  await check('sizes: sideways, above a tablet keyboard, and the same look on pages with their own style', {}, async c => {
    const look = p => p.evaluate(() => { const g = s => { const e = document.querySelector(s), c = getComputedStyle(e), r = e.getBoundingClientRect(); return [c.textTransform, c.letterSpacing, Math.round(r.height)]; };
      return JSON.stringify([g('.vrj-list h2'), g('.vrj-list li:last-child'), g('.vrj-list ul')]); });
    let want;
    for (const url of [EN, '/gear/', '/']) {
      const p = await go(c, url); await p.evaluate(() => document.fonts.ready); await p.keyboard.press('/'); await type(p, 'garage');
      if (!want) want = await look(p); else eq(await look(p), want, url);
    }
    const p = await go(c, EN); await p.click('.vrj'); await type(p, 'garage');
    const box = () => p.evaluate(() => { const r = document.querySelector('.vrj-d').getBoundingClientRect(); return [Math.round(r.top), r.bottom]; });
    await p.setViewportSize({width: 800, height: 304}); await p.waitForTimeout(100);
    let b = await box(); ok(b[0] === 0 && b[1] <= 304, 'sideways ' + b); ok(await p.evaluate(() => document.querySelector('.vrj-list').clientHeight) > 190, 'room for the list sideways');
    await p.setViewportSize({width: 768, height: 1024}); await p.waitForTimeout(100);
    await p.evaluate(() => document.querySelector('.vrj-d').style.setProperty('--vrj-h', '560px'));   // what is left above the keyboard
    b = await box(); ok(b[1] <= 560, 'above the keyboard ' + b);
    await type(p, 'x'.repeat(300)); ok(await p.evaluate(() => { const e = document.querySelector('.vrj-say'); return e.scrollWidth <= e.clientWidth; }), 'a very long word wraps');
  });
  await browser.close(); server.close();
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e.message); process.exit(3); });
