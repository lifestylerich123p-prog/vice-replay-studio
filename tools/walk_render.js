/* Vice Replay 16:9 website walkthrough renderer (owner Nov 29, "Website traffic, audience conversion and revenue" #5:
 * "one original, low-cost longer tutorial... screen recordings and useful demonstrations").
 *
 * Films the REAL page in Chromium at 1920x1080 and pipes frames into ffmpeg. Deterministic:
 *  - the page clock is a fake clock advanced exactly one frame per frame (page.clock.install + runFor), so the map's
 *    own animations (Leaflet fly-to, tile fades) play smoothly and identically on every render
 *  - CSS transitions are off; scrolling is our own eased camera (the site's scrollIntoView is disabled while filming)
 *  - clicks are real mouse clicks on the real controls; typing is real key presses; the overlay never fakes a result
 * Input: a plan JSON from studio/walkthrough.py. Output: <out>.mp4 (video only) + <report>.json (QA data).
 *
 *     node tools/walk_render.js plan.json
 */
const fs = require('fs');
const { spawn } = require('child_process');
const { chromium } = require(process.env.PW_PATH || '/opt/node-tools/node_modules/playwright');

const plan = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const [W, H] = plan.viewport;
const FPS = plan.fps, N = Math.round(plan.duration * FPS), DT = 1000 / FPS;
const ease = x => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: plan.dpr,
    locale: plan.lang === 'es' ? 'es-419' : 'en-US' });
  await ctx.route(/cloudflareinsights|googletagmanager|\/e\/[a-z-]+\//, r => r.abort());   // never count our own renders
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: new URL(plan.url).origin });  // Copy link
  const page = await ctx.newPage();
  await page.clock.install({ time: new Date(plan.clock) });
  await page.addInitScript(() => { Element.prototype.scrollIntoView = function () {}; });  // the camera is ours
  const NO_MOTION = `*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important;caret-color:transparent!important}
    html{overflow:hidden!important}`;
  // PHONE MODE (owner Nov 29: "clear mobile demonstrations"): the site runs in a phone-sized frame on a 16:9 stage;
  // captions sit beside the phone; taps are real clicks inside it. `site` is where the website lives, `page` the stage.
  let site = page, OX = 0, OY = 0;
  const seed = async fr => fr.evaluate(s => {
    localStorage.clear();
    const f = {}; s.found.forEach(i => { f[i] = 1; });
    localStorage.setItem('vr-map-found', JSON.stringify(f));
  }, plan.seed);
  if (plan.phone) {
    const P = plan.phone;
    // The stage must live on the site's own origin: a blank stage makes the framed site an insecure context, and
    // secure-only features (the "Keep the screen on" button, clipboard) then disappear from the demo.
    await page.goto(new URL('/404.html', plan.url).href, { waitUntil: 'load' });
    await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;height:100%;overflow:hidden;
      background:radial-gradient(ellipse at 30% 40%,#3a0f4e 0%,#0d0717 72%)}
      .phone{position:absolute;left:${P.left}px;top:${(H - P.h) / 2 - 14}px;width:${P.w}px;height:${P.h}px;padding:14px;
      border-radius:46px;background:#06030b;box-shadow:0 0 0 3px #2a1838,0 30px 80px rgba(0,0,0,.6),0 0 60px rgba(255,31,142,.25)}
      iframe{display:block;width:${P.w}px;height:${P.h}px;border:0;border-radius:32px;background:#0d0717}</style></head>
      <body><div class="phone"><iframe id="site" allow="screen-wake-lock; clipboard-write" src="${plan.url}"></iframe></div></body></html>`, { waitUntil: 'load' });
    site = page.frames().find(f => f !== page.mainFrame() && f.url().startsWith(new URL(plan.url).origin));
    if (!site) throw new Error('phone iframe did not load ' + plan.url);
    await seed(site);
    await site.goto(plan.url, { waitUntil: 'load' });
    const o = await page.evaluate(() => { const r = document.getElementById('site').getBoundingClientRect(); return { x: r.left, y: r.top }; });
    OX = o.x; OY = o.y;
    await site.evaluate(() => document.fonts.ready);
    await site.addStyleTag({ content: NO_MOTION });
  } else {
    await page.goto(plan.url, { waitUntil: 'load' });
    await seed(page);
    await page.reload({ waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
  }
  await page.addStyleTag({ content: `
    ${plan.phone ? '' : NO_MOTION}
    #pv{position:fixed;inset:0;pointer-events:none;z-index:2147483647;font-family:var(--body,system-ui)}
    #pv .bar{position:absolute;left:0;right:0;bottom:0;min-height:62px;padding:10px 120px;display:flex;align-items:center;justify-content:center;
      background:rgba(13,7,23,.9);border-top:3px solid #ff1f8e;color:#fff;font:700 25px/1.25 var(--body,system-ui);text-align:center}
    #pv.pvphone .bar{left:${plan.phone ? plan.phone.left + plan.phone.w + 90 : 0}px;right:70px;top:38%;bottom:auto;min-height:0;padding:0 0 0 26px;
      justify-content:flex-start;text-align:left;background:none;border-top:0;border-left:5px solid #ff1f8e;font:700 40px/1.2 Montserrat,system-ui,sans-serif}
    #pv .chip{position:absolute;left:16px;top:14px;padding:6px 12px;border-radius:999px;background:rgba(13,7,23,.86);
      border:2px solid #00e5d2;color:#00e5d2;font:800 15px var(--body,system-ui);letter-spacing:.02em}
    #pv.pvphone .chip{left:${plan.phone ? plan.phone.left + plan.phone.w + 90 : 16}px;top:30%;font:800 18px Montserrat,system-ui,sans-serif}
    #pv .wm{position:absolute;right:18px;top:16px;color:#00e5d2;font:800 15px var(--body,system-ui);opacity:.9;
      text-shadow:0 1px 3px #000}
    #pv .rip{position:absolute;border:4px solid #ff1f8e;border-radius:50%;box-shadow:0 0 18px #ff1f8e}
    #pv .ring{position:absolute;border:4px solid #00e5d2;border-radius:12px;box-shadow:0 0 22px rgba(0,229,210,.7)}
    #pv .end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;
      background:radial-gradient(ellipse at 50% 35%,#3a0f4e 0%,#0d0717 70%);color:#fff;text-align:center}
    #pv .end .brand{font:400 64px/1 'Anton',Impact,sans-serif;letter-spacing:.02em}#pv .end .brand span{color:#00e5d2}
    #pv .end .url{font:800 44px var(--body,system-ui);color:#fff;background:#d6006f;padding:10px 26px;border-radius:14px}
    #pv .end .url2{font:700 26px var(--body,system-ui);color:#00e5d2}
    #pv .end .free{font:600 22px var(--body,system-ui);color:#e8dcf5}
    #pv .end .legal{font:500 16px var(--body,system-ui);color:#b9a8cc;margin-top:18px}` });
  if (plan.phone) await page.addStyleTag({ url: new URL('/fonts/fonts.css', plan.url).href }).catch(() => {});
  await page.evaluate(ph => { const d = document.createElement('div'); d.id = 'pv'; if (ph) d.className = 'pvphone'; document.body.appendChild(d); }, !!plan.phone);

  const hlSeen = {};           // beats whose highlighted element was visible at least once
  const report = { actions: [], missing: [], tiles_waits: 0, search_hits: null, popup_after_search: null,
                   counter: [], end_frames: 0, beats: plan.beats.map(b => ({ id: b.id, start: b.start, end: b.end })) };
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(FPS), plan.out]);
  let ffErr = ''; ff.stderr.on('data', d => { ffErr += d; });

  const scrollFor = async cam => site.evaluate(c => {
    const el = document.querySelector(c.target);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return Math.max(0, Math.round(r.top + scrollY - c.offset));
  }, cam);
  // camera targets per beat (page coordinates do not move while filming: the page's own scrolling is disabled)
  const camY = [];
  for (const b of plan.beats) camY.push(await scrollFor(b.camera));
  let curY = camY[0] || 0;
  await site.evaluate(y => window.scrollTo(0, y), curY);

  const pending = [];          // actions not yet performed, sorted by time
  plan.beats.forEach((b, bi) => b.actions.forEach(a => pending.push({ ...a, beat: bi })));
  pending.sort((a, b) => a.t - b.t);
  const ripples = [];          // {x, y, t}
  const typing = [];           // {selector, text, t0, cps}

  for (let i = 0; i < N; i++) {
    const t = i / FPS;
    const bi = plan.beats.findIndex(b => t >= b.start && t < b.end);
    const beat = bi >= 0 ? plan.beats[bi] : null;
    // camera: ease from the previous beat's scroll position to this beat's over its first 0.8 s
    if (beat && camY[bi] != null) {
      const from = bi > 0 && camY[bi - 1] != null ? camY[bi - 1] : camY[bi];
      const y = Math.round(from + (camY[bi] - from) * ease((t - beat.start) / 0.8));
      if (y !== curY) { await site.evaluate(v => window.scrollTo(0, v), y); curY = y; }
    }
    // actions due now
    while (pending.length && pending[0].t <= t + 1e-6) {
      const a = pending.shift();
      if (a.type === 'reveal') {      // scroll the control's own scrollable panel (e.g. the map legend) so it shows
        await site.evaluate(sel => {
          const el = document.querySelector(sel);
          if (!el) return;
          let p = el.parentElement;
          while (p && !(p.scrollHeight > p.clientHeight + 2 && /(auto|scroll)/.test(getComputedStyle(p).overflowY))) p = p.parentElement;
          if (!p) return;
          const er = el.getBoundingClientRect(), pr = p.getBoundingClientRect();
          if (er.bottom > pr.bottom) p.scrollTop += er.bottom - pr.bottom + 12;
          else if (er.top < pr.top) p.scrollTop -= pr.top - er.top + 12;
        }, a.selector);
        continue;
      }
      const box = await site.evaluate(sel => {
        const el = document.querySelector(sel);
        if (!el) return null;
        const r = el.getBoundingClientRect();
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        // really visible = the control itself is what a finger would hit there (not clipped, not covered)
        const h = document.elementFromPoint(cx, cy);
        return { x: cx, y: cy, w: r.width, h: r.height, hit: !!h && (h === el || el.contains(h) || (h.tagName === 'LABEL' && h.contains(el))) };
      }, a.selector).then(b => b && Object.assign(b, { x: b.x + OX, y: b.y + OY }));
      if (!box || box.w === 0) { report.missing.push({ t: +t.toFixed(2), selector: a.selector, type: a.type }); continue; }
      const tap = ['click', 'select', 'type'].includes(a.type);
      const onScreen = !tap || (box.hit && (plan.phone ? (box.x > OX && box.x < OX + plan.phone.w && box.y > OY && box.y < OY + plan.phone.h)
        : (box.x > 0 && box.x < W && box.y > 0 && box.y < H - 62)));
      report.actions.push({ t: +t.toFixed(2), type: a.type, selector: a.selector, on_screen: onScreen,
                            rect: [box.x - box.w / 2, box.y - box.h / 2, box.x + box.w / 2, box.y + box.h / 2].map(v => Math.round(v * plan.dpr)) });
      if (a.type === 'click') { ripples.push({ x: box.x, y: box.y, t }); await page.mouse.click(box.x, box.y); }
      else if (a.type === 'select') { ripples.push({ x: box.x, y: box.y, t }); await site.selectOption(a.selector, a.value); }
      else if (a.type === 'type') { ripples.push({ x: box.x, y: box.y, t }); await page.mouse.click(box.x, box.y); typing.push({ text: a.text, t0: t, n: 0, cps: a.cps || 7 }); }
      else if (a.type === 'clear') { await site.fill(a.selector, ''); }   // e.g. empty the search box (fires 'input')
      else if (a.type === 'probe-search') {
        report.search_hits = await site.evaluate(() => document.querySelectorAll('.leaflet-marker-icon.vrpin').length);
      }
    }
    for (const ty of typing) {        // one key press at a time, at a typing speed a viewer can read
      const due = Math.min(ty.text.length, Math.floor((t - ty.t0) * ty.cps));
      while (ty.n < due) { await page.keyboard.type(ty.text[ty.n]); ty.n++; }
    }
    await page.clock.runFor(DT);
    // let map tiles that the last move asked for finish loading (real network time, not video time)
    for (let k = 0; k < 8; k++) {
      const ok = await site.evaluate(() => [...document.querySelectorAll('#vrmap img.leaflet-tile')].every(im => im.complete));
      if (ok) break;
      report.tiles_waits++;
      await new Promise(r => setTimeout(r, 60));
    }
    if (beat && beat.probe && Math.abs(t - (beat.start + beat.probe.at)) < 0.5 / FPS) {
      const v = await site.evaluate(p => ({ popup: !!document.querySelector('.leaflet-popup-content'),
        popup_text: (document.querySelector('.leaflet-popup-content') || {}).textContent || '',
        counter: (document.querySelector(p.counter) || {}).textContent || '' }), beat.probe);
      v.t = +t.toFixed(2); v.beat = beat.id;
      report.counter.push(v);
    }
    // overlay
    const endOn = t >= plan.end.start;
    if (endOn) report.end_frames++;
    const html = [];
    if (endOn) {
      const a = ease((t - plan.end.start) / 0.5);
      html.push(`<div class="end" style="opacity:${a.toFixed(3)}"><div class="brand">VICE <span>REPLAY</span></div>` +
        `<div class="url">${esc(plan.end.url)}</div><div class="url2">${esc(plan.end.url2)}</div>` +
        `<div class="free">${esc(plan.end.free)}</div><div class="legal">${esc(plan.end.legal)}</div></div>`);
    } else if (beat) {
      const a = Math.min(ease((t - beat.start) / 0.3), ease((beat.end - t) / 0.25));
      html.push(`<div class="bar" style="opacity:${a.toFixed(3)}">${esc(beat.caption)}</div>`);
      html.push(`<div class="chip">${esc(beat.chapter)}</div><div class="wm">${esc(plan.watermark)}</div>`);
      if (beat.highlight && t - beat.start > 0.4) {
        const r = await site.evaluate(sel => { const e = document.querySelector(sel); if (!e) return null; const b = e.getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height }; }, beat.highlight)
          .then(b => b && Object.assign(b, { x: b.x + OX, y: b.y + OY }));
        if (r && r.w) {
          html.push(`<div class="ring" style="left:${r.x - 6}px;top:${r.y - 6}px;width:${r.w + 12}px;height:${r.h + 12}px;opacity:${ease((t - beat.start - 0.4) / 0.4).toFixed(3)}"></div>`);
          hlSeen[beat.id] = true;
        }
      }
    }
    for (const rp of ripples) {
      const k = (t - rp.t) / 0.6;
      if (k < 0 || k > 1) continue;
      const s = 18 + 46 * ease(k);
      html.push(`<div class="rip" style="left:${rp.x - s / 2}px;top:${rp.y - s / 2}px;width:${s}px;height:${s}px;opacity:${(1 - k).toFixed(3)}"></div>`);
    }
    await page.evaluate(h => { document.getElementById('pv').innerHTML = h; }, html.join(''));
    const jpg = await page.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await browser.close();
  if (code !== 0) throw new Error('ffmpeg failed: ' + ffErr.slice(-400));
  // a highlighted element that never became visible during its beat means the beat showed nothing: QA fails it
  for (const b of plan.beats)
    if (b.highlight && !hlSeen[b.id]) report.missing.push({ t: +b.start.toFixed(2), selector: b.highlight, type: 'highlight', beat: b.id });
  fs.writeFileSync(plan.report, JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ frames: N, actions: report.actions.length, missing: report.missing.length, tiles_waits: report.tiles_waits }));
})().catch(e => { console.error(e.stack || String(e)); process.exit(1); });
