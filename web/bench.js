// The parts page: every made part on one page, lying on the bench.
// The viewer's own engine draws them, one after the other, and each picture is copied into its part's own canvas.
import { add, mul, dot, cross, clamp, rgbOut } from './engine.js';
import { FIN } from './common.js';

const H = Math.PI / 2, LENS = .46, SOFT = .24, REST = 40, ID = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
// where you stand: angle round the part, angle above it, lens. a little off each side, so you see how deep things are
export const SIDES = { iso: [-1.05, .66, LENS], top: [-H + .15, 1.27, SOFT], bottom: [-H + .15, -1.27, SOFT], front: [-H + .26, .26, SOFT], back: [H + .26, .26, SOFT], left: [Math.PI + .26, .26, SOFT], right: [.26, .26, SOFT] };
// what each material looks like
export const finish = m => /7075/.test(m) ? FIN.alu2 : /6061/.test(m) ? FIN.alu : /17-4|303|304/.test(m) ? FIN.ss : /bronze/.test(m) ? FIN.bronze : /Polyc/.test(m) ? FIN.clear : /Acetal/.test(m) ? FIN.natural : /ABS/.test(m) ? FIN.grey : FIN.steel;
export const unitOf = mesh => clamp(mesh.R / 90, .04, 1);

// outermost points of a solid, enough to frame it from any side
export function hull(m) {
  if (m.sup) return m.sup; const P = m.pos, n = m.nv, got = new Set();
  for (let i = 0; i < 96; i++) { const z = 1 - 2 * (i + .5) / 96, a = i * 2.39996323, q = Math.sqrt(1 - z * z), x = q * Math.cos(a), y = q * Math.sin(a); let b = -9e9, j = 0; for (let v = 0; v < n; v++) { const d = P[v * 3] * x + P[v * 3 + 1] * y + P[v * 3 + 2] * z; if (d > b) { b = d; j = v; } } got.add(j); }
  return m.sup = [...got].map(j => [P[j * 3], P[j * 3 + 1], P[j * 3 + 2]]);
}
// the smallest view that holds the part from this side
function frame(pts, az, el, fov, ratio, margin) {
  const ce = Math.cos(el), se = Math.sin(el), ca = Math.cos(az), sa = Math.sin(az), r = [-sa, ca, 0], f = [-ce * ca, -ce * sa, -se], u = cross(r, f), T = Math.tan(fov / 2), Q = pts.map(p => [dot(p, r), dot(p, u), dot(p, f)]);
  const lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (const q of Q) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q[i]); hi[i] = Math.max(hi[i], q[i]); }
  const c = lo.map((x, i) => (x + hi[i]) / 2); let size = Math.max((hi[1] - lo[1]) / 2, (hi[0] - lo[0]) / 2 / ratio);
  for (let k = 0; k < 4; k++) { const d = size / T; let x0 = 9e9, x1 = -9e9, y0 = 9e9, y1 = -9e9; for (const q of Q) { const w = Math.max(.2, 1 + (q[2] - c[2]) / d), x = (q[0] - c[0]) / w, y = (q[1] - c[1]) / w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } c[0] += (x0 + x1) / 2; c[1] += (y0 + y1) / 2; size = Math.max((y1 - y0) / 2, (x1 - x0) / 2 / ratio) * margin; }
  return { tgt: add(add(mul(r, c[0]), u, c[1]), f, c[2]), size };
}

