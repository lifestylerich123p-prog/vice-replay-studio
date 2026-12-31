/* Checks of the part "progress" (studio/skin/progress.py) on the built site: node tools/skin_check.js <site> progress */
const {onPicture} = require('./home.js');
const PAGES = [['/progress/', 'en'], ['/es/progreso/', 'es']], J = JSON.stringify;

module.exports = async ({check, open, eq, ok, WIDTHS, wide, contrast}) => {
  /* A returning visitor: the entries are written as the map writes them, then the page is loaded again. */
  async function visit(u, w, n, more = {}) {
    const p = await open(u, w);
    p.ids = await p.evaluate(() => { const D = JSON.parse(document.getElementById('vr-me-data').textContent); return D.pins.filter(x => D.notrack.indexOf(x.cat) < 0).map(x => x.id); });
    const f = {}; for (let i = 0; i < n; i++) f[p.ids[i * 101 % p.ids.length]] = 1;
    await p.evaluate(([f, more]) => { if (Object.keys(f).length) localStorage.setItem('vr-map-found', JSON.stringify(f)); for (const k in more) localStorage.setItem(k, more[k]); }, [f, more]);
    await p.reload({waitUntil: 'load'}); await p.waitForSelector('#vr-me.vrme-on'); await p.waitForTimeout(150);
    p.have = Object.keys(f).sort(); return p;
  }
  const lit = p => p.evaluate(() => document.querySelectorAll('.wn .lit').length);
  const found = p => p.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('vr-map-found') || '{}')).sort());

  for (const [u, lang] of PAGES) for (const w of WIDTHS) await check(`progress ${lang} at ${w}`, async () => {
    const p = await visit(u, w, 12, {'vr-map-saved': J({'skunk-ape': 1})});
    const shift = await p.evaluate(() => window.shift); await p.evaluate(() => document.querySelectorAll('#vr-me details').forEach(d => { d.open = true; })); await p.walk();
    const r = await p.evaluate(() => ({h1: document.querySelectorAll('h1').length, high: document.querySelectorAll('img[fetchpriority=high]').length,
      low: [...document.querySelectorAll('.pt a,#vr-me a,#vr-me button,#vr-me select,#vr-me summary,.pt button')].filter(e => e.offsetParent && !e.closest('p.fine,td,.vrme-item,.vpp-next') && e.getBoundingClientRect().height < 43.5).map(e => e.textContent.trim().slice(0, 30)),
      over: [...document.querySelectorAll('.vrme-item,.keys li')].filter(e => { const b = e.querySelector('button'), a = e.querySelector('a,span'); if (!b || !a || !e.offsetParent) return false; const x = a.getBoundingClientRect(), y = b.getBoundingClientRect(); return x.right > y.left + 1 && x.bottom > y.top && x.top < y.bottom; }).map(e => e.textContent.slice(0, 30)),
      narrow: [...document.querySelectorAll('.vrme-item>a,.keys a')].filter(e => e.offsetParent && e.getBoundingClientRect().width < 90).length}));
    const one = await p.evaluate(() => { const right = document.querySelector('#vrme-next').getBoundingClientRect().right;
      return {chapter: document.getElementById('vrme-chap').getBoundingClientRect().right <= right + .5, tall: [...document.querySelectorAll('#vr-me :is(.vrme-mark,.vrme-own)')].filter(b => b.offsetParent && b.offsetHeight > 46).length,
        words: ['.every .vrme-mark', '#vrme-veh .vrme-own'].map(q => { const b = document.querySelector(q + '[aria-pressed=false]'), x = b.querySelector('.nx'); return x && getComputedStyle(x).clipPath !== 'none' ? b.firstChild.nodeValue : b.textContent; })}; });
    const names = [await p.getByRole('button', {name: lang === 'es' ? 'Marcar encontrado: ' : 'Mark found: '}).count(), await p.getByRole('button', {name: lang === 'es' ? 'Marcar que lo tengo' : 'Mark owned', exact: true}).count()];
    const n = await p.evaluate(wide), low = await p.evaluate(contrast, '#vr-me :is(p,a,b,small,li,button,summary,h2,h3,label,th,td,.num,.pin,.key,.vpp-num)'), pic = await onPicture(p, '.menu a,h1,.lede,.of,figcaption,.lg li,.acts button'), bad = p.bad.slice();
    await p.done();
    ok(n <= 0, n + ' px too wide'); eq(bad, [], 'errors'); eq(r.h1, 1, 'h1'); eq(r.low, [], 'targets under 44 px'); eq(r.over, [], 'names under a button'); eq(r.narrow, 0, 'names squeezed'); ok(r.high <= 1, 'high priority pictures');
    eq(one, {chapter: true, tall: 0, words: lang === 'es' ? (w < 480 ? ['Marcar', 'Marcar'] : ['Marcar encontrado', 'Marcar que lo tengo']) : ['Mark found', 'Mark owned']}, 'chapter menu inside the margin, marks on one line, their words'); ok(names[0] > 40 && names[1] > 3, 'whole names for screen readers: ' + names);
    ok(shift < .05, 'the page jumps ' + shift.toFixed(3)); ok(low[0] >= 4.5, 'contrast ' + low); ok(pic[0] >= 4.5, 'contrast at the top ' + pic);
  });

  for (const [u, lang] of PAGES) for (const n of [0, 1, 29, 999]) await check(`progress ${lang}: ${n} spots found before`, async () => {
    const p = await visit(u, 390, n), all = p.ids.length, k = Math.min(n, all);
    const r = await p.evaluate(() => ({count: document.getElementById('vrme-count').textContent.trim(), bar: document.getElementById('vrme-bar').value, label: document.querySelector('.city').getAttribute('aria-label'),
      on: document.querySelectorAll('.every .vrme-mark[aria-pressed=true]').length, rows: document.querySelectorAll('.every li').length, windows: document.querySelectorAll('.wn rect').length, whole: document.querySelector('.city').classList.contains('whole')}));
    const l = await lit(p), f = await found(p), bad = p.bad.slice(); await p.done();
    eq(r.count, `${k} / ${all}`, 'count'); eq([l, r.on, r.rows, r.windows], [k, k, all, all], 'windows lit, marks in the list, rows, windows'); eq(r.whole, k === all, 'the whole city'); ok(r.label.startsWith(r.count), 'spoken: ' + r.label); eq(f, p.have, 'saved entry unchanged'); eq(bad, [], 'errors');
  });

  await check('a window lights and goes out again; the list stays where it is', async () => {
    const p = await visit('/progress/', 390, 0); await p.click('.every summary');
    const id = 'giant-crab', b = p.locator(`.every .vrme-mark[data-id="${id}"]`); await b.scrollIntoViewIfNeeded(); await b.hover(); const at = () => b.evaluate(e => e.getBoundingClientRect().top), y = await at();
    await b.click(); await p.waitForTimeout(100);
    eq([await lit(p), await found(p), await b.getAttribute('aria-pressed'), await p.textContent('#vrme-count')], [1, [id], 'true', `1 / ${p.ids.length}`], 'after a mark');
    const y2 = await at(), f = await p.evaluate(() => { const a = document.activeElement; return a.dataset.id + ' ' + !!a.closest('.every'); }); ok(Math.abs(y2 - y) < 3, `the button moved from ${y} to ${y2}`); eq(f, id + ' true', 'focus');
    ok(/Giant crab/.test(await b.getAttribute('aria-label')), 'the button names its spot');
    await b.click(); await p.waitForTimeout(100); eq([await lit(p), await found(p)], [0, []], 'after taking it back');
    await p.click('#vrme-today .vrme-mark'); await p.waitForTimeout(100); eq(await lit(p), 1, "today's spot lights one too"); const bad = p.bad.slice(); await p.done(); eq(bad, [], 'errors');
  });

  await check('a mark made on the map in another tab shows up here', async () => {
    const p = await visit('/progress/', 390, 0), q = await p.context().newPage(); await q.goto(new URL('/about/', p.url()).href);
    await q.evaluate(() => localStorage.setItem('vr-map-found', '{"giant-crab":1,"skunk-ape":1}')); await p.waitForTimeout(400); const n = await lit(p), c = await p.textContent('#vrme-count'); await p.done(); eq([n, c], [2, `2 / ${p.ids.length}`], 'windows, count');
  });

  await check('chapter filter, saved spots, screen switch', async () => {
    const p = await visit('/progress/', 390, 3, {'vr-map-saved': J({'giant-crab': 1, 'skunk-ape': 1})});
    eq(await p.textContent('#vr-saved-n'), '2', 'saved spots in the closed section'); await p.click('summary:has(#vr-saved-n)'); eq(await p.locator('#vrme-saved li:visible').count(), 2, 'saved spots listed');
    const before = await p.locator('#vrme-next li').count(), lk = await p.evaluate(() => getComputedStyle(document.getElementById('vrme-locked')).display); await p.selectOption('#vrme-chap', '1'); await p.waitForTimeout(150);
    ok(before > 0 && (await p.locator('#vrme-locked').isVisible()) && lk === 'none', 'line about spots of later chapters'); ok((await p.locator('#vrme-tracker + p + table').textContent()).includes('1'), 'chapter in the table');
    const can = await p.evaluate(() => 'wakeLock' in navigator); eq(await p.locator('#vrme-awake').isVisible(), can, 'screen switch'); const bad = p.bad.slice(); await p.done(); eq(bad, [], 'errors');
  });

  await check('backup and import: everything comes back in another browser', async () => {
    const p = await visit('/es/progreso/', 390, 9, {'vr-track-vehicles': J({squalo: 1})}); await p.click('summary:has-text("Copia de seguridad")');
    const [d] = await Promise.all([p.waitForEvent('download'), p.click('#vrme-export')]), file = await d.path(), ids = p.have, own = await p.evaluate(() => localStorage.getItem('vr-track-vehicles'));
    const q = await visit('/progress/', 1280, 0); await q.click('summary:has-text("Backup")'); await q.setInputFiles('#vrme-import', file); await q.waitForTimeout(400);
    eq([await found(q), await lit(q), await q.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('vr-track-vehicles'))))], [ids, ids.length, Object.keys(JSON.parse(own))], 'spots, windows, vehicles');
    const m = await q.evaluate(() => { const b = document.getElementById('vrme-msg').getBoundingClientRect(); return [document.getElementById('vrme-msg').textContent.length > 0, b.top >= 0 && b.bottom <= innerHeight]; }); await p.done(); await q.done(); eq(m, [true, true], 'the answer is on the screen');
  });

  /* The answer after every action: on the screen, on top, clear of the app's bar and of its notices, wherever the button stands. */
  const answer = (p, what) => p.evaluate(what => { const m = document.getElementById('vrme-msg'), r = m.getBoundingClientRect(), t = document.elementFromPoint(r.x + 20, r.y + r.height / 2);
    const free = [...document.querySelectorAll('.vr-bar,.vr-toast')].map(e => e.getBoundingClientRect()).every(b => r.bottom <= b.top || r.top >= b.bottom || r.right <= b.left || r.left >= b.right);
    return m.textContent && r.top >= 0 && r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && m.contains(t) && free ? '' : `${what}: "${m.textContent.slice(0, 40)}" at ${Math.round(r.top)} to ${Math.round(r.bottom)}, on top ${m.contains(t)}, clear ${free}`; }, what);
  const byHand = p => p.evaluate(() => { try { delete Navigator.prototype.share; } catch (e) { /* none */ } Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: () => Promise.reject(new Error('no'))}}); });
  for (const [u, lang, w, app] of [['/progress/', 'en', 390, 0], ['/es/progreso/', 'es', 320, 1], ['/progress/', 'en', 1280, 1], ['/es/progreso/', 'es', 1280, 0]]) await check(`the answer to a backup, an import and a share is seen: ${lang} at ${w}${app ? ', installed app' : ''}`, async () => {
    const p = await open(u, w), wrong = [];
    if (app) await p.addInitScript(() => { const m = window.matchMedia; window.matchMedia = q => /standalone/.test(q) ? {matches: true, addListener() {}, addEventListener() {}} : m.call(window, q); });
    await p.evaluate(() => { const D = JSON.parse(document.getElementById('vr-me-data').textContent), f = {}; D.pins.slice(0, 12).forEach(x => { f[x.id] = 1; }); localStorage.setItem('vr-map-saved', JSON.stringify(f)); localStorage.setItem('vr-map-found', JSON.stringify(f)); });
    await p.reload(); await p.waitForSelector('#vr-me.vrme-on'); await p.waitForTimeout(150); await p.evaluate(() => document.querySelectorAll('.set .sec').forEach(d => { d.open = true; })); await byHand(p);
    if (app) { eq(await p.locator('.vr-bar').count(), 1, 'the bar of the app'); await p.evaluate(() => window.dispatchEvent(new Event('offline'))); await p.waitForSelector('.vr-toast'); await p.waitForTimeout(100); }
    const at = (sel, y) => p.evaluate(([sel, y]) => { document.getElementById('vrme-msg').textContent = ''; scrollTo(0, document.querySelector(sel).getBoundingClientRect().top + scrollY - y); }, [sel, y]);
    const press = sel => p.evaluate(sel => document.querySelector(sel).click(), sel), gave = async what => { await p.waitForTimeout(250); const x = await answer(p, what); if (x) wrong.push(x); };
    let file; for (const y of [120, 600]) {
      await at('#vrme-export', y); const [d] = await Promise.all([p.waitForEvent('download'), press('#vrme-export')]); file = await d.path(); await gave('backup, button at ' + y);
      await at('#vrme-export', y); await p.setInputFiles('#vrme-import', {name: 'b.json', mimeType: 'application/json', buffer: Buffer.from('garbage')}); await gave('wrong file, button at ' + y);
      await at('#vrme-export', y); await p.setInputFiles('#vrme-import', file); await gave('import, button at ' + y);
      await at('#vrme-share', y); await press('#vrme-share'); await gave('share text, button at ' + y);
    }
    await p.evaluate(() => { navigator.clipboard.writeText = () => Promise.resolve(); }); await at('#vrme-share', 600); await press('#vrme-share'); await gave('copied');
    const bad = p.bad.slice(); await p.done(); eq(wrong, [], 'not seen'); eq(bad, [], 'errors');
  });

  await check('a share text to copy by hand stays until it is closed, a short answer leaves', async () => {
    const p = await open('/progress/', 390); await p.addInitScript(() => { const s = window.setTimeout; window.setTimeout = (f, t) => s(f, t === 12000 ? 250 : t); });   // 12 s in a moment
    await p.reload(); await p.waitForSelector('#vr-me.vrme-on'); await p.waitForTimeout(150); await byHand(p); const text = () => p.textContent('#vrme-msg'), x = p.locator('.say button');
    eq(await x.isVisible(), false, 'no button without an answer'); await p.click('#vrme-share'); await p.waitForTimeout(700); ok(/\/progress\//.test(await text()), 'the share text is gone: ' + await text());
    const b = await x.boundingBox(); ok(b.width >= 44 && b.height >= 44, 'its button is small'); await x.click(); eq(await text(), '', 'closed');
    await p.focus('#vrme-share'); await p.keyboard.press('Enter'); await p.waitForTimeout(100); await p.keyboard.press('Escape'); eq([await text(), await p.evaluate(() => document.activeElement.id)], ['', 'vrme-share'], 'Escape closes it, the focus stays');
    await p.setInputFiles('#vrme-import', {name: 'b.json', mimeType: 'application/json', buffer: Buffer.from('garbage')}); await p.waitForTimeout(80); ok(await text(), 'no answer to a wrong file'); await p.waitForTimeout(600); eq(await text(), '', 'a short answer leaves'); const bad = p.bad.slice(); await p.done(); eq(bad, [], 'errors');
  });

  for (const [u, lang, names] of [['/progress/', 'en', {'Giant crab': 'giant-crab', 'Skunk Ape': 'skunk-ape', 'Egg tower': 'egg-tower'}], ['/es/progreso/', 'es', {'Cangrejo gigante': 'giant-crab', 'Skunk Ape': 'skunk-ape', 'Torre del huevo': 'egg-tower'}]]) await check(`full list ${lang}: the button beside a name saves that spot`, async () => {
    const p = await visit(u, 390, 0), got = {}; await p.click('.every summary');
    for (const name in names) { await p.locator('.every li').filter({hasText: name}).locator('button').click(); got[name] = (await found(p)).filter(x => !Object.values(got).includes(x)).join(); }
    await p.done(); eq(got, names, 'saved');
  });

  await check('share: numbers only', async () => {
    const p = await visit('/progress/', 390, 4); await p.evaluate(() => { window.sent = []; navigator.share = x => { window.sent.push(x); return Promise.resolve(); }; }); await p.click('#vrme-share'); await p.waitForTimeout(100);
    const s = await p.evaluate(() => JSON.stringify(window.sent)); await p.done(); ok(s.includes(`4 / ${p.ids.length}`) || s.includes(`4/${p.ids.length}`) || /\b4 of/.test(s), 'shared: ' + s);
  });

  await check("a browser that can't save says so at the top", async () => {
    const p = await open('/progress/', 390, {noJs: false}); await p.context().addInitScript(() => { Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('blocked', 'SecurityError'); }}); });
    await p.reload(); await p.waitForTimeout(300); const y = await p.evaluate(() => { const e = document.getElementById('vrme-nosave'); return e ? e.getBoundingClientRect().top : -1; }); await p.done(); ok(y > 0 && y < 600, 'the note is at ' + y);
  });

  await check('without script: the list and its links, no dead buttons', async () => {
    for (const [u] of PAGES) { const p = await open(u, 390, {noJs: true}); const s = p.locator('.every summary'); await s.click();
      const r = [await p.locator('.every li a:visible').count(), await p.locator('#vr-me button:visible,.pt button:visible,#vr-me select:visible,#vr-me input:visible').count(), await p.locator('noscript').count() > 0, await p.locator('.sec:visible').count()], n = await p.locator('.wn rect').count(); await p.done(); eq(r, [n, 0, true, 3], u); }
  });
};
