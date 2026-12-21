// Page logic: which model or page is on screen, state, motion, camera moves, controls, part list, measuring, notes and the manual.
import { Engine, loadGeometry, add, sub, mul, dot, cross, unit, len, clamp, smooth, rgb, rgbOut } from './engine.js';
import { FIN, OPEN, LEAD } from './common.js';
import * as CELL from './cell.js';
import * as DRIVE from './joint.js';
import * as GRIPPER from './gripper.js';
import { MADE } from './made.js';
import { bench, hull, finish, unitOf } from './bench.js';
import { BUYAT } from './shops.js';

// three models and the single parts, one viewer. 'use' points every name below at the one on screen
const PART = { D: null, ITEMS: [], NOTES: [] }, VERS = { cell: CELL, drive: DRIVE, grip: GRIPPER, part: PART }, HOME_TAB = { cell: 'run', drive: 'clamp', grip: 'grip', part: 'part' };
let D, ITEMS, NOTES;
const use = k => ({ D, ITEMS, NOTES } = VERS[k]), { RUN, rot, slide } = DRIVE, { GRIP, opening } = GRIPPER; use('cell');

const $ = id => document.getElementById(id), stage = $('stage'), gl = $('gl'), ov = $('ov'), calls = $('calls');
const el = (tag, { ariaLabel, ...props } = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); if (ariaLabel) n.setAttribute('aria-label', ariaLabel); n.append(...kids.filter(k => k != null)); return n; };
const num = (x, d = 1) => x.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const PICK = rgb('#2fb0ff'), BAD = rgb('#ff3b2c'), VIEWS = { top: [Math.PI / 2, Math.PI / 2], front: [Math.PI / 2, 0], side: [0, 0], under: [Math.PI / 2, -Math.PI / 2] }, LENS = 0.46, FLAT = 0.03;

const S = { ver: 'cell', tab: 'run', ex: 0, cut: null, vise: true, power: 'battery', set: 15, stroke: 0, inside: true, names: true, hidden: [], only: null, check: -1, mark: null, t: 0, play: true, speed: 5, follow: true, hold: false, tooth: 0 };
const G = { turns: 3.6, flip: 0, tooth: 0 }; // the gripper: turns of its joint from fully closed, angle of the pads, which tooth the fingers sit on
let run = null, clock = 0, eye = null;
let cam = { az: 1, el: 0.5, zoom: 1, pan: [0, 0, 0], fov: LENS }, en, parts = [], byId = {}, geo = null, sel = null, meas = [], base = { tgt: [0, 0, 0], size: 160 }, anim = null, coast = null, W = 1, H = 1, dock = 0, queue = [];
const chk = () => S.check >= 0 ? NOTES[S.check] : null;
const tall = () => W / H < .95, homeA = () => tall() && D.homeTall || D.home, openA = () => tall() && D.openTall || D.open;
const viseOn = () => { if (S.ver === 'cell') return true; const c = chk(); if (c) return c.vise; if (S.tab === 'explode' || S.ex > .01) return false; const k = S.cut && S.cut.key && D.cuts[S.cut.key]; return S.vise && !(k && !k.vise && S.tab === 'section'); };
const plugOn = () => (chk()?.power || S.power) === 'plug';

// ---------------------------------------------------------------- the motion. stroke 0 = open 1/4 in, KNEE = jaw touches the part, 1 = at the set torque
const KNEE = .7, at = (T, col) => { let i = 0; while (i < RUN.length - 2 && RUN[i + 1][0] < T) i++; const a = RUN[i], b = RUN[i + 1], k = clamp((T - a[0]) / (b[0] - a[0]), 0, 1); return a[col] == null || b[col] == null ? (T >= 10 ? b[col] : null) : a[col] + (b[col] - a[col]) * k; };
const squeeze = () => clamp((S.stroke - KNEE) / (1 - KNEE), 0, 1), torque = () => S.set * squeeze(), closed = () => clamp(S.stroke / KNEE, 0, 1);
const hubAngle = () => 2 * Math.PI * OPEN / LEAD * (1 - closed()) - Math.PI / 4 * S.set / 25 * squeeze(); // clamping turns the hub negative about +Y ; 0 = the jaw just touches
const gap = () => OPEN * (1 - closed());
const drivePose = id => { const k = slide[id], d = !k ? null : k === 'jaw' ? [0, gap(), 0] : k === 'pin' ? [0, gap() - Math.min(1.2, gap()), 0] : [0, -62 * dock, 0], r = rot[id]; return d || r ? { d: d || [0, 0, 0], a: r ? r.a : 0, o: r ? r.o : [0, 0, 0], ang: r ? hubAngle() * r.k : 0 } : null; };
const poseOf = id => S.ver === 'drive' ? drivePose(id) : S.ver === 'grip' ? GRIPPER.pose(id, G) : null;
const runTo = t => { const seq = []; if (S.power === 'plug') seq.push(['dock', 1, 900]); seq.push(['stroke', t, 4200 * Math.max(.15, Math.abs(t - S.stroke))]); if (S.power === 'plug') seq.push(['dock', 0, 900]); queue = calm.matches ? [] : seq.map(([k, v, ms]) => ({ k, to: v, ms })); if (calm.matches) { S.stroke = t; dock = 0; moved(); } goal = t; readout(); syncStroke(); en.touch(); };
let goal = 0;
function moved() { for (const p of parts) if (p.dyn) place(p); if (en.clip) en.contour(); readout(); }

// ---------------------------------------------------------------- parts
function build() {
  const g = geo, inst = {}; parts = []; byId = {}; let ix = 0; if (S.ver === 'cell') for (const q of CELL.inst) inst[q.id] = [S.ver + q.mesh, q.c < 0 ? 1 : 0, q.t, q.fin]; else for (const [id, m, f, t] of g.inst) inst[id] = [m, f, t];
  for (const it of ITEMS) for (const id of it.ids) {
    const [m, f, t, fin] = inst[id], mesh = g.meshes[m], c = f ? -1 : 1, lo = [], hi = []; for (let k = 0; k < 3; k++) { const s = k < 2 ? c : 1, a = s * mesh.lo[k] + t[k], b = s * mesh.hi[k] + t[k]; lo[k] = Math.min(a, b); hi[k] = Math.max(a, b); }
    const box = [lo, hi], p = { id, it, mesh, c, t, box, ext: box, fin, dyn: S.ver !== 'cell' && !!poseOf(id), nocut: !!it.whole, ix: ix++, off: [0, 0, 0], mtx: new Float32Array(16), tint: [0, 0, 0, 0], ghost: 0, vis: true }; parts.push(p); byId[id] = p;
  }
  for (const k in g.meshes) hull(g.meshes[k]);
  en.upload(g.meshes); en.parts = parts; en.fix = D.bound || null; en.unit = S.ver === 'part' ? unitOf(parts[0].mesh) : 1; en.fill = S.ver === 'part' ? .35 : 0; if (S.ver === 'cell') { run = run || new CELL.Run(geo.run); tools = Object.fromEntries(['blank', 'part1', 'part2'].map(k => [k, g.meshes['cell' + k]])); }
}
let tools = {};
const match = (h, id) => h.endsWith('*') ? id.startsWith(h.slice(0, -1)) : id === h;
const shown = it => it.bg ? viseOn() : it.plug ? plugOn() : true;
const finOf = p => p.it.look || FIN[p.fin || (typeof p.it.fin === 'function' ? p.it.fin(p.id) : p.it.fin)];
const offsetAt = (p, t) => { const o = [0, 0, 0]; for (const [v, a, b] of p.it.ex(p.id)) { const k = a === 0 && b === 1 ? t : smooth(a, b, t); for (let i = 0; i < 3; i++) o[i] += v[i] * k; } return o; };
function refresh() {
  if (!parts.length) return; const c = chk(), hide = c?.hide || [], inner = sel?.quiet && !S.only && S.ex < .01 && !D.shell.includes(sel.part.id) && !sel.part.it.bg && sel.part.it.g !== 'Mounting', ghosts = c ? c.ghost || [] : (S.inside && (S.tab === 'clamp' || S.tab === 'grip') && S.ex < .01) || inner ? [...D.shell, ...(D.shellAll || [])] : [], cut = c ? c.cut : S.cut && { n: [0, 1, 2].map(k => k === S.cut.ax ? S.cut.side : 0), d: S.cut.at * S.cut.side }; en.clip = cut || null;
  for (const p of parts) {
    p.off = offsetAt(p, S.ex); p.mat = finOf(p); let v = shown(p.it) && !S.hidden.includes(p.it.n) && (!S.only || S.only === p.it.n) && !hide.some(h => match(h, p.id)) && !(c?.only && !c.only.some(h => match(h, p.id))) && !(c?.hideDrive && !p.it.bg) && !(S.ver === 'grip' && p.id.startsWith('gpart') && p.id !== GRIPPER.held(S.tooth)[0]); p.want = v; p.ghost = ghosts.includes(p.id) ? 1 : 0;
    if (v && cut && p.nocut) { const m = mul(add(p.box[0], p.box[1]), .5); if (dot(cut.n, add(m, p.off)) - cut.d > .6 && !(c?.sel || []).includes(p.id)) v = false; } p.vis = v;
    const mark = c?.sel?.includes(p.id), on = sel && sel.part.it === p.it && S.ver !== 'part'; p.tint = mark ? [...PICK, 1] : on ? [...PICK, 1] : [0, 0, 0, 0]; place(p);
  }
  if (S.ver === 'cell') scene(); en.faceSel = [...meas.map(m => ({ part: m.part, f: m.face, c: PICK })), ...(sel?.face && !meas.length ? [{ part: sel.part, f: sel.face, c: PICK }] : []), ...(S.mark && !meas.length && !sel ? S.mark.f.map(i => ({ part: parts[0], f: parts[0].mesh.faces[i], c: PICK })) : [])];
  lit(); en.lines = en.lines.filter(l => l.contour); en.linesNew = true; en.bounds(); en.contour(); en.touch();
}
function place(p) {
  const M = p.mtx, c = p.c, t = p.t, q = p.dyn ? poseOf(p.id) : null, o = q ? add(p.off, q.d) : p.off, ang = q ? q.ang : 0; if (!ang) { M.set([c, 0, 0, 0, 0, c, 0, 0, 0, 0, 1, 0, t[0] + o[0], t[1] + o[1], t[2] + o[2], 1]); return; }
  const a = q.a, i = (a + 1) % 3, j = (a + 2) % 3, s = Math.sin(ang), k = Math.cos(ang), r = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; r[i][i] = k; r[i][j] = -s; r[j][i] = s; r[j][j] = k; const d = sub(t, q.o), w = [0, 1, 2].map(n => dot(r[n], d) + q.o[n] + o[n]);
  for (let col = 0; col < 3; col++) { const f = col < 2 ? c : 1; for (let row = 0; row < 3; row++) M[col * 4 + row] = r[row][col] * f; M[col * 4 + 3] = 0; } M[12] = w[0]; M[13] = w[1]; M[14] = w[2]; M[15] = 1;
}
const scene = () => { if (run) spindle = CELL.pose(run, byId, tools, S.t, clock, p => p.want !== false); };
let spindle = { x: 0, y: 228, z: 742 };

