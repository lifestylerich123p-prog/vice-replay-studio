/* node tools/skin_check.js <built site> contrast: Windows contrast themes, a light and a dark one (site/assets/skin/contrast.css). They take
   away shadows, gradients and background colours. Every button, plate and bar must still have a line around it, what is pressed or
   current must look different, and no label may be cut. Look at it with viewport pictures: a fullPage one drops the forced colours. */
const fs = require('fs'), path = require('path');
module.exports = async t => {
  const {check, open, eq, ok, wide, contrast, SITE} = t;
  const ids = JSON.parse(fs.readFileSync(path.join(SITE, 'js/spots-en.json'), 'utf8')).spots.map(s => s[1]);
  const seed = {'vr-map-found': JSON.stringify(Object.fromEntries(ids.slice(0, 20).map(i => [i, 1])))};
  const PAGES = ['/', '/es/', '/guides/', '/es/guias/', '/guides/gta-6-garage-codes/', '/es/guias/gimnasios-gta-6/', '/guides/gta-6-cheats/', '/guides/gta-6-gift-guide/', '/progress/', '/es/progreso/', '/night/', '/es/noche/',
    '/map/vehicles/', '/es/respuestas/', '/help/', '/gear/', '/about/'];
  for (const [theme, w] of [['light', 390], ['dark', 1280]]) await check(`${theme} contrast theme at ${w}`, async () => {
    const wrong = [], seen = {};
    for (const u of PAGES) {
      const p = await open(u, w, {seed, ctx: {forcedColors: 'active', colorScheme: theme}}); await p.waitForTimeout(250);
      eq(await p.evaluate(() => getComputedStyle(document.body).backgroundColor), theme === 'light' ? 'rgb(255, 255, 255)' : 'rgb(0, 0, 0)', 'the theme is on');
      const r = await p.evaluate(() => { const out = [], n = {}, see = s => [...document.querySelectorAll(s)].filter(x => x.checkVisibility() && x.getBoundingClientRect().width > 1);
        document.querySelectorAll('main details').forEach(d => { d.open = true; });
        const name = x => (x.className.baseVal ?? x.className) + ' ' + x.textContent.trim().slice(0, 24), line = (x, s = 'Top') => { const c = getComputedStyle(x); return c['border' + s + 'Style'] !== 'none' && parseFloat(c['border' + s + 'Width']) >= 1; };
        for (const s of ['main button', '.tools>button', '.b1', '.b2', '.vrme-file', '.r-cat .item', '.plate', '.pl', '.score .big', '.bar', 'main progress', '.pin', '.mpin', '.key', '.chips a']) for (const x of see(s)) { n[s] = 1; if (!line(x)) out.push('no line around ' + s + ': ' + name(x)); }
        for (const x of see('.tabs :is([aria-current],.in)')) if (!(innerWidth >= 1100 && x.className === 'in')) { n.tab = 1; if (parseFloat(getComputedStyle(x).borderBottomWidth) < 3) out.push('the current tab: ' + name(x)); }
        const on = see('main [aria-pressed=true]'), off = see('main [aria-pressed=false]'), bg = x => getComputedStyle(x).backgroundColor; if (on.length) n.pressed = 1;
        for (const x of on) if (off.some(y => bg(y) === bg(x))) out.push('pressed looks like not pressed: ' + name(x));
        const rgb = v => (v.match(/[\d.]+/g) || []).map(Number), page = rgb(bg(document.body)), lum = v => v.slice(0, 3).map(n => { n /= 255; return n <= .03928 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4; }).reduce((s, n, i) => s + n * [.2126, .7152, .0722][i], 0);
        for (const x of on) { const b = rgb(bg(x)), al = b[3] ?? 1, p = lum(b.slice(0, 3).map((n, i) => n * al + page[i] * (1 - al))), q = lum(rgb(getComputedStyle(x).color));   // the theme's Highlight lets the page shine through
          const r = (Math.max(p, q) + .05) / (Math.min(p, q) + .05); if (r < 4.5) out.push('pressed, contrast ' + r.toFixed(1) + ': ' + name(x)); }
        for (const x of see('.bar i')) if (bg(x) === getComputedStyle(document.body).backgroundColor) out.push('an empty bar');
        for (const x of see('.sk .i,.vrj svg')) { const c = getComputedStyle(x), q = getComputedStyle(x.parentElement); if (c.stroke !== q.color) out.push('an icon in another colour than its words: ' + name(x.parentElement)); }
        return {out, n}; });
      for (const s in r.n) seen[s] = 1; wrong.push(...[...new Set(r.out)].slice(0, 4).map(x => u + ' ' + x));
      const low = await p.evaluate(contrast, '.plate *,.pl,.score .big *'); if (low[0] < 4.5) wrong.push(`${u} contrast ${low}`);
      if (await p.evaluate(wide) > 0) wrong.push(u + ' too wide');
      const small = p.locator('.plate small').first();   // the label must look the same with and without the number under it
      if (await small.count()) { seen.label = 1; const clip = await small.boundingBox(), a = await p.screenshot({clip}); await p.evaluate(() => document.querySelectorAll('.plate b').forEach(b => { b.style.visibility = 'hidden'; })); if (!a.equals(await p.screenshot({clip}))) wrong.push(u + ' the number covers its label'); }
      wrong.push(...p.bad.slice(0, 2)); await p.done();
    }
    eq(wrong, [], 'pages'); eq(['main button', '.plate', '.pl', '.score .big', '.bar', 'main progress', '.key', '.mpin', 'tab', 'pressed', 'label'].filter(x => !seen[x]), [], 'never looked at');
  });
  await check('the open menu has an edge', async () => { const p = await open('/about/', 1280, {ctx: {forcedColors: 'active'}}); await p.locator('.top .tools .po').click(); eq(await p.locator('.sheet').evaluate(x => getComputedStyle(x).borderTopWidth), '2px', 'line'); await p.done(); });
};
