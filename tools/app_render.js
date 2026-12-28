/* Vice Replay app Short renderer (Dec 28, owner: "Let try to post a how the app works video").
 *
 * Films the REAL site as a player uses it on a phone, across several pages: search -> result -> map -> mark found ->
 * tracker. tools/promo_render.js films one page with a camera; this one keeps the site in a phone-width frame under the
 * caption band and follows real links. Deterministic: a fake page clock advances one frame per frame, the site's CSS
 * transitions are off, every tap is a real mouse click, typing is real key presses, and page loads take no video time.
 * Input: one JSON plan (studio/promo.py, template "app"). Output: <out>.mp4 (video only) + <report>.json (QA data).
 *
 *     node tools/app_render.js plan.json
 */
const fs = require('fs');
const { spawn } = require('child_process');
const { chromium } = require(process.env.PW_PATH || '/opt/node-tools/node_modules/playwright');

const plan = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const [W, H] = plan.viewport, FPS = plan.fps, N = Math.round(plan.duration * FPS), DT = 1000 / FPS;
const SAFE = plan.safe, TOP = plan.frame_top, FH = H - TOP;
const ease = x => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const NO_MOTION = `*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important;caret-color:transparent!important}
  html{scrollbar-width:none!important}`;

(async () => {
  const browser = await chromium.launch({ args: ['--no-proxy-server'] });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: plan.dpr, hasTouch: true,
    serviceWorkers: 'block', locale: plan.lang === 'es' ? 'es-419' : 'en-US', reducedMotion: 'reduce' });
  await ctx.route(/cloudflareinsights|googletagmanager|\/e\/[a-z-]+\//, r => r.abort());   // never count our own renders
  const page = await ctx.newPage();
  await page.clock.install({ time: new Date(plan.clock) });
  await page.addInitScript(() => { Element.prototype.scrollIntoView = function () {}; });    // the camera is ours
  await page.goto(new URL('/404.html', plan.url).href, { waitUntil: 'load' });              // a stage on the site's origin
  // a player mid-game: every n-th trackable spot, never the one the video is about to mark
  const seeded = await page.evaluate(async s => {
    const doc = new DOMParser().parseFromString(await (await fetch(s.data_page)).text(), 'text/html');
    const D = JSON.parse(doc.getElementById('vr-me-data').textContent), no = {}, f = {};
    (D.notrack || []).forEach(c => { no[c] = 1; });
    D.pins.filter(x => !no[x.cat] && x.id !== s.skip).filter((x, i) => i % s.every === 0).forEach(x => { f[x.id] = 1; });
    localStorage.clear();
    localStorage.setItem('vr-map-found', JSON.stringify(f));
    return Object.keys(f).length;
  }, plan.seed);
  await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;height:100%;overflow:hidden;background:#0d0717}
    #fr{position:absolute;left:0;top:${TOP}px;width:${W}px;height:${FH}px;overflow:hidden}
    iframe{display:block;transform-origin:50% 150px;width:${W}px;height:${FH}px;border:0;background:#0d0717}
    #pv{position:fixed;inset:0;pointer-events:none;font-family:Montserrat,system-ui,sans-serif}
    #pv .ghost{position:absolute;left:0;top:${TOP}px;width:${W}px;height:${FH}px}
    #pv .band{position:absolute;left:0;right:0;top:0;height:${TOP}px;background:linear-gradient(#0d0717 0,#1a0b2c 100%);border-bottom:2px solid #ff1f8e}
    #pv .wmk{position:absolute;left:20px;top:${SAFE.top + 2}px;font-weight:800;font-size:13px;color:#00e5d2}
    #pv .steps{position:absolute;right:20px;top:${SAFE.top + 8}px;display:flex;gap:5px}
    #pv .steps i{width:18px;height:5px;border-radius:3px;background:rgba(255,255,255,.22)}#pv .steps i.on{background:#ff1f8e}
    #pv .head{position:absolute;left:18px;right:18px;top:${SAFE.top + 25}px;height:40px;display:flex;align-items:center;justify-content:center;
      font-family:Anton,Impact,sans-serif;font-size:27px;line-height:1.1;color:#fff;text-transform:uppercase;white-space:nowrap}
    #pv .head span b{font-weight:400;color:#00e5d2;margin-right:9px}
    #pv .sub{position:absolute;left:18px;right:18px;top:${SAFE.top + 69}px;text-align:center;font-weight:700;font-size:14px;line-height:1.25;color:#f4eefc}
    #pv .tap{position:absolute;border-radius:50%;border:3px solid #fff;background:rgba(255,31,142,.35)}
    #pv .dot{position:absolute;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:#fff;box-shadow:0 0 0 4px rgba(255,31,142,.9),0 4px 14px rgba(0,0,0,.6)}
    #pv .ring{position:absolute;border:3px solid #00e5d2;border-radius:12px;box-shadow:0 0 0 4px rgba(0,229,210,.25),0 0 24px rgba(0,229,210,.6)}
    #pv .chk{position:absolute;left:50%;font-family:Anton,Impact,sans-serif;font-size:34px;color:#fff;background:#0a7a45;border-radius:14px;padding:6px 18px;white-space:nowrap;box-shadow:0 8px 28px rgba(0,0,0,.6)}
    #pv .end{position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 40%,#3a0d4f 0%,#0d0717 70%);text-align:center}
    #pv .end>div{position:absolute;left:0;right:0}
    #pv .end .wm{font-family:Anton,Impact,sans-serif;font-size:46px;color:#fff}#pv .end .wm em{font-style:normal;color:#00e5d2}
    #pv .end .tg{font-family:Anton,Impact,sans-serif;font-size:20px;color:#00e5d2;text-transform:uppercase}
    #pv .end .url{font-family:Anton,Impact,sans-serif;font-size:36px;line-height:1.2;color:#fff}#pv .end .url span{display:inline-block;background:#d6006f;padding:8px 18px;border-radius:12px}
    #pv .end .bio{font-family:Anton,Impact,sans-serif;font-size:21px;line-height:1.2;color:#0d0717;text-transform:uppercase}#pv .end .bio span{background:#00e5d2;padding:5px 14px;border-radius:10px}
    #pv .end .fr{padding:0 54px;font-weight:700;font-size:15px;line-height:1.3;color:#f4eefc}
    #pv .end .lg{padding:0 54px;font-size:13px;line-height:1.3;color:#e2d6f3}</style></head>
    <body><div id="fr"><iframe id="site" src="${plan.url}"></iframe></div><div id="pv"></div></body></html>`, { waitUntil: 'load' });
  await page.addStyleTag({ url: new URL('/fonts/fonts.css', plan.url).href });
  await page.evaluate(() => Promise.all(['27px Anton', '700 14px Montserrat', '800 13px Montserrat'].map(f => document.fonts.load(f))));
  const site = page.frames().find(f => f !== page.mainFrame());
  if (!site) throw new Error('the site frame did not load');

  const settle = async sel => {                      // real time, no video time: a page load is a cut
    for (let k = 0; k < 200; k++) {
      await page.clock.runFor(50);
      const ok = await site.evaluate(s => document.readyState === 'complete' && !!document.querySelector(s) &&
        [...document.querySelectorAll('img.leaflet-tile')].every(i => i.complete), sel).catch(() => false);
      if (ok) { await site.evaluate(() => document.fonts.ready); return; }
      await new Promise(r => setTimeout(r, 40));
    }
    throw new Error('page not ready: ' + sel + ' on ' + site.url());
  };
  const box = sel => site.evaluate(s => {
    const m = s.match(/^(.*)>>\s*text=(.+)$/);         // "css >> text=Map": the visible element with exactly that text
    const e = m ? [...document.querySelectorAll(m[1].trim())].find(x => x.textContent.trim() === m[2] && x.getBoundingClientRect().height)
      : [...document.querySelectorAll(s)].find(x => x.getBoundingClientRect().height);
    if (!e) return null;
    const r = e.getBoundingClientRect(), h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return { x: r.left, y: r.top, w: r.width, h: r.height, doc: r.top + scrollY, fs: parseFloat(getComputedStyle(e).fontSize) || 16,
             hit: !!h && (h === e || e.contains(h) || h.contains(e)) };
  }, sel);
  // a slow push-in per beat keeps the picture moving; taps and rings follow the same transform
  let Z = 1; const OX = W / 2, OY = 150;
  const px = x => OX + (x - OX) * Z, py = y => TOP + OY + (y - OY) * Z;
  const setZ = z => { Z = z; return page.evaluate(v => { document.getElementById('site').style.transform = `scale(${v})`; }, z); };
  const setY = y => site.evaluate(v => window.scrollTo(0, v), y);
  const yFor = async k => { const b = await box(k.target); if (!b) throw new Error('camera target not found: ' + k.target);
    return Math.max(0, Math.round(b.doc - (k.offset ?? 16))); };

  await settle(plan.beats[0].camera[0].target);
  await site.addStyleTag({ content: NO_MOTION });
  const report = { frames: N, seeded, actions: [], controls: [], highlights: [], boxes: {}, safe_violations: [], pages: [site.url()],
                   min_site_px: 1e9, min_overlay_px: 1e9, zoom: [1, 1] };
  const pending = [], taps = [], typing = [], stamps = [];
  plan.beats.forEach((b, bi) => b.actions.forEach(a => pending.push({ ...a, beat: bi })));
  pending.sort((a, b) => a.t - b.t);
  // every step must really change the page: a tap that does nothing stops the render (Dec 28 review)
  const clicks = [], checks = [], spotSaved = id => page.evaluate(i => !!JSON.parse(localStorage.getItem('vr-map-found') || '{}')[i], id);
  const verify = async e => e.saved ? spotSaved(e.saved) : e.pressed ? (await site.locator(e.pressed).first().getAttribute('aria-pressed')) === 'true' : site.evaluate(([s, txt]) => [...document.querySelectorAll(s)].some(x =>
    x.getBoundingClientRect().height && (!txt || /\d/.test(x.textContent))), [e.selector, !!e.number]);
  const lit = g => site.evaluate(c => [...document.querySelectorAll(`.city .bg[data-c="${c}"] .wn rect`)].map(r => r.classList.contains('lit')), g);
  let held = null, windowSel = null; const reveals = plan.beats.filter(b => b.reveal).map(b => ({ ...b.reveal, t: b.start + b.reveal.at }));
  const cams = plan.beats.flatMap(b => b.camera.map(k => ({ ...k, t: b.start + k.at })));
  let camI = -1, fromY = 0, toY = 0, camT = -9, move = 0.45, curY = -1, ghost = null, navs = [], zBeat = -1, zFrom = 1, zNav = null;

  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(FPS), plan.out]);
  let ffErr = ''; ff.stderr.on('data', d => { ffErr += d; });

  for (let i = 0; i < N; i++) {
    const t = i / FPS, ending = t >= plan.end.start;
    const bi = plan.beats.findIndex(b => t >= b.start && t < b.end), beat = bi >= 0 ? plan.beats[bi] : null;

    // a tapped link opens a moment after the finger lands; the old page fades into the new one
    if (beat && !ending) {
      const [z0, z1] = beat.zoom || [1, 1.035], k = (t - beat.start) / (beat.end - beat.start), z = z0 + (z1 - z0) * k;
      if (bi !== zBeat) { zFrom = bi === 0 ? z0 : Z; zBeat = bi; zNav = null; }
      // a page opened inside the beat starts wide (nothing cut at the edges) and settles to the full width
      await setZ(zNav !== null && beat.zoom ? 1 + 0.03 * (1 - ease((t - zNav) / (beat.end - zNav))) : zFrom + (z - zFrom) * ease((t - beat.start) / 0.45));
      report.zoom = [Math.min(report.zoom[0], Z), Math.max(report.zoom[1], Z)];
    }
    while (navs.length && navs[0].t <= t + 1e-6) {
      const n = navs.shift();
      const shot = await page.screenshot({ type: 'jpeg', quality: 88, clip: { x: 0, y: TOP, width: W, height: FH } });
      if (n.hold_back) {        // the tracker opens as it was before this mark; `reveal` gives the saved mark back below
        held = await page.evaluate(id => { const all = localStorage.getItem('vr-map-found'), f = JSON.parse(all); delete f[id];
          localStorage.setItem('vr-map-found', JSON.stringify(f)); return all; }, n.hold_back);
      }
      const loaded = page.waitForEvent('framenavigated', { predicate: f => f === site, timeout: 20000 });
      { const b = await box(n.sel); await page.mouse.click(px(b.x + b.w / 2), py(b.y + b.h / 2)); }
      await loaded;
      await settle(n.wait);
      await site.addStyleTag({ content: NO_MOTION });
      ghost = { img: 'data:image/jpeg;base64,' + shot.toString('base64'), t };
      report.pages.push(site.url());
      if (beat && beat.zoom) { zNav = t; await setZ(1.03); }
      curY = -1; camT = -9;
      const next = cams.findIndex((c, k) => k > camI && c.after_nav);
      if (next >= 0) { camI = next; fromY = toY = await yFor(cams[next]); }
    }
    while (camI + 1 < cams.length && cams[camI + 1].t <= t + 1e-6 && !cams[camI + 1].after_nav) {
      camI++; fromY = curY < 0 ? await yFor(cams[camI]) : curY; toY = await yFor(cams[camI]); camT = t; move = cams[camI].move || 0.45;
    }
    const y = Math.round((fromY + (toY - fromY) * ease((t - camT) / move)) * plan.dpr) / plan.dpr;
    if (y !== curY) { await setY(y); curY = y; }

    while (pending.length && pending[0].t <= t + 1e-6) {
      const a = pending.shift(), b = await box(a.selector);
      if (!b) throw new Error('action target not found: ' + a.selector + ' on ' + site.url());
      const x = px(b.x + b.w / 2), yy = py(b.y + b.h / 2), hid = [], R = [px(b.x), py(b.y), px(b.x + b.w), py(b.y + b.h)];
      if (!b.hit) hid.push('covered');
      if (R[0] < -1 || R[2] > W + 1 || R[1] < TOP - 1 || R[3] > H + 1) hid.push('off screen');
      report.controls.push({ t: +t.toFixed(2), selector: a.selector, rect: R.map(v => Math.round(v * plan.dpr)), hidden_by: hid });
      report.min_site_px = Math.min(report.min_site_px, b.fs * Z * plan.dpr);
      taps.push({ x, y: yy, t });
      if (a.type === 'nav') navs.push({ t: t + 0.24, sel: a.selector, wait: a.wait, hold_back: a.hold_back });
      else if (a.type === 'select') { if (await verify(a.expect)) throw new Error('already so before the tap: ' + a.selector);
        await site.locator(a.selector).first().selectOption(a.value); checks.push({ t: t + 0.1, a }); }
      else if (a.type === 'type') { await page.mouse.click(x, yy); typing.push({ text: a.text, t0: t + 0.1, n: 0, cps: a.cps || 9 }); }
      else clicks.push({ t: t + 0.2, a });             // the finger is seen on the button before the page answers
      report.actions.push({ t: +t.toFixed(2), type: a.type || 'tap', selector: a.selector, value: a.value || a.text || null, reads: null });
    }
    while (clicks.length && clicks[0].t <= t + 1e-6) {
      const { a } = clicks.shift(), b = await box(a.selector);
      if (!b) throw new Error('tapped element went away: ' + a.selector);
      if (!a.expect || await verify(a.expect)) throw new Error('already so before the tap: ' + a.selector);   // it must be the tap that does it
      await page.mouse.click(px(b.x + b.w / 2), py(b.y + b.h / 2)); checks.push({ t: t + 0.07, a });
    }
    while (checks.length && checks[0].t <= t + 1e-6) {
      const { a } = checks.shift();
      if (!a.expect || !(await verify(a.expect))) throw new Error('the page did not answer the tap: ' + a.selector);
      if (a.stamp) stamps.push({ text: a.stamp, t });
    }
    while (reveals.length && reveals[0].t <= t + 1e-6) {
      // the mark made on the map comes back into the saved progress; the site hears it exactly as it hears a map open in
      // another tab (its "storage" listener) and lights the window itself
      const r = reveals.shift(), was = await lit(r.group);
      if (!held) throw new Error('nothing was held back to reveal');
      await page.evaluate(v => localStorage.setItem('vr-map-found', v), held); held = null;
      let now = was, changed = [];
      for (let k = 0; k < 40 && !changed.length; k++) { await new Promise(q => setTimeout(q, 25)); now = await lit(r.group); changed = now.map((v, n) => (v && !was[n] ? n : -1)).filter(n => n >= 0); }
      if (changed.length !== 1) throw new Error('expected one window to light up, got ' + changed.length);
      windowSel = `.city .bg[data-c="${r.group}"] .wn rect:nth-of-type(${changed[0] + 1})`;
      report.window = { t: +t.toFixed(2), group: r.group, index: changed[0], before: was.filter(Boolean).length, after: now.filter(Boolean).length };
    }
    for (const ty of typing) {
      const due = Math.min(ty.text.length, Math.floor((t - ty.t0) * ty.cps) + 1);
      while (t >= ty.t0 && ty.n < due) { await page.keyboard.type(ty.text[ty.n]); ty.n++; }
    }
    await page.clock.runFor(DT);
    for (let k = 0; k < 8; k++) {
      if (await site.evaluate(() => [...document.querySelectorAll('img.leaflet-tile')].every(im => im.complete))) break;
      await new Promise(r => setTimeout(r, 50));
    }

    const html = [];
    if (ghost && t - ghost.t < 0.22) html.push(`<img class="ghost" src="${ghost.img}" style="opacity:${(1 - ease((t - ghost.t) / 0.22)).toFixed(3)}">`);
    let hl = null;
    if (beat && !ending) {
      const into = bi === 0 ? 1 : ease((t - beat.start) / 0.2), local = t - beat.start;
      if (beat.highlight && local >= beat.highlight.at) {
        hl = await box(beat.highlight.target === 'window' ? windowSel : beat.highlight.target);
        if (hl) { const p = beat.highlight.pad || 5, k = ease((local - beat.highlight.at) / 0.25);
          html.push(`<div class="ring" style="opacity:${k};left:${px(hl.x) - p}px;top:${py(hl.y) - p}px;width:${hl.w * Z + 2 * p - 6}px;height:${hl.h * Z + 2 * p - 6}px"></div>`); }
      }
      for (const tp of taps) {
        const a = t - tp.t; if (a < 0 || a > 0.6) continue;
        const r = 14 + 40 * ease(a / 0.5);
        html.push(`<div class="tap" style="left:${tp.x - r}px;top:${tp.y - r}px;width:${2 * r - 6}px;height:${2 * r - 6}px;opacity:${1 - ease(a / 0.6)}"></div>`);
        if (a < 0.3) html.push(`<div class="dot" style="left:${tp.x}px;top:${tp.y}px;opacity:${1 - a / 0.3}"></div>`);
      }
      for (const s of stamps) {
        const a = t - s.t; if (a < 0 || a > 1.0) continue;
        html.push(`<div class="chk" data-box="stamp" style="top:${plan.stamp_y}px;opacity:${1 - ease((a - 0.75) / 0.25)};transform:translateX(-50%) scale(${a < 0.15 ? 0.6 + 3 * a : 1.05 - 0.05 * ease((a - 0.15) / 0.1)})"><span>${esc(s.text)}</span></div>`);
      }
      const line = plan.lines.find(l => t >= l.start - 0.15 && t < l.end + 0.25);
      html.push(`<div class="band"></div><div class="head" data-box="head" style="opacity:${into};transform:translateY(${(1 - into) * 10}px)"><span>` +
        `${beat.step ? `<b>${beat.step}</b>` : ''}${esc(beat.caption)}</span></div>` + (line && line.text ? `<div class="sub" data-box="sub"><span>${esc(line.text)}</span></div>` : ''));
      if (plan.steps) html.push(`<div class="steps">${Array.from({ length: plan.steps }, (_, k) => `<i class="${beat.step > k ? 'on' : ''}"></i>`).join('')}</div>`);
    }
    if (ending) {
      const a = t - plan.end.start, e = plan.end, k = ease(a / 0.3), pulse = 1 + 0.025 * Math.sin(Math.max(0, a - 0.5) * 5.5);
      html.push(`<div class="end" style="opacity:${k}"><div class="wm" data-box="end-wm" style="top:${e.y.wm}px"><span>VICE <em>REPLAY</em></span></div>` +
        `<div class="tg" data-box="end-tag" style="top:${e.y.tag}px"><span>${esc(e.tagline)}</span></div>` +
        `<div class="url" data-box="end-url" style="top:${e.y.url}px;transform:scale(${(0.85 + 0.15 * ease((a - 0.1) / 0.3)) * pulse})"><span>${esc(e.url_text)}</span></div>` +
        (e.bio ? `<div class="bio" data-box="end-bio" style="top:${e.y.bio}px;opacity:${ease((a - 0.3) / 0.25)}"><span>${esc(e.bio)}</span></div>` : '') +
        `<div class="fr" data-box="end-free" style="top:${e.y.free}px;opacity:${ease((a - 0.4) / 0.3)}"><span>${esc(e.free_text)}</span></div>` +
        `<div class="lg" data-box="end-legal" style="top:${e.y.legal}px;opacity:${ease((a - 0.4) / 0.3)}"><span>${esc(e.legal)}</span></div></div>`);
    }
    html.push(`<div class="wmk" data-box="wm"><span>${esc(plan.watermark)}</span></div>`);
    const boxes = await page.evaluate(h => {
      const ov = document.getElementById('pv'); ov.innerHTML = h;
      return Promise.all([...ov.querySelectorAll('img')].map(i => i.decode().catch(() => {}))).then(() => [...ov.querySelectorAll('[data-box]')].map(e => {
        const s = e.querySelector('span') || e, r = s.getBoundingClientRect(), c = getComputedStyle(e);
        return { k: e.dataset.box, x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, fs: parseFloat(c.fontSize), op: +c.opacity };
      }));
    }, html.join(''));
    for (const b of boxes) {
      if (b.op < 0.95) continue;
      const c = report.boxes[b.k] || { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
      report.boxes[b.k] = { x0: Math.min(c.x0, b.x0), y0: Math.min(c.y0, b.y0), x1: Math.max(c.x1, b.x1), y1: Math.max(c.y1, b.y1) };
      report.min_overlay_px = Math.min(report.min_overlay_px, b.fs * plan.dpr);
      if (b.y0 < SAFE.top - 0.5 || b.y1 > SAFE.bottom + 0.5 || b.x0 < SAFE.left - 0.5 || b.x1 > SAFE.right + 0.5 || (b.y1 > SAFE.rail_y && b.x1 > SAFE.rail_x) ||
          (!ending && ['head', 'sub'].includes(b.k) && b.y1 > TOP))
        if (report.safe_violations.length < 20) report.safe_violations.push({ t: +t.toFixed(2), box: b.k, rect: [b.x0, b.y0, b.x1, b.y1].map(v => Math.round(v * plan.dpr)) });
    }
    if (beat && beat.highlight && Math.abs(t - (beat.end - 0.3)) < 0.5 / FPS) {
      const seen = hl && py(hl.y) >= TOP - 1 && py(hl.y + hl.h) <= H + 1;
      report.highlights.push({ t: +t.toFixed(2), selector: beat.highlight.target, hidden_by: seen ? [] : [hl ? 'off screen' : 'missing'] });
    }
    if (beat && beat.read && Math.abs(t - (beat.end - 0.2)) < 0.5 / FPS) {      // what the page itself says at the end of the beat
      const txt = await site.evaluate(s => (document.querySelector(s) || {}).textContent || '', beat.read), m = txt.match(/(\d+)\s*\/\s*(\d+)/);
      report.actions.push({ t: +t.toFixed(2), type: 'read', selector: beat.read, value: txt.trim().slice(0, 80), reads: m ? [+m[1], +m[2]] : null });
    }
    const jpg = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await browser.close();
  if (code !== 0) throw new Error('ffmpeg failed: ' + ffErr.slice(-400));
  fs.writeFileSync(plan.report, JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ frames: N, actions: report.actions.length, pages: report.pages.length, safe_violations: report.safe_violations.length }));
})().catch(e => { console.error(e.stack || String(e)); process.exit(1); });
