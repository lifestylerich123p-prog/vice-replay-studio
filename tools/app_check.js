// Browser checks of the app layer, the map and the progress page (Dec 27 app review, findings APP-1 to APP-14).
//
//   node tools/app_check.js SITE_DIR [--only part-of-a-name] [--shots DIR] [--part I/N]
//
// Serves a built site itself (so a check can make the server answer 503, stay silent or offer a new worker) and prints one
// JSON line per check ({name, ok, data | error}); exit 1 when one fails. Needs a full Chromium with its back/forward cache
// on: the lost-progress bug only shows there. Used by tests/test_app_browser.py. Synthetic progress in empty profiles;
// the analytics beacon and /e/ counters are blocked, so our own runs are never counted.
const { chromium, devices } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2), SITE = path.resolve(args[0] || '.');
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ONLY = opt('--only', ''), SHOTS = opt('--shots', ''), [PART, OF] = opt('--part', '0/1').split('/').map(Number);
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp',
  avif: 'image/avif', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json' };
const EN = { map: '/guides/gta-6-map-leonida-places/', me: '/progress/', home: '/' };
const ES = { map: '/es/guias/mapa-gta-6/', me: '/es/progreso/', home: '/es/' };
const srv = { fail: null, silent: null, sw: '', look: '' };   // regexes over the path; sw = text added to sw.js (a "new version"); look = 8 characters that rename every /skin/ file, like a release with a new look does
const server = http.createServer((q, r) => {
  const p = decodeURIComponent(new URL(q.url, 'http://x').pathname);
  if (srv.silent && srv.silent.test(p)) return;   // accepts the connection, never answers
  if (srv.fail && srv.fail.test(p)) { r.writeHead(503, { 'Content-Type': 'text/html' }); return r.end('<title>503</title>503'); }
  let f = path.join(SITE, p), was = p.match(/^\/skin\/([a-z]+)-[0-9a-f]{8}(\.\w+)$/);
  if (was && !fs.existsSync(f)) f = path.join(SITE, 'skin', fs.readdirSync(path.join(SITE, 'skin')).find(n => n.startsWith(was[1] + '-') && n.endsWith(was[2])) || '');
  if (!f.startsWith(SITE)) { r.writeHead(403); return r.end(); }
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) {
    if (!p.endsWith('/')) { r.writeHead(301, { Location: p + '/' }); return r.end(); }
    f = path.join(f, 'index.html');
  }
  if (!fs.existsSync(f)) { r.writeHead(404, { 'Content-Type': 'text/html' }); return r.end('404'); }
  r.writeHead(200, { 'Content-Type': TYPES[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'max-age=0' });
  if (srv.look && f.endsWith('.html')) return r.end(fs.readFileSync(f, 'utf8').replace(/(\/skin\/[a-z]+-)[0-9a-f]{8}/g, '$1' + srv.look));
  r.end(p === '/sw.js' ? fs.readFileSync(f, 'utf8') + srv.sw : fs.readFileSync(f));
});
let BASE = '';
const phone = (w = 390, h = 844) => ({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, userAgent: devices['Pixel 7'].userAgent });
const checks = [];
const check = (name, o, fn) => checks.push({ name, o, fn });
const must = (ok, what) => { if (!ok) throw new Error(typeof what === 'string' ? what : JSON.stringify(what)); };
const store = (p, k) => p.evaluate(x => JSON.parse(localStorage.getItem(x) || 'null'), k);
const wait = ms => new Promise(r => setTimeout(r, ms));
const popup = p => p.waitForSelector('.leaflet-popup-content [data-copy]', { timeout: 8000 });
const title = p => p.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b && b.textContent; });
const mark = p => p.evaluate(() => document.querySelector('.leaflet-popup-content [data-found]').click());
const cached = (p, name) => p.evaluate(async n => (await (await caches.open(n)).keys()).map(r => new URL(r.url).pathname), name);
const ready = p => p.evaluate(() => navigator.serviceWorker.ready.then(() => new Promise(r => { const t = setInterval(() => { if (navigator.serviceWorker.controller) { clearInterval(t); r(); } }, 50); })));
const standalone = c => c.addInitScript(() => { const m = window.matchMedia; window.matchMedia = q => /standalone/.test(q) ? { matches: true, addListener() {}, addEventListener() {} } : m.call(window, q); });
const seed = (c, o) => c.addInitScript(x => { try { if (!sessionStorage.getItem('seeded')) { sessionStorage.setItem('seeded', '1'); for (const k in x) localStorage.setItem(k, x[k]); } } catch (e) { /* blocked */ } }, o);
// Back/Forward from the browser's cache fires no load event, which page.goBack() would wait for
const back = async (p, n = -1) => { await p.evaluate(x => { setTimeout(() => history.go(x), 0); }, n); await wait(900); };
async function markThree(p) {
  for (let i = 0; i < 3; i++) await p.evaluate(() => document.querySelector('#vrme-next .vrme-mark[aria-pressed=false]').click());
  return Object.keys(await store(p, 'vr-map-found'));
}

