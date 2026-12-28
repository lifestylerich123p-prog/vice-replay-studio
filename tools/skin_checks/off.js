/* Each part of the look switched off, one home page per part under /off/<part>/: made and called by tests/test_skin_off.py. */
const fs = require('fs'), path = require('path');
module.exports = async ({check, open, eq, ok, wide}) => {
  for (const part of fs.readdirSync(path.join(process.argv[2], 'off'))) for (const w of [320, 1280]) await check(`without ${part} at ${w}`, async () => {
    const p = await open(`/off/${part}/`, w); await p.waitForTimeout(150);
    const r = await p.evaluate(() => { const g = document.createRange(), h = document.querySelector('h1'); g.selectNodeContents(h); const b = g.getBoundingClientRect(), top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
      const pics = [...document.querySelectorAll('main img')].filter(i => i.offsetParent).map(i => i.getBoundingClientRect()).filter(i => i.top < innerHeight && i.height > innerHeight * .8).length;
      return {seen: b.width > 100 && b.height > 20 && b.top >= 0 && b.bottom < innerHeight && !!top && h.contains(top), pics, search: document.getElementById('vs').getBoundingClientRect().width > 200, menu: [...document.querySelectorAll('header a,nav a')].filter(a => a.offsetParent).length > 3}; });
    const n = await p.evaluate(wide), bad = p.bad.slice(); await p.done();
    eq(r, {seen: true, pics: 0, search: true, menu: true}, 'heading in the first window, a picture that fills it, search, menu'); ok(n <= 0, n + ' px too wide'); eq(bad, [], 'errors');
  });
};
