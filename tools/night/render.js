// node tools/night/render.js <plan.json> frames <first> <last> <out.mp4>   draws frames [first, last) at plan.fps
// node tools/night/render.js <plan.json> shots <t,t,...> <folder>           stills for checking
// node tools/night/render.js <plan.json> thumb <out.jpg>                    1280x720 thumbnail from plan.thumb
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
(async () => {
  const [, , planFile, mode, a, b, out] = process.argv, plan = JSON.parse(fs.readFileSync(planFile)), br = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  let failed = false; const p = await br.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => { failed = true; console.error('PAGE ERROR', e.message); });
  await p.goto('file://' + path.join(__dirname, 'scene.html')); await p.evaluate(x => init(x), plan);
  const jpg = async (fn, arg) => Buffer.from((await p.evaluate(fn, arg)).split(',')[1], 'base64');
  const frame = t => jpg(t => { draw(t); return cv.toDataURL('image/jpeg', .93); }, t);
  if (mode === 'shots') { fs.mkdirSync(b, { recursive: true }); for (const t of a.split(',')) fs.writeFileSync(path.join(b, `s_${String(Math.round(+t * 10)).padStart(6, '0')}.jpg`), await frame(+t)); }
  else if (mode === 'thumb') fs.writeFileSync(a, await jpg(o => { thumb(o); const c = document.createElement('canvas'); c.width = 1280; c.height = 720; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(cv, 0, 0, 1280, 720); return c.toDataURL('image/jpeg', .93); }, plan.thumb));
  else {
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(plan.fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-g', '60', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-threads', '1', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = +a; i < +b && !failed; i++) if (!ff.stdin.write(await frame(i / plan.fps))) await new Promise(r => ff.stdin.once('drain', r));
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); if (code) failed = true;
  }
  await br.close(); process.exit(failed ? 1 : 0);
})().catch(e => { console.error('RENDER ERROR', e.message); process.exit(1); });