// ---- APP-1: nothing that was saved may disappear
for (const [lang, L] of [['en', EN], ['es', ES]]) check('back-keeps-marks-' + lang, {}, async (p, c) => {
  await p.goto(BASE + L.map + '#ufo-abduction'); await popup(p);
  await p.evaluate(() => { window.__same = 1; });
  await p.goto(BASE + L.me); await p.waitForSelector('.vrme-on');
  const three = await markThree(p);
  await back(p);
  must(await p.evaluate(() => window.__same === 1), 'the browser reloaded the page: its back/forward cache is off, nothing was tested');
  const counter = await p.evaluate(() => document.querySelector('.vrlegend .vrcount').textContent);
  if (!(await title(p))) { await p.evaluate(() => { location.hash = '#ufo-abduction'; }); await popup(p); }
  await mark(p); await wait(200);
  const now = Object.keys(await store(p, 'vr-map-found'));
  must(three.length === 3 && now.length === 4 && three.every(x => now.includes(x)) && now.includes('ufo-abduction'), { three, now });
  must(/ 3\//.test(counter), 'the counter still shows the old number: ' + counter);
  // and the other way round: Forward to the progress page shows the new mark
  await back(p, 1);
  const n = await p.evaluate(() => document.getElementById('vrme-count').textContent);
  must(/^4 \//.test(n), 'progress after Forward: ' + n);
  return { three, now, counter, n };
});
check('imported-backup-survives-back', {}, async p => {
  await p.goto(BASE + EN.map + '#ufo-abduction'); await popup(p);
  await p.evaluate(() => { window.__same = 1; });
  await p.goto(BASE + EN.me); await p.waitForSelector('.vrme-on');
  const ids = ['giant-crab', 'egg-tower', 'skunk-ape', 'capri-classic'], bak = { app: 'vicereplay-progress', v: 2, found: ids.concat('constructor'), saved: ['egg-tower', 'the-backrooms'], chapter: 7, vehicles: ['constructor'] };
  await p.setInputFiles('#vrme-import', { name: 'b.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(bak)) });
  await p.waitForFunction(() => /4/.test(document.getElementById('vrme-msg').textContent));
  await back(p);
  must(await p.evaluate(() => window.__same === 1), 'back/forward cache is off');
  if (!(await title(p))) { await p.evaluate(() => { location.hash = '#ufo-abduction'; }); await popup(p); }
  await p.evaluate(() => document.querySelector('.leaflet-popup-content [data-fav]').click());
  await mark(p); await wait(200);
  const found = Object.keys(await store(p, 'vr-map-found')).sort(), saved = Object.keys(await store(p, 'vr-map-saved')).sort();
  must(found.join() === ids.concat('ufo-abduction').sort().join() && saved.join() === 'egg-tower,the-backrooms,ufo-abduction', { found, saved });
  must(await p.evaluate(() => document.querySelector('[data-chap]').value) === '5', 'chapter 7 of an old backup');
  return { found, saved };
});
check('two-tabs-merge', {}, async (p, c) => {
  await p.goto(BASE + EN.map + '#ufo-abduction'); await popup(p);
  const q = await c.newPage(); await q.goto(BASE + EN.map + '#giant-crab'); await popup(q);
  const m = await c.newPage(); await m.goto(BASE + EN.me); await m.waitForSelector('.vrme-on');
  const three = await markThree(m); await wait(500);   // tabs are separate processes: a write reaches the other one a moment later
  await mark(q); await wait(300);
  await mark(p); await wait(300);
  let now = Object.keys(await store(p, 'vr-map-found'));
  must(now.length === 5 && three.every(x => now.includes(x)), { three, now });
  // the same spot open in both maps: the second tab's button follows, and a stale "Mark as found" never unmarks
  await p.evaluate(() => { location.hash = '#egg-tower'; }); await popup(p); await wait(300);
  await q.evaluate(() => { location.hash = '#egg-tower'; }); await popup(q); await wait(300);
  const has = now.includes('egg-tower');
  await mark(p); await wait(400);
  const label = await q.evaluate(() => document.querySelector('.leaflet-popup-content [data-found]').textContent);
  must(has ? /Mark as found/.test(label) : /Unmark/.test(label), 'second tab says: ' + label);
  const stale = await q.evaluate(() => { // written behind the page's back in the same tab: no event, the label is stale
    const f = JSON.parse(localStorage.getItem('vr-map-found')), b = document.querySelector('.leaflet-popup-content [data-found]');
    const want = !/Unmark/.test(b.textContent); if (want) f['egg-tower'] = 1; else delete f['egg-tower']; f['skunk-ape'] = 1;
    localStorage.setItem('vr-map-found', JSON.stringify(f)); b.click();
    const g = JSON.parse(localStorage.getItem('vr-map-found')); return { ok: !!g['egg-tower'] === want && !!g['skunk-ape'], g };
  });
  must(stale.ok, stale);
  return { three, label };
});

// ---- APP-2, hashchange, broken address, chapter menu, reduced motion
check('links-open-behind-filters', { seed: { 'vr-map-chapter': '1', 'vr-map-hide-found': 'true', 'vr-map-found': '{"giant-crab":1}' } }, async p => {
  const got = {};
  for (const id of ['ufo-abduction', '95-grotti-cheetah-ultimate-edition', 'giant-crab']) {
    await p.goto('about:blank'); await p.goto(BASE + EN.map + '#' + id); await popup(p); await wait(500); got[id] = await title(p); must(got[id], id);
  }
  // "Hide found" still hides a spot that was just marked
  await p.evaluate(() => { location.hash = '#egg-tower'; }); await wait(700); must(/Egg tower/.test(await title(p)), 'a link in the open tab');
  await mark(p); await wait(300);
  must(!(await p.evaluate(() => [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].some(e => /Egg tower/.test(e.title)))), 'marked spot still shown');
  const seen = [];
  await p.evaluate(() => { document.querySelector('.vrlegend').classList.add('open'); });
  for (let i = 0; i < 12; i++) { await p.evaluate(() => document.querySelector('[data-next]').click()); await wait(1300); seen.push(await title(p)); }
  must(seen.every(Boolean) && new Set(seen).size === 12, seen);
  await p.evaluate(() => { const s = document.querySelector('.vrsearch'); s.value = 'grotti cheetah'; s.dispatchEvent(new Event('input', { bubbles: true })); }); await wait(1300);
  return { got, seen };
});
check('broken-address-is-ignored', {}, async p => {
  const bad = []; p.on('pageerror', e => bad.push(e.message));
  await p.goto(BASE + EN.map + '#%E0%A4%A'); await p.waitForSelector('#vrmap .leaflet-marker-icon'); await wait(300);
  await p.evaluate(() => { location.hash = '#constructor'; }); await wait(200);
  must(!bad.length, bad);
});
for (const [lang, L] of [['en', EN], ['es', ES]]) check('five-chapters-' + lang, { seed: { 'vr-map-chapter': '7' } }, async p => {
  const out = {};
  for (const [u, s] of [[L.map, '[data-chap]'], [L.me, '#vrme-chap']]) {
    await p.goto(BASE + u); await p.waitForSelector(s, { state: 'attached' }); await wait(300);
    out[u] = await p.evaluate(x => { const e = document.querySelector(x); return { v: e.value, o: [...e.options].map(y => y.value).join('') }; }, s);
    must(out[u].v === '5' && out[u].o === '012345', out);
  }
  must(await store(p, 'vr-map-chapter') === 7, 'the saved value was changed');
  must((await p.evaluate(() => document.getElementById('vrme-locked').textContent)) === '', 'spots hidden for a saved 7');
  return out;
});
check('reduced-motion', { ctx: { reducedMotion: 'reduce' } }, async p => {
  await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon');
  const ms = await p.evaluate(() => new Promise(r => { const t = performance.now(); document.querySelector('[data-pin="8"]').click(); const i = setInterval(() => { if (document.querySelector('.leaflet-popup-content')) { clearInterval(i); r(performance.now() - t); } }, 10); }));
  must(ms < 500, 'popup after ' + ms + ' ms'); return { ms: Math.round(ms) };
});

// ---- APP-9, APP-11: storage that refuses, or holds something else
for (const [kind, when] of [['full', () => { const s = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (/^vr-(map|me|track)/.test(k)) throw new DOMException('full', 'QuotaExceededError'); return s.call(this, k, v); }; }],
  ['blocked', () => { Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('no', 'SecurityError'); } }); }]]) check('storage-' + kind, { init: when }, async p => {
  await p.goto(BASE + EN.map + '#giant-crab'); await popup(p); await mark(p); await p.waitForSelector('.vrwarn');
  const w = await p.evaluate(() => ({ t: document.querySelector('.vrwarn').textContent, links: document.querySelectorAll('.vrwarn a').length, c: document.querySelector('.vrlegend .vrcount').textContent }));
  must(!w.links && /until you close this page/.test(w.t) && /\b1\//.test(w.c), w);
  await p.evaluate(() => { location.hash = '#egg-tower'; }); await popup(p); await wait(300); await mark(p);
  must(/\b2\//.test(await p.evaluate(() => document.querySelector('.vrlegend .vrcount').textContent)), 'the second mark lost the first');
  await p.goto(BASE + EN.me); await p.waitForSelector('.vrme-on');
  for (let i = 0; i < 2; i++) await p.evaluate(() => document.querySelector('#vrme-next .vrme-mark[aria-pressed=false]').click());
  await p.selectOption('#vrme-chap', '3');
  const s = await p.evaluate(() => ({ n: document.getElementById('vrme-count').textContent, chap: document.getElementById('vrme-chap').value, top: document.getElementById('vrme-nosave').getBoundingClientRect().top + scrollY, notes: document.querySelectorAll('#vrme-nosave').length, score: document.getElementById('vrme-count').getBoundingClientRect().top + scrollY }));
  const [d] = await Promise.all([p.waitForEvent('download'), p.evaluate(() => document.getElementById('vrme-export').click())]);
  const f = JSON.parse(fs.readFileSync(await d.path(), 'utf8'));
  must(/^2 \//.test(s.n) && s.chap === '3' && s.notes === 1 && s.top < s.score && f.found.length === 2 && f.chapter === 3, { s, f });
  return { w, s };
});
// space freed while the page is open: the next save adds the marks this browser refused, it doesn't replace what is saved
for (const [name, u] of [['map', EN.map + '#giant-crab'], ['progress', EN.me]]) check('storage-recovers-' + name, { init: () => {
  const s = Storage.prototype.setItem; window.__full = true;
  Storage.prototype.setItem = function (k, v) { if (window.__full && /^vr-(map|me|track)/.test(k)) throw new DOMException('full', 'QuotaExceededError'); return s.call(this, k, v); };
} }, async (p, c) => {
  await p.goto(BASE + u); await p.waitForSelector(name === 'map' ? '.leaflet-popup-content [data-copy]' : '.vrme-on');
  const one = () => name === 'map' ? mark(p) : p.evaluate(() => document.querySelector('#vrme-next .vrme-mark[aria-pressed=false]').click());
  await one();
  await p.evaluate(() => { window.__full = false; localStorage.setItem('vr-map-found', '{"spot-a":1,"spot-b":1,"spot-c":1}'); });   // another tab
  if (name === 'map') { await p.evaluate(() => { location.hash = '#ufo-abduction'; }); await wait(400); await popup(p); }
  await one(); await wait(200);
  const now = Object.keys(await store(p, 'vr-map-found'));
  must(now.length === 5 && ['spot-a', 'spot-b', 'spot-c'].every(x => now.includes(x)), now);
  return { now };
});
check('import-with-full-storage-keeps-everything', { init: () => { const s = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (/^vr-(map|me|track)/.test(k)) throw new DOMException('full', 'QuotaExceededError'); return s.call(this, k, v); }; } }, async p => {
  await p.goto(BASE + EN.me); await p.waitForSelector('.vrme-on');
  const veh = await p.evaluate(() => document.querySelector('.vrme-own').getAttribute('data-veh'));
  const bak = { app: 'vicereplay-progress', v: 2, found: ['egg-tower', 'skunk-ape'], saved: ['giant-crab'], chapter: 2, vehicles: [veh] };
  await p.setInputFiles('#vrme-import', { name: 'b.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(bak)) });
  await p.waitForFunction(() => /^2 \//.test(document.getElementById('vrme-count').textContent));
  const [d] = await Promise.all([p.waitForEvent('download'), p.evaluate(() => document.getElementById('vrme-export').click())]);
  const f = JSON.parse(fs.readFileSync(await d.path(), 'utf8'));
  must(f.found.length === 2 && f.saved.join() === 'giant-crab' && f.vehicles.join() === veh && f.chapter === 2, f);
});
check('damaged-data-on-progress', {}, async p => {
  await p.goto(BASE + EN.me); const out = {};
  for (const v of ['["ufo-abduction"]', '5', '"abc"', 'null', '{broken']) {
    await p.evaluate(x => { localStorage.clear(); localStorage.setItem('vr-map-found', x); }, v);
    await p.reload(); await p.waitForSelector('.vrme-on');
    const before = await p.evaluate(() => document.getElementById('vrme-count').textContent);
    await p.evaluate(() => document.querySelector('#vrme-next .vrme-mark[aria-pressed=false]').click());
    out[v] = [before, await p.evaluate(() => document.getElementById('vrme-count').textContent), await p.evaluate(() => localStorage.getItem('vr-map-found-unreadable'))];
    must(out[v][1].startsWith(v[0] === '[' ? '2 ' : '1 ') && (!/^[5"{]/.test(v) || JSON.parse(out[v][2]) === v), out);
  }
  return out;
});

// ---- APP-3, APP-13: the installed app's bar and notices
for (const [lang, L, w] of [['en', EN, 390], ['es', ES, 320]]) check('app-bar-' + lang + '-' + w, { ctx: phone(w, w === 320 ? 568 : 844), init: 'standalone' }, async p => {
  await p.goto(BASE + L.map); await p.waitForSelector('.vr-bar'); await p.waitForSelector('#vrmap .leaflet-marker-icon');
  const out = [];
  for (const y of [0, 200, 400]) {
    await p.evaluate(v => window.scrollTo(0, v), y); await wait(150);
    out.push(...await p.evaluate(v => [...document.querySelectorAll('.vr-bar > *')].map(e => { const r = e.getBoundingClientRect(), h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return { y: v, t: e.textContent, w: Math.round(r.width), h: Math.round(r.height), ok: h === e, fits: e.scrollWidth <= e.clientWidth }; }), y));
  }
  must(out.length === 15 && out.every(x => x.ok && x.h >= 44 && x.w >= 44 && x.fits), out.filter(x => !x.ok || x.h < 44 || x.w < 44 || !x.fits).slice(0, 5));
  must(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sideways scrolling');
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, `app-bar-map-${lang}-${w}.png`) });
  await p.evaluate(() => window.scrollTo(0, 0)); await p.click('.vr-bar a:nth-of-type(2)');   // Search
  await p.waitForFunction(() => document.activeElement && document.activeElement.id === 'vs');
  must(new URL(p.url()).pathname === L.home, p.url());
  must(await p.evaluate(() => [...document.querySelectorAll('.vr-bar [aria-current]')].length === 1), 'aria-current');
  await p.evaluate(() => { document.activeElement.blur(); window.scrollTo(0, 900); });
  await p.click('.vr-bar a:nth-of-type(2)'); await wait(100);   // again, already on the home page
  must(await p.evaluate(() => { const r = document.getElementById('vs').getBoundingClientRect(); return document.activeElement.id === 'vs' && r.top > -1 && r.bottom < innerHeight; }), 'search again');
  await p.fill('#vs', 'crab'); await p.waitForSelector('#vs-out li a');
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, `app-search-${lang}-${w}.png`) });
  return out.slice(0, 5);
});

// ---- APP-4, 5, 6, 7, 12, 503 and silent connections: the saved copies
check('first-page-is-saved', { sw: true }, async (p, c) => {
  await p.goto(BASE + EN.map); await ready(p); await wait(1500);
  await c.setOffline(true); await p.waitForSelector('.vr-toast');
  await p.reload(); await p.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 6000 });
  await wait(200); const t = await p.evaluate(() => document.querySelector('.vr-toast').innerText);
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'map-offline-notice.png') });
  await c.setOffline(false); await p.evaluate(() => window.dispatchEvent(new Event('online'))); await wait(100);
  must(/offline/.test(t) && /Close/.test(t) && !(await p.locator('.vr-toast').count()), t);
  return { pins: await p.locator('#vrmap .leaflet-marker-icon').count() };
});
check('tiles-have-their-own-cache', { sw: true }, async (p, c) => {
  await p.goto(BASE + EN.map); await ready(p); await p.reload(); await p.waitForSelector('#vrmap .leaflet-marker-icon');
  for (let i = 1; i <= 45; i++) { await p.evaluate(n => { const a = document.querySelector('[data-pin="' + n + '"]'); if (a) a.click(); }, i); await wait(i < 3 ? 1300 : 380); }
  await wait(1500);
  const files = await cached(p, 'vr-files-v1'), tiles = await cached(p, 'vr-tiles-v1');
  must(files.includes('/js/leaflet.js') && files.includes('/js/leaflet.css') && files.includes('/js/vr-map-v2.js') && !files.some(f => /^\/img\/map\//.test(f)), files.slice(0, 5));
  must(tiles.length > 50 && tiles.length <= 250, 'tiles ' + tiles.length);
  await c.setOffline(true); await p.goto('about:blank'); await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 6000 }); await wait(500);
  const loaded = await p.evaluate(() => [...document.querySelectorAll('.leaflet-tile')].filter(i => i.naturalWidth > 0).length);
  must(loaded > 0, 'no tile drawn offline');
  return { files: files.length, tiles: tiles.length, loaded };
});
check('older-tiles-still-drawn-offline', { sw: true }, async (p, c) => {   // tiles saved before Dec 27 are in vr-files-v1
  await p.goto(BASE + EN.map); await ready(p); await p.reload(); await p.waitForSelector('#vrmap .leaflet-marker-icon'); await wait(1500);
  const moved = await p.evaluate(async () => { const t = await caches.open('vr-tiles-v1'), f = await caches.open('vr-files-v1'); let n = 0; for (const k of await t.keys()) { await f.put(k, await t.match(k)); await t.delete(k); n++; } return n; });
  await c.setOffline(true); await p.goto('about:blank'); await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 6000 }); await wait(500);
  const drawn = await p.evaluate(() => [...document.querySelectorAll('.leaflet-tile')].filter(i => i.naturalWidth > 0).length);
  must(moved > 0 && drawn > 0, { moved, drawn });
  return { moved, drawn };
});
check('home-search-word-as-typed', {}, async p => {   // "cheats" used to list Garage and Safe Codes first
  const first = async (u, q) => { await p.goto(BASE + u); await p.fill('[data-vs]', q); await p.waitForSelector('#vs-out a'); await wait(250); return p.evaluate(() => document.querySelector('#vs-out a').getAttribute('href')); };
  for (const q of ['cheats', 'cheat', 'cheat codes']) { const h = await first(EN.home, q); must(h === '/guides/gta-6-cheats/', q + ' -> ' + h); }
  const es = await first(ES.home, 'trucos'); must(es === '/es/guias/trucos-gta-6/', 'trucos -> ' + es);
});
check('home-map-progress-stay-saved', { sw: true }, async p => {
  const six = [EN.home, EN.map, EN.me, ES.home, ES.map, ES.me];
  await p.goto(BASE + '/about/'); await ready(p);
  for (const u of six) await p.goto(BASE + u);
  await p.goto(BASE + '/about/');
  const dirs = d => fs.readdirSync(path.join(SITE, d), { withFileTypes: true }).filter(e => e.isDirectory()).map(e => `/${d}/${e.name}/`);
  const g = dirs('guides').concat(dirs('es/guias')).filter(u => !six.includes(u)).slice(0, 45);
  await p.evaluate(async us => { for (const u of us) await new Promise(r => { const f = document.createElement('iframe'); f.onload = () => { f.remove(); r(); }; f.src = u; document.body.appendChild(f); }); }, g);
  await wait(500);
  const pages = await cached(p, 'vr-pages-v1');
  must(pages.length <= 40 && six.every(u => pages.includes(u)) && pages.includes(g[44]), { n: pages.length, gone: six.filter(u => !pages.includes(u)) });
  return { opened: g.length, kept: pages.length };
});
check('saved-pages-keep-their-look', { sw: true }, async (p, c) => {   // ten releases later and 70 pages on, a page saved in the first week still has its styles (they stand in the page) and scripts
  const six = [EN.home, EN.map, EN.me, ES.home, ES.map, ES.me], names = {}, look = i => (0xabc00000 + i).toString(16);
  const parts = () => p.evaluate(() => ({ files: [...document.querySelectorAll('link[href^="/skin/"],script[src^="/skin/"]')].map(x => x.getAttribute('href') || x.getAttribute('src')), styles: ((document.getElementById('vr-skin') || {}).textContent || '').length > 9000 }));
  await p.goto(BASE + '/about/'); await ready(p);
  for (const [i, u] of six.entries()) { srv.look = look(i); await p.goto(BASE + u, { waitUntil: 'load' }); const r = await parts(); names[u] = r.files; must(r.styles && r.files.every(n => n.includes(srv.look)), { u, r }); await wait(150); }
  must(names[EN.me].length && names[ES.me].length, 'the progress pages load no script of the look: nothing is tested');
  const dirs = d => fs.readdirSync(path.join(SITE, d), { withFileTypes: true }).filter(e => e.isDirectory()).map(e => `/${d}/${e.name}/`);
  const many = dirs('guides').concat(dirs('es/guias'), dirs('map'), dirs('help')).filter(u => !six.includes(u) && fs.readFileSync(path.join(SITE, u, 'index.html'), 'utf8').includes('<!--SKIN-->')).slice(0, 70);
  await p.goto(BASE + '/about/');
  for (let i = 0; i < many.length; i += 10) { srv.look = look(20 + i); await p.evaluate(async us => { for (const u of us) await new Promise(r => { const f = document.createElement('iframe'); f.style.cssText = 'width:390px;height:4000px'; f.onload = () => setTimeout(() => { f.remove(); r(); }, 60); f.src = u; document.body.appendChild(f); }); }, many.slice(i, i + 10)); }
  const art = fs.readdirSync(path.join(SITE, 'img/g')).slice(0, 170).map(n => '/img/g/' + n); await p.evaluate(us => Promise.all(us.map(u => fetch(u).then(r => r.blob()))), art);   // more pictures than the store holds
  for (let i = 0; i < 12; i++) { await p.evaluate(u => fetch(u).then(r => r.blob()), '/skin/progress-' + look(200 + i) + '.js'); await wait(60); }   // and twelve later scripts
  await wait(1200);
  const has = [...await cached(p, 'vr-skin-v1'), ...await cached(p, 'vr-files-v1')], files = await cached(p, 'vr-files-v1');
  must(many.length >= 60 && files.length <= 150, { opened: many.length, files: files.length });
  must(six.every(u => names[u].every(n => has.includes(n))), { gone: six.flatMap(u => names[u].filter(n => !has.includes(n)).map(n => u + ' ' + n)) });
  await c.setOffline(true);
  for (const u of six) { await p.goto(BASE + u); const l = await p.evaluate(() => [getComputedStyle(document.querySelector('.tabs a')).textDecorationLine, document.querySelector('.top').getBoundingClientRect().height, document.documentElement.scrollWidth - innerWidth]); must(l[0] === 'none' && l[1] < 160 && l[2] <= 0, { u, l }); }
  await p.waitForSelector('.vrme-on', { timeout: 5000 }); await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 6000 });
  return { opened: many.length, scripts: has.filter(n => /\/skin\//.test(n)).length, files: files.length };
});
check('back-closes-the-menu', {}, async p => {   // the browser keeps the page as it was left, with the menu open
  for (const [from, link] of [['/about/', '/progress/'], [ES.home, '/es/guias/'], ['/gear/', '/guides/gta-6-gift-guide/']]) {
    await p.goto(BASE + from); await p.evaluate(() => { window.__same = 1; });
    await p.click('.top .tools .po'); await p.waitForSelector('.sheet', { state: 'visible' });
    await Promise.all([p.waitForURL(BASE + link), p.click(`.sheet a[href="${link}"]`)]); await wait(300);
    await back(p);
    const r = await p.evaluate(() => ({ same: window.__same === 1, open: !!document.querySelector('.sheet:popover-open'), at: location.pathname }));
    must(r.same, 'the browser reloaded the page: its back/forward cache is off, nothing was tested'); must(!r.open && r.at === from, r);
    await p.click('.top .tools .po'); must(await p.isVisible('.sheet'), 'the menu does not open any more');
  }
});
check('offline-page', { sw: true }, async (p, c) => {
  await p.goto(BASE + EN.home); await ready(p); await p.goto(BASE + EN.me); await p.goto(BASE + ES.map);
  await c.setOffline(true);
  await p.goto(BASE + '/progress'); await p.waitForSelector('.vrme-on', { timeout: 5000 });   // no final slash
  await p.goto(BASE + '/guides/gta-6-garage-codes/'); await p.waitForSelector('[data-saved=en] a'); await wait(200);
  const l = await p.evaluate(() => ({ en: [...document.querySelectorAll('[data-saved=en] a')].map(a => [a.textContent, a.getAttribute('href'), Math.round(a.getBoundingClientRect().height)]), es: document.querySelectorAll('[data-saved=es] a').length, wide: document.documentElement.scrollWidth > innerWidth }));
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'offline-page.png') });
  must(l.es === 1 && !l.wide && l.en.some(x => x[1] === '/progress/' && /Progress Tracker/.test(x[0])) && l.en.every(x => x[2] >= 44), l);
  return l;
});
check('server-error-uses-the-saved-copy', { sw: true }, async p => {
  await p.goto(BASE + EN.me); await ready(p); await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon'); await p.goto(BASE + EN.me);
  srv.fail = /./; const r = await p.goto(BASE + EN.map); await p.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 6000 });
  const never = await p.goto(BASE + '/guides/gta-6-cheats/'); must(r.status() === 200 && never.status() === 503, [r.status(), never.status()]);
});
check('silent-connection-uses-the-saved-copy', { sw: true, slow: true }, async p => {
  await p.goto(BASE + EN.me); await ready(p); await p.goto(BASE + EN.home); await p.goto(BASE + EN.me); await p.goto(BASE + '/about/');
  srv.silent = /./; const t = Date.now(); await p.goto(BASE + EN.me, { timeout: 45000, waitUntil: 'commit' }); const page = Date.now() - t;
  await p.waitForSelector('.vrme-on', { timeout: 45000 }); const all = Date.now() - t;
  must(page >= 7500 && page < 12000 && all < 30000, { page, all }); return { page, all };
});

