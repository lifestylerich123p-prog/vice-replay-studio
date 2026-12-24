// Clock, step list, countdown, captions and the frame loop for studio/nightwalk.py.
'use strict';
let PLAN, IMG = {}, _prev;
async function init(plan) {
  PLAN = plan; cv = document.getElementById('c'); g = cv.getContext('2d', { alpha: false });
  await Promise.all(['40px Anton', '600 40px Mont', '700 40px Mont', '800 40px Mont'].map(f => document.fonts.load(f)));
  for (const [k, src] of Object.entries(plan.images || {})) { const im = new Image(); im.src = src; await im.decode(); IMG[k] = im; }
  _prev = document.createElement('canvas'); _prev.width = 1920; _prev.height = 1080;
}
const segAt = t => { const s = PLAN.segs; let lo = 0, hi = s.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (s[m].t0 <= t) lo = m; else hi = m - 1; } return lo; };
const fmt12 = m => { m = ((m % 1440) + 1440) % 1440; const h = Math.floor(m / 60); return [`${h % 12 || 12}`, String(m % 60).padStart(2, '0'), h < 12 ? 'AM' : 'PM']; };

function scene(i, t) {                          // one shot: its scene plus a camera that never quite stands still
  const s = PLAN.segs[i], u = t - s.run0, k = t - s.t0, cam = s.cam || [960, 540, 1], from = s.camFrom || cam, f = s.camFrom ? ease(k / 1.6) : 1, L = Math.max(4, s.run1 - s.run0);
  let z = (from[2] + (cam[2] - from[2]) * f) * (1 + (s.drift ?? .045) * cl(u / L)), cx = from[0] + (cam[0] - from[0]) * f, cy = from[1] + (cam[1] - from[1]) * f;
  z = Math.max(1, z); cx = cl(cx, 960 / z, 1920 - 960 / z); cy = cl(cy, 540 / z, 1080 - 540 / z);
  g.save(); g.setTransform(z, 0, 0, z, 960 - cx * z, 540 - cy * z); S[s.scene](t, u, s.opts || {}, t - (s.o0 ?? s.t0)); g.restore(); g.globalAlpha = 1; g.shadowBlur = 0;
}
function clock(t, s) {                           // s.clock: another label once the night says 'pause me whenever you need'
  const c = PLAN.clock, el = (t - c.t0) / c.sec, run = el >= 0, m = c.m0 + (run ? Math.floor(el) : 0), frac = run ? el - Math.floor(el) : 0, [h, mm, ap] = fmt12(m); rr(48, 40, 536, 214, 22, 'rgba(8,4,18,.80)'); T(s.clock || "YOUR GAME'S CLOCK", 78, 88, 30, CY);
  let x = 78; g.shadowColor = PINK; g.shadowBlur = 22; const put = (q, w) => { T(q, x + w / 2, 214, 126, '#fff', 'center'); x += w; }; [...h].forEach(q => put(q, 67)); g.globalAlpha = !run || frac < .5 ? 1 : .25; put(':', 35); g.globalAlpha = 1; [...mm].forEach(q => put(q, 67)); g.shadowBlur = 0; T(ap, x + 16, 214, 66, PINK);
  g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(78, 234, 476, 6); g.fillStyle = CY; g.fillRect(78, 234, 476 * frac, 6);
}
function next(t, i) {                           // what is next and how long until then: real minutes and game minutes
  const c = PLAN.clock, now = (t - c.t0) / c.sec + c.m0, st = PLAN.steps, j = st.findIndex(s => s.m != null && s.m > now + .001); if (t < c.t0 || j < 0 || t > PLAN.lastStepT) return; const left = (st[j].m - now) * c.sec, hot = left < 31;
  if (hot) rr(48, 268, 536, 92, 18, 'rgba(8,4,18,.80)');   // the pink pulse alone let a bright map show through the digits
  rr(48, 268, 536, 92, 18, hot ? `rgba(255,31,142,${.50 + .22 * Math.sin(t * 6)})` : 'rgba(8,4,18,.80)'); T('NEXT', 78, 304, 24, hot ? '#fff' : CY); const nm = `${st[j].time}  ${st[j].name}`.toUpperCase(); T(nm, 78, 344, fit(nm, 36, 330), '#fff'); T(`${Math.floor(left / 60)}:${String(Math.floor(left % 60)).padStart(2, '0')}`, 556, 340, 58, hot ? '#fff' : PINK, 'right');
}
function list(t, s, k) {
  const a = ease(k / .4) * ease(((s.list === true ? s.t1 : Math.min(s.t1, s.t0 + s.list)) - t) / .3); if (a <= 0) return; const st = PLAN.steps, w = 560, x = 1920 - 48 - w * a - (1 - a) * 20, y = 40, H = 92 + st.length * 82; g.globalAlpha = a; rr(x, y, w, H, 22, 'rgba(8,4,18,.90)'); T('TONIGHT', x + 30, y + 58, 38, PINK); T(`NIGHT ${PLAN.night}`, x + w - 30, y + 58, 38, 'rgba(255,255,255,.55)', 'right');
  st.forEach((q, i) => { const yy = y + 82 + i * 82, on = i === s.step, done = i < s.step; if (on) rr(x + 14, yy, w - 28, 74, 14, `rgba(255,31,142,${.26 + .10 * Math.sin(t * 4)})`); g.globalAlpha = a * (done ? .5 : 1); T(q.time, x + 30, yy + 51, fit(q.time, 40, 160), on ? '#fff' : CY); T(q.name, x + 206, yy + 37, fit(q.name, 34, 300), '#fff'); T(q.do, x + 206, yy + 64, fit(q.do, 23, 284, 'Mont', 600), 'rgba(255,255,255,.85)', 'left', 'Mont', 600); if (done) { g.strokeStyle = CY; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + w - 62, yy + 38); g.lineTo(x + w - 48, yy + 52); g.lineTo(x + w - 22, yy + 20); g.stroke(); } g.globalAlpha = a; }); g.globalAlpha = 1;
}
function inset(t, s, k) {                        // small official map with the pin
  const im = IMG[s.map.img || 'map'], a = ease((k - (s.map.at || 0)) / .5) * ease((s.t1 - t) / .3); if (!im || a <= 0) return; const x = 1392, y = s.list ? 40 + 92 + PLAN.steps.length * 82 + 18 : 40, w = 480, h = 330, z = s.map.z || 1.5, sw = Math.min(im.width, im.width / z), sh = sw * h / w, px = s.map.pin[0] * im.width, py = s.map.pin[1] * im.height, sx = cl(px - sw / 2, 0, im.width - sw), sy = cl(py - sh / 2, 0, im.height - sh);
  g.globalAlpha = a; g.save(); g.beginPath(); g.roundRect(x, y, w, h, 20); g.clip(); g.drawImage(im, sx, sy, sw, sh, x, y, w, h); g.fillStyle = 'rgba(26,8,58,.30)'; g.fillRect(x, y, w, h); g.restore(); g.strokeStyle = 'rgba(0,229,210,.65)'; g.lineWidth = 3; g.beginPath(); g.roundRect(x, y, w, h, 20); g.stroke(); const qx = x + (px - sx) / sw * w, qy = y + (py - sy) / sh * h;
  for (let q = 0; q < 2; q++) { const f = (t * .6 + q / 2) % 1; g.globalAlpha = a * (1 - f); g.strokeStyle = PINK; g.lineWidth = 5; g.beginPath(); g.arc(qx, qy, 14 + f * 44, 0, 7); g.stroke(); } g.globalAlpha = a; g.fillStyle = PINK; g.beginPath(); g.arc(qx, qy, 10, 0, 7); g.fill(); T("Rockstar's official map", x + w - 16, y + h - 14, 19, 'rgba(255,255,255,.85)', 'right', 'Mont', 600); g.globalAlpha = 1;
}
function band(t, s, k) {
  g.fillStyle = lin(0, 800, 0, 1080, [[0, 'rgba(4,2,12,0)'], [.42, 'rgba(4,2,12,.74)'], [1, 'rgba(4,2,12,.94)']]); g.fillRect(0, 800, 1920, 280); if (!s.band) return;
  const a = s.bandT0 < .05 ? 1 : ease((t - s.bandT0) / .35), max = s.sub ? 1240 : 1730, z = fit(s.band, 84, max); g.globalAlpha = a; T(s.band, 78, 968 + (1 - a) * 16, z, '#fff'); if (s.sub) T(s.sub, 1842, 962, fit(s.sub, 34, 520, 'Mont', 700), CY, 'right', 'Mont', 700); g.globalAlpha = 1;
}
function caps(t) {
  const c = PLAN.caps; let lo = 0, hi = c.length - 1, q = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (c[m].a <= t) { q = m; lo = m + 1; } else hi = m - 1; } if (q < 0 || t > c[q].b) return; const G0 = c[q], size = 42; g.font = `800 ${size}px Mont`; const sp = g.measureText(' ').width, ws = G0.w.map(w => g.measureText(w[0]).width); let x = 960 - (ws.reduce((p, v) => p + v, 0) + sp * (ws.length - 1)) / 2; g.textAlign = 'left'; g.lineJoin = 'round';
  G0.w.forEach((w, i) => { const on = t >= w[1] && (i === G0.w.length - 1 || t < G0.w[i + 1][1]); g.strokeStyle = 'rgba(4,2,12,.95)'; g.lineWidth = 9; g.strokeText(w[0], x, 1044); g.fillStyle = on ? CY : '#fff'; g.fillText(w[0], x, 1044); x += ws[i] + sp; });
}
function note(s, t, k) {                        // a short list of facts or a big number card over the scene
  const n = s.note, a = ease((k - (n.at || 0)) / .4) * ease((s.t1 - t) / .25); if (a <= 0) return; const L = n.lines, w = n.w || 760, x = n.x ?? 1920 - 48 - w, y = n.y ?? 420, lh = n.lh || 78, H = (n.title ? 84 : 30) + L.length * lh + 14; g.globalAlpha = a; rr(x, y, w, H, 22, 'rgba(8,4,18,.80)'); if (n.title) T(n.title, x + 32, y + 62, fit(n.title, 42, w - 64), PINK);
  L.forEach((q, i) => { const b = ease((k - (n.ats ? n.ats[i] : (n.at || 0) + .35 + i * (n.gap ?? .5))) / .35); g.globalAlpha = a * b; T(q, x + 32 + (1 - b) * 20, y + (n.title ? 84 : 30) + i * lh + lh * .68, fit(q, n.size || 44, w - 64, 'Mont', 800), '#fff', 'left', 'Mont', 800); }); g.globalAlpha = 1;
}
function big(s, t, k) { const b = s.big, a = ease((k - (b.at || 0)) / .3) * ease((s.t1 - t) / .25); if (a <= 0) return; const z = fit(b.text, b.size || 230, 1500), y = b.y || 600, p = 1 + .10 * (1 - ease((k - (b.at || 0)) / .35)); g.globalAlpha = a; g.save(); g.translate(960, y); g.scale(p, p); g.shadowColor = PINK; g.shadowBlur = 46; T(b.text, 0, 0, z, '#fff', 'center'); g.shadowBlur = 0; if (b.sub) T(b.sub, 0, 92, fit(b.sub, 56, 1400), CY, 'center'); g.restore(); g.globalAlpha = 1; }
function draw(t, o = {}) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.shadowBlur = 0; g.globalCompositeOperation = 'source-over'; const i = segAt(t), s = PLAN.segs[i], k = t - s.t0; scene(i, t);
  if (i && s.run0 === s.t0 && k < .5 && !s.cut) { const main = g, q = _prev.getContext('2d'); g = q; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; scene(i - 1, t); g = main; g.globalAlpha = 1 - ease(k / .5); g.drawImage(_prev, 0, 0); g.globalAlpha = 1; }
  if (o.hud === false) return; band(t, s, k); if (s.note) note(s, t, k); if (s.big) big(s, t, k); if (!s.noclock) { clock(t, s); next(t, i); } if (s.list) list(t, s, k); if (s.map) inset(t, s, k); caps(t);
  T(s.credit || 'Our own drawing, not game footage', 1890, 1070, 17, 'rgba(255,255,255,.55)', 'right', 'Mont', 600);
}
function thumb(o) {                             // 1280x720 thumbnail drawn from a scene, big lettering
  g.setTransform(1, 0, 0, 1, 0, 0); if (o.scene) { const [x, y, z] = o.cam || [960, 540, 1]; g.save(); g.setTransform(z, 0, 0, z, 960 - x * z, 540 - y * z); S[o.scene](o.t, o.t, o.opts || {}, o.t); g.restore(); g.globalAlpha = 1; g.shadowBlur = 0; } else scene(o.seg, o.t); g.fillStyle = lin(0, 0, 1920, 0, [[0, 'rgba(7,4,15,.80)'], [.5, 'rgba(7,4,15,.25)'], [1, 'rgba(7,4,15,0)']]); g.fillRect(0, 0, 1920, 1080); g.shadowColor = PINK; g.shadowBlur = 60; T(o.line1, 80, 470, fit(o.line1, 400, 1130), '#fff'); g.shadowBlur = 0; T(o.line2, 90, 690, fit(o.line2, 190, 1100), PINK); if (o.tag) { g.font = '400 92px Anton'; const w = g.measureText(o.tag).width + 70; rr(84, 790, w, 136, 20, CY); T(o.tag, 119, 892, 92, '#0b0618'); }
}
