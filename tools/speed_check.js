// How much a page jumps while it loads, and how long a tap on a link takes (Dec 28, 2026).
//
//   node tools/speed_check.js shift --site <built site> [--runs 3] [--only phone] [--late 1500] [--json]
//   node tools/speed_check.js nav --site <built site> --fade "$(python -c 'from studio import look; print(look.FADE)')" [--runs 5]
//   node tools/speed_check.js faces --site <built site>     the numbers for "Anton Fallback" and "Montserrat Fallback" in fonts.css
//
// A small server on this machine sends the files gzipped like the live host. Loads run at 400 KB/s, 80 ms and a CPU 3x
// slower (--late: the font files answer that many ms later, so the swap always happens in sight); nothing leaves the machine. Run it on two builds to compare them.
//
// Dec 28, before and after the font stand-ins, largest shift of 12 pages (6 kinds, EN + ES): desktop 0.226 -> 0.034, phone
// 0 -> 0; with --late 1500 desktop 0.201 -> 0.029, phone 0.368 -> 0.122 (one Spanish page, one line more; the rest < 0.06).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib');
const mode = process.argv[2], arg = (k, d) => { const i = process.argv.indexOf(k); return i >= 0 ? process.argv[i + 1] : d; };
const SITE = path.resolve(arg('--site', '.')), RUNS = +arg('--runs', 3), LATE = +arg('--late', 0), ONLY = arg('--only', ''), JSON_OUT = process.argv.includes('--json');
const PAGES = {
  en: ['/', '/guides/gta-6-cheats/', '/guides/gta-6-map-leonida-places/', '/night/', '/progress/', '/guides/gta-6-easter-eggs/'],
  es: ['/es/', '/es/guias/trucos-gta-6/', '/es/guias/mapa-gta-6/', '/es/noche/', '/es/progreso/', '/es/guias/secretos-gta-6/'],
};
const VIEWS = { phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, desktop: { viewport: { width: 1280, height: 900 } } };
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json', '.xml': 'text/xml' };

function serve(dir, fade) {   // fade: the cross-fade's css to add, '' = the same pages without it, undefined = as built
  const zipped = new Map();
  const s = http.createServer((q, r) => {
    let f = path.join(dir, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (f.endsWith('/')) f += 'index.html';
    if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    const ext = path.extname(f), h = { 'Content-Type': TYPES[ext] || 'application/octet-stream', 'Cache-Control': 'max-age=600' };
    let b = zipped.get(f); if (!b) { b = fs.readFileSync(f); if (fade !== undefined && ext === '.html') b = Buffer.from(b.toString().replace('@view-transition{navigation:auto}', '').replace('</head>', `<style>${fade}</style></head>`)); if (/html|css|js|json|svg|xml/.test(ext)) b = zlib.gzipSync(b); zipped.set(f, b); }
    if (/html|css|js|json|svg|xml/.test(ext)) h['Content-Encoding'] = 'gzip';
    h['Content-Length'] = b.length; setTimeout(() => { r.writeHead(200, h); r.end(b); }, ext === '.woff2' ? LATE : 0);
  });
  return new Promise(ok => s.listen(0, '127.0.0.1', () => ok([s, `http://127.0.0.1:${s.address().port}`])));
}
const mid = l => { const s = [...l].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
async function quiet(ctx, base) {   // no counters, no outside hosts
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort()); await ctx.route(u => !u.href.startsWith(base) && !/cloudflareinsights/.test(u.href), r => r.abort());
}
async function open(browser, view, base, { fast, ...extra } = {}) {
  const ctx = await browser.newContext({ ...VIEWS[view], serviceWorkers: 'block', ...extra });
  await quiet(ctx, base);
  const p = await ctx.newPage(); if (fast) return [ctx, p]; const cdp = await ctx.newCDPSession(p);
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 80, downloadThroughput: 400 * 1024, uploadThroughput: 100 * 1024 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 3 });
  return [ctx, p];
}

