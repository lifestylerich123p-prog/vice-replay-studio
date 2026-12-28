/* Dec 27: checks the cheat finder and its Big view (studio/cheatfinder.py) on the BUILT site in Chromium.
   node tools/cheat_check.js <built site> [--shots dir] [--only regexp]   -> last line = JSON {name: true | "what went wrong"}
   Served locally with the pages' own security policy. Cloudflare and /e/ never leave this machine (test runs are never
   counted). */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const SITE = process.argv[2], arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : ''; }, out = {}, SHOTS = arg('--shots');
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const EN = '/guides/gta-6-cheats/', ES = '/es/guias/trucos-gta-6/', FAV = 'vr-cheat-fav', BEST = 'vr-cheat-best';
const MONEY = 'urdluldr', ROW = '#cheat-' + MONEY, CODE = ROW + ' .cheat-c', STAR = ROW + ' .ct-star';
const server = http.createServer((q, r) => {
  let f = path.join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'no-cache'});
  r.end(fs.readFileSync(f));
});
const eq = (a, b, what) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(`${what}: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`); };
const ok = (v, what) => { if (!v) throw Error(what); };
const LOCK = on => `window.locks=[];Object.defineProperty(navigator,'wakeLock',{configurable:true,value:${on ? `{request:()=>{const l=new EventTarget();l.on=true;
  l.release=()=>{l.on=false;l.dispatchEvent(new Event('release'));return Promise.resolve()};locks.push(l);return Promise.resolve(l)}}` : 'undefined'}})`;
const COPY = how => `Object.defineProperty(navigator,'clipboard',{configurable:true,value:${{yes: '{writeText:t=>{window.copied=t;return Promise.resolve()}}',
  no: '{writeText:()=>Promise.reject(new DOMException("no","NotAllowedError"))}', none: 'undefined'}[how]}})`;