// ---- APP-8: a new version
check('update-notice', { sw: true }, async (p, c) => {
  await p.goto(BASE + EN.home); await ready(p);
  srv.sw = '\n// new'; await p.evaluate(() => navigator.serviceWorker.getRegistration().then(r => r.update()));
  await p.waitForSelector('.vr-toast .go'); await wait(100);
  if (SHOTS) await p.screenshot({ path: path.join(SHOTS, 'update-notice.png') });
  await p.evaluate(() => window.dispatchEvent(new Event('offline'))); await wait(100);
  must(await p.locator('.vr-toast .go').count(), 'the offline notice replaced the update notice');
  await p.click('.vr-toast button:not(.go)'); await p.goto(BASE + EN.me); await wait(700);
  must(!(await p.locator('.vr-toast').count()), 'Later did not last');
  const q = await c.newPage(), r = await c.newPage();
  await q.goto(BASE + EN.map); await q.waitForSelector('.vr-toast .go'); await r.goto(BASE + EN.home); await r.waitForSelector('.vr-toast .go');
  await r.evaluate(() => { window.__old = 1; });
  await Promise.all([r.waitForNavigation(), r.click('.vr-toast .go')]); await wait(400);
  must(!(await r.evaluate(() => window.__old)), 'the tab did not reload'); must(!(await q.locator('.vr-toast').count()), 'the other tab still asks');
});

