// Live visitor audit of the PUBLIC website (Dec 7 "post-update live application audit"): desktop, iPhone-sized and
// Android-sized Chromium (Playwright device emulation: NOT real Safari/WebKit or a real phone), real taps/typing/pinch.
//
//   node tools/live_audit.js --base https://vicereplay.com --out DIR [--old http://127.0.0.1:8802] [--site-dir ../vicereplay-site]
//                            [--only pages,map,progress,pwa,slow]
//
// Privacy + safety: every check runs in a fresh browser context (empty storage); progress is synthetic, never a real
// visitor's; the "don't count me" switch is set and the analytics beacon + /e/ counters are blocked, so runs never count
// as visits or feature use. --old serves an earlier build (pre-v2) for the real old-format progress migration test.
// Writes DIR/result.json ({ok, sections: {name: [{name, ok, error, data}]}}) and screenshots to DIR/shots/.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const http = require('http');
const path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const BASE = (opt('--base', 'https://vicereplay.com') || '').replace(/\/$/, '');
const OLD = (opt('--old', '') || '').replace(/\/$/, '');
const OUT = opt('--out', 'live-audit-out');
const ONLY = (opt('--only', 'pages,map,progress,pwa,slow') || '').split(',');
const SITE_DIR = opt('--site-dir', '');   // a checkout of the deployed commit: the update-prompt check serves it locally
const SHOTS = path.join(OUT, 'shots');
fs.mkdirSync(SHOTS, { recursive: true });

const strip = d => { const x = Object.assign({}, d); delete x.defaultBrowserType; return x; };
const PROFILES = {
  desktop: { viewport: { width: 1366, height: 900 }, deviceScaleFactor: 2 },
  iphone: strip(devices['iPhone 13']),
  android: strip(devices['Pixel 7']),
};
const MAP = { en: '/guides/gta-6-map-leonida-places/', es: '/es/guias/mapa-gta-6/' };
const PROG = { en: '/progress/', es: '/es/progreso/' };
const PAGES = [
  ['home-en', '/'], ['home-es', '/es/'], ['map-en', MAP.en], ['map-es', MAP.es], ['map-hub', '/map/'],
  ['cat-places', '/map/places/'], ['cat-wildlife', '/map/wildlife/'], ['cat-modshops', '/map/mod-shops/'],
  ['cat-es-lugares', '/es/mapa/lugares/'], ['cat-es-fauna', '/es/mapa/fauna/'], ['cat-es-talleres', '/es/mapa/talleres-de-tuneo/'],
  ['progress-en', PROG.en], ['progress-es', PROG.es], ['guide-atm', '/guides/gta-6-atm-robbery/'],
  ['guide-es-cajeros', '/es/guias/robar-cajeros-gta-6/'], ['ps5pro', '/guides/gta-6-ps5-pro-worth-it/'],
  ['ps5pro-es', '/es/guias/ps5-pro-gta-6-vale-la-pena/'], ['gear', '/gear/'], ['gift', '/guides/gta-6-gift-guide/'],
  ['patch-en', '/guides/gta-6-patch-notes/'], ['patch-es', '/es/guias/gta-6-notas-del-parche/'], ['offline', '/offline/'],
];
const BLOCK = /cloudflareinsights|\/e\/[a-z-]+\//;
const sections = {};
const sleep = ms => new Promise(r => setTimeout(r, ms));

