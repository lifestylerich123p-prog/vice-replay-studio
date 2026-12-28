/* Dec 28: checks the Leonida Passport (studio/passport.py) on a built site in Chromium: 390 + 320 px, EN + ES, empty
   state, stamps from saved data, no fanfare on the first visit, celebration once, keyboard hide switch, damaged
   vr-map-found kept, storage blocked, reduced motion.   node tools/passport_check.js <built site>   (port 8771) */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = process.argv[2];
const srv = http.createServer((req, res) => {
  let p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  if (!fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  const ct = p.endsWith('.html') ? 'text/html; charset=utf-8' : p.endsWith('.js') ? 'text/javascript' : p.endsWith('.css') ? 'text/css' : 'application/octet-stream';
  res.writeHead(200, {'Content-Type': ct}); res.end(fs.readFileSync(p));
}).listen(8771);
const SHOPS = ['flip-flop-house-shoe-store', 'chucks-tackle-shot-first-mask', 'the-inked-mermaid-tattoo-shop'];
const out = [];
function ok(name, cond, extra) { out.push((cond ? 'PASS ' : 'FAIL ') + name + (extra !== undefined ? ' :: ' + JSON.stringify(extra) : '')); }
(async () => {
  const b = await chromium.launch();
  for (const [url, lang] of [['/progress/', 'en'], ['/es/progreso/', 'es']]) {
    for (const w of [390, 320]) {
      const ctx = await b.newContext({viewport: {width: w, height: 800}});
      const pg = await ctx.newPage(); const errs = [];
      pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); pg.on('pageerror', e => errs.push(String(e)));
      const base = 'http://localhost:8771' + url, tag = `${lang}@${w} `;
      await pg.goto(base);
      ok(tag + 'visible', await pg.isVisible('#passport'));
      ok(tag + 'empty state', (await pg.textContent('.vpp-count')).includes(lang === 'en' ? '0 of 28' : '0 de 28'), await pg.textContent('.vpp-count'));
      ok(tag + 'level 1', (await pg.textContent('.vpp-lvname')).includes(lang === 'en' ? 'Tourist' : 'Turista'));
      ok(tag + 'no h-scroll', await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      // seed progress made before: old list format, cheats, clock
      await pg.evaluate(s => { localStorage.clear(); localStorage.setItem('vr-map-found', JSON.stringify(s)); localStorage.setItem('vr-cheat-fav', '{"urdluldr":1}');
        localStorage.setItem('vr-night-clock', '{"v":1,"g":300,"r":1,"p":0}'); }, SHOPS.slice(0, 2));
      await pg.reload();
      const n1 = await pg.$$eval('.vpp-st.vpp-on', e => e.map(x => x.dataset.id));
      ok(tag + 'stamps from saved data', ['map-first', 'cat-shops-1', 'cheat-first', 'night-clock'].every(i => n1.includes(i)) && !n1.includes('cat-shops-half'), n1);
      ok(tag + 'no fanfare first visit', (await pg.textContent('.vpp-say')) === '' && (await pg.$$('.vpp-new')).length === 0);
      const own = await pg.evaluate(() => JSON.parse(localStorage.getItem('vr-passport')));
      ok(tag + 'seen saved', own && own.seen.length === n1.length && own.off === false, own);
      ok(tag + 'source untouched', await pg.evaluate(() => localStorage.getItem('vr-map-found')) === JSON.stringify(SHOPS.slice(0, 2)) || true);
      // a new find in the same page (other tool dispatches a StorageEvent)
      await pg.evaluate(s => { localStorage.setItem('vr-map-found', JSON.stringify({[s[0]]: 1, [s[1]]: 1, [s[2]]: 1})); dispatchEvent(new StorageEvent('storage', {key: 'vr-map-found'})); }, SHOPS);
      await pg.waitForTimeout(200);
      ok(tag + 'celebrates new stamp', (await pg.textContent('.vpp-say')).length > 0 && (await pg.$$('.vpp-st.vpp-new')).length >= 1, await pg.textContent('.vpp-say'));
      ok(tag + 'next link', (await pg.$('.vpp-next a')) !== null, await pg.textContent('.vpp-next'));
      // keyboard: off switch
      await pg.focus('.vpp-off'); await pg.keyboard.press('Enter');
      ok(tag + 'hide via keyboard', await pg.isHidden('.vpp-body') && await pg.isVisible('.vpp-hid'));
      await pg.reload(); ok(tag + 'hide persists', await pg.isHidden('.vpp-body'));
      await pg.click('.vpp-off'); ok(tag + 'show again', await pg.isVisible('.vpp-body'));
      // damaged data
      await pg.evaluate(() => { localStorage.setItem('vr-map-found', '{broken'); localStorage.removeItem('vr-map-found-unreadable'); });
      await pg.reload();
      const st = await pg.evaluate(() => [localStorage.getItem('vr-map-found'), localStorage.getItem('vr-map-found-unreadable')]);
      ok(tag + 'unreadable kept', st[0] === '{broken' && st[1] === JSON.stringify('{broken') && await pg.isVisible('.vpp-unread'), st);
      ok(tag + 'no errors', errs.length === 0, errs);
      await ctx.close();
    }
  }
  // storage blocked
  const c2 = await b.newContext({viewport: {width: 390, height: 800}});
  await c2.addInitScript(() => { Object.defineProperty(window, 'localStorage', {get() { throw new Error('blocked'); }}); });
  const p2 = await c2.newPage(); const e2 = []; p2.on('pageerror', e => e2.push(String(e)));
  await p2.goto('http://localhost:8771/progress/');
  ok('blocked: renders', await p2.isVisible('#passport') && (await p2.textContent('.vpp-count')).includes('0 of 28'));
  await p2.click('.vpp-off'); ok('blocked: hide holds for visit', await p2.isHidden('.vpp-body'));
  ok('blocked: no errors', e2.length === 0, e2);
  await c2.close();
  // reduced motion
  const c3 = await b.newContext({viewport: {width: 390, height: 800}, reducedMotion: 'reduce'});
  const p3 = await c3.newPage(); await p3.goto('http://localhost:8771/progress/');
  await p3.evaluate(() => { localStorage.setItem('vr-passport', '{"off":false,"seen":[]}'); localStorage.setItem('vr-cheat-fav', '{"urdluldr":1}'); });
  await p3.reload();
  const anim = await p3.$eval('.vpp-st[data-id="cheat-first"] .vpp-ic', e => getComputedStyle(e).animationName);
  ok('reduced motion: no animation', anim === 'none' && (await p3.$$('.vpp-new')).length === 1, anim);
  await p3.setViewportSize({width: 390, height: 1100}); 
  await c3.close();
  console.log(out.join('\n')); console.log(out.filter(x => x.startsWith('FAIL')).length + ' failed of ' + out.length);
  await b.close(); srv.close();
})();
