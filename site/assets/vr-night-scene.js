/* Vice Replay (Dec 27, 2026): the drawn coast of /night/ and /es/noche/. Our own drawing on one 2D canvas: every
   picture is a function of the game minute, the camera and the animation seconds. vr-night.js loads this file after the
   page is ready and tells it which secrets are out; nothing here knows the hours except the order of the lighthouse
   night (the times of our ghost ship checklist). Places are not to scale or in map order. */
(function () {
"use strict";
const W = 3140, LAND = 2700, H = 620, GY = 500, TAU = Math.PI * 2, SHORE = 1990;
const RM = matchMedia("(prefers-reduced-motion: reduce)");
let cv, g, vw = 390, vh = 340, k = 1, dpr = 1, max = 1.75, cam = 0, camTo = null, min = 60, t = 0, L = null, opts = {};
let raf = 0, last = 0, seen = true, dirty = true, want = {}, now = {}, builtW = 0, builtH = 0;

/* ---- small tools ---- */
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, f) => a + (b - a) * f;
const ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const span = (m, a, b, soft) => { const w = (b - a + 1440) % 1440, p = ((m - a) % 1440 + 1440) % 1440; return p > w ? 0 : ease(Math.min(p, w - p) / soft + .02); };
const day = m => ease((m - 350) / 90) * (1 - ease((m - 1010) / 95));        // 1 = full daylight, 0 = silhouettes
const lit = m => 1 - ease((m - 370) / 50) * (1 - ease((m - 1060) / 70));     // street lamps, windows and neon

/* ---- the sky: top, middle, low, horizon by minute of the day ---- */
const SKY = [[0, "#050214", "#150936", "#3d1263", "#8f2079"], [285, "#050214", "#150936", "#3d1263", "#8f2079"], [350, "#1b1350", "#5a2a7e", "#e0627c", "#ffb07a"],
  [410, "#3a62b8", "#a58fcb", "#ffc3a0", "#ffe2b0"], [520, "#2f8fe0", "#6fbcf0", "#bfe6f4", "#e6f6f2"], [960, "#2b83d8", "#6cb6ec", "#cfe6ea", "#ffeccb"],
  [1060, "#3c3a9e", "#a04a9e", "#ff8a6a", "#ffd07a"], [1115, "#24176a", "#8a2890", "#ff4f86", "#ffb054"], [1160, "#180c4e", "#5a1c7a", "#d83a86", "#ff7a59"],
  [1215, "#0b0530", "#2c0f52", "#86207a", "#d0357a"], [1285, "#050214", "#150936", "#3d1263", "#8f2079"], [1440, "#050214", "#150936", "#3d1263", "#8f2079"]];
function sky(m) {
  let i = 0; while (i < SKY.length - 2 && SKY[i + 1][0] <= m) i++;
  const a = SKY[i], b = SKY[i + 1], f = (m - a[0]) / (b[0] - a[0]);
  return [1, 2, 3, 4].map(j => { const p = hex(a[j]), q = hex(b[j]); return p.map((v, n) => Math.round(mix(v, q[n], f))); });
}
const rgb = (c, a) => a === undefined ? `rgb(${c})` : `rgba(${c},${a})`;

/* ---- pens ---- */
const spr = {};
function glow(q, x, y, r, col, a, sy) {   // a soft round light; sy < 1 flattens it (light lying on water or road)
  if (a <= .01) return;
  let s = spr[col];
  if (!s) {
    s = spr[col] = document.createElement("canvas"); s.width = s.height = 128;
    const c = s.getContext("2d"), G = c.createRadialGradient(64, 64, 0, 64, 64, 64), R = hex(col);
    G.addColorStop(0, `rgba(${R},1)`); G.addColorStop(.25, `rgba(${R},.46)`); G.addColorStop(.6, `rgba(${R},.12)`); G.addColorStop(1, `rgba(${R},0)`);
    c.fillStyle = G; c.fillRect(0, 0, 128, 128);
  }
  const o = q.globalAlpha, h = r * (sy || 1); q.globalAlpha = o * Math.min(1, a); q.drawImage(s, x - r, y - h, 2 * r, 2 * h); q.globalAlpha = o;
}
const box = (q, x, y, w, h, c) => { q.fillStyle = c; q.fillRect(x, y, w, h); };
function path(q, p) { q.beginPath(); p.forEach((a, i) => i ? q.lineTo(a[0], a[1]) : q.moveTo(a[0], a[1])); }
function poly(q, p, c) { path(q, p); q.closePath(); q.fillStyle = c; q.fill(); }
function line(q, p, c, w) { path(q, p); q.strokeStyle = c; q.lineWidth = w; q.lineCap = q.lineJoin = "round"; q.stroke(); }
function rr(q, x, y, w, h, a, b, c) { q.beginPath(); q.moveTo(x, y + h); q.lineTo(x, y + a); q.quadraticCurveTo(x, y, x + a, y); q.lineTo(x + w - b, y); q.quadraticCurveTo(x + w, y, x + w, y + b); q.lineTo(x + w, y + h); q.closePath(); if (c) { q.fillStyle = c; q.fill(); } }
function tube(q, draw, c, w = 3) {   // a neon tube: three soft passes, the colour, then a white core
  q.lineCap = q.lineJoin = "round"; q.strokeStyle = c;
  for (const [a, m] of [[.09, 7], [.16, 4], [.34, 2.1], [1, 1]]) { q.globalAlpha = a; q.lineWidth = w * m; draw(q); q.stroke(); }
  q.strokeStyle = "#fff"; q.globalAlpha = .75; q.lineWidth = w * .34; draw(q); q.stroke(); q.globalAlpha = 1;
}
const neon = (q, p, c, w) => tube(q, z => path(z, p), c, w);
function word(q, s, x, y, size, c) {
  q.font = `400 ${size}px Anton,Impact,sans-serif`; q.textAlign = "center"; q.lineJoin = "round"; q.strokeStyle = c;
  for (const [a, w] of [[.1, .7], [.18, .36], [.4, .14]]) { q.globalAlpha = a; q.lineWidth = size * w; q.strokeText(s, x, y); }
  q.globalAlpha = 1; q.fillStyle = "#fff"; q.fillText(s, x, y); q.globalAlpha = .38; q.fillStyle = c; q.fillText(s, x, y); q.globalAlpha = 1;
}
function palm(q, x, y, h, lean, c) {
  const tx = x + lean, ty = y - h, P = f => [mix(mix(x, x + lean * .1, f), mix(x + lean * .1, tx, f), f), mix(y, ty, f)];
  for (let i = 0; i < 14; i++) line(q, [P(i / 14), P((i + 1) / 14)], c, mix(h * .05, h * .024, i / 14));
  for (let i = 0; i < 11; i++) {   // fronds: an arching rib with hanging leaflets
    const a = Math.PI * (1.02 + .96 * i / 10) + (rnd(i + x) - .5) * .2, r = h * (.36 + .1 * rnd(i + x + 3)), ex = tx + Math.cos(a) * r, ey = ty + Math.sin(a) * r * .5 + r * .34;
    const mx = tx + Math.cos(a) * r * .5, my = ty + Math.sin(a) * r * .72 - r * .1, B = f => [(1 - f) * (1 - f) * tx + 2 * f * (1 - f) * mx + f * f * ex, (1 - f) * (1 - f) * ty + 2 * f * (1 - f) * my + f * f * ey];
    q.strokeStyle = c; q.lineWidth = h * .016; q.beginPath(); q.moveTo(tx, ty); q.quadraticCurveTo(mx, my, ex, ey); q.stroke(); q.lineWidth = h * .0085;
    for (let j = 1; j < 15; j++) { const f = j / 15, b = B(f), n = r * .25 * Math.sin(Math.PI * Math.pow(f, .72)) + r * .03, d = Math.sign(ex - tx) || 1; q.beginPath(); q.moveTo(b[0], b[1]); q.quadraticCurveTo(b[0] + d * n * .3, b[1] + n * .35, b[0] + d * n * .34, b[1] + n); q.moveTo(b[0], b[1]); q.lineTo(b[0] + d * n * .55, b[1] - n * .16); q.stroke(); }
  }
  q.fillStyle = c; q.beginPath(); q.arc(tx, ty + h * .012, h * .032, 0, TAU); q.fill();
}
function pine(q, x, y, h, c) {
  box(q, x - h * .014, y - h * .3, h * .028, h * .3, c); q.fillStyle = c;
  for (let i = 0; i < 6; i++) { const w = h * (.36 - .052 * i), b = y - h * (.1 + .14 * i), s = (rnd(x + i) - .5) * h * .03; q.beginPath(); q.moveTo(x - w / 2 + s, b); q.quadraticCurveTo(x - w * .2, b - h * .02, x, b - h * .035); q.quadraticCurveTo(x + w * .2, b - h * .02, x + w / 2 + s, b); q.lineTo(x + h * .012, b - h * .21); q.lineTo(x - h * .012, b - h * .21); q.fill(); }
}
function tuft(q, x, y, w, c) { q.strokeStyle = c; q.lineCap = "round"; for (let i = 0; i < 11; i++) { const a = Math.PI * (1.12 + .76 * i / 10), r = w * (.7 + .5 * rnd(i + x)); q.lineWidth = w * .07; q.beginPath(); q.moveTo(x + (i - 5) * w * .03, y); q.quadraticCurveTo(x + Math.cos(a) * r * .35, y + Math.sin(a) * r * .7, x + Math.cos(a) * r, y + Math.sin(a) * r * .8); q.stroke(); } }

/* ---- still layers, drawn once per size: N = night colours, D = daylight colours, E = what gives light ---- */
function layer(w, h, fn) { const c = document.createElement("canvas"), s = k * dpr; c.width = Math.ceil(w * s); c.height = Math.ceil(h * s); const q = c.getContext("2d"); q.scale(s, s); fn(q); return c; }
const FAR = [];
for (let i = 0, x = -20; x < 1520; i++) { const down = Math.exp(-Math.pow((x - 1010) / 330, 2)), w = 24 + rnd(i) * 34; FAR.push([x, w, 22 + rnd(i + 9) * 40 + down * (70 + 170 * rnd(i + 5)), Math.floor(rnd(i + 31) * 4), i]); x += w * (.72 + .5 * rnd(i + 3)); }
function far(q, d) {
  for (const [x, w, h, kind, i] of FAR) {
    const c = d ? (i % 2 ? "#8b9fd0" : "#9aabd8") : (i % 2 ? "#170c3a" : "#1e1046"), y = GY - h;
    box(q, x, y, w, h + 20, c);
    if (h > 90 && kind === 1) { box(q, x + w * .18, y - 14, w * .64, 16, c); box(q, x + w * .36, y - 26, w * .28, 14, c); }
    if (h > 90 && kind === 2) poly(q, [[x, y + 1], [x + w, y - 24], [x + w, y + 1]], c);
    if (h > 110 && kind === 3) { box(q, x + w / 2 - 1, y - 40, 2, 42, c); box(q, x + w * .3, y - 8, w * .4, 10, c); }
  }
}
function farE(q) {
  for (const [x, w, h, kind, i] of FAR) {
    for (let r = 0; r < (h - 12) / 9; r++) for (let s = 0; s < (w - 8) / 6; s++) if (rnd(r * 13 + s * 7 + i * 31) > .7) { q.globalAlpha = .2 + .65 * rnd(r + s * 3 + i); box(q, x + 4 + s * 6, GY - h + 7 + r * 9, 2.6, 3.6, ["#ffc27a", "#ff7cc0", "#8feaff", "#ffe2b8"][Math.floor(rnd(r * 3 + s + i) * 4)]); }
    q.globalAlpha = .8; if (h > 130 && kind !== 3) box(q, x, GY - h, w, 1.6, i % 3 ? "#ff1f8e" : "#00e5d2");
    q.globalAlpha = 1; if (h > 110 && kind === 3) glow(q, x + w / 2, GY - h - 40, 8, "#ff3b5c", 1);
  }
}
/* Vice Beach fronts: roof shapes differ, vertical tubes always stop short of the roof line */
const DECO = [{x: 1330, w: 100, h: 262, c: "#ff1f8e", n: "#2c1546", d: "#f7b7cf", kind: "steps"}, {x: 1436, w: 90, h: 206, c: "#00e5d2", n: "#152442", d: "#a9e4dc", kind: "bands"},
  {x: 1684, w: 98, h: 246, c: "#ffb347", n: "#2f1a38", d: "#fbe0a8", kind: "blade"}, {x: 1788, w: 92, h: 212, c: "#a578ff", n: "#24184c", d: "#cdbdf2", kind: "arch"}];
function roof(q, b) {   // the roof line of a front, left to right, as a path
  const {x, w, h, kind} = b, y = GY - h; q.beginPath();
  if (kind === "steps") { q.moveTo(x, y + 34); q.lineTo(x + w * .16, y + 34); q.lineTo(x + w * .16, y + 16); q.lineTo(x + w * .31, y + 16); q.lineTo(x + w * .31, y); q.lineTo(x + w * .69, y); q.lineTo(x + w * .69, y + 16); q.lineTo(x + w * .84, y + 16); q.lineTo(x + w * .84, y + 34); q.lineTo(x + w, y + 34); }
  if (kind === "bands") { q.moveTo(x, y + 40); q.quadraticCurveTo(x, y, x + 40, y); q.lineTo(x + w, y); }
  if (kind === "blade") { q.moveTo(x + w * .3, y + 26); q.lineTo(x + w - 10, y + 26); q.quadraticCurveTo(x + w, y + 26, x + w, y + 38); }
  if (kind === "arch") { q.moveTo(x, y + 26); q.lineTo(x + w * .22, y + 26); q.quadraticCurveTo(x + w * .26, y - 14, x + w * .5, y - 14); q.quadraticCurveTo(x + w * .74, y - 14, x + w * .78, y + 26); q.lineTo(x + w, y + 26); }
}
function panes(b, fn) {   // every window: x, y, w, h, a number of its own
  const {x, w, h, kind} = b, cols = kind === "steps" ? [.07, .2, .68, .81] : kind === "bands" ? [.09, .3, .51, .72] : kind === "blade" ? [.36, .56, .76] : [.08, .3, .54, .76];
  for (let r = 0; r < Math.floor((h - 116) / 32); r++) for (let i = 0; i < cols.length; i++) fn(x + w * cols[i], GY - h + 52 + r * 32, w * (kind === "steps" ? .115 : .16), 17, r * 7 + i * 31 + b.x);
}
function front(q, b, d) {
  const {x, w, h, kind} = b, wall = d ? b.d : b.n, dark = d ? "#66739f" : "#0b0620", trim = d ? "#fff8f2" : "rgba(190,150,255,.2)";
  roof(q, b); q.lineTo(x + w, GY + 2); q.lineTo(x, GY + 2); q.closePath(); q.fillStyle = wall; q.fill();
  if (kind === "blade") { rr(q, x, GY - h - 34, w * .24, h + 36, 11, 11, d ? "#fff3dc" : "#3a2145"); }
  const G = q.createLinearGradient(x, 0, x + w, 0); G.addColorStop(0, "rgba(255,255,255,.05)"); G.addColorStop(.55, "rgba(0,0,0,0)"); G.addColorStop(1, d ? "rgba(70,40,90,.2)" : "rgba(0,0,0,.34)");
  roof(q, b); q.lineTo(x + w, GY + 2); q.lineTo(x, GY + 2); q.closePath(); q.fillStyle = G; q.fill();
  if (kind === "steps") box(q, x + w * .35, GY - h + 8, w * .3, h - 70, d ? "#ffd3e2" : "#381a56");
  panes(b, (a, y, pw, ph) => { box(q, a, y, pw, ph, dark); box(q, a - 3, y + ph + 1, pw + 6, 2.5, trim); });
  if (kind === "bands") for (let i = 0; i < 3; i++) { q.fillStyle = dark; q.beginPath(); q.arc(x + w * .3 + i * 20, GY - h + 26, 6, 0, TAU); q.fill(); }
  box(q, x - 4, GY - 48, w + 8, 6, d ? "#fff" : "#3a2560");            // canopy over the door
  for (let i = 0; i < 3; i++) box(q, x + 8 + i * (w - 12) / 3, GY - 40, (w - 30) / 3, 41, dark);
}
function frontE(q, b) {
  const {x, w, h, c, kind} = b, y = GY - h; glow(q, x + w / 2, GY - h * .45, h * .8, c, .3);
  panes(b, (a, py, pw, ph, s) => { if (rnd(s) > .4) { const col = rnd(s + 9) > .3 ? "#ffcf94" : rnd(s + 3) > .4 ? "#ff9ad0" : "#9fe9ff"; q.globalAlpha = .75 + .25 * rnd(s + 1); box(q, a, py, pw, ph, col); q.globalAlpha = .45; box(q, a + pw * .46, py, 1.4, ph, "#2a1440"); if (rnd(s + 5) > .6) box(q, a, py, pw, ph * .45, "#7a3d52"); q.globalAlpha = 1; } });
  tube(q, z => roof(z, b), c, 3);
  if (kind === "steps") for (const [i, l] of [[-1, 88], [0, 124], [1, 88]]) neon(q, [[x + w / 2 + i * 9, y + 16], [x + w / 2 + i * 9, y + 16 + l]], c, 2.4);
  if (kind === "bands") { for (let i = 0; i < 3; i++) neon(q, [[x + 4, GY - 86 + i * 7], [x + w - 2, GY - 86 + i * 7]], c, 1.7); for (let i = 0; i < 3; i++) { q.fillStyle = "#bffcf4"; q.beginPath(); q.arc(x + w * .3 + i * 20, y + 26, 5, 0, TAU); q.fill(); } }
  if (kind === "blade") tube(q, z => rr(z, x + 6, y - 27, w * .24 - 12, h - 34, 6, 6), "#ff7b54", 2.2);
  if (kind === "arch") for (const [i, l] of [[-2, 14], [-1, 25], [0, 30], [1, 25], [2, 14]]) neon(q, [[x + w / 2 + i * 9, y + 30 - l], [x + w / 2 + i * 9, y + 32]], c, 2);
  for (let i = 0; i < 3; i++) { const sx = x + 8 + i * (w - 12) / 3, sw = (w - 30) / 3; q.globalAlpha = .9; box(q, sx, GY - 40, sw, 41, ["#ffb36b", "#ff8cc4", "#ffd9a0"][(i + b.x) % 3]); q.globalAlpha = .5; box(q, sx, GY - 14, sw, 15, "#3a1838"); box(q, sx + sw * .5, GY - 40, 1.4, 41, "#3a1838"); q.globalAlpha = 1; }
  box(q, x - 4, GY - 43, w + 8, 1.8, "#fff"); glow(q, x + w / 2, GY - 24, w * .8, c, .5);
}
function near(q, d) {
  const C = d ? {far: "#6f9a86", pine: "#2f5d50", g: "#7f9a68", road: "#77738c", wall: "#d5c6d2", dark: "#5b4c6b", palm: "#2d5a44", roof: "#8f6470", sand: "#f3dcae", sand2: "#e2c48e", rock: "#6a6473", verge: "#4d6e4b", leaf: "#6b8c5c", walk: "#cbbfc9"}
    : {far: "#120a2b", pine: "#080313", g: "#0c0719", road: "#150e2a", wall: "#251742", dark: "#0a0518", palm: "#07030f", roof: "#170c2d", sand: "#33204c", sand2: "#24153a", rock: "#0d0719", verge: "#080412", leaf: "#1c1034", walk: "#21153b"};
  q.fillStyle = C.g; q.beginPath(); q.moveTo(-10, H); q.lineTo(-10, GY - 6); for (let x = 0; x <= 1980; x += 60) q.lineTo(x, GY - 4 - 6 * Math.sin(x * .013) * (x < 1300 ? 1 : 0)); q.lineTo(2010, H); q.fill();
  // Kelly County: woods, a motel by the road
  for (let i = 0; i < 34; i++) pine(q, i * 26 - 14 + rnd(i) * 16, GY + 2, 96 + 118 * rnd(i + 3), C.far);
  for (const [x, h] of [[6, 236], [44, 284], [88, 214], [470, 268], [512, 206], [846, 252], [880, 196]]) pine(q, x, GY + 14, h, C.pine);
  box(q, 318, GY - 46, 132, 48, C.wall); poly(q, [[308, GY - 46], [318, GY - 60], [450, GY - 60], [462, GY - 46]], C.roof); for (let i = 0; i < 4; i++) { box(q, 328 + i * 31, GY - 34, 11, 35, C.dark); box(q, 342 + i * 31, GY - 34, 12, 14, C.dark); }
  box(q, 262, GY - 128, 6, 130, C.dark); box(q, 282, GY - 128, 6, 130, C.dark); rr(q, 236, GY - 180, 78, 52, 6, 6, C.dark);
  // Grayson: the psychic's little house, lamp posts along the road
  box(q, 640, GY - 62, 128, 64, C.wall); poly(q, [[626, GY - 60], [652, GY - 100], [756, GY - 100], [782, GY - 60]], C.roof); box(q, 694, GY - 42, 24, 44, C.dark); box(q, 655, GY - 44, 26, 22, C.dark); box(q, 730, GY - 44, 26, 22, C.dark); box(q, 676, GY - 148, 3, 50, C.dark); box(q, 729, GY - 148, 3, 50, C.dark);
  for (const x of [500, 600, 830]) { box(q, x, GY - 128, 4, 130, C.dark); q.strokeStyle = C.dark; q.lineWidth = 4; q.beginPath(); q.moveTo(x + 2, GY - 126); q.quadraticCurveTo(x, GY - 138, x - 24, GY - 134); q.stroke(); }
  // the power station, then the house with the garage
  for (const [x, w, h] of [[905, 30, 206], [950, 30, 238]]) { poly(q, [[x - 4, GY], [x + 4, GY - h], [x + w - 4, GY - h], [x + w + 4, GY]], C.wall); for (let i = 0; i < 3; i++) box(q, x + 4, GY - h + 8 + i * 22, w - 8, 10, d ? "#d2506a" : "#47204f"); }
  box(q, 870, GY - 76, 134, 78, C.wall); for (let i = 0; i < 4; i++) box(q, 880 + i * 29, GY - 62, 17, 24, C.dark); box(q, 870, GY - 30, 134, 3, C.dark);
  rr(q, 990, GY - 126, 66, 128, 33, 33, d ? "#a99ab4" : "#1d123a"); rr(q, 1002, GY - 108, 42, 110, 21, 21, C.dark);
  box(q, 1110, GY - 64, 150, 66, C.wall); poly(q, [[1096, GY - 62], [1146, GY - 104], [1218, GY - 104], [1274, GY - 62]], C.roof); box(q, 1240, GY - 122, 14, 44, C.roof); box(q, 1122, GY - 52, 62, 54, C.dark); box(q, 1204, GY - 48, 20, 50, C.dark); box(q, 1232, GY - 46, 18, 18, C.dark);
  // Vice Beach: the parking garage, the tallest tower, four fronts, the Haymarket building
  for (const b of DECO) front(q, b, d);
  box(q, 1532, GY - 100, 74, 102, d ? "#d8cfe0" : "#21163c"); for (let r = 0; r < 3; r++) box(q, 1532, GY - 84 + r * 29, 74, 14, C.dark); for (let i = 0; i < 6; i++) box(q, 1533 + i * 14, GY - 108, 2, 8, C.dark); box(q, 1532, GY - 110, 74, 2, C.dark);
  poly(q, [[1550, GY - 110], [1553, GY - 119], [1560, GY - 124], [1572, GY - 124], [1580, GY - 118], [1590, GY - 116], [1590, GY - 108], [1550, GY - 108]], C.dark);
  box(q, 1608, GY - 388, 66, 390, d ? "#b85a78" : "#2c1038"); for (let r = 0; r < 27; r++) for (let s = 0; s < 6; s++) box(q, 1612 + s * 10, GY - 378 + r * 13, 7, 6, d ? "#7e3a58" : "#1a0826"); box(q, 1674, GY - 388, 1, 390, d ? "#94425f" : "#1d0a29"); box(q, 1616, GY - 402, 50, 16, d ? "#9d4865" : "#220c2e"); box(q, 1626, GY - 414, 30, 14, d ? "#9d4865" : "#220c2e"); box(q, 1640, GY - 452, 2.4, 40, C.dark);
  rr(q, 1892, GY - 152, 100, 154, 8, 24, d ? "#f4d3b8" : "#291845"); for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) box(q, 1902 + i * 22, GY - 132 + r * 30, 13, 17, d ? "#8b7d9c" : "#0f0822"); box(q, 1886, GY - 70, 112, 6, d ? "#fff" : "#3b2460"); box(q, 1900, GY - 62, 84, 64, C.dark);
  // pavement, road, planting along the bottom
  box(q, 0, GY + 2, 2010, 13, C.walk); box(q, 0, GY + 14, 2010, 60, C.road); for (let x = 20; x < 1960; x += 74) box(q, x, GY + 42, 34, 2.6, d ? "#ffe08a" : "#7a6844");
  box(q, -10, GY + 73, 2030, 60, C.verge); box(q, -10, GY + 72, 2030, 3, C.walk); for (let x = 6; x < 1950; x += 16 + 22 * rnd(x)) tuft(q, x, GY + 98 + 22 * rnd(x + 2), 24 + 20 * rnd(x + 1), rnd(x + 7) > .5 ? C.leaf : C.verge);
  // the beach: a curved edge on both sides, dunes and grass
  const S = (dx, c) => { q.fillStyle = c; q.beginPath(); q.moveTo(1956 + dx, GY + 2); q.bezierCurveTo(2010 + dx, GY - 2, 2050 + dx, GY + 6, 2078 + dx, GY + 22); q.bezierCurveTo(2120 + dx, GY + 46, 2128 + dx, GY + 86, 2196 + dx, H); q.lineTo(1930, H); q.bezierCurveTo(1990, GY + 92, 1980, GY + 60, 1964, GY + 40); q.quadraticCurveTo(1946, GY + 18, 1956, GY + 2); q.fill(); };
  S(14, d ? "#cfe9e4" : "#4d3a78"); S(8, C.sand2); S(0, C.sand); for (const [x, y, w] of [[1960, 10, 16], [1972, 30, 13], [1990, 62, 20], [1978, 100, 22], [2024, 108, 24], [2004, 34, 12]]) tuft(q, x, GY + y, w, d ? "#7f9a5e" : "#0b0516");
  // Key Lento: a house on stilts with a deck
  for (let i = 0; i < 6; i++) box(q, 2160 + i * 23, GY - 34, 4.5, 74, C.dark); line(q, [[2162, GY + 6], [2208, GY - 30]], C.dark, 2.5); line(q, [[2278, GY + 6], [2232, GY - 30]], C.dark, 2.5); box(q, 2148, GY - 40, 140, 7, d ? "#fff" : "#46285c"); for (let i = 0; i < 12; i++) box(q, 2150 + i * 12.4, GY - 54, 1.6, 15, d ? "#fff" : "#46285c"); box(q, 2148, GY - 55, 140, 2, d ? "#fff" : "#46285c");
  box(q, 2168, GY - 98, 100, 58, d ? "#d8343f" : "#4f122d"); for (let i = 0; i < 6; i++) box(q, 2168, GY - 90 + i * 9, 100, 1, "rgba(0,0,0,.16)"); poly(q, [[2152, GY - 95], [2218, GY - 144], [2284, GY - 95]], d ? "#f6f2f4" : "#4c3a5e"); box(q, 2207, GY - 78, 22, 38, d ? "#fff" : "#1a0a20"); box(q, 2179, GY - 82, 19, 19, "#1a0a20"); box(q, 2239, GY - 82, 19, 19, "#1a0a20");
  // the island and its lighthouse
  q.fillStyle = C.rock; q.beginPath(); q.moveTo(2370, GY + 26); q.quadraticCurveTo(2398, GY + 6, 2424, GY + 4); q.quadraticCurveTo(2446, GY - 18, 2482, GY - 22); q.lineTo(2560, GY - 24); q.quadraticCurveTo(2604, GY - 18, 2626, GY + 6); q.quadraticCurveTo(2650, GY + 10, 2664, GY + 26); q.closePath(); q.fill();
  box(q, 2548, GY - 50, 44, 30, C.wall); poly(q, [[2542, GY - 49], [2570, GY - 68], [2598, GY - 49]], C.roof); box(q, 2562, GY - 42, 9, 10, C.dark);
  const lx = 2518, b = GY - 20, h = 262, w2 = f => 27 - 12 * f;
  for (let i = 0; i < 5; i++) { const f = i / 5, e = (i + 1) / 5, y = v => b - h * .8 * v; poly(q, [[lx - w2(f), y(f)], [lx - w2(e), y(e)], [lx + w2(e), y(e)], [lx + w2(f), y(f)]], i % 2 ? (d ? "#2d2740" : "#150c2a") : (d ? "#f7f2f4" : "#43345f")); }
  poly(q, [[lx + 6, b], [lx + 4, b - h * .8], [lx + 15, b - h * .8], [lx + 27, b]], d ? "rgba(60,40,90,.16)" : "rgba(4,1,12,.42)"); box(q, lx - 5, GY - 44, 10, 24, C.dark); for (const f of [.3, .52]) box(q, lx - 3, b - h * f, 6, 10, C.dark);
  box(q, lx - 27, b - h * .82, 54, 7, C.dark); for (let i = 0; i < 9; i++) box(q, lx - 26 + i * 6.3, b - h * .88, 1.4, 16, d ? "#2d2740" : "#6a5490"); box(q, lx - 27, b - h * .885, 54, 2, d ? "#2d2740" : "#6a5490");
  box(q, lx - 11, b - h * .94, 22, 33, d ? "#9fd3e6" : "#1b3448"); box(q, lx - 1, b - h * .94, 2, 33, C.dark); poly(q, [[lx - 16, b - h * .94], [lx - 8, b - h * .99], [lx, b - h * 1.02], [lx + 8, b - h * .99], [lx + 16, b - h * .94]], d ? "#d8343f" : "#2a1034"); box(q, lx - 1, b - h * 1.07, 2, 14, C.dark);
  for (const [x, ph, l] of [[1304, 168, 12], [1528, 150, -14], [1682, 132, 10], [1882, 196, 18], [2012, 172, 30], [2040, 130, 34], [2140, 142, -24], [2302, 128, 20], [2446, 96, -18], [2612, 104, 22]]) palm(q, x, x > 2100 ? GY + (x > 2400 ? 2 : 40) : GY + 8, ph, l, C.palm);
}
function nearE(q) {
  tube(q, z => rr(z, 241, GY - 175, 68, 42, 5, 5), "#00e5d2", 2); neon(q, [[241, GY - 133], [309, GY - 133]], "#00e5d2", 2); word(q, "MOTEL", 275, GY - 145, 23, "#ff1f8e"); for (let i = 0; i < 4; i++) { if (i !== 2) box(q, 342 + i * 31, GY - 34, 12, 14, "#ffc27a"); glow(q, 334 + i * 31, GY - 40, 15, "#ff9a5e", .7); }
  for (const x of [655, 730]) { box(q, x, GY - 44, 26, 22, "#8a4dff"); q.globalAlpha = .5; box(q, x + 12, GY - 44, 1.6, 22, "#2a1440"); q.globalAlpha = 1; glow(q, x + 13, GY - 33, 34, "#8a4dff", .5); }
  for (let i = 0; i < 4; i++) box(q, 880 + i * 29, GY - 62, 17, 24, i % 2 ? "#ffb15e" : "#7a4a2c"); for (const [x, h] of [[920, 206], [965, 238]]) glow(q, x, GY - h - 2, 16, "#ff3b5c", 1);
  for (const b of DECO) frontE(q, b);
  for (let r = 0; r < 27; r++) for (let s = 0; s < 6; s++) if (rnd(r * 11 + s * 3) > .42) { q.globalAlpha = (s > 3 ? .3 : .5) + .5 * rnd(r + s); box(q, 1612 + s * 10, GY - 378 + r * 13, 7, 6, rnd(r * s + 2) > .5 ? "#ffc27a" : rnd(r + s * 5) > .3 ? "#ff8fc6" : "#9fe9ff"); }
  q.globalAlpha = 1; neon(q, [[1608, GY - 388], [1674, GY - 388]], "#ff3b5c", 2.6); neon(q, [[1616, GY - 402], [1666, GY - 402]], "#ff3b5c", 1.8); glow(q, 1641, GY - 380, 90, "#ff3b5c", .3); glow(q, 1569, GY - 104, 34, "#bcd7ff", .55); for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) box(q, 1538 + i * 18, GY - 83 + r * 29, 9, 2, "#c9d8ff");
  neon(q, [[1890, GY - 71], [1994, GY - 71]], "#ff7b54", 2.4); for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) if ((i + r) % 3) box(q, 1902 + i * 22, GY - 132 + r * 30, 13, 17, "#ffc98a"); q.globalAlpha = .9; box(q, 1900, GY - 62, 84, 64, "#5a2b3c"); q.globalAlpha = 1;
  // wet road: the lights above, upside down and smeared
  const s = k * dpr, F = .34; q.save(); q.beginPath(); q.rect(320, GY + 4, 1638, 69); q.clip();
  for (const [dx, a] of [[0, .24], [-5, .13], [6, .13], [-13, .07], [14, .07]]) { q.setTransform(s, 0, 0, -s * F, dx * s, (GY + 5 + F * GY) * s); q.globalAlpha = a; q.drawImage(q.canvas, 0, 0, q.canvas.width, Math.floor(GY * s), 0, 0, LAND, GY); }
  q.restore(); q.globalAlpha = 1;
}
function stars(q) { for (let i = 0; i < 420; i++) { q.globalAlpha = .25 + .75 * rnd(i + 4) * rnd(i + 1); const s = .8 + 1.9 * rnd(i + 8) * rnd(i); box(q, rnd(i) * 1500, Math.pow(rnd(i + 2), 1.3) * 340, s, s, i % 9 ? "#fff" : "#9ff6ff"); } }
function shipArt(q) {   // an old three-master with torn sails, drawn in light
  const li = "#b8fff0"; q.translate(260, 330); glow(q, 0, -110, 250, "#37e6bd", .5); q.lineJoin = "round";
  q.beginPath(); q.moveTo(-206, -60); q.lineTo(-196, -8); q.quadraticCurveTo(-170, 24, -128, 26); q.lineTo(126, 26); q.quadraticCurveTo(178, 14, 204, -38); q.lineTo(232, -62); q.lineTo(150, -36); q.lineTo(-118, -32); q.lineTo(-126, -62); q.closePath(); q.fillStyle = "#0b3337"; q.fill(); q.strokeStyle = li; q.lineWidth = 3; q.stroke();
  for (let i = 0; i < 3; i++) line(q, [[-190 + i * 8, -22 + i * 13], [166 - i * 12, -18 + i * 13]], "rgba(150,255,230,.28)", 1.6); for (let i = 0; i < 8; i++) box(q, -118 + i * 32, -16, 9, 8, i % 3 ? "#7dffe0" : "#0a2226"); for (let i = 0; i < 3; i++) box(q, -190 + i * 18, -48, 11, 11, "#8dffe2");
  line(q, [[190, -44], [262, -92]], li, 3);
  for (const [m, h, n] of [[-104, 214, 5], [8, 270, 9], [112, 206, 2]]) {
    line(q, [[m, -34], [m, -40 - h]], li, 3); line(q, [[m, -40 - h], [m - 86, -34]], "rgba(150,255,230,.25)", 1); line(q, [[m, -40 - h], [m + 86, -34]], "rgba(150,255,230,.25)", 1);
    for (let i = 0; i < 3; i++) {
      const w = 88 - i * 20, y = -66 - i * h * .31, u = y - h * .25; line(q, [[m - w / 2 - 6, u], [m + w / 2 + 6, u]], li, 2.2);
      q.beginPath(); q.moveTo(m - w / 2, u); q.lineTo(m + w / 2, u); q.quadraticCurveTo(m + w / 2 + 13, (y + u) / 2, m + w / 2 - 2, y - 8 * rnd(n + i)); for (let j = 5; j >= 0; j--) q.lineTo(m - w / 2 + w * j / 6 + 4, y - (j % 2 ? 4 : 20) * (.4 + rnd(n + i + j))); q.closePath(); q.fillStyle = "rgba(140,255,228,.34)"; q.fill(); q.strokeStyle = "rgba(190,255,242,.8)"; q.lineWidth = 1.6; q.stroke();
      q.globalCompositeOperation = "destination-out"; q.beginPath(); q.ellipse(m + w * (.24 - .5 * rnd(n + i * 3)), (y + u) / 2, 5 + 5 * rnd(i + n), 9, .5, 0, TAU); q.fill(); q.globalCompositeOperation = "source-over";
    }
    poly(q, [[m, -40 - h], [m + 26, -34 - h], [m + 13, -30 - h], [m + 22, -24 - h], [m, -26 - h]], "rgba(150,255,230,.55)");
  }
  glow(q, -206, -76, 30, "#ffd27a", 1); glow(q, 226, -74, 22, "#ffd27a", .9);
}
function build() {
  L = {farN: layer(1560, H, q => far(q, 0)), farD: layer(1560, H, q => far(q, 1)), farE: layer(1560, H, farE), nearN: layer(LAND, H, q => near(q, 0)), nearD: layer(LAND, H, q => near(q, 1)), nearE: layer(LAND, H, nearE), st: layer(1500, 345, stars), ship: layer(520, 380, shipArt)};
  builtW = vw; builtH = vh; dirty = true;
}
function blit(c, x, a) {   // the part of a layer that is on screen; x = how far the layer has moved
  if (a <= .01) return; const s = k * dpr, sx = Math.max(0, Math.floor(x * s)), sw = Math.min(c.width - sx, cv.width + 3); if (sw <= 0) return;
  g.globalAlpha = Math.min(1, a); g.drawImage(c, sx, 0, sw, c.height, sx / s - x + cam, 0, sw / s, c.height / s); g.globalAlpha = 1;
}