const PERF_INIT = () => {
  window.__vr = { lcp: 0, cls: 0 };
  try {
    new PerformanceObserver(l => { for (const e of l.getEntries()) window.__vr.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
    new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__vr.cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
  } catch (e) { /* not supported */ }
};

async function context(browser, profile, extra = {}) {
  const ctx = await browser.newContext(Object.assign({}, PROFILES[profile], extra.ctx || {}));
  await ctx.addInitScript(() => { try { localStorage.setItem('vr-no-count', '1'); } catch (e) { /* storage blocked */ } });
  await ctx.addInitScript(PERF_INIT);
  for (const s of extra.init || []) await ctx.addInitScript(s.fn, s.arg);
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own test runs (Nov 30 privacy rule)
  return ctx;
}

function watch(page, sink) {
  const origin = new URL(BASE).origin;
  page.on('console', m => { if (m.type() === 'error') sink.push('console: ' + m.text().slice(0, 200)); });
  page.on('pageerror', e => sink.push('pageerror: ' + String(e.message || e).slice(0, 200)));
  page.on('response', r => { if (r.status() >= 400 && r.url().startsWith(origin) && !BLOCK.test(r.url())) sink.push(`http ${r.status()}: ${r.url()}`); });
  page.on('requestfailed', r => { const u = r.url(), why = (r.failure() || {}).errorText || '';
    if (/\/img\/map\//.test(u) && /ERR_ABORTED/.test(why)) return;   // Leaflet cancels tiles it no longer needs while zooming
    if (u.startsWith(origin) && !BLOCK.test(u)) sink.push('failed: ' + u + ' ' + ((r.failure() || {}).errorText || '')); });
}

async function check(section, name, fn) {
  (sections[section] = sections[section] || []);
  const t0 = Date.now();
  try {
    const data = await fn();
    sections[section].push({ name, ok: !(data && data.__fail), error: data && data.__fail ? data.__fail : undefined, data: data || {}, ms: Date.now() - t0 });
  } catch (e) {
    sections[section].push({ name, ok: false, error: String(e.message || e).slice(0, 500), ms: Date.now() - t0 });
  }
  const last = sections[section][sections[section].length - 1];
  console.log(`[${last.ok ? 'PASS' : 'FAIL'}] ${section}/${name}${last.error ? ': ' + last.error.slice(0, 160) : ''}`);
}

async function shot(page, name, full = false) {
  const file = path.join(SHOTS, name + '.jpg');
  await page.screenshot({ path: file, type: 'jpeg', quality: 70, fullPage: full });
  return path.relative(OUT, file);
}

// Everything a visitor notices on a page without interacting: layout, text size, tap targets, overlaps, speed.
async function pageFacts(page, phone) {
  return page.evaluate(phone => {
    const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
      return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0; };
    const desc = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
    const small = [];
    for (const el of document.querySelectorAll('body *')) {
      if (!vis(el) || el.closest('.leaflet-container,svg')) continue;
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2)) continue;
      const fs = parseFloat(getComputedStyle(el).fontSize);
      if (fs < 12) small.push({ el: desc(el), px: fs, text: el.textContent.trim().slice(0, 40) });
    }
    const t24 = [], t44 = [];
    if (phone) {
      for (const el of document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button]')) {
        if (!vis(el) || el.closest('.leaflet-marker-pane,.leaflet-popup')) continue;
        const cs = getComputedStyle(el);
        if (cs.display === 'inline' && el.closest('p,li,td,figcaption,.sources,.lede,.note,.meta,small,h1,h2,h3')) continue;   // WCAG 2.5.8 inline-text exception
        const r = el.getBoundingClientRect();
        const item = { el: desc(el), w: Math.round(r.width), h: Math.round(r.height), text: (el.getAttribute('aria-label') || el.textContent || el.value || '').trim().slice(0, 30) };
        if (r.width < 24 || r.height < 24) t24.push(item); else if (r.width < 44 || r.height < 44) t44.push(item);
      }
    }
    const fixed = [...document.querySelectorAll('body *')].filter(el => ['fixed', 'sticky'].includes(getComputedStyle(el).position) && vis(el));
    const overlaps = [];
    for (let i = 0; i < fixed.length; i++) for (let j = i + 1; j < fixed.length; j++) {
      const a = fixed[i], b = fixed[j];
      if (a.contains(b) || b.contains(a)) continue;
      const r1 = a.getBoundingClientRect(), r2 = b.getBoundingClientRect();
      const x = Math.min(r1.right, r2.right) - Math.max(r1.left, r2.left), y = Math.min(r1.bottom, r2.bottom) - Math.max(r1.top, r2.top);
      if (x > 4 && y > 4) overlaps.push([desc(a), desc(b)]);
    }
    const nav = performance.getEntriesByType('navigation')[0] || {};
    const res = performance.getEntriesByType('resource');
    const vp = document.querySelector('meta[name=viewport]');
    return {
      title: document.title, lang: document.documentElement.lang, h1: (document.querySelector('h1') || {}).textContent || '',
      overflowX: document.documentElement.scrollWidth - innerWidth,
      smallText: small.length, smallSample: small.slice(0, 4), tap24: t24.length, tap24Sample: t24.slice(0, 5), tap44: t44.length, tap44Sample: t44.slice(0, 5),
      fixedOverlaps: overlaps.slice(0, 5),
      zoomBlocked: !!(vp && /user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b/.test(vp.content)),
      ttfb: Math.round(nav.responseStart || 0), dcl: Math.round(nav.domContentLoadedEventEnd || 0), load: Math.round(nav.loadEventEnd || 0),
      lcp: Math.round((window.__vr || {}).lcp || 0), cls: +(((window.__vr || {}).cls || 0).toFixed(3)),
      requests: res.length + 1, kb: Math.round((res.reduce((s, r) => s + (r.transferSize || 0), 0) + (nav.transferSize || 0)) / 1024),
      hreflang: [...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => l.hreflang),
    };
  }, phone);
}

async function pagesSection(browser) {
  for (const profile of Object.keys(PROFILES)) {
    const ctx = await context(browser, profile);
    for (const [name, url] of PAGES) {
      await check('pages', `${profile}/${name}`, async () => {
        const errs = [];
        const page = await ctx.newPage();
        watch(page, errs);
        const resp = await page.goto(BASE + url, { waitUntil: 'load', timeout: 45000 });
        await sleep(1500);
        const f = await pageFacts(page, profile !== 'desktop');
        f.status = resp ? resp.status() : 0;
        f.shot = await shot(page, `${profile}-${name}`);
        f.errors = errs;
        await page.close();
        const bad = [];
        if (f.status !== 200) bad.push('status ' + f.status);
        if (f.overflowX > 2) bad.push('sideways scroll ' + f.overflowX + 'px');
        if (errs.length) bad.push(errs.length + ' error(s): ' + errs[0]);
        if (f.tap24) bad.push(f.tap24 + ' tap target(s) under 24 px');
        if (f.zoomBlocked) bad.push('viewport blocks zoom');
        if (bad.length) f.__fail = bad.join('; ');
        return f;
      });
    }
    await ctx.close();
  }
}

// ---- Map interactions (real taps, typing, two-finger pinch) ----
async function markers(page) {
  return page.$$eval('#vrmap .leaflet-marker-icon', els => els.filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).display !== 'none' && getComputedStyle(e).opacity !== '0'; })
    .map(e => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height }; }));
}

async function reachablePin(page, minTop = 0) {   // the highest pin whose centre a tap really lands on
  return page.evaluate(minTop => {
    const m = document.getElementById('vrmap').getBoundingClientRect();
    const l = [...document.querySelectorAll('#vrmap .leaflet-marker-icon')].map(e => {
      const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, h = document.elementFromPoint(x, y);
      return { title: e.getAttribute('title'), x, y, ok: !!h && (h === e || e.contains(h)) && y > m.top + minTop && y < Math.min(m.bottom, innerHeight) - 10 };
    }).filter(p => p.ok).sort((a, b) => a.y - b.y);
    return l[0] || null;
  }, minTop);
}

async function popupGeometry(page) {   // is the popup inside the map, with its place name and × really reachable?
  return page.evaluate(() => {
    const pop = document.querySelector('.leaflet-popup');
    if (!pop) return { open: false };
    const m = document.getElementById('vrmap').getBoundingClientRect(), r = pop.getBoundingClientRect();
    const x = pop.querySelector('.leaflet-popup-close-button'), xr = x.getBoundingClientRect(), xh = document.elementFromPoint(xr.x + xr.width / 2, xr.y + xr.height / 2);
    const b = pop.querySelector('.leaflet-popup-content b'), br = b.getBoundingClientRect(), bh = document.elementFromPoint(br.x + 4, br.y + br.height / 2);
    return { open: true, title: b.textContent, closeOk: !!xh && (xh === x || x.contains(xh)), titleOk: !!bh && pop.contains(bh),
             inMap: r.top >= m.top - 1 && r.bottom <= m.bottom + 1 && r.left >= m.left - 1 && r.right <= m.right + 1 };
  });
}

