/* Checks of the part "home" (studio/skin/home.py) on the built site: node tools/skin_check.js <site> home */
const PAGES = [['/', 'en'], ['/es/', 'es']];

/* The contrast of text on a picture, measured: a screenshot with the text made invisible, its lightest pixels behind each
   line of text against the text's own colour (all text here is light). Returns [lowest ratio, which text]. */
async function onPicture(p, sel) {
  const boxes = await p.evaluate(s => {
    const list = [...document.querySelectorAll(s)].filter(e => e.offsetParent && e.textContent.trim() && getComputedStyle(e).clipPath === 'none');
    const r = list.flatMap(e => { const g = document.createRange(), c = getComputedStyle(e).color, words = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim() || n.nodeName === 'B' || n.nodeName === 'SPAN');
      return words.flatMap(n => { g.selectNodeContents(n); return [...g.getClientRects()]; }).filter(b => b.width > 3 && b.height > 6).map(b => [Math.max(0, b.x), b.y + scrollY, b.width, b.height, c, e.textContent.trim().slice(0, 30)]); });
    
    document.adoptedStyleSheets = [new CSSStyleSheet()]; document.adoptedStyleSheets[0].replaceSync(s + '{color:transparent!important;text-shadow:none!important}' + s.split(',').map(x => x + ' *').join(',') + '{color:transparent!important}');
    return r; }, sel);
  await p.waitForTimeout(100);
  const png = (await p.screenshot({fullPage: true})).toString('base64'), q = await p.context().newPage();
  const low = await q.evaluate(async ({png, boxes}) => {
    const i = new Image(); i.src = 'data:image/png;base64,' + png; await i.decode();
    const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(i, 0, 0);
    const lum = v => { v = v.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
    let low = [99, ''];
    for (const [x, y, w, h, col, t] of boxes) { const W = Math.min(w, i.width - x); if (W < 2) continue;
      const d = g.getImageData(x, y, W, h).data, l = []; for (let k = 0; k < d.length; k += 4) l.push(lum([d[k], d[k + 1], d[k + 2]]));
      l.sort((a, b) => a - b); const bg = l[Math.floor(l.length * .98)], f = lum(col.match(/[\d.]+/g).slice(0, 3).map(Number)), r = (f + .05) / (bg + .05); if (r < low[0]) low = [Math.round(r * 100) / 100, t]; }
    return low; }, {png, boxes});
  await q.close(); return low;
}

module.exports = async ({check, open, eq, ok, WIDTHS, wide, contrast}) => {
  for (const [u, lang] of PAGES) for (const w of WIDTHS) await check(`home ${lang} at ${w}`, async () => {
    const p = await open(u, w); await p.walk();
    const r = await p.evaluate(() => { const top = s => { const e = document.querySelector(s); return e ? Math.round(e.getBoundingClientRect().top + scrollY) : -1; };
      const low = [...document.querySelectorAll('main a,main button,main input,.hmenu a')].filter(e => e.offsetParent && !e.closest('p,.hmore') && !e.closest('footer') && e.getBoundingClientRect().height < 43.5).map(e => e.textContent.trim().slice(0, 30));
      return {tile: top('.hbtn'), chips: top('.vs-k'), h1: document.querySelectorAll('h1').length, low, hours: document.querySelectorAll('.hrs li').length, high: document.querySelectorAll('img[fetchpriority=high]').length,
        dead: [...document.images].filter(i => !i.naturalWidth && !i.closest('.sheet')).map(i => i.src), shift: window.shift}; });
    const n = await p.evaluate(wide), flat = await p.evaluate(contrast, '.lede,.links a,.group p,.group p a,.hrs b,.hrs small,.hrs .pl,.fine,.hmore a,.hmore li,.b2,.xmas'), pic = await onPicture(p, '.hmenu a,.menu a,.ht b,.ht small,.hst,.ill,.lede'), big = await onPicture(p, 'h1'), bad = p.bad.slice();
    await p.done();
    ok(n <= 0, n + ' px too wide'); eq(bad, [], 'errors'); eq(r.h1, 1, 'h1'); eq(r.low, [], 'targets under 44 px'); eq(r.hours, 8, 'secrets with their hours'); eq(r.high, 1, 'high priority pictures'); eq(r.dead, [], 'pictures missing');
    ok(r.shift < .05, 'the page jumps ' + r.shift.toFixed(3)); ok(flat[0] >= 4.5, 'contrast ' + flat); ok(pic[0] >= 4.5, 'contrast on the picture ' + pic); ok(big[0] >= 3, 'contrast of the big heading ' + big);
    if (w < 720) ok(r.tile < 450, `the first of the three links starts at ${r.tile} px`);
  });
  for (const [u, lang] of PAGES) await check(`home ${lang}: weight on a phone`, async () => {
    const p = await open(u, 390, {dpr: 3}), kb0 = p.got.reduce((a, x) => a + x[1], 0) / 1024; await p.walk(); const kb = p.got.reduce((a, x) => a + x[1], 0) / 1024;
    await p.done(); console.log(u, 'KB on arrival', Math.round(kb0), 'KB fully scrolled (text zipped, as sent)', Math.round(kb)); ok(kb < 400, Math.round(kb) + ' KB');
  });
  for (const [u, lang, q] of [['/', 'en', 'crab'], ['/es/', 'es', 'cangrejo']]) await check(`home ${lang}: search and its filters`, async () => {
    const p = await open(u, 390); await p.fill('#vs', q); await p.waitForSelector('.vs-out a');
    const all = await p.locator('.vs-out a').count(); await p.click('.vs-k [data-vsk=map]'); await p.waitForTimeout(250);
    eq([await p.getAttribute('.vs-k [data-vsk=map]', 'aria-pressed'), await p.getAttribute('.vs-k [data-vsk=all]', 'aria-pressed')], ['true', 'false'], 'filter pressed');
    const hs = await p.locator('.vs-out a').evaluateAll(a => a.map(x => x.getAttribute('href'))); const top = await p.evaluate(() => { const b = document.querySelector('.vs-out a').getBoundingClientRect(), e = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return !!e.closest('.vs-out'); });
    await p.done(); ok(all > 0 && hs.length > 0, 'results'); ok(hs.every(h => /map|mapa/.test(h)), 'only map results: ' + hs); ok(top, 'something covers the results');
  });
  await check('home: every way in without script', async () => {
    for (const [u] of PAGES) { const p = await open(u, 390, {noJs: true}); const n = await p.locator('.hbtn:visible').count(), h = await p.locator('.hrs a:visible').count(); await p.done(); eq([n, h], [3, 8], u); }
  });
  await check('home: keyboard, a picture link shows where you are', async () => {
    const p = await open('/', 1280); await p.focus('.vs-k button:last-child'); await p.keyboard.press('Tab');
    const r = await p.evaluate(() => [document.activeElement.classList.contains('hbtn'), getComputedStyle(document.activeElement).outlineStyle]); await p.done(); eq(r, [true, 'solid'], 'focus');
  });
};
module.exports.onPicture = onPicture;