(async () => {
  await new Promise(go => server.listen(0, '127.0.0.1', go));
  const BASE = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch();
  async function open(o = {}) {   // a fresh browser profile; o.before = saved values, o.width, o.init = code to run first
    const c = await browser.newContext({viewport: {width: o.width || 390, height: o.height || 844}, javaScriptEnabled: !o.noJs, serviceWorkers: 'block',
      reducedMotion: o.motion ? 'no-preference' : 'reduce', hasTouch: !!o.touch, isMobile: !!o.touch});
    c.setDefaultTimeout(6000); c.events = []; c.bad = [];
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => { c.events.push(r.request().url().replace(BASE, '')); return r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html>'}); });
    if (o.noScript) await c.route(/\/js\/vr-cheats\.js/, r => r.abort());
    if (o.before) { const p = await c.newPage(); await p.goto(BASE + '/favicon.png'); await p.evaluate(v => { for (const k in v) localStorage.setItem(k, v[k]); }, o.before); await p.close(); }
    if (o.init) await c.addInitScript(o.init);
    c.on('page', p => { p.on('pageerror', e => c.bad.push(e.message)); p.on('console', m => { if (/Content Security|Refused/.test(m.text())) c.bad.push(m.text()); }); });
    return c;
  }
  async function go(c, url = EN) { const p = await c.newPage(); await p.goto(BASE + url); return p; }
  const saved = (p, k = FAV) => p.evaluate(x => localStorage.getItem(x), k);
  const line = async l => (await l.textContent()).trim(), say = p => line(p.locator('.ct-say')), talk = p => line(p.locator('.ctb-say'));
  const rows = p => p.locator('.cheat:visible').count(), big = p => p.locator('.ctb').isVisible();
  const focus = p => p.evaluate(() => { const a = document.activeElement, r = a.closest('.cheat'); return (r ? r.id + ' ' : '') + a.className; });
  const pad = async (p, keys, where = '.ct-find') => { for (const k of keys) await p.click(`${where} [data-k="${k}"]`); };
  async function check(name, o, fn) {
    if (arg('--only') && !RegExp(arg('--only')).test(name)) return;
    const c = await open(o);
    try { await fn(c); eq(c.bad, [], 'page errors'); out[name] = true; } catch (e) { out[name] = e.message.slice(0, 400); }
    await c.close();
  }

  await check('find by arrows, one short line is read out', {}, async c => {
    const p = await go(c), all = await rows(p);
    ok(all >= 50, 'the full list is open: ' + all);
    await p.evaluate(() => { window.said = []; new MutationObserver(m => m.forEach(x => said.push(x.target.textContent))).observe(document.querySelector('.ct-say'), {childList: true, characterData: true, subtree: true}); });
    eq(await p.evaluate(() => [...document.querySelectorAll('main [aria-live],main [role=status],main [role=alert]')].filter(x => x.querySelector('.cheat,button')).length), 0, 'live areas with cards or buttons in them');
    await pad(p, '↑');
    const n = await rows(p);
    ok(n > 1 && n < all, 'rows after one arrow: ' + n);
    eq(await say(p), n + ' cheats start like this', 'line');
    await pad(p, '→↓←↑←↓→');
    eq([await rows(p), await say(p), await p.locator('.ct-lit:visible').textContent()], [1, "That's $250,000.", '↑→↓←↑←↓→'], 'the whole code');
    eq(await p.locator('.cheats:visible').count(), 1, 'groups without a match are hidden');
    ok(await p.evaluate(() => said.every(s => s.length < 60)), 'long announcements');
    await pad(p, '→');
    eq([await rows(p), await say(p)], [0, 'No cheat starts with those arrows. Undo the last one.'], 'one arrow too many');
    await p.click('.ct-undo');
    eq(await rows(p), 1, 'undo');
    await p.click('.ct-clear');
    eq([await rows(p), await p.locator('.ct-lit').count(), await p.locator(CODE).textContent()], [all, 0, '↑→↓←↑←↓→'], 'clear puts the list back as it was');
    eq(c.events, ['/e/cheats/'], 'counted once, without which cheat');
  });
  for (const [url, words] of [[EN, ['money', 'ARMOR', 'car', 'filter', 'weather', '$250,000', 'taxi']], [ES, ['dinero', 'chaleco', 'carro', 'filtro', 'municion', 'vehículo', 'Drunk']]])
    await check('search words find something ' + url, {}, async c => {
      const p = await go(c, url), all = await rows(p);
      for (const w of words) { await p.fill('#ct-q', w); const n = await rows(p); ok(n > 0 && n < all, `${w}: ${n} rows`); }
      await p.fill('#ct-q', 'zzz'); eq(await rows(p), 0, 'nonsense');
      await p.click('.ct-reset');
      eq([await rows(p), await p.inputValue('#ct-q'), await p.locator('.ct-reset').isVisible()], [all, '', false], 'show all');
      await p.click('[data-show=world]'); eq(await p.locator('.cheats:visible').getAttribute('data-g'), 'world', 'group');
    });

  for (const [url, w] of [[EN, 'car'], [ES, 'carro']])
    await check('search on a phone shows the cheats under the box, Enter goes to the first ' + url, {touch: true, height: 700}, async c => {
      const p = await go(c, url), pad = p.locator('.ct-find'), top = l => l.evaluate(e => e.getBoundingClientRect().top);
      await p.evaluate(() => document.querySelector('.ct-lab').scrollIntoView());
      await p.fill('#ct-q', w);
      eq(await pad.isVisible(), false, 'the pad steps aside for a word');
      ok(await top(p.locator('.cheat:visible').first()) < 640, 'the first cheat found is on the screen: ' + await top(p.locator('.cheat:visible').first()));
      const first = await p.locator('.cheat:visible').first().getAttribute('id');
      await p.locator('#ct-q').press('Enter');
      eq([await focus(p), await big(p)], [first + ' cheat-c', false], 'Enter');
      await p.fill('#ct-q', 'zzz'); await p.locator('#ct-q').press('Enter'); eq(await p.evaluate(() => document.activeElement.id), 'ct-q', 'nothing found: stay in the box');
      await p.fill('#ct-q', ''); eq(await pad.isVisible(), true, 'the pad is back');
      await p.click('.ct-find [data-k="↑"]'); await p.fill('#ct-q', w); eq(await pad.isVisible(), true, 'arrows already entered stay in view');
    });

  await check('save keeps the focus and other tabs, and survives a reload', {before: {[FAV]: '{"uuuu":1}'}}, async c => {
    const p = await go(c), two = await go(c, ES);
    await p.locator(STAR).focus();
    await p.keyboard.press('Enter');
    eq([await focus(p), await p.locator(STAR).textContent(), await p.locator(STAR).getAttribute('aria-pressed'), await say(p)],
      ['cheat-' + MONEY + ' ct-star', 'Saved', 'true', 'Saved on this device.'], 'after Save');
    await two.waitForFunction(s => document.querySelector(s).getAttribute('aria-pressed') === 'true', STAR);
    await two.click('#cheat-ulruulrulr .ct-star');   // the other tab adds one, this tab must not lose it
    await p.click('#cheat-ddurrullll .ct-star');
    eq(JSON.parse(await saved(p)), {uuuu: 1, [MONEY]: 1, ulruulrulr: 1, ddurrullll: 1}, 'both tabs and the unknown one');
    await p.reload();
    await p.click('[data-show=fav]');
    eq(await rows(p), 3, 'saved filter');
    await p.click(STAR);
    eq([await rows(p), await focus(p), JSON.parse(await saved(p))[MONEY]], [3, 'cheat-' + MONEY + ' ct-star', undefined], 'removed, but it stays under your finger');
  });
  await check('nothing saved yet says what to do', {}, async c => { const p = await go(c); await p.click('[data-show=fav]'); eq([await rows(p), await say(p)], [0, 'Nothing saved yet. Tap Save next to a cheat.'], 'saved filter'); });
  for (const bad of ['null', '[1,2]', '{oops', '5', '"x"'])
    await check('damaged saved data is left alone: ' + bad, {before: {[FAV]: bad, [BEST]: bad}}, async c => {
      const p = await go(c), msg = "We couldn't read what this browser had saved, so we left it alone.";
      await p.click(STAR);
      eq([await saved(p), await p.locator(STAR).getAttribute('aria-pressed'), await say(p), await p.locator(ROW + ' .ct-trouble').textContent()], [bad, 'false', msg, msg], 'save');
      await p.click('[data-show=fav]'); eq(await say(p), msg, 'saved filter'); await p.click('.ct-reset');
      await p.click(CODE); await p.click('.ctb-go'); await pad(p, '↑→↓←↑←↓→', '.ctb-pad');
      ok((await talk(p)).startsWith('Done in ') && (await talk(p)).endsWith(msg), 'practice: ' + await talk(p));
      eq(await saved(p, BEST), bad, 'best times');
    });
  for (const [how, code] of [['blocked', `Object.defineProperty(window,'localStorage',{get(){throw new DOMException('no','SecurityError')}})`],
    ['full', `Storage.prototype.setItem=()=>{throw new DOMException('full','QuotaExceededError')}`]])
    await check('storage ' + how, {init: code}, async c => {
      const p = await go(c);
      await p.click(STAR);
      eq([await p.locator(STAR).textContent(), await say(p)], ['Save', "This browser isn't saving (private window?). Nothing was saved."], 'save');
      await pad(p, '↑→'); ok(await rows(p) > 0, 'the finder still finds');
      await p.click(CODE); ok(await big(p), 'the Big view still opens');
    });

  await check('arrow keys belong to the page', {width: 1280, height: 800}, async c => {
    const p = await go(c), top = () => p.evaluate(() => scrollY), typed = () => p.locator('.ct-typed').textContent();
    await p.locator(CODE).focus();
    const y = await top();
    await p.keyboard.press('ArrowDown'); await p.waitForTimeout(200);
    ok(await top() > y, 'the page scrolls'); eq(await typed(), '', 'nothing typed');
    await p.locator('.ct-find [data-k="←"]').focus();
    const y2 = await top();
    await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowRight'); await p.keyboard.press('Backspace'); await p.waitForTimeout(150);
    eq([await typed(), await top()], ['↑', y2], 'on the pad');
    await p.click('.ct-clear');
    await p.click('.ct-kb');
    eq(await p.locator('.ct-kb').getAttribute('aria-pressed'), 'true', 'keyboard on');
    await p.locator(CODE).focus();
    await p.keyboard.press('ArrowUp'); eq(await typed(), '↑', 'anywhere once it is on');
    await p.locator('#ct-q').focus(); await p.keyboard.press('ArrowUp'); eq(await typed(), '↑', 'not while typing a word');
    await p.locator(CODE).focus(); await p.keyboard.press('Escape'); await p.keyboard.press('ArrowDown'); await p.waitForTimeout(100);
    eq([await typed(), await p.locator('.ct-kb').getAttribute('aria-pressed')], ['↑', 'false'], 'Esc gives the keys back');
  });

  await check('big view: opens and closes with one tap, Escape and Back', {init: LOCK(true)}, async c => {
    const p = await go(c), url = p.url(), locks = () => p.evaluate(() => locks.map(l => l.on));
    const closed = async (how, key) => {
      await p.waitForFunction(() => !document.querySelector('.ctb').open && !(history.state && history.state.cheat));
      eq([p.url(), await focus(p)], [url, 'cheat-' + key + ' cheat-c'], how);
      ok(!(await locks()).includes(true), how + ': the screen may sleep again');
    };
    await p.click(CODE);
    eq([await p.locator('#ctb-n').textContent(), await p.locator('.ctb-code').getAttribute('aria-label'), await p.locator('.ctb-code svg').count()],
      ['$250,000', 'Up, Right, Down, Left, Up, Left, Down, Right', 8], 'the code');
    eq(await p.evaluate(() => [...document.querySelectorAll('.ctb-code svg')].map(s => s.getAttribute('class')[4]).join('')), MONEY, 'drawn in order');
    await p.waitForFunction(() => document.querySelector('.ctb-awake').textContent === 'Your screen stays on while this is open.');
    eq(await locks(), [true], 'screen kept on');
    const box = await p.locator('.ctb').boundingBox(); eq([box.x, box.y, box.width, box.height], [0, 0, 390, 844], 'the whole screen');
    ok((await p.locator('.ctb-code svg').first().boundingBox()).width >= 100, 'large arrows');
    await p.click('.ctb-close'); await closed('Close', MONEY);
    await p.locator(CODE).press(' '); ok(await big(p), 'Space opens it'); await p.keyboard.press('Escape'); await closed('Escape', MONEY);
    await p.locator(CODE).press('Enter'); ok(await big(p), 'Enter opens it'); await p.goBack(); await closed('Back', MONEY);
    await p.evaluate(() => { document.querySelector('#cheat-ulruulrulr .cheat-c').click(); document.querySelector('.ctb-close').click(); document.querySelector('#cheat-ddurrullll .cheat-c').click(); });
    await p.waitForFunction(() => document.querySelector('.ctb').open && document.querySelector('#ctb-n').textContent === 'Hellscape');
    await p.goBack(); await closed('close and open at once, then Back', 'ddurrullll');
    await p.click(CODE); await p.reload();
    ok(await big(p), 'a reloaded tab comes back to the code');
    await p.click('.ctb-close'); await p.waitForFunction(() => !(history.state && history.state.cheat)); eq(p.url(), url, 'and still closes');
  });
  const LIST = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'site', 'cheats.json'))).cheats;
  for (const [l, u] of [['en', EN], ['es', ES]])
    for (const css of [true, false])
      await check(`big view draws every code as in cheats.json, ${l}${css ? '' : ', stylesheet missing'}`, {}, async c => {
        if (!css) await c.route(/\/js\/vr-cheats\.css/, r => r.abort());
        const p = await go(c, u), seen = {};
        for (let i = 0; i < LIST.length; i++) {
          const [name, code] = await p.evaluate(n => {   // where each arrow's tip really points on the screen
            document.querySelectorAll('.cheat-c')[n].click();
            return [document.querySelector('#ctb-n').textContent, [...document.querySelectorAll('.ctb-code path')].map(x => { const m = x.getScreenCTM(); return Math.abs(m.c) > Math.abs(m.d) ? (m.c > 0 ? '←' : '→') : m.d > 0 ? '↑' : '↓'; }).join('')];
          }, i);
          seen[name] = code;
          await p.evaluate(() => document.querySelector('.ctb-close').click());
          await p.waitForFunction(() => !(history.state && history.state.cheat));
        }
        LIST.forEach(x => eq(seen[x[l]], x.code, x[l]));
      });
  await check('big view: screen lock comes back and has a plain fallback', {init: LOCK(true)}, async c => {
    const p = await go(c);
    await p.click(CODE); await p.waitForFunction(() => locks.length === 1);
    await p.evaluate(() => locks[0].release());
    eq(await p.locator('.ctb-awake').textContent(), "If your screen turns off, set a longer screen timeout in your device's settings.", 'lock lost');
    await p.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
    await p.waitForFunction(() => locks.length === 2 && locks[1].on && /stays on/.test(document.querySelector('.ctb-awake').textContent));
  });
  await check('big view: browser without a screen lock', {init: LOCK(false)}, async c => { const p = await go(c, ES); await p.click(CODE); ok((await p.locator('.ctb-awake').textContent()).startsWith('Si tu pantalla se apaga'), 'fallback'); });
  await check('copy says so', {init: COPY('yes')}, async c => { const p = await go(c); await p.click(CODE); await p.click('.ctb-copy'); eq([await talk(p), await p.evaluate(() => copied)], ['Copied.', '$250,000: ↑→↓←↑←↓→ (Up, Right, Down, Left, Up, Left, Down, Right)'], 'copied'); });
  for (const how of ['no', 'none'])
    await check('copy refused is never "Copied": ' + how, {init: COPY(how)}, async c => { const p = await go(c); await p.click(CODE); await p.click('.ctb-copy'); await p.waitForTimeout(100); eq(await talk(p), "Your browser didn't allow copying. Select it here: ↑→↓←↑←↓→", 'message'); });
  await check('practice against the clock', {before: {[BEST]: `{"${MONEY}":0.1,"uuuu":3}`}}, async c => {
    const p = await go(c);
    await p.click(CODE); await p.click('.ctb-go');
    eq([await talk(p), await p.locator('.ctb-copy').isVisible()], ['Enter it on this pad. The clock starts with your first arrow. Your best: 0.1 s.', false], 'ready');
    await pad(p, '↑→', '.ctb-pad'); eq(await p.locator('.ctb-past').count(), 2, 'done arrows fade');
    await pad(p, '→', '.ctb-pad'); eq([await talk(p), await p.locator('.ctb-past').count()], ['Wrong arrow. Start again.', 0], 'wrong arrow');
    for (const k of ['ArrowUp', 'ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight']) { await p.keyboard.press(k); await p.waitForTimeout(30); }
    ok(/^Done in \d+\.\d s\. Your best: 0\.1 s\.$/.test(await talk(p)), await talk(p));
    eq(JSON.parse(await saved(p, BEST)), {[MONEY]: 0.1, uuuu: 3}, 'a slower time changes nothing');
    await p.keyboard.press('Escape'); await p.waitForFunction(() => !(history.state && history.state.cheat));
    await p.click('#cheat-ddurrullll .cheat-c'); await p.click('.ctb-go'); await pad(p, '↓↓↑→→↑←←←←', '.ctb-pad');
    ok(/^Done in \d+\.\d s\. That's your best so far\.$/.test(await talk(p)), await talk(p));
    const b = JSON.parse(await saved(p, BEST)); ok(b.ddurrullll > 0 && b.uuuu === 3 && b[MONEY] === 0.1, 'saved ' + JSON.stringify(b));
  });

  await check('a link to one cheat works, also when the finder hides it', {}, async c => {
    const p = await go(c, EN + '#cheat-ddurrullll'), there = () => p.waitForFunction(() => { const y = document.querySelector('#cheat-ddurrullll').getBoundingClientRect().top; return y >= 0 && y < 200; });
    await there();
    ok(await p.evaluate(() => window.find('Hellscape')), 'find in page');
    await p.click('[data-show=player]'); ok(!await p.locator('#cheat-ddurrullll').isVisible(), 'hidden by the filter');
    await p.evaluate(() => { location.hash = ''; location.hash = '#cheat-ddurrullll'; }); await there();
    await p.evaluate(() => document.querySelectorAll('.toc details').forEach(d => { d.open = true; }));   // the contents are closed on phones
    await p.click('[data-show=player]'); await p.locator('.toc a').filter({hasText: 'Screen filter cheats'}).click();
    await p.waitForFunction(() => { const h = [...document.querySelectorAll('main h2')].find(x => x.textContent === 'Screen filter cheats').getBoundingClientRect(); return h.height > 0 && h.top >= 0 && h.top < 300; });
    await p.click('[data-show=player]'); await p.locator('.toc a').filter({hasText: 'Screen filter cheats'}).click();   // the same link again: no hashchange
    ok(await p.locator('#cheat-ddurrullll').isVisible(), 'the same link twice');
    await p.click('.toc a[href="#cheat-finder"]'); ok(p.url().endsWith('#cheat-finder'), 'jump list');
  });
  await check('without JavaScript: the list, nothing dead', {noJs: true}, async c => {
    for (const u of [EN, ES]) {
      const p = await go(c, u);
      ok(await rows(p) >= 50, 'list'); eq([await p.locator('#cheat-finder, a[href="#cheat-finder"]').locator('visible=true').count() > 0, await p.locator('main button:visible').count()], [false, 0], 'no finder, no buttons');
      eq(await p.locator(CODE).getAttribute('href'), ROW, 'the code links to its row');
    }
  });
  await check('script missing: says so and the list works', {noScript: true}, async c => {
    const p = await go(c); ok(await rows(p) >= 50, 'list');
    eq(await p.locator('.ct-in').evaluate(e => getComputedStyle(e).visibility), 'hidden', 'no dead buttons');
    eq(await p.locator('.ct-late').evaluate(e => getComputedStyle(e).opacity), '0', 'not at once');
    await p.waitForTimeout(8300); eq(await p.locator('.ct-late').evaluate(e => getComputedStyle(e).opacity), '1', 'after 8 seconds');
  });
  await check('"don\'t count my visits" is respected', {before: {'vr-no-count': '1'}}, async c => { const p = await go(c); await p.click(CODE); await p.waitForTimeout(150); eq(c.events, [], 'counted'); });
  await check('two languages, the same saved cheats', {}, async c => { const p = await go(c); await p.click(STAR); const q = await go(c, ES); eq(await q.locator(STAR).textContent(), 'Guardado', 'Spanish page'); });

  // sizes: no sideways scrolling, 44 px targets, readable colours, nothing moves while loading, no shaking with reduced motion
  const measure = () => {
    const rgb = s => s.match(/[\d.]+/g).map(Number), lum = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
    const back = e => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] !== 0) return c; } return [13, 7, 23]; };
    const small = [], faint = [], top = document.querySelector('.ctb').open ? '.ctb' : 'main';
    for (const e of document.querySelectorAll(`${top} .ct button,${top} .ct input,.ctb[open] button,.ct-star,.cheat-c`)) { const b = e.getBoundingClientRect(); if (b.width && (b.width < 44 || b.height < 44)) small.push(e.className + ' ' + b.width + 'x' + b.height); }
    for (const e of document.querySelectorAll('.ct *,.cheats *')) {
      const s = getComputedStyle(e), own = [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim());
      if (!own || !e.getClientRects().length || s.visibility === 'hidden') continue;
      const a = lum(rgb(s.color)), b = lum(back(e)), r = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
      if (r < 4.5) faint.push(e.className + ' ' + r.toFixed(2));
    }
    return {small, faint: [...new Set(faint)], wide: Math.max(document.documentElement.scrollWidth - innerWidth, document.querySelector('.ctb').scrollWidth - document.querySelector('.ctb').clientWidth)};
  };
  for (const [w, h] of [[390, 844], [320, 568], [844, 390], [1280, 800]])
    for (const [l, u] of [['en', EN], ['es', ES]])
      await check(`sizes ${w} ${l}`, {width: w, height: h, touch: w < 1000}, async c => {
        const p = await go(c, u), good = async what => { const m = await p.evaluate(measure); eq([m.small, m.faint, m.wide <= 0], [[], [], true], what); };
        const shot = async n => { if (SHOTS) { await p.waitForTimeout(150); await p.screenshot({path: path.join(SHOTS, `${l}-${w}-${n}.png`)}); } };
        await good('page'); await p.click(STAR); await pad(p, '↑→'); await good('finding'); await shot('finder');
        await p.click('.ct-clear');
        for (const id of [MONEY, 'ddurrullll', 'druldlludl', 'rulurulur']) {
          if (!await p.locator('#cheat-' + id).count()) continue;
          await p.click(`#cheat-${id} .cheat-c`); await good('Big view ' + id); await shot('big-' + id.length);
          eq(await p.evaluate(() => { const d = document.querySelector('.ctb').getBoundingClientRect(), a = [...document.querySelectorAll('.ctb-code svg')].map(s => s.getBoundingClientRect()), c = document.querySelector('.ctb-code').getBoundingClientRect();
            return a.every(r => r.left >= -1 && r.right <= d.right + 1 && r.top >= c.top - 1 && r.bottom <= c.bottom + 1 && r.width > 40); }), true, 'every arrow is on the screen');
          await p.click('.ctb-go'); await good('practice'); await p.locator('.ctb-pad [data-k="↓"]').click({trial: true}); await shot('practice-' + id.length);
          await p.click('.ctb-close'); await p.waitForFunction(() => !(history.state && history.state.cheat));
        }
      });
  for (const [l, u] of [['en', EN], ['es', ES]])
    await check('sizes sideways with the browser bars ' + l, {touch: true}, async c => {   // 844x390 is a phone without them
      const p = await go(c, u);
      for (const [w, h] of [[844, 340], [800, 304], [667, 320], [568, 320]]) for (const id of [MONEY, 'ddurrullll']) {
        await p.setViewportSize({width: w, height: h}); await p.click(`#cheat-${id} .cheat-c`); await p.waitForTimeout(60);
        eq(await p.evaluate(() => [...document.querySelectorAll('.ctb-code svg')].every(s => { const r = s.getBoundingClientRect(); return r.top >= -1 && r.bottom <= innerHeight + 1 && r.width > 40; })), true, `${w}x${h} ${id}: the code fits without scrolling`);
        await p.click('.ctb-close'); await p.waitForFunction(() => !(history.state && history.state.cheat));
      }
    });
  for (const slow of [0, 1200])
    await check('nothing moves while loading' + (slow ? ', slow script' : ''), {touch: true,
      init: 'window.moved=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)moved+=e.value})).observe({type:"layout-shift",buffered:true})'}, async c => {
      if (slow) await c.route(/\/js\/vr-cheats\.js/, async r => { await new Promise(g => setTimeout(g, slow)); await r.continue(); });
      for (const u of [EN + '#cheat-finder', EN + '#cheat-ddurrullll', ES + '#cheat-finder']) {
        const p = await go(c, u); await p.waitForSelector('.ct-live', {state: 'attached'}); await p.waitForTimeout(400);
        const m = await p.evaluate(() => moved); ok(m < .02, `${u}: ${m}`);
        const y = await p.evaluate(() => document.querySelector('.ct-pad').getBoundingClientRect().top + scrollY);
        await pad(p, '↑'); eq(await p.evaluate(() => document.querySelector('.ct-pad').getBoundingClientRect().top + scrollY), y, 'the pad stays put on the first arrow');
        await p.close();
      }
    });
  await check('no shaking with reduced motion', {}, async c => { const p = await go(c); await p.click(CODE); await p.click('.ctb-go'); await pad(p, '↓', '.ctb-pad'); eq(await p.evaluate(() => document.getAnimations().filter(a => a.animationName === 'ctb-no').length), 0, 'animations'); });
  await check('a wrong arrow shakes otherwise', {motion: true}, async c => { const p = await go(c); await p.click(CODE); await p.click('.ctb-go'); await p.evaluate(() => document.querySelector('.ctb-pad [data-k="↓"]').click()); eq(await p.evaluate(() => document.getAnimations().filter(a => a.animationName === 'ctb-no').length), 1, 'animations'); });

  await browser.close(); server.close();
  console.log(JSON.stringify(out));
  process.exit(Object.values(out).every(v => v === true) ? 0 : 1);
})().catch(e => { console.error(e.message); process.exit(3); });
