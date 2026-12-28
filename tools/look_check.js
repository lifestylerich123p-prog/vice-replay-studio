// Browser checks of the shared press and focus look and of the page cross-fade (studio/look.py), Dec 28, 2026.
//
//   node tools/look_check.js --base http://127.0.0.1:8801 --style "<the css to check>" [--only name] [--shots dir]
//
// --style replaces the look in every page on its way to the browser, so the cross-fade is checked whether the site ships it
// or not. Counters and outside hosts are blocked: test runs are never counted. The pages carry their own security policy,
// so a blocked style shows up as a console error. Prints one JSON line {checks: [{name, ok, error, data}]}.
const { chromium } = require('playwright');
const path = require('path'), arg = (k, d) => { const i = process.argv.indexOf(k); return i >= 0 ? process.argv[i + 1] : d; };
const BASE = arg('--base', '').replace(/\/$/, ''), ONLY = arg('--only', ''), STYLE = arg('--style', ''), SHOTS = arg('--shots', '');
const MAP = { en: '/guides/gta-6-map-leonida-places/', es: '/es/guias/mapa-gta-6/' };
const PAGES = ['/', '/es/', '/guides/', '/es/guias/', '/guides/gta-6-cheats/', '/es/guias/trucos-gta-6/', MAP.en, MAP.es, '/night/', '/es/noche/', '/progress/', '/es/progreso/',
  '/guides/gta-6-ghost-ship/', '/es/guias/barco-fantasma-gta-6/', '/gear/', '/es/equipo/', '/guides/gta-6-gift-guide/', '/help/', '/404.html'];
const BLOCKED = /cloudflareinsights|\/e\/[a-z-]+\//, HIT = 'a,button,summary,[role=button]';
const checks = [], eq = (a, b, m) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(`${m || 'not equal'}: ${x} instead of ${y}`); }, ok = (v, m) => { if (!v) throw new Error(m); };

async function run(name, browser, o, fn) {
  if (ONLY && !ONLY.split(',').some(x => name.includes(x))) return;
  const ctx = await browser.newContext(Object.assign({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' }, o)), errors = [];
  if (o.serviceWorkers !== 'allow') await ctx.route(u => BASE === u.origin && /(\/|\.html)$/.test(u.pathname) && !BLOCKED.test(u.href), async r => {   // a worker's own requests can't be rewritten here
    const a = await r.fetch(); r.fulfill({ response: a, body: STYLE ? (await a.text()).replace(/<style id="vr-look">.*?<\/style>/s, `<style id="vr-look">${STYLE}</style>`) : await a.text() }); });
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort()); await ctx.route(u => !u.href.startsWith(BASE) && !BLOCKED.test(u.href), r => r.abort());
  await ctx.addInitScript(() => { addEventListener('pagereveal', e => { window.__faded = !!e.viewTransition; if (e.viewTransition) { e.viewTransition.ready.then(() => { const l = document.getAnimations().filter(a => a.effect.pseudoElement); window.__names = l.map(a => a.effect.pseudoElement); window.__ms = Math.max(...l.map(a => a.effect.getComputedTiming().endTime)); }).catch(() => {}); } }); addEventListener('pageshow', e => { window.__back = e.persisted; }); });
  const p = await ctx.newPage(); p.setDefaultTimeout(8000);
  p.on('pageerror', e => errors.push(String(e).slice(0, 300)));
  p.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED|ERR_BLOCKED|ERR_INTERNET|404/.test(m.text()) && !BLOCKED.test(m.text())) errors.push(m.text().slice(0, 300)); });
  try { const data = await fn(p, ctx); eq(errors, [], 'console errors'); checks.push({ name, ok: true, data: data || {} }); } catch (e) { checks.push({ name, ok: false, error: String(e.message || e).slice(0, 700) }); }
  await ctx.close();
}
const go = async (p, u) => { await p.goto(BASE + u, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); if (Object.values(MAP).includes(u)) await p.waitForSelector('.leaflet-marker-icon', { state: 'attached' }); if (/night|noche/.test(u)) { await p.waitForSelector('.nc-drawn'); await p.click('[data-slept="0"]'); } };
const follow = async (p, to) => { await Promise.all([p.waitForURL(BASE + to, { waitUntil: 'load' }), p.evaluate(to => { const a = document.createElement('a'); a.href = to; document.body.append(a); setTimeout(() => a.click()); }, to)]); await p.waitForTimeout(350); };
const at = p => p.evaluate(() => Math.round(scrollY));
// The same place to the eye: about one line of text. Chromium 131 (GitHub's) goes back 9 to 33 px higher from the first frame on, with and
// without the cross-fade, and nothing on the page moves (measured Dec 28); today's Chromium returns to the exact place
const near = (a, b, m) => ok(Math.abs(a - b) <= 40, `${m}: ${a} instead of ${b}`);

