// Our own drawn night scenes for studio/nightwalk.py (1920x1080 canvas, no game footage, no image files except
// Rockstar's official map and official screenshots named by the episode). Every scene is a function of time only, so
// any frame can be drawn on its own and the video can be rendered in parallel parts.
'use strict';
const PINK = '#FF1F8E', CY = '#00E5D2', HZ = 640;
let g, cv;                                   // the canvas being drawn on (set by hud.js)
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
const TAU = Math.PI * 2;

const _spr = {};
function glowSprite(col, r) {
  const k = col + r; if (_spr[k]) return _spr[k];
  const c = document.createElement('canvas'); c.width = c.height = 2 * r;
  const q = c.getContext('2d'), a = q.createRadialGradient(r, r, 0, r, r, r);
  a.addColorStop(0, col); a.addColorStop(1, col.replace(/[\d.]+\)$/, '0)'));
  q.fillStyle = a; q.fillRect(0, 0, 2 * r, 2 * r); return _spr[k] = c;
}
function G(x, y, r, col, a = 1) { if (a <= 0) return; g.globalAlpha = Math.min(1, a); r = Math.round(r); g.drawImage(glowSprite(col, r), x - r, y - r); g.globalAlpha = 1; }
function lin(x0, y0, x1, y1, stops) { const a = g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([p, c]) => a.addColorStop(p, c)); return a; }
function poly(pts, fill) { g.fillStyle = fill; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); }
function rr(x, y, w, h, r, fill) { g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
function T(s, x, y, size, col, al = 'left', font = 'Anton', w = 400) { g.font = `${w} ${size}px ${font}`; g.textAlign = al; g.fillStyle = col; g.fillText(s, x, y); }
function fit(s, size, max, font = 'Anton', w = 400) { g.font = `${w} ${size}px ${font}`; const m = g.measureText(s).width; return m > max ? Math.floor(size * max / m) : size; }

// ---------- sky, sea, weather ----------
let _sky;
function skyCanvas() {
  if (_sky) return _sky;
  _sky = document.createElement('canvas'); _sky.width = 1920; _sky.height = 1080; const q = _sky.getContext('2d');
  let a = q.createLinearGradient(0, 0, 0, HZ); a.addColorStop(0, '#07040f'); a.addColorStop(.55, '#170a35'); a.addColorStop(.86, '#3a0f52'); a.addColorStop(1, '#6b1660');
  q.fillStyle = a; q.fillRect(0, 0, 1920, HZ);
  a = q.createLinearGradient(0, HZ, 0, 1080); a.addColorStop(0, '#2a0d45'); a.addColorStop(.25, '#120a2c'); a.addColorStop(1, '#04030b');
  q.fillStyle = a; q.fillRect(0, HZ, 1920, 440); return _sky;
}
function sky(t, mx = 1180, my = 230, moon = 1) {
  g.drawImage(skyCanvas(), 0, 0);
  g.fillStyle = '#fff';
  for (let i = 0; i < 190; i++) { const x = rnd(i) * 1920, y = rnd(i + 500) * HZ * .86, s = .8 + rnd(i + 900) * 1.6; g.globalAlpha = (.25 + .6 * rnd(i + 77)) * (.65 + .35 * Math.sin(t * (1 + rnd(i) * 2) + i)); g.fillRect(x, y, s, s); }
  g.globalAlpha = 1;
  if (!moon) return;
  G(mx, my, 330, 'rgba(255,120,200,0.30)'); g.fillStyle = '#ffe3f3'; g.beginPath(); g.arc(mx, my, 62, 0, 7); g.fill();
  g.fillStyle = 'rgba(214,150,196,.45)'; for (const [a, b, r] of [[-18, -12, 14], [20, 16, 10], [6, -30, 7], [-26, 24, 8]]) { g.beginPath(); g.arc(mx + a, my + b, r, 0, 7); g.fill(); }
  // two thin clouds drift over the moon so a long shot never stands still
  for (let i = 0; i < 5; i++) { const cx = ((rnd(i + 60) * 2400 + t * (7 + 5 * rnd(i + 61))) % 2700) - 380, cy = 120 + rnd(i + 62) * 330; g.globalAlpha = .10 + .06 * rnd(i + 63); g.fillStyle = '#8a4fa8'; g.beginPath(); g.ellipse(cx, cy, 260 + 120 * rnd(i + 64), 13 + 9 * rnd(i + 65), 0, 0, 7); g.fill(); }
  g.globalAlpha = 1;
}
function sea(t, mx = 1180, calm = 1) {
  for (let i = 0; i < 78; i++) {
    const f = i / 78, y = HZ + 4 + Math.pow(f, 1.7) * 436, w = (30 + 300 * f) * (.5 + rnd(i) * .9), x = rnd(i + 40) * 2300 - 190 + Math.sin(t * .35 * calm + i * 1.7) * 60 * (f + .2);
    g.globalAlpha = (.10 + .20 * rnd(i + 9)) * (.6 + .4 * Math.sin(t * 1.3 * calm + i)); g.fillStyle = i % 3 ? '#7b3fd0' : CY; g.fillRect(x, y, w, 1.5 + 3 * f);
    const rw = (60 + 260 * f) * (.55 + .45 * Math.sin(t * 1.7 * calm + i * 2.3)); g.globalAlpha = .20 * (1 - f * .5); g.fillStyle = '#ff9fd4'; g.fillRect(mx - rw / 2 + Math.sin(t + i) * 8, y, rw, 1.6 + 2.5 * f);
  }
  g.globalAlpha = 1;
}
function fog(t, a, top = 520) {
  if (a <= 0) return;
  for (let i = 0; i < 26; i++) { const y = top + rnd(i + 5) * (990 - top), x = ((rnd(i) * 2600 + t * (16 + rnd(i + 8) * 30)) % 2700) - 390, r = 230 + Math.round(rnd(i + 2) * 4) * 60; G(x, y, r, 'rgba(168,178,214,0.34)', a * .62); }
  g.globalAlpha = a * .30; g.fillStyle = '#39405f'; g.fillRect(-400, -400, 2720, 1880); g.globalAlpha = 1;
}
let _dark;
function torch(x, y, r, a) {                    // darkness with one soft pool of light
  if (!_dark) { _dark = document.createElement('canvas'); _dark.width = 960; _dark.height = 540; }
  const q = _dark.getContext('2d'); q.globalCompositeOperation = 'source-over'; q.clearRect(0, 0, 960, 540); q.fillStyle = `rgba(3,2,9,${a})`; q.fillRect(0, 0, 960, 540);
  q.globalCompositeOperation = 'destination-out'; const d = q.createRadialGradient(x / 2, y / 2, 0, x / 2, y / 2, r / 2); d.addColorStop(0, 'rgba(0,0,0,1)'); d.addColorStop(.45, 'rgba(0,0,0,.82)'); d.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = d; q.fillRect(0, 0, 960, 540);
  g.drawImage(_dark, 0, 0, 1920, 1080);
}
function dust(t, n, col = '#ffd9f0', a = .5) { g.fillStyle = col; for (let i = 0; i < n; i++) { const x = (rnd(i) * 1920 + Math.sin(t * .2 + i) * 60 + t * 6 * (rnd(i + 3) - .3)) % 1920, y = (rnd(i + 11) * 1080 - t * (4 + 8 * rnd(i + 5)) % 1080 + 1080) % 1080; g.globalAlpha = a * (.2 + .8 * rnd(i + 7)) * (.5 + .5 * Math.sin(t + i)); g.fillRect(x, y, 2.2, 2.2); } g.globalAlpha = 1; }

// ---------- objects ----------
function palm(px, by, ph, lean, col = '#080410') {
  g.strokeStyle = col; g.lineWidth = 5; g.beginPath(); g.moveTo(px, by); g.quadraticCurveTo(px + lean * .2, by - ph * .6, px + lean, by - ph); g.stroke();
  for (let k = 0; k < 7; k++) { const a = Math.PI * (k / 6) + Math.PI, s = Math.max(.6, ph / 90); g.lineWidth = 4; g.beginPath(); g.moveTo(px + lean, by - ph); g.quadraticCurveTo(px + lean + Math.cos(a) * 26 * s, by - ph + Math.sin(a) * 22 * s - 4, px + lean + Math.cos(a) * 44 * s, by - ph + Math.sin(a) * 8 * s + 14 * s); g.stroke(); }
}
function island(x, y, w, h) {
  g.fillStyle = '#080410'; g.beginPath(); g.moveTo(x - w / 2, y); for (let i = 0; i <= 24; i++) { const f = i / 24; g.lineTo(x - w / 2 + f * w, y - h * Math.sin(f * Math.PI) * (.7 + .3 * rnd(i + 3))); } g.lineTo(x + w / 2, y); g.fill();
  for (let i = 0; i < 7; i++) palm(x - w * .42 + rnd(i + 20) * w * .84, y - h * .45, h * (1.1 + rnd(i + 30) * 1.1), (rnd(i + 31) - .5) * 26);
}
function beam(x, y, t, sc = 1, al = 1) {      // no sweeping beam: the wiki quotes the game calling this lighthouse "no longer in service"; a faint shimmer only
  G(x, y, 170 * sc, 'rgba(170,235,240,0.65)', al * (.30 + .12 * Math.sin(t * 1.1)));
}
function tower(x, base, h) {
  const w = h * .17, D = '#090512'; poly([[x - w * .62, base], [x - w * .36, base - h * .80], [x + w * .36, base - h * .80], [x + w * .62, base]], D);
  for (let i = 0; i < 4; i++) { const f0 = .10 + i * .185, f1 = f0 + .092, q = f => w * (.62 - .26 * f / .8); poly([[x - q(f0), base - h * f0], [x - q(f1), base - h * f1], [x + q(f1), base - h * f1], [x + q(f0), base - h * f0]], 'rgba(214,204,236,.34)'); }  // black and white stripes
  g.fillStyle = '#0d0719'; g.fillRect(x - w * .62, base - h * .83, w * 1.24, h * .03); g.strokeStyle = '#241339'; g.lineWidth = Math.max(2, h * .006); g.strokeRect(x - w * .58, base - h * .89, w * 1.16, h * .06);
  g.fillStyle = '#0b0616'; g.fillRect(x - w * .30, base - h * .95, w * .6, h * .12); g.fillStyle = 'rgba(150,205,215,.45)'; g.fillRect(x - w * .22, base - h * .935, w * .44, h * .075);
  poly([[x - w * .38, base - h * .95], [x, base - h * 1.03], [x + w * .38, base - h * .95]], D);
}
function ghost(x, y, s, t, al, flip = 1) {
  if (al <= 0) return; const b = Math.sin(t * 2.1 + flip) * 5 * s; G(x, y + b, 95 * s, 'rgba(160,255,240,0.55)', al * .8); g.globalAlpha = al * .78; g.fillStyle = '#d6fff8';
  g.beginPath(); g.arc(x, y - 34 * s + b, 13 * s, 0, 7); g.fill(); g.beginPath(); g.moveTo(x - 15 * s, y - 20 * s + b); g.quadraticCurveTo(x, y - 28 * s + b, x + 15 * s, y - 20 * s + b); g.lineTo(x + 13 * s, y + 28 * s + b);
  for (let i = 0; i < 4; i++) g.lineTo(x + (13 - 8.6 * (i + .5)) * s, y + (i % 2 ? 30 : 44) * s + b + Math.sin(t * 4 + i) * 3 * s); g.lineTo(x - 15 * s, y + 26 * s + b); g.fill();
  g.strokeStyle = '#d6fff8'; g.lineWidth = 7 * s; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + flip * 10 * s, y - 12 * s + b); g.lineTo(x + flip * (30 + 6 * Math.sin(t * 5 + flip)) * s, y - (20 + 10 * Math.sin(t * 3.3)) * s + b); g.stroke(); g.globalAlpha = 1;
}
function boat(t, dead) {
  const x = 960 + Math.sin(t * .7) * (dead ? 5 : 16), y = 738 + Math.sin(t * 1.5) * (dead ? 4 : 11), r = Math.sin(t * 1.1) * (dead ? .012 : .03); g.save(); g.translate(x, y); g.rotate(r);
  if (!dead) { g.fillStyle = 'rgba(190,240,255,.16)'; for (let i = 0; i < 16; i++) { const f = (t * 1.5 + i / 16) % 1; g.globalAlpha = (1 - f) * .5; const w = 70 + f * 430; g.fillRect(-w / 2, 96 + f * 150, w, 3 + 5 * f); } g.globalAlpha = 1; }
  g.fillStyle = '#06030d'; g.beginPath(); g.moveTo(-150, 10); g.quadraticCurveTo(-130, 100, -92, 112); g.lineTo(92, 112); g.quadraticCurveTo(130, 100, 150, 10); g.quadraticCurveTo(0, -26, -150, 10); g.fill(); g.strokeStyle = '#b06ae8'; g.lineWidth = 4; g.stroke();
  g.fillStyle = '#0b0616'; g.fillRect(-62, -58, 124, 56); g.fillStyle = 'rgba(120,220,255,.45)'; g.fillRect(-52, -50, 104, 24); g.fillStyle = '#0b0616'; g.beginPath(); g.arc(0, -70, 17, 0, 7); g.fill(); g.fillRect(-24, -56, 48, 44);
  g.fillStyle = '#0a0514'; g.fillRect(-34, 84, 68, 58); const on = dead ? 0 : 1; G(-128, 14, 46, 'rgba(255,40,60,0.9)', on); G(128, 14, 46, 'rgba(60,255,150,0.9)', on); g.restore();
}
function ship(x, y, s, al, t) {
  if (al <= 0) return; g.save(); g.translate(x, y + Math.sin(t * .8) * 4); g.scale(s, s); G(0, -90, 330, 'rgba(90,255,210,0.42)', al); g.globalAlpha = al * .92; g.fillStyle = '#0c2b2b'; g.strokeStyle = '#8effe6'; g.lineWidth = 3;
  g.beginPath(); g.moveTo(-190, -30); g.quadraticCurveTo(-160, 18, -120, 20); g.lineTo(130, 20); g.quadraticCurveTo(185, 0, 215, -52); g.lineTo(130, -34); g.lineTo(-120, -34); g.closePath(); g.fill(); g.stroke();
  for (const [mx, h] of [[-95, 210], [10, 260], [105, 200]]) { g.beginPath(); g.moveTo(mx, -34); g.lineTo(mx, -34 - h); g.stroke(); for (let k = 0; k < 3; k++) { const w = 78 - k * 17, yy = -62 - k * h * .30; g.fillStyle = 'rgba(130,255,226,.20)'; g.beginPath(); g.moveTo(mx - w / 2, yy); g.quadraticCurveTo(mx + 10, yy - 10, mx + w / 2, yy); g.lineTo(mx + w / 2 - 5, yy - h * .24); g.quadraticCurveTo(mx + 6, yy - h * .24 - 9, mx - w / 2 + 5, yy - h * .24); g.closePath(); g.fill(); g.stroke(); } }
  g.restore(); g.globalAlpha = 1;
  for (let i = 0; i < 16; i++) { g.globalAlpha = al * .35 * (.5 + .5 * Math.sin(t * 2 + i)); g.fillStyle = '#6dffdf'; const w = (150 - i * 6) * s * 1.7; g.fillRect(x - w / 2 + Math.sin(t + i) * 6, y + 26 * s + i * 9, w, 2.5); } g.globalAlpha = 1;
}
function smallHouse(x, y, s, lit = 0) {
  poly([[x - 90 * s, y], [x - 90 * s, y - 78 * s], [x - 104 * s, y - 78 * s], [x - 20 * s, y - 140 * s], [x + 60 * s, y - 92 * s], [x + 104 * s, y - 78 * s], [x + 90 * s, y - 78 * s], [x + 90 * s, y]], '#0a0514');
  g.fillStyle = '#0a0514'; g.fillRect(x + 34 * s, y - 150 * s, 22 * s, 70 * s); g.fillStyle = lit ? 'rgba(255,190,120,.8)' : '#1b0f33'; g.fillRect(x - 62 * s, y - 58 * s, 30 * s, 26 * s); g.fillRect(x + 36 * s, y - 58 * s, 30 * s, 26 * s); g.fillStyle = '#1b0f33'; g.fillRect(x - 14 * s, y - 56 * s, 28 * s, 56 * s);
  g.strokeStyle = '#2b1748'; g.lineWidth = 3 * s; g.beginPath(); g.moveTo(x + 36 * s, y - 58 * s); g.lineTo(x + 66 * s, y - 32 * s); g.moveTo(x + 66 * s, y - 58 * s); g.lineTo(x + 36 * s, y - 32 * s); g.stroke();
}
function city(t, base, seed = 0, a = 1, hmax = 330) {                      // skyline silhouettes with lit windows
  for (let i = 0; i < 26; i++) {
    const w = 60 + rnd(i + seed) * 80, x = i * 78 - 60 + rnd(i + seed + 40) * 30, h = 90 + rnd(i + seed + 80) * hmax, y = base - h; g.globalAlpha = a; g.fillStyle = i % 2 ? '#0c0620' : '#120930'; g.fillRect(x, y, w, h);
    for (let k = 0; k < Math.floor(h / 24) * 3; k++) if (rnd(k * 7 + i * 31 + seed) > .62) { g.globalAlpha = a * (.35 + .5 * rnd(k + i)) * (rnd(k + i * 3) > .97 ? (Math.sin(t * 3 + k) > 0 ? 1 : .1) : 1); g.fillStyle = ['#ffb46b', '#ff6fb8', '#7fe9ff'][Math.floor(rnd(k + i * 5) * 3)]; g.fillRect(x + 8 + (k % 3) * (w - 22) / 3, y + 12 + Math.floor(k / 3) * 24, 7, 9); }
  } g.globalAlpha = 1;
}
function man(x, y, s, al = 1, col = '#d6fff8') { g.globalAlpha = al; g.fillStyle = col; g.beginPath(); g.arc(x, y - 82 * s, 13 * s, 0, 7); g.fill(); rr(x - 15 * s, y - 66 * s, 30 * s, 40 * s, 8 * s, col); g.fillRect(x - 13 * s, y - 30 * s, 10 * s, 30 * s); g.fillRect(x + 3 * s, y - 30 * s, 10 * s, 30 * s); g.globalAlpha = 1; }