async function shift(browser, base) {
  const out = [];
  for (const view of Object.keys(VIEWS)) for (const lang of ['en', 'es']) for (const url of PAGES[lang]) {
    if (ONLY && ![view, lang, url].includes(ONLY) && ONLY !== `${view} ${lang}`) continue;
    const got = []; let who = '';
    for (let i = 0; i < RUNS; i++) {
      const [ctx, p] = await open(browser, view, base);
      await p.addInitScript(() => { window.__s = []; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__s.push({ v: e.value, t: Math.round(e.startTime), n: e.sources.slice(0, 3).map(x => x.node && (x.node.id ? '#' + x.node.id : (x.node.nodeName + '.' + (x.node.className || '')).slice(0, 24))) }); })).observe({ type: 'layout-shift', buffered: true }); });
      await p.goto(base + url, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(700);
      const s = await p.evaluate(() => window.__s); got.push(s.reduce((a, e) => a + e.v, 0));
      const big = s.sort((a, b) => b.v - a.v)[0]; if (big) who = `${big.t} ms ${big.n.join(' ')}`;
      await ctx.close();
    }
    out.push({ view, url, shift: +mid(got).toFixed(4), max: +Math.max(...got).toFixed(4), biggest: who });
  }
  return out;
}

// a tap on a link: ms until the next page paints, its largest element paints and it answers a tap, with and without the cross-fade (taking turns)
async function nav(browser, base, plain) {
  const out = [], hops = [['/', '/progress/'], ['/guides/', '/guides/gta-6-cheats/'], ['/guides/gta-6-cheats/', '/guides/gta-6-map-leonida-places/'], ['/es/', '/es/guias/mapa-gta-6/']];
  for (const view of Object.keys(VIEWS)) for (const slow of [true, false]) for (const [from, to] of hops) {
    if (ONLY && ONLY !== view && ONLY !== `${view} ${slow ? 'slow' : 'fast'}`) continue;
    const got = { fade: [], plain: [] }; let faded = 0;
    for (let i = 0; i < RUNS * 2; i++) {
      const kind = (i + (i >> 1)) % 2 ? 'fade' : 'plain', host = kind === 'fade' ? base : plain;
      const [ctx, p] = await open(browser, view, host, slow ? {} : { fast: true });
      await p.addInitScript(() => { addEventListener('pagereveal', e => { window.__vt = !!e.viewTransition; }); new PerformanceObserver(l => l.getEntries().forEach(e => { window.__lcp = e.startTime; })).observe({ type: 'largest-contentful-paint', buffered: true });
        addEventListener('click', () => sessionStorage.setItem('t0', performance.timeOrigin + performance.now()), true); });
      await p.goto(host + from, { waitUntil: 'load' }); await p.waitForTimeout(200);
      await Promise.all([p.waitForURL('**' + to, { waitUntil: 'load' }), p.evaluate(to => { const a = document.createElement('a'); a.href = to; document.body.append(a); a.click(); }, to)]);
      await p.waitForTimeout(400);
      const r = await p.evaluate(() => { const t0 = +sessionStorage.getItem('t0'), o = performance.timeOrigin - t0; return { paint: o + performance.getEntriesByName('first-contentful-paint')[0].startTime, big: o + window.__lcp, load: o + performance.getEntriesByType('navigation')[0].loadEventEnd, vt: window.__vt }; });
      got[kind].push(r); if (r.vt) faded++; await ctx.close();
    }
    const m = (k, f) => Math.round(mid(got[k].map(x => x[f])));
    out.push({ view, net: slow ? 'slow' : 'fast', hop: `${from} -> ${to}`, 'paint without/with': `${m('plain', 'paint')}/${m('fade', 'paint')}`, 'largest without/with': `${m('plain', 'big')}/${m('fade', 'big')}`, 'loaded without/with': `${m('plain', 'load')}/${m('fade', 'load')}`, faded: `${faded}/${RUNS}` });
    if (!JSON_OUT) console.log(Object.values(out.pop()).join('\t'));
  }
  return out;
}

