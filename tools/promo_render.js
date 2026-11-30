/* Vice Replay promo renderer (Nov 29, owner: "Tracker promotion and website growth upgrade").
 *
 * Films the REAL website page in Chromium and writes native 1080x1920 frames straight into ffmpeg. Deterministic:
 *  - time is the frame number (t = i / fps), never the wall clock; the page clock is frozen (Today's spot is stable)
 *  - the site's own CSS transitions/animations are switched off; every motion here is computed from t
 *  - the "camera" is a CSS transform on <body> (zoom + pan), recomputed every frame from the live element positions
 *  - taps are real clicks on the real buttons (the site's own code changes the counts); the overlay only animates
 *    numbers the page itself reports
 * Input: one JSON plan (written by studio/promo.py). Output: <out>.mp4 (video only) + <report>.json (QA data).
 *
 *     node tools/promo_render.js plan.json
 */
const fs = require('fs');
const { spawn } = require('child_process');
const { chromium } = require(process.env.PW_PATH || '/opt/node-tools/node_modules/playwright');

const plan = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const [W, H] = plan.viewport;               // CSS px (360 x 640 at DPR 3 = 1080 x 1920 native)
const FPS = plan.fps, N = Math.round(plan.duration * FPS);
const SAFE = plan.safe;                     // {top, bottom, left, right, rail_x, rail_y} in CSS px