// ---------------------------------------------------------------- framing and camera
const pad = () => { const wide = innerWidth >= 900; return { t: wide ? 96 : 84, b: wide ? 60 : 48 }; };
function fit(az, e, ex, fov = LENS, margin = 1.05) { // smallest view that holds every visible part at this angle, perspective included
  const ce = Math.cos(e), se = Math.sin(e), ca = Math.cos(az), sa = Math.sin(az), r = [-sa, ca, 0], f = [-ce * ca, -ce * sa, -se], u = cross(r, f), Q = [];
  for (const p of parts) { if (p.it.bg && S.only !== p.it.n || !shown(p.it) || (S.only && S.only !== p.it.n) || S.hidden.includes(p.it.n)) continue; const o = add(offsetAt(p, ex), p.t); for (const w of p.mesh.sup) { const q = [w[0] * p.c + o[0], w[1] * p.c + o[1], w[2] + o[2]]; Q.push([dot(q, r), dot(q, u), dot(q, f)]); } }
  if (D.fitPts) Q.length = 0; for (const w of D.fitPts || (viseOn() && !S.only ? D.viseFit : [])) Q.push([dot(w, r), dot(w, u), dot(w, f)]);
  if (!Q.length) return { tgt: [0, 39, 0], size: 120 }; const P = pad(), use = Math.max(.4, (H - P.t - P.b) / H), T = Math.tan(fov / 2); let c = [0, 0, 0], size = 0; { let lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (const q of Q) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q[i]); hi[i] = Math.max(hi[i], q[i]); } c = lo.map((x, i) => (x + hi[i]) / 2); size = Math.max((hi[1] - lo[1]) / 2 / use, (hi[0] - lo[0]) / 2 * H / W); }
  for (let k = 0; k < 6; k++) { const d = size / T; let x0 = 9e9, x1 = -9e9, y0 = 9e9, y1 = -9e9; for (const q of Q) { const w = Math.max(.2, 1 + (q[2] - c[2]) / d), x = (q[0] - c[0]) / w, y = (q[1] - c[1]) / w; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } c[0] += (x0 + x1) / 2; c[1] += (y0 + y1) / 2; size = Math.max((y1 - y0) / 2 / use, (x1 - x0) / 2 * H / W) * margin; }
  return { tgt: add(add(mul(r, c[0]), u, c[1]), f, c[2]), size };
}
const along = ex => { const h = homeA(), o = openA(), k = smooth(0, 1, ex); return [h.az + (o.az - h.az) * k, h.el + (o.el - h.el) * k]; }; // the angle the robot turns through as it opens
const homeFit = ex => S.ver === 'cell' && S.follow ? { tgt: eye = eye || aim(), size: aimSize() } : fit(...along(ex), ex);
const tipLen = () => ({ 20: 318, 21: 196, 99: 128 })[run?.tool(S.t)] || 150, swapSide = () => !run ? 0 : run.near(1, S.t) ? 1 : run.near(-1, S.t) ? -1 : 0;
const aim = () => { const q = swapSide(); if (q) return [q * 690, 215, 120]; const tip = spindle.z - tipLen(); return [clamp(spindle.x, -520, 520), spindle.y * .55 + 112, 112 + clamp((tip - 130) * .40, 0, 150)]; };
const aimSize = () => swapSide() ? 430 : 225;
function setFollow(on) { if (on === S.follow) return; const size = base.size / cam.zoom, tgt = add(base.tgt, cam.pan); S.follow = on; press('follow', on); if (on) { eye = null; base = homeFit(0); cam.pan = sub(tgt, base.tgt); cam.zoom = base.size / size; fly({ ...homeView(0) }, 700); } else { base = homeFit(0); cam.pan = sub(tgt, base.tgt); cam.zoom = base.size / size; applyCam(); } }
function applyCam() { const c = en.cam; c.az = cam.az; c.el = cam.el; c.fov = cam.fov; c.size = base.size / cam.zoom; c.tgt = add(base.tgt, cam.pan); const P = pad(); en.shift = [0, (P.b - P.t) / H]; en.touch(); }
const near = (a, b) => { let d = (b - a) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return a + d; };
function fly(to, ms = 700) { // to: az, el, zoom, pan, fov, ex
  const from = { ...cam, pan: cam.pan.slice(), ex: S.ex }, end = { ...from, ...to }; end.az = near(from.az, end.az); coast = null; if (calm.matches) ms = 0;
  anim = { from, end, ms, t0: 0 }; if (!ms) { stepAnim(1); anim = null; } en.touch();
}
function stepAnim(k) {
  const { from, end } = anim, e = k < .5 ? 4 * k * k * k : 1 - (2 - 2 * k) ** 3 / 2, m = (a, b) => a + (b - a) * e; cam = { az: m(from.az, end.az), el: m(from.el, end.el), zoom: Math.exp(m(Math.log(from.zoom), Math.log(end.zoom))), pan: from.pan.map((x, i) => m(x, end.pan[i])), fov: Math.exp(m(Math.log(from.fov), Math.log(end.fov))) };
  if (end.ex !== from.ex) { S.ex = k >= 1 ? end.ex : m(from.ex, end.ex); base = homeFit(S.ex); syncEx(); refresh(); } applyCam();
}
function lookAt(v, ex) { // absolute look -> zoom and pan against the frame it will land in
  const b = homeFit(ex), P = pad(), use = (H - P.t - P.b) / H, size = Math.max((v.h || v.r) / use, v.r * H / W) * 1.05; return { az: v.az, el: v.el, zoom: b.size / size, pan: sub(v.at, b.tgt), fov: v.fov || FLAT * 2, ex };
}
function view(k) { if (S.ver === 'cell') setFollow(false); const b = homeFit(S.ex); let az, e, fov = FLAT; if (k === 'iso') { const t = smooth(0, 1, S.ex), h = homeA(), o = openA(); az = h.az + (o.az - h.az) * t; e = h.el + (o.el - h.el) * t; fov = LENS; } else [az, e] = (D.views || VIEWS)[k]; const f = fit(az, e, S.ex, fov); fly({ az, el: e, zoom: b.size / f.size, pan: sub(f.tgt, b.tgt), fov }); }

// ---------------------------------------------------------------- frame loop hook
function step(t) {
  let busy = false; const real = Math.min(250, t - (step.t || t)), dt = Math.min(50, real); step.t = t;
  if (S.ver === 'cell' && run && parts.length) {
    if (S.play) { S.t += real / 10 * S.speed; clock = t; if (S.t >= run.end) S.t = 0; scene(); readout(); busy = true; }
    if (S.follow && !anim) { const g = aim(), k = 1 - Math.exp(-real * (S.speed > 9 ? .006 : .0032)), was = eye || g, z = aimSize(); eye = was.map((x, i) => x + (g[i] - x) * k); const ds = z - base.size; base = { tgt: eye, size: Math.abs(ds) < .5 ? z : base.size + ds * k }; if (S.play || len(sub(eye, g)) > .4 || Math.abs(ds) > .5) { applyCam(); busy = true; } }
  }
  if (anim) { if (!anim.t0) anim.t0 = t; const k = clamp((t - anim.t0) / anim.ms, 0, 1); stepAnim(k); if (k >= 1) anim = null; busy = true; }
  if (coast) { cam.az += coast[0] * dt; cam.el = clamp(cam.el + coast[1] * dt, -Math.PI / 2, Math.PI / 2); const f = Math.exp(-dt / 160); coast = [coast[0] * f, coast[1] * f]; if (Math.hypot(...coast) < 2e-5) coast = null; applyCam(); busy = true; }
  if (queue.length) { const q = queue[0], cur = q.k === 'dock' ? dock : q.k === 'stroke' ? S.stroke : G[q.k]; if (q.from === undefined) { q.from = cur; q.t = 0; } q.t = Math.min(1, q.t + dt / q.ms); const e = q.t < .5 ? 2 * q.t * q.t : 1 - (2 - 2 * q.t) ** 2 / 2, v = q.from + (q.to - q.from) * e; if (q.k === 'dock') dock = v; else if (q.k === 'stroke') S.stroke = v; else G[q.k] = v; if (q.t >= 1) queue.shift(); moved(); syncStroke(); syncGrip(); busy = true; }
  return busy;
}

