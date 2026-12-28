// Free, local accessibility scan (Dec 7 growth phase, G1e; docs/proposals/a11y-check-RECEIPT.md).
// axe-core (MPL-2.0, no dependencies) runs the WCAG 2.0/2.1/2.2 A + AA rules, including 2.5.8 target size, on the key
// EN/ES pages on a phone (iPhone 13) and a desktop screen, and on the map again with the Layers panel and a pin popup open.
//
//   npm install --no-save --prefix ~/.cache/vice-replay/a11y axe-core@4.14.1      (once; nothing is added to the repo)
//   node tools/a11y_check.js --base http://127.0.0.1:8801 --out DIR [--baseline OLD/result.json] [--axe PATH]
//
// Run it against a local build (python3 -m http.server from a temp copy), not the live site. Test runs never count as
// visits: vr-no-count is set, the Cloudflare beacon and the /e/ counters are blocked, and /v/ paths are never requested
// (a /v/ request is aborted and reported as a problem).
// Exit codes: 0 = no serious/critical violation (with --baseline: none that the baseline doesn't already have),
// 1 = at least one, 2 = axe-core not found: the scan did NOT run, which is never reported as a pass.
const fs = require('fs');
const os = require('os');
const path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 && args[i + 1] ? args[i + 1] : d; };
const BASE = (opt('--base', '') || '').replace(/\/$/, '');
const OUT = opt('--out', '');
const BASELINE = opt('--baseline', '');

function findAxe() {
  const tries = [opt('--axe', ''), process.env.AXE_CORE || '',
    path.join(os.homedir(), '.cache/vice-replay/a11y/node_modules/axe-core/axe.min.js')];
  try { tries.push(path.join(path.dirname(require.resolve('axe-core')), 'axe.min.js')); } catch (e) { /* not installed */ }
  for (const t of tries) {
    if (!t) continue;
    const f = fs.existsSync(t) && fs.statSync(t).isDirectory() ? path.join(t, 'axe.min.js') : t;
    if (fs.existsSync(f)) return f;
  }
  return '';
}

const AXE = findAxe();
if (!BASE || !OUT) { console.error('usage: node tools/a11y_check.js --base URL --out DIR [--baseline FILE] [--axe PATH]'); process.exit(64); }
if (!AXE) {
  console.error('axe-core not found: accessibility scan NOT run. Install it outside the repo:\n'
    + '  npm install --no-save --prefix ~/.cache/vice-replay/a11y axe-core@4.14.1');
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify({ ran: false, reason: 'axe-core not installed' }, null, 1));
  process.exit(2);
}

const { chromium, devices } = require('playwright');
const MAP = { en: '/guides/gta-6-map-leonida-places/', es: '/es/guias/mapa-gta-6/' };
const PAGES = [
  ['home-en', '/'], ['home-es', '/es/'], ['map-en', MAP.en], ['map-es', MAP.es], ['progress-en', '/progress/'],
  ['progress-es', '/es/progreso/'], ['gear', '/gear/'], ['equipo', '/es/equipo/'], ['gift', '/guides/gta-6-gift-guide/'],
  ['links', '/links/'], ['guide-atm', '/guides/gta-6-atm-robbery/'], ['offline', '/offline/'],
];
const PIN = 'vice-city';                       // a pin id: the map opens its popup from the #anchor (direct location link)
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];
const PROFILES = {
  phone: (() => { const d = Object.assign({}, devices['iPhone 13']); delete d.defaultBrowserType; return d; })(),
  desktop: { viewport: { width: 1366, height: 900 } },
};
const SERIOUS = new Set(['serious', 'critical']);

async function scan(page, context) {
  await page.addScriptTag({ path: AXE });
  return page.evaluate(async ({ tags, context }) => {
    const r = await window.axe.run(context || document, { runOnly: { type: 'tag', values: tags }, resultTypes: ['violations'] });
    return { version: window.axe.version, violations: r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help,
      nodes: v.nodes.length, targets: v.nodes.slice(0, 3).map(n => n.target.join(' ')) })) };
  }, { tags: TAGS, context });
}

