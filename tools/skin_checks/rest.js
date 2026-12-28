/* node tools/skin_check.js <built site> rest: map categories, answers, help, night clock, cheats, news, about and legal, links, 404 (studio/skin/rest.py) */
module.exports = async t => {
  const {check, open, eq, ok, WIDTHS, wide, contrast} = t;
  const PAGES = ['/map/places/', '/es/mapa/lugares/', '/map/wildlife/', '/es/mapa/easter-eggs/', '/map/vehicles/', '/es/mapa/talleres-de-tuneo/', '/answers/', '/es/respuestas/', '/help/', '/es/ayuda/', '/help/ps5-fixes/', '/es/ayuda/mods-seguros/',
    '/night/', '/es/noche/', '/guides/gta-6-cheats/', '/es/guias/trucos-gta-6/', '/guides/gta-6-launch-live/', '/es/guias/gta-6-lanzamiento-en-vivo/', '/about/', '/es/acerca/', '/contact/', '/privacy/', '/terms/', '/es/privacidad/', '/links/', '/404.html'];
  for (const w of WIDTHS) for (let i = 0; i < PAGES.length; i += 9) await check(`pages ${i + 1}-${Math.min(i + 9, PAGES.length)} at ${w}`, async () => {
    for (const u of PAGES.slice(i, i + 9)) {
      const p = await open(u, w); await p.walk();
      const r = await p.evaluate(() => { const see = s => [...document.querySelectorAll(s)].filter(x => x.offsetParent), box = x => x.getBoundingClientRect(), m = document.querySelector('main');
        return {low: see('main .item,main .act a,main .chips a,main .toc2 summary,main .toc2 a,main #vr-ask-q,main button').filter(x => box(x).height < (matchMedia('(pointer:fine)').matches && x.closest('.toc2') ? 34 : 43.5)).map(x => x.textContent.trim().slice(0, 30) + ' ' + Math.round(box(x).height)).slice(0, 3),
          high: document.querySelectorAll('img[fetchpriority=high]').length, broken: [...document.querySelectorAll('main img')].filter(x => x.offsetParent && x.complete && !x.naturalWidth).map(x => x.src), out: see('main p,main a,main b,main small,main img,main td').filter(x => !x.closest('table,.chips,.motel,.hh,svg,[class*=nc-],.nb-bar') && box(x).width > 1 && box(x).right > innerWidth + 1).map(x => x.className + x.textContent.slice(0, 30)).slice(0, 3),
          long: see('.sk-r main p').filter(x => box(x).width > 780).length, shift: window.shift, h1: document.querySelectorAll('h1').length}; });
      const n = await p.evaluate(wide), low = await p.evaluate(contrast, 'main p,main .item,main small,main h2,main h3,main .mpin,main .act a,main .vra a,main .toc2 a,main li,main button'), bad = p.bad.slice(); await p.done();
      eq(r.low, [], u + ' small targets'); ok(r.high <= 1, u + ` ${r.high} high priority pictures`); eq(r.broken, [], u + ' missing pictures'); eq(r.out, [], u + ' runs out on the right'); eq(r.long, 0, u + ' lines too long to read'); ok(r.shift < .05, `${u} jumps ${r.shift.toFixed(3)}`); ok(n <= 0, `${u} is ${n} px too wide`); ok(low[0] >= 4.5, `${u} contrast ${low}`); eq(bad, [], u);
    }
  });
  await check('map categories: pins in the colour of the map, links to the map', async () => {
    const got = {};
    for (const [u, c] of [['/map/places/', 'rgb(214, 0, 111)'], ['/map/wildlife/', 'rgb(0, 229, 210)'], ['/map/easter-eggs/', 'rgb(255, 95, 174)'], ['/map/vehicles/', 'rgb(255, 197, 49)'], ['/map/mod-shops/', 'rgb(255, 154, 77)']]) {
      const p = await open(u, 390), n = await p.locator('.vrcat-list>li').count(); eq(await p.locator('.mpin').count(), n, u + ' pins'); ok(n >= 7, n + ' places'); const a = await p.locator('.mpin').first().evaluate(x => getComputedStyle(x).backgroundColor); await p.done(); got[u] = a; ok(c === a, `${u} ${a} instead of ${c}`);
    }
  });
  await check('answers: the search and the topic links', async () => {
    const p = await open('/es/respuestas/', 1280); const all = await p.locator('.vra:visible').count(); await p.fill('#vr-ask-q', 'casino'); await p.waitForTimeout(250); const n = await p.locator('.vra:visible').count(); ok(n >= 0 && n < all / 3, `${n} of ${all}`);
    await p.fill('#vr-ask-q', ''); await p.waitForTimeout(250); eq(await p.locator('.vra:visible').count(), all, 'back to all'); const a = p.locator('.chips a').last(), h = await a.getAttribute('href'); await a.click(); const y = await p.locator(h).evaluate(x => x.getBoundingClientRect().top); await p.done(); ok(y > -5 && y < 860, h + ' at ' + y);
  });
  await check('help: contents list on a phone without script, open on a computer', async () => {
    let p = await open('/help/ps5-fixes/', 390, {noJs: true}); ok(!await p.locator('.toc2 a').first().isVisible(), 'open at the start'); await p.locator('.toc2 summary').click(); const a = p.locator('.toc2 a').nth(2); ok(await a.isVisible(), 'stays shut'); const h = await a.getAttribute('href'); await a.click(); const y = await p.locator(h).evaluate(x => x.getBoundingClientRect().top); await p.done(); ok(y > -5 && y < 840, 'the heading is at ' + y);
    p = await open('/es/ayuda/ajustes-ps5/', 1280); ok(await p.locator('.toc2 a').first().isVisible(), 'shut on a computer'); await p.done();
  });
  await check('cheat finder and night clock still work', async () => {
    let p = await open('/guides/gta-6-cheats/', 390); const s = p.locator('#ct-q'); await s.scrollIntoViewIfNeeded(); const say = () => p.locator('.ct-say').innerText(), n = await say(); await s.fill('armor'); await p.waitForTimeout(600); const m = await say(); eq(p.bad, [], 'cheats'); await p.done(); ok(m !== n && /^\d+/.test(m), `${m} after typing, before ${n}`);
    p = await open('/night/', 390); const a = await p.locator('#nc').innerText(); await p.locator('#nc button', {hasText: '+10 min'}).click(); await p.waitForTimeout(150); const b = await p.locator('#nc').innerText(); eq(p.bad, [], 'night'); await p.done(); ok(a !== b, 'the clock stands still');
  });
  await check('wrong address: motel, suggestions in both languages', async () => {
    const p = await open('/404.html', 390); ok(await p.locator('.motel img').isVisible(), 'no motel'); eq(await p.locator('.dib:visible').allInnerTexts(), ['Illustration'], 'label'); ok(await p.locator('main .item:visible').count() >= 5, 'too few ways back'); await p.evaluate(() => { document.documentElement.lang = 'es'; }); eq(await p.locator('.dib:visible').allInnerTexts(), ['Ilustración'], 'Spanish label'); await p.done();
  });
};
