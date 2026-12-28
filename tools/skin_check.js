/* Dec 28: checks the look (studio/skin/, docs/SKIN.md) on the BUILT site in Chromium, one mode per part.
   node tools/skin_check.js <built site> <mode>          -> last line = JSON {name: true | "what went wrong"}
   node tools/skin_check.js <built site> shots <folder> <pages, comma> <widths, comma> [full]   -> screenshots to look at
   Modes: base (every kind of page) and one per part. A part's mode is a file of its own, tools/skin_checks/<part>.js:
   module.exports = async t => {...}; t has check, open, eq, ok, WIDTHS, wide, contrast (example: MODES.cards below).
   Served locally with the pages' own security policy. Counters never leave this machine. */
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');   // sizes are counted as the host sends them: text zipped
const [, , SITE, MODE, ...REST] = process.argv, out = {};
const TYPE = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', jpg: 'image/jpeg',
  png: 'image/png', avif: 'image/avif', svg: 'image/svg+xml', woff2: 'font/woff2', webmanifest: 'application/manifest+json'};
const late = {fonts: 0};   // milliseconds the fonts take: a first visit on a slow line
const server = http.createServer((q, r) => {
  let f = path.join(SITE, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (f.endsWith('/')) f += 'index.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  const send = () => { r.writeHead(200, {'Content-Type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'Cache-Control': 'no-cache'}); r.end(fs.readFileSync(f)); };
  if (late.fonts && f.endsWith('.woff2')) setTimeout(send, late.fonts); else send();
});
const eq = (a, b, what) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(`${what}: ${JSON.stringify(a)} instead of ${JSON.stringify(b)}`); };
const ok = (v, what) => { if (!v) throw Error(what); };
const WIDTHS = [320, 390, 768, 1280, 1600];
const MODES = {}, EXTRA = path.join(__dirname, 'skin_checks');

/* in the page: sideways scroll, small targets, weak contrast, pictures */
const wide = () => document.documentElement.scrollWidth - document.documentElement.clientWidth;
const contrast = sel => {   // text on the nearest solid background; the lowest ratio of the elements given
  const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const rgb = s => (s.match(/[\d.]+/g) || []).map(Number);
  let low = [99, ''];
  for (const e of document.querySelectorAll(sel)) {
    if (!e.offsetParent || !e.textContent.trim()) continue;
    let b = e, bg = [13, 7, 23];
    while (b) { const c = rgb(getComputedStyle(b).backgroundColor); if (c.length === 3 || c[3] === 1) { bg = c.slice(0, 3); break; } b = b.parentElement; }
    const x = lum(rgb(getComputedStyle(e).color)), y = lum(bg), r = (Math.max(x, y) + .05) / (Math.min(x, y) + .05);
    if (r < low[0]) low = [Math.round(r * 100) / 100, e.className + ': ' + e.textContent.trim().slice(0, 40)];
  }
  return low;
};

