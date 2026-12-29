// Moves the arm of the page: every link is placed by the joints of the CAD model. The visitor
// picks a spot on the table; the arm works out its angles, carries the block there and lets go.
import { JOINTS, LINKS, apply as at, place, reach } from './kin.js';
import { even, route, tube } from './cables.js';
const L = window.landmark, ARM = JSON.parse(document.getElementById('arm').textContent), calm = matchMedia('(prefers-reduced-motion: reduce)');
const $ = id => document.getElementById(id), D = Math.PI / 180, { half, open, shut, hover, near, far, wide, still } = ARM.block;
const REST = { pan: 0, lift: -25, elbow: 20, wrist: 65, roll: 0, grip: 20, ...ARM.rest };
let pose = { ...REST }, slip = 0, spot = { a: ARM.start[0], r: ARM.start[1] }, goal = { a: ARM.start[2], r: ARM.start[3] }, block, held = null, n = 0, job = 0, free = false, moving = false, wires = true;

const xyz = (s, z) => [s.r * Math.cos(s.a * D), s.r * Math.sin(s.a * D), z];
const solve = (s, z, grip) => { const p = reach(ARM, xyz(s, z), 0); return p && { ...p, roll: still, grip }; };
const lying = s => { const c = Math.cos(s.a * D), k = Math.sin(s.a * D), p = xyz(s, half); return [c, -k, 0, p[0], k, c, 0, p[1], 0, 0, 1, p[2]]; };
const times = (a, b) => { const o = at(a, [b[3], b[7], b[11]]), m = []; for (let i = 0; i < 3; i++) { for (let j = 0; j < 3; j++) m.push(a[4 * i] * b[j] + a[4 * i + 1] * b[4 + j] + a[4 * i + 2] * b[8 + j]); m.push(o[i]); } return m; };
const undo = m => { const r = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0], p = at(r, [m[3], m[7], m[11]]); [r[3], r[7], r[11]] = p.map(v => -v); return r; };

function put(name, m, d = [0, 0, 0]) {
  const l = L.layers[name], g = l?.group; if (!g) return; const k = .001;
  g.matrixAutoUpdate = false; g.matrix.set(m[0] * k, m[1] * k, m[2] * k, m[3] + d[0], m[4] * k, m[5] * k, m[6] * k, m[7] + d[1], m[8] * k, m[9] * k, m[10] * k, m[11] + d[2], 0, 0, 0, 1);
  g.traverse(o => { const v = o.userData.out; if (v) o.position.set(v[0] * slip, v[1] * slip, v[2] * slip); });
  g.matrixWorldNeedsUpdate = true; l.lo = -8; l.hi = 80;
}
const RINGS = 72, SIDES = 8, ONE = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], POINT = ONE.map(v => v * 1e-6); // the engine shows every part itself, so hidden cables shrink to a point in the base
/** The cables hang between the links of this pose. Taken apart, they lie side by side on the table. */
function lay(m) {
  const g = L.layers.cables?.group; if (!g) return; if (!wires || moving) return put('cables', POINT, [0, 0, 1]);
  const k = 1000, by = {}; g.traverse(o => { if (o.isMesh) by[o.name] = o; }); put('cables', ONE);
  const move = (l, p, turn) => { const q = at(m[l], p); return turn ? q.map((v, i) => v - m[l][4 * i + 3]) : q; };
  ARM.cables.forEach((c, i) => {
    const flat = slip > .5, y = ARM.apart.row[1] - 1.6 * i, x = ARM.apart.row[0], z = c.r + .1;
    const p = flat ? [[x, y, z], [x + c.free + c.a.lead + c.b.lead, y, z]] : c.fixed ?? route(c, move), t = by['tube' + i];
    if (t) { t.frustumCulled = false; const { position: P, normal: N } = t.geometry.attributes; tube(even(p, RINGS), c.r, SIDES, P.array, N.array, k); P.needsUpdate = N.needsUpdate = true; }
    for (const s of ['a', 'b']) {
      const o = by['plug' + i + s], e = c[s]; if (!o) continue; const out = flat ? e.elbow ? [0, 1, 0] : [s === 'a' ? 1 : -1, 0, 0] : move(e.link, e.z, true), w = flat ? e.elbow ? [0, 0, 1] : [0, 1, 0] : move(e.link, e.x, true);
      const u = [out[1] * w[2] - out[2] * w[1], out[2] * w[0] - out[0] * w[2], out[0] * w[1] - out[1] * w[0]], q = flat ? e.elbow ? [x - e.elbow[0], y - e.elbow[1], z] : [p[s === 'a' ? 0 : 1][0] - out[0] * e.deep, y, z] : move(e.link, e.at);
      o.matrixAutoUpdate = false; o.frustumCulled = false; o.matrix.set(w[0], u[0], out[0], q[0] * k, w[1], u[1], out[1], q[1] * k, w[2], u[2], out[2], q[2] * k, 0, 0, 0, 1); o.matrixWorldNeedsUpdate = true;
    }
  });
}
function draw() {
  const m = place(ARM, pose); LINKS.forEach((k, i) => { const d = ARM.apart.links[i].map(v => v * slip); put('p_' + k, m[i], d); put('h_' + k, m[i], d); }); lay(m);
  if (held) block = times(m[5], held); put('block', block); for (const k of ['leader', 'long']) put(k, ONE, [0, 24, 0]);
  const s = L.layers.p_base; if (s.cutGoal >= 1e5) s.cutGoal = s.planes[1].constant = 1e5 + (n++ % 1000); // fresh shadows
  if (free) $('pose').textContent = JOINTS.map(j => `${j}=${(pose[j].toFixed(0) + '').replace('-0', '0')}`).join(', ');
  L.wake();
}
const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2, mix = (a, b, t) => a + (b - a) * t;
/** Run ``step`` from 0 to 1; false if something newer took over. */
const glide = (ms, step, id) => new Promise(done => {
  const t0 = performance.now(); if (calm.matches) ms = 0;
  const tick = () => { if (id !== job) return done(false); const t = ms ? Math.min((performance.now() - t0) / ms, 1) : 1; step(ease(t)); draw(); t < 1 ? requestAnimationFrame(tick) : done(true); }; tick();
});
const turn = (to, ms, id) => { const from = { ...pose }; return glide(ms, t => JOINTS.forEach(j => { pose[j] = mix(from[j], to[j], t); }), id); };
/** Straight down, straight up, or round the base at one height: angles are solved for every frame. */
const track = (a, b, za, zb, grip, ms, id) => glide(ms, t => { pose = solve({ a: mix(a.a, b.a, t), r: mix(a.r, b.r, t) }, mix(za, zb, t), grip) ?? pose; }, id);