/* ---- the moving parts ---- */
function saucer(x, y, s, ray, a) {
  g.save(); g.translate(x, y + Math.sin(t * 2.1) * 4); g.rotate(Math.sin(t * .9) * .05); g.scale(s, s); g.globalAlpha = a;
  if (ray > .01) { const G = g.createLinearGradient(0, 8, 0, 480); G.addColorStop(0, "rgba(190,255,238,.62)"); G.addColorStop(1, "rgba(190,255,238,0)"); g.globalAlpha = a * ray; g.fillStyle = G; g.beginPath(); g.moveTo(-24, 10); g.lineTo(24, 10); g.lineTo(120, 480); g.lineTo(-120, 480); g.fill(); g.globalAlpha = a; }
  glow(g, 0, 0, 190, "#4dffd8", .55); g.fillStyle = "#b9f0ff"; g.beginPath(); g.ellipse(0, -10, 32, 25, 0, Math.PI, 0); g.fill(); g.fillStyle = "rgba(255,255,255,.75)"; g.beginPath(); g.ellipse(-11, -21, 8, 5, -.5, 0, TAU); g.fill();
  const G = g.createLinearGradient(0, -16, 0, 18); G.addColorStop(0, "#6a78b8"); G.addColorStop(.5, "#262b56"); G.addColorStop(1, "#0b0d22"); g.fillStyle = G; g.beginPath(); g.ellipse(0, 0, 88, 17, 0, 0, TAU); g.fill(); g.strokeStyle = "#8effe6"; g.lineWidth = 2; g.stroke();
  for (let i = 0; i < 9; i++) { const u = i / 9 * TAU + t * 1.6, z = Math.sin(u); if (z > -.15) { const c = ["#ff1f8e", "#00e5d2", "#ffd166"][i % 3]; glow(g, Math.cos(u) * 72, 4 + z * 8, 13, c, .9); g.fillStyle = "#fff"; g.beginPath(); g.arc(Math.cos(u) * 72, 4 + z * 8, 2.4, 0, TAU); g.fill(); } }
  g.restore(); g.globalAlpha = 1;
}
function spirit(x, y, s, a, f) {   // one of the two at the top of the lighthouse
  const b = Math.sin(t * 2.1 + f) * 2; g.save(); g.translate(x, y + b); g.scale(s, s); g.globalAlpha = a; glow(g, 0, -10, 50, "#7dffe6", .6); g.fillStyle = "#e2fffa"; g.beginPath(); g.arc(0, -30, 8, 0, TAU); g.fill();
  g.beginPath(); g.moveTo(-9, -21); g.quadraticCurveTo(0, -26, 9, -21); g.quadraticCurveTo(12, 0, 8, 20); for (let i = 0; i < 4; i++) g.lineTo(6 - 4 * i, i % 2 ? 22 : 13); g.quadraticCurveTo(-12, 0, -9, -21); g.fill(); line(g, [[f * 6, -15], [f * (19 + 3 * Math.sin(t * 4 + f)), -21 - 3 * Math.sin(t * 4)]], "#e2fffa", 4); g.restore(); g.globalAlpha = 1;
}
function car(x, y, dir, c, e) {
  g.save(); g.translate(x, y); g.scale(dir, 1); if (e > .05) { const G = g.createLinearGradient(20, 0, 130, 0); G.addColorStop(0, `rgba(255,240,200,${.34 * e})`); G.addColorStop(1, "rgba(255,240,200,0)"); g.fillStyle = G; g.beginPath(); g.moveTo(21, -7); g.lineTo(130, -20); g.lineTo(130, 5); g.lineTo(21, -3); g.fill(); }
  g.fillStyle = c; g.beginPath(); g.moveTo(-23, -2); g.lineTo(-23, -9); g.quadraticCurveTo(-18, -11, -12, -11); g.quadraticCurveTo(-7, -18, 0, -18); g.quadraticCurveTo(7, -18, 12, -10); g.quadraticCurveTo(20, -9, 22, -6); g.lineTo(22, -2); g.closePath(); g.fill(); g.fillStyle = "rgba(170,210,255,.3)"; g.beginPath(); g.moveTo(-8, -11); g.quadraticCurveTo(-5, -16, 0, -16); g.quadraticCurveTo(5, -16, 9, -11); g.fill();
  g.fillStyle = "#05020b"; for (const w of [-13, 13]) { g.beginPath(); g.arc(w, -2, 4.4, 0, TAU); g.fill(); } glow(g, 22, -6, 17, "#fff0c8", e); glow(g, -23, -8, 13, "#ff2f45", e); glow(g, 36, 4, 34, "#fff0c8", .3 * e, .25); glow(g, -30, 3, 24, "#ff2f45", .35 * e, .25); g.restore();
}
const FX = {
  abduct(a) {   // the abandoned car with its lights flashing
    saucer(150, 156, .78, .95, a); car(150, GY + 34, 1, "#4a4468", 0); const on = Math.sin(t * 6) > 0 ? a : a * .15; for (const x of [127, 173]) { glow(g, x, GY + 26, 30, "#ffb020", on); glow(g, x, GY + 42, 40, "#ffb020", on * .4, .3); } glow(g, 150, GY + 36, 120, "#7dffe6", .5 * a, .22);
  },
  lady(a) {
    const x = 572 + 22 * Math.sin(t * .3), y = GY + 34, w = Math.sin(t * 1.7); car(470, GY + 40, 1, "#0a0518", 1); glow(g, x, y - 38, 110, "#9dffc4", .55 * a); glow(g, x, y + 4, 60, "#9dffc4", .4 * a, .2); g.globalAlpha = a * .96;
    const G = g.createLinearGradient(0, y - 66, 0, y + 6); G.addColorStop(0, "#f6fff8"); G.addColorStop(.7, "#cfe9da"); G.addColorStop(1, "rgba(180,235,205,.15)"); g.fillStyle = G; g.beginPath(); g.moveTo(x - 7, y - 62); g.quadraticCurveTo(x, y - 66, x + 7, y - 62); g.quadraticCurveTo(x + 9, y - 44, x + 8, y - 38); g.quadraticCurveTo(x + 15, y - 18, x + 25 + w * 3, y + 4); for (let i = 1; i < 7; i++) g.lineTo(x + 25 + w * 3 - i * 7.6, y + (i % 2 ? 8 : 1)); g.quadraticCurveTo(x - 13 + w * 2, y - 16, x - 8, y - 38); g.quadraticCurveTo(x - 9, y - 44, x - 7, y - 62); g.fill();
    line(g, [[x - 6, y - 58], [x - 13, y - 42], [x - 11 + w, y - 26]], "#e9fff1", 3); line(g, [[x + 6, y - 58], [x + 13, y - 42], [x + 11 + w, y - 26]], "#e9fff1", 3); g.fillStyle = "#e9fff1"; g.beginPath(); g.ellipse(x, y - 71, 6, 8, 0, 0, TAU); g.fill();
    g.fillStyle = "#0b0716"; g.beginPath(); g.moveTo(x, y - 82); g.quadraticCurveTo(x - 12, y - 81, x - 10, y - 62); g.quadraticCurveTo(x - 13 + w, y - 46, x - 9 + w, y - 34); g.quadraticCurveTo(x - 5, y - 50, x - 2, y - 70); g.quadraticCurveTo(x + 5, y - 50, x + 8 + w, y - 34); g.quadraticCurveTo(x + 13, y - 48, x + 10, y - 62); g.quadraticCurveTo(x + 12, y - 81, x, y - 82); g.fill(); g.globalAlpha = 1;
    for (const p of [500, 600]) glow(g, p - 24, GY - 130, 84, "#5dff8e", (RM.matches || Math.sin(t * 7 + p) > -.4 ? .75 : .2) * a);
  },
  rita(a) { g.save(); g.globalAlpha = a; const s = L.sign || (L.sign = layer(180, 110, q => { word(q, "PSYCHIC", 90, 72, 25, "#b06cff"); tube(q, z => { z.beginPath(); z.moveTo(64, 28); z.quadraticCurveTo(90, 8, 116, 28); z.quadraticCurveTo(90, 48, 64, 28); }, "#00e5d2", 2); tube(q, z => { z.beginPath(); z.arc(90, 28, 6.5, 0, TAU); }, "#ff1f8e", 2); })); g.drawImage(s, 614, GY - 188, 180, 110); g.restore(); glow(g, 704, GY - 120, 110, "#8a4dff", .5 * a); glow(g, 704, GY + 20, 90, "#8a4dff", .45 * a, .25); },
  portal(a) {
    const x = 1023, y = GY - 52; glow(g, x, y, 150, "#00e5d2", (.6 + .1 * Math.sin(t * 2)) * a); g.save(); g.beginPath(); g.ellipse(x, y, 19, 47, 0, 0, TAU); g.clip(); g.globalAlpha = a; box(g, x - 20, y - 50, 40, 100, "#07243c");
    for (let i = 0; i < 30; i++) { const f = ((i / 30 + t * .13) % 1), r = 1 - f, u = i * 2.4 + t * 1.1 + f * 5; g.globalAlpha = a * (.25 + .75 * f); g.fillStyle = i % 3 ? "#00e5d2" : "#ff1f8e"; g.beginPath(); g.ellipse(x + Math.cos(u) * 18 * r, y + Math.sin(u) * 46 * r, 1.6 + 2.2 * r, 3 + 4 * r, u, 0, TAU); g.fill(); }
    glow(g, x, y, 26, "#ffffff", .8, 2); g.restore(); g.globalAlpha = a; tube2(x, y, 19, 47, "#00e5d2"); g.globalAlpha = 1; glow(g, x, GY + 22, 90, "#00e5d2", .5 * a, .22);
  },
  hell(a) {
    const p = .5 + .5 * Math.sin(t * 2.2); g.globalAlpha = a; const G = g.createLinearGradient(0, GY - 52, 0, GY + 2); G.addColorStop(0, "#6e0610"); G.addColorStop(.6, "#ff2a1e"); G.addColorStop(1, "#ffb04a"); g.fillStyle = G; g.fillRect(1122, GY - 52, 62, 54); g.fillStyle = "#3a0410"; for (let i = 0; i < 4; i++) g.fillRect(1122, GY - 52 + i * 4.4, 62, 2.4);
    for (let i = 0; i < 9; i++) { const f = (rnd(i) + t * (.3 + .3 * rnd(i + 4))) % 1; g.globalAlpha = a * (1 - f); g.fillStyle = "#ffcf6a"; g.fillRect(1126 + 54 * rnd(i + 2) + 3 * Math.sin(t * 2 + i), GY - 4 - 80 * f, 2, 2); }
    g.globalAlpha = a; const R = g.createLinearGradient(0, GY + 2, 0, GY + 74); R.addColorStop(0, "rgba(255,60,30,.6)"); R.addColorStop(1, "rgba(255,40,30,0)"); g.fillStyle = R; g.beginPath(); g.moveTo(1122, GY + 2); g.lineTo(1184, GY + 2); g.lineTo(1228, GY + 74); g.lineTo(1078, GY + 74); g.fill(); g.globalAlpha = 1; glow(g, 1153, GY - 20, 170, "#ff2a2a", (.62 + .12 * p) * a);
  },
  garage(a, m) {   // before midnight a far-off light, at midnight over the tower, then it flies away
    const p = ((m - 1435) % 1440 + 1440) % 1440; if (p >= 300 && p < 1286) return; if (p >= 1286) { saucer(1500, 150, .2, 0, a * 1.6); return; }
    const f = cl((p - 13) / 9); if (f >= 1) return; saucer(1540 + 640 * f * f, 154 - 190 * f * f, .74 - .4 * f, 1 - cl(f * 4), 1 - f * f); if (f < .2) glow(g, 1569, GY - 112, 60, "#7dffe6", .7);
  },
  lift(a) {
    const w = Math.sin(t * 1.2) * 3; g.globalAlpha = a; box(g, 1906, GY - 57, 32, 58, "#6d5a70"); box(g, 1921.4, GY - 57, 1.4, 58, "#2b1526"); box(g, 1946, GY - 57, 32, 58, "#ffe0a8"); box(g, 1950, GY - 53, 24, 54, "#fff4d8"); glow(g, 1962, GY - 26, 76, "#ffb95e", .7); glow(g, 1962, GY + 20, 60, "#ffb95e", .6, .25); box(g, 1910, GY - 40, 24, 13, "#f7eed6"); for (let i = 0; i < 2; i++) box(g, 1913, GY - 37 + i * 4, 18 - i * 6, 1.8, "#b3203a");
    line(g, [[1922 + w, GY - 84], [1926, GY - 30]], "rgba(255,255,255,.6)", 1); glow(g, 1922 + w, GY - 96, 40, "#ff2f45", .6); g.fillStyle = "#ff2f45"; g.beginPath(); g.ellipse(1922 + w, GY - 97, 12, 15, 0, 0, TAU); g.fill(); g.fillStyle = "rgba(255,255,255,.6)"; g.beginPath(); g.ellipse(1918 + w, GY - 103, 2.6, 4.6, .5, 0, TAU); g.fill(); g.globalAlpha = 1;
  },
  fog(a, m) {   // the lighthouse night, in the order of our checklist: two ghosts, fog, the ship
    const f = Math.max(span(m, 78, 150, 12), .45 * span(m, 104, 240, 12)), s = span(m, 112, 240, 8), gh = span(m, 28, 100, 6);
    if (gh) { spirit(2494, GY - 246, .92, gh * .95, 1); spirit(2543, GY - 246, .92, gh * .95, -1); }
    if (s) { const y = GY - 266 + Math.sin(t * .7) * 3; g.save(); g.translate(2672, y); g.scale(.8, .8); g.globalAlpha = s * (.86 + .1 * Math.sin(t * .9)); g.drawImage(L.ship, 0, 0, 520, 380); g.globalAlpha = s * .3; g.translate(0, 716); g.scale(1, -1); g.beginPath(); g.rect(0, 300, 520, 60); g.clip(); g.drawImage(L.ship, 0, 0, 520, 380); g.restore(); g.globalAlpha = 1; }
    if (f) { const b = span(m, 66, 116, 8); if (b) { const x = 2712, y = GY + 62 + Math.sin(t * 1.2) * 2; g.globalAlpha = b; poly(g, [[x - 44, y - 13], [x + 48, y - 15], [x + 32, y + 7], [x - 34, y + 7]], "#5d4f94"); poly(g, [[x - 14, y - 13], [x - 6, y - 30], [x + 14, y - 30], [x + 18, y - 14]], "#ffd9a0"); line(g, [[x - 44, y - 13], [x + 48, y - 15]], "#d8c8ff", 2); glow(g, x + 46, y - 18, 22, "#ff5a6e", .9); glow(g, x - 2, y - 24, 40, "#ffd9a0", .5); g.globalAlpha = 1; } for (let i = 0; i < 20; i++) glow(g, 2380 + (rnd(i) * 720 + t * (5 + 9 * rnd(i + 8))) % 720, GY - 6 + rnd(i + 5) * 100, 130 + 90 * rnd(i + 2), "#a99fdc", .26 * f, .42); }
  }
};
function tube2(x, y, a, b, c) { g.strokeStyle = c; for (const [o, w] of [[.2, 10], [.5, 5]]) { const p = g.globalAlpha; g.globalAlpha = p * o; g.lineWidth = w; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, TAU); g.stroke(); g.globalAlpha = p; } g.strokeStyle = "#eafffc"; g.lineWidth = 2; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, TAU); g.stroke(); }
function christmas(e) {
  const n = 15; for (let i = 0; i <= n; i++) { const f = i / n, x = 2150 + 136 * f, y = GY - 94 - 50 * (1 - Math.abs(f - .5) * 2) + 3 * Math.sin(f * 40), on = Math.sin(t * 2.4 + i * 2.1) > -.35, c = ["#ff3b4f", "#3dff8a", "#ffd23f"][i % 3]; g.fillStyle = on ? c : "#5a4a5a"; g.beginPath(); g.arc(x, y, 3, 0, TAU); g.fill(); if (on) glow(g, x, y, 17, c, .85 * e); }
  g.fillStyle = "#e23a45"; g.beginPath(); g.ellipse(2218, GY - 151, 9, 11, 0, 0, TAU); g.fill(); g.fillStyle = "#ffd9c2"; g.beginPath(); g.arc(2218, GY - 164, 6, 0, TAU); g.fill(); box(g, 2210, GY - 171, 16, 4.5, "#fff"); poly(g, [[2211, GY - 170], [2220, GY - 185], [2225, GY - 170]], "#e23a45"); g.fillStyle = "#fff"; g.beginPath(); g.arc(2220, GY - 186, 3, 0, TAU); g.fill();
  if (e > .2) { g.globalAlpha = e; for (const x of [2179, 2239]) { box(g, x, GY - 82, 19, 19, "#ffd98a"); box(g, x + 8.6, GY - 82, 1.6, 19, "#7a3a20"); } g.globalAlpha = 1; } glow(g, 2218, GY - 74, 150, "#ffb35c", .34 * e); glow(g, 2218, GY + 34, 100, "#ffb35c", .34 * e, .3);
}
function bridge(col, e, l, r) {   // a long low road across the water, far away
  for (let x = Math.max(2090, Math.floor(l / 46) * 46); x < Math.min(W + 40, r); x += 46) { g.fillStyle = col; g.fillRect(x, GY - 19, 47, 4); g.beginPath(); g.moveTo(x, GY - 16); g.quadraticCurveTo(x + 23, GY - 9, x + 46, GY - 16); g.lineTo(x + 46, GY - 2); g.lineTo(x + 43, GY - 2); g.quadraticCurveTo(x + 23, GY - 16, x + 3, GY - 2); g.lineTo(x, GY - 2); g.fill(); if (e > .05) { glow(g, x + 23, GY - 26, 9, "#ffcf90", .8 * e); glow(g, x + 23, GY + 7, 9, "#ffcf90", .4 * e, 2); } }
}