(async () => {
  const browser = await chromium.launch();
  const scans = [], problems = [];
  let version = '';
  for (const [prof, conf] of Object.entries(PROFILES)) {
    const ctx = await browser.newContext(Object.assign({bypassCSP: true}, conf));
    await ctx.addInitScript(() => { try { localStorage.setItem('vr-no-count', '1'); } catch (e) { /* storage blocked */ } });
    await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());          // never count our own test runs
    await ctx.route(u => u.pathname.startsWith('/v/'), r => { problems.push('requested a /v/ path: ' + r.request().url()); r.abort(); });
    for (const [name, p] of PAGES) {
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(String(e.message || e).slice(0, 160)));
      try {
        const res = await page.goto(BASE + p, { waitUntil: 'load', timeout: 45000 });
        if (!res || res.status() >= 400) throw new Error('HTTP ' + (res ? res.status() : 0) + ': not our page, nothing scanned');
        await page.waitForTimeout(700);
        const r = await scan(page);
        version = r.version;
        scans.push({ page: name, profile: prof, state: 'loaded', status: res ? res.status() : 0, violations: r.violations, errors });
        if (name.startsWith('map-')) {
          const open = await page.$('#vrmap .vrlegend:not(.open) .vrtoggle');
          if (open) { await open.click(); await page.waitForTimeout(400); }
          scans.push({ page: name, profile: prof, state: 'layers-open', violations: (await scan(page, '#vrmap')).violations });
          // a fresh page, as a visitor arrives from a Short's link (the map reads the #anchor once, when it loads)
          const pin = await ctx.newPage();
          await pin.goto(BASE + p + '#' + PIN, { waitUntil: 'load', timeout: 45000 });
          await pin.waitForTimeout(1800);
          const popup = await pin.$('#vrmap .leaflet-popup');
          scans.push({ page: name, profile: prof, state: 'popup-open', popup: !!popup, violations: (await scan(pin, '#vrmap')).violations });
          if (!popup) problems.push(`${prof}/${name}: the #${PIN} link did not open a popup`);
          await pin.close();
        }
      } catch (e) {
        problems.push(`${prof}/${name}: ${String(e.message || e).slice(0, 200)}`);
      }
      await page.close();
    }
    await ctx.close();
  }
  await browser.close();

  const known = new Set();
  if (BASELINE) {
    for (const s of JSON.parse(fs.readFileSync(BASELINE, 'utf8')).scans || [])
      for (const v of s.violations) known.add(`${s.profile}/${s.page}/${s.state}/${v.id}`);
  }
  const rules = {}, fresh = [];
  for (const s of scans) for (const v of s.violations) {
    const r = rules[v.id] = rules[v.id] || { impact: v.impact, help: v.help, scans: 0, nodes: 0, where: [] };
    r.scans++; r.nodes += v.nodes; if (r.where.length < 6) r.where.push(`${s.profile}/${s.page}/${s.state}`);
    if (SERIOUS.has(v.impact) && !known.has(`${s.profile}/${s.page}/${s.state}/${v.id}`)) fresh.push(`${s.profile}/${s.page}/${s.state}: ${v.id} (${v.impact}, ${v.nodes} nodes)`);
  }
  const ok = fresh.length === 0 && problems.length === 0;
  const result = { ran: true, ok, base: BASE, axe: version, tags: TAGS, baseline: BASELINE || null, count: scans.length,
    rules, failing: fresh, problems, scans };
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(result, null, 1));
  console.log(`axe-core ${version}: ${scans.length} scans (${Object.keys(PROFILES).join(' + ')}, ${PAGES.length} pages + map states)`);
  for (const [id, r] of Object.entries(rules).sort((a, b) => b[1].nodes - a[1].nodes))
    console.log(`  ${r.impact.padEnd(8)} ${id}: ${r.nodes} nodes in ${r.scans} scans (${r.where.slice(0, 3).join(', ')}${r.scans > 3 ? ', ...' : ''})`);
  for (const p of problems) console.log('  PROBLEM ' + p);
  console.log(ok ? 'PASS' : `FAIL: ${fresh.length} serious/critical${BASELINE ? ' not in the baseline' : ''}, ${problems.length} problem(s)`);
  for (const f of fresh.slice(0, 20)) console.log('  ' + f);
  process.exit(ok ? 0 : 1);
})().catch(e => { console.error(e); process.exit(1); });