// ---------- scenes: S.name(t, u, o, k)   t = video time, u = seconds since this scene began, o = options, k = seconds since the line that set these options began ----------
const S = {};
S.lighthouse = (t, u, o, k) => {
  sky(t, o.moon ? o.moon[0] : 1330, o.moon ? o.moon[1] : 210); const dawn = o.dawn || 0;
  if (dawn) { g.globalAlpha = dawn; g.fillStyle = lin(0, 0, 0, HZ, [[0, 'rgba(60,20,90,.0)'], [.7, 'rgba(255,90,120,.35)'], [1, 'rgba(255,170,90,.65)']]); g.fillRect(0, 0, 1920, HZ); g.globalAlpha = 1; }
  beam(980, 322, t); if (o.house) smallHouse(560, HZ - 6, .7); island(980, HZ + 10, o.house ? 1100 : 760, 58); tower(980, HZ - 34, 320);
  const ga = (o.ghosts || 0) * ease((u - (o.ghostAt || 0)) / 1.6); ghost(951 + Math.sin(u * 1.7) * 5, 335, .62, t, ga, 1); ghost(1010 + Math.sin(u * 1.7) * 5, 335, .62, t + 2, ga, -1);
  sea(t, o.moon ? o.moon[0] : 1330); fog(t, o.fog || 0);
};
S.gallery = (t, u, o, k) => {                 // up at the lamp: two ghosts, close
  sky(t, 1610, 190); sea(t, 1610, .8); const lx = 960; G(lx, 250, 420, 'rgba(210,255,250,0.55)', .55 + .35 * Math.sin(t * .72)); g.fillStyle = '#0b0616'; g.fillRect(lx - 150, 60, 300, 700); g.fillStyle = 'rgba(210,255,250,.82)'; g.fillRect(lx - 118, 110, 236, 250); g.fillStyle = '#0b0616'; for (let i = 1; i < 4; i++) g.fillRect(lx - 118 + i * 59 - 4, 110, 8, 250); poly([[lx - 190, 70], [lx, -50], [lx + 190, 70]], '#090512');
  const fl = o.fallAt == null ? -1 : k - o.fallAt, near = o.fallAt == null ? 0 : ease(k / Math.max(1, o.fallAt - .8)), al = (o.ghosts ?? 1) * ease((u - (o.ghostAt || .3)) / 1.6) * (fl > 0 ? 1 - ease(fl / .9) : 1), f = Math.sin(u * 1.9) * 14 + (fl > 0 ? ease(fl / .9) * 60 : 0); for (const [gx, tt, d] of [[690 + 165 * near + Math.sin(t * 9) * 5 * near, t, 1], [1230 - 165 * near + Math.sin(t * 8) * 5 * near, t + 2, -1]]) { g.save(); g.translate(gx + f, 540); g.scale(1, 1.28); ghost(0, 0, 2.35, tt, al, d); g.restore(); }
  g.fillStyle = '#160a2a'; g.fillRect(0, 742, 1920, 26); g.fillStyle = 'rgba(255,31,142,.55)'; g.fillRect(0, 742, 1920, 3); g.fillStyle = '#160a2a'; for (let i = 0; i < 18; i++) g.fillRect(20 + i * 112, 748, 11, 340); g.fillRect(0, 900, 1920, 18); dust(t, 40, '#bffff5', .5);
  if (fl > 0) { const b = Math.max(0, 1 - fl / 2.2); G(960, 700, 900, 'rgba(210,255,250,0.85)', b * ease(fl / .25)); fog(t, .35 * b, 620); }   // who falls is not shown: the guides disagree
};
S.balcony = (t, u, o, k) => {                 // looking out to sea from the top
  const mx = o.moon ?? 1230; sky(t, mx, 190); sea(t, mx, .8); if (o.ship) { const a = o.ship === 'on' ? 1 : o.ship === 'gone' ? 1 - ease(k / 2.2) : ease((k - (o.shipAt || 0)) / 3); ship(1090 + (o.shipDrift ? u * 1.6 : 0), HZ + 4, o.shipSize || .86, a, t); } fog(t, o.fog ?? .16);
  const y = 800; g.fillStyle = '#160a2a'; g.fillRect(0, y, 1920, 30); g.fillStyle = 'rgba(255,31,142,.55)'; g.fillRect(0, y, 1920, 3); g.fillStyle = '#160a2a'; for (let i = 0; i < 16; i++) g.fillRect(40 + i * 125, y + 6, 12, 288); g.fillRect(0, 960, 1920, 18);
};
S.house = (t, u, o, k) => {                   // the abandoned house: fireplace, moonlight, a book
  g.fillStyle = '#0b0618'; g.fillRect(0, 0, 1920, 1080); for (let i = 0; i < 25; i++) { g.fillStyle = i % 2 ? '#160c2b' : '#1a0f33'; g.fillRect(i * 80, 0, 77, 720); }
  g.fillStyle = lin(0, 720, 0, 1080, [[0, '#24123f'], [1, '#0a0514']]); g.fillRect(0, 720, 1920, 360); g.strokeStyle = 'rgba(0,0,0,.5)'; g.lineWidth = 3; for (let i = -8; i < 26; i++) { g.beginPath(); g.moveTo(560 + i * 50, 720); g.lineTo(-700 + i * 190, 1080); g.stroke(); }
  // window
  g.fillStyle = '#2f1a5c'; g.fillRect(190, 170, 250, 310); G(330, 280, 150, 'rgba(255,190,230,0.8)', .8); g.strokeStyle = '#07040f'; g.lineWidth = 16; g.strokeRect(190, 170, 250, 310); g.lineWidth = 9; g.beginPath(); g.moveTo(315, 170); g.lineTo(315, 480); g.moveTo(190, 325); g.lineTo(440, 325); g.moveTo(190, 170); g.lineTo(300, 260); g.stroke();
  poly([[200, 480], [440, 480], [900, 900], [420, 900]], 'rgba(255,160,220,.10)');
  // fireplace
  const fx = 1180; for (let r = 0; r < 9; r++) for (let c = 0; c < 8; c++) { g.fillStyle = ['#3a1a3f', '#331640', '#43203f'][(r * 3 + c * 5) % 3]; g.fillRect(fx - 260 + c * 66 + (r % 2 ? 18 : 0), 300 + r * 47, 61, 42); } g.fillStyle = '#0b0618'; g.fillRect(fx - 300, 260, 640, 0); rr(fx - 300, 256, 640, 38, 6, '#241038'); rr(fx - 168, 420, 360, 306, 30, '#05030b');
  if (o.ember !== 0) G(fx + 10, 716, 150, 'rgba(255,110,60,0.55)', .25 + .1 * Math.sin(t * 6)); g.fillStyle = '#120822'; g.fillRect(fx - 190, 716, 410, 26);
  // chair + cobweb
  g.strokeStyle = '#0a0514'; g.lineWidth = 16; g.beginPath(); g.moveTo(700, 830); g.lineTo(716, 640); g.lineTo(730, 520); g.moveTo(716, 660); g.lineTo(840, 672); g.lineTo(850, 838); g.moveTo(726, 560); g.lineTo(800, 556); g.stroke();
  g.strokeStyle = 'rgba(220,200,255,.18)'; g.lineWidth = 2; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(1920, 0); g.lineTo(1920 - 260 * Math.cos(i * .3), 260 * Math.sin(i * .3)); g.stroke(); if (i) { g.beginPath(); g.arc(1920, 0, i * 42, Math.PI * .5, Math.PI); g.stroke(); } }
  // the book on the fireplace floor
  if (o.book !== 0 && !(o.bookAt != null && k < o.bookAt - .4)) { const a = .55 + .3 * Math.sin(t * 2), fy = o.bookAt == null ? 0 : -250 * (1 - Math.pow(cl((k - o.bookAt + .4) / .4), 2)); g.translate(0, fy); G(fx + 10, 694, 110, 'rgba(90,160,255,0.75)', a); g.save(); g.translate(fx + 10, 700); g.rotate(-.08); rr(-46, -14, 92, 22, 4, '#2d63d8'); g.fillStyle = '#e9f1ff'; g.fillRect(-42, 3, 84, 6); g.fillStyle = '#5f8cf0'; g.fillRect(-46, -14, 92, 5); g.restore(); g.translate(0, -fy); }
  dust(t, 60); const tx = o.torch ? o.torch[0] : fx + 10, ty = o.torch ? o.torch[1] : 620; torch(tx + Math.sin(t * .6) * 46, ty + Math.sin(t * .9) * 22, 700, .70);
};
S.book = (t, u, o, k) => {                    // the open book, pages filling with handwriting (scribble: we don't invent its text)
  g.fillStyle = '#0a0514'; g.fillRect(0, 0, 1920, 1080); g.save(); g.translate(1190, 510); g.rotate(-.03 + Math.sin(t * .3) * .006); g.scale(.94, .94); rr(-640, -350, 1280, 740, 18, '#1d3f94'); rr(-612, -332, 604, 700, 10, '#eadfca'); rr(8, -332, 604, 700, 10, '#e4d7be'); g.fillStyle = lin(-90, 0, 90, 0, [[0, 'rgba(60,30,20,0)'], [.5, 'rgba(60,30,20,.45)'], [1, 'rgba(60,30,20,0)']]); g.fillRect(-90, -332, 180, 700);
  const total = 22, shown = o.full ? total : total * cl(u / (o.write || 7)); g.strokeStyle = '#2a2350'; g.lineWidth = 3.4; g.lineCap = 'round';
  for (let i = 0; i < total; i++) { const f = cl(shown - i); if (f <= 0) break; const page = i < 11 ? 0 : 1, x0 = page ? 60 : -560, y = -262 + (i % 11) * 56, len = (420 + rnd(i) * 90) * f; g.beginPath(); for (let x = 0; x < len; x += 5) { const w = Math.sin(x * .19 + i * 2) * 7 * Math.sin(x * .061 + i) + Math.sin(x * .43 + i * 5) * 5; if (rnd(Math.floor(x / 62) + i * 13) > .84) { g.moveTo(x0 + x, y); continue; } x ? g.lineTo(x0 + x, y + w) : g.moveTo(x0, y); } g.stroke(); }
  G(-420, 230, 110, 'rgba(40,70,120,0.35)', .7); G(500, -240, 90, 'rgba(40,70,120,0.35)', .6); g.restore(); dust(t, 30); torch(1190 + Math.sin(t * .5) * 120, 460 + Math.sin(t * .37) * 60, 900, .74);
};
S.dock = (t, u, o, k) => {
  sky(t, 1420, 200); beam(1500, 470, t, .35, .8); island(1500, HZ + 4, 420, 26); tower(1500, HZ - 12, 160); smallHouse(330, HZ + 24, 1.7); island(300, HZ + 40, 1000, 46); sea(t, 1420, .7);
  poly([[250, 700], [480, 690], [1240, 850], [1130, 900]], '#0e0720'); g.strokeStyle = '#2b1748'; g.lineWidth = 3; for (let i = 0; i < 18; i++) { const f = i / 18; g.beginPath(); g.moveTo(250 + 880 * f, 700 + 200 * f); g.lineTo(480 + 760 * f, 690 + 160 * f); g.stroke(); } g.fillStyle = '#0b0518'; for (let i = 0; i < 6; i++) g.fillRect(300 + i * 160, 720 + i * 36, 16 + i * 2, 120);
  const bx = 1290, by = 800 + Math.sin(t * 1.3) * 7; g.save(); g.translate(bx, by); g.rotate(Math.sin(t * .9) * .015); g.fillStyle = '#07030f'; g.beginPath(); g.moveTo(-250, -20); g.quadraticCurveTo(-230, 60, -170, 66); g.lineTo(190, 66); g.quadraticCurveTo(290, 40, 330, -46); g.lineTo(-250, -20); g.fill(); g.strokeStyle = '#b06ae8'; g.lineWidth = 4; g.stroke(); poly([[-40, -30], [-10, -96], [90, -100], [130, -36]], '#0b0616'); poly([[-4, -84], [80, -88], [104, -48], [-20, -44]], 'rgba(120,220,255,.35)');
  if (o.gear !== 0) { G(-150, -46, 120, 'rgba(255,214,60,0.8)', .5 + .2 * Math.sin(t * 3)); for (const dx of [-176, -140]) { rr(dx, -96, 28, 74, 12, '#ffd21f'); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(dx + 18, -88, 7, 58); g.strokeStyle = '#fff1a8'; g.lineWidth = 3; g.strokeRect(dx + 8, -108, 12, 12); } } g.restore(); fog(t, o.fog || 0);
};
S.boat = (t, u, o, k) => {
  const at = o.fogAt == null ? 1e9 : o.fogAt, dead = o.dead || k >= (o.deadAt ?? at + .9), fa = o.dead ? 1 : ease((k - at - .2) / 4.2); sky(t, 1030, 300); beam(330, 520, t, .55, 1 - fa * .6); island(330, HZ + 6, 420, 30); tower(330, HZ - 14, 150); sea(t, 1030, dead ? .45 : 1.6); boat(t, dead); fog(t, fa);
  if (fa > 0) { g.globalAlpha = .25 * fa; g.fillStyle = '#04030b'; g.fillRect(-400, -400, 2720, 1880); g.globalAlpha = 1; } if (o.voices) for (let i = 0; i < 5; i++) { const f = (t * .35 + i / 5) % 1; g.globalAlpha = (1 - f) * .30; g.strokeStyle = '#c8fff6'; g.lineWidth = 3; g.beginPath(); g.ellipse(960, 640, 160 + f * 620, 60 + f * 220, 0, 0, 7); g.stroke(); } g.globalAlpha = 1;
};
S.under = (t, u, o, k) => {
  g.fillStyle = lin(0, 0, 0, 1080, [[0, '#0f4a5c'], [.4, '#082a44'], [1, '#03071a']]); g.fillRect(0, 0, 1920, 1080);
  for (let i = 0; i < 7; i++) { const x = 200 + i * 260 + Math.sin(t * .3 + i) * 60, w = 60 + 50 * rnd(i); poly([[x, -20], [x + w, -20], [x + w * 3 - 240, 900], [x - 340, 900]], `rgba(150,255,240,${.05 + .035 * Math.sin(t * .7 + i * 2)})`); }
  g.fillStyle = '#040a1c'; g.beginPath(); g.moveTo(0, 1080); for (let x = 0; x <= 1920; x += 40) g.lineTo(x, 880 + Math.sin(x * .006) * 30 + rnd(x) * 16); g.lineTo(1920, 1080); g.fill();
  // the wreck
  g.save(); g.translate(1230, 850); g.rotate(-.16); poly([[-330, 0], [-280, -130], [240, -150], [360, -60], [300, 40], [-260, 60]], '#061326'); g.strokeStyle = 'rgba(110,220,230,.35)'; g.lineWidth = 3; g.stroke(); for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-230 + i * 88, -134); g.lineTo(-210 + i * 88, 40); g.stroke(); } poly([[-60, -146], [-30, -330], [-10, -330], [-6, -148]], '#061326'); g.restore();
  for (let i = 0; i < 14; i++) { const x = 60 + rnd(i) * 1800, h = 90 + rnd(i + 4) * 130; g.strokeStyle = '#06263a'; g.lineWidth = 9; g.beginPath(); g.moveTo(x, 940); g.quadraticCurveTo(x + Math.sin(t + i) * 24, 940 - h * .6, x + Math.sin(t * .9 + i) * 46, 940 - h); g.stroke(); }
  if (o.knife) { const a = ease((k - (o.knifeAt || 0)) / 1.2); G(1390, 812, 210, 'rgba(255,31,142,0.75)', a * (.6 + .3 * Math.sin(t * 3))); knife(1390, 812, .42, a, -.9); }
  if (o.detector) { const f = cl((k - (o.detectorAt || 1)) / (o.detectorDur || 6)), on = Math.sin(t * (4 + 14 * f)) > 0, c = f >= 1 ? '54,220,120' : '255,60,70'; rr(1480, 420, 380, 150, 24, 'rgba(4,10,24,.82)'); g.strokeStyle = `rgba(${c},.9)`; g.lineWidth = 5; g.stroke(); T('METAL DETECTOR', 1530, 468, 30, '#fff'); if (f >= 1 || on) G(1578, 522, 60, `rgba(${c},0.95)`, 1); g.fillStyle = `rgb(${c})`; g.beginPath(); g.arc(1578, 522, 17, 0, 7); g.fill(); T(f >= 1 ? 'SWIM THIS WAY' : 'KEEP TURNING', 1614, 536, 36, `rgb(${c})`); }
  if (o.diver !== 0) { const dx = (o.up ? 860 : 830) + Math.min(u, 13) * 14, dy = (o.up ? 600 - Math.min(u, 13) * 44 : 330 + Math.min(u, 13) * 22) + Math.sin(t * 1.4) * 14;   // up: swimming back to the surface
     G(dx + 120, dy + 40, 260, 'rgba(190,255,250,0.5)', .5); g.save(); g.translate(dx, dy); g.rotate(o.up ? -.75 : .45); rr(-70, -22, 150, 44, 22, '#020612'); rr(-40, -44, 84, 26, 12, '#0c4d55'); g.beginPath(); g.arc(100, 0, 25, 0, 7); g.fillStyle = '#020612'; g.fill(); g.strokeStyle = '#020612'; g.lineWidth = 18; g.lineCap = 'round'; const f = Math.sin(t * 4) * 16; g.beginPath(); g.moveTo(-66, -8); g.lineTo(-150, -8 + f); g.lineTo(-210, -10 + f * 1.8); g.moveTo(-66, 10); g.lineTo(-150, 12 - f); g.lineTo(-210, 14 - f * 1.8); g.moveTo(40, 14); g.lineTo(96, 48); g.stroke(); g.restore(); for (let i = 0; i < 18; i++) { const f2 = (t * .45 + i / 18) % 1; g.globalAlpha = (1 - f2) * .6; g.strokeStyle = '#c9fffa'; g.lineWidth = 2; g.beginPath(); g.arc(dx + 118 + Math.sin(i * 3 + t * 2) * 20, dy - f2 * 380, 3 + rnd(i) * 8, 0, 7); g.stroke(); } g.globalAlpha = 1; }
  dust(t, 90, '#aefcf2', .55);
};
function knife(x, y, s, al, rot = 0) {
  if (al <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.globalAlpha = al; g.beginPath(); g.moveTo(-26, 0); g.quadraticCurveTo(-34, -210, 0, -380); g.quadraticCurveTo(40, -200, 28, 0); g.closePath(); g.fillStyle = lin(-30, 0, 34, 0, [[0, '#6e7fa8'], [.45, '#eef6ff'], [.55, '#9fb0d6'], [1, '#4a5680']]); g.fill();
  rr(-78, 0, 156, 26, 12, '#c9a24a'); rr(-20, 26, 40, 150, 14, '#3b1626'); g.strokeStyle = '#7c3350'; g.lineWidth = 6; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-19, 44 + i * 23); g.lineTo(19, 34 + i * 23); g.stroke(); } g.beginPath(); g.arc(0, 192, 24, 0, 7); g.fillStyle = '#c9a24a'; g.fill(); g.restore(); g.globalAlpha = 1;
}
S.knife = (t, u, o, k) => { g.fillStyle = lin(0, 0, 0, 1080, [[0, '#1a0a35'], [1, '#05030c']]); g.fillRect(0, 0, 1920, 1080); G(1000, 520, 560, 'rgba(255,31,142,0.45)', .75 + .2 * Math.sin(t * 2)); for (let i = 0; i < 14; i++) { g.save(); g.translate(1000, 520); g.rotate(i / 14 * TAU + t * .05); poly([[0, -6], [900, -40], [900, 40], [0, 6]], 'rgba(255,120,190,.05)'); g.restore(); } knife(1000, 610, 1.15, ease(u / .8), Math.sin(t * .5) * .10 + .35); dust(t, 70); };
S.phone = (t, u, o, k) => {                   // our own phone drawing: the clock is top left
  sky(t, 1560, 230); sea(t, 1560); const x = 1010, y = 470; g.save(); g.translate(x, y + Math.sin(t * .8) * 5); G(0, 0, 520, 'rgba(0,229,210,0.35)', .8); rr(-232, -420, 464, 900, 60, '#05030b'); g.strokeStyle = '#4a2a7a'; g.lineWidth = 6; g.stroke(); g.save(); g.beginPath(); g.roundRect(-208, -396, 416, 852, 44); g.clip(); g.fillStyle = lin(0, -396, 0, 456, [[0, '#3a0f66'], [.6, '#a81a78'], [1, '#ff7b54']]); g.fillRect(-208, -396, 416, 852);
  const cols = ['#00E5D2', '#FF1F8E', '#ffd166', '#8c5bff', '#36c275', '#ff7b54']; for (let i = 0; i < 12; i++) rr(-172 + (i % 3) * 122, -200 + Math.floor(i / 3) * 128, 92, 92, 22, cols[(i * 5) % 6] + 'cc'); g.restore(); const pu = .5 + .5 * Math.sin(t * 5); const pc = PLAN.clock, [ph, pm, pa] = fmt12(pc.m0 + Math.floor((t - pc.t0) / pc.sec)); T(t >= pc.t0 ? `${ph}:${pm} ${pa}` : (o.time || '12:00 AM'), -176, -334, 46, '#fff', 'left', 'Mont', 800); g.strokeStyle = PINK; g.lineWidth = 7 + 3 * pu; g.beginPath(); g.roundRect(-192, -384, 262, 72, 18); g.stroke(); g.restore();
  g.strokeStyle = PINK; g.lineWidth = 8; g.lineCap = 'round'; const ax = 760 - 14 * pu; g.beginPath(); g.moveTo(ax - 170, 118); g.lineTo(ax, 118); g.moveTo(ax - 34, 92); g.lineTo(ax, 118); g.lineTo(ax - 34, 144); g.stroke();
};
S.map = (t, u, o, k) => {                     // Rockstar's official map, flying in on the pin
  const im = IMG[o.img || 'map']; if (!im) return; const f = ease(u / (o.fly || 5)), z0 = o.z0 || 1, z1 = o.z1 || 2.1, z = (z0 + (z1 - z0) * f) * (1 + .004 * u), s = Math.max(1920 / im.width, 1080 / im.height) * z, px = (o.pin ? o.pin[0] : .5), py = (o.pin ? o.pin[1] : .5), fp = (o.near || 0) + (1 - (o.near || 0)) * f, cx = cl(im.width * (.5 + (px - .5) * fp), 960 / s, im.width - 960 / s), cy = cl(im.height * (.5 + (py - .5) * fp), 540 / s, im.height - 540 / s);
  g.drawImage(im, cx - 960 / s, cy - 540 / s, 1920 / s, 1080 / s, 0, 0, 1920, 1080); g.fillStyle = 'rgba(26,8,58,.34)'; g.fillRect(0, 0, 1920, 1080); g.fillStyle = lin(0, 0, 0, 1080, [[0, 'rgba(7,4,15,.55)'], [.35, 'rgba(7,4,15,0)'], [.7, 'rgba(7,4,15,0)'], [1, 'rgba(7,4,15,.8)']]); g.fillRect(0, 0, 1920, 1080);
  for (const [i, p] of (o.pins || [{ at: [px, py], label: o.label }]).entries()) { const x = (im.width * p.at[0] - cx) * s + 960, y = (im.height * p.at[1] - cy) * s + 540, a = ease((k - (o.itemsAt ? (o.itemsAt[i] ?? 0) - .1 : .5 + i * (p.gap || .8))) / .5); if (a <= 0) continue;   // itemsAt = a pin comes when its name is said
    if (p.area) {                              // a stretch of the map, not a spot: a soft glowing oval instead of a pin
      const w = p.area[0] * im.width * s, h = p.area[1] * im.width * s, v = .5 + .5 * Math.sin(t * 3); g.globalAlpha = a; g.fillStyle = `rgba(255,31,142,${.24 + .14 * v})`; g.beginPath(); g.ellipse(x, y, w, h, 0, 0, 7); g.fill(); g.strokeStyle = PINK; g.lineWidth = 7; g.setLineDash([26, 16]); g.lineDashOffset = -t * 40; g.stroke(); g.setLineDash([]);
      if (p.label) { g.font = '400 46px Anton'; const lw = g.measureText(p.label).width + 44, lx = p.left ? x - w - 16 - lw : x + w + 16, ly = y + (p.dy || 0); rr(lx, ly - 35, lw, 70, 14, 'rgba(8,4,18,.86)'); T(p.label, lx + 22, ly + 17, 46, '#fff'); } g.globalAlpha = 1; continue; }
    for (let q = 0; q < 2; q++) { const h = (t * .6 + q / 2) % 1; g.globalAlpha = a * (1 - h); g.strokeStyle = PINK; g.lineWidth = 7; g.beginPath(); g.arc(x, y, 30 + h * 80, 0, 7); g.stroke(); } g.globalAlpha = a; g.fillStyle = PINK; g.beginPath(); g.arc(x, y - 58, 34, 0, 7); g.fill(); poly([[x - 26, y - 40], [x + 26, y - 40], [x, y]], PINK); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y - 58, 14, 0, 7); g.fill(); if (p.label) { const sz = 46; g.font = `400 ${sz}px Anton`; const w = g.measureText(p.label).width + 44, lx = p.left ? x - 60 - w : x + 56; rr(lx, y - 96, w, 70, 14, 'rgba(8,4,18,.86)'); T(p.label, lx + 22, y - 44, sz, '#fff'); } g.globalAlpha = 1; }
};
S.photo = (t, u, o, k) => { const im = IMG[o.img]; if (!im) return; const s = Math.max(1920 / im.width, 1080 / im.height) * (1.03 + .012 * u), dx = (o.fx ?? .5), dy = (o.fy ?? .5); g.drawImage(im, 960 - im.width * s * dx - (0.5 - dx) * 1920, 540 - im.height * s * dy - (0.5 - dy) * 1080, im.width * s, im.height * s); g.fillStyle = `rgba(10,4,24,${o.dim ?? .42})`; g.fillRect(0, 0, 1920, 1080); g.fillStyle = lin(0, 0, 0, 1080, [[0, 'rgba(7,4,15,.6)'], [.35, 'rgba(7,4,15,0)'], [.65, 'rgba(7,4,15,0)'], [1, 'rgba(7,4,15,.85)']]); g.fillRect(0, 0, 1920, 1080); };
S.night = (t, u, o, k) => {                   // the whole night as one line, moon travelling along it
  sky(t, 0, 0, 0); city(t, HZ + 30, 5, .55, 200); sea(t, 960, .8); const it = o.items && o.items.map((name, i) => ({ name, at: (o.itemsAt || [])[i] ?? -9 })), st = it || PLAN.steps, x0 = 250, x1 = 1670, y = 560, n = st.length, f = o.to == null ? 1 : o.to; g.strokeStyle = 'rgba(255,255,255,.25)'; g.lineWidth = 8; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); let p = ease(u / (o.dur || 6)) * f; if (it) { p = 0; for (let i = 1; i < n; i++) p = i === 1 || k >= it[i - 1].at ? ((i - 1) + ease((k - it[i - 1].at) / Math.max(.1, it[i].at - it[i - 1].at))) / (n - 1) : p; } g.strokeStyle = CY; g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + (x1 - x0) * p, y); g.stroke();
  const mx = x0 + (x1 - x0) * p, my = y - 90 - 210 * Math.sin(Math.PI * cl(p)); G(mx, my, 200, 'rgba(255,120,200,0.45)'); g.fillStyle = '#ffe3f3'; g.beginPath(); g.arc(mx, my, 42, 0, 7); g.fill();
  st.forEach((s, i) => { const x = x0 + (x1 - x0) * (n > 1 ? i / (n - 1) : 0), a = it ? ease((k - s.at + .15) / .3) : ease((p * (n - 1) - i + .35) / .35); if (a <= 0) return; g.globalAlpha = a; g.fillStyle = PINK; g.beginPath(); g.arc(x, y, 20, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); if (s.time) T(s.time, x, y + 92, fit(s.time, 62, 330), CY, 'center'); T(s.name.toUpperCase(), x, y + (it ? 100 : 156), fit(s.name.toUpperCase(), 48, Math.min(330, (x1 - x0) / Math.max(1, n - 1) - 26)), '#fff', 'center'); g.globalAlpha = 1; });
};
S.title = (t, u, o, k) => { S[o.bg || 'lighthouse'](t, u, o.bg ? (o.bgOpts || {}) : { ghosts: 0, moon: [1480, 220] }, k); g.fillStyle = 'rgba(7,4,15,.45)'; g.fillRect(0, 0, 1920, 1080); const a = ease(u / .5); g.globalAlpha = a; T('ONE NIGHT IN LEONIDA', 960, 440, 170, '#fff', 'center'); T(o.line || `NIGHT ${PLAN.night}`, 960, 560, fit(o.line || `NIGHT ${PLAN.night}`, 92, 1600), PINK, 'center'); if (o.small) T(o.small, 960, 640, 44, CY, 'center', 'Mont', 700); g.globalAlpha = 1; };
S.climb = (t, u, o, k) => {                   // up the outside of the tower: striped wall, stairs winding round it, a flashlight going up
  sky(t, 1610, 230); for (let i = 0; i < 26; i++) { const y = 1010 + rnd(i) * 70, x = (rnd(i + 3) * 1920 + t * 9 * (1 + rnd(i))) % 1920; g.fillStyle = 'rgba(150,200,255,.10)'; g.fillRect(x, y, 60 + 90 * rnd(i + 7), 3); }
  const cx = 1040, W = y => 290 + y * .085, up = o.down ? Math.max(0, (o.from ?? 760) - u * 34) : (o.from || 0) + u * 22, off = up % 440, L = lin(cx - 380, 0, cx + 380, 0, [[0, '#0a0614'], [.42, '#2c1d49'], [.62, '#1a1030'], [1, '#07040f']]);
  g.save(); poly([[cx - W(0), 0], [cx + W(0), 0], [cx + W(1080), 1080], [cx - W(1080), 1080]], L); g.beginPath(); g.moveTo(cx - W(0), 0); g.lineTo(cx + W(0), 0); g.lineTo(cx + W(1080), 1080); g.lineTo(cx - W(1080), 1080); g.clip();
  for (let i = -1; i < 4; i++) { const y = i * 440 + off; g.fillStyle = lin(cx - 380, 0, cx + 380, 0, [[0, 'rgba(120,108,160,.30)'], [.42, 'rgba(226,216,246,.62)'], [.62, 'rgba(170,158,206,.45)'], [1, 'rgba(70,60,104,.28)']]); g.beginPath(); g.ellipse(cx, y, 420, 46, 0, 0, Math.PI); g.lineTo(cx - 420, y + 220); g.ellipse(cx, y + 220, 420, 46, 0, Math.PI, 0, true); g.lineTo(cx + 420, y); g.fill(); }
  g.fillStyle = 'rgba(5,2,12,.8)'; for (let i = -1; i < 2; i++) { const y = i * 880 + up % 880 + 300; rr(cx - 30, y, 60, 104, 28, 'rgba(5,2,12,.85)'); } g.restore();
  const P = n => { const a = (n - 34) * .035 - 1.25, y = 1180 - n * 17 + up; return [cx + Math.sin(a) * (W(y) - 24), y, Math.cos(a)]; }, n0 = Math.floor((up + 40) / 17);
  for (let n = n0; n < n0 + 76; n++) { const [x, y, z] = P(n), q = P(n + 1); if (z < .06) continue; const f = .45 + .55 * z; g.globalAlpha = cl((z - .06) / .24); g.fillStyle = `rgba(${Math.round(24 + 46 * f)},${Math.round(12 + 24 * f)},${Math.round(44 + 60 * f)},1)`; g.fillRect(x - 40 * f, y, 80 * f, 12); g.fillStyle = 'rgba(4,2,10,.55)'; g.fillRect(x - 40 * f, y + 12, 80 * f, 8); if (n % 2 === 0 && z > .04) { g.strokeStyle = `rgba(255,31,142,${.25 + .45 * f})`; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - 74); g.stroke(); } if (q[2] > .04 && z > .04) { g.strokeStyle = `rgba(255,31,142,${.35 + .5 * f})`; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y - 74); g.lineTo(q[0], q[1] - 74); g.stroke(); } } g.globalAlpha = 1;
  const h = (540 + up) / 17, m = P(h); if (m[2] > .02) { const bx = m[0], by = m[1] - Math.abs(Math.sin(t * 6)) * 7; g.fillStyle = lin(bx, by, bx + (o.down ? -230 : 80), by + (o.down ? 270 : -460), [[0, 'rgba(255,240,205,.50)'], [1, 'rgba(255,240,205,0)']]); g.beginPath(); g.moveTo(bx + 14, by - 70); if (o.down) { g.lineTo(bx - 330, by + 210); g.lineTo(bx - 130, by + 330); } else { g.lineTo(bx - 40, by - 520); g.lineTo(bx + 270, by - 470); } g.fill(); man(bx, by, 1.45, 1, '#05020b'); G(bx + 18, by - 70, 70, 'rgba(255,240,205,0.85)', .9); }
  fog(t, .07);
};
S.oldphoto = (t, u, o, k) => {                // the photo on the ground, turned over (names only as the script quotes them)
  g.fillStyle = '#100a1e'; g.fillRect(0, 0, 1920, 1080); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${90 + 60 * rnd(i)},${70 + 40 * rnd(i)},${120 + 50 * rnd(i)},.10)`; g.beginPath(); g.ellipse(rnd(i + 2) * 1920, rnd(i + 5) * 1080, 60 + 140 * rnd(i + 8), 30 + 60 * rnd(i + 9), rnd(i) * 3, 0, 7); g.fill(); }
  const flip = o.back ? cl((k - (o.flipAt ?? .6)) / .9) : 0, c = Math.cos(flip * Math.PI), back = c < 0; g.save(); g.translate(1110, 480); g.rotate(-.06 + Math.sin(t * .4) * .008); g.scale(Math.max(.02, Math.abs(c)), 1); rr(-430, -300, 860, 620, 8, back ? '#d9c9a4' : '#e6dcc4');
  if (!back) { g.fillStyle = lin(0, -262, 0, 220, [[0, '#8d7f66'], [1, '#4c4132']]); g.fillRect(-392, -262, 784, 500); g.save(); g.beginPath(); g.rect(-392, -262, 784, 500); g.clip(); poly([[-392, 238], [-392, 130], [392, 96], [392, 238]], '#3a3126'); g.save(); g.translate(230, 130); g.scale(.95, .95); g.fillStyle = '#2b2419'; g.beginPath(); g.moveTo(-34, 0); g.lineTo(-20, -290); g.lineTo(20, -290); g.lineTo(34, 0); g.fill(); g.fillRect(-28, -330, 56, 44); g.restore(); man(-170, 190, 2.1, 1, '#2b2419'); man(-20, 196, 2.05, 1, '#332a1e'); for (const x of [-170, -20]) { g.fillStyle = '#1f1912'; g.fillRect(x - 34, -2, 68, 14); rr(x - 24, -24, 48, 26, 6, '#1f1912'); } G(-95, 20, 300, 'rgba(255,240,200,0.20)', 1); g.restore(); g.strokeStyle = 'rgba(80,60,40,.35)'; g.lineWidth = 2; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(-430 + rnd(i) * 860, -300); g.lineTo(-430 + rnd(i + 3) * 860, 320); g.stroke(); } }
  else { g.scale(-1, 1); g.scale(-1, 1); G(-260, 200, 170, 'rgba(120,80,40,0.30)', 1); G(300, -180, 140, 'rgba(120,80,40,0.25)', 1); const a = ease((k - (o.flipAt ?? .6) - .9) / .8); g.globalAlpha = a; if (o.scribble) { g.strokeStyle = 'rgba(60,44,85,.85)'; g.lineWidth = 6; g.lineCap = 'round'; for (let r = 0; r < 3; r++) { g.beginPath(); for (let i = 0; i <= 60 - r * 14; i++) { const x = -300 + i * 10, y = -110 + r * 104 + Math.sin(i * 1.9 + r) * 17 * rnd(i + r * 7) + Math.sin(i * .7) * 9; i % 9 === 8 ? g.moveTo(x + 12, y) : (i ? g.lineTo(x, y) : g.moveTo(x, y)); } g.stroke(); } } (o.lines || []).forEach((q, i) => { g.save(); g.translate(0, -120 + i * 120); g.rotate(-.02); T(q, 0, 0, fit(q, 74, 760, 'Mont', 600), '#3c2c55', 'center', 'Mont', 600); g.restore(); }); g.globalAlpha = 1; }
  g.restore(); dust(t, 30); torch(1110 + Math.sin(t * .5) * 60, 480 + Math.sin(t * .8) * 30, 860, .74);
};
S.houseout = (t, u, o, k) => {                // the abandoned house from outside, the lighthouse turning behind it
  sky(t, 760, 190); beam(1610, 330, t, .8, .9); tower(1610, HZ + 10, 330); sea(t, 760, .6); g.fillStyle = '#080410'; g.beginPath(); g.moveTo(0, 1080); g.lineTo(0, 760); g.quadraticCurveTo(500, 690, 1100, 716); g.quadraticCurveTo(1600, 730, 1920, 800); g.lineTo(1920, 1080); g.fill();
  smallHouse(1120, 742, 3.1); g.fillStyle = '#120822'; for (let i = 0; i < 5; i++) g.fillRect(1064 - i * 9, 742 + i * 17, 112 + i * 18, 14); palm(330, 790, 300, 60, '#07030d'); palm(440, 800, 220, -40, '#07030d'); for (let i = 0; i < 60; i++) { const x = rnd(i) * 1920, y = 770 + rnd(i + 2) * 60; g.strokeStyle = '#0d0719'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.sin(t * 1.2 + i) * 8, y - 26 - 20 * rnd(i + 3)); g.stroke(); }
  if (o.door) { const f = ease((k - (o.doorAt || 1)) / .25); g.fillStyle = '#05020b'; g.fillRect(1077, 568, 87, 174); g.save(); g.translate(1077, 742); g.transform(1 - .55 * f, .18 * f, 0, 1, 0, 0); g.fillStyle = '#2b1748'; g.fillRect(0, -174, 87, 174); g.strokeStyle = '#4a2a7a'; g.lineWidth = 4; g.strokeRect(10, -160, 66, 60); g.strokeRect(10, -86, 66, 70); g.restore(); if (f > 0) G(1120, 660, 140, 'rgba(255,220,180,0.4)', (1 - cl((k - (o.doorAt || 1)) / 1.2)) * .8); }
  const tx = 1120 + Math.sin(t * .5) * 180; g.fillStyle = lin(700, 1000, tx, 640, [[0, 'rgba(255,240,210,.22)'], [1, 'rgba(255,240,210,0)']]); if (o.light) { g.beginPath(); g.moveTo(690, 1080); g.lineTo(tx - 150, 560); g.lineTo(tx + 170, 640); g.lineTo(730, 1080); g.fill(); } fog(t, .10);
};
S.chart = (t, u, o, k) => {                   // our own top-down sketch: which side of the island, and how far out (not to scale)
  g.fillStyle = lin(0, 0, 1920, 0, [[0, '#0d3a4c'], [.5, '#0a2140'], [1, '#050a20']]); g.fillRect(0, 0, 1920, 1080); g.strokeStyle = 'rgba(150,230,255,.07)'; g.lineWidth = 2; for (let i = 0; i < 25; i++) { g.beginPath(); g.moveTo(i * 80, 0); g.lineTo(i * 80, 1080); g.moveTo(0, i * 80); g.lineTo(1920, i * 80); g.stroke(); }
  g.translate(270, 130);
  for (let q = 0; q < 4; q++) { g.strokeStyle = `rgba(150,230,255,${.16 - q * .03})`; g.beginPath(); g.ellipse(760, 640, 210 + q * 70 + Math.sin(t + q) * 5, 560 + q * 66, .08, 0, 7); g.stroke(); }
  g.save(); g.translate(760, 640); g.rotate(.08); g.fillStyle = '#caa978'; g.beginPath(); g.ellipse(0, 0, 178, 520, 0, 0, 7); g.fill(); g.fillStyle = '#1f5b4a'; g.beginPath(); g.ellipse(-20, 20, 138, 470, 0, 0, 7); g.fill(); for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(8,40,34,.6)'; g.beginPath(); g.arc(-110 + rnd(i) * 180, -380 + rnd(i + 4) * 800, 10 + 12 * rnd(i + 6), 0, 7); g.fill(); } g.restore();
  g.fillStyle = '#caa978'; g.beginPath(); g.ellipse(470, 190, 92, 62, -.3, 0, 7); g.fill(); g.fillStyle = '#1f5b4a'; g.beginPath(); g.ellipse(466, 190, 66, 42, -.3, 0, 7); g.fill();
  const mark = (x, y, s, al, dx, dy, a) => { if (a <= 0) return; g.globalAlpha = a; g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 15, 0, 7); g.fill(); g.fillStyle = PINK; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.font = '400 42px Anton'; const w = g.measureText(s).width + 32, lx = al === 'right' ? x + dx - w : x + dx; rr(lx, y + dy - 44, w, 60, 12, 'rgba(8,4,18,.82)'); T(s, lx + 16, y + dy, 42, '#fff'); g.globalAlpha = 1; };
  const sh = o.show || 4; mark(800, 250, 'LIGHTHOUSE', 'left', 26, -26, 1); if (sh >= 2) mark(470, 190, 'OLD HOUSE', 'left', -110, 122, ease(o.show === 2 ? (k - .4) / .4 : 1)); const path = o.route ? ease((k - (o.routeAt || .5)) / (o.routeDur || 7)) : 0;
  if (sh >= 3) { const P = [[530, 170], [610, 100], [800, 74], [1010, 130], [1130, 250], [1290, 250]], at = f => { const n = (P.length - 1) * f, i = Math.min(P.length - 2, Math.floor(n)), r = n - i; return [P[i][0] + (P[i + 1][0] - P[i][0]) * r, P[i][1] + (P[i + 1][1] - P[i][1]) * r]; }; g.strokeStyle = CY; g.lineWidth = 9; g.setLineDash([22, 16]); g.beginPath(); for (let i = 0; i <= 60; i++) { const f = i / 60; if (f > path && path < 1) break; const [x, y] = at(f); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.setLineDash([]); const [bx, by] = at(path); G(bx, by, 70, 'rgba(0,229,210,0.8)', .8); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(bx, by, 24, 13, 0, 0, 7); g.fill(); }
  if (o.stop) { const a = ease((k - (o.stopAt || 1)) / .6); for (let q = 0; q < 3; q++) { const f = (t * .5 + q / 3) % 1; g.globalAlpha = a * (1 - f); g.strokeStyle = PINK; g.lineWidth = 7; g.beginPath(); g.arc(1290, 250, 40 + f * 100, 0, 7); g.stroke(); } g.globalAlpha = a * .8; G(1290, 250, 170, 'rgba(200,210,240,0.5)', a); g.globalAlpha = a; g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); g.moveTo(958, 330); g.lineTo(1280, 330); g.moveTo(958, 312); g.lineTo(958, 348); g.moveTo(1280, 312); g.lineTo(1280, 348); g.stroke(); T(o.stop, 1119, 396, 52, '#fff', 'center'); g.globalAlpha = 1; }
  g.translate(-270, -130); if (o.north === 0) return; T('N', 1830, 190, 60, '#fff', 'center'); poly([[1830, 70], [1808, 126], [1830, 114], [1852, 126]], PINK); T('SKETCH, NOT TO SCALE', 1868, 240, 24, 'rgba(255,255,255,.7)', 'right', 'Mont', 700);
};