function paint(m) {
  const S = k * dpr, d = day(m), e = lit(m), c = sky(m), vu = cv.width / S, l = cam - 40, r = cam + vu + 40;
  g.setTransform(S, 0, 0, S, 0, 0); g.globalAlpha = 1;
  let G = g.createLinearGradient(0, 0, 0, GY); [0, .4, .76, 1].forEach((p, i) => G.addColorStop(p, rgb(c[i]))); g.fillStyle = G; g.fillRect(0, 0, vu, H); g.translate(-cam, 0);
  blit(L.st, cam * .12, cl(e * 1.4 - .4) * (1 - d) * (m > 1060 && m < 1200 ? .5 : 1));
  // the sun goes down behind the coast with cut lines; the moon has its own arc, away from the clock text
  const sf = (m - 360) / 780, mf = ((m + 300) % 1440) / 660, sx = cam + vu * (.16 + .54 * sf), sy = GY + 26 - 420 * Math.sin(Math.PI * cl(sf)), mx = cam + vu * (.34 + .56 * mf), my = GY - 80 - 262 * Math.sin(Math.PI * cl(mf));
  if (sf > 0 && sf < 1) {
    const low = cl((sy - 300) / 130), R = 34 + 38 * low; glow(g, sx, sy, R * 4.2, "#ffb46a", .75); G = g.createLinearGradient(0, sy - R, 0, sy + R); G.addColorStop(0, "#fff3c4"); G.addColorStop(1, low > .5 ? "#ff3f8e" : "#ffe9a8"); g.save(); g.beginPath();
    for (let i = 0, y = sy - R; i < 9; i++) { const f = i / 8, cut = low * f * f * 7, y2 = sy - R + 2 * R * (i + 1) / 9; g.rect(sx - R, y, 2 * R, y2 - y - cut); y = y2; } g.clip(); g.fillStyle = G; g.beginPath(); g.arc(sx, sy, R, 0, TAU); g.fill(); g.restore();
  }
  if (mf > 0 && mf < 1) { const a = cl(Math.min(mf, 1 - mf) * 14); glow(g, mx, my, 230, "#ff7cc8", .5 * a); g.globalAlpha = a; G = g.createRadialGradient(mx - 12, my - 12, 6, mx, my, 42); G.addColorStop(0, "#fff6fb"); G.addColorStop(1, "#ffc9e6"); g.fillStyle = G; g.beginPath(); g.arc(mx, my, 40, 0, TAU); g.fill(); g.fillStyle = "rgba(205,128,178,.36)"; for (const [u, v, q] of [[-12, -8, 9], [13, 10, 7], [4, -20, 4.5], [-8, 18, 5], [20, -8, 3.5]]) { g.beginPath(); g.arc(mx + u, my + v, q, 0, TAU); g.fill(); } g.globalAlpha = 1; }
  // long thin clouds, lit from below by the horizon
  for (let i = 0; i < 7; i++) { const w = 150 + 170 * rnd(i + 20), y = 150 + 42 * i + 20 * rnd(i), x = cam + (((rnd(i + 3) * 1500 + t * (2 + 3 * rnd(i + 6)) - cam * .22) % 1700) + 1700) % 1700 - 340; if (x > cam + vu || x + w * 1.4 < cam) continue; g.globalAlpha = .16 + .035 * i; g.fillStyle = rgb(d > .5 ? [255, 255, 255] : c[i > 3 ? 3 : 2]); for (const [o, yy, ww, hh] of [[.5, 0, .5, 5], [.35, -4, .24, 5], [.68, 3, .34, 3.4]]) { g.beginPath(); g.ellipse(x + w * o, y + yy, w * ww, hh, 0, 0, TAU); g.fill(); } } g.globalAlpha = 1;
  const p = cam * .55; blit(L.farN, p, 1); blit(L.farD, p, d * .9); blit(L.farE, p, e * .9);
  G = g.createLinearGradient(0, GY - 210, 0, GY); G.addColorStop(0, rgb(c[3], 0)); G.addColorStop(1, rgb(c[3], d > .5 ? .5 : .42)); g.fillStyle = G; g.fillRect(cam, GY - 210, vu, 212);   // haze over the far city
  if (r > SHORE) {   // the sea carries the sky and the path of the moon or sun
    const x0 = Math.max(SHORE - 20, cam - 2), w = cam + vu + 4 - x0; G = g.createLinearGradient(0, GY - 4, 0, H); G.addColorStop(0, rgb(c[3])); G.addColorStop(.18, rgb(c[2])); G.addColorStop(.62, rgb(c[1])); G.addColorStop(1, rgb(c[0])); g.fillStyle = G; g.fillRect(x0, GY - 4, w, H); if (d < .5) { g.fillStyle = "rgba(6,2,22,.34)"; g.fillRect(x0, GY - 4, w, H); }
    bridge(d > .5 ? "#8b9fc0" : "#1a0d38", e, l, r);
    for (let i = 0; i < 60; i++) { const f = i / 60, y = GY + 4 + f * f * 116, w2 = 14 + 80 * f * rnd(i), x = 2010 + rnd(i + 40) * 1140 + Math.sin(t * .5 + i * 1.7) * 14; if (x > r || x + w2 < l) continue; g.globalAlpha = (.12 + .2 * rnd(i + 9)) * (.6 + .4 * Math.sin(t * 1.3 + i)); box(g, x, y, w2, .8 + 2 * f, i % 3 ? "#ffd3ea" : "#7df5ea"); }
    const on = sf > 0 && sf < 1 ? [sx, "#ffd9a0"] : mf > 0 && mf < 1 ? [mx, "#ffd3ec"] : null; if (on && on[0] > SHORE - 60) for (let i = 0; i < 34; i++) { const f = i / 34, y = GY + 1 + f * f * 116, w2 = (12 + 46 * f) * (.4 + .6 * rnd(i + 3 + Math.floor(t * 2 + i) % 3)), x = on[0] + (rnd(i) - .5) * (20 + 70 * f) - w2 / 2; if (x < SHORE + 40) continue; g.globalAlpha = .5 - .25 * f; box(g, x, y, w2, 1 + 2.4 * f, on[1]); }
    g.globalAlpha = 1;
  }
  if (now["ufo-beach"] > .01 && l < 2300) FX.garage(now["ufo-beach"], m);   // behind the fronts
  blit(L.nearN, cam, 1); blit(L.nearD, cam, d); blit(L.nearE, cam, e * (!RM.matches && Math.sin(t * 13) > .985 ? .8 : 1));
  if (e > .05) {
    const beam = Math.cos(t * .55), y = GY - 250, len = 620 * Math.abs(beam); if (r > 1900) { const calm = 1 - .6 * (now["ghost-ship"] > .01 ? span(min, 28, 100, 6) : 0); glow(g, 2518, y, 70, "#fff0c0", e * calm); g.save(); g.globalCompositeOperation = "lighter"; for (const s of [Math.sign(beam) || 1]) { G = g.createLinearGradient(2518, 0, 2518 + s * len, 0); G.addColorStop(0, `rgba(255,236,190,${.44 * e})`); G.addColorStop(1, "rgba(255,236,190,0)"); g.fillStyle = G; g.beginPath(); g.moveTo(2518, y - 4); g.lineTo(2518 + s * len, y - 30); g.lineTo(2518 + s * len, y + 52); g.lineTo(2518, y + 4); g.fill(); } g.restore(); box(g, 2508, y - 10, 20, 22, `rgba(255,244,212,${.9 * e * calm})`); }
    for (const x of [500, 600, 830]) if (x > l - 90 && x < r + 90) { glow(g, x - 24, GY - 130, 86, "#ffcf90", .75 * e); glow(g, x - 24, GY + 28, 80, "#ffcf90", .34 * e, .24); }
    if (r > 1600 && l < 1700) glow(g, 1641, GY - 452, 14, "#ff3b5c", e * (Math.sin(t * 2) > 0 ? 1 : .2));
  }
  for (let i = 0; i < 5; i++) { const dir = i % 2 ? 1 : -1, x = ((rnd(i + 3) * 2020 + dir * t * (44 + 26 * rnd(i))) % 2020 + 2020) % 2020 - 40; if (x > l - 80 && x < r + 80 && x < 1935) car(x, GY + (dir > 0 ? 68 : 38), dir, d > .5 ? ["#d6006f", "#f4f0f4", "#2f8fa8", "#e8a23a", "#5a4a8a"][i] : ["#3a1030", "#241842", "#0f2c3a", "#33203a", "#1d1440"][i], e); }
  if (l < 2300 && r > 2130) christmas(Math.max(.15, e));
  for (const [id, fx, a, b] of [["ufo-country", "abduct", -20, 330], ["ghost-lady", "lady", 420, 700], ["rita", "rita", 580, 840], ["portal", "portal", 880, 1170], ["red-garage", "hell", 1000, 1320], ["elevator", "lift", 1840, 2050], ["ghost-ship", "fog", 2280, W + 100]]) if (now[id] > .01 && b > l && a < r) FX[fx](now[id], m);
  g.globalAlpha = 1;
}

