// Browser checks of the Dec 7 map release (VR_MAP_V2=1 staging build; docs/DEC7-RELEASE.md), phone-sized.
//
//   node tools/map_v2_check.js --base http://127.0.0.1:8801 [--old http://127.0.0.1:8802] --out DIR [--shots DIR] [--all-pins]
//
// --all-pins (Dec 23) adds the slow check that every pin opens by tapping where it is drawn (EN + ES, ~1 min each).
//
// --base serves a VR_MAP_V2=1 build, --old (optional) a build of today's site: a backup exported there must import into
// the v2 site. Every check runs in a fresh context (empty storage; synthetic progress only) with the "don't count me"
// switch set and the analytics beacon + /e/ counters blocked, so test runs never count as visits or feature use.
// Writes DIR/result.json ({ok, checks: [{name, ok, error, data}]}); screenshots of the EN + ES popups go to --shots.
// Used by tests/test_map_v2_browser.py; exit 1 on any failed check.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const BASE = (opt('--base', '') || '').replace(/\/$/, '');
const OLD = (opt('--old', '') || '').replace(/\/$/, '');
const OUT = opt('--out', 'map-v2-out');
const SHOTS = opt('--shots', OUT);
const MAP = { en: '/guides/gta-6-map-leonida-places/', es: '/es/guias/mapa-gta-6/' };
const PROGRESS = { en: '/progress/', es: '/es/progreso/' };
const PHONE = (() => { const d = Object.assign({}, devices['iPhone 13']); delete d.defaultBrowserType; return d; })();
const BLOCKED = /cloudflareinsights|\/e\/[a-z-]+\//;

fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(SHOTS, { recursive: true });
const checks = [];
const consoleErrors = [];

async function context(browser, extra = {}) {
  const ctx = await browser.newContext(Object.assign({}, PHONE, extra.ctx || {}));
  await ctx.addInitScript(() => { try { localStorage.setItem('vr-no-count', '1'); } catch (e) { /* storage blocked */ } });
  if (extra.noClipboard) {
    await ctx.addInitScript(() => { try { Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true }); } catch (e) {} });
  }
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own test runs (Nov 30 privacy rule)
  return ctx;
}

function watch(page, name) {
  page.on('pageerror', e => consoleErrors.push(`${name}: ${String(e).slice(0, 300)}`));
  page.on('console', m => {
    if (m.type() === 'error' && !BLOCKED.test(m.text()) && !/ERR_FAILED|ERR_BLOCKED/.test(m.text())) consoleErrors.push(`${name}: ${m.text().slice(0, 300)}`);
  });
  page.on('response', r => { if (r.status() >= 400 && !BLOCKED.test(r.url())) consoleErrors.push(`${name}: HTTP ${r.status()} ${r.url()}`); });
}

async function run(name, browser, extra, fn) {
  const ctx = await context(browser, extra);
  const page = await ctx.newPage();
  watch(page, name);
  try {
    const data = await fn(page, ctx);
    checks.push({ name, ok: true, data: data || {} });
  } catch (e) {
    const shot = path.join(OUT, name.replace(/[^a-z0-9-]+/gi, '_') + '-fail.png');
    try { await page.screenshot({ path: shot }); } catch (x) { /* page gone */ }
    checks.push({ name, ok: false, error: String(e.message || e).slice(0, 500) });
  }
  await ctx.close();
}

async function openPin(page, url, id) {
  await page.goto('about:blank');   // a fresh load: the map reads #pin-id once, when it starts
  await page.goto(url + '#' + id, { waitUntil: 'load' });
  await page.waitForSelector('#vrmap .leaflet-marker-icon');
  await page.waitForSelector('.leaflet-popup-content .vrst', { timeout: 8000 });
  await page.waitForTimeout(400);  // fly-to animation settles
  return page.evaluate(() => {
    const c = document.querySelector('.leaflet-popup-content');
    const st = c.querySelector('.vrst');
    return { status: st.getAttribute('data-status'), label: st.textContent.replace(/^\S+\s/, '').trim(),
             title: c.querySelector('b').textContent, copy: !!c.querySelector('[data-copy]'), hash: location.hash };
  });
}

// A search with exactly one hit flies to that pin and opens its popup ~850 ms later (go(n, true)), and an open popup
// hides the open legend it overlaps (uncover). Dec 8: under CPU load that popup opened after the test had reopened the
// legend, so the next fill waited 30 s for a hidden search box. Wait for the popup, close it, then reopen the legend.
async function settleSearch(page) {
  if (await page.locator('#vrmap .leaflet-marker-icon').count() === 1) {
    await page.waitForSelector('#vrmap .leaflet-popup', { timeout: 10000 });
    await page.evaluate(() => document.querySelector('#vrmap .leaflet-popup-close-button').click());
    await page.waitForSelector('#vrmap .leaflet-popup', { state: 'detached', timeout: 5000 });
  }
  if (!(await page.locator('.vrlegend').evaluate(e => e.classList.contains('open')))) await page.click('.vrlegend .vrtoggle');
}

async function boxes(page, sel) {
  return page.$$eval(sel, els => els.filter(e => e.offsetParent !== null || getComputedStyle(e).position === 'fixed')
    .map(e => { const r = e.getBoundingClientRect(); return { w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10 }; })
    .filter(r => r.w > 0 && r.h > 0));
}

