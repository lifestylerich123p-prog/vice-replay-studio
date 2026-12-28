/* Every page with a table: no word cut in half, nothing outside its block, no sideways scroll, plates whole. */
const fs = require('fs'), path = require('path');
const pages = (site, dir = '') => fs.readdirSync(path.join(site, dir), {withFileTypes: true}).flatMap(e => e.isDirectory() ? (/^(\.git|e|v|js|img|og)$/.test(e.name) ? [] : pages(site, dir + '/' + e.name))
  : e.name === 'index.html' && fs.readFileSync(path.join(site, dir, e.name), 'utf8').includes('<table') ? [dir + '/'] : []);
const look = () => {
  const bad = [], r = document.createRange();
  for (const t of document.querySelectorAll('main table')) {
    if (!t.offsetParent) continue;
    const box = t.getBoundingClientRect(), w = document.createTreeWalker(t, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) for (const m of n.data.matchAll(/[^\s\-\/–—]+/g)) {
      r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
      if (n.parentElement.closest('thead') && t.tHead.offsetWidth < 9) break;   // only for screen readers on phones
      const q = [...r.getClientRects()].filter(x => x.width > .5);
      if (!q.length) continue;
      if (!m[0].includes('\u00ad') && new Set(q.map(x => Math.round(x.top))).size > 1) bad.push('cut in half: ' + m[0]);
      if (q.some(x => x.right > box.right + 1 || x.left < box.left - 1)) bad.push('outside the table: ' + m[0]);
    }
    for (const p of t.querySelectorAll('.pl')) if (p.offsetParent && p.scrollWidth > p.clientWidth + 1) bad.push('plate too small: ' + p.textContent);
    if (t.classList.contains('t')) for (const tr of t.tBodies[0].rows) { const cs = [...tr.cells].map(c => c.getBoundingClientRect()).filter(c => c.width);
      for (const a of cs) for (const b of cs) if (a !== b && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) bad.push('cells on top of each other: ' + tr.textContent.slice(0, 40)); }
  }
  return [...new Set(bad)];
};
module.exports = async t => {
  const all = pages(process.argv[2]).filter(u => u !== '/guides/gta-6-ps5-pro-worth-it/');
  await t.check('tables are there', async () => t.ok(all.length >= 55, all.length + ' pages with a table'));
  for (const w of [320, 360, 390, 768, 1280]) await t.check(`whole words at ${w}`, async () => {
    const p = await t.open(all[0], w), base = p.url().replace(all[0], ''), wrong = [];
    for (const u of all) { await p.goto(base + u); await p.evaluate(() => document.fonts.ready); const b = await p.evaluate(look), n = await p.evaluate(t.wide); if (b.length || n > 0) wrong.push(`${u} ${n > 0 ? n + ' px too wide ' : ''}${b.slice(0, 4).join('; ')}`); }
    await p.done(); t.eq(wrong, [], 'tables');
  });
  await t.check('a code in the first table leads to its section', async () => {
    const p = await t.open('/guides/gta-6-garage-codes/', 390, {noJs: true}); const n = await p.locator('.t-row th a[href^="#"]').evaluateAll(a => a.map(x => [x.hash, !!document.getElementById(decodeURIComponent(x.hash.slice(1))), x.getBoundingClientRect().height]));
    const low = await p.evaluate(t.contrast, '.t :is(th,td,small)'); await p.done(); t.ok(n.length >= 10, n.length + ' links'); t.eq(n.filter(x => !x[1]), [], 'dead links'); t.ok(low[0] >= 4.5, 'contrast ' + low);
  });
  await t.check('read as a table by screen readers', async () => {
    const p = await t.open('/es/guias/gimnasios-gta-6/', 390), r = await p.locator('.t').first(); const n = [await p.getByRole('table').count(), await p.getByRole('columnheader', {includeHidden: true}).count(), await p.getByRole('rowheader').count()];
    await p.done(); t.ok(n[0] >= 1 && n[1] >= 3 && n[2] >= 8, 'roles ' + n);
  });
};