async function closePopup(page) {
  const x = await page.$('.leaflet-popup-close-button');
  if (x) { await x.click().catch(() => {}); await sleep(400); }
}

async function openLegend(page) {   // phones (and, from the Dec 7 fix, page-column maps on desktop): the panel starts closed
  const st = await page.evaluate(() => { const l = document.querySelector('.vrlegend'), t = l.querySelector('.vrtoggle');
    return { open: l.classList.contains('open'), toggle: !!t && t.getBoundingClientRect().width > 0 }; });
  if (!st.open && st.toggle) { await page.locator('.vrlegend .vrtoggle').click(); await sleep(300); }
}

async function pinch(page, ctx, out = true) {
  const box = await page.locator('#vrmap').boundingBox();
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
  const cdp = await ctx.newCDPSession(page);
  const pts = d => [{ x: cx - d, y: cy, id: 0 }, { x: cx + d, y: cy, id: 1 }];
  const [a, b] = out ? [30, 130] : [130, 30];
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: pts(a) });
  for (let i = 1; i <= 10; i++) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: pts(a + (b - a) * i / 10) }); await sleep(30); }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await sleep(900);
}

async function mapSection(browser) {
  for (const profile of ['iphone', 'android', 'desktop']) {
    const phone = profile !== 'desktop';
    for (const lang of ['en', 'es']) {
      const ctx = await context(browser, profile);
      const page = await ctx.newPage();
      const errs = [];
      watch(page, errs);
      const tag = `${profile}/${lang}`;
      await check('map', `${tag}/load`, async () => {
        const t0 = Date.now();
        await page.goto(BASE + MAP[lang], { waitUntil: 'domcontentloaded', timeout: 45000 });
        await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
        const firstMarkerMs = Date.now() - t0;
        await page.locator('#vrmap').scrollIntoViewIfNeeded();
        await sleep(800);
        const m = await markers(page);
        return { firstMarkerMs, visibleMarkers: m.length, shot: await shot(page, `${profile}-${lang}-map-loaded`) };
      });
      await check('map', `${tag}/marker-${phone ? 'tap' : 'click'}`, async () => {
        let t = null;   // a pin a finger really lands on; overlapping pins zoom in on the first tap, so tap again (max 3)
        for (let i = 0; i < 3 && !(await page.$('.leaflet-popup-content')); i++) {
          t = await reachablePin(page);
          if (!t) return { __fail: 'no reachable pin' };
          if (phone) await page.touchscreen.tap(t.x, t.y); else await page.mouse.click(t.x, t.y);
          await page.waitForSelector('.leaflet-popup-content', { timeout: 1800 }).catch(() => null);
        }
        await page.waitForSelector('.leaflet-popup-content', { timeout: 4000 });
        await sleep(600);
        const g = await popupGeometry(page);
        const s = await shot(page, `${profile}-${lang}-popup`);
        await closePopup(page);
        const data = Object.assign({ pin: t.title, shot: s }, g);
        if (!(g.closeOk && g.titleOk && g.inMap)) data.__fail = 'popup cut off or under the map buttons: ' + JSON.stringify(g);
        return data;
      });
      if (phone) {
        await check('map', `${tag}/pinch-zoom`, async () => {
          await page.locator('#vrmap').scrollIntoViewIfNeeded();
          const before = await markers(page);
          const spread = l => { const xs = l.map(p => p.x), ys = l.map(p => p.y); return Math.max(...xs) - Math.min(...xs) + Math.max(...ys) - Math.min(...ys); };
          const s0 = spread(before);
          await pinch(page, ctx, true);
          const after = await markers(page);
          const s1 = after.length >= 2 ? spread(after) : 0;
          const zoomedIn = after.length < before.length || s1 > s0 * 1.2;
          await pinch(page, ctx, false);
          const back = await markers(page);
          const pageScale = await page.evaluate(() => (window.visualViewport || {}).scale || 1);
          const data = { markersBefore: before.length, markersAfterPinchOut: after.length, spreadBefore: Math.round(s0), spreadAfter: Math.round(s1), markersAfterPinchIn: back.length, pageScale };
          if (!zoomedIn) data.__fail = 'two-finger pinch did not zoom the map';
          if (pageScale > 1.05) data.__fail = (data.__fail ? data.__fail + '; ' : '') + 'pinch zoomed the whole page instead of the map';
          return data;
        });
      }
      await check('map', `${tag}/search`, async () => {
        await openLegend(page);
        const all = await page.locator('#vrmap .leaflet-marker-icon').count();
        const input = page.locator('.vrsearch').first();
        await input.click();
        await input.fill('');
        await input.type(lang === 'es' ? 'cangrejo' : 'giant crab', { delay: 40 });
        await sleep(1800);   // one match: the map flies to it and opens it
        const titles = await page.$$eval('#vrmap .leaflet-marker-icon', els => els.map(e => e.getAttribute('title')));
        let opened = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b ? b.textContent : null; });
        if (!opened && titles.length) {   // several matches: tap the first one
          const t = await reachablePin(page);
          if (t) { if (phone) await page.touchscreen.tap(t.x, t.y); else await page.mouse.click(t.x, t.y); await sleep(900); }
          opened = await page.evaluate(() => { const b = document.querySelector('.leaflet-popup-content b'); return b ? b.textContent : null; });
        }
        const s = await shot(page, `${profile}-${lang}-search`);
        const layersButton = await page.evaluate(() => { const t = document.querySelector('.vrtoggle'); return !t || getComputedStyle(t).display === 'none' || getComputedStyle(t).visibility !== 'hidden'; });
        await closePopup(page);
        await openLegend(page);
        await page.locator('.vrsearch').first().fill('');
        await sleep(400);
        const restored = await page.locator('#vrmap .leaflet-marker-icon').count();
        const data = { all, matches: titles.length, opened, layersButtonStillThere: layersButton, restoredAfterClearing: restored, shot: s };
        if (!titles.length || titles.length >= all) data.__fail = `search kept ${titles.length}/${all} pins`;
        else if (!/crab|cangrejo/i.test(opened || '')) data.__fail = 'search result did not open: ' + opened;
        else if (!layersButton) data.__fail = 'the Layers & search button disappeared under the result';
        else if (restored !== all) data.__fail = `clearing the search showed ${restored}/${all} pins`;
        return data;
      });
      await check('map', `${tag}/filters`, async () => {
        await closePopup(page);
        await openLegend(page);
        const toggles = page.locator('.vrlegend input[type=checkbox][data-cat]');
        const n = await toggles.count();
        if (!n) return { __fail: 'no category toggles found' };
        const count = () => page.locator('#vrmap .leaflet-marker-icon').count();
        const c0 = await count();
        await toggles.first().click();
        await sleep(400);
        const c1 = await count();
        await toggles.first().click();
        await sleep(400);
        const c2 = await count();
        const data = { toggles: n, before: c0, afterOff: c1, afterOn: c2 };
        if (!(c1 < c0 && c2 === c0)) data.__fail = 'category toggle did not hide and restore its markers';
        if (phone) await page.locator('.vrlegend .vrtoggle').click().catch(() => {});
        return data;
      });
      await check('map', `${tag}/language-switch`, async () => {
        const other = lang === 'en' ? 'es' : 'en';
        const link = page.locator(`header a, nav a`).filter({ hasText: new RegExp('^' + other.toUpperCase() + '$') }).first();
        await link.scrollIntoViewIfNeeded();
        await Promise.all([page.waitForURL(u => new URL(u).pathname === MAP[other], { timeout: 20000 }), phone ? link.tap() : link.click()]);
        await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
        const u = new URL(page.url()).pathname;
        await page.goBack({ waitUntil: 'domcontentloaded' });
        await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
        const back = new URL(page.url()).pathname;
        return back === MAP[lang] ? { landed: u, backTo: back } : { landed: u, backTo: back, __fail: 'Back did not return to ' + MAP[lang] };
      });
      await check('map', `${tag}/errors`, async () => (errs.length ? { errors: errs, __fail: errs.length + ' error(s)' } : { errors: [] }));
      await ctx.close();
    }
  }
  // Back navigation as a visitor moves around: home -> map -> 3 pins -> category page, then the Back button.
  for (const profile of ['iphone', 'android']) {
    await check('map', `${profile}/back-navigation`, async () => {
      const ctx = await context(browser, profile);
      const page = await ctx.newPage();
      await page.goto(BASE + '/', { waitUntil: 'load' });
      await page.goto(BASE + MAP.en, { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon');
      for (const q of ['crab', 'ufo', 'skunk']) {   // one match each: the map flies to it and opens it (#pin-id)
        await openLegend(page);
        const input = page.locator('.vrsearch').first();
        await input.fill('');
        await input.type(q, { delay: 20 });
        await sleep(1800);
        await closePopup(page);
      }
      const afterPins = page.url();
      await page.goto(BASE + '/map/places/', { waitUntil: 'load' });
      const trail = [];
      for (let i = 0; i < 6; i++) {
        await page.goBack({ waitUntil: 'domcontentloaded' }).catch(() => null);
        await sleep(500);
        trail.push(new URL(page.url()).pathname + new URL(page.url()).hash);
        if (new URL(page.url()).pathname === '/') break;
      }
      const markersBack = trail.some(t => t.startsWith(MAP.en));
      await ctx.close();
      const presses = trail.length;
      const data = { afterPins: new URL(afterPins).hash, trail, backPressesToHome: presses };
      if (!markersBack) data.__fail = 'Back from a category page did not return to the map';
      else if (presses > 3) data.__fail = `Back needed ${presses} presses to leave the map (each pin added a history entry)`;
      return data;
    });
  }
}

// ---- Progress preservation ----
async function dumpStorage(page) {
  return page.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^vr-(map|track|me)/.test(k)) o[k] = localStorage.getItem(k); } return o; });
}
const seedOnce = data => { try { if (!localStorage.getItem('vr-audit-seeded')) { for (const k in data) localStorage.setItem(k, data[k]); localStorage.setItem('vr-audit-seeded', '1'); } } catch (e) {} };