(async () => {
  if (!BASE) { console.error('--base is required'); process.exit(2); }
  const browser = await chromium.launch();

  for (const [lang, id] of [['en', 'capri-classic'], ['es', 'egg-tower']]) {
    await run(`popup-${lang}`, browser, {}, async page => {
      const info = await openPin(page, BASE + MAP[lang], id);
      if (!info.copy) throw new Error('no Copy link button in the popup');
      await page.screenshot({ path: path.join(SHOTS, `map-${lang}-iphone.png`) });
      return Object.assign({ id }, info);
    });
  }

  await run('search-es-accents-typo', browser, {}, async page => {
    await page.goto(BASE + MAP.es, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.click('.vrlegend .vrtoggle');
    const all = await page.locator('#vrmap .leaflet-marker-icon').count();
    const out = { all };
    for (const q of ['peluqueria', 'PELUQEURIA', 'peluqeria']) {
      await page.fill('.vrsearch', '');
      await page.fill('.vrsearch', q);
      await page.waitForTimeout(150);
      out[q] = await page.$$eval('#vrmap .leaflet-marker-icon', els => els.map(e => e.getAttribute('title')));
      if (!out[q].some(t => /Barnacle Beauties/.test(t))) throw new Error(`"${q}" did not find Barnacle Beauties: ${out[q].join(', ')}`);
      if (out[q].length >= all) throw new Error(`"${q}" did not filter (${out[q].length}/${all})`);
      await settleSearch(page);
    }
    await page.fill('.vrsearch', 'gta 6');
    await page.waitForTimeout(150);
    out.fillerOnly = await page.locator('#vrmap .leaflet-marker-icon').count();
    if (out.fillerOnly !== all) throw new Error('filler words alone should not filter the map');
    return out;
  });

  await run('search-en-typo', browser, {}, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.click('.vrlegend .vrtoggle');
    await page.fill('.vrsearch', 'tatoo');   // one letter missing
    await page.waitForTimeout(150);
    const titles = await page.$$eval('#vrmap .leaflet-marker-icon', els => els.map(e => e.getAttribute('title')));
    if (!titles.some(t => /Inked Mermaid/.test(t))) throw new Error('"tatoo" did not find The Inked Mermaid: ' + titles.join(', '));
    return { titles };
  });

  await run('fullscreen', browser, {}, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .vrfs');
    const vp = page.viewportSize();
    await page.click('#vrmap .vrfs');
    await page.waitForTimeout(500);
    const on = await page.evaluate(() => {
      const el = document.getElementById('vrmap'), r = el.getBoundingClientRect();
      return { native: document.fullscreenElement === el, css: el.classList.contains('vrfull'), w: r.width, h: r.height,
               top: r.top, pressed: document.querySelector('#vrmap .vrfs').getAttribute('aria-pressed') };
    });
    if (!(on.native || on.css)) throw new Error('full screen did not turn on');
    if (on.w < vp.width * 0.95 || on.h < vp.height * 0.95) throw new Error(`map not full screen: ${on.w}x${on.h} in ${vp.width}x${vp.height}`);
    await page.click('#vrmap .vrfs');
    await page.waitForTimeout(500);
    const off = await page.evaluate(() => {
      const el = document.getElementById('vrmap'), r = el.getBoundingClientRect();
      return { native: !!document.fullscreenElement, css: el.classList.contains('vrfull'), h: r.height,
               scroll: document.body.classList.contains('vrnoscroll') };
    });
    if (off.native || off.css || off.scroll) throw new Error('full screen did not turn off: ' + JSON.stringify(off));
    // CSS fallback (no Fullscreen API, like iPhone Safari)
    await page.evaluate(() => { const el = document.getElementById('vrmap'); el.requestFullscreen = undefined; el.webkitRequestFullscreen = undefined; });
    await page.click('#vrmap .vrfs');
    await page.waitForTimeout(300);
    const fb = await page.evaluate(() => { const el = document.getElementById('vrmap'), r = el.getBoundingClientRect();
      return { css: el.classList.contains('vrfull'), native: !!document.fullscreenElement, w: r.width, h: r.height }; });
    if (!fb.css || fb.native || fb.w < vp.width * 0.95 || fb.h < vp.height * 0.95) throw new Error('CSS fallback failed: ' + JSON.stringify(fb));
    await page.keyboard.press('Escape');
    await page.waitForTimeout(200);
    const esc = await page.evaluate(() => document.getElementById('vrmap').classList.contains('vrfull'));
    if (esc) throw new Error('Escape did not leave the CSS full screen');
    return { on, off, fallback: fb };
  });

  await run('tap-targets', browser, {}, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.waitForTimeout(300);
    const zoomedOut = await page.evaluate(() => document.getElementById('vrmap').classList.contains('vrsmall'));
    const icons = await boxes(page, '#vrmap .leaflet-marker-icon');
    const dots = await boxes(page, '#vrmap .leaflet-marker-icon b');
    const controls = await boxes(page, '#vrmap .vrfs, #vrmap .leaflet-control-zoom a, #vrmap .vrtoggle');
    // reported, not failed: zoomed out, pins whose centre another pin covers (no clustering yet: zoom in to separate them)
    await page.locator('#vrmap').scrollIntoViewIfNeeded();
    const coveredMarkers = await page.evaluate(() => {
      const m = document.getElementById('vrmap').getBoundingClientRect();
      return [].slice.call(document.querySelectorAll('#vrmap .leaflet-marker-icon')).filter(e => {
        const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
        if (x < m.left || x > m.right || y < m.top || y > m.bottom) return false;
        const h = document.elementFromPoint(x, y);
        return h && !(h === e || e.contains(h)) && !!h.closest('.leaflet-marker-icon');
      }).length;
    });
    await page.evaluate(() => { location.hash = ''; });
    await openPin(page, BASE + MAP.en, 'giant-crab');
    const popup = await boxes(page, '.leaflet-popup-content button');
    const min = l => l.reduce((m, b) => Math.min(m, b.w, b.h), Infinity);   // smaller side of the smallest target
    // hit test (lesson L-walkthrough-blind-qa): what a finger at the centre of each control hits must be that control
    const covered = await page.evaluate(() => [].slice.call(document.querySelectorAll(
      '#vrmap .vrfs, #vrmap .leaflet-control-zoom a, #vrmap .vrtoggle, .leaflet-popup-content button')).filter(e => {
        // a map button a popup overlaps steps aside while it is open (popup-clear-of-controls checks it comes back)
        if (getComputedStyle(e).visibility === 'hidden') return false;
        const r = e.getBoundingClientRect(), h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return !(h && (h === e || e.contains(h)));
      }).map(e => e.className || e.tagName));
    const r = { zoomedOut, markers: icons.length, minMarker: min(icons), minDot: min(dots), minControl: min(controls),
                minPopupButton: min(popup), coveredControls: covered, coveredMarkersZoomedOut: coveredMarkers };
    if (!zoomedOut) throw new Error('expected the zoomed-out (clustered) view on a phone');
    for (const k of ['minMarker', 'minDot', 'minControl', 'minPopupButton']) if (!(r[k] >= 24)) throw new Error(`${k} = ${r[k]} px < 24`);
    if (covered.length) throw new Error('covered controls: ' + covered.join(', '));
    return r;
  });

  // zoomed out on a phone many pins overlap: a tap there must zoom in (no popup for whichever pin is on top), and
  // after at most a few taps the covered pin itself is what a finger hits, and its popup opens. Dec 23: pins that never
  // separate (same spot) open the "pins here" chooser from zoom 4 instead; its row for the covered pin opens its popup.
  await run('crowded-pin-tap', browser, {}, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.locator('#vrmap').scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    const where = title => page.evaluate(t => {
      const e = [].slice.call(document.querySelectorAll('#vrmap .leaflet-marker-icon')).filter(x => x.getAttribute('title') === t)[0];
      if (!e) return null;
      const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, h = document.elementFromPoint(x, y);
      return { x, y, hit: !!h && (h === e || e.contains(h)) };
    }, title);
    const cov = await page.evaluate(() => {
      const m = document.getElementById('vrmap').getBoundingClientRect();
      const e = [].slice.call(document.querySelectorAll('#vrmap .leaflet-marker-icon')).filter(x => {
        const r = x.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        if (cx < m.left + 40 || cx > m.right - 40 || cy < m.top + 80 || cy > m.bottom - 30) return false;
        const h = document.elementFromPoint(cx, cy);
        return h && !(h === x || x.contains(h)) && h.closest('.leaflet-marker-icon');
      })[0];
      return e ? { title: e.getAttribute('title'), n: e.querySelector('b').textContent } : null;
    });
    if (!cov) return { note: 'no overlapping pins in the zoomed-out view' };
    const covered = cov.title;
    const taps = [];
    for (let i = 0; i < 4; i++) {
      const w = await where(covered);
      if (!w) throw new Error('pin vanished: ' + covered);
      await page.mouse.click(w.x, w.y);
      await page.waitForTimeout(700);
      const rows = await page.$$eval('.leaflet-popup [data-pick]', els => els.map(e => e.getAttribute('data-pick')));
      if (rows.length) {   // the "pins here" chooser: its row for the covered pin must open that pin's popup
        if (rows.indexOf(cov.n) < 0) throw new Error(`the chooser does not list #${cov.n} (${covered}): ${rows.join(', ')}`);
        await page.click(`.leaflet-popup [data-pick="${cov.n}"]`);
        await page.waitForTimeout(400);
      }
      const popup = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b ? b.textContent : null; });
      taps.push({ hitTarget: w.hit, popup, chooser: rows.length ? rows : null });
      if (popup) break;
      await page.locator('#vrmap').scrollIntoViewIfNeeded();
    }
    const last = taps[taps.length - 1];
    if (taps[0].popup) throw new Error('the first tap on overlapping pins opened a popup (' + taps[0].popup + ') instead of zooming in');
    if (!last.popup || last.popup.indexOf(covered.replace(/ \(approximate area\)$/, '')) < 0) throw new Error(`covered pin "${covered}" never opened: ` + JSON.stringify(taps));
    return { covered, taps };
  });

  // Dec 23 (docs/proposals/map-overlap-INVESTIGATION.md option C): pins on the very same spot (studio/mapoverlap.py
  // KNOWN) never separate. From zoom 4 a tap there opens the "pins here" chooser: 44 px rows, found state shown, each
  // row opens that pin's normal popup; #anchor links, found state and the counter are unchanged.
  await run('pins-here-chooser', browser, {}, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    const pair = await page.evaluate(() => {
      const ps = JSON.parse(document.getElementById('vrpins').textContent).pins;
      for (const a of ps) for (const b of ps) if (a.n < b.n && a.x === b.x && a.y === b.y && a.cat !== 'places' && b.cat !== 'places') return [a, b];
      return null;
    });
    if (!pair) return { note: 'no two pins share a spot' };
    const [A, B] = pair;
    const anchor = await openPin(page, BASE + MAP.en, A.id);          // the #anchor of a stacked pin opens that pin
    if (anchor.title.indexOf(A.n + '. ') !== 0) throw new Error(`#${A.id} opened "${anchor.title}"`);
    await page.click('.leaflet-popup-content [data-found]');            // mark A found (the popup closes)
    await page.waitForTimeout(400);
    const counter = () => page.evaluate(() => document.querySelector('.vrlegend .vrcount').textContent);
    const before = { counter: await counter(), found: await page.evaluate(() => localStorage.getItem('vr-map-found')) };
    const at = await page.evaluate(n => {
      const e = [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].filter(x => x.querySelector('b').textContent === String(n))[0];
      const r = e.getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    }, A.n);
    await page.touchscreen.tap(at.x, at.y);
    await page.waitForSelector('.leaflet-popup [data-pick]', { timeout: 5000 });
    await page.waitForTimeout(300);
    const ch = await page.evaluate(() => [...document.querySelectorAll('.leaflet-popup [data-pick]')].map(b => {
      const r = b.getBoundingClientRect();
      return { n: b.getAttribute('data-pick'), h: r.height, w: r.width, found: !!b.querySelector('.vrok'), text: b.textContent };
    }));
    await page.screenshot({ path: path.join(SHOTS, 'map-chooser-iphone.png') });
    const rowA = ch.filter(r => r.n === String(A.n))[0], rowB = ch.filter(r => r.n === String(B.n))[0];
    if (!rowA || !rowB) throw new Error(`chooser rows ${ch.map(r => r.n).join(', ')} miss #${A.n} or #${B.n}`);
    if (ch.some(r => r.h < 44)) throw new Error('chooser rows under 44 px: ' + JSON.stringify(ch));
    if (!rowA.found || rowB.found) throw new Error('found state wrong in the chooser: ' + JSON.stringify(ch));
    await page.click(`.leaflet-popup [data-pick="${B.n}"]`);
    await page.waitForTimeout(400);
    const pop = await page.evaluate(() => { const c = document.querySelector('.leaflet-popup-content');
      return { title: c.querySelector('b').textContent, rows: c.querySelectorAll('[data-pick]').length, mark: !!c.querySelector('[data-found]') }; });
    if (pop.title.indexOf(B.n + '. ') !== 0 || pop.rows || !pop.mark) throw new Error('the row did not open the normal popup: ' + JSON.stringify(pop));
    const after = { counter: await counter(), found: await page.evaluate(() => localStorage.getItem('vr-map-found')) };
    if (after.counter !== before.counter || after.found !== before.found) throw new Error('the chooser changed progress: ' + JSON.stringify({ before, after }));
    return { pair: [A.id, B.id], a: String(A.n), b: String(B.n), anchor: anchor.title, rows: ch, popup: pop.title, counter: after.counter };
  });

  // Dec 23 (option B): zoomed out, one tap on two pins that only separate past zoom 4 now zooms in far enough to give
  // them room (the tap-to-zoom used to stop at 4, leaving them stacked); then each opens its own popup
  // (serviceWorkers off: with Playwright 1.49 on GitHub sw.js answers the second load, so the made-up pin pair never arrives)
  await run('tap-zoom-past-4', browser, { ctx: { serviceWorkers: 'block' } }, async (page, ctx) => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.locator('#vrmap').scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    const findPair = () => page.evaluate(() => {   // closer than 24 px at zoom 4, apart at 6, no third pin that close
      const D = JSON.parse(document.getElementById('vrpins').textContent), ps = D.pins;
      const d4 = (a, b) => Math.hypot((a.x - b.x) * D.w, (a.y - b.y) * D.h) / 2;
      const best = [];
      for (const a of ps) for (const b of ps) {
        if (a.n >= b.n) continue;
        const d = d4(a, b);
        if (d > 6 && d < 24 && ps.every(c => c === a || c === b || (d4(a, c) >= 24 && d4(b, c) >= 24))) best.push([a, b, d]);
      }
      best.sort((x, y) => x[2] - y[2]);
      return best.length ? { a: best[0][0], b: best[0][1], d4: best[0][2] } : null;
    });
    let pair = await findPair(), made = false;
    if (!pair) {   // Dec 26: no real pair is that close any more; put the last pin next to the most isolated one, in this page only
      await ctx.route(BASE + MAP.en, async route => {
        const r = await route.fetch(), html = await r.text();
        const body = html.replace(/(<script[^>]*id="vrpins"[^>]*>)([\s\S]*?)(<\/script>)/, (m, open, json, close) => {
          const D = JSON.parse(json), ps = D.pins, d4 = (a, b) => Math.hypot((a.x - b.x) * D.w, (a.y - b.y) * D.h) / 2;
          const room = a => Math.min(...ps.filter(c => c !== a).map(c => d4(a, c)));
          const [A, B] = ps.slice().sort((x, y) => room(y) - room(x));
          B.x = A.x + 14 * 2 / D.w; B.y = A.y;
          return open + JSON.stringify(D).replace(/</g, '\\u003c') + close;
        });
        await route.fulfill({ response: r, body });
      });
      await page.goto('about:blank');
      await page.goto(BASE + MAP.en, { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon');
      await page.locator('#vrmap').scrollIntoViewIfNeeded();
      await page.waitForTimeout(300);
      pair = await findPair(); made = true;
      if (!pair) throw new Error('the made-up pin pair is not on the map');
    }
    const pos = n => page.evaluate(num => {
      const e = [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].filter(x => x.querySelector('b').textContent === String(num))[0];
      const m = document.getElementById('vrmap').getBoundingClientRect(), r = e.getBoundingClientRect();
      const x = r.left + r.width / 2, y = r.top + r.height / 2, h = document.elementFromPoint(x, y);
      return { x, y, inMap: x > m.left && x < m.right && y > m.top && y < m.bottom, hit: !!h && (h === e || e.contains(h)) };
    }, n);
    const taps = [];
    let apart = 0;
    for (let i = 0; i < 4; i++) {
      const pa = await pos(pair.a.n);
      if (!pa.inMap) throw new Error(`#${pair.a.n} left the map view after a tap`);
      await page.touchscreen.tap(pa.x, pa.y);
      await page.waitForTimeout(800);
      const st = await page.evaluate(() => ({ popup: !!document.querySelector('.leaflet-popup'), chooser: !!document.querySelector('.leaflet-popup [data-pick]') }));
      const [p1, p2] = [await pos(pair.a.n), await pos(pair.b.n)];
      apart = Math.hypot(p1.x - p2.x, p1.y - p2.y);
      taps.push(Object.assign({ apart: Math.round(apart * 10) / 10 }, st));
      if (st.chooser) throw new Error('the chooser opened for pins a zoom can separate: ' + JSON.stringify(taps));
      if (st.popup) await page.evaluate(() => document.querySelector('#vrmap .leaflet-popup-close-button').click());
      if (apart >= 24) break;
    }
    if (apart < 24) throw new Error(`#${pair.a.n} and #${pair.b.n} still ${apart} px apart after the taps: ` + JSON.stringify(taps));
    const opened = [];
    for (const p of [pair.a, pair.b]) {      // now each one is its own target
      await page.waitForTimeout(300);
      const q = await pos(p.n);
      if (!q.hit) throw new Error(`#${p.n} is still covered`);
      await page.touchscreen.tap(q.x, q.y);
      await page.waitForTimeout(600);
      const t = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b ? b.textContent : ''; });
      if (t.indexOf(p.n + '. ') !== 0) throw new Error(`a tap on #${p.n} opened "${t}"`);
      opened.push(t);
      await page.evaluate(() => document.querySelector('#vrmap .leaflet-popup-close-button').click());
    }
    return { made, pair: [pair.a.id, pair.b.id], apartAtZoom4: Math.round(pair.d4 * 10) / 10, taps, opened };
  });

  // Dec 23 (map-overlap-INVESTIGATION.md "tests before release"): EVERY pin opens by tapping where it is drawn, from
  // the opening view; a chooser row counts as one more tap; a pin under a map button or off-screen is panned to (as a
  // person would) and counted. ~1 min per language, so only with --all-pins (run it before a map release).
  if (args.indexOf('--all-pins') >= 0) {
    for (const lang of ['en', 'es']) {
      await run(`every-pin-by-tap-${lang}`, browser, {}, async (page, ctx) => {
        await ctx.addInitScript(() => {   // keep a handle on the Leaflet map to reset the view between pins
          let real;
          Object.defineProperty(window, 'L', { configurable: true, get() { return real; }, set(v) {
            real = v; const f = v.map; v.map = function () { const m = f.apply(this, arguments); window.__vrmap = m; return m; }; } });
        });
        await page.goto(BASE + MAP[lang], { waitUntil: 'load' });
        await page.waitForSelector('#vrmap .leaflet-marker-icon');
        await page.locator('#vrmap').scrollIntoViewIfNeeded();
        await page.waitForTimeout(400);
        await page.evaluate(() => { const m = window.__vrmap; window.__init = { c: m.getCenter(), z: m.getZoom() }; });
        const pins = await page.evaluate(() => JSON.parse(document.getElementById('vrpins').textContent).pins.map(p => p.n));
        const res = [];
        for (const n of pins) {
          await page.evaluate(() => { const m = window.__vrmap; m.closePopup(); m.setView(window.__init.c, window.__init.z, { animate: false }); });
          await page.waitForTimeout(120);
          let taps = 0, pans = 0, ok = false, why = '', chooser = false;
          for (let i = 0; i < 7 && !ok && !why; i++) {
            const at = await page.evaluate(num => {
              const e = [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].filter(x => x.querySelector('b').textContent === String(num))[0];
              if (!e) return null;
              const m = document.getElementById('vrmap').getBoundingClientRect(), r = e.getBoundingClientRect();
              const x = r.left + r.width / 2, y = r.top + r.height / 2, inMap = x > m.left + 2 && x < m.right - 2 && y > m.top + 2 && y < m.bottom - 2;
              const h = inMap ? document.elementFromPoint(x, y) : null;
              return { x, y, ok: inMap && !!(h && h.closest('.leaflet-marker-icon')) };
            }, n);
            if (!at) { why = 'marker missing'; break; }
            if (!at.ok) {
              if (++pans > 2) { why = 'off-screen or under a map button'; break; }
              await page.evaluate(num => { const m = window.__vrmap, p = JSON.parse(document.getElementById('vrpins').textContent).pins[num - 1];
                m.panTo(m.unproject([p.x * 5775, p.y * 7900], 5), { animate: false }); }, n);
              await page.waitForTimeout(120);
              continue;
            }
            await page.touchscreen.tap(at.x, at.y);
            taps++;
            await page.waitForTimeout(450);
            const st = await page.evaluate(() => {
              const pop = document.querySelector('.leaflet-popup');
              if (!pop) return null;
              const rows = [...pop.querySelectorAll('[data-pick]')].map(b => b.getAttribute('data-pick'));
              const b = pop.querySelector('.leaflet-popup-content b');
              return { rows, title: rows.length ? '' : (b ? b.textContent : '') };
            });
            if (!st) continue;
            if (st.rows.length) {
              if (st.rows.indexOf(String(n)) < 0) { why = 'not in the chooser: ' + st.rows.join(','); break; }
              await page.click(`.leaflet-popup [data-pick="${n}"]`);
              taps++; chooser = true;
              await page.waitForTimeout(250);
              st.title = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b ? b.textContent : ''; });
            }
            if (st.title.indexOf(n + '. ') === 0) ok = true; else why = 'opened ' + st.title;
          }
          res.push({ n, ok, taps, pans, chooser, why: ok ? '' : (why || 'no popup') });
        }
        const failed = res.filter(r => !r.ok), dist = {};
        res.filter(r => r.ok).forEach(r => { dist[r.taps] = (dist[r.taps] || 0) + 1; });
        if (failed.length) throw new Error('pins that a tap cannot open: ' + JSON.stringify(failed));
        return { pins: res.length, taps: dist, viaChooser: res.filter(r => r.chooser).map(r => r.n), panned: res.filter(r => r.pans).map(r => r.n) };
      });
    }
  }

  await run('copy-link', browser, { ctx: { permissions: ['clipboard-read', 'clipboard-write'] } }, async page => {
    await openPin(page, BASE + MAP.en, 'ufo-abduction');
    await page.click('.leaflet-popup-content [data-copy]');
    await page.waitForTimeout(300);
    const r = await page.evaluate(async () => ({ clip: await navigator.clipboard.readText(),
      btn: document.querySelector('.leaflet-popup-content [data-copy]').textContent }));
    if (!/\/guides\/gta-6-map-leonida-places\/#ufo-abduction$/.test(r.clip)) throw new Error('clipboard has ' + r.clip);
    if (!/✓/.test(r.btn)) throw new Error('button says ' + r.btn);
    return r;
  });

  await run('copy-link-fallback', browser, { noClipboard: true }, async page => {
    await openPin(page, BASE + MAP.es, 'ufo-abduction');
    await page.click('.leaflet-popup-content [data-copy]');
    await page.waitForTimeout(300);
    const v = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content .vrcopybox'); return b ? b.value : null; });
    if (!v || !/\/es\/guias\/mapa-gta-6\/#ufo-abduction$/.test(v)) throw new Error('no text fallback with the link: ' + v);
    return { value: v };
  });

  // Approximate pins (the build sets "ap": 1 from the registry) get a dashed ring. A real one when the data has any;
  // otherwise a SYNTHETIC copy of the page where one pin carries the flag.
  await run('approximate-pin-ring', browser, {}, async (page, ctx) => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    const real = await page.evaluate(() => JSON.parse(document.getElementById('vrpins').textContent).pins.filter(p => p.ap).map(p => p.id));
    const synthetic = !real.length, id = real[0] || 'giant-crab';
    if (synthetic) {
      await ctx.route(BASE + MAP.en, async r => {
        const res = await r.fetch();
        await r.fulfill({ response: res, body: (await res.text()).replace('"id": "giant-crab",', '"id": "giant-crab", "ap": 1,') });
      });
    }
    await page.goto('about:blank');
    await page.goto(BASE + MAP.en + '#' + id, { waitUntil: 'load' });
    await page.waitForSelector('.leaflet-popup-content .vrst');
    await page.waitForTimeout(500);
    const r = await page.evaluate(pid => {
      const D = JSON.parse(document.getElementById('vrpins').textContent), p = D.pins.filter(x => x.id === pid)[0];
      const m = [].slice.call(document.querySelectorAll('#vrmap .leaflet-marker-icon')).filter(e => e.getAttribute('title') === p.t + ' (approximate area)')[0];
      const exact = document.querySelector('#vrmap .leaflet-marker-icon:not(.vrapprox) b');
      return { approxPins: D.pins.filter(x => x.ap).length, approxMarkers: document.querySelectorAll('#vrmap .vrapprox').length,
               found: !!m, cls: !!m && m.classList.contains('vrapprox'), title: m ? m.getAttribute('title') : null,
               ring: m ? getComputedStyle(m, '::after').borderTopStyle : null, dot: m ? getComputedStyle(m.querySelector('b')).borderTopStyle : null,
               exact: exact ? getComputedStyle(exact).borderTopStyle : null };
    }, id);
    await page.click('.leaflet-popup-close-button');   // the ring is under the open popup
    await page.focus('#vrmap');
    for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowDown');   // Leaflet keyboard pan: the pin moves up into view
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(SHOTS, synthetic ? 'synthetic-approximate-pin-demo.png' : 'approximate-pin-iphone.png') });
    if (!r.cls || r.ring !== 'dashed' || r.dot !== 'dashed' || r.exact !== 'solid' || r.approxMarkers !== r.approxPins) {
      throw new Error('approximate pin not drawn as approximate: ' + JSON.stringify(r));
    }
    return Object.assign({ id, synthetic }, r);
  });

  await run('old-pin-link', browser, {}, async page => {   // shared #pin-id links keep opening the pin
    const info = await openPin(page, BASE + MAP.en, 'giant-crab');
    if (!/Giant Crab|crab/i.test(info.title)) throw new Error('#giant-crab opened ' + info.title);
    return info;
  });

  if (OLD) {
    await run('backup-from-today-imports-into-v2', browser, {}, async (page, ctx) => {
      const ids = ['ufo-abduction', 'giant-crab', 'capri-classic'];
      for (const id of ids) {   // today's site: mark found through the real popup button
        await page.goto('about:blank');
        await page.goto(OLD + MAP.en + '#' + id, { waitUntil: 'load' });
        await page.waitForSelector(`.leaflet-popup-content [data-found="${id}"]`, { timeout: 8000 });
        // Dec 31: pressed in the page, not by position. This check is about the backup file. On the day the UFO was
        // "Today's spot" its popup got one line taller and the retired map's credit line covered the button (the current
        // map keeps it free: real taps on it are checked elsewhere in this file).
        await page.evaluate(i => document.querySelector(`.leaflet-popup-content [data-found="${i}"]`).click(), id);
        await page.waitForTimeout(150);
      }
      await page.goto(OLD + PROGRESS.en, { waitUntil: 'load' });
      await page.evaluate(() => { const d = document.querySelector('#vrme-export').closest('details'); if (d) d.open = true; });   // the new look keeps Backup closed
      const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#vrme-export')]);
      const file = path.join(OUT, 'backup-today.json');
      await dl.saveAs(file);
      const backup = JSON.parse(fs.readFileSync(file, 'utf8'));
      const v2 = await ctx.browser().newContext(PHONE);
      await v2.addInitScript(() => { try { localStorage.setItem('vr-no-count', '1'); } catch (e) {} });
      await v2.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());
      const p2 = await v2.newPage();
      watch(p2, 'backup-import');
      await p2.goto(BASE + PROGRESS.en, { waitUntil: 'load' });
      await p2.setInputFiles('#vrme-import', file);
      await p2.waitForFunction(() => /import/i.test(document.getElementById('vrme-msg').textContent));
      const msg = await p2.textContent('#vrme-msg');
      await p2.goto(BASE + MAP.en, { waitUntil: 'load' });
      await p2.waitForSelector('#vrmap .leaflet-marker-icon');
      await p2.waitForTimeout(300);
      const after = await p2.evaluate(() => ({ stored: Object.keys(JSON.parse(localStorage.getItem('vr-map-found') || '{}')).sort(),
        counter: (document.querySelector('.vrlegend .vrcount') || {}).textContent, done: document.querySelectorAll('#vrmap .vrdone').length }));
      await v2.close();
      const want = ids.slice().sort();
      if (JSON.stringify(backup.found.slice().sort()) !== JSON.stringify(want)) throw new Error('export from today has ' + backup.found);
      if (JSON.stringify(after.stored) !== JSON.stringify(want)) throw new Error('v2 storage has ' + after.stored);
      if (!/\b3\//.test(after.counter || '')) throw new Error('v2 counter says ' + after.counter);
      if (after.done !== 3) throw new Error('v2 shows ' + after.done + ' found markers, want 3');
      return { backup: { app: backup.app, v: backup.v, found: backup.found }, msg, after };
    });
  }

  // Dec 7 live audit (tools/live_audit.js): saved progress of the wrong shape stopped the whole map; a save the browser
  // refused looked saved; popups near the top slid under the map's controls (phones) or the open Layers panel (desktop).
  await run('saved-data-of-the-wrong-shape', browser, {}, async (page, ctx) => {
    await ctx.addInitScript(() => { try { if (!sessionStorage.getItem('vr-seeded')) { sessionStorage.setItem('vr-seeded', '1');
      localStorage.setItem('vr-map-found', 'null'); localStorage.setItem('vr-map-saved', '{broken'); localStorage.setItem('vr-map-chapter', '"x"'); } } catch (e) {} });
    await page.goto(BASE + MAP.en + '#giant-crab', { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 8000 });
    await page.waitForSelector('.leaflet-popup-content [data-found]', { timeout: 8000 });
    const markers = await page.locator('#vrmap .leaflet-marker-icon').count();
    await page.click('.leaflet-popup-content [data-found]');
    await page.waitForTimeout(300);
    const st = await page.evaluate(() => ({ found: localStorage.getItem('vr-map-found'), keptAside: localStorage.getItem('vr-map-saved-unreadable'),
      counter: (document.querySelector('.vrlegend .vrcount') || {}).textContent }));
    if (st.found !== '{"giant-crab":1}') throw new Error('found progress after marking: ' + st.found);
    if (JSON.parse(st.keptAside || 'null') !== '{broken') throw new Error('unreadable favourites were not kept aside: ' + st.keptAside);
    return Object.assign({ markers }, st);
  });
  await run('failed-save-warns', browser, {}, async (page, ctx) => {
    await ctx.addInitScript(() => { const set = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) { if (/^vr-map/.test(k)) throw new DOMException('full', 'QuotaExceededError'); return set.call(this, k, v); }; });
    await page.goto(BASE + MAP.en + '#giant-crab', { waitUntil: 'load' });
    await page.waitForSelector('.leaflet-popup-content [data-found]', { timeout: 8000 });
    const before = await page.locator('.vrwarn').count();
    await page.click('.leaflet-popup-content [data-found]');
    await page.waitForSelector('.vrwarn', { timeout: 3000 });
    const w = await page.evaluate(() => ({ n: document.querySelectorAll('.vrwarn').length, links: document.querySelectorAll('.vrwarn a').length,
      text: document.querySelector('.vrwarn').textContent, counter: (document.querySelector('.vrlegend .vrcount') || {}).textContent }));
    if (before || w.n !== 1 || w.links || !/until you close this page/.test(w.text)) throw new Error('warning: ' + JSON.stringify(w));
    if (!/\b1\//.test(w.counter || '')) throw new Error('this visit lost the spot it marked: ' + w.counter);
    return w;
  });
  const DESKTOP = { viewport: { width: 1366, height: 900 }, deviceScaleFactor: 1, isMobile: false, hasTouch: false,
    userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36' };
  const SMALL = (() => { const d = Object.assign({}, devices['iPhone SE']); delete d.defaultBrowserType; return d; })();
  // Dec 7 live audit (desktop): the always-open Layers panel hid 26-42 of the 52 pins on laptop screens at first view
  await run('desktop-panel-leaves-the-pins-clickable', browser, { ctx: DESKTOP }, async page => {
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await page.locator('#vrmap').scrollIntoViewIfNeeded();
    await page.waitForTimeout(400);
    const r = await page.evaluate(() => {
      let under = 0, total = 0;
      document.querySelectorAll('#vrmap .leaflet-marker-icon').forEach(e => {
        const q = e.getBoundingClientRect(), h = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
        total++;
        if (h && h.closest('.leaflet-control')) under++;
      });
      const t = document.querySelector('.vrlegend .vrtoggle'), tr = t.getBoundingClientRect();
      return { under, total, toggle: tr.width > 0 && tr.height >= 24, expanded: t.getAttribute('aria-expanded') };
    });
    if (r.under > 2 || !r.toggle || r.expanded !== 'false') throw new Error('panel: ' + JSON.stringify(r));
    await page.click('.vrlegend .vrtoggle');          // one click opens search + layers
    await page.fill('.vrlegend .vrsearch', 'giant crab');
    await page.waitForSelector('.leaflet-popup-content', { timeout: 4000 });
    r.searchOpened = await page.evaluate(() => document.querySelector('.leaflet-popup-content b').textContent);
    return r;
  });
  for (const [label, extra] of [['phone', {}], ['small-phone', { ctx: SMALL }], ['desktop', { ctx: DESKTOP }]]) {
    await run(`popup-clear-of-controls-${label}`, browser, extra, async page => {
      await page.goto(BASE + MAP.en, { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon');
      await page.locator('#vrmap').scrollIntoViewIfNeeded();
      await page.waitForTimeout(400);
      const at = t => page.evaluate(tt => {   // a pin's centre, only where a tap really lands on it
        const e = [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].filter(x => x.getAttribute('title') === tt)[0];
        if (!e) return null;
        const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, h = document.elementFromPoint(x, y);
        return h && (h === e || e.contains(h)) ? { x, y } : null;
      }, t);
      const titles = await page.evaluate(() => [...document.querySelectorAll('#vrmap .leaflet-marker-icon')]
        .map(e => ({ t: e.getAttribute('title'), y: e.getBoundingClientRect().top })).sort((a, b) => a.y - b.y).map(p => p.t));
      const seen = [];
      for (const t of titles) {    // the pins nearest the top first: their popups have the least room
        if (seen.length >= 3) break;
        const p = await at(t);
        if (!p) continue;
        if (label === 'desktop') await page.mouse.click(p.x, p.y); else await page.touchscreen.tap(p.x, p.y);
        await page.waitForTimeout(900);
        const c = await page.evaluate(() => {
          const pop = document.querySelector('.leaflet-popup');
          if (!pop) return null;
          const m = document.getElementById('vrmap').getBoundingClientRect(), r = pop.getBoundingClientRect();
          const x = pop.querySelector('.leaflet-popup-close-button'), xr = x.getBoundingClientRect(), xh = document.elementFromPoint(xr.x + xr.width / 2, xr.y + xr.height / 2);
          const b = pop.querySelector('.leaflet-popup-content b'), br = b.getBoundingClientRect(), bh = document.elementFromPoint(br.x + 4, br.y + br.height / 2);
          return { title: b.textContent, closeOk: !!xh && (xh === x || x.contains(xh)), titleOk: !!bh && pop.contains(bh),
                   inMap: r.top >= m.top - 1 && r.bottom <= m.bottom + 1 && r.left >= m.left - 1 && r.right <= m.right + 1 };
        });
        if (!c) continue;   // a tap on crowded pins zooms in instead (crowded-pin-tap)
        seen.push(c);
        if (!(c.closeOk && c.titleOk && c.inMap)) throw new Error('popup covered or cut: ' + JSON.stringify(c));
        await page.click('.leaflet-popup-close-button');
        await page.waitForTimeout(500);
        if (await page.evaluate(() => [...document.querySelectorAll('#vrmap .leaflet-control')].some(e => e.style.visibility === 'hidden'))) {
          throw new Error('map controls stayed hidden after the popup closed');
        }
      }
      if (!seen.length) throw new Error('no popup opened');
      return { popups: seen };
    });
  }

  let axe = null;
  try { axe = require.resolve('axe-core'); } catch (e) { axe = null; }
  checks.push({ name: 'axe-core', ok: true, data: { skipped: !axe, note: axe ? 'available but not run by this script' : 'axe-core is not installed locally: accessibility scan not run' } });
  checks.push({ name: 'console-errors', ok: consoleErrors.length === 0, error: consoleErrors.join(' | ').slice(0, 1500), data: { errors: consoleErrors } });

  await browser.close();
  const ok = checks.every(c => c.ok);
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify({ ok, base: BASE, old: OLD || null, checks }, null, 1));
  console.log(JSON.stringify({ ok, failed: checks.filter(c => !c.ok).map(c => c.name + ': ' + c.error) }));
  process.exit(ok ? 0 : 1);
})().catch(e => { console.error(e); process.exit(1); });
