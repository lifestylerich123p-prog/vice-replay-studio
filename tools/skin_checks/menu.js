/* node tools/skin_check.js <built site> menu: the shared header and menu (studio/skin/menu.py) on every kind of page, both languages */
module.exports = async t => {
  const {check, open, eq, ok, WIDTHS, wide, contrast} = t;
  const PAGES = {'/': 'en ', '/es/': 'es ', '/guides/': 'en Guides', '/es/guias/': 'es Guías', '/guides/gta-6-gift-guide/': 'en Guides', '/es/guias/regalos-gta-6/': 'es Guías', '/guides/gta-6-garage-codes/': 'en Guides', '/guides/gta-6-map-leonida-places/': 'en Map', '/es/mapa/fauna/': 'es Mapa',
    '/progress/': 'en Tracker', '/es/progreso/': 'es Progreso', '/guides/gta-6-launch-live/': 'en News', '/night/': 'en ', '/es/noche/': 'es ', '/gear/': 'en ', '/es/equipo/': 'es ', '/help/ps5-fixes/': 'en ', '/es/respuestas/': 'es ', '/links/': 'en ', '/about/': 'en ', '/404.html': 'en '};
  for (const w of WIDTHS) await check(`one header on every page at ${w}`, async () => {
    for (const [u, want] of Object.entries(PAGES)) {
      const p = await open(u, w), [lang, now] = [want.slice(0, 2), want.slice(3)];
      const r = await p.evaluate(() => { const see = s => [...document.querySelectorAll(s)].filter(x => x.offsetParent), top = see('.top')[0], box = x => x.getBoundingClientRect();
        const brand = see('.top>.brand')[0], hit = see('.top a:not(.skip),.top button').filter(x => !x.closest('.sheet'));
        return {n: see('.top').length, old: document.querySelectorAll('.hmenu,main nav a.brand').length, one: box(brand).height < 60 && brand.getClientRects().length === 1 && brand.scrollWidth <= brand.clientWidth + 1,
          brandLeft: Math.round(box(brand).left), pad: Math.round(box(top).left), tabs: see('.tabs a').length, now: see('.tabs a').filter(x => getComputedStyle(x).boxShadow !== 'none').map(x => x.textContent), said: see('.tabs [aria-current]').length, search: see('.top .vrj').length, low: hit.filter(x => box(x).height < 43.5 || box(x).width < 43.5).map(x => x.textContent + ' ' + Math.round(box(x).width) + 'x' + Math.round(box(x).height)),
          foot: see('footer a').filter(x => box(x).height < 43.5).length, sticky: getComputedStyle(top).position, right: hit.some(x => box(x).right > innerWidth), shift: window.shift, look: [getComputedStyle(brand).color, getComputedStyle(brand).textDecorationLine, getComputedStyle(see('.top .vrj')[0].querySelector('svg')).stroke, getComputedStyle(see('.top .vrj')[0].querySelector('svg')).fill], lang: see('.top')[0].className}; });
      const n = await p.evaluate(wide), low = await p.evaluate(contrast, '.top a,.top button,footer a'), bad = p.bad.slice(); await p.done();
      eq(r.n, 1, u + ' headers'); eq(r.old, 0, u + ' old menus'); ok(r.one, u + ': the logo breaks'); ok(r.tabs >= 4, u + ` ${r.tabs} tabs`); const gift = /gift-guide|regalos/.test(u); ok(r.said <= 1, u + ' several tabs called current'); eq(r.now, gift && w >= 1100 ? [lang === 'es' ? 'Regalos' : 'Gifts'] : now ? [now] : w >= 900 && /gear/.test(u) ? ['Gear'] : w >= 900 && /equipo/.test(u) ? ['Equipo'] : [], u + ' current tab'); eq(r.look, ['rgb(246, 240, 255)', 'none', 'rgb(0, 229, 210)', 'none'], u + ' colours of logo and search'); eq(r.search, 1, u + ' search');
      eq(r.low, [], u + ' small targets'); eq(r.foot, 0, u + ' low footer links'); ok(!r.right, u + ' runs out on the right'); ok(n <= 0, `${u} is ${n} px too wide`); ok(low[0] >= 4.5, `${u} contrast ${low}`); ok(r.shift < .05, `${u} jumps ${r.shift}`); eq(bad, [], u);
    }
  });
  await check('every width from 320 to 1300: nothing runs out, the logo stays on one line', async () => {
    for (const u of ['/es/noche/', '/night/', '/']) { const p = await open(u, 1300); for (let w = 1300; w >= 320; w -= 20) { await p.setViewportSize({width: w, height: 800}); const r = await p.evaluate(() => [document.documentElement.scrollWidth - innerWidth, document.querySelector('.top>.brand').getBoundingClientRect().height < 60]); ok(r[0] <= 0 && r[1], `${u} at ${w}: ${r}`); } await p.done(); }
  });
  for (const noJs of [false, true]) for (const [u, w] of [['/about/', 390], ['/es/progreso/', 320], ['/es/noche/', 1280]]) await check(`menu opens and closes on ${u} at ${w}${noJs ? ' without script' : ''}`, async () => {
    const p = await open(u, w, {noJs}), s = p.locator('.sheet');
    ok(!await s.isVisible(), 'open at the start');
    await p.locator('.top .tools .po').click(); ok(await s.isVisible(), 'stays shut');
    const links = await s.locator('a:visible').evaluateAll(a => a.map(x => [x.getAttribute('href'), Math.round(x.getBoundingClientRect().height), x.textContent.trim()]));
    ok(links.length >= 11, links.length + ' links'); eq(links.filter(x => x[1] < 43 || !x[2]), [], 'low or empty links');
    ok(await s.evaluate(x => x.scrollWidth <= x.clientWidth && x.getBoundingClientRect().right <= innerWidth + 1), 'the menu is wider than the screen');
    await p.keyboard.press('Escape'); ok(!await s.isVisible(), 'Esc leaves it open');
    await p.locator('.top .tools .po').click(); await s.locator('button').first().click(); ok(!await s.isVisible(), 'the close button does nothing');
    const bad = p.bad.slice(); await p.done(); eq(bad, [], u);
  });
  await check('browsers without popover: the menu is a link', async () => {
    const p = await open('/es/ayuda/', 390);
    // the page as such a browser reads it: no popover, and the @supports block doesn't apply
    await p.evaluate(() => { const l = document.getElementById('vr-skin'), css = l.textContent;
      const st = new CSSStyleSheet(); st.replaceSync(css.replace(/:popover-open/g, ':not-known-here')); l.sheet.disabled = true; document.adoptedStyleSheets = [st]; document.querySelectorAll('[popover]').forEach(x => x.removeAttribute('popover')); });
    const a = p.locator('.top .tools .nopo').first(); ok(await a.isVisible(), 'no link'); ok(!await p.locator('.top .tools .po').first().isVisible(), 'both the button and the link'); ok(!await p.locator('.sheet').isVisible(), 'the menu lies open');
    await a.click(); ok(await p.locator('.sheet').isVisible(), 'the link opens nothing'); const x = p.locator('.sheet .nopo').first(); await x.click(); ok(!await p.locator('.sheet').isVisible(), 'it stays open'); await p.done();
  });
  await check('keyboard: skip link, search, menu', async () => {
    const p = await open('/es/guias/barco-fantasma-gta-6/', 1280);
    await p.keyboard.press('Tab'); let f = await p.evaluate(() => { const a = document.activeElement, b = a.getBoundingClientRect(); return [a.className, a.getAttribute('href'), b.top >= 0 && b.height >= 40]; }); eq(f, ['skip', '#content', true], 'first stop');
    await p.keyboard.press('Enter'); eq(await p.evaluate(() => document.activeElement.id), 'content', 'the skip link goes'); 
    await p.keyboard.press('Control+k'); await p.waitForTimeout(500); ok(await p.locator('input:focus').count() === 1, 'Ctrl+K opens no search'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    await p.locator('.top .tools .po').focus(); await p.keyboard.press('Enter'); await p.keyboard.press('Tab'); ok(await p.evaluate(() => !!document.activeElement.closest('.sheet')), 'Tab leaves the open menu'); await p.done();
  });
  for (const [u, w] of [['/guides/', 390], ['/es/progreso/', 1280], ['/es/noche/', 390]]) await check(`keyboard: the menu closes when you leave it, Escape goes back to its button, on ${u} at ${w}`, async () => {
    const p = await open(u, w), menu = p.locator('.sheet'), at = () => p.evaluate(() => { const a = document.activeElement, b = a.getBoundingClientRect(), x = document.elementFromPoint(b.left + Math.min(b.width, innerWidth) / 2, b.top + b.height / 2); return {in: !!a.closest('.sheet'), button: a.matches('.tools .po'), seen: !!x && (a === x || a.contains(x) || x.contains(a))}; });
    const enter = async () => { await p.locator('.top .tools .po').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(80); };
    await enter(); eq(await at(), {in: true, button: false, seen: true}, 'opened: the focus');
    await p.keyboard.press('Tab'); await p.keyboard.press('Tab'); await p.keyboard.press('Escape'); await p.waitForTimeout(80); ok(!await menu.isVisible(), 'Escape leaves it open'); eq((await at()).button, true, 'after Escape on the button');
    await enter(); let n = 0; while ((await at()).in && n++ < 30) await p.keyboard.press('Tab');
    await p.waitForTimeout(80); ok(n > 10 && n < 30, n + ' stops in the menu'); ok(!await menu.isVisible(), 'the menu stays open behind the keyboard'); ok((await at()).seen, 'the next stop is covered');
    await enter(); await p.keyboard.press('Shift+Tab'); await p.waitForTimeout(80); ok(!await menu.isVisible() && (await at()).seen, 'back out of the menu');
    const bad = p.bad.slice(); await p.done(); eq(bad, [], u);
  });
  for (const u of ['/about/', '/es/acerca/', '/progress/']) await check('footer on ' + u, async () => {
    for (const w of [320, 390, 1280]) { const p = await open(u, w); const r = await p.evaluate(() => { const a = [...document.querySelectorAll('footer .fl a')], b = a.map(x => x.getBoundingClientRect()); return {n: a.length, cols: new Set(b.map(x => Math.round(x.left))).size, low: b.filter(x => x.height < 43.5 || x.width < 43.5).length, wraps: a.filter(x => x.scrollHeight > 46).length, dots: [...document.querySelectorAll('footer .fl li')].filter(x => getComputedStyle(x, '::before').content !== 'none').length, high: Math.round(document.querySelector('footer').getBoundingClientRect().height)}; }); await p.done();
      ok(r.n >= 5 && !r.low && !r.wraps, `${w}: ${JSON.stringify(r)}`); if (w < 600) eq([r.cols, r.dots], [2, 0], `${w}: columns and dots`); else eq(r.dots, r.n - 1, `${w}: dots`); }
  });
  await check('the language link goes to the same page in the other language', async () => {
    for (const [a, b] of [['/night/', '/es/noche/'], ['/es/mapa/fauna/', '/map/wildlife/'], ['/gear/', '/es/equipo/'], ['/es/', '/'], ['/help/ps5-fixes/', '/es/ayuda/arreglos-ps5/'], ['/terms/', '/es/']]) { const p = await open(a, 390); const h = await p.locator('.top .tools a[hreflang]').getAttribute('href'); await p.done(); eq(h, b, a); }
  });
  await check('installed app: bottom bar, no second set of tabs', async () => {
    const p = await open('/es/noche/', 390); await p.evaluate(() => document.body.classList.add('vr-app')); eq(await p.locator('.tabs:visible').count(), 0, 'tabs'); ok(await p.locator('.top .tools .po').isVisible() && await p.locator('.top>.brand').isVisible(), 'logo or menu gone'); await p.done();
  });
  await check('wrong address in Spanish: the Spanish menu', async () => {
    const p = await open('/404.html', 390); await p.evaluate(() => { document.documentElement.lang = 'es'; }); const s = await p.locator('.top:visible').evaluateAll(x => x.map(e => e.lang)); eq(s, ['es'], 'header');
    await p.locator('.top.es .tools .po').click(); ok(await p.locator('#more-es').isVisible() && !await p.locator('#more-en').isVisible(), 'the wrong menu'); await p.done();
  });
};
