/* The top of every guide: plates whole and tappable, contents closed on phones and open beside the text on computers. */
const fs = require('fs'), path = require('path');
module.exports = async t => {
  const SITE = process.argv[2], guides = ['guides', 'es/guias'].flatMap(d => fs.readdirSync(path.join(SITE, d), {withFileTypes: true}).filter(e => e.isDirectory()).map(e => `/${d}/${e.name}/`))
    .filter(u => fs.existsSync(path.join(SITE, u, 'index.html')) && fs.readFileSync(path.join(SITE, u, 'index.html'), 'utf8').includes('class="gh'));
  await t.check('guides are there', async () => t.ok(guides.length >= 85, guides.length + ' guides with the new top'));
  for (const w of [320, 390, 768, 1000, 1280]) await t.check(`top of every guide at ${w}`, async () => {
    const p = await t.open(guides[0], w), base = p.url().replace(guides[0], ''), wrong = [];
    for (const u of guides) {
      await p.goto(base + u); await p.evaluate(() => document.fonts.ready);
      const bad = await p.evaluate(w => {
        const bad = [], r = document.createRange(), top = e => e.getBoundingClientRect().top, q = s => document.querySelector(s);
        for (const a of document.querySelectorAll('.plate')) { const box = a.getBoundingClientRect();
          if (box.height < 44) bad.push('low plate'); if (!document.getElementById(decodeURIComponent(a.hash.slice(1)))) bad.push('dead link ' + a.hash);
          for (const e of a.children) { r.selectNodeContents(e); for (const c of r.getClientRects()) if (c.left < box.left + 5 || c.right > box.right - 5 || c.bottom > box.bottom - 5) bad.push('plate too small: ' + e.textContent); }
          for (const m of a.querySelector('b').firstChild.data.matchAll(/\S+/g)) { r.setStart(a.querySelector('b').firstChild, m.index); r.setEnd(a.querySelector('b').firstChild, m.index + m[0].length); if (r.getClientRects().length > 1) bad.push('cut in half: ' + m[0]); } }
        const pl = q('.plates'), le = q('.gh .lede'); if (pl && !(top(q('h1')) < top(pl) && top(pl) < top(le))) bad.push('order'); if (!(top(le) < top(q('.gh .meta')))) bad.push('date above the first paragraph');
        const h1 = q('h1').getBoundingClientRect(); if (!pl && w < 720) { let n = q('.gh .note'); if (top(le) - Math.max(h1.bottom, q('.gp') ? q('.gp').getBoundingClientRect().bottom : 0) > 24 && !(n && top(n) < top(le))) bad.push('gap under the heading'); }
        const toc = q('.toc'); if (toc) { const l = toc.querySelector('a'), open = l.checkVisibility({contentVisibilityAuto: true}) && l.offsetHeight > 0 && l.getBoundingClientRect().bottom <= toc.getBoundingClientRect().bottom + 1;
          if (open !== (w >= 1000)) bad.push('contents ' + (open ? 'open' : 'closed')); if (w >= 1000) { const a = q('.ga').getBoundingClientRect(); if (toc.getBoundingClientRect().left < a.right + 20) bad.push('contents on the text'); } }
        if (document.querySelectorAll('img[fetchpriority=high]').length > 1) bad.push('two pictures first'); if (q('.lead')) bad.push('old lead picture');
        const wide = document.documentElement.scrollWidth - document.documentElement.clientWidth; if (wide > 0) bad.push(wide + ' px too wide'); return bad;
      }, w);
      if (bad.length) wrong.push(u + ' ' + [...new Set(bad)].slice(0, 4).join('; '));
    }
    const errors = p.bad.slice(); await p.done(); t.eq(wrong, [], 'guides'); t.eq(errors, [], 'errors');
  });
  for (const u of ['/guides/gta-6-garage-codes/', '/es/guias/codigos-de-garajes-gta-6/']) await t.check(`first code high up on ${u}`, async () => {
    const p = await t.open(u, 390), r = await p.evaluate(() => [document.querySelector('.plate b').getBoundingClientRect().bottom - document.querySelector('h1').getBoundingClientRect().top, document.querySelector('.plate b').getBoundingClientRect().bottom]);
    await p.done(); console.log(u, 'first code ends', Math.round(r[1]), 'px down,', Math.round(r[0]), 'px under the top of the heading'); t.ok(r[0] < 260, 'first code ends ' + r[0] + ' px under the top of the heading');
  });
  await t.check('contents: tap, link, keyboard, without script', async () => {
    let p = await t.open('/guides/gta-6-gyms/', 390, {noJs: true}); await p.locator('.toc summary').tap(); const a = p.locator('.toc a').nth(2), h = await a.getAttribute('href');
    const low = await p.locator('.toc a,.toc summary').evaluateAll(x => Math.min(...x.map(e => e.getBoundingClientRect().height))); t.ok(low >= 44, 'targets ' + low);
    await a.tap(); await p.waitForTimeout(100); const y = await p.locator('h2' + h).evaluate(e => e.getBoundingClientRect().top); t.ok(y >= 0 && y < 200, 'heading at ' + y); await p.done();
    p = await t.open('/guides/gta-6-gyms/', 390); await p.locator('.toc summary').focus(); await p.keyboard.press('Enter'); t.ok(await p.locator('.toc a').first().isVisible(), 'Enter opens it'); await p.done();
  });
  await t.check('contents stay beside the text', async () => {
    const p = await t.open('/es/guias/codigos-de-garajes-gta-6/', 1280); await p.evaluate(() => scrollTo(0, 2500)); await p.waitForTimeout(100);
    const y = await p.locator('.toc').evaluate(e => { const b = e.getBoundingClientRect(); return [b.top, b.bottom]; }); await p.done(); t.ok(y[0] >= 0 && y[1] <= 900, 'contents at ' + y);
  });
  for (const w of [390, 1280]) await t.check(`contrast and calm at ${w}`, async () => {
    for (const u of ['/guides/gta-6-reviews/', '/es/guias/mejor-ssd-gta-6/', '/guides/gta-6-launch-live/']) { const p = await t.open(u, w), low = await p.evaluate(t.contrast, '.gh :is(.lede,.meta,figcaption),.toc :is(a,b,span)'); await p.waitForTimeout(300); const s = await p.evaluate(() => window.shift); await p.done(); t.ok(low[0] >= 4.5, u + ' contrast ' + low); t.ok(s < .05, u + ' jumps ' + s); }
  });
};