// ---- APP-10, 12a, 14: install hint and the Continue line
const IOS = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1';
const IPAD = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15';
const noPrompt = () => { Object.defineProperty(navigator, 'maxTouchPoints', { get: () => (window.__touch === 0 ? 0 : 5) }); if (!('ontouchstart' in window)) window.__touch = 0; delete window.onbeforeinstallprompt; delete Window.prototype.onbeforeinstallprompt; };
for (const [name, ua, L, extra] of [['iphone-empty', IOS, EN, null], ['iphone-with-marks', IOS, ES, { 'vr-map-found': '{"egg-tower":1}' }], ['ipad', IPAD, EN, null], ['mac', IPAD, EN, null]]) check('install-hint-' + name, { ctx: Object.assign(phone(), { userAgent: ua }, name === 'mac' ? { hasTouch: false, isMobile: false } : {}), init: noPrompt, seed: extra }, async p => {
  await p.goto(BASE + L.me); await wait(300);
  const t = await p.evaluate(() => { const e = document.querySelector('.vr-inst'); return e ? e.innerText : ''; });
  must(name === 'mac' ? !t : /iPad/.test(t), t || 'no hint'); must(/vacía|empty/.test(t) === !!extra, t);
  return { t };
});
for (const [lang, L] of [['en', EN], ['es', ES]]) for (const w of [320, 390, 1280]) check(`continue-${lang}-${w}`, { ctx: w > 500 ? { viewport: { width: w, height: 900 } } : phone(w), seed: { 'vr-map-found': JSON.stringify(Object.fromEntries([...Array(12)].map((_, i) => ['s' + i, 1]))), 'vr-map-saved': '{"a":1}' } }, async (p, c) => {
  await p.addInitScript(() => { window.__cls = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); });
  const js = fs.readFileSync(path.join(SITE, 'js/vr-app.js'));
  await p.route('**/js/vr-app.js', async r => { await wait(400); r.fulfill({ contentType: 'text/javascript', body: js }); });   // after the first paint: the worst case
  await p.goto(BASE + L.home, { waitUntil: 'commit' }); await p.waitForSelector('body', { state: 'attached' });
  await p.waitForSelector('.vr-cont'); await wait(600);
  const o = await p.evaluate(() => { const a = document.querySelector('.vr-cont'), l = a.closest('a'), r = l.getBoundingClientRect(), s = getComputedStyle(a), box = a.parentNode; window.__box = box; return { now: box.getBoundingClientRect().height, t: a.textContent, all: (a.closest('li') || l).innerText, href: l.getAttribute('href'), h: Math.round(r.height), cls: window.__cls, color: s.color, wide: document.documentElement.scrollWidth > innerWidth }; });
  if (SHOTS) { await p.locator('.vr-cont').scrollIntoViewIfNeeded(); await p.screenshot({ path: path.join(SHOTS, `continue-${lang}-${w}.png`) }); }
  must(o.t === (lang === 'es' ? 'Continuar: 12 encontrados · 1 guardado' : 'Continue: 12 found · 1 saved') && o.href === L.me && o.h >= 44 && !o.wide, o);
  must(o.cls < 0.02, 'layout shift ' + o.cls);
  await p.evaluate(() => { localStorage.setItem('vr-map-found', '{}'); localStorage.setItem('vr-map-saved', '5'); window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true })); });
  must(!(await p.locator('.vr-cont').count()), 'the line stayed after a reset');
  o.was = await p.evaluate(() => { window.__box.style.minHeight = ''; return window.__box.getBoundingClientRect().height; });
  must(Math.abs(o.now - o.was) < 1, { was: o.was, now: o.now });
  return o;
});
check('continue-only-when-something-is-saved', { seed: { 'vr-map-found': '{}' } }, async p => {
  for (const u of ['/', '/es/']) { await p.goto(BASE + u); await wait(200); must(!(await p.locator('.vr-cont').count()), u); }
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r)); BASE = 'http://127.0.0.1:' + server.address().port;
  const browser = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });
  let failed = 0;
  for (const k of checks.filter((k, i) => k.name.includes(ONLY) && i % OF === PART)) {
    Object.assign(srv, { fail: null, silent: null, sw: '', look: '' });
    const c = await browser.newContext(Object.assign({ serviceWorkers: k.o.sw ? 'allow' : 'block' }, phone(), k.o.ctx || {}));
    await c.route(u => u.hostname !== '127.0.0.1', r => r.abort());   // nothing outside is contacted
    await c.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own test runs
    if (k.o.init === 'standalone') await standalone(c); else if (k.o.init) await c.addInitScript(k.o.init);
    if (k.o.seed) await seed(c, k.o.seed);
    const p = await c.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message)); p.setDefaultTimeout(k.o.slow ? 45000 : 12000);
    p.on('console', m => { if (/Content Security|Refused to/.test(m.text())) errs.push(m.text().slice(0, 200)); });
    const out = { name: k.name, ok: true };
    try { out.data = await k.fn(p, c) || {}; must(!errs.length, 'script errors: ' + errs.join(' | ')); } catch (e) {
      out.ok = false; out.error = String(e.message || e).slice(0, 700); failed++;
      if (SHOTS) await p.screenshot({ path: path.join(SHOTS, k.name + '-fail.png') }).catch(() => {});
    }
    console.log(JSON.stringify(out)); await c.close();
  }
  await browser.close(); server.closeAllConnections(); server.close(); process.exit(failed ? 1 : 0);
})();
