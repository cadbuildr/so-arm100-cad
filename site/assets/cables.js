// The cables of the page: a cable has a fixed length, leaves each plug past the points that lie
// still on a part, and hangs in one smooth loop between them. The same rule as cables.py.
const add = (p, d, k = 1) => p.map((v, i) => v + k * d[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = v => { const l = Math.hypot(...v) || 1; return v.map(c => c / l); }, far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const long = p => p.slice(1).reduce((s, q, i) => s + far(p[i], q), 0);

function hang(p, u, q, v, length, n = 28) {
  const curve = pull => { const c = add(p, u, pull), d = add(q, v, pull), out = []; for (let i = 0; i <= n; i++) { const t = i / n, s = 1 - t, k = [s ** 3, 3 * t * s * s, 3 * t * t * s, t ** 3]; out.push([0, 1, 2].map(j => k[0] * p[j] + k[1] * c[j] + k[2] * d[j] + k[3] * q[j])); } return out; };
  let low = .4, high = 60; if (long(curve(low)) > length) return curve(low);
  for (let i = 0; i < 30; i++) { const mid = (low + high) / 2; if (long(curve(mid)) < length) low = mid; else high = mid; }
  return curve(low);
}
/** Points of one cable, in cm. ``move(link, point, turn)`` places a point, or a direction, of a link. */
export function route(c, move) {
  const [a, b] = [c.a, c.b].map(e => ({ way: e.way.map(p => move(e.link, p)), out: unit(move(e.link, e.out, true)) }));
  const go = e => e.way.length > 1 ? unit(add(e.way.at(-1), e.way.at(-2), -1)) : e.out;
  return [...a.way.slice(0, -1), ...hang(a.way.at(-1), go(a), b.way.at(-1), go(b), c.free), ...b.way.slice(0, -1).reverse()];
}
/** Points a fixed number of steps apart along a line. */
export function even(points, n) {
  const all = long(points), out = [points[0]]; let k = 0, done = 0;
  for (let i = 1; i < n; i++) { const at = all * i / n; while (k < points.length - 2 && done + far(points[k], points[k + 1]) < at) done += far(points[k], points[++k]); const l = far(points[k], points[k + 1]) || 1, t = Math.min(1, (at - done) / l); out.push(add(points[k], add(points[k + 1], points[k], -1), t)); }
  return [...out, points.at(-1)];
}
/** Write a tube round ``points`` into the arrays of a mesh with ``m`` corners per ring. */
export function tube(points, r, m, position, normal, scale) {
  let side = null;
  points.forEach((p, i) => {
    const t = unit(add(points[Math.min(i + 1, points.length - 1)], points[Math.max(i - 1, 0)], -1));
    if (!side) side = Math.abs(t[2]) < .8 ? [0, 0, 1] : [1, 0, 0];
    side = unit(add(side, t, -dot(side, t))); const up = cross(t, side);
    for (let j = 0; j < m; j++) { const a = 2 * Math.PI * j / m, n = add(side.map(v => v * Math.cos(a)), up, Math.sin(a)), o = 3 * (i * m + j); for (let k = 0; k < 3; k++) { position[o + k] = (p[k] + r * n[k]) * scale; normal[o + k] = n[k]; } }
  });
}