async function progressSection(browser) {
  let oldData = null;
  if (OLD) {
    await check('progress', 'old-version-progress-made-on-the-pre-v2-site', async () => {
      const ctx = await context(browser, 'iphone');
      const page = await ctx.newPage();
      for (const id of ['ufo-abduction', 'giant-crab', 'capri-classic']) {
        await page.goto('about:blank');
        await page.goto(OLD + MAP.en + '#' + id, { waitUntil: 'load' });
        await page.waitForSelector(`.leaflet-popup-content [data-found="${id}"]`, { timeout: 8000 });
        await page.click(`.leaflet-popup-content [data-found="${id}"]`);
        await sleep(150);
      }
      await page.goto('about:blank');
      await page.goto(OLD + MAP.en + '#skunk-ape', { waitUntil: 'load' });
      await page.waitForSelector('.leaflet-popup-content [data-fav="skunk-ape"]', { timeout: 8000 });
      await page.click('.leaflet-popup-content [data-fav="skunk-ape"]');
      await page.goto(OLD + PROG.en, { waitUntil: 'load' });
      const chap = page.locator('#vrme-chap');
      if (await chap.count()) { await chap.selectOption({ index: 3 }).catch(() => {}); }
      const veh = page.locator('[data-veh]').first();
      if (await veh.count()) { await veh.scrollIntoViewIfNeeded(); await veh.click(); }
      await sleep(300);
      oldData = await dumpStorage(page);
      await ctx.close();
      return { keys: Object.keys(oldData), data: oldData };
    });
  }
  const seed = oldData || {   // fallback: the documented old formats (object of id -> 1)
    'vr-map-found': JSON.stringify({ 'ufo-abduction': 1, 'giant-crab': 1, 'capri-classic': 1 }),
    'vr-map-saved': JSON.stringify({ 'skunk-ape': 1 }), 'vr-map-chapter': '3', 'vr-track-vehicles': JSON.stringify({}),
  };
  const found = Object.keys(JSON.parse(seed['vr-map-found'] || '{}'));
  for (const profile of ['iphone', 'android']) {
    await check('progress', `${profile}/old-progress-shows-on-the-live-site-and-survives-reloads`, async () => {
      const ctx = await context(browser, profile, { init: [{ fn: seedOnce, arg: seed }] });
      const page = await ctx.newPage();
      const errs = [];
      watch(page, errs);
      await page.goto(BASE + MAP.en, { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon');
      await sleep(500);
      const map = await page.evaluate(() => ({ done: document.querySelectorAll('#vrmap .vrdone').length, counter: (document.querySelector('.vrlegend .vrcount') || {}).textContent }));
      await page.goto(BASE + PROG.en, { waitUntil: 'load' });
      await sleep(500);
      const prog = await page.evaluate(() => ({ count: (document.getElementById('vrme-count') || {}).textContent, saved: (document.getElementById('vrme-saved') || {}).textContent || '',
        chap: (document.getElementById('vrme-chap') || {}).value, owned: document.querySelectorAll('[data-veh]:checked, [data-veh][aria-pressed=true]').length }));
      const s = await shot(page, `${profile}-progress-migrated`, true);
      await page.reload({ waitUntil: 'load' });
      await sleep(400);
      const after = await dumpStorage(page);
      await ctx.close();
      const lost = Object.keys(seed).filter(k => {
        if (!(k in after)) return true;
        try { const a = JSON.parse(seed[k]), b = JSON.parse(after[k]); return typeof a === 'object' && a ? Object.keys(a).some(x => !(x in b)) : String(a) !== String(b); } catch (e) { return seed[k] !== after[k]; }
      });
      const data = { map, prog, keptKeys: Object.keys(after), lost, shot: s, errors: errs };
      const bad = [];
      if (map.done !== found.length) bad.push(`map shows ${map.done} found, want ${found.length}`);
      if (lost.length) bad.push('lost after load/reload: ' + lost.join(', '));
      if (errs.length) bad.push(errs[0]);
      if (bad.length) data.__fail = bad.join('; ');
      return data;
    });
  }
  await check('progress', 'export-from-live-then-import-into-a-new-phone', async () => {
    const ctx = await context(browser, 'android', { init: [{ fn: seedOnce, arg: seed }] });
    const page = await ctx.newPage();
    await page.goto(BASE + PROG.en, { waitUntil: 'load' });
    await page.evaluate(() => { const d = document.querySelector('#vrme-export').closest('details'); if (d) d.open = true; });   // the new look keeps Backup closed
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#vrme-export')]);
    const file = path.join(OUT, 'backup-live.json');
    await dl.saveAs(file);
    const before = await dumpStorage(page);
    await ctx.close();
    const ctx2 = await context(browser, 'iphone');
    const p2 = await ctx2.newPage();
    await p2.goto(BASE + PROG.en, { waitUntil: 'load' });
    await p2.setInputFiles('#vrme-import', file);
    await p2.waitForFunction(() => /import/i.test(document.getElementById('vrme-msg').textContent));
    const msg = await p2.textContent('#vrme-msg');
    const after = await dumpStorage(p2);
    await ctx2.close();
    const keys = o => Object.keys(JSON.parse(o || '{}')).sort().join(',');
    const same = keys(before['vr-map-found']) === keys(after['vr-map-found']) && keys(before['vr-map-saved']) === keys(after['vr-map-saved'])
      && keys(before['vr-track-vehicles']) === keys(after['vr-track-vehicles']) && String(before['vr-map-chapter'] || '') === String(after['vr-map-chapter'] || '');
    const backup = JSON.parse(fs.readFileSync(file, 'utf8'));
    return same ? { msg, backup: { app: backup.app, v: backup.v, found: backup.found.length, saved: backup.saved.length, vehicles: (backup.vehicles || []).length, chapter: backup.chapter } }
      : { msg, before, after, __fail: 'imported progress differs from the export' };
  });
  await check('progress', 'import-merges-and-never-erases-existing-progress', async () => {
    const ctx = await context(browser, 'iphone', { init: [{ fn: seedOnce, arg: { 'vr-map-found': JSON.stringify({ 'skunk-ape': 1 }) } }] });
    const page = await ctx.newPage();
    await page.goto(BASE + PROG.en, { waitUntil: 'load' });
    const file = path.join(OUT, 'backup-small.json');
    fs.writeFileSync(file, JSON.stringify({ app: 'vicereplay-progress', v: 2, found: ['giant-crab'], saved: [] }));
    await page.setInputFiles('#vrme-import', file);
    await page.waitForFunction(() => /import/i.test(document.getElementById('vrme-msg').textContent));
    const after = Object.keys(JSON.parse((await dumpStorage(page))['vr-map-found'] || '{}')).sort();
    await ctx.close();
    return after.join() === 'giant-crab,skunk-ape' ? { after } : { after, __fail: 'import replaced instead of merging' };
  });
  await check('progress', 'bad-backup-file-is-refused-without-changes', async () => {
    const ctx = await context(browser, 'iphone', { init: [{ fn: seedOnce, arg: { 'vr-map-found': JSON.stringify({ 'skunk-ape': 1 }) } }] });
    const page = await ctx.newPage();
    await page.goto(BASE + PROG.en, { waitUntil: 'load' });
    const file = path.join(OUT, 'backup-bad.json');
    fs.writeFileSync(file, '{"not": "a backup"');
    await page.setInputFiles('#vrme-import', file);
    await sleep(500);
    const msg = await page.textContent('#vrme-msg');
    const after = (await dumpStorage(page))['vr-map-found'];
    await ctx.close();
    return after === JSON.stringify({ 'skunk-ape': 1 }) ? { msg } : { msg, after, __fail: 'a bad file changed saved progress' };
  });
  const blocked = () => { try { Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('blocked', 'SecurityError'); } }); } catch (e) {} };
  const full = () => { try { const set = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (/^vr-(map|track)/.test(k)) throw new DOMException('full', 'QuotaExceededError'); return set.call(this, k, v); }; } catch (e) {} };
  for (const [name, fn] of [['storage-blocked', blocked], ['storage-full', full]]) {
    await check('progress', name, async () => {
      const ctx = await context(browser, 'iphone', { init: [{ fn }] });
      const page = await ctx.newPage();
      const errs = [];
      watch(page, errs);
      await page.goto(BASE + MAP.en + '#giant-crab', { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 15000 });
      await page.waitForSelector('.leaflet-popup-content [data-found]', { timeout: 10000 });
      await page.click('.leaflet-popup-content [data-found]');   // the popup closes after marking (by design)
      await sleep(500);
      const onMap = await page.evaluate(() => ({ counter: (document.querySelector('.vrlegend .vrcount') || {}).textContent,
        warning: (document.querySelector('.vrwarn') || {}).textContent || null }));
      const mapShot = await shot(page, `iphone-map-${name}`);
      await page.goto(BASE + PROG.en, { waitUntil: 'load' });
      await sleep(400);
      const msg = ((await page.textContent('#vrme-msg').catch(() => '')) || '').trim();
      await ctx.close();
      const pageErrors = errs.filter(e => e.startsWith('pageerror'));
      const data = { mapCounterAfterMark: onMap.counter, mapWarning: onMap.warning, progressPageMsg: msg.slice(0, 160), mapShot, consoleErrors: errs };
      if (pageErrors.length) data.__fail = 'uncaught error: ' + pageErrors[0];
      else if (!onMap.warning) data.__fail = 'the map showed "' + onMap.counter + '" but warned nothing: the spot is lost when the tab closes';
      return data;
    });
  }
  await check('progress', 'corrupt-saved-data-does-not-crash', async () => {
    const ctx = await context(browser, 'iphone', { init: [{ fn: seedOnce, arg: { 'vr-map-found': '{broken', 'vr-map-saved': 'null', 'vr-map-chapter': '"x"' } }] });
    const page = await ctx.newPage();
    const errs = [];
    watch(page, errs);
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 15000 });
    await page.goto(BASE + PROG.en, { waitUntil: 'load' });
    await sleep(300);
    const stored = await dumpStorage(page);
    await ctx.close();
    const pe = errs.filter(e => e.startsWith('pageerror'));
    return pe.length ? { errors: errs, __fail: pe[0] } : { storedAfterViewing: stored };
  });
}

