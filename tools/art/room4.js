// Upright stills of our own night drawings (tools/night) for Shorts that tell a drawn secret. The wide scene is enlarged by o.s and its
// point (o.x, o.y) sits at height o.at; o.top / o.floor carry the wall or sky on above it and the ground on below it.
'use strict';
A.night = o => {
  const s = o.s, X = 540 - o.x * s, Y = (o.at || 880) - o.y * s; g.fillStyle = o.top; g.fillRect(0, 0, 1080, 1920); inLand(s, X, Y, () => S[o.of](o.t ?? 3, o.u ?? 1.2, o.o || {}, o.k ?? 1));
  if (Y > 0) { g.fillStyle = lin(0, Y - 2, 0, Y + 130, [[0, o.top], [1, o.top + '00']]); g.fillRect(0, Y - 2, 1080, 132); g.fillStyle = o.top; g.fillRect(0, 0, 1080, Y); }
  const B = Y + 1080 * s; if (B < 1920) { g.fillStyle = lin(0, B - 130, 0, B, [[0, o.floor + '00'], [1, o.floor]]); g.fillRect(0, B - 130, 1080, 131); g.fillStyle = o.floor; g.fillRect(0, B - 1, 1080, 1921 - B); }
};
