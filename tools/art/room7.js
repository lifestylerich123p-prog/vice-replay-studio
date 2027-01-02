// Three searched-for places and items of GTA 6 (Dec 31): gold teeth, a car wash, a big fishing lure. Our own flat neon drawings.
// Subject between y 590 and 1250, like room5.js and room6.js.
'use strict';
{
const bg = (a, b, hue) => { g.fillStyle = lin(0, 0, 0, 1920, [[0, a], [.5, b], [.68, '#120a2c'], [1, '#05030c']]); g.fillRect(0, 0, 1080, 1920); G(540, 900, 720, hue, 1); };
const neon = (c, w = 9) => { g.save(); g.shadowColor = c; g.shadowBlur = 40; g.strokeStyle = c; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.stroke(); g.restore(); };
const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const teeth = () => {
  bg('#2a0f4a', '#7a1f6e', 'rgba(255,31,142,.4)');
  const lips = () => { g.beginPath(); g.moveTo(130, 900); g.bezierCurveTo(300, 640, 450, 640, 540, 720); g.bezierCurveTo(630, 640, 780, 640, 950, 900); g.bezierCurveTo(800, 1230, 280, 1230, 130, 900); g.closePath(); };
  lips(); g.fillStyle = lin(0, 640, 0, 1230, [[0, '#ff4fa3'], [1, '#a3125f']]); g.fill(); neon('#FF1F8E', 10);
  g.beginPath(); g.moveTo(235, 900); g.bezierCurveTo(380, 760, 700, 760, 845, 900); g.bezierCurveTo(720, 1090, 360, 1090, 235, 900); g.closePath(); g.save(); g.clip(); g.fillStyle = '#14051c'; g.fillRect(200, 700, 700, 420);
  for (let i = 0; i < 8; i++) { const x = 252 + i * 72, m = Math.abs(i - 3.5), gold = lin(0, 780, 0, 960, [[0, '#fff3b0'], [.45, '#ffc83d'], [1, '#b87400']]);
    rr(x, 770, 66, 170 - m * 12, 18); g.fillStyle = gold; g.fill(); g.strokeStyle = '#7a4a00'; g.lineWidth = 4; g.stroke(); rr(x + 12, 800, 12, 80 - m * 8, 6); g.fillStyle = 'rgba(255,255,255,.65)'; g.fill();
    rr(x + 4, 985 - m * 8, 58, 120, 16); g.fillStyle = '#f4ecff'; g.fill(); }
  g.restore();
  for (const [x, y, s] of [[330, 700, 34], [770, 760, 46], [560, 640, 26]]) { g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? s * .22 : s, a = i * Math.PI / 4; g[i ? 'lineTo' : 'moveTo'](x + r * Math.cos(a), y + r * Math.sin(a)); } g.closePath(); g.fillStyle = '#fff'; g.fill(); }
};
const wash = () => {
  bg('#0b1b4a', '#0f5d86', 'rgba(0,229,210,.35)');
  g.fillStyle = '#0a0a24'; rr(110, 600, 860, 650, 40); g.fill(); neon('#00E5D2', 10);
  g.fillStyle = lin(0, 660, 0, 1250, [[0, '#123a63'], [1, '#081428']]); rr(190, 690, 700, 560, 26); g.fill();
  for (const x of [215, 765]) for (let i = 0; i < 9; i++) { rr(x, 700 + i * 60, 100, 40, 20); g.fillStyle = i % 2 ? '#FF1F8E' : '#ff7fbd'; g.fill(); }
  g.fillStyle = '#ffd34d'; g.beginPath(); g.moveTo(355, 1150); g.lineTo(355, 1040); g.quadraticCurveTo(365, 1000, 410, 990); g.lineTo(455, 890); g.quadraticCurveTo(540, 862, 625, 890); g.lineTo(670, 990); g.quadraticCurveTo(715, 1000, 725, 1040); g.lineTo(725, 1150); g.closePath(); g.fill();
  g.fillStyle = '#10224a'; g.beginPath(); g.moveTo(448, 985); g.lineTo(480, 912); g.quadraticCurveTo(540, 895, 600, 912); g.lineTo(632, 985); g.closePath(); g.fill();
  g.fillStyle = '#1b1020'; rr(440, 1070, 200, 50, 16); g.fill(); for (const x of [372, 520 + 130]) { rr(x, 1150, 60, 55, 14); g.fill(); }
  for (const x of [398, 682]) { G(x, 1050, 110, 'rgba(255,255,220,.8)', 1); g.fillStyle = '#fffbe0'; g.beginPath(); g.arc(x, 1050, 24, 0, 7); g.fill(); }
  for (let i = 0; i < 26; i++) { const x = 340 + (i * 97) % 400, y = 730 + (i * 53) % 180; g.strokeStyle = 'rgba(160,240,255,.8)'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 6, y + 34); g.stroke(); }
  for (let i = 0; i < 22; i++) { const x = 330 + (i * 71) % 430, y = 1185 + (i * 37) % 60, r = 16 + (i * 13) % 26; g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
};
const lure = () => {
  bg('#062a4a', '#0a6f8f', 'rgba(0,229,210,.35)');
  for (let i = 0; i < 6; i++) { g.strokeStyle = 'rgba(180,250,255,.22)'; g.lineWidth = 5; g.beginPath(); for (let x = -20; x <= 1100; x += 20) g[x < 0 ? 'moveTo' : 'lineTo'](x, 640 + i * 105 + 12 * Math.sin(x / 70 + i)); g.stroke(); }
  g.strokeStyle = '#e8fbff'; g.lineWidth = 5; g.beginPath(); g.moveTo(1000, 560); g.quadraticCurveTo(930, 760, 862, 862); g.stroke();
  const hook = x => { g.beginPath(); g.moveTo(x, 985); g.lineTo(x, 1085); g.bezierCurveTo(x, 1180, x - 110, 1180, x - 100, 1085); g.lineTo(x - 72, 1112); neon('#e9f4ff', 11); g.beginPath(); g.moveTo(x, 1085); g.bezierCurveTo(x, 1180, x + 110, 1180, x + 100, 1085); g.lineTo(x + 72, 1112); neon('#e9f4ff', 11); };
  hook(420); hook(690);
  g.beginPath(); g.moveTo(250, 900); g.lineTo(130, 800); g.quadraticCurveTo(170, 900, 130, 1005); g.closePath(); g.fillStyle = '#FF1F8E'; g.fill();
  g.beginPath(); g.moveTo(230, 900); g.bezierCurveTo(330, 740, 720, 720, 870, 880); g.bezierCurveTo(740, 1060, 340, 1050, 230, 900); g.closePath(); g.fillStyle = lin(0, 750, 0, 1040, [[0, '#ff4fa3'], [.5, '#ffd34d'], [1, '#fff6d8']]); g.fill(); neon('#00E5D2', 9);
  for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(350 + i * 75, 812 - (i > 1 ? 14 : 0)); g.quadraticCurveTo(385 + i * 75, 880, 350 + i * 75, 950); g.strokeStyle = 'rgba(70,10,60,.45)'; g.lineWidth = 13; g.lineCap = 'round'; g.stroke(); }
  g.fillStyle = '#fff'; g.beginPath(); g.arc(775, 868, 38, 0, 7); g.fill(); g.fillStyle = '#0a0612'; g.beginPath(); g.arc(783, 868, 19, 0, 7); g.fill();
  g.strokeStyle = '#e8fbff'; g.lineWidth = 9; g.beginPath(); g.arc(872, 872, 15, 0, 7); g.stroke();
};
A.find7 = o => { g.save(); ({ teeth, wash, lure })[o.m](); g.restore(); };
// Jan 1 2027: PS5 storage as a box drawn to scale (2 px = 1 GB): two installed games (50 each) under 250 GB of free space.
A.fit = o => {
  const X = 250, W = 580, TOP = 590, H = 700, m = o.m || 'hook', red = m === 'short';
  bg('#150b3f', '#2b1470', red ? 'rgba(255,31,142,.4)' : 'rgba(0,229,210,.3)');
  g.save(); g.translate(540, 682); g.scale(.7, .7); g.translate(-540, -TOP);        // clear of the headline above and the captions below
  const num = (t, x, y, px, c) => { g.font = px + 'px Anton'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c; g.fillText(t, x, y); };
  const pad = (x, y, k, c) => { g.save(); g.translate(x, y); g.scale(k, k); g.beginPath(); g.moveTo(-46, -26); g.quadraticCurveTo(0, -40, 46, -26); g.quadraticCurveTo(72, 34, 50, 40); g.quadraticCurveTo(36, 40, 24, 12); g.lineTo(-24, 12); g.quadraticCurveTo(-36, 40, -50, 40); g.quadraticCurveTo(-72, 34, -46, -26); g.closePath(); g.fillStyle = c; g.fill(); g.restore(); };
  const block = (gb, y, a, b, label, dx = 0, rot = 0) => { const h = gb * 2; g.save(); g.translate(X + W / 2 + dx, y + h / 2); g.rotate(rot); rr(-W / 2 + 14, -h / 2 + 7, W - 28, h - 14, 18); g.fillStyle = lin(0, -h / 2, 0, h / 2, [[0, a], [1, b]]); g.fill(); g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4; g.stroke();
    if (gb > 100 && label) { num(label, 0, 44, 150, '#fff'); pad(0, -104, 1.15, 'rgba(255,255,255,.92)'); } else { pad(-W / 2 + 92, 2, gb > 100 ? 1.25 : .78, 'rgba(255,255,255,.92)'); if (label) num(label, 40, 4, 76, '#fff'); } g.restore(); };
  const frame = c => { rr(X - 12, TOP - 12, W + 24, H + 24, 34); neon(c, 11); };
  const free = (y, gb, t, c) => { rr(X + 14, y + 8, W - 28, gb * 2 - 16, 18); g.fillStyle = 'rgba(0,229,210,.12)'; g.fill(); g.save(); g.setLineDash([26, 18]); g.strokeStyle = c; g.lineWidth = 6; g.stroke(); g.restore(); if (t) num(t, X + W / 2, y + gb + 2, gb > 100 ? 170 : 76, c); };
  rr(X - 12, TOP - 12, W + 24, H + 24, 34); g.fillStyle = '#0a0620'; g.fill();
  const base = TOP + 500, dim = m === 'count' || m === 'fits' || red;
  g.save(); if (dim) g.globalAlpha = .6; block(50, base, '#7b5cff', '#4a2fc4', ''); block(50, base + 100, '#7b5cff', '#4a2fc4', ''); g.restore();
  if (m === 'count') for (const y of [base + 50, base + 150]) { g.beginPath(); g.moveTo(X + 400, y); g.lineTo(X + 430, y + 26); g.lineTo(X + 486, y - 30); neon('#00E5D2', 14); }
  if (m === 'hook' || m === 'count') free(TOP, 250, '250 GB', '#00E5D2');
  if (m === 'ask') free(TOP, 250, '? GB', '#00E5D2');
  if (m === 'fits') { block(200, TOP + 100, '#ff4fa3', '#b3126a', '200 GB'); free(TOP, 50, '50 GB', '#00E5D2'); }
  if (red) { block(200, TOP + 100, '#ff4fa3', '#b3126a', '200 GB'); free(TOP, 50, '50 GB', '#00E5D2'); }
  if (m === 'cut') { block(200, TOP + 100, '#ff4fa3', '#b3126a', '');
    g.save(); g.beginPath(); g.rect(X + W * .58, TOP + 90, W, 420); g.clip(); g.fillStyle = '#0a0620'; g.fillRect(X + W * .58, TOP + 100, W * .42 - 4, 400); g.restore();
    g.save(); g.setLineDash([22, 16]); g.beginPath(); g.moveTo(X + W * .58, TOP + 92); g.lineTo(X + W * .58, TOP + 508); neon('#fff', 8); g.restore();
    g.save(); g.translate(X + W * .79, TOP + 290); g.strokeStyle = '#fff'; rr(-58, -50, 116, 150, 16); neon('#00E5D2', 10); g.beginPath(); g.moveTo(-78, -62); g.lineTo(78, -62); g.moveTo(-24, -84); g.lineTo(24, -84); for (const x of [-26, 0, 26]) { g.moveTo(x, -18); g.lineTo(x, 70); } neon('#00E5D2', 9); g.restore(); }
  frame(red ? '#FF1F8E' : '#00E5D2');
  if (red) block(60, TOP - 142, '#ffb13d', '#d97500', '60 GB', 50, -.09);
  g.restore();
};
}