// ---------------------------------------------------------------- drawing over the picture
let cx;
const toPx = p => en.project(p);
function pill(x, y, s) { cx.font = '600 14px "National Park", system-ui, sans-serif'; const w = cx.measureText(s).width + 16; x = clamp(x, w / 2 + 6, W - w / 2 - 6); y = clamp(y, 16, H - 16); cx.fillStyle = '#fff'; cx.fillRect(x - w / 2, y - 13, w, 26); cx.fillStyle = '#16211b'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(s, x, y + .5); return [x, y, w]; }
function line(a, b, c = '#fff', w = 2) { cx.strokeStyle = c; cx.lineWidth = w; cx.beginPath(); cx.moveTo(a[0], a[1]); cx.lineTo(b[0], b[1]); cx.stroke(); }
function drawMark(m, off) {
  const A = p => toPx(add(p, off));
  if (m.k === 'dim') { const a = A(m.a), b = A(m.b), d = unit([b[0] - a[0], b[1] - a[1], 0]), n = [-d[1], d[0]]; line(a, b, '#fff', 2.5); for (const q of [a, b]) line([q[0] - n[0] * 7, q[1] - n[1] * 7], [q[0] + n[0] * 7, q[1] + n[1] * 7], '#fff', 2.5); const c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], l = [c[0] + m.o[0], c[1] + m.o[1]]; line(c, l, '#fff', 1.25); pill(l[0], l[1], m.t); return; }
  const c = A(m.c); if (m.k === 'ring') { const z = unit(m.n), x = unit(cross(Math.abs(z[2]) > .9 ? [1, 0, 0] : [0, 0, 1], z)), y = cross(z, x); for (const [w, s] of [[5, 'rgba(18,30,24,.55)'], [2.5, '#fff']]) { cx.strokeStyle = s; cx.lineWidth = w; cx.beginPath(); for (let i = 0; i <= 48; i++) { const a = i / 48 * 2 * Math.PI, q = A(add(add(m.c, x, m.r * Math.cos(a)), y, m.r * Math.sin(a))); i ? cx.lineTo(q[0], q[1]) : cx.moveTo(q[0], q[1]); } cx.stroke(); } }
  if (m.t) { const l = [c[0] + m.o[0], c[1] + m.o[1]], d = unit([l[0] - c[0], l[1] - c[1], 0]); let s = 0; if (m.k === 'ring') { const e = A(add(m.c, unit(cross(m.n, Math.abs(m.n[2]) > .9 ? [0, 1, 0] : [0, 0, 1])), m.r)); s = Math.hypot(e[0] - c[0], e[1] - c[1]); } line([c[0] + d[0] * s, c[1] + d[1] * s], l, '#fff', 1.25); pill(l[0], l[1], m.t); }
}
const faceBox = i => { const g = parts[0].mesh, f = g.faces[i], lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (let t = f[0] * 3; t < (f[0] + f[1]) * 3; t++) for (let k = 0; k < 3; k++) { const x = g.pos[g.idx[t] * 3 + k]; lo[k] = Math.min(lo[k], x); hi[k] = Math.max(hi[k], x); } return [lo, hi]; };
function rings() { // a lit face too small to see gets a ring round it
  const m = S.mark; m.at = m.at || m.f.map(faceBox).map(([lo, hi]) => [mul(add(lo, hi), .5), len(sub(hi, lo)) / 2]); const r = en.basis().r, got = [];
  for (const [c, s] of m.at) { const a = toPx(c), e = toPx(add(c, r, s)); if (Math.hypot(e[0] - a[0], e[1] - a[1]) > 10 || got.some(q => Math.hypot(q[0] - a[0], q[1] - a[1]) < 9)) continue; got.push(a); for (const [w, k] of [[4.5, 'rgba(18,30,24,.5)'], [2, '#fff']]) { cx.strokeStyle = k; cx.lineWidth = w; cx.beginPath(); cx.arc(a[0], a[1], m.at.length > 16 ? 7 : 11, 0, 7); cx.stroke(); } }
}
function triad() { const s = 20, o = [W - 38, H - (W < 520 ? 84 : 34)], b = en.basis(); const ax = [['X', [1, 0, 0], '#ffb8a3'], ['Y', [0, 1, 0], '#c6f0a8'], ['Z', [0, 0, 1], '#ffffff']].map(([n, d, c]) => [n, dot(d, b.r), -dot(d, b.u), dot(d, b.f), c]).sort((p, q) => q[3] - p[3]); cx.font = '600 13px "National Park", Roboto, system-ui, sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; for (const [n, x, y, , c] of ax) { line(o, [o[0] + x * s, o[1] + y * s], c, 2.25); cx.fillStyle = c; if (Math.hypot(x, y) > .25) cx.fillText(n, o[0] + x * (s + 9), o[1] + y * (s + 9)); } }
const spans = {};
function labels() {
  const show = S.names && S.ex > .35 && S.check < 0 && !S.only, k = show ? smooth(.45, .8, S.ex) : 0, rows = []; calls.style.opacity = k;
  if (k > 0) for (const [id, text, hint] of D.call) { const p = byId[id]; if (!p || !p.vis) continue; const o = add(p.off, p.t), pts = p.mesh.sup.map(w => toPx([w[0] * p.c + o[0], w[1] * p.c + o[1], w[2] + o[2]])); let l = pts[0], r = pts[0]; for (const q of pts) { if (q[0] < l[0]) l = q; if (q[0] > r[0]) r = q; } const y = (l[1] + r[1]) / 2; if (y < 60 || y > H - 40) continue; rows.push({ id, text, hint, l, r, x0: l[0], x1: r[0], xm: (l[0] + r[0]) / 2, y }); }
  rows.sort((a, b) => a.y - b.y); const used = { l: -99, r: -99 }, gap = 23, seen = new Set(); cx.save(); cx.globalAlpha = k;
  rows.forEach((r, i) => { const wl = r.x0 - 10, wr = W - r.x1 - 10; let s = r.hint || (r.xm < W * .44 ? 'l' : r.xm > W * .56 ? 'r' : i % 2 ? 'l' : 'r'); if (!r.hint && used[s] > r.y - gap && used[s === 'l' ? 'r' : 'l'] <= r.y - gap && Math.abs(wl - wr) < W * .5) s = s === 'l' ? 'r' : 'l'; const y = Math.max(r.y, used[s] + gap); used[s] = y; let n = spans[r.id]; if (!n) { n = spans[r.id] = el('span', { textContent: r.text }); calls.append(n); n.w = n.offsetWidth; } if (!n.w) n.w = n.offsetWidth; n.hidden = false; n.style.display = ''; seen.add(r.id); const x = s === 'l' ? 10 : W - 10 - n.w; n.style.transform = `translate(${x}px,${y - 10}px)`; const a = s === 'l' ? x + n.w + 5 : x - 5, g = s === 'l' ? r.l : r.r, e = s === 'l' ? Math.max(a + 4, g[0] + 3) : Math.min(a - 4, g[0] - 3); cx.strokeStyle = 'rgba(255,255,255,.75)'; cx.lineWidth = 1.1; cx.beginPath(); cx.moveTo(a, y); cx.lineTo(s === 'l' ? Math.min(a + 14, e) : Math.max(a - 14, e), y); cx.lineTo(e, g[1]); cx.stroke(); cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(e, g[1], 2.4, 0, 7); cx.fill(); });
  cx.restore(); for (const id in spans) if (!seen.has(id)) spans[id].style.display = 'none';
}
function cutLabels() { // names along the top and bottom of the cut, each with a line down to its part
  const K = S.tab === 'section' && S.cut?.key && S.names && !anim && D.cuts[S.cut.key]; if (!K || Math.abs(S.cut.at - K.at) > .01) return; const b = K.own ? K.own === true ? [[-44, -206, 60], [30, -176, 80]] : K.own : (byId.body || byId.gbody).box, ys = [], f = K.own ? b : byId[D.front].box; if (K.look) { b[0]; } for (const x of [b[0][0], b[1][0]]) for (const y of [b[0][1], f[1][1]]) for (const z of [b[0][2], b[1][2]]) { const q = [x, y, z]; q[S.cut.ax] = S.cut.at; ys.push(toPx(q)[1]); }
  const top = Math.max(104, Math.min(...ys) - 34), bot = Math.min(H - 62, Math.max(...ys) + 34); cx.font = '600 14px "National Park", system-ui, sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle';
  for (const side of ['t', 'b']) { const L = K.marks.filter(m => m[0] === side).map(([, p, text]) => { const q = toPx(p); return { q, text, w: cx.measureText(text).width + 10, x: q[0] }; }).filter(l => l.q[0] > 4 && l.q[0] < W - 4).sort((a, b) => a.x - b.x); if (!L.length) continue; let e = 4; for (const l of L) { l.x = Math.max(l.x, e + l.w / 2); e = l.x + l.w / 2; } e = W - 4; for (const l of L.slice().reverse()) { l.x = Math.min(l.x, e - l.w / 2); e = l.x - l.w / 2; }
    const y = side === 't' ? top : bot, k = side === 't' ? 1 : -1; for (const l of L) { for (const [w, c] of [[3.5, 'rgba(18,30,24,.45)'], [1.5, '#fff']]) { cx.strokeStyle = c; cx.lineWidth = w; cx.beginPath(); cx.moveTo(l.x, y + 10 * k); cx.lineTo(l.x, y + 16 * k); cx.lineTo(l.q[0], l.q[1]); cx.stroke(); } cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(l.q[0], l.q[1], 3, 0, 7); cx.fill(); cx.shadowColor = '#33413a'; cx.shadowBlur = 5; cx.fillText(l.text, l.x, y); cx.shadowBlur = 0; } }
  for (const side of ['l', 'r']) { // the same at the left and right, for a tall cut
    const L = K.marks.filter(m => m[0] === side).map(([, p, text]) => { const q = toPx(p); return { q, text, w: cx.measureText(text).width, y: q[1] }; }).filter(l => l.q[1] > 60 && l.q[1] < H - 50).sort((a, b) => a.y - b.y); if (!L.length) continue; let e = -99; for (const l of L) { l.y = Math.max(l.y, e + 24); e = l.y; }
    const s = side === 'l' ? 1 : -1, xs = L.map(l => l.q[0]), edge = side === 'l' ? Math.max(12, Math.min(...xs) - 240) : Math.min(W - 12, Math.max(...xs) + 240);
    for (const l of L) { const a = edge + s * (l.w + 6); for (const [w, c] of [[3.5, 'rgba(18,30,24,.45)'], [1.5, '#fff']]) { cx.strokeStyle = c; cx.lineWidth = w; cx.beginPath(); cx.moveTo(a, l.y); cx.lineTo(a + s * 7, l.y); cx.lineTo(l.q[0], l.q[1]); cx.stroke(); } cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(l.q[0], l.q[1], 3, 0, 7); cx.fill(); cx.shadowColor = '#33413a'; cx.shadowBlur = 5; cx.fillText(l.text, edge + s * l.w / 2, l.y); cx.shadowBlur = 0; }
  }
}
function overlay() {
  const d = Math.min(devicePixelRatio || 1, 3); if (ov.width !== Math.round(W * d) || ov.height !== Math.round(H * d)) { ov.width = Math.round(W * d); ov.height = Math.round(H * d); } cx = ov.getContext('2d'); cx.setTransform(d, 0, 0, d, 0, 0); cx.clearRect(0, 0, W, H); if (!en.M) return; if (W > 520 || S.ex < .35) triad(); labels(); cutLabels();
  const c = chk(); if (c && !anim) for (const m of c.marks) drawMark(m, [0, 0, 0]); if (meas.length) drawMeasure(); else if (S.mark && S.ver === 'part' && parts.length && !anim) rings();
}

// ---------------------------------------------------------------- faces: what was tapped, in shop terms
const inch = mm => (mm / 25.4).toFixed(4), sgn = x => Math.abs(x) < 5e-3 ? '0.00' : x.toFixed(2);
function faceGeo(p, f) { // face in assembled coordinates
  const T = q => [q[0] * p.c + p.t[0], q[1] * p.c + p.t[1], q[2] + p.t[2]], D = q => [q[0] * p.c, q[1] * p.c, q[2]];
  if (f[2] === 0) return { k: 0, n: D(f[4]), p: T(mul(f[4], f[3])) };
  if (f[2] === 6) return { k: 6, t: p.it.tooth }; return { k: f[2], R: f[3], r: f[4], hole: f[5], full: f[6], p: T(f[7]), n: D(f[8]), l: f[9] };
}
const both = mm => `${(mm / 25.4).toFixed(3)} in (${mm.toFixed(2)} mm)`;
function faceSay(g) {
  const ax = g.n && [0, 1, 2].find(i => Math.abs(g.n[i]) > .9999), zero = x => Math.abs(x) < 5e-4 ? 0 : x;
  if (g.k === 0) return ax === undefined ? `Flat, tilted ${(Math.asin(clamp(Math.abs(g.n[2]), 0, 1)) * 180 / Math.PI).toFixed(1)}° from upright` : ax === 2 && Math.abs(g.p[2]) < 5e-3 ? 'Top, Z 0' : `Flat at ${'XYZ'[ax]} ${both(zero(g.p[ax]))}`;
  if (g.k === 1) return g.full ? `${both(g.R * 2)} ${g.hole ? 'hole' : 'round'}, ${(g.l / 25.4).toFixed(3)} in ${g.hole ? 'deep' : 'long'}` : `R ${both(g.R)} ${g.hole ? 'inside' : 'outside'} corner, ${(g.l / 25.4).toFixed(3)} in long`;
  if (g.k === 2) return `${Math.abs(g.r * 2).toFixed(0)}° ${g.hole ? 'countersink' : 'chamfer'}`; return faceText(g);
}
function faceText(g) {
  const ax = g.n && [0, 1, 2].find(i => Math.abs(g.n[i]) > .9999), N = 'XYZ', at = () => ax === undefined ? '' : ', at ' + [0, 1, 2].filter(i => i !== ax).map(i => `${N[i]} ${sgn(g.p[i])}`).join(', ');
  if (g.k === 0) return ax === undefined ? 'Angled flat' : `Flat at ${N[ax]} ${g.p[ax].toFixed(2)} (${inch(g.p[ax])} in)`;
  if (g.k === 1) return g.full ? `Ø${(g.R * 2).toFixed(2)} ${g.hole ? 'bore' : 'outside'} (${inch(g.R * 2)} in), ${g.l.toFixed(1)} long${at()}` : `R${g.R.toFixed(2)} ${g.hole ? 'inside' : 'outside'} radius (${inch(g.R)} in), ${g.l.toFixed(1)} long`;
  if (g.k === 2) return `${Math.abs(g.r * 2).toFixed(0)}° cone, Ø${(g.R * 2).toFixed(2)} at the rim${at()}`; if (g.k === 4) return `R${g.r.toFixed(2)} rounded edge`; if (g.k === 6) return g.t; return `R${g.R.toFixed(2)} ball`;
}
const sizeOf = p => [0, 1, 2].map(i => num(p.box[1][i] - p.box[0][i])).join(' x ') + ' mm';
function card() {
  const n = $('card'); if (!sel || S.tab === 'measure' || sel.quiet) { n.hidden = true; return; } if (S.ver === 'part') { if (!sel.face) { n.hidden = true; return; } n.replaceChildren(el('button', { className: 'x', type: 'button', textContent: '×', ariaLabel: 'Close', onclick: () => pickPart(null) }), el('p', { className: 'face one', textContent: faceSay(faceGeo(sel.part, sel.face)) })); n.hidden = false; return; } const { part: p, face } = sel, it = p.it; n.replaceChildren(...[
    el('button', { className: 'x', type: 'button', textContent: '×', ariaLabel: 'Close', onclick: () => pickPart(null) }), el('h2', { textContent: it.n }), el('p', { textContent: it.spec }), face && faceText(faceGeo(p, face)) ? el('p', { className: 'face', textContent: faceText(faceGeo(p, face)) }) : null, it.shop ? el('p', { className: 'facts', textContent: it.shop }) : null, facts(p, it) ? el('p', { className: 'facts', textContent: facts(p, it) }) : null, buyAt(it),
    el('div', { className: 'acts' }, el('button', { type: 'button', textContent: 'Hide', onclick: () => { S.hidden.push(it.n); pickPart(null); } }), el('button', { type: 'button', textContent: S.only === it.n ? 'Show the rest' : 'Show only this', onclick: () => { S.only = S.only === it.n ? null : it.n; list(); reframe(true); card(); } }))].filter(Boolean));
  n.hidden = false;
}
// shops for a bought part, from shops.js
const buyAt = it => { const L = BUYAT[S.ver]?.[it.n]; return L ? el('p', { className: 'at' }, ...L.map(([t, u]) => el('a', { href: u, textContent: t, target: '_blank', rel: 'noopener noreferrer' }))) : null; };
const facts = (p, it) => [it.q === 1 && it.ids.length === 1 && p && S.ver !== 'cell' ? sizeOf(p) : null, it.w ? `${num(it.w, it.w < 10 ? 1 : 0)} g${it.q > 1 ? ` for ${it.q}` : ''}` : null, it.buy].filter(Boolean).join(', ');
function pickPart(p, face, quiet) { sel = p ? { part: p, face, quiet } : null; if (p && S.mark) { S.mark = null; marks(); } list(); refresh(); card(); }
function reframe(go) { refresh(); const b = homeFit(S.ex); if (go) { const f = fit(cam.az, cam.el, S.ex, cam.fov), old = base, size = old.size / cam.zoom, tgt = add(old.tgt, cam.pan); base = b; cam.zoom = b.size / size; cam.pan = sub(tgt, b.tgt); fly({ zoom: b.size / f.size, pan: sub(f.tgt, b.tgt) }, 500); } else { base = b; applyCam(); } }

// ---------------------------------------------------------------- measure
function measureTap(h) { const g = faceGeo(h.part, h.face), p = sub(h.hit, h.part.off); if (meas.length > 1) meas = []; meas.push({ part: h.part, face: h.face, g, p }); refresh(); measureText(); }
function measureText() {
  const a = $('meas'), b = $('meas2'); if (!meas.length) { a.textContent = 'Tap two faces'; b.textContent = 'Bores measure from their center line, flat faces from the plane.'; return; } if (meas.length === 1) { a.textContent = 'Tap the second face'; b.textContent = S.ver === 'part' ? faceSay(meas[0].g) : `${meas[0].part.it.n}: ${faceText(meas[0].g)}`; return; }
  const r = measureCalc(); a.textContent = r.ang != null ? `${r.ang.toFixed(2)}°` : S.ver === 'part' ? `${(r.d / 25.4).toFixed(4)} in, ${r.d.toFixed(3)} mm` : `${r.d.toFixed(3)} mm, ${(r.d / 25.4).toFixed(4)} in`; b.textContent = r.t;
}
function measureCalc() {
  const [A, B] = meas, a = A.g, b = B.g, ax = g => g.k && g.k !== 3 && g.k !== 5, par = a.n && b.n ? Math.abs(dot(a.n, b.n)) : 0, D = sub(b.p || B.p, a.p || A.p), xyz = v => [0, 1, 2].map(i => `${'XYZ'[i]} ${sgn(v[i])}`).join(', ');
  if (ax(a) && ax(b) && par > .9999) { const v = sub(D, mul(a.n, dot(D, a.n))); return { d: len(v), q: a.p, e: add(a.p, v), t: len(v) < 1e-3 ? 'Same center line.' : `Center to center. ${xyz(v)}` }; }
  if (a.k === 0 && b.k === 0) { if (par > .9999) { const d = dot(sub(b.p, a.p), a.n); return { d: Math.abs(d), q: A.p, e: add(A.p, a.n, d), t: 'Plane to plane.' }; } return { ang: Math.acos(clamp(par, 0, 1)) * 180 / Math.PI, q: A.p, e: B.p, t: 'Angle between the two faces.' }; }
  const [f, c, F] = a.k === 0 ? [a, b, A] : [b, a, B]; if (f.k === 0 && ax(c) && par < 1e-3) { const d = dot(sub(c.p, f.p), f.n); return { d: Math.abs(d), q: add(c.p, f.n, -d), e: c.p, t: 'Center line to plane.' }; }
  const v = sub(B.p, A.p); return { d: len(v), q: A.p, e: B.p, t: `Between the two tapped points. ${xyz(v)}` };
}
function drawMeasure() { const o = meas[0].part.off, dotAt = q => { cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(q[0], q[1], 4, 0, 7); cx.fill(); }; if (meas.length < 2) { dotAt(toPx(add(meas[0].p, o))); return; } const r = measureCalc(), q = toPx(add(r.q, o)), e = toPx(add(r.e, meas[1].part.off)); line(q, e, 'rgba(18,30,24,.6)', 5); line(q, e, '#fff', 2.5); dotAt(q); dotAt(e); pill((q[0] + e[0]) / 2, (q[1] + e[1]) / 2 - 22, r.ang != null ? `${r.ang.toFixed(2)}°` : S.ver === 'part' ? `${(r.d / 25.4).toFixed(3)} in` : `${r.d.toFixed(2)} mm`); }

// ---------------------------------------------------------------- panels
const rebase = () => { const b = homeFit(S.ex), size = base.size / cam.zoom, tgt = add(base.tgt, cam.pan); base = b; cam.zoom = b.size / size; cam.pan = sub(tgt, b.tgt); };
const lb = x => (Math.round(x / 10) * 10).toLocaleString('en-US'), setText = T => T < 10 ? `${Math.round(T * 12)} in-lb` : `${Math.round(T)} ft-lb`;
function status() {
  if (S.ver === 'part') return D.name;
  if (S.ver === 'cell') return run ? run.say(S.t) : 'Loading the run'; const r = queue[0];
  if (S.ver === 'grip') return r?.k === 'flip' ? 'Pads turning' : r ? (r.to < G.turns ? 'Jaws closing' : 'Jaws opening') : G.flip > 1 ? 'Part turned over' : S.hold ? 'Holding at 106 lb a side' : `Jaws ${(opening(G) / 25.4).toFixed(2)} in apart`;
  const T = torque(); if (r?.k === 'dock') return 'Robot plug ' + (r.to ? 'going on' : 'coming off'); if (r) return T > 0 ? `${goal ? 'Tightening' : 'Easing off'}, ${setText(T)}` : goal ? gap() > 1.2 ? 'Jaw closing' : 'Pin feels the part' : 'Jaw opening'; return S.stroke > .99 ? `Clamped at ${setText(S.set)}` : S.stroke < .01 ? 'Jaw open 1/4 in' : T > 0 ? `Tightening, ${setText(T)}` : 'Jaw partly closed';
}
const say = (id, t) => { const n = $(id); if (n.textContent !== t) n.textContent = t; }, clockText = t => `${Math.floor(t / 6000)}:${String(Math.floor(t / 100) % 60).padStart(2, '0')}`;
function readout() {
  say('mass', status()); if (S.ver === 'cell') { if (!run) return; const r = $('tm'); r.value = S.t; fill(r); say('tmv', clockText(S.t)); say('sig', run.signal(S.t)); return; } if (S.ver !== 'drive') return;
  const f = at(S.set, 8); say('setv', setText(S.set)); say('r-force', f ? lb(f) + ' lb' : 'under 510 lb'); say('r-motor', Math.round(at(S.set, 1)) + '%'); say('r-cyc', S.power === 'plug' ? num(at(S.set, 6)) + ' s' : lb(at(S.set, 5))); say('r-cycl', S.power === 'plug' ? 'contact a cycle' : 'cycles a charge');
  const on = goal > .5; say('go', on ? 'Release' : 'Clamp'); $('go').setAttribute('aria-pressed', on);
}
// ---- the cell's player
function playing(on) { S.play = on; say('play', on ? 'Pause' : 'Play'); $('play').setAttribute('aria-pressed', on); en?.touch(); }
function goTo(t, play = S.play) { if (sel) pickPart(null); S.t = clamp(t, 0, run.end - 1); scene(); eye = null; if (S.follow) base = homeFit(0); readout(); applyCam(); playing(play); }
// ---- the gripper's controls
const GOPEN = 3.6, ghold = () => (GRIPPER.held(S.tooth)[1] + GRIP.step * S.tooth - GRIP.base) / GRIP.per;
function syncGrip() { if (S.ver !== 'grip') return; const r = $('gw'); r.value = G.turns * 100; fill(r); say('gwv', (opening(G) / 25.4).toFixed(2) + ' in'); say('grab', S.hold ? 'Let go' : 'Grip'); $('grab').setAttribute('aria-pressed', S.hold); $('over').disabled = !S.hold; $('tooth').value = S.tooth; fill($('tooth')); say('toothv', S.tooth); const [lo, hi] = GRIPPER.range(S.tooth); say('holds', `Fingers on tooth ${S.tooth} hold ${lo.toFixed(1)} to ${hi.toFixed(1)} in.`); press('gin', S.inside); say('mass', status()); }
function gripTo(hold) { S.hold = hold; const to = hold ? ghold() : Math.min(GRIP.full, ghold() + 1.75); if (calm.matches) { G.turns = to; if (!hold) G.flip = 0; queue = []; moved(); } else queue = [...(!hold && G.flip ? [{ k: 'flip', to: 0, ms: 700 }] : []), { k: 'turns', to, ms: 350 + 420 * Math.abs(to - G.turns) }]; syncGrip(); en.touch(); }
function flipOver() { const to = G.flip > 1 ? 0 : Math.PI; if (calm.matches) { G.flip = to; moved(); syncGrip(); } else queue = [{ k: 'flip', to, ms: 1900 }]; en.touch(); }
const syncStroke = () => { $('st').value = S.stroke * 1000; fill($('st')); $('stv').textContent = S.stroke < .005 ? 'Open' : torque() > 0 ? setText(torque()) : `${num((1 - closed()) * OPEN / LEAD, 1)} turns`; };
const SETS = [2, 3, 4, 5, 6, 7, 8, 9, ...Array.from({ length: 21 }, (_, i) => 10 + i)];
function syncSet() { $('set').value = SETS.indexOf(S.set); fill($('set')); readout(); syncStroke(); for (const b of $('power').children) b.setAttribute('aria-pressed', b.dataset.p === S.power); press('inside', S.inside); }
function list() {
  const box = $('list'); box.replaceChildren(); for (const g of [...new Set(ITEMS.map(i => i.g))]) { box.append(el('h3', { textContent: g })); const ul = el('ul'); for (const it of ITEMS.filter(i => i.g === g)) { const real = it.ids.length > 0, on = real && !S.hidden.includes(it.n) && (!S.only || S.only === it.n), hex = real ? finOf(byId[it.ids[0]] || { it, id: it.ids[0] }).hex : '#888', open = real && sel?.part.it === it; const eye = el('button', { type: 'button', className: 'eye', disabled: !real, ariaLabel: `${on ? 'Hide' : 'Show'} ${it.n}`, onclick: () => { if (S.only) S.only = null; S.hidden = S.hidden.includes(it.n) ? S.hidden.filter(x => x !== it.n) : [...S.hidden, it.n]; list(); refresh(); } }); eye.setAttribute('aria-pressed', on); eye.style.setProperty('--c', hex);
    ul.append(el('li', { className: `${open ? 'sel' : ''} ${on || !real ? '' : 'off'}` }, eye, el('button', { type: 'button', className: 'nm', disabled: !real, onclick: () => { S.hidden = S.hidden.filter(x => x !== it.n); if (S.only && S.only !== it.n) S.only = null; pickPart(sel?.part.it === it ? null : byId[it.ids[0]], null, true); } }, it.n, el('small', { textContent: it.spec })), el('span', { className: 'wt' }, it.q > 1 ? `x ${it.q}` : '', el('small', { textContent: it.buy || '' }))));
    if (open && sel.quiet) ul.append(el('li', { className: 'more' }, el('div', { className: 'mt' }, el('p', { textContent: [it.shop, facts(byId[it.ids[0]], { ...it, buy: null }) + (facts(byId[it.ids[0]], { ...it, buy: null }) ? '.' : '')].filter(Boolean).join(' ') }), buyAt(it)), el('button', { type: 'button', textContent: S.only === it.n ? 'Show the rest' : 'Show only this', onclick: () => { S.only = S.only === it.n ? null : it.n; list(); reframe(true); } }))); } box.append(ul); }
  $('note').textContent = D.note;
}
function checks() {
  $('checks').replaceChildren(...NOTES.map((c, i) => { const open = i === S.check, b = el('button', { type: 'button', textContent: c.t, onclick: () => openCheck(open ? -1 : i) }); b.setAttribute('aria-expanded', open); const li = el('li', {}, b); if (open) li.append(el('div', {}, ...c.p.map(t => el('p', { textContent: t })))); return li; }));
}
const showOpen = () => { const o = $('checks').querySelector('[aria-expanded=true]'), q = $('p-checks'); if (o) q.scrollTop = o.getBoundingClientRect().top - q.getBoundingClientRect().top + q.scrollTop - 6; };
function openCheck(i, move = true) {
  const was = S.check; S.check = i; const c = chk(); if (c) { sel = null; meas = []; S.only = null; S.hidden = []; queue = []; dock = 0; } if (S.ver === 'cell') { if (c) { setFollow(false); S.t = run.when(c.at[0], c.at[1]) + c.at[2] * 100; playing(false); readout(); } else if (was >= 0) setFollow(true); } if (S.ver === 'drive') { S.stroke = c ? 1 : 0; goal = S.stroke; syncStroke(); } if (S.ver === 'grip') { G.flip = c?.flip || 0; S.hold = !!c; G.turns = c ? ghold() : GOPEN; syncGrip(); }
  checks(); list(); refresh(); rebase(); card(); measureStage(); showOpen(); if (move) { if (c) fly(lookAt(c.look, 0), 900); else if (was >= 0) fly({ ...homeView(0), ex: 0 }, 700); }
}
const homeView = ex => { const k = smooth(0, 1, ex), h = homeA(), o = openA(); return { az: h.az + (o.az - h.az) * k, el: h.el + (o.el - h.el) * k, zoom: 1, pan: [0, 0, 0], fov: LENS }; };
const press = (id, on) => $(id).setAttribute('aria-pressed', on), fill = r => r.style.setProperty('--v', (r.value - r.min) / (r.max - r.min) * 100 + '%');
const nameBtn = () => { $('names').style.visibility = S.ex > .3 ? '' : 'hidden'; };
function syncEx() { $('ex').value = S.ex * 100; fill($('ex')); nameBtn(); }
function cutRange() { const b = { lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] }; for (const p of parts) if (p.vis || p.nocut) for (let k = 0; k < 3; k++) { b.lo[k] = Math.min(b.lo[k], p.box[0][k] + p.off[k]); b.hi[k] = Math.max(b.hi[k], p.box[1][k] + p.off[k]); } return b; }
const CUTN = ['X', 'Y', 'Z'], cutSay = c => S.ver === 'part' ? `${CUTN[c.ax]} ${(c.at / 25.4).toFixed(2)} in` : `${CUTN[c.ax]} ${c.at.toFixed(1)}`;
function syncCut() { const c = S.cut, r = $('at'); for (const b of $('axes').children) b.setAttribute('aria-pressed', b.dataset.cut === (c ? c.key : '')); r.disabled = !c; $('flip').disabled = !c; if (c) { const b = cutRange(); r.min = b.lo[c.ax]; r.max = b.hi[c.ax]; r.step = .05; r.value = c.at; $('atv').textContent = cutSay(c); } else $('atv').textContent = 'Off'; fill(r); }
function tab(k) {
  if (S.check >= 0 && k !== 'checks') openCheck(-1, S.ver === 'cell'); const was = S.tab, mine = HOME_TAB[S.ver]; if (was === 'measure' && k !== 'measure') { meas = []; measureText(); } S.tab = k; for (const t of $('tabs').children) { const on = t.id === 't-' + k; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; $('p-' + t.id.slice(2)).hidden = !on; } sel = null; if (S.mark) { S.mark = null; marks(); } list(); if (k === 'measure') { queue = []; dock = 0; moved(); syncStroke(); } if (k !== 'section' && S.cut) { S.cut = null; syncCut(); } card(); measureStage();
  if (k === 'section') { if (!S.cut) setCut(Object.keys(D.cuts)[0]); } else if (k === 'explode') { refresh(); rebase(); if (S.ex < .01) fly({ ...homeView(1), ex: 1 }, 1500); else applyCam(); } else if (S.ver !== 'cell' && (k === mine || was === 'section' || was === 'explode' || was === 'checks')) { refresh(); rebase(); fly({ ...homeView(0), ex: 0 }, S.ex > .01 ? 1100 : 600); } if (S.ver === 'cell' && k !== 'checks') { setFollow(true); if (was === 'checks' && !calm.matches) playing(true); } refresh();
}
function setCut(key) { if (!key) { S.cut = null; syncCut(); refresh(); rebase(); fly(homeView(S.ex), 600); return; } const q = D.cuts[key]; if (S.ex > .01) { S.ex = 0; syncEx(); } S.cut = { key, ax: q.ax, at: q.at, side: q.side }; refresh(); syncCut(); rebase(); if (q.look) { fly({ ...lookAt({ ...q.look, az: q.az, el: q.el, fov: FLAT }, 0) }, 800); return; } const b = base, f = fit(q.az, q.el, 0, FLAT, 1.16); fly({ az: q.az, el: q.el, zoom: b.size / f.size, pan: sub(f.tgt, b.tgt), fov: FLAT }, 800); }