// ---- Companion app: manifest, iPhone/Android install signals, offline, updates, app navigation ----
async function pwaSection(browser) {
  await check('pwa', 'manifests-and-icons', async () => {
    const out = {};
    for (const [lang, home, mf] of [['en', '/', '/site.webmanifest'], ['es', '/es/', '/es/site.webmanifest']]) {
      const ctx = await context(browser, 'android');
      const page = await ctx.newPage();
      await page.goto(BASE + home, { waitUntil: 'load' });
      const head = await page.evaluate(() => ({
        manifest: (document.querySelector('link[rel=manifest]') || {}).href || null,
        appleIcon: (document.querySelector('link[rel=apple-touch-icon]') || {}).href || null,
        themeColor: (document.querySelector('meta[name=theme-color]') || {}).content || null,
        iosCapable: (document.querySelector('meta[name=apple-mobile-web-app-capable],meta[name=mobile-web-app-capable]') || {}).content || null,
        iosTitle: (document.querySelector('meta[name=apple-mobile-web-app-title]') || {}).content || null,
        iosStatusBar: (document.querySelector('meta[name=apple-mobile-web-app-status-bar-style]') || {}).content || null,
      }));
      const m = await (await page.request.get(BASE + mf)).json();
      const icons = [];
      for (const ic of m.icons || []) {
        const r = await page.request.get(new URL(ic.src, BASE + mf).href);
        icons.push({ src: ic.src, sizes: ic.sizes, purpose: ic.purpose || 'any', status: r.status(), type: r.headers()['content-type'] });
      }
      const apple = head.appleIcon ? (await page.request.get(head.appleIcon)).status() : null;
      out[lang] = { head, appleStatus: apple, manifest: { name: m.name, short_name: m.short_name, start_url: m.start_url, scope: m.scope, display: m.display, lang: m.lang, theme_color: m.theme_color, background_color: m.background_color, id: m.id }, icons };
      await ctx.close();
    }
    const bad = [];
    for (const l of ['en', 'es']) {
      const o = out[l];
      if (!o.head.manifest) bad.push(l + ': no manifest link');
      if (!o.head.appleIcon || o.appleStatus !== 200) bad.push(l + ': apple-touch-icon missing');
      if (!(o.icons.some(i => /192/.test(i.sizes)) && o.icons.some(i => /512/.test(i.sizes)))) bad.push(l + ': 192 + 512 icons');
      if (!o.icons.some(i => /maskable/.test(i.purpose))) bad.push(l + ': no maskable icon');
      if (o.icons.some(i => i.status !== 200)) bad.push(l + ': icon not loading');
      if (o.manifest.display !== 'standalone') bad.push(l + ': display ' + o.manifest.display);
    }
    if (bad.length) out.__fail = bad.join('; ');
    return out;
  });
  await check('pwa', 'iphone-add-to-home-screen-hint', async () => {
    // Real Safari has no beforeinstallprompt; remove it so the iPhone code path runs as it would on an iPhone.
    const ctx = await context(browser, 'iphone', { init: [{ fn: () => { try { delete Window.prototype.onbeforeinstallprompt; delete window.onbeforeinstallprompt; } catch (e) {} } }] });
    const page = await ctx.newPage();
    const res = {};
    for (const [lang, url] of [['en', '/'], ['es', '/es/'], ['en-progress', PROG.en]]) {
      await page.goto(BASE + url, { waitUntil: 'load' });
      await sleep(400);
      res[lang] = await page.evaluate(() => { const w = document.querySelector('.vr-inst'); return w ? w.textContent.trim().slice(0, 140) : null; });
    }
    res.shot = await shot(page, 'iphone-install-hint');
    await ctx.close();
    if (!res.en || !res.es) res.__fail = 'no Add to Home Screen hint on the home page';
    return res;
  });
  await check('pwa', 'offline-after-one-visit', async () => {
    const ctx = await context(browser, 'android');
    const page = await ctx.newPage();
    await page.goto(BASE + '/', { waitUntil: 'load' });
    await page.evaluate(() => navigator.serviceWorker.ready.then(() => true));
    await page.reload({ waitUntil: 'load' });
    const controlled = await page.evaluate(() => !!navigator.serviceWorker.controller);
    await page.goto(BASE + MAP.en, { waitUntil: 'load' });
    await page.waitForSelector('#vrmap .leaflet-marker-icon');
    await sleep(1500);
    await page.goto(BASE + PROG.en, { waitUntil: 'load' });
    await sleep(800);
    await ctx.setOffline(true);
    const r = {};
    await page.goto(BASE + MAP.en, { waitUntil: 'load' }).catch(e => { r.mapErr = String(e).slice(0, 120); });
    r.mapMarkers = await page.$$eval('#vrmap .leaflet-marker-icon', e => e.length).catch(() => 0);
    r.mapToast = await page.evaluate(() => (document.querySelector('.vr-toast') || {}).textContent || null).catch(() => null);
    r.mapShot = await shot(page, 'android-offline-map');
    await page.goto(BASE + PROG.en, { waitUntil: 'load' }).catch(() => {});
    r.progressH1 = await page.evaluate(() => (document.querySelector('h1') || {}).textContent || null).catch(() => null);
    await page.goto(BASE + '/guides/gta-6-cheats/', { waitUntil: 'load' }).catch(() => {});
    r.unvisited = await page.evaluate(() => ({ h1: (document.querySelector('h1') || {}).textContent, path: location.pathname })).catch(() => null);
    r.unvisitedShot = await shot(page, 'android-offline-unvisited');
    await ctx.setOffline(false);
    await ctx.close();
    r.controlledAfterReload = controlled;
    const bad = [];
    if (!controlled) bad.push('service worker not controlling the page after a reload');
    if (r.mapMarkers < 10) bad.push('offline map shows ' + r.mapMarkers + ' markers');
    if (!r.unvisited || !/offline|conexi/i.test(r.unvisited.h1 || '')) bad.push('unvisited page offline did not show the offline page');
    if (bad.length) r.__fail = bad.join('; ');
    return r;
  });
  await check('pwa', 'new-version-update-prompt', async () => {
    // Playwright cannot intercept a service worker's own script on the live site, so this runs on a local copy of the
    // deployed commit (--site-dir) whose sw.js gets a new version mid-test, exactly like a deploy would.
    if (!SITE_DIR) return { skipped: true, note: 'needs --site-dir <checkout of the deployed commit>' };
    let ver = null;
    const root = path.resolve(SITE_DIR);
    const TYPES = { '.html': 'text/html', '.js': 'application/javascript', '.css': 'text/css', '.json': 'application/json',
      '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg',
      '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.xml': 'application/xml', '.ico': 'image/x-icon', '.txt': 'text/plain' };
    const server = http.createServer((req, res) => {
      let u = decodeURIComponent(req.url.split('?')[0]);
      if (BLOCK.test(u)) { res.writeHead(204); return res.end(); }
      if (u.endsWith('/')) u += 'index.html';
      const f = path.resolve(root, '.' + path.posix.normalize(u));
      if (!f.startsWith(root + path.sep)) { res.writeHead(403); return res.end(); }
      fs.readFile(f, (err, body) => {
        if (err) { res.writeHead(404); return res.end(); }
        if (u === '/sw.js' && ver) body = Buffer.from(String(body).replace(/var V="[0-9a-f]+"/, `var V="${ver}"`));
        res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
        res.end(body);
      });
    });
    await new Promise(r => server.listen(0, '127.0.0.1', r));
    const local = `http://127.0.0.1:${server.address().port}`;
    const ctx = await context(browser, 'android');
    const page = await ctx.newPage();
    try {
    await page.goto(local + '/', { waitUntil: 'load' });
    await page.evaluate(() => navigator.serviceWorker.ready.then(() => true));
    await page.reload({ waitUntil: 'load' });
    const v = ((fs.readFileSync(path.join(root, 'sw.js'), 'utf8').match(/var V="([0-9a-f]+)"/) || [])[1]);
    ver = 'audit0000';
    await page.evaluate(() => navigator.serviceWorker.getRegistration().then(r => r && r.update()));
    const toast = await page.waitForSelector('.vr-toast button.go', { timeout: 15000 }).then(() => true).catch(() => false);
    const r = { liveVersion: v, promptShown: toast };
    if (toast) {
      r.shot = await shot(page, 'android-update-prompt');
      r.text = (await page.textContent('.vr-toast')).trim();
      await Promise.all([page.waitForNavigation({ timeout: 15000 }).catch(() => null), page.click('.vr-toast button.go')]);
      await sleep(800);
      r.cachesAfterUpdate = await page.evaluate(() => caches.keys());
      r.toastAfterReload = !!(await page.$('.vr-toast'));
      if (r.cachesAfterUpdate.some(k => k.startsWith('vr-shell-') && k !== 'vr-shell-audit0000')) r.__fail = 'old app cache kept: ' + r.cachesAfterUpdate;
    } else r.__fail = 'no update prompt when a new version was served';
    r.site = 'local copy of ' + SITE_DIR + ' (deployed commit)';
    return r;
    } finally { await ctx.close(); server.close(); }
  });
  for (const lang of ['en', 'es']) {
    await check('pwa', `installed-app-navigation-${lang}`, async () => {
      const ctx = await context(browser, 'iphone', { init: [{ fn: () => { try { Object.defineProperty(navigator, 'standalone', { get: () => true }); } catch (e) {} } }] });
      const page = await ctx.newPage();
      const errs = [];
      watch(page, errs);
      const H = lang === 'es' ? '/es/' : '/';
      await page.goto(BASE + H, { waitUntil: 'load' });
      await page.waitForSelector('.vr-bar', { timeout: 5000 });
      const labels = await page.$$eval('.vr-bar a, .vr-bar button', els => els.map(e => e.textContent.trim()));
      const trail = [];
      const M = lang === 'es' ? MAP.es : MAP.en, P = lang === 'es' ? PROG.es : PROG.en;
      await Promise.all([page.waitForURL(u => new URL(u).pathname === M, { timeout: 20000 }).catch(() => null), page.locator('.vr-bar a').nth(1).tap()]);  // Map
      await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 20000 });
      trail.push(new URL(page.url()).pathname);
      const mapShot = await shot(page, `iphone-app-${lang}-map`);
      const overlap = await page.evaluate(() => {   // the app bar must not cover the map's own controls
        const bar = document.querySelector('.vr-bar').getBoundingClientRect();
        return [...document.querySelectorAll('.leaflet-control a, .leaflet-control button, .vrfs')].filter(el => {
          const r = el.getBoundingClientRect(); return r.height > 0 && r.bottom > bar.top && r.top < bar.bottom; }).length;
      });
      await Promise.all([page.waitForURL(u => new URL(u).pathname === P, { timeout: 20000 }).catch(() => null), page.locator('.vr-bar a').nth(2).tap()]);  // Progress
      trail.push(new URL(page.url()).pathname);
      await Promise.all([page.waitForURL(u => new URL(u).pathname === M, { timeout: 20000 }).catch(() => null), page.locator('.vr-bar button').first().tap()]);  // Back
      await sleep(400);
      trail.push(new URL(page.url()).pathname);
      // Fullscreen map inside the app: the bar must not cover the full-screen map's controls.
      await page.goto(BASE + (lang === 'es' ? MAP.es : MAP.en), { waitUntil: 'load' });
      await page.waitForSelector('#vrmap .leaflet-marker-icon');
      let fsOverlap = null, fsShot = null;
      const fsBtn = page.locator('.vrfs').first();
      if (await fsBtn.count()) {
        await fsBtn.tap();
        await sleep(600);
        fsOverlap = await page.evaluate(() => {
          const bar = document.querySelector('.vr-bar'); if (!bar) return 0;
          const b = bar.getBoundingClientRect(), z = +getComputedStyle(bar).zIndex || 0;
          return [...document.querySelectorAll('.leaflet-control a, .leaflet-control button, .vrfs, .leaflet-control-attribution')].filter(el => {
            const r = el.getBoundingClientRect(); if (!(r.height > 0 && r.bottom > b.top && r.top < b.bottom)) return false;
            const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return hit && bar.contains(hit); }).length;
        });
        fsShot = await shot(page, `iphone-app-${lang}-fullscreen`);
        await fsBtn.tap().catch(() => {});
      }
      await ctx.close();
      const data = { labels, trail, controlsUnderBar: overlap, fullscreenControlsHiddenByBar: fsOverlap, mapShot, fsShot, errors: errs };
      const bad = [];
      if (trail[0] !== (lang === 'es' ? MAP.es : MAP.en)) bad.push('Map tab went to ' + trail[0]);
      if (trail[1] !== (lang === 'es' ? PROG.es : PROG.en)) bad.push('Progress tab went to ' + trail[1]);
      if (trail[2] !== trail[0]) bad.push('Back went to ' + trail[2]);
      if (overlap) bad.push(overlap + ' map control(s) under the app bar');
      if (fsOverlap) bad.push(fsOverlap + ' full-screen control(s) hidden by the app bar');
      if (errs.length) bad.push(errs[0]);
      if (bad.length) data.__fail = bad.join('; ');
      return data;
    });
  }
}

