/* node tools/skin_check.js <built site> visible: what must be SEEN is seen, not only there in the markup. Affiliate disclosure above the
   first affiliate link and the right links on show (every page with Amazon or Razer links), sources, table cells, card descriptions. */
const fs = require('fs'), path = require('path');
const all = (site, want, dir = '') => fs.readdirSync(path.join(site, dir), {withFileTypes: true}).flatMap(e => e.isDirectory() ? (/^(\.git|e|v|r|js|img|og|skin)$/.test(e.name) ? [] : all(site, want, dir + '/' + e.name))
  : e.name === 'index.html' && want.test(fs.readFileSync(path.join(site, dir, e.name), 'utf8')) ? [dir + '/'] : []);
/* in the page. seen(e, text): e is drawn, not see-through, not cut away or covered: a click on its first line of text would hit it */
const tools = () => {
  document.documentElement.style.scrollBehavior = 'auto';
  window.seen = e => {
    if (!e.checkVisibility({opacityProperty: true, visibilityProperty: true, contentVisibilityAuto: false})) return false;
    const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), r = document.createRange();
    for (let n; (n = w.nextNode());) {
      if (!n.data.trim() || !n.parentElement.checkVisibility() || n.parentElement.closest('.em')) continue;
      r.selectNodeContents(n);
      let b = r.getClientRects()[0]; if (!b || b.width < 2 || b.height < 6) return false;
      if (b.top < 120 || b.bottom > innerHeight - 90) { scrollBy(0, b.top - innerHeight / 2); b = r.getClientRects()[0]; }
      const hit = document.elementFromPoint(Math.min(b.left + Math.min(b.width / 2, 20), innerWidth - 1), b.top + b.height / 2);
      return !!hit && (e.contains(hit) || (hit.contains(e) && getComputedStyle(e).display === 'contents'));
    }
    return false;
  };
  window.top0 = e => Math.round(e.getBoundingClientRect().top + scrollY);
};
/* affiliate links: those a tool put away with the hidden attribute (gift finder, console advisor) are off the page, all others are on it */
const money = () => {
  const links = [...document.querySelectorAll('a[rel~=sponsored]')], away = links.filter(a => a.closest('[hidden]')), on = links.filter(a => !a.closest('[hidden]')), show = links.filter(seen), says = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) if (/Amazon Associate|Afiliado de Amazon|commission|comisi[oó]n/i.test(n.data) && !n.parentElement.closest('script,style,a[rel~=sponsored]')) says.push(n.parentElement);
  const first = show.sort((a, b) => top0(a) - top0(b))[0], said = says.filter(e => (!first || e.compareDocumentPosition(first) & 4 || first.contains(e)) && seen(e) && parseFloat(getComputedStyle(e).fontSize) >= 12 && (!first || top0(e) <= top0(first)));
  said.forEach(e => e.setAttribute('data-said', ''));
  return {links: links.length, on: on.length, show: show.length, both: away.filter(seen).length, missing: on.filter(a => !show.includes(a)).map(a => a.textContent.slice(0, 40)), said: said.length};
};
const rest = ([phone, script]) => {   // .nc-nojs: the night clock's table for browsers without script
  const no = sel => { const l = [...document.querySelectorAll(sel)].filter(e => e.textContent.trim() && !e.closest(script ? '[hidden],.nc-nojs' : '[hidden]')); return [l.length, l.filter(e => !seen(e)).map(e => e.textContent.trim().slice(0, 40)).slice(0, 3)]; };
  const sources = no('main div.sources li, main div.sources h2');   // before anything is opened: sources are never folded away
  for (const d of document.querySelectorAll('main details:not([open])')) if (d.querySelector('table')) d.open = true;
  return {sources, cells: no('main table tbody :is(td,th)'), heads: phone ? [0, []] : no('main table thead th'),
    descriptions: no(phone ? '.one>.c small, .first.c small' : '.card.c small'), names: no('.card.c b'), facts: no('.card.c .fact')};
};
module.exports = async t => {
  const {check, open, eq, ok, contrast} = t, SITE = process.argv[2], paid = all(SITE, /rel="[^"]*\bsponsored\b/), dressed = all(SITE, /<!--SKIN-->/);
  const go = async (w, list, fn) => { const p = await open(list[0], w), base = p.url().replace(/^(https?:\/\/[^/]+).*/, '$1'), wrong = []; for (const u of list) { await p.goto(base + u); await p.evaluate(tools); await fn(p, u, m => wrong.push(`${u} ${m}`)); } await p.done(); eq(wrong, [], 'pages'); };
  await check('pages to look at', async () => { ok(paid.length >= 23, paid.length + ' pages with affiliate links'); ok(dressed.length > 140, dressed.length + ' dressed pages'); });
  for (const w of [390, 1280]) await check(`affiliate links and disclosure at ${w}`, async () => go(w, paid, async (p, u, bad) => {
    const r = await p.evaluate(money); if (process.env.SAY) console.log(w, u, JSON.stringify(r));
    if (!r.links) bad('has no link'); if (r.show !== r.on || r.both || r.missing.length) bad(`shows ${r.show} of ${r.on} affiliate links: ${r.missing.slice(0, 3)}`);
    if (!r.said) bad('shows no disclosure above the first affiliate link'); else { const c = await p.evaluate(contrast, '[data-said]'); if (c[0] < 4.5) bad('disclosure is too pale ' + c); }
  }));
  for (const w of [390, 1280]) await check(`gift finder and console advisor at ${w}`, async () => {
    const p = await open('/guides/gta-6-gift-guide/', w); await p.evaluate(tools);
    const cards = () => p.evaluate(() => ({want: document.querySelector('#vr-gift-count').textContent.match(/\d+/)[0], on: [...document.querySelectorAll('.vrgcard')].filter(seen).length, m: [...document.querySelectorAll('.vrgcard:not([hidden]) .btns a')].filter(a => !seen(a)).length}));
    const at = [], links = []; for (const [n, v] of [['platform', 'xsx'], ['platform', 'ps5pro'], ['platform', 'unknown'], ['platform', 'ps5']]) { await p.locator(`#vr-gifts input[name=${n}][value=${v}]`).check(); const c = await cards(), m = await p.evaluate(money); eq(c, {want: String(c.on), on: c.on, m: 0}, v + ' gifts'); eq([m.show, m.both, m.missing], [m.on, 0, []], v + ' affiliate links'); at.push(c.on); links.push(m.show); }
    await p.selectOption('#vr-gift-cat', 'headset'); const c = await cards(); await p.done(); eq(c.want, String(c.on), 'headsets'); ok(c.on >= 1 && c.on < at[3], 'the menu changes nothing ' + c.on); ok(new Set(links).size > 1, 'the choice changes no link ' + links);
    const g = await open('/es/equipo/', w); await g.evaluate(tools); const a = await g.evaluate(money); await g.locator('#vr-advisor [data-pick=xsx]').click(); const b = await g.evaluate(money); await g.done(); ok(b.show < a.show && b.show === b.on && b.both === 0 && b.said > 0, 'advisor ' + JSON.stringify([a, b]));
  });
  await check('without script every affiliate link and its disclosure stand there', async () => { for (const u of ['/guides/gta-6-gift-guide/', '/gear/', '/']) { const p = await open(u, 390, {noJs: true}); await p.evaluate(tools); const r = await p.evaluate(money); await p.done(); eq([r.show, r.missing, r.said > 0], [r.links, [], true], u); } });
  await check('without script the hours of the night clock stand in a table', async () => { for (const u of ['/night/', '/es/noche/']) { const p = await open(u, 390, {noJs: true}); await p.evaluate(tools); const r = await p.evaluate(rest, [true, false]); await p.done(); ok(r.cells[0] > 20, r.cells[0] + ' cells'); eq(r.cells[1], [], u); } });
  for (const w of [390, 1280]) await check(`sources, table cells and cards at ${w}`, async () => { const n = {}; await go(w, dressed, async (p, u, bad) => {
    const r = await p.evaluate(rest, [w < 720, true]); for (const [k, [many, gone]] of Object.entries(r)) { n[k] = (n[k] || 0) + many; if (gone.length) bad(`${k} not visible: ${gone.join(' | ')}`); }
  }); console.log(w, JSON.stringify(n)); ok(n.sources > 1000 && n.cells > 1200 && n.names > 550 && n.facts > 200 && n.descriptions > (w < 720 ? 5 : 550), 'too little to look at ' + JSON.stringify(n)); });
  for (const w of [390, 1280]) await check(`gift guide at ${w}: the menu like the progress page's, words in the middle of the buttons`, async () => {
    const css = e => { const s = getComputedStyle(e); return [s.borderTopColor, s.borderTopLeftRadius, s.backgroundColor, s.color, s.font, s.paddingLeft, e.offsetHeight >= 44]; };
    let p = await open('/progress/', w); const want = await p.locator('.sk-progress select').first().evaluate(css); await p.done();
    p = await open('/guides/gta-6-gift-guide/', w); eq(await p.locator('#vr-gift-cat').evaluate(css), want, 'menu');
    const off = await p.evaluate(() => [...document.querySelectorAll('main .item[href*="amazon.com"]')].filter(a => a.offsetParent).map(a => { const r = document.createRange(); r.selectNodeContents(a.firstChild); const q = r.getBoundingClientRect(), b = a.getBoundingClientRect(); return [a.textContent.slice(0, 30), Math.round((q.top - b.top) - (b.bottom - q.bottom))]; }));
    await p.done(); ok(off.length > 8, off.length + ' buttons'); eq(off.filter(x => Math.abs(x[1]) > 2), [], 'words off the middle, px');
  });
};