async function carry() {
  const id = ++job, to = { ...goal }; moving = true; drop(); say('Moving'); $('go').disabled = true;
  const from = { ...spot }, long = 500 + 6 * Math.abs(to.a - from.a) + 30 * Math.abs(to.r - from.r);
  const ok = await turn(solve(from, hover, open), 900, id) && await track(from, from, hover, half, open, 650, id) && await turn({ ...pose, grip: shut }, 350, id) && (hold(), true)
    && await track(from, from, half, hover, shut, 600, id) && await track(from, to, hover, hover, shut, long, id) && await track(to, to, hover, half, shut, 650, id)
    && (drop(to), true) && await turn({ ...pose, grip: open }, 350, id) && await track(to, to, half, hover, open, 600, id);
  if (id === job) { moving = false; draw(); }
  $('go').disabled = false; if (ok) { say('Done. Pick another spot.'); mark(); }
}
function hold() { held = times(undo(place(ARM, pose)[5]), block); }
function drop(s) { if (held && !s) s = spot; held = null; if (s) spot = { ...s }; block = lying(spot); }
const say = t => { $('said').textContent = t; };

// the map of the table: x of the page up, y to the left, 1 cm = 4 units
const K = 4, pad = $('pad'), px = s => [-K * s.r * Math.sin(s.a * D), -K * s.r * Math.cos(s.a * D)];
function mark() {
  for (const [k, s] of [['dot', goal], ['was', spot]]) { const [x, y] = px(s); $(k).setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(-s.a).toFixed(1)})`); }
  $('dir').value = -goal.a; $('dist').value = goal.r; $('dir-out').textContent = `${Math.round(Math.abs(goal.a))}°${Math.round(goal.a) ? goal.a > 0 ? ' left' : ' right' : ''}`; $('dist-out').textContent = `${goal.r.toFixed(1)} cm`;
}
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), aim = (a, r) => { goal = { a: clamp(a, -wide, wide), r: clamp(r, near, far) }; mark(); };
const sweep = r => { const p = [[wide, r], [-wide, r]].map(([a, r]) => px({ a, r }).map(v => v.toFixed(1)).join(' ')); return p; };
{
  const [a, b] = sweep(far), [c, d] = sweep(near); $('zone').setAttribute('d', `M${a}A${K * far} ${K * far} 0 1 1 ${b}L${d}A${K * near} ${K * near} 0 1 0 ${c}Z`);
}
const drag = e => { const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(pad.getScreenCTM().inverse()); aim(Math.atan2(-q.x, -q.y) / D, Math.hypot(q.x, q.y) / K); };
pad.addEventListener('pointerdown', e => { pad.setPointerCapture(e.pointerId); drag(e); }); pad.addEventListener('pointermove', e => { if (pad.hasPointerCapture(e.pointerId)) drag(e); });
$('dir').addEventListener('input', () => aim(-$('dir').value, goal.r)); $('dist').addEventListener('input', () => aim(goal.a, +$('dist').value));
$('go').addEventListener('click', carry);
$('wires').addEventListener('change', e => { wires = e.target.checked; if (L) draw(); });

if (L) {
  const enter = (v, now) => {
    const id = ++job; free = !!v.free; drop(); $('go').disabled = false; say('');
    const to = free ? solve(spot, hover, open) : { ...REST, ...v.pose }, s0 = slip, s1 = v.slip ?? 0, from = { ...pose };
    moving = true;
    glide(now ? 0 : 1300, t => { slip = mix(s0, s1, t); JOINTS.forEach(j => { pose[j] = mix(from[j], to[j], t); }); }, id).then(ok => { if (ok) { moving = false; draw(); } });
  };
  addEventListener('chapter', e => enter(e.detail.view));
  let seen = 0, tries = 0, again = 0; const all = Object.values(L.layers);
  setInterval(() => {
    const ready = all.filter(l => l.group).length; if (ready !== seen) { seen = ready; draw(); }
    const lost = all.filter(l => l.state === 'failed'); if (!lost.length || tries >= 4 || performance.now() < again) return;
    tries++; again = performance.now() + 700 * tries; for (const l of lost) l.state = 'idle';
    L.enter(Math.max([...document.querySelectorAll('[data-view]')].findIndex(x => x.classList.contains('on')), 0));
  }, 60);
  mark(); enter(JSON.parse((document.querySelector('[data-view].on') ?? document.querySelector('[data-view]')).dataset.view), true);
  window.arm = { get pose() { return pose; }, get spot() { return spot; }, get block() { return block; }, carry, aim, draw };
}