// ---------------------------------------------------------------- loading and switching robots
const geos = {};
async function load() { // each model is fetched once. mesh names get the model in front so all can stay on the graphics card
  const k = S.ver, d = D; if (k === 'part' && !geos.part) { $('load').hidden = false; $('loadtext').textContent = 'Loading the part'; $('bar').style.setProperty('--p', 40); await solids(); } if (!geos[k]) {
    $('load').hidden = false; $('loadtext').textContent = 'Loading the solids'; $('bar').style.setProperty('--p', 0); let extra = 0; const bar = n => { if (S.ver === k) $('bar').style.setProperty('--p', clamp((n + extra) / d.bytes * 100, 0, 100)); };
    const play = d.run ? fetch(d.run).then(r => { if (!r.ok) throw new Error('run file ' + r.status); return r.json(); }) : null, g = await loadGeometry(d.file, bar); geos[k] = { run: await play, inst: g.inst.map(([id, m, f, t]) => [id, k + m, f, t]), meshes: Object.fromEntries(Object.entries(g.meshes).map(([m, v]) => [k + m, v])) };
  }
  if (S.ver === k) { geo = geos[k]; $('load').hidden = true; } return S.ver === k;
}
let fetching = null;
async function solids() { // the single parts, shared by the page that shows them all and the view of one
  if (!geos.part) { fetching = fetching || loadGeometry('made.json').catch(e => { fetching = null; throw e; }); const g = await fetching; geos.part = { run: null, inst: g.inst.map(([id, m, f, t]) => [id, 'part' + m, f, t]), meshes: Object.fromEntries(Object.entries(g.meshes).map(([m, v]) => ['part' + m, v])) }; }
  return geos.part;
}
const lit = () => { for (const b of $('bots').children) b.setAttribute('aria-pressed', b.dataset.ver === (manual ? 'manual' : lay?.on || S.ver === 'part' ? 'parts' : S.ver)); press('vise', parts.length ? viseOn() : S.vise); $('mass').hidden = S.ver !== 'part' && S.tab !== HOME_TAB[S.ver] && !(S.ver === 'cell' && S.tab === 'parts'); };
let manual = false;
function setVise(on) { S.vise = on; lit(); if (!parts.length) return; if (S.tab === 'explode') { tab(HOME_TAB[S.ver]); return; } refresh(); rebase(); fly(homeView(S.ex), 600); }

