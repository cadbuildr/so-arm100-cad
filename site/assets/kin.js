// Kinematics of the follower. Units: cm and degrees. The numbers come from the CAD model:
// where each joint stands at angle zero, the direction it turns about, and its range.
const D = Math.PI / 180;
export const JOINTS = ['pan', 'lift', 'elbow', 'wrist', 'roll', 'grip'];
export const LINKS = ['base', 'shoulder', 'upper', 'lower', 'wrist', 'roll', 'tip'];

const mul = (a, b) => { // 3 x 4 matrices, row by row
  const m = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) m.push(a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j] + (j === 3 ? a[4 * i + 3] : 0)); return m;
};
function about(p, u, deg) { // turn about the line through p along u
  const c = Math.cos(deg * D), s = Math.sin(deg * D), t = 1 - c, [x, y, z] = u;
  const r = [t * x * x + c, t * x * y - s * z, t * x * z + s * y, t * x * y + s * z, t * y * y + c, t * y * z - s * x, t * x * z - s * y, t * y * z + s * x, t * z * z + c];
  const o = [0, 1, 2].map(i => p[i] - r[3 * i] * p[0] - r[3 * i + 1] * p[1] - r[3 * i + 2] * p[2]);
  return [r[0], r[1], r[2], o[0], r[3], r[4], r[5], o[1], r[6], r[7], r[8], o[2]];
}
export const apply = (m, p) => [0, 1, 2].map(i => m[4 * i] * p[0] + m[4 * i + 1] * p[1] + m[4 * i + 2] * p[2] + m[4 * i + 3]);

/** Matrix of every link for a pose, base first. */
export function place(arm, pose) {
  const out = [[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]];
  for (const j of JOINTS) out.push(mul(out.at(-1), about(arm[j].at, arm[j].axis, pose[j])));
  return out;
}

const inside = (arm, pose) => JOINTS.every(j => pose[j] >= arm[j].range[0] - 1e-6 && pose[j] <= arm[j].range[1] + 1e-6);
const side = arm => ['lift', 'elbow', 'wrist'].map(j => Math.sign(arm[j].axis[1])); // + turns down

/** Angles that bring the grasp point to (x, y, z), the hand pointing straight down or, further out, leaning forward. */
export function reach(arm, [x, y, z], most = 40) {
  const flat = p => [p[0], p[2]], S = flat(arm.lift.at), E = flat(arm.elbow.at), W = flat(arm.wrist.at), G = flat(arm.grasp), off = arm.grasp[1];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]], len = v => Math.hypot(...v), dir = v => Math.atan2(v[1], v[0]) / D;
  const [a, b, h] = [sub(E, S), sub(W, E), sub(G, W)], [sl, se, sw] = side(arm);
  const far = Math.hypot(x, y); if (far <= Math.abs(off)) return null;
  const pan = Math.sign(arm.pan.axis[2]) * (Math.atan2(y, x) - Math.asin(off / far)) / D, r = Math.sqrt(far * far - off * off);
  for (let lean = 0; lean <= most; lean += 1) {
    const hand = -90 + lean, turn = hand - dir(arm.point.length === 3 ? flat(arm.point) : arm.point); // how far the hand has turned from angle zero
    const c = Math.cos(turn * D), s = Math.sin(turn * D), w = [r - (c * h[0] - s * h[1]), z - (s * h[0] + c * h[1])];
    const t = sub(w, S), d = len(t), la = len(a), lb = len(b); if (d > la + lb - 1e-6 || d < Math.abs(la - lb)) continue;
    const up = dir(t) + Math.acos((la * la + d * d - lb * lb) / (2 * la * d)) / D, e = [S[0] + la * Math.cos(up * D), S[1] + la * Math.sin(up * D)];
    const wrap = v => ((v + 180) % 360 + 360) % 360 - 180, A = wrap(up - dir(a)), B = wrap(dir(sub(w, e)) - dir(b));
    const pose = { pan, lift: -sl * A, elbow: -se * wrap(B - A), wrist: -sw * wrap(turn - B), roll: 0, grip: 0 };
    if (inside(arm, pose)) return pose;
  }
  return null;
}