export function bench({ root, made, ground, open, calm }) {
  const tiles = [...root.querySelectorAll('[data-part]')].map(li => { const cv = li.querySelector('canvas'), t = { id: li.dataset.part, li, cv, cx: cv.getContext('2d'), rule: li.querySelector('.rule'), info: made.find(m => m.id === li.dataset.part), cam: [...SIDES.iso], part: null, seen: false, dirty: true, n: 0 }; hands(t); return t; });
  const byId = Object.fromEntries(tiles.map(t => [t.id, t])); let en = null, on = false, raf = 0, job = null, w = 0, h = 0, dpr = 1, side = 'iso', slow = 1, last = 0;
  const ask = () => { if (on && en && !raf) raf = requestAnimationFrame(tick); }, wake = t => { t.dirty = true; t.n = 0; ask(); };

  // ---- drawing
  function set(t) {
    const p = t.part, [az, el, fov] = t.cam, f = frame(hull(p.mesh), az, el, fov, w / h, 1.14); if (en.w !== w || en.h !== h) { en.hold = true; en.resize(w, h); }
    en.parts = [p]; en.clip = en.faceSel = en.fix = null; en.lines = []; en.shift = [0, 0]; en.bg = [ground, ground]; en.unit = p.unit; en.spread = .56; en.fill = .5; Object.assign(en.cam, { az, el, fov, size: f.size, tgt: f.tgt }); t.size = f.size;
  }
  function copy(t) { if (t.cv.width !== w || t.cv.height !== h) { t.cv.width = w; t.cv.height = h; } t.cx.drawImage(en.cv, 0, 0); ruler(t); if (!t.drawn) { t.drawn = true; t.li.classList.add('live'); } }
  function ruler(t) { // how long an inch is in this picture
    const px = h / dpr / (2 * t.size) * 25.4, L = [4, 2, 1, .5, .25].find(l => l * px < w / dpr * .4) || .25; t.rule.style.width = (L * px).toFixed(1) + 'px'; const n = ({ .5: '1/2', .25: '1/4' }[L] || L) + ' in'; if (t.rule.dataset.n !== n) t.rule.dataset.n = n;
  }
  function tick(now) {
    raf = 0; if (!on || !en || en.lost) return; const real = now - last; last = now; let busy = false;
    for (const t of tiles) {
      if (!t.part) continue; const a = t.anim;
      if (a) { if (!a.t0) a.t0 = now; const k = t.seen ? clamp((now - a.t0) / 520, 0, 1) : 1, e = k < .5 ? 4 * k * k * k : 1 - (2 - 2 * k) ** 3 / 2, m = (p, q) => p + (q - p) * e; t.cam = [m(a.from[0], a.to[0]), m(a.from[1], a.to[1]), Math.exp(m(Math.log(a.from[2]), Math.log(a.to[2])))]; if (k >= 1) t.anim = null; t.dirty = true; t.n = 0; }
      if (!t.seen || !t.dirty) continue; set(t); en.scale = t.anim ? slow : 1; en.renderA(); en.present(0); copy(t); en.scale = 1; t.dirty = false; job = null; busy = true;
    }
    if (busy) { if (tiles.some(t => t.anim) && real > 45 && real < 400) slow = Math.max(.5, slow * .85); ask(); return; } // turning was choppy: draw the moving frames smaller
    // nothing moves: work the light and shade of one picture at a time up to its best
    if (job && (!job.seen || job.dirty || en.w !== w || en.h !== h)) job = null; const t = job || tiles.find(t => t.part && t.seen && t.n < REST); if (!t || !en.hdr) return; set(t); if (!job) { en.renderA(); job = t; }
    const t0 = performance.now(); do en.renderB(); while (en.n < REST && performance.now() - t0 < 9); if (en.n >= REST) { en.present(1); copy(t); t.n = REST; job = null; } ask();
  }

  // ---- turning. a sideways swipe turns a part, an up and down one scrolls the page, a tap opens it
  function hands(t) {
    let p = null; const cv = t.cv;
    cv.addEventListener('pointerdown', e => { if (e.button) return; p = { id: e.pointerId, x: e.clientX, y: e.clientY, go: false }; });
    cv.addEventListener('pointermove', e => { if (!p || p.id !== e.pointerId || !t.part) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; if (!p.go) { if (Math.hypot(dx, dy) < 6) return; p.go = true; try { cv.setPointerCapture(p.id); } catch (_) { /* the finger is already gone */ } } p.x = e.clientX; p.y = e.clientY; t.anim = null; t.cam = [t.cam[0] - dx * .012, clamp(t.cam[1] + dy * .012, -H, H), Math.min(LENS, t.cam[2] * 1.25)]; wake(t); });
    cv.addEventListener('pointerup', e => { if (p && p.id === e.pointerId && !p.go) open(t.id); p = null; }); cv.addEventListener('pointercancel', () => { p = null; });
  }
  function turn(k) {
    side = k; for (const b of root.querySelectorAll('[data-side]')) b.setAttribute('aria-pressed', b.dataset.side === k); const to = SIDES[k];
    for (const t of tiles) { let d = (to[0] - t.cam[0]) % (2 * H * 2); if (d > 2 * H) d -= 4 * H; if (d < -2 * H) d += 4 * H; if (calm.matches || !t.seen) { t.cam = [...to]; t.anim = null; t.dirty = true; t.n = 0; } else t.anim = { from: [...t.cam], to: [t.cam[0] + d, to[1], to[2]] }; } ask();
  }
  root.addEventListener('click', e => { const j = e.target.closest?.('[data-jump]'); if (j) { root.querySelector('#' + j.dataset.jump)?.scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth', block: 'start' }); return; } const k = e.target.dataset?.side, n = e.target.closest?.('.nm'); if (k) turn(k); else if (n) open(n.closest('[data-part]').dataset.part); });

  // ---- which pictures are on screen, and how big they are
  const look = new IntersectionObserver(L => { for (const x of L) { const t = byId[x.target.dataset.part]; t.seen = x.isIntersecting; } ask(); }, { root, rootMargin: '120px 0px' }); tiles.forEach(t => look.observe(t.li));
  function measure() { const r = tiles[0].cv.getBoundingClientRect(); if (!r.width) return; dpr = Math.min(devicePixelRatio || 1, 2.5); const a = Math.round(r.width * dpr), b = Math.round(r.height * dpr); if (a === w && b === h) return; w = a; h = b; job = null; for (const t of tiles) { t.dirty = true; t.n = 0; } ask(); }
  new ResizeObserver(measure).observe(tiles[0].cv);
  let top = 0;
  return {
    get on() { return on; }, tiles, turn,
    show(engine, meshes) { // engine and solids may come later than the page
      if (!on) { on = true; root.hidden = false; root.scrollTop = top; } if (!engine || !meshes) return; en = engine; en.hold = true; job = null;
      for (const t of tiles) { const mesh = meshes['part' + t.id]; if (!t.part && mesh) t.part = { id: t.id, mesh, mtx: ID, mat: finish(t.info.mat), tint: [0, 0, 0, 0], ghost: 0, vis: true, ix: 0, off: [0, 0, 0], ext: [mesh.lo, mesh.hi], unit: unitOf(mesh) }; }
      measure(); ask();
    },
    hide() { if (!on) return; top = root.scrollTop; on = false; root.hidden = true; if (raf) cancelAnimationFrame(raf); raf = 0; job = null; for (const t of tiles) if (t.anim) { t.cam = [...t.anim.to]; t.anim = null; t.dirty = true; } if (en) { en.unit = en.spread = 1; en.fill = 0; en.hold = false; } en = null; },
    still(id, side) { const t = byId[id]; if (side) t.cam = [...SIDES[side]]; set(t); en.renderStill(REST); copy(t); t.dirty = false; t.n = REST; },
  };
}