function verUI() { // everything on the page that differs between the models
  $('size').textContent = D.size; $('r-motorl').textContent = DRIVE.D.peak; $('axes').replaceChildren(...[...Object.entries(D.cuts).map(([k, c]) => [k, c.n]), ['', 'Off']].map(([k, n]) => { const b = el('button', { type: 'button', textContent: n }); b.dataset.cut = k; b.setAttribute('aria-pressed', 'false'); return b; }));
  for (const t of $('tabs').children) t.hidden = !D.tabs.includes(t.id.slice(2)); $('vise').hidden = S.ver === 'cell' || S.ver === 'part'; $('hop').hidden = S.ver !== 'part'; for (const b of $('views').children) if (b.dataset.for) b.hidden = b.dataset.for !== (S.ver === 'part' ? 'part' : 'model'); stage.classList.toggle('single', S.ver === 'part'); $('vise').textContent = D.bgName || 'Vise'; for (const k in spans) { spans[k].remove(); delete spans[k]; } checks(); lit();
}
async function setVer(k) {
  if (!VERS[k]) return; if (k === S.ver && parts.length) return; const keep = VERS[k].D.tabs.includes(S.tab) && S.tab !== 'checks' ? S.tab : HOME_TAB[k]; queue = []; dock = goal = S.stroke = 0; anim = coast = sel = eye = null; meas = []; Object.assign(G, { turns: GOPEN, flip: 0 }); Object.assign(S, { ver: k, check: -1, mark: null, cut: null, hidden: [], only: null, ex: 0, hold: false, follow: k === 'cell' }); use(k); $('card').hidden = true; en.clip = null; en.faceSel = null; en.lines = []; parts = en.parts = []; byId = {}; showTab(keep); verUI(); measureText(); $('mass').textContent = '';
  try { if (!await load()) return false; } catch (e) { $('load').hidden = false; $('loadtext').textContent = 'The model file did not load. Check the connection and reload the page.'; return false; }
  build(); refresh(); base = homeFit(0); Object.assign(cam, homeView(0)); applyCam(); syncEx(); syncCut(); syncSet(); syncGrip(); press('follow', S.follow); readout(); list(); if (keep === 'section') setCut(Object.keys(D.cuts)[0]); if (keep === 'explode') { S.ex = .001; fly({ ...homeView(1), ex: 1 }, 1500); } refresh(); step.t = 0; en.touch(); return true;
}
const showTab = k => { S.tab = k; for (const t of $('tabs').children) { const on = t.id === 't-' + k; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; $('p-' + t.id.slice(2)).hidden = !on; } };

