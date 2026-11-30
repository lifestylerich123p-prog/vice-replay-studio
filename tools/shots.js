// Still screenshots for studio/igstory.py and thumbnails: node tools/shots.js jobs.json
// Each job: {url | html_file, scroll_to: "#selector", scroll_offset, viewport:[w,h], dpr, mobile, found:[pin ids], no_count, wait_ms, out, measure: "#selector"}
// Writes the PNGs and prints a JSON list of {out, box} (box = the measured element's [top, bottom] in CSS px).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch();
  const res = [];
  for (const j of jobs) {
    const ctx = await b.newContext({ viewport: { width: j.viewport[0], height: j.viewport[1] }, deviceScaleFactor: j.dpr || 1,
                                     isMobile: !!j.mobile, hasTouch: !!j.mobile });
    await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own screenshots (Nov 30 privacy rule)
    const pg = await ctx.newPage();
    if (j.html_file) await pg.goto('file://' + j.html_file);
    else {
      await pg.goto(j.url);
      if (j.found || j.no_count) {
        await pg.evaluate(s => { localStorage.clear(); const f = {}; (s.found || []).forEach(i => { f[i] = 1; });
          localStorage.setItem('vr-map-found', JSON.stringify(f)); if (s.no_count) localStorage.setItem('vr-no-count', '1'); }, j);
        await pg.reload();
      }
    }
    await pg.waitForTimeout(j.wait_ms || 500);
    if (j.scroll_to) await pg.$eval(j.scroll_to, (e, off) => window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - off), j.scroll_offset || 12);
    if (j.scroll_to) await pg.waitForTimeout(200);
    await pg.screenshot({ path: j.out });
    let box = null;
    if (j.measure) box = await pg.$eval(j.measure, e => { const r = e.getBoundingClientRect(); return [r.top, r.bottom]; });
    res.push({ out: j.out, box });
    await ctx.close();
  }
  await b.close();
  console.log(JSON.stringify(res));
})().catch(e => { console.error(e); process.exit(1); });