(async () => {
  await new Promise(go => server.listen(0, '127.0.0.1', go));
  const BASE = `http://127.0.0.1:${server.address().port}`, browser = await chromium.launch();
  async function open(url, width = 390, o = {}) {   // a page in a fresh profile; close it with p.done()
    const touch = width < 800;
    const c = await browser.newContext({viewport: {width, height: o.height || (touch ? 844 : 900)}, isMobile: touch, hasTouch: touch, deviceScaleFactor: o.dpr || 1,
      javaScriptEnabled: !o.noJs, serviceWorkers: 'block', reducedMotion: 'reduce', ...o.ctx});
    if (o.seed) await c.addInitScript(x => { for (const k in x) localStorage.setItem(k, x[k]); }, o.seed);
    c.setDefaultTimeout(8000);
    await c.route(/cloudflareinsights|youtube/, r => r.fulfill({status: 200, contentType: 'text/javascript', body: ''}));
    await c.route(/\/e\/[a-z-]+\//, r => r.fulfill({status: 200, contentType: 'text/html', body: '<!doctype html><title>counted</title>'}));
    const p = await c.newPage();
    p.bad = []; p.got = [];
    p.on('pageerror', e => p.bad.push(e.message));
    p.on('console', m => { if (/Content Security|Refused/.test(m.text())) p.bad.push(m.text()); });
    p.on('response', async r => { if (r.status() >= 400) p.bad.push(r.status() + ' ' + r.url()); try { const b = await r.body(); p.got.push([new URL(r.url()).pathname, /html|css|javascript|json|svg/.test(r.headers()['content-type'] || '') ? zlib.gzipSync(b).length : b.length]); } catch (e) { /* aborted */ } });
    await p.addInitScript(() => { window.shift = 0; try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.shift += e.value; }).observe({type: 'layout-shift', buffered: true}); } catch (e) { /* old browser */ } });
    await p.goto(BASE + url, {waitUntil: 'load'});
    p.done = () => c.close();
    p.walk = async () => {   // to the end and back, so lazy pictures load
      const h = await p.evaluate(() => document.documentElement.scrollHeight);
      for (let y = 0; y < h; y += 600) { await p.evaluate(v => scrollTo(0, v), y); await p.waitForTimeout(40); }
      await p.waitForTimeout(250); await p.evaluate(() => scrollTo(0, 0)); return h;
    };
    return p;
  }
  async function check(name, fn) { try { await fn(); out[name] = true; } catch (e) { out[name] = String(e.message).slice(0, 900); } }
  const t = {check, open, eq, ok, WIDTHS, wide, contrast, late, all: REST[0] === 'all', SITE};

  MODES.base = async () => {
    const pages = ['/', '/es/', '/guides/', '/es/guias/', '/guides/gta-6-garage-codes/', '/es/guias/mapa-gta-6/', '/progress/', '/es/progreso/', '/night/', '/gear/', '/help/', '/links/', '/about/', '/es/respuestas/', '/404.html'];
    for (const w of WIDTHS) await check(`no sideways scroll, no errors at ${w}`, async () => {
      for (const u of pages) { const p = await open(u, w); const n = await p.evaluate(wide); const bad = p.bad.slice(); await p.done(); ok(n <= 0, `${u} is ${n} px too wide`); eq(bad, [], u); }
    });
  };

  MODES.cards = async () => {
    const lists = [['/guides/', 60], ['/es/guias/', 44], ['/', 8], ['/es/', 12], ['/guides/gta-6-masks/', 4], ['/es/guias/ovni-gta-6-vice-beach/', 4], ['/progress/', 1]];
    for (const [u, least] of lists) for (const w of [320, 390, 768, 1280, 1600]) await check(`cards on ${u} at ${w}`, async () => {
      const p = await open(u, w); await p.walk();
      const r = await p.evaluate(() => { const cs = [...document.querySelectorAll('.card.c')], one = [];
        for (const c of cs) { const b = c.getBoundingClientRect(), v = c.querySelector('.cp').getBoundingClientRect(), x = c.querySelector('.ct').getBoundingClientRect(), i = c.querySelector('img');
          if (b.height < 44) one.push('low card'); if (v.width < 60 || v.height < 60) one.push('small picture'); if (i && !i.naturalWidth) one.push('no picture ' + i.src);
          if (i && i.alt) one.push('alt repeats the title'); if (x.width < 120) one.push('narrow text ' + Math.round(x.width)); if (x.right > b.right + 1 || v.right > b.right + 1) one.push('text or picture outside its card'); }
        const src = [...document.querySelectorAll('.card.c img')].map(i => i.currentSrc.replace(/.*\/|-(sq|480|960)\..*/g, '')), tile = [...document.querySelectorAll('.tile')].filter(x => x.scrollWidth > x.clientWidth).length;
        return {n: cs.length, one: [...new Set(one)], twice: src.filter((s, i) => src.indexOf(s) !== i), tile, high: document.querySelectorAll('img[fetchpriority=high]').length, shift: window.shift, wide: document.documentElement.scrollWidth - document.documentElement.clientWidth,
          gap: document.querySelector('.sk-list') ? document.querySelector('main .lede').getBoundingClientRect().top - [...document.querySelectorAll('.chips a')].pop().getBoundingClientRect().bottom : 99}; });
      const low = await p.evaluate(contrast, '.card.c b,.card.c small,.card.c .fact,.card.c .g6,.chips a,.chips span'), bad = p.bad.slice(); await p.done();
      ok(r.n >= least, `${r.n} cards`); eq(r.one, [], 'cards'); eq(r.twice, [], 'pictures used twice'); eq(r.tile, 0, 'words cut off on a letterboard'); ok(r.high <= 1, r.high + ' high priority pictures');
      ok(r.shift < .05, 'the page jumps ' + r.shift.toFixed(3)); ok(r.wide <= 0, r.wide + ' px too wide'); ok(r.gap >= 14, 'the topics touch the introduction, ' + Math.round(r.gap) + ' px'); ok(low[0] >= 4.5, 'contrast ' + low); eq(bad, [], 'errors');
    });
    for (const u of ['/guides/', '/es/guias/']) await check(`length and weight of ${u} on a phone`, async () => {
      const p = await open(u, 390, {dpr: 3}), kb0 = p.got.reduce((a, x) => a + x[1], 0) / 1024, h = await p.walk(), kb = p.got.reduce((a, x) => a + x[1], 0) / 1024;
      await p.done(); console.log(u, 'phone screens', (h / 844).toFixed(1), 'KB on arrival', Math.round(kb0), 'KB fully scrolled (text zipped, as sent)', Math.round(kb));
      ok(h < 11 * 844, (h / 844).toFixed(1) + ' phone screens'); ok(kb < 350, Math.round(kb) + ' KB');
    });
    for (const [u, w] of [['/guides/', 390], ['/es/guias/', 1280]]) await check(`topic links on ${u} at ${w}`, async () => {
      const p = await open(u, w, {noJs: true}), hs = await p.locator('.chips a').evaluateAll(a => a.map(x => x.getAttribute('href')));
      ok(hs.length >= 6, hs.length + ' links');
      for (const h of hs) ok(await p.locator('h2' + h).count() === 1, h + ' leads nowhere');
      const small = await p.locator('.chips a').evaluateAll(a => a.filter(x => x.offsetHeight < 44).length); eq(small, 0, 'links under 44 px');
      await p.locator('.chips a').last().click(); const y = await p.locator('h2' + hs[hs.length - 1]).evaluate(x => x.getBoundingClientRect().top); await p.done(); ok(y >= 0 && y < 860, 'the heading is at ' + y);
    });
    await check('the list filter still finds cards', async () => {
      const p = await open('/es/guias/', 390); await p.fill('#q', 'fantasma'); await p.waitForTimeout(150);
      const n = await p.locator('.card.c:visible').count(); const all = await p.locator('.card.c').count(); await p.done(); ok(n > 0 && n < 6 && all > 40, `${n} of ${all}`);
    });
    await check('keyboard: a card shows where you are', async () => {
      const p = await open('/guides/', 1280), a = p.locator('.card.c').nth(3); await a.focus(); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab');
      const o = await a.evaluate(x => getComputedStyle(x).outlineStyle + ' ' + getComputedStyle(x).outlineWidth); await p.done(); eq(o, 'solid 3px', 'focus ring');
    });
  };

  if (fs.existsSync(EXTRA)) for (const f of fs.readdirSync(EXTRA)) if (f.endsWith('.js')) MODES[f.slice(0, -3)] = require(path.join(EXTRA, f));
  if (MODE === 'shots') {
    const [dir, pages, widths, full] = REST;
    fs.mkdirSync(dir, {recursive: true});
    for (const u of pages.split(',')) for (const w of widths.split(',').map(Number)) {
      const p = await open(u, w); await p.walk();
      const f = path.join(dir, (u.replace(/^\/|\/$/g, '').replace(/\//g, '-') || 'home') + `-${w}.png`);
      await p.screenshot({path: f, fullPage: full === 'full'}); console.log(f); await p.done();
    }
  } else if (MODES[MODE]) { await MODES[MODE](t); console.log(JSON.stringify(out)); } else console.log('modes:', Object.keys(MODES).join(' '), 'shots');
  await browser.close(); server.close();
})();