const ease = x => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: plan.dpr, isMobile: false,
    hasTouch: true, locale: plan.lang === 'es' ? 'es-419' : 'en-US', reducedMotion: 'reduce' });
  await ctx.route(/cloudflareinsights|\/e\/[a-z-]+\//, r => r.abort());   // never count our own renders (Nov 30 privacy rule)
  const page = await ctx.newPage();
  await page.clock.setFixedTime(new Date(plan.clock));   // Today's spot depends on the date: freeze it
  await page.goto(plan.url, { waitUntil: 'load' });
  await page.evaluate(s => {                               // a player mid-game, from the END of the lists
    const D = JSON.parse(document.getElementById('vr-me-data').textContent), no = {};
    (D.notrack || []).forEach(c => { no[c] = 1; });
    const ids = D.pins.filter(x => !no[x.cat] && !(x.ch && x.ch > s.max_ch)).map(x => x.id), f = {}, v = {};
    ids.slice(-s.found).forEach(i => { f[i] = 1; });
    D.vehicles.slice(-s.vehicles).forEach(x => { v[x.id] = 1; });
    localStorage.clear();
    localStorage.setItem('vr-map-found', JSON.stringify(f));
    localStorage.setItem('vr-track-vehicles', JSON.stringify(v));
  }, plan.seed);
  await page.reload({ waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.addStyleTag({ content: `
    *,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important;caret-color:transparent!important}
    html{overflow:hidden!important;background:#0d0717}
    body{transform-origin:0 0;will-change:auto}
    #pv{position:fixed;inset:0;pointer-events:none;z-index:2147483647;font-family:var(--body)}
    #pv .cap{position:absolute;left:18px;right:18px;text-align:center}
    #pv .capbox{position:absolute;left:0;right:0;top:0;padding:${SAFE.top + 26}px 30px 22px;display:flex;flex-direction:column;align-items:center;gap:9px;
      background:linear-gradient(rgba(13,7,23,.97) 0,rgba(13,7,23,.95) calc(100% - 22px),rgba(13,7,23,0) 100%)}
    #pv .wmk{position:absolute;left:20px;top:${SAFE.top + 3}px;font-weight:800;font-size:13px;letter-spacing:.02em;color:#00e5d2;opacity:.92}
    #pv .end .bio{position:absolute;left:0;right:0;text-align:center;font-family:var(--display);font-size:21px;color:#0d0717;text-transform:uppercase}
    #pv .end .bio span{background:#00e5d2;padding:5px 14px;border-radius:10px}
    #pv .capbox .cap{position:static;left:auto;right:auto}
    #pv .head{font-family:var(--display);font-size:25px;line-height:1.2;color:#fff;text-transform:uppercase}
    #pv .head span{background:#d6006f;padding:4px 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
    #pv .sub{font-weight:700;font-size:14px;line-height:1.3;color:#fff}
    #pv .sub span{background:rgba(13,7,23,.9);padding:3px 8px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
    #pv .ctr{position:absolute;left:50%;width:230px;margin-left:-115px;background:#00e5d2;color:#0d0717;border-radius:14px;
      padding:5px 12px 6px;text-align:center;font-family:var(--display);box-shadow:0 6px 22px rgba(0,0,0,.45);transform-origin:50% 100%}
    #pv .ctr b{display:block;font-size:12px;letter-spacing:.06em;font-weight:400}
    #pv .ctr i{display:block;font-style:normal;font-size:24px;line-height:1}
    #pv .ctr u{display:block;height:6px;border-radius:4px;background:rgba(13,7,23,.25);margin-top:5px;text-decoration:none;overflow:hidden}
    #pv .ctr u s{display:block;height:100%;background:#d6006f;text-decoration:none}
    #pv .ring{position:absolute;border:3px solid #00e5d2;border-radius:12px;box-shadow:0 0 0 4px rgba(0,229,210,.25),0 0 24px rgba(0,229,210,.6)}
    #pv .tap{position:absolute;border-radius:50%;border:3px solid #fff;background:rgba(255,255,255,.25)}
    #pv .dot{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px rgba(214,0,111,.9)}
    #pv .chk{position:absolute;font-family:var(--display);font-size:20px;color:#fff;background:#0a7a45;border-radius:10px;padding:3px 9px;white-space:nowrap}
    #pv .end{position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 40%,#3a0d4f 0%,#0d0717 70%);text-align:center}
    #pv .end .wm{position:absolute;left:0;right:0;font-family:var(--display);font-size:46px;color:#fff;letter-spacing:.02em}
    #pv .end .wm em{font-style:normal;color:#00e5d2}
    #pv .end .tg{position:absolute;left:0;right:0;font-family:var(--display);font-size:20px;color:#00e5d2;text-transform:uppercase}
    #pv .end .url{position:absolute;left:50%;transform-origin:50% 50%;font-family:var(--display);font-size:30px;color:#fff;background:#d6006f;
      padding:8px 16px;border-radius:12px;white-space:nowrap}
    #pv .end .fr{position:absolute;left:54px;right:54px;font-weight:700;font-size:15px;line-height:1.3;color:#f4eefc}
    #pv .end .lg{position:absolute;left:54px;right:54px;font-size:12px;line-height:1.3;color:#b9a9d6}
  ` });
  await page.evaluate(() => { const d = document.createElement('div'); d.id = 'pv'; document.documentElement.appendChild(d); });

  // ---------- page helpers (run in the page) ----------
  const measure = sel => page.evaluate(([sel]) => {
    let el;
    if (sel.startsWith('text:')) {                       // smallest element whose text contains the phrase
      const want = sel.slice(5), all = [...document.body.querySelectorAll('p,li,small,span,td,div,label,h2')];
      el = all.filter(e => e.textContent.includes(want)).sort((a, b) => a.textContent.length - b.textContent.length)[0];
    } else {
      const m = sel.match(/^(.*)>>\s*nth=(\d+)$/);
      el = m ? document.querySelectorAll(m[1].trim())[+m[2]] : document.querySelector(sel);
    }
    if (!el) return null;
    const r = el.getBoundingClientRect(), bs = getComputedStyle(document.body).transform;
    const mtx = bs && bs !== 'none' ? new DOMMatrix(bs) : new DOMMatrix();
    const z = mtx.a || 1, tx = mtx.e, ty = mtx.f;       // screen = t + z * doc  ->  doc = (screen - t) / z
    const fs = parseFloat(getComputedStyle(el).fontSize) || 16;
    return { x: (r.left - tx) / z, y: (r.top - ty) / z, w: r.width / z, h: r.height / z, fs };
  }, [sel]);
  const readText = sel => page.evaluate(s => { const e = document.querySelector(s); return e ? e.textContent.trim() : ''; }, sel);
  const docH = await page.evaluate(() => document.body.scrollHeight);

  function camFor(r, zoom, anchorY, align) {            // place the target's centre (or top) at (W/2, anchorY), clamped
    const cx = r.x + r.w / 2, cy = align === 'top' ? r.y : r.y + r.h / 2;
    let tx = W / 2 - zoom * cx, ty = anchorY - zoom * cy;
    tx = clamp(tx, W - zoom * W, 0);
    ty = clamp(ty, H - zoom * docH, 160);              // may drop the page below the caption band (dark there)
    return { tx, ty, z: zoom };
  }

  // ---------- state across frames ----------
  const report = { frames: N, actions: [], boxes: {}, safe_violations: [], min_site_px: 1e9, min_overlay_px: 1e9,
                   zoom: [1e9, 0], counters: [] };
  const done = new Set();
  let cam = { tx: 0, ty: 0, z: 1 }, prevCam = null, beatIdx = -1, beatStartCam = null, keyIdx = 0, keyStartCam = null;
  const startCount = (((await readText(plan.counter.start_selector)) || '').match(/(\d+)\s*\/\s*(\d+)/) || [0, 0, 0]).slice(1).map(Number);
  let counter = { kind: plan.counter.start_kind, from: startCount[0], to: startCount[0], total: startCount[1], t0: -9 };
  const taps = [];                                       // {x, y, t, label}

  function parseCount(s) { const m = (s || '').match(/(\d+)\s*\/\s*(\d+)/); return m ? [+m[1], +m[2]] : null; }

  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(FPS), plan.out]);
  let ffErr = ''; ff.stderr.on('data', d => { ffErr += d; });

  const capBottom = [];                                   // where each beat's caption band ends (CSS px)
  for (const [n, b] of plan.beats.entries()) {
    const ln = (plan.lines || [])[n];
    capBottom.push(await page.evaluate(h => {
      const ov = document.getElementById('pv'); ov.innerHTML = h;
      const r = ov.querySelector('.capbox').getBoundingClientRect(); ov.innerHTML = ''; return r.bottom - 8;
    }, `<div class="capbox"><div class="cap head"><span>${b.caption}</span></div>` +
       (ln && ln.text ? `<div class="cap sub"><span>${ln.text}</span></div>` : '') + `</div>`));
  }
  report.caption_bottom = capBottom.map(v => Math.round(v * plan.dpr));
  report.controls = []; report.highlights = [];

  for (let i = 0; i < N; i++) {
    const t = i / FPS;
    const bi = plan.beats.findIndex(b => t >= b.start && t < b.end);
    const beat = bi >= 0 ? plan.beats[bi] : null;
    const ending = t >= plan.end.start;

    // actions due at or before this frame (real clicks; the site re-renders synchronously)
    for (const [k, b] of plan.beats.entries()) for (const [j, a] of (b.actions || []).entries()) {
      const key = k + ':' + j;
      if (done.has(key) || t < a.t) continue;
      done.add(key);
      const r = await measure(a.selector);
      if (!r) throw new Error('action target not found: ' + a.selector);
      if (a.type === 'select') {
        await page.evaluate(([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }, [a.selector, a.value]);
      } else {
        await page.evaluate(([sel]) => {
          const m = sel.match(/^(.*)>>\s*nth=(\d+)$/);
          const e = m ? document.querySelectorAll(m[1].trim())[+m[2]] : document.querySelector(sel);
          e.click();
        }, [a.selector]);
      }
      taps.push({ dx: r.x + r.w / 2, dy: r.y + r.h / 2, bx: r.x, br: r.x + r.w, bt: r.y, bh: r.h, t: a.t, sel: a.selector, label: a.stamp || '' });
      let val = null;
      if (a.counter) {
        val = parseCount(await readText(a.counter.selector));
        if (val) {
          const shown = counter.kind === a.counter.kind ? counter.to : val[0] - 1;
          counter = { kind: a.counter.kind, from: counter.kind === a.counter.kind ? shown : Math.max(0, val[0] - 1),
                      to: val[0], total: val[1], t0: a.t };
          report.counters.push({ t: a.t, kind: a.counter.kind, value: val[0], total: val[1] });
        }
      }
      report.actions.push({ t: a.t, type: a.type || 'tap', selector: a.selector, value: a.value || null, reads: val });
    }

    // camera: ease from the previous beat's framing into this beat's target, then a slow push-in (never frozen)
    if (beat) {
      // camera keys inside a beat (e.g. move to the next vehicle before tapping it); each move eases over `move` s
      const keys = beat.camera.keys || [{ at: 0, target: beat.camera.target }];
      const local = t - beat.start, span = Math.max(0.5, beat.end - beat.start);
      let ki = 0; keys.forEach((q, n) => { if (local >= q.at) ki = n; });
      const K = keys[ki], tgtSel = K.target || beat.camera.target;
      const r = await measure(tgtSel);
      if (!r) throw new Error('camera target not found: ' + tgtSel);
      const z = (K.zoom || beat.camera.zoom) * (1 + (beat.camera.push || 0.05) * (local / span));
      const al = K.align || beat.camera.align;
      const need = capBottom[bi] + 8 + (al === 'top' ? 0 : z * r.h / 2);           // just below the caption band
      const target = camFor(r, z, Math.max(K.anchor_y ?? beat.camera.anchor_y, need), al);
      if (bi !== beatIdx) { beatIdx = bi; beatStartCam = prevCam || target; keyIdx = 0; keyStartCam = beatStartCam; }
      if (ki !== keyIdx) { keyIdx = ki; keyStartCam = prevCam || target; }
      const k = ease((local - K.at) / (beat.camera.move || 0.45));
      cam = { tx: lerp(keyStartCam.tx, target.tx, k), ty: lerp(keyStartCam.ty, target.ty, k), z: lerp(keyStartCam.z, target.z, k) };
      prevCam = cam;
      report.zoom = [Math.min(report.zoom[0], cam.z), Math.max(report.zoom[1], cam.z)];
      report.min_site_px = Math.min(report.min_site_px, r.fs * cam.z * plan.dpr);
    }
    await page.evaluate(c => { document.body.style.transform = `translate(${c.tx}px,${c.ty}px) scale(${c.z})`; }, cam);

    // overlay for this frame
    const hl = beat && beat.highlight && !ending ? await measure(beat.highlight) : null;
    const html = [];
    if (!ending && beat) {
      const into = bi === 0 ? 1 : ease((t - beat.start) / 0.25);  // frame 0 already carries the hook words
      const line = (plan.lines || []).find(l => t >= l.start && t < l.end + 0.15);
      html.push(`<div class="capbox"><div class="cap head" data-box="head" style="opacity:${into};transform:translateY(${(1 - into) * 10}px)">` +
        `<span>${beat.caption}</span></div>` + (line && line.text ? `<div class="cap sub" data-box="sub"><span>${line.text}</span></div>` : '') + `</div>`);
      if (hl && hl.h >= 4) {
        const k = ease((t - beat.start - 0.2) / 0.3), p = 6;
        html.push(`<div class="ring" style="opacity:${k};left:${cam.tx + cam.z * hl.x - p}px;top:${cam.ty + cam.z * hl.y - p}px;` +
          `width:${cam.z * hl.w + 2 * p}px;height:${cam.z * hl.h + 2 * p}px"></div>`);
      }
      const ctrOn = beat.counter === false ? 1 - ease((t - beat.start) / 0.25) : 1;
      if (counter.kind && ctrOn > 0.01) {
        const k = ease((t - counter.t0) / 0.45), v = Math.round(lerp(counter.from, counter.to, k));
        const pct = counter.total ? (lerp(counter.from, counter.to, k) / counter.total) * 100 : 0;
        const label = plan.counter.labels[counter.kind];
        const pop = t - counter.t0 < 0.25 ? 1 + 0.06 * Math.sin(Math.PI * (t - counter.t0) / 0.25) : 1;
        html.push(`<div class="ctr" data-box="counter" style="top:${plan.counter.y}px;opacity:${ctrOn};transform:scale(${pop})"><b>${label}</b>` +
          `<i>${v} / ${counter.total}</i><u><s style="width:${pct.toFixed(1)}%"></s></u></div>`);
      }
      for (const tp0 of taps) {
        const a = t - tp0.t;
        if (a < 0 || a > 0.7) continue;
        const tp = { x: cam.tx + cam.z * tp0.dx, y: cam.ty + cam.z * tp0.dy, bl: cam.tx + cam.z * tp0.bx,
                     br: cam.tx + cam.z * tp0.br, bt: cam.ty + cam.z * tp0.bt, label: tp0.label };
        const r = 14 + 46 * ease(a / 0.5), o = 1 - ease(a / 0.7);
        html.push(`<div class="tap" style="left:${tp.x - r}px;top:${tp.y - r}px;width:${2 * r}px;height:${2 * r}px;opacity:${o}"></div>`);
        if (a < 0.35) html.push(`<div class="dot" style="left:${tp.x}px;top:${tp.y}px;opacity:${1 - a / 0.35}"></div>`);
        if (tp.label && a > 0.08) {
          // beside the tap, on the side away from the screen edge: never over the button, never under the right-hand rail
          // beside the button when there's room (~140 px), else just above it, right-aligned to the button
          const room = tp.bl - 8 - SAFE.left >= 140, s = a < 0.2 ? 0.6 + 2 * a : 1;
          const y = clamp(room ? tp.y - 16 - 10 * ease(a / 0.7) : tp.bt - 36 - 8 * ease(a / 0.7), SAFE.top + 4, SAFE.bottom - 40);
          const side = tp.x <= W * 0.5 ? `left:${clamp(tp.x + 30, SAFE.left, W - 150)}px` :
            room ? `right:${W - Math.min(tp.bl - 8, SAFE.rail_x - 6)}px` : `right:${W - Math.min(tp.br, SAFE.rail_x - 6)}px`;
          html.push(`<div class="chk" data-box="stamp" style="${side};top:${y}px;` +
            `opacity:${1 - ease((a - 0.45) / 0.25)};transform:scale(${s});transform-origin:100% 50%">${tp.label}</div>`);
        }
      }
    }
    if (ending) {
      const a = t - plan.end.start, k = ease(a / 0.3), e = plan.end;
      const pulse = 1 + 0.025 * Math.sin(Math.max(0, a - 0.5) * 5.5);
      html.push(`<div class="end" style="opacity:${k}">` +
        `<div class="wm" data-box="end-wm" style="top:${e.y.wm}px;transform:translateY(${(1 - k) * 14}px)"><span>VICE <em>REPLAY</em></span></div>` +
        `<div class="tg" data-box="end-tag" style="top:${e.y.tag}px"><span>${e.tagline}</span></div>` +
        `<div class="url" data-box="end-url" style="top:${e.y.url}px;font-size:${Math.min(30, 262 / (e.url_text.length * 0.47)).toFixed(1)}px;transform:translateX(-50%) scale(${(0.85 + 0.15 * ease((a - 0.15) / 0.3)) * pulse})"><span>${e.url_text}</span></div>` +
        (e.bio ? `<div class="bio" data-box="end-bio" style="top:${e.y.bio}px;opacity:${ease((a - 0.3) / 0.25)}"><span>${e.bio}</span></div>` : '') +
        `<div class="fr" data-box="end-free" style="top:${e.y.free}px;opacity:${ease((a - 0.4) / 0.3)}"><span>${e.free_text}</span></div>` +
        `<div class="lg" data-box="end-legal" style="top:${e.y.legal}px;opacity:${ease((a - 0.4) / 0.3)}"><span>${e.legal}</span></div></div>`);
    }
    html.push(`<div class="wmk" data-box="wm">${plan.watermark}</div>`);   // small brand mark, every frame
    const boxes = await page.evaluate(h => {
      const ov = document.getElementById('pv'); ov.innerHTML = h;
      return [...ov.querySelectorAll('[data-box]')].map(e => {
        const span = e.querySelector('span') || e, r = span.getBoundingClientRect();
        return { k: e.getAttribute('data-box'), x0: r.left, y0: r.top, x1: r.right, y1: r.bottom,
                 fs: parseFloat(getComputedStyle(e).fontSize), op: +getComputedStyle(e).opacity };
      });
    }, html.join(''));
    for (const b of boxes) {
      if (b.op < 0.5) continue;
      const cur = report.boxes[b.k] || { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
      report.boxes[b.k] = { x0: Math.min(cur.x0, b.x0), y0: Math.min(cur.y0, b.y0), x1: Math.max(cur.x1, b.x1), y1: Math.max(cur.y1, b.y1) };
      report.min_overlay_px = Math.min(report.min_overlay_px, b.fs * plan.dpr);
      const inRail = b.y1 > SAFE.rail_y && b.x1 > SAFE.rail_x;
      if (b.y0 < SAFE.top - 0.5 || b.y1 > SAFE.bottom + 0.5 || b.x0 < SAFE.left - 0.5 || b.x1 > SAFE.right + 0.5 || inRail)
        if (report.safe_violations.length < 20) report.safe_violations.push({ t: +t.toFixed(2), box: b.k,
          rect: [b.x0, b.y0, b.x1, b.y1].map(v => Math.round(v * plan.dpr)) });
    }
    // the tapped control must be fully on screen and not under the caption band, counter, subtitle or watermark
    const covers = (rc, list) => list.filter(b => b.op >= 0.3 && ['head', 'sub', 'counter', 'wm'].includes(b.k) &&
      rc.x0 < b.x1 && rc.x1 > b.x0 && rc.y0 < b.y1 && rc.y1 > b.y0).map(b => b.k);
    for (const tp0 of taps) {
      if (!(t >= tp0.t - 1e-6 && t - tp0.t < 1 / FPS - 1e-6) || !beat) continue;
      const rc = { x0: cam.tx + cam.z * tp0.bx, x1: cam.tx + cam.z * tp0.br, y0: cam.ty + cam.z * tp0.bt, y1: cam.ty + cam.z * (tp0.bt + tp0.bh) };
      const hid = covers(rc, boxes);
      if (rc.y0 < capBottom[bi] - 2) hid.push('caption band');
      if (rc.x0 < -1 || rc.x1 > W + 1 || rc.y0 < -1 || rc.y1 > H + 1) hid.push('off screen');
      report.controls.push({ t: +t.toFixed(2), selector: tp0.sel, rect: [rc.x0, rc.y0, rc.x1, rc.y1].map(v => Math.round(v * plan.dpr)), hidden_by: hid });
    }
    if (beat && hl && hl.h >= 4 && Math.abs(t - (beat.start + 0.6 * (beat.end - beat.start))) < 0.5 / FPS) {
      const rc = { x0: cam.tx + cam.z * hl.x, x1: cam.tx + cam.z * (hl.x + hl.w), y0: cam.ty + cam.z * hl.y, y1: cam.ty + cam.z * (hl.y + hl.h) };
      const hid = covers(rc, boxes);
      if (rc.y0 < capBottom[bi] - 2) hid.push('caption band');
      report.highlights.push({ t: +t.toFixed(2), selector: beat.highlight, hidden_by: hid });
    }
    const jpg = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  await browser.close();
  if (code !== 0) throw new Error('ffmpeg failed: ' + ffErr.slice(-400));
  fs.writeFileSync(plan.report, JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ frames: N, actions: report.actions.length, zoom: report.zoom, safe_violations: report.safe_violations.length }));
})().catch(e => { console.error(e.stack || String(e)); process.exit(1); });