// ---- Loading on a mid-range phone network (Chromium throttling: ~1.6 Mbps down, 150 ms RTT, CPU 4x slower) ----
async function slowSection(browser) {
  for (const [name, url] of [['home-en', '/'], ['map-en', MAP.en], ['map-es', MAP.es], ['progress-en', PROG.en], ['cat-places', '/map/places/']]) {
    await check('slow', `android-slow4g/${name}`, async () => {
      const ctx = await context(browser, 'android');
      const page = await ctx.newPage();
      const cdp = await ctx.newCDPSession(page);
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
      await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
      const t0 = Date.now();
      await page.goto(BASE + url, { waitUntil: 'load', timeout: 90000 });
      const loadMs = Date.now() - t0;
      let markerMs = null;
      if (/map|mapa/.test(name)) { await page.waitForSelector('#vrmap .leaflet-marker-icon', { timeout: 60000 }); markerMs = Date.now() - t0; }
      await sleep(1500);
      const f = await page.evaluate(() => { const nav = performance.getEntriesByType('navigation')[0] || {}; const res = performance.getEntriesByType('resource');
        return { lcp: Math.round((window.__vr || {}).lcp || 0), cls: +(((window.__vr || {}).cls || 0).toFixed(3)), fcp: Math.round(((performance.getEntriesByName('first-contentful-paint')[0]) || {}).startTime || 0),
          kb: Math.round((res.reduce((s, r) => s + (r.transferSize || 0), 0) + (nav.transferSize || 0)) / 1024), requests: res.length + 1 }; });
      await ctx.close();
      const data = Object.assign({ loadMs, firstMarkerMs: markerMs }, f);
      if (f.lcp > 4000) data.__fail = 'LCP ' + f.lcp + ' ms (poor > 4000)';
      return data;
    });
  }
}

(async () => {
  const browser = await chromium.launch();
  const started = new Date().toISOString();
  try {
    if (ONLY.includes('pages')) await pagesSection(browser);
    if (ONLY.includes('map')) await mapSection(browser);
    if (ONLY.includes('progress')) await progressSection(browser);
    if (ONLY.includes('pwa')) await pwaSection(browser);
    if (ONLY.includes('slow')) await slowSection(browser);
  } finally {
    await browser.close();
    const all = Object.values(sections).flat();
    const result = { ok: all.every(c => c.ok), base: BASE, started, finished: new Date().toISOString(), engine: 'Chromium (Playwright device emulation)', passed: all.filter(c => c.ok).length, failed: all.filter(c => !c.ok).length, sections };
    fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(result, null, 1));
    console.log(`${result.passed} passed, ${result.failed} failed -> ${path.join(OUT, 'result.json')}`);
    process.exit(result.ok ? 0 : 1);
  }
})();