// the real fonts against the stand-ins, on the site's own words (every sixth page): width ratio per weight, line metrics
async function faces(browser, base) {
  const words = { display: '', w500: '', w700: '', w800: '' }, pages = [];
  const walk = d => fs.readdirSync(d, { withFileTypes: true }).forEach(e => { if (e.isDirectory()) walk(path.join(d, e.name)); else if (e.name === 'index.html') pages.push(path.join(d, e.name)); });
  ['guides', 'es/guias'].forEach(d => walk(path.join(SITE, d)));
  const ctx = await browser.newContext({ serviceWorkers: 'block' }); await quiet(ctx, base); const p = await ctx.newPage();
  for (const f of ['index.html', 'es/index.html', 'gear/index.html', 'progress/index.html'].map(x => path.join(SITE, x)).concat(pages.sort().filter((x, i) => i % 6 === 0))) {
    await p.goto('about:blank'); await p.setContent(fs.readFileSync(f, 'utf8').replace(/<script[\s\S]*?<\/script>|<img[^>]*>|<link[^>]*>|<meta http-equiv[^>]*>/g, ''));
    const got = await p.evaluate(() => { const o = { display: '', w500: '', w700: '', w800: '' }, w = document.createTreeWalker(document.body, 4); while (w.nextNode()) { const t = w.currentNode.data.replace(/\s+/g, ' '), s = getComputedStyle(w.currentNode.parentElement); if (t.trim()) o[/Anton/.test(s.fontFamily.split(',')[0]) ? 'display' : +s.fontWeight > 700 ? 'w800' : +s.fontWeight > 500 ? 'w700' : 'w500'] += t + ' '; } return o; });
    for (const k in got) words[k] += got[k];
  }
  await p.goto(base + '/404.html');
  return p.evaluate(async words => {
    const c = document.createElement('canvas').getContext('2d'), out = [];
    const width = (font, t) => { c.font = font; let n = 0; for (let i = 0; i < t.length; i += 400) n += c.measureText(t.slice(i, i + 400)).width; return n; };
    for (const [k, real, plain] of [['display', '400 100px Anton', '700 100px Arial'], ['w500', '500 100px Montserrat', '400 100px Arial'], ['w700', '700 100px Montserrat', '700 100px Arial'], ['w800', '800 100px Montserrat', '700 100px Arial']]) {
      const t = words[k].replace(/[^\u0020-\u024f]/g, ''); await document.fonts.load(real, 'aé'); if (!document.fonts.check(real, 'a')) throw new Error(real);
      const adjust = width(real, t) / width(plain, t); c.font = real.replace('100px', '1000px'); const m = c.measureText('x'), pc = v => (100 * v).toFixed(2) + '%';
      out.push({ use: k, letters: t.length, 'size-adjust': pc(adjust), 'ascent-override': pc(m.fontBoundingBoxAscent / 1000 / adjust), 'descent-override': pc(m.fontBoundingBoxDescent / 1000 / adjust), 'line-gap-override': '0%' });
    }
    return out;
  }, words);
}

(async () => {
  const [server, base] = await serve(SITE, mode === 'nav' ? arg('--fade', '') : undefined), [server2, plain] = await serve(SITE, ''), browser = await chromium.launch({ args: ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'] });   // preconnect hints would leave the machine otherwise
  try {
    const rows = await { shift, nav, faces }[mode](browser, base, plain);
    if (JSON_OUT) console.log(JSON.stringify(rows));
    else for (const r of rows) console.log(Object.values(r).join('\t'));
  } finally { await browser.close(); server.close(); server2.close(); }
})().catch(e => { console.error(e); process.exit(1); });