/* ---- size, camera, loop ---- */
const lim = x => cl(x, 0, Math.max(0, W - vw / k));
function size(force) {
  const b = cv.parentNode.getBoundingClientRect(); if (!b.width || !b.height) return;
  const mid = cam + vw / k / 2, first = !builtW; if (!force && builtW === b.width && Math.abs(builtH - b.height) <= 80) return;   // the phone's address bar sliding away isn't a new size
  vw = b.width; vh = b.height; dpr = Math.min(window.devicePixelRatio || 1, max); cv.width = Math.round(vw * dpr); cv.height = Math.round(vh * dpr); k = vh / H; if (!first) cam = lim(mid - vw / k / 2); build(); kick();
}
function tell() { if (opts.view) opts.view(cam, k, vw); }
function draw() { paint(min); tell(); dirty = false; }
let slow = 0, frames = 0;
function frame(ts) {
  raf = 0; if (!L || !seen || document.hidden) return; const still = RM.matches; let dt = (ts - last) / 1000;
  if (!still && dt < .03 && !dirty) { raf = requestAnimationFrame(frame); return; } last = ts; const real = dt; dt = cl(dt, 0, .1);
  if (camTo !== null) { cam += (camTo - cam) * (still ? 1 : 1 - Math.exp(-5 * dt)); if (Math.abs(camTo - cam) < .6) { cam = camTo; camTo = null; } }
  for (const i in want) now[i] = still ? want[i] : mix(now[i] || 0, want[i], 1 - Math.exp(-5 * dt)); if (!still) t += dt; draw();
  if (!still) { if (real < 1) { slow += real; frames++; } if (slow > 3) { if (frames / slow < 20 && max > 1 && dpr > 1) { max = Math.max(1, dpr - .5); size(true); } slow = frames = 0; } raf = requestAnimationFrame(frame); }
}
function kick() { dirty = true; if (!raf && L && seen && !document.hidden) raf = requestAnimationFrame(frame); }
let drag = null, wait = 0, watch = null;
function start(canvas, o) {
  cv = canvas; opts = o || {}; g = cv.getContext("2d", {alpha: false}); if (!g) return Promise.reject(new Error("no canvas"));
  if (o.minute !== undefined) min = o.minute; const at = o.at || 1700;
  return (document.fonts && document.fonts.load ? document.fonts.load("24px Anton").catch(() => 0) : Promise.resolve()).then(() => {
    size(true); cam = lim(at - vw / k / 2); for (const i in want) now[i] = want[i]; draw();
    if ("IntersectionObserver" in window) { watch = new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; if (seen) { last = performance.now(); kick(); } }); watch.observe(cv); }
    document.addEventListener("visibilitychange", () => { if (!document.hidden) { last = performance.now(); kick(); } }); RM.addEventListener && RM.addEventListener("change", kick);
    addEventListener("resize", () => { clearTimeout(wait); wait = setTimeout(() => size(false), 200); });
    cv.addEventListener("pointerdown", e => { drag = [e.clientX, cam]; camTo = null; try { cv.setPointerCapture(e.pointerId); } catch (x) { /* older browser */ } });
    cv.addEventListener("pointermove", e => { if (drag) { cam = lim(drag[1] - (e.clientX - drag[0]) / k); kick(); } });
    for (const n of ["pointerup", "pointercancel"]) cv.addEventListener(n, () => { drag = null; }); kick();
  });
}
window.VRNightScene = {
  start,
  set(m) { min = ((m % 1440) + 1440) % 1440; if (RM.matches) kick(); },
  look(x) { camTo = lim(x - vw / k / 2); kick(); },
  step(dir) { camTo = lim((camTo === null ? cam : camTo) + dir * vw / k * .6); kick(); },
  on(map) { want = map; for (const i in now) if (!(i in map)) want[i] = 0; if (RM.matches) kick(); },
  stop() { if (raf) cancelAnimationFrame(raf); raf = 0; if (watch) watch.disconnect(); L = null; },
  save(title, small) {   // the picture on screen with the time and a small credit, as a PNG file; made on the device
    const c = document.createElement("canvas"); c.width = cv.width; c.height = cv.height; const q = c.getContext("2d"), s = cv.height / 340; paint(min); q.drawImage(cv, 0, 0); q.shadowColor = "rgba(0,0,0,.8)"; q.shadowBlur = 12 * s; q.fillStyle = "#fff"; q.font = `400 ${40 * s}px Anton,Impact,sans-serif`; q.fillText(title, 14 * s, 50 * s); q.font = `700 ${11.5 * s}px Montserrat,sans-serif`; q.fillText(small, 14 * s, c.height - 12 * s);
    return new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error("no picture")), "image/png"));
  }
};
})();
