// Animal emblems for the Snapmatic (legendary) animals of GTA 6 (Dec 31): our own flat neon heads, half a face mirrored.
// Drawn from the animal, never from the game's pictures. Subject between y 590 and 1250, like room5.js.
'use strict';
{
const glow = (x, y, r, c, a) => { const n = parseInt(c.slice(1), 16); G(x, y, r, `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${a})`, 1); };
const W = (a, b, sun, moon) => {   // a dusk marsh: sky, low sun or moon, treeline, water lines
  g.fillStyle = lin(0, 0, 0, 1920, [[0, a], [.52, b], [.66, '#120a2c'], [1, '#05030c']]); g.fillRect(0, 0, 1080, 1920);
  glow(540, 900, 760, sun, .5); g.fillStyle = moon; g.globalAlpha = .9; g.beginPath(); g.arc(540, 880, 330, 0, 7); g.fill(); g.globalAlpha = 1;
  g.fillStyle = '#0d0722'; g.beginPath(); g.moveTo(0, 1240); for (let i = 0; i <= 27; i++) g.lineTo(i * 40, 1150 - 46 * Math.abs(Math.sin(i * 2.1)) - 26 * Math.abs(Math.cos(i * .9))); g.lineTo(1080, 1920); g.lineTo(0, 1920); g.fill();
};
const S = (pts, k = 1) => {        // smooth closed shape through half-face points (x from the middle), mirrored
  const p = pts.map(([x, y]) => [540 + x * k, 900 + y * k]), q = pts.map(([x, y]) => [540 - x * k, 900 + y * k]).reverse(), a = [...p, ...q], m = (u, v) => [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2], s = m(a[a.length - 1], a[0]);
  g.beginPath(); g.moveTo(...s); a.forEach((u, i) => { const n = m(u, a[(i + 1) % a.length]); g.quadraticCurveTo(u[0], u[1], n[0], n[1]); }); g.closePath(); };
const P = (pts, k = 1) => { for (const d of [-1, 1]) { g.beginPath(); pts.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](540 + d * x * k, 900 + y * k)); g.closePath(); g.fill(); } };   // a sharp shape on both sides
const fill = (c0, c1) => { g.fillStyle = lin(0, 620, 0, 1230, [[0, c0], [1, c1]]); g.fill(); };
const rim = (c, w = 9) => { g.save(); g.shadowColor = c; g.shadowBlur = 40; g.strokeStyle = c; g.lineWidth = w; g.lineJoin = 'round'; g.stroke(); g.restore(); };
const eyes = (x, y, r, c, slit = 0) => { for (const d of [-1, 1]) { glow(540 + d * x, 900 + y, r * 3.4, c, c === '#1b0f20' ? 0 : .55); g.fillStyle = c; g.beginPath(); g.ellipse(540 + d * x, 900 + y, r * 1.25, r * .8, d * .35, 0, 7); g.fill(); g.fillStyle = '#07040f'; g.beginPath(); g.ellipse(540 + d * x, 900 + y, slit ? r * .2 : r * .42, slit ? r * .75 : r * .5, 0, 0, 7); g.fill(); } };
const nose = (y, w, h) => { g.fillStyle = '#07040f'; g.beginPath(); g.moveTo(540 - w, 900 + y); g.quadraticCurveTo(540, 900 + y - h * .5, 540 + w, 900 + y); g.quadraticCurveTo(540 + w * .5, 900 + y + h, 540, 900 + y + h); g.quadraticCurveTo(540 - w * .5, 900 + y + h, 540 - w, 900 + y); g.fill(); };
const M = {
  fox() { W('#141052', '#7a2a8e', '#8fdcff', '#cfe9ff'); P([[70, -120], [250, -330], [262, -40]]); g.fillStyle = '#eef6ff'; P([[60, -120], [246, -322], [256, -40]]); g.fillStyle = '#ff9cc9'; P([[120, -120], [222, -262], [226, -76]]);
    S([[0, -150], [120, -146], [240, -40], [262, 60], [170, 130], [96, 200], [44, 276], [0, 290]]); fill('#ffffff', '#c9d6f7'); rim('#00e5d2'); S([[0, 40], [60, 60], [150, 110], [96, 190], [40, 262], [0, 276]]); fill('#ffffff', '#f3f7ff'); eyes(118, 20, 30, '#00e5d2', 1); nose(226, 38, 44); },
  coyote() { W('#1d0f4e', '#b0356f', '#ffb35c', '#ffcf7a'); g.fillStyle = '#6a4a2c'; P([[50, -120], [150, -372], [236, -60]]); g.fillStyle = '#d99a63'; P([[104, -130], [152, -306], [204, -86]]);
    S([[0, -168], [110, -160], [214, -40], [236, 60], [140, 130], [86, 230], [48, 318], [0, 330]]); fill('#b98350', '#6a4a2c'); rim('#ffd166'); S([[0, 40], [52, 70], [104, 150], [70, 240], [40, 306], [0, 316]]); fill('#f1d6ad', '#d9b27c'); eyes(104, 14, 27, '#ffd166', 0); nose(268, 40, 44); },
  boar() { W('#160c3c', '#7e2a62', '#ff6a8b', '#ff9a76'); g.fillStyle = '#2c1c33'; P([[110, -150], [300, -300], [292, -30]]); g.fillStyle = '#1c1024'; for (let i = -5; i <= 5; i++) { g.beginPath(); g.moveTo(540 + i * 34 - 22, 740); g.lineTo(540 + i * 40, 600 + Math.abs(i) * 14); g.lineTo(540 + i * 34 + 22, 740); g.fill(); }
    S([[0, -190], [140, -180], [270, -50], [286, 90], [200, 210], [130, 290], [0, 306]]); fill('#5b4156', '#2c1c33'); rim('#ff1f8e'); eyes(140, -26, 24, '#ffd166', 0);
    g.fillStyle = '#fff6df'; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(540 + d * 104, 1130); g.quadraticCurveTo(540 + d * 250, 1130, 540 + d * 214, 962); g.quadraticCurveTo(540 + d * 176, 1060, 540 + d * 96, 1070); g.fill(); }
    g.beginPath(); g.ellipse(540, 1090, 132, 96, 0, 0, 7); fill('#ff9db8', '#b5527c'); rim('#ff9ccb', 6); g.fillStyle = '#2a0f22'; for (const d of [-1, 1]) { g.beginPath(); g.ellipse(540 + d * 48, 1090, 22, 36, 0, 0, 7); g.fill(); } },
  buck() { W('#0f1248', '#8c2f86', '#ff9f5c', '#ffb46b'); for (const d of [-1, 1]) neon('#ffe9c4', 26, () => { const L = p => p.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](540 + d * x, 900 + y)); L([[60, -100], [120, -200], [230, -250], [300, -350], [296, -440]]); L([[120, -200], [110, -330], [140, -410]]); L([[230, -250], [214, -370], [226, -440]]); L([[266, -300], [360, -330], [392, -390]]); }, 1, 22);
    g.fillStyle = '#8a5a34'; P([[110, -70], [300, -130], [250, 6], [130, 30]]); g.fillStyle = '#e0a878'; P([[140, -56], [262, -98], [230, -14], [146, 6]]);
    S([[0, -120], [92, -116], [140, -10], [128, 90], [86, 200], [76, 290], [0, 316]]); fill('#c98a52', '#7d4f2c'); rim('#ffb35c'); S([[0, 160], [44, 180], [70, 240], [62, 292], [0, 308]]); fill('#f6e2c4', '#e8c79a'); eyes(100, 14, 24, '#1b0f20', 0); for (const d of [-1, 1]) { g.fillStyle = '#fff'; g.beginPath(); g.arc(540 + d * 104, 906, 8, 0, 7); g.fill(); } nose(222, 46, 46); },
  panther() { W('#12093a', '#5a1d8a', '#c05cff', '#b98cff'); g.fillStyle = '#3a1670'; for (const d of [-1, 1]) { g.beginPath(); g.arc(540 + d * 200, 700, 84, 0, 7); g.fill(); } g.fillStyle = '#a45cff'; for (const d of [-1, 1]) { g.beginPath(); g.arc(540 + d * 200, 706, 46, 0, 7); g.fill(); }
    S([[0, -210], [150, -200], [264, -80], [268, 60], [190, 180], [110, 230], [0, 240]]); fill('#7b36d6', '#2c1160'); rim('#ff1f8e'); eyes(122, -30, 38, '#ffd166', 1);
    for (const d of [-1, 1]) { g.beginPath(); g.ellipse(540 + d * 62, 1010, 84, 66, 0, 0, 7); fill('#a56cf0', '#6a2fc0'); } g.fillStyle = '#fff6df'; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(540 + d * 44, 1050); g.lineTo(540 + d * 92, 1050); g.lineTo(540 + d * 62, 1210); g.fill(); } nose(62, 52, 50); neon('#d9b8ff', 4, () => { for (const d of [-1, 1]) for (const y of [-6, 16, 38]) { g.moveTo(540 + d * 150, 1004 + y); g.lineTo(540 + d * 330, 984 + y * 2.2); } }, .8, 8); },
  gator() { W('#0b1440', '#7a2a74', '#ff8f5c', '#ffb06b'); g.fillStyle = lin(0, 1010, 0, 1920, [[0, '#0f4a52'], [.4, '#0a1f38'], [1, '#05030c']]); g.fillRect(0, 1010, 1080, 910);
    g.beginPath(); g.moveTo(120, 1014); g.quadraticCurveTo(130, 930, 230, 936); g.quadraticCurveTo(300, 960, 420, 940); g.quadraticCurveTo(560, 920, 640, 880); g.quadraticCurveTo(660, 760, 760, 770); g.quadraticCurveTo(840, 790, 850, 880); g.quadraticCurveTo(930, 900, 990, 1014); g.closePath(); fill('#4fae74', '#1c4f3c'); rim('#00e5d2');
    g.fillStyle = '#2b6b4c'; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(866 + i * 26, 900 + i * 18); g.lineTo(884 + i * 26, 850 + i * 20); g.lineTo(900 + i * 26, 916 + i * 18); g.fill(); }
    glow(752, 838, 150, '#ffd166', .7); g.fillStyle = '#ffd166'; g.beginPath(); g.ellipse(752, 838, 46, 38, 0, 0, 7); g.fill(); g.fillStyle = '#07040f'; g.beginPath(); g.ellipse(752, 838, 9, 34, 0, 0, 7); g.fill(); g.fillStyle = '#143a2c'; g.beginPath(); g.ellipse(212, 950, 24, 12, -.3, 0, 7); g.fill();
    g.fillStyle = '#fff6df'; for (let i = 0; i < 11; i++) { const x = 190 + i * 46; g.beginPath(); g.moveTo(x, 988); g.lineTo(x + 28, 988); g.lineTo(x + 14, 1026); g.fill(); }
    neon('#00e5d2', 6, () => { for (const [x, y, w] of [[80, 1050, 420], [560, 1064, 440], [200, 1106, 300], [640, 1130, 260], [330, 1170, 420]]) { g.moveTo(x, y); g.lineTo(x + w, y); } }, .75, 14); },
};
A.wild = o => { g.save(); M[o.m](o); g.restore(); };
}