// ---------------------------------------------------------------- which page is open: a model or the manual. the address after # says which
const ROUTE = { cell: 'cell', drive: 'drive', gripper: 'grip' }, NAME = { cell: 'cell', drive: 'drive', grip: 'gripper', parts: 'parts', manual: 'manual' };
const rest = on => { if (en) en.hold = on; $('app').classList.toggle('reading', on); }; // the viewer stops drawing while a page covers it
function showManual(on, at) { manual = on; $('manual').hidden = !on; rest(on); lit(); if (on) { const n = at && at !== 'manual' ? $(at) : null; if (n) n.scrollIntoView({ block: 'start' }); else $('manual').scrollTop = 0; } else if (en) { step.t = 0; size(); en.touch(); } }
async function route() {
  const h = location.hash.slice(1), n = h && document.getElementById(h), id = h.startsWith('part-') && h.slice(5).toUpperCase(), one = id && en && MADE.some(m => m.id === id);
  if (h === 'manual' || n && $('manual').contains(n)) { if (lay?.on) showParts(false); showManual(true, h); return true; } if (manual) showManual(false);
  if (h === 'parts' || id && !one) { await showParts(true); return true; } if (lay?.on) showParts(false, one); if (!en) return true; return one ? openPart(id) : setVer(ROUTE[h] || 'cell');
}
// ---- every part on one page, and one of them on its own
let lay = null;
async function showParts(on, next) {
  if (!on) { lay.hide(); rest(false); $('load').className = en ? '' : 'still'; if (en && !next) { en.bg = BG; en.fix = D?.bound || null; en.unit = S.ver === 'part' && parts[0] ? unitOf(parts[0].mesh) : 1; en.fill = S.ver === 'part' ? .35 : 0; en.parts = parts; W = H = 0; measureStage(); if (parts.length) { refresh(); applyCam(); } step.t = 0; } else if (en) { en.bg = BG; W = H = 0; measureStage(); } lit(); return; }
  lay = lay || bench({ root: $('bench'), made: MADE, ground: rgbOut('#52665c'), calm, open: id => { if (en) location.hash = 'part-' + id.toLowerCase(); } }); rest(true); lay.show(null); lit(); if (!en) { say('how', 'This browser can’t draw 3D, so these are still pictures.'); $('turn').hidden = true; return; }
  try { const g = await solids(); en.upload(g.meshes); if (lay.on) lay.show(en, g.meshes); } catch (e) { say('benchsay', 'The parts did not load. Check the connection and reload the page.'); }
}
const tie = s => s.replace(/(\d) (in|mm|lb|ft)\b/g, '$1\u00a0$2').replace(/\bR (\d)/g, 'R\u00a0$1'); // numbers stay with their unit
const SAYS = { cut: 'Takes care', fit: 'Has to fit', save: 'Could be easier' }, WORD = { T: 'top', B: 'bottom', F: 'front', K: 'back', L: 'left', R: 'right' }, Q = Math.PI / 2;
const SEE = { T: [-1.2, 1.02], B: [-1.2, -1.02], F: [-Q + .34, .36], K: [Q + .34, .36], L: [Math.PI + .34, .36], R: [.34, .36] }; // a little off each side, so depth shows
function partModel(m) { // a single part, told to the viewer the way the big models are
  const g = geos.part.meshes['part' + m.id], lo = g.lo, hi = g.hi, c = mul(add(lo, hi), .5), own = [lo, hi], iso = { az: -1.05, el: .62 };
  PART.ITEMS = [{ g: 'Part', n: m.n, ids: [m.id], fin: 'alu', look: finish(m.mat), q: m.q, spec: m.mat, ex: () => [] }];
  PART.D = { name: m.n, info: m, file: 'made.json', size: m.size.map(x => (x / 25.4).toFixed(2)).join(' x ') + ' in', front: m.id, tabs: ['part', 'section', 'measure'], shell: [], home: iso, open: iso, viseFit: [], call: [], note: '',
    views: { top: [-Q, Q], bottom: [-Q, -Q], front: [-Q, 0], back: [Q, 0], left: [Math.PI, 0], right: [0, 0] },
    cuts: { x: { n: 'X', ax: 0, at: c[0], side: 1, az: 0, el: .04, vise: true, own, marks: [] }, y: { n: 'Y', ax: 1, at: c[1], side: -1, az: -Q, el: .04, vise: true, own, marks: [] }, z: { n: 'Z', ax: 2, at: c[2], side: 1, az: -Q, el: Q, vise: true, own, marks: [] } } };
}
async function openPart(id) {
  const m = MADE.find(x => x.id === id); await solids(); partModel(m); if (S.ver === 'part') S.ver = ''; else S.tab = 'part'; if (await setVer('part') === false) return false; about(m); return true;
}
function about(m) {
  const i = MADE.indexOf(m), n = MADE.length; for (const [b, d] of [['prev', -1], ['next', 1]]) { const o = MADE[(i + d + n) % n]; $(b).dataset.go = o.id.toLowerCase(); $(b).setAttribute('aria-label', (d < 0 ? 'Previous part: ' : 'Next part: ') + o.n); }
  const row = (a, b) => el('div', {}, el('dt', { textContent: a }), el('dd', { textContent: b })), from = [...m.cuts].map(k => WORD[k]), list = from.length > 1 ? from.slice(0, -1).join(', ') + ' and ' + from.at(-1) : from[0];
  $('facts').replaceChildren(row('Material', m.mat + (m.alt ? `, ${m.alt}` : '')), row('Min stock', m.stock), ...(m.keep ? [row('Stays as is', m.keep[0].toUpperCase() + m.keep.slice(1))] : []), row('Finished', m.fin), row('Make', String(m.q)), row('How', m.how + (from.length ? `, from the ${list}` : '')));
  marks();
}
function marks() { // the notes and the holes. tap one and its faces light up
  if (S.ver !== 'part') return; const m = D.info, out = [], li = (o, ...kids) => { const b = el('button', { type: 'button', onclick: () => mark(o) }, ...kids); b.setAttribute('aria-pressed', S.mark === o); return el('li', {}, b); };
  for (const k of ['cut', 'fit', 'save']) { const L = m.notes.filter(x => x.k === k); if (L.length) out.push(el('h3', { textContent: SAYS[k] }), el('ul', {}, ...L.map(o => li(o, tie(o.t))))); }
  if (m.holes.length) out.push(el('h3', { textContent: 'Holes' }), el('ul', {}, ...m.holes.map(o => li(o, el('b', { textContent: o.q > 1 ? o.q + ' x ' : '' }), tie(o.t) + '.'))));
  $('look').replaceChildren(...out);
}
function mark(o) {
  S.mark = S.mark === o ? null : o; sel = null; meas = []; marks(); card(); refresh(); if (!S.mark) { fly({ ...homeView(0) }, 600); return; } const g = parts[0].mesh, lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9];
  for (const [a, b] of o.f.map(faceBox)) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], a[k]); hi[k] = Math.max(hi[k], b[k]); }
  const at = mul(add(lo, hi), .5), r = clamp(len(sub(hi, lo)) / 2 * 1.35, g.R * .30, g.R * 1.02), [az, e] = SEE[o.v]; fly({ ...lookAt({ az, el: e, at, r, fov: LENS }, 0) }, 800);
}
async function see(ver, note) { if (lay?.on) showParts(false); if (location.hash !== '#' + NAME[ver]) history.replaceState(null, '', '#' + NAME[ver]); showManual(false); if (S.ver !== ver || !parts.length) await setVer(ver); if (note >= 0) { tab('checks'); openCheck(note); } }

