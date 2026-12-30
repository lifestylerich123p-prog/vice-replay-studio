// node tools/art/draw.js <list.json> <folder>   our own backgrounds: [{"name": "desk-game", "scene": "desk", "opts": {...}}] -> JPGs (1620x2880)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [, , listFile, out] = process.argv, list = JSON.parse(fs.readFileSync(listFile)), K = 1.5; fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch({ args: ['--allow-file-access-from-files'] }), p = await br.newPage(); let bad = 0; p.on('pageerror', e => { bad++; console.error('PAGE ERROR', e.message); });
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(() => Promise.all(['40px Anton', '800 40px Mont'].map(f => document.fonts.load(f))));
  for (const it of list) {
    if (it.scene === 'art3d') continue;                      // our 3D miniatures: tools/art3d/mini.py
    const d = await p.evaluate(([o, K]) => { cv = document.getElementById('c'); cv.width = 1080 * K; cv.height = 1920 * K; g = cv.getContext('2d', { alpha: false }); g.setTransform(K, 0, 0, K, 0, 0); g.globalAlpha = 1; A[o.scene](o.opts || {}); return cv.toDataURL('image/jpeg', .92); }, [it, K]);
    fs.writeFileSync(path.join(out, it.name + '.jpg'), Buffer.from(d.split(',')[1], 'base64')); console.log(it.name);
  }
  await br.close(); process.exit(bad ? 1 : 0);
})().catch(e => { console.error('DRAW ERROR', e.message); process.exit(1); });
