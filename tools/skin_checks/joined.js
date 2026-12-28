/* node tools/skin_check.js <built site> joined: every kind of page belongs to one design (same header, headings, dates, boxes,
   fields, buttons), and EVERY dressed page fits its window and stands still while it loads */
const fs = require('fs'), path = require('path');
module.exports = async t => {
  const {check, open, eq, ok, wide} = t;
  const KINDS = ['/', '/es/', '/guides/', '/es/guias/', '/guides/gta-6-garage-codes/', '/es/guias/barco-fantasma-gta-6/', '/guides/gta-6-launch-live/', '/es/guias/precio-gta-6/', '/guides/gta-6-cheats/', '/guides/gta-6-map-leonida-places/',
    '/map/vehicles/', '/answers/', '/help/', '/es/ayuda/arreglos-ps5/', '/night/', '/progress/', '/es/progreso/', '/about/', '/links/'];
  for (const w of [390, 1280]) await check(`one design at ${w}`, async () => {
    const seen = {};
    for (const u of KINDS) {
      const p = await open(u, w);
      const r = await p.evaluate(() => { const see = s => [...document.querySelectorAll(s)].filter(x => x.checkVisibility() && x.getBoundingClientRect().width > 1), css = x => getComputedStyle(x), box = x => x.getBoundingClientRect(), out = {}, add = (k, v) => (out[k] ??= new Set()).add(v);
        const top = see('.top')[0]; add('header', [box(top).height, box(top).left].map(Math.round).join()); add('logo', Math.round(box(see('.top>.brand')[0]).left));
        for (const h of see('main h1')) add('font of the heading', css(h).fontFamily.split(',')[0]);
        for (const h of see('main h2')) { add('font of section headings', css(h).fontFamily.split(',')[0] + ' ' + css(h).textTransform); add('mark in front of a section heading', getComputedStyle(h, '::before').display === 'none' || getComputedStyle(h, '::before').content === 'none'); }
        for (const h of see('main>h2,main article>h2,main .hc>h2,main .hg>h2')) add('size of section headings', css(h).fontSize);
        for (const h of see('main .box')) add('frames around boxes', css(h).borderTopWidth);
        for (const h of see('main .box h3')) add('headings in boxes', css(h).textTransform + ' ' + css(h).fontSize + ' ' + css(h).color);
        for (const h of see('main input[type=search],#vr-ask-q,.ct-in input,.vs input')) if (box(h).height > 40) add('search fields', css(h).borderRadius + ' ' + css(h).backgroundColor + ' ' + css(h).borderTopColor);
        for (const h of see('.b1,.b2,.chips a,.vs-k button,.ct-chips button')) add('buttons', css(h).borderTopLeftRadius);
        for (const h of see('main .meta')) add('date lines', css(h).fontSize);
        return Object.fromEntries(Object.entries(out).map(([k, v]) => [k, [...v]])); });
      await p.done();
      for (const [k, v] of Object.entries(r)) for (const x of v) ((seen[k] ??= {})[x] ??= []).push(u);
    }
    for (const [k, v] of Object.entries(seen)) ok(Object.keys(v).length === 1, `${k} differ: ` + JSON.stringify(v));
    ok(Object.keys(seen).length >= 10, 'too little to compare: ' + Object.keys(seen));
  });
  const SITE = process.argv[2], all = [];
  (function walk(d) { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); if (e.isDirectory()) e.name !== '.git' && walk(f); else if (e.name.endsWith('.html') && fs.readFileSync(f, 'utf8').includes('<!--SKIN-->')) all.push('/' + path.relative(SITE, f).replace(/index\.html$/, '')); } })(SITE);
  // a page carries only the parts it uses (USES in studio/skin/__init__.py): no rule of a part left out may find something in it
  const DIR = path.join(__dirname, '../../site/assets/skin'), css = Object.fromEntries(fs.readdirSync(DIR).filter(f => f.endsWith('.css')).map(f => [f, fs.readFileSync(path.join(DIR, f), 'utf8')]));
  const missing = css => { const rules = (list, out = []) => { for (const r of list) r.selectorText ? out.push(r.selectorText) : r.cssRules && rules(r.cssRules, out); return out; }, here = new Set(rules(document.getElementById('vr-skin').sheet.cssRules));
    for (const [f, text] of Object.entries(css)) { const s = new CSSStyleSheet(); s.replaceSync(text); for (const x of rules(s.cssRules)) if (!here.has(x)) for (const y of [x.replace(/::[\w-]+/g, '')]) try { if (document.querySelector(y)) return f + ': ' + x; } catch (e) { /* a selector that only makes sense with its pseudo element */ } } };
  for (const w of [320, 1280]) await check(`every page at ${w}: nothing runs out, nothing jumps`, async () => {
    ok(all.length > 140, all.length + ' pages'); const wrong = [], queue = [...all];
    await Promise.all([0, 1].map(async () => { while (queue.length) { const u = queue.pop(), p = await open(u, w); await p.waitForTimeout(150); const n = await p.evaluate(wide), s = await p.evaluate(() => window.shift), gone = await p.evaluate(missing, css), bad = p.bad.slice(); await p.done();
      if (gone) wrong.push(`${u} lacks the styles of ${gone}`); if (n > 0) wrong.push(`${u} ${n} px too wide`); if (s >= .05) wrong.push(`${u} jumps ${s.toFixed(3)}`); if (bad.length) wrong.push(u + ' ' + bad[0]); } }));
    eq(wrong, [], 'pages');
  });
  // a first visit on a slow line: the fonts come 0.7 s after the page. Normally the pages that jumped before Dec 28, every kind and each tenth page;
  // "joined all" opens every page (4 minutes). A page named here: its heading breaks its lines anew, see HEADING_FIT in studio/skin/__init__.py
  const JUMPED = ['/es/guias/como-ganar-dinero-gta-6/', '/es/guias/gimnasios-gta-6/', '/es/guias/misiones-secretas-gta-6/', '/guides/gta-6-deals/', '/guides/gta-6-criminal-profile/', '/guides/gta-6-beginner-tips/', '/es/guias/codigo-gta-6-no-funciona/', '/guides/gta-6-how-long-to-beat/'];
  const slow = t.all ? all : [...new Set([...KINDS, ...JUMPED, ...all.filter((u, i) => i % 10 === 0)])];
  for (const w of [390, 1280]) await check(`fonts late at ${w}: nothing jumps`, async () => {
    const wrong = [], queue = [...slow]; t.late.fonts = 700;
    try { await Promise.all([0, 1].map(async () => { while (queue.length) { const u = queue.pop(), p = await open(u, w); await p.waitForTimeout(250); const s = await p.evaluate(() => window.shift); await p.done();
      if (s >= .05) wrong.push(`${u} jumps ${s.toFixed(3)}`); } })); } finally { t.late.fonts = 0; }
    eq(wrong, [], 'pages');
  });
};