// ---------------------------------------------------------------- touch, mouse, keys
const P = new Map(); let pinch = null, tapT = 0, tapAt = [0, 0];
const local = e => { const r = gl.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
const pan = (dx, dy) => { const s = 2 * base.size / cam.zoom / H, b = en.basis(); cam.pan = add(add(cam.pan, b.r, -dx * s), b.u, dy * s); };
const zoomAt = (f, x, y) => { const z = clamp(cam.zoom * f, .4, 60), s0 = base.size / cam.zoom, s1 = base.size / z, b = en.basis(), sh = en.shift, X = (x / W * 2 - 1) * W / H, Y = 1 - y / H * 2 - sh[1]; cam.pan = add(add(cam.pan, b.r, X * (s0 - s1)), b.u, Y * (s0 - s1)); cam.zoom = z; };
function orbit(dx, dy) { if (cam.fov < LENS * .9) cam.fov = Math.min(LENS, cam.fov * 1.22); cam.az -= dx * .0082; cam.el = clamp(cam.el + dy * .0082, -Math.PI / 2, Math.PI / 2); }
gl.addEventListener('pointerdown', e => { if (!parts.length) return; gl.setPointerCapture(e.pointerId); const [x, y] = local(e); P.set(e.pointerId, { x, y, sx: x, sy: y, t: e.timeStamp, pan: e.button > 0 || e.shiftKey, v: [0, 0], moved: false }); anim = null; coast = null; pinch = null; });
gl.addEventListener('pointermove', e => {
  const p = P.get(e.pointerId); if (!p) return; const [x, y] = local(e), dx = x - p.x, dy = y - p.y; if (!p.moved && Math.hypot(x - p.sx, y - p.sy) < 7) return; p.moved = true; p.x = x; p.y = y;
  if (P.size === 1) { if (p.pan) pan(dx, dy); else { orbit(dx, dy); const dt = Math.max(1, e.timeStamp - (p.lt || e.timeStamp - 16)); p.v = [p.v[0] * .6 - dx * .0082 / dt * .4, p.v[1] * .6 + dy * .0082 / dt * .4]; p.lt = e.timeStamp; } applyCam(); }
  else if (P.size === 2) { const [a, b] = [...P.values()]; a.moved = b.moved = true; const d = Math.hypot(a.x - b.x, a.y - b.y), m = [(a.x + b.x) / 2, (a.y + b.y) / 2]; if (pinch) { if (d > 8) zoomAt(d / pinch.d, m[0], m[1]); pan(m[0] - pinch.m[0], m[1] - pinch.m[1]); applyCam(); } pinch = { d: Math.max(d, 8), m }; }
});
const lift = e => {
  const p = P.get(e.pointerId); if (!p) return; P.delete(e.pointerId); pinch = null; for (const q of P.values()) { q.sx = q.x; q.sy = q.y; q.v = [0, 0]; } if (e.type !== 'pointerup') return; if (p.moved) { if (!P.size && !p.pan && e.timeStamp - (p.lt || 0) < 60 && Math.hypot(...p.v) > 2e-4 && !calm.matches) { coast = p.v.map(v => clamp(v, -.006, .006)); en.touch(); } return; }
  if (P.size) return; const now = e.timeStamp, dbl = now - tapT < 320 && Math.hypot(p.x - tapAt[0], p.y - tapAt[1]) < 24; tapT = dbl ? 0 : now; tapAt = [p.x, p.y]; const h = en.pick(p.x, p.y);
  if (dbl) { if (S.ver === 'cell' && S.follow) setFollow(false); if (h) { const s = base.size / cam.zoom; fly({ pan: sub(h.hit, base.tgt), zoom: Math.min(60, base.size / Math.min(s * .5, 60)) }, 450); } else view('iso'); return; }
  if (S.tab === 'measure') { if (h) measureTap(h); return; } pickPart(h ? h.part : null, h && !h.cap && S.ver !== 'cell' ? h.face : null);
};
gl.addEventListener('pointerup', lift); gl.addEventListener('pointercancel', lift); gl.addEventListener('contextmenu', e => e.preventDefault());
gl.addEventListener('wheel', e => { e.preventDefault(); if (!parts.length) return; anim = null; const [x, y] = local(e); zoomAt(Math.exp(-e.deltaY * (e.deltaMode ? .05 : e.ctrlKey ? .01 : .0016)), x, y); applyCam(); }, { passive: false });
for (const t of ['gesturestart', 'gesturechange']) stage.addEventListener(t, e => e.preventDefault());
gl.addEventListener('keydown', e => { const k = { ArrowLeft: [-28, 0], ArrowRight: [28, 0], ArrowUp: [0, -28], ArrowDown: [0, 28] }[e.key]; if (k) { orbit(...k); applyCam(); } else if (e.key === '+' || e.key === '=') { zoomAt(1.2, W / 2, H / 2); applyCam(); } else if (e.key === '-') { zoomAt(1 / 1.2, W / 2, H / 2); applyCam(); } else if (e.key === 'Escape') pickPart(null); else return; e.preventDefault(); });

// ---------------------------------------------------------------- controls
$('bots').addEventListener('click', e => { const k = e.target.dataset?.ver; if (!k) return; if (location.hash === '#' + NAME[k]) route(); else location.hash = NAME[k]; }); addEventListener('hashchange', route);
$('manual').addEventListener('click', e => { const b = e.target.closest('[data-see]'); if (b) { const [v, n] = b.dataset.see.split(' '); see(v, n === undefined ? -1 : +n); } });
const toc = [...$('toc').children], secs = toc.map(a => $(a.hash.slice(1))); let here = -2;
function markToc() { const y = $('manual').scrollTop + 132; let i = -1; secs.forEach((s, k) => { if (s.offsetTop <= y) i = k; }); if (i === here) return; here = i; toc.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); $('toc').scrollTo({ left: i < 0 ? 0 : toc[i].offsetLeft - 40, behavior: calm.matches ? 'auto' : 'smooth' }); }
$('manual').addEventListener('scroll', markToc, { passive: true });
$('vise').addEventListener('click', () => setVise(!viseOn()));
$('hop').addEventListener('click', e => { const b = e.target.closest('button'); if (b) location.hash = b.dataset.go ? 'part-' + b.dataset.go : 'parts'; });
$('views').addEventListener('click', e => { const k = e.target.dataset?.view; if (k && parts.length) { if (S.check >= 0) openCheck(-1, false); if (S.cut && S.ver !== 'part') { S.cut = null; syncCut(); refresh(); } if (S.ver === 'cell' && k === 'iso') { setFollow(false); fly(homeView(0)); } else view(k); } });
$('tabs').addEventListener('click', e => { const b = e.target.closest('[role=tab]'); if (b) tab(b.id.slice(2)); });
$('tabs').addEventListener('keydown', e => { const t = [...$('tabs').children].filter(x => !x.hidden), i = t.findIndex(x => x.id === 't-' + S.tab), d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (d) { const n = t[(i + d + t.length) % t.length]; tab(n.id.slice(2)); n.focus(); } });
$('ex').addEventListener('input', e => { if (!parts.length) return; anim = null; explodeTo(e.target.value / 100); fill(e.target); nameBtn(); });
function explodeTo(x) { // keep every part in frame while it opens: follow the set turn if the camera is still on it, else hold the angle the person chose
  const [a, b] = along(S.ex), on = Math.abs(near(a, cam.az) - a) < .02 && Math.abs(cam.el - b) < .02, f0 = fit(cam.az, cam.el, S.ex, cam.fov), rel = base.size / cam.zoom / f0.size, off = sub(add(base.tgt, cam.pan), f0.tgt);
  S.ex = x; refresh(); base = homeFit(x); if (on) { const [c, d] = along(x); cam.az = near(cam.az, c); cam.el = d; }
  const f = fit(cam.az, cam.el, x, cam.fov); cam.zoom = base.size / (f.size * rel); cam.pan = add(sub(f.tgt, base.tgt), mul(off, rel > .7 ? .5 : 1)); applyCam();
}
$('go').addEventListener('click', () => { if (parts.length) runTo(goal > .5 ? 0 : 1); });
$('st').addEventListener('input', e => { if (!parts.length) return; queue = []; dock = 0; S.stroke = e.target.value / 1000; goal = S.stroke > .99 ? 1 : 0; moved(); syncStroke(); en.touch(); });
$('set').addEventListener('input', e => { S.set = SETS[+e.target.value]; syncSet(); if (parts.length) { moved(); en.touch(); } });
$('power').addEventListener('click', e => { const p = e.target.dataset?.p; if (!p) return; S.power = p; queue = []; dock = 0; syncSet(); if (parts.length) { refresh(); rebase(); fly(homeView(S.ex), 500); } });
$('inside').addEventListener('click', () => { S.inside = !S.inside; press('inside', S.inside); refresh(); });
$('names').addEventListener('click', () => { S.names = !S.names; press('names', S.names); en.touch(); });
$('axes').addEventListener('click', e => { const a = e.target.dataset?.cut; if (a !== undefined && parts.length) setCut(a); });
$('flip').addEventListener('click', () => { if (S.cut) { S.cut.side *= -1; refresh(); } });
$('at').addEventListener('input', e => { if (!S.cut) return; S.cut.at = +e.target.value; $('atv').textContent = cutSay(S.cut); fill(e.target); refresh(); });
$('all').addEventListener('click', () => { S.hidden = []; S.only = null; list(); reframe(true); card(); }); $('mclear').addEventListener('click', () => { meas = []; measureText(); refresh(); });
$('play').addEventListener('click', () => { if (run) playing(!S.play); });
$('tm').addEventListener('input', e => { if (run) { S.t = +e.target.value; scene(); readout(); en.touch(); } });
$('speed').addEventListener('click', e => { const v = +e.target.dataset?.x; if (v) { S.speed = v; syncSpeed(); playing(true); } });
$('follow').addEventListener('click', () => { if (run) setFollow(!S.follow); });
$('jumps').addEventListener('click', e => { const j = e.target.dataset?.j; if (j && run) { const [, code, nth] = CELL.JUMPS[+j]; goTo(run.when(code, nth) - (code === 16 ? 0 : 60), !calm.matches); } });
const syncSpeed = () => { for (const b of $('speed').children) b.setAttribute('aria-pressed', +b.dataset.x === S.speed); };
$('gw').addEventListener('input', e => { if (!parts.length) return; queue = []; G.turns = e.target.value / 100; S.hold = Math.abs(G.turns - ghold()) < .02; if (!S.hold) G.flip = 0; moved(); syncGrip(); en.touch(); });
$('grab').addEventListener('click', () => { if (parts.length) gripTo(!S.hold); }); $('over').addEventListener('click', () => { if (parts.length && S.hold) flipOver(); });
$('tooth').addEventListener('input', e => { if (!parts.length) return; S.tooth = G.tooth = +e.target.value; if (S.hold) G.turns = ghold(); queue = []; refresh(); moved(); syncGrip(); en.touch(); });
$('gin').addEventListener('click', () => { S.inside = !S.inside; press('inside', S.inside); press('gin', S.inside); refresh(); });