(async () => {
  const b = await chromium.launch({ args: ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost'] });
  // one of every kind of thing you can press, on every kind of page: it dims, nothing moves, and letting go elsewhere does nothing
  for (const u of PAGES) for (const width of u.startsWith('/es') ? [390] : [1280]) await run(`press ${u} ${width}`, b, { viewport: { width, height: 844 } }, async p => {
    await go(p, u); const n = await p.evaluate(sel => { const seen = {}; let n = 0; for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (!r.width || !r.height || !e.checkVisibility({ visibilityProperty: true, opacityProperty: true }) || e.matches(':disabled,[aria-disabled=true]')) continue; const k = e.nodeName + '.' + (typeof e.className === 'string' ? e.className : '') + '<' + (e.parentElement.className || e.parentElement.nodeName); if (seen[k]) continue; seen[k] = 1; e.dataset.press = n++; } return n; }, HIT);
    const missed = [], done = [];
    for (let i = 0; i < n; i++) {
      const box = await p.evaluate(i => { const e = document.querySelector(`[data-press="${i}"]`); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getClientRects()[0]; if (!r) return null; const x = r.left + r.width / 2, y = r.top + r.height / 2, hit = document.elementFromPoint(x, y); return hit && (e === hit || e.contains(hit)) ? { x, y } : null; }, i);
      if (!box) { missed.push(await p.evaluate(i => document.querySelector(`[data-press="${i}"]`).outerHTML.slice(0, 90), i)); continue; }
      const look = () => p.evaluate(i => { const e = document.querySelector(`[data-press="${i}"]`), r = e.getBoundingClientRect(), s = getComputedStyle(e); return { filter: s.filter, box: [r.left, r.top, r.width, r.height].map(Math.round), tall: document.documentElement.scrollHeight, name: e.outerHTML.slice(0, 90) }; }, i);
      // On a busy machine the page may still be settling between the two readings: a press that really moves something does so in all three tries
      let before, held; for (let t = 0; t < 3; t++) {
        await p.mouse.move(box.x, box.y); before = await look(); await p.mouse.down(); held = await look(); await p.mouse.move(2, 2); await p.mouse.up();
        if (/brightness\(0\.8\)/.test(held.filter) && String([held.box, held.tall]) === String([before.box, before.tall])) break; await p.waitForTimeout(300); }
      ok(/brightness\(0\.8\)/.test(held.filter), `no answer to a press (${held.filter}): ${held.name}`); eq([held.box, held.tall], [before.box, before.tall], 'moved when pressed: ' + held.name);
      done.push(i); if (new URL(p.url()).pathname !== u) throw new Error('left the page'); }
    ok(done.length >= n * .7 && done.length > 2, `only ${done.length} of ${n} could be pressed: ${missed.join(' | ')}`); return { pressed: done.length, covered: missed };
  });
  // left out: the map's own controls, a video, and a time field (it marks the part you are in)
  for (const u of PAGES) await run(`focus ${u}`, b, { viewport: { width: u.startsWith('/es') ? 320 : 1280, height: 844 } }, async p => {
    await go(p, u); await p.evaluate(() => { document.activeElement && document.activeElement.blur(); scrollTo(0, 0); }); const rings = {};
    for (let i = 0; i < 45; i++) { await p.keyboard.press('Tab'); const r = await p.evaluate(() => { const e = document.activeElement; if (!e || e === document.body || e.matches('.leaflet-container,.leaflet-container *,iframe,[type=time]')) return null; const s = getComputedStyle(e), t = e.matches('.vrme-file input') ? getComputedStyle(e.closest('.vrme-file')) : s; return { ring: `${t.outlineStyle} ${t.outlineWidth} ${t.outlineColor}`, name: e.outerHTML.slice(0, 90) }; });
      if (!r) continue; const m = r.ring.match(/^solid (\d+)px (.+)$/); ok(m && +m[1] >= 2, `no clear focus ring (${r.ring}): ${r.name}`); rings[r.ring] = (rings[r.ring] || 0) + 1; }
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth), 'sideways scroll'); return rings;
  });
  await run('tap', b, { isMobile: true, hasTouch: true }, async p => {
    await go(p, '/'); eq(await p.evaluate(() => { const s = getComputedStyle(document.querySelector('.hbtn')); return [s.touchAction, s.webkitTapHighlightColor]; }), ['manipulation', 'rgba(0, 229, 210, 0.2)']);
    await go(p, MAP.en); eq(await p.evaluate(() => getComputedStyle(document.querySelector('.leaflet-container')).touchAction), 'pan-x pan-y', 'the map keeps its own gestures'); });

  // the cross-fade (only with a style that carries it)
  if (!STYLE.includes('@view-transition')) { console.log(JSON.stringify({ checks })); return b.close(); }
  await run('fade runs, short, logo stays put', b, {}, async p => {
    for (const [from, to] of [['/guides/', '/guides/gta-6-cheats/'], ['/es/guias/trucos-gta-6/', '/es/noche/'], ['/guides/gta-6-cheats/', '/gear/'], ['/', '/progress/'], ['/progress/', '/']]) {
      // The browser skips the fade by itself when the next page is slow to arrive (seen on GitHub, Dec 28): a fade that is really gone is gone in all three tries
      let r; for (let t = 0; t < 3; t++) { await p.goto(BASE + from); await follow(p, to); r = await p.evaluate(() => [window.__faded, window.__names, window.__ms]); if (r[0]) break; }
      eq([r[0], r[2]], [true, 200], `${from} -> ${to}`);
      await p.waitForFunction(() => !document.getAnimations().some(a => a.effect.pseudoElement), null, { timeout: 3000 });
      ok(r[1].includes('::view-transition-new(root)') && !r[1].some(x => /group/.test(x)), 'moves something: ' + r[1]); } });
  await run('fade off for reduced motion', b, { reducedMotion: 'reduce' }, async p => { await p.goto(BASE + '/guides/'); await follow(p, '/guides/gta-6-cheats/'); eq(await p.evaluate(() => window.__faded), false); });
  await run('fade, back and forward keep the place', b, {}, async p => {
    await p.goto(BASE + '/guides/'); await p.evaluate(() => scrollTo(0, 1500)); await p.waitForTimeout(100); await follow(p, '/guides/gta-6-cheats/'); eq(await at(p), 0, 'a new page starts at the top'); await p.evaluate(() => scrollTo(0, 900)); await p.waitForTimeout(100);
    await p.goBack(); await p.waitForTimeout(400); ok(p.url().endsWith('/guides/'), p.url()); near(await at(p), 1500, 'back'); await p.goForward(); await p.waitForTimeout(400); near(await at(p), 900, 'forward'); });
  await run('fade, links to a place on the page', b, {}, async p => {
    await p.goto(BASE + '/guides/'); await follow(p, '/guides/gta-6-cheats/#faq'); const top = await p.evaluate(() => Math.round(document.getElementById('faq').getBoundingClientRect().top)); ok(top >= 0 && top < 60, 'from another page: ' + top);
    await p.evaluate(() => { window.__same = 1; location.hash = ''; document.querySelectorAll('.toc details').forEach(d => { d.open = true; }); scrollTo(0, 0); }); await p.click('.toc a[href="#player-cheats"]'); await p.waitForTimeout(100); eq(await p.evaluate(() => [window.__same, location.hash]), [1, '#player-cheats']); });
  await run('fade, the map works', b, {}, async p => {
    for (const lang of ['en', 'es']) { await p.goto(BASE + (lang === 'es' ? '/es/' : '/')); await follow(p, MAP[lang]); await p.waitForSelector('.leaflet-marker-icon', { state: 'attached' }); const pane = () => p.evaluate(() => document.querySelector('.leaflet-tile-container, .leaflet-map-pane').style.transform + document.querySelector('.leaflet-marker-icon').style.transform), a = await pane();
      await p.click('.leaflet-control-zoom-in'); await p.waitForTimeout(500); ok(await pane() !== a, 'the map did not zoom'); } });
  await run('fade, night bar stays', b, {}, async p => { await p.goto(BASE + '/guides/gta-6-ghost-ship/'); if (await p.isVisible('.nb-go')) await p.click('.nb-go'); await p.waitForSelector('.nb-bar', { state: 'visible' }); await follow(p, '/guides/gta-6-ghost-lady/'); ok(await p.evaluate(() => window.__faded), 'no fade'); await p.waitForSelector('.nb-bar', { state: 'visible' }); eq(await p.evaluate(() => { const r = document.querySelector('.nb-bar').getBoundingClientRect(); return r.width > 300 && r.height > 40; }), true); });
  if (SHOTS) await run('shots', b, { viewport: { width: 1280, height: 800 } }, async p => { for (const u of PAGES) { await go(p, u); await p.screenshot({ path: path.join(SHOTS, (u.replace(/\//g, '_') || 'home') + '.png') }); } });
  console.log(JSON.stringify({ checks })); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
