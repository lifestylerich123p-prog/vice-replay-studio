// Accessibility scan for the Dec 7 map release (studio/mapv2_release.py): axe-core (MPL-2.0, dev tool only, installed
// by the release module into output/node/, never shipped) on an iPhone 13 viewport.
//   node tools/map_v2_axe.js --axe PATH/axe.min.js --out FILE URL [URL...]
// Writes {url: {ok, error, violations: [{id, impact, nodes}]}} with WCAG 2 A/AA rules only. Nothing is clicked or stored.
const fs = require('fs');
const { chromium, devices } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const AXE = opt('--axe', '');
const OUT = opt('--out', 'axe.json');
const URLS = args;

(async () => {
  if (!AXE || !URLS.length) { console.error('usage: --axe FILE --out FILE URL...'); process.exit(2); }
  const browser = await chromium.launch();
  const result = {};
  for (const url of URLS) {
    const ctx = await browser.newContext(Object.assign({bypassCSP: true}, devices['iPhone 13']));
    await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own runs (Nov 30 privacy rule)
    const page = await ctx.newPage();
    try {
      await page.goto(url, { waitUntil: 'load', timeout: 30000 });
      await page.waitForTimeout(800);   // map tiles and markers settle
      await page.addScriptTag({ path: AXE });
      const r = await page.evaluate(() => window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }, resultTypes: ['violations'] }));
      result[url] = { ok: true, violations: r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length,
        sample: v.nodes.slice(0, 3).map(n => n.target.join(' ')) })) };
    } catch (e) {
      result[url] = { ok: false, error: String(e.message || e).slice(0, 400), violations: [] };
    }
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(OUT, JSON.stringify(result, null, 1));
  console.log(JSON.stringify(Object.fromEntries(Object.entries(result).map(([u, r]) =>
    [u, r.ok ? r.violations.filter(v => v.impact === 'critical' || v.impact === 'serious').map(v => v.id + 'x' + v.nodes) : 'ERROR ' + r.error]))));
})().catch(e => { console.error(e); process.exit(1); });