// ---------------------------------------------------------------- start
const BG = [rgbOut('#73897e'), rgbOut('#3c4d45')];
function measureStage() { if (!en || lay?.on) return false; const r = stage.getBoundingClientRect(), w = Math.max(50, r.width), h = Math.max(50, r.height); if (w === W && h === H) return false; W = w; H = h; const d = Math.min(devicePixelRatio || 1, 2); en.resize(W * d, H * d); if (parts.length) { base = homeFit(S.ex); applyCam(); } return true; }
function size() { if (!en || !measureStage() || anim || !chk()) return; const v = lookAt(chk().look, 0); cam.zoom = v.zoom; cam.pan = v.pan; applyCam(); }
async function start(saved) {
  $('jumps').replaceChildren(...CELL.JUMPS.map(([t], i) => { const b = el('button', { type: 'button', textContent: t }); b.dataset.j = i; return b; })); syncSpeed(); S.play = !calm.matches; if (calm.matches) S.t = 3050; const h = location.hash.slice(1), s = saved && saved.v === 3 && saved.S?.ver !== 'part' && VERS[saved.S?.ver] && saved.S, first = ROUTE[h] || (s ? s.ver : 'cell'); if (s) { Object.assign(S, s, { check: -1, mark: null, ex: 0, cut: null, hold: false }); G.tooth = S.tooth = clamp(+S.tooth || 0, 0, GRIP.last); } S.ver = first; use(first); if (!D.tabs.includes(S.tab) || S.tab === 'checks') S.tab = HOME_TAB[first]; S.follow = first === 'cell';
  try { en = new Engine(gl, { onFrame: overlay }); en.bg = BG; en.manual = !!window.__still; } catch (e) { $('load').hidden = false; $('loadtext').textContent = 'This browser cannot draw the live model (it needs WebGL 2), so here is a still of it. The manual works as usual.'; $('bar').hidden = true; stage.prepend(el('img', { id: 'poster', src: 'poster.jpg', alt: 'Two vises, two trays and the gripper on the table of the mill' })); gl.hidden = ov.hidden = $('dock').hidden = $('views').hidden = true; $('load').className = 'still'; $('mass').textContent = ''; for (const b of $('bots').children) b.hidden = b.dataset.ver === 'drive' || b.dataset.ver === 'grip'; for (const b of document.querySelectorAll('.see')) b.hidden = true; route(); return; }
  en.step = step; window.viewer = { en, S, G, get cam() { return cam; }, get base() { return base; }, get queue() { return queue; }, get run() { return run; }, get lay() { return lay; }, mark, openPart, fly, refresh, tab, openCheck, view, size, setCut, setVise, setVer, runTo, gripTo, flipOver, goTo, playing, setFollow, scene, see, parts: () => parts }; W = H = 0; new ResizeObserver(size).observe(stage); measureStage(); const own = /^part/.test(h); if (own) { verUI(); playing(S.play); await route(); return; } route();
  showTab(S.tab); verUI(); syncSet(); list(); try { if (!await load()) return; } catch (e) { $('load').hidden = false; $('loadtext').textContent = 'The model file did not load. Check the connection and reload the page.'; return; }
  build(); refresh(); base = homeFit(0); Object.assign(cam, homeView(0)); refresh(); applyCam(); syncEx(); syncCut(); syncGrip(); press('follow', S.follow); playing(S.play); readout(); list(); measureText(); press('names', S.names); if (S.tab === 'section') setCut(Object.keys(D.cuts)[0]);
}
// v goes up when parts or settings are renamed, so settings handed over by an older open page are dropped
const hot = window.claude?.hot; hot?.snapshot?.(() => ({ v: 3, S: { ...S } })); if (hot?.ready) hot.ready(start); else start(hot?.data ?? null);
