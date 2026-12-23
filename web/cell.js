// The whole cell on the table of a VF-4SS, played back from a run of the real G-code on a simulated machine.
// Geometry lives in cell.json, the run in run.json. mm: X right, Y back, Z up, table top = 0, middle of the table X = 0, front edge Y = 0.
import { FIN } from './common.js';
const IN = 25.4, VX = { 1: 179, 2: -179 }, VZ = 36.779, TX = 370.8, TY = 146.05, YM = 457.2, TIP = 318.2, PADUP = 14, FLIP = [0, 215, 60], WIN = 830, OUT = 800, TXL = TX + 31.75, SL = 80; // the left tray sits 1.25 in further out and 3.15 in closer to the door

// ---------------------------------------------------------------- what stands where: id, mesh, finish, half turn about Z, place
const PIN2 = -1155 - (TXL - TX), inst = []; const I = (id, mesh, fin, c = 1, t = [0, 0, 0]) => { inst.push({ id, mesh, fin, c, t }); return id; };
const vise = i => [['v_iron', 'iron'], ['v_ways', 'ways'], ['v_mov', 'iron'], ['v_jawF', 'alu'], ['v_jawM', 'alu'], ['v_pin', 'ss'], ['v_screw', 'ground']].map(([m, f]) => I(m + i, m, f, -1, [VX[i], 0, VZ]));
const drive = i => [['d_alu', 'alu'], ['d_black', 'black'], ['d_port', 'acetal'], ['d_ss', 'ss'], ['d_cable', 'rubber']].map(([m, f]) => I(m + i, m, f, -1, [VX[i], 0, VZ]));
const V1 = vise(1), V2 = vise(2), DR = [...drive(1), ...drive(2)], TR1 = [I('t_alu1', 't_alu', 'alu', 1, [TX, TY, 0]), I('t_rods1', 't_rods', 'steel', 1, [TX, TY, 0])], TR2 = [I('t_alu2', 't_alu', 'alu', -1, [-TXL, YM - SL - TY, 0]), I('t_rods2', 't_rods', 'steel', -1, [-TXL, YM - SL - TY, 0])];
const ST = [I('r_alu1', 'r_alu', 'alu2'), I('r_black1', 'r_black', 'black'), I('r_pin1', 'r_pin', 'ss'), I('r_alu2', 'l_alu', 'alu2'), I('r_black2', 'l_black', 'black'), I('r_pin2', 'r_pin', 'ss', 1, [PIN2, -SL, 0])], WA = [I('wall1', 'wall', 'ss'), I('wall2', 'wall', 'ss', -1, [TX - TXL, YM - SL, 0])], TS = I('setter', 'setter', 'tool');
const SH = [I('s_base', 's_base', 'alu'), I('s_black', 's_black', 'black'), I('s_steel', 's_steel', 'ground'), I('s_stop', 's_stop', 'rubber'), I('s_spring', 's_spring', 'steel'), I('s_shoe', 's_shoe', 'acetal')];
const GR = [I('g_alu', 'g_alu', 'alu'), I('g_win', 'g_win', 'smoke'), I('g_steel', 'g_steel', 'tool'), I('j_aluA', 'j_alu', 'alu2'), I('j_steelA', 'j_steel', 'ground'), I('j_padA', 'j_pad', 'tool'), I('j_aluB', 'j_alu', 'alu2', -1), I('j_steelB', 'j_steel', 'ground', -1), I('j_padB', 'j_pad', 'tool', -1)], HO = I('g_hold', 'g_hold', 'tool'), FA = [I('f_hub', 'f_hub', 'fanblue'), I('f_blade', 'f_blade', 'white')], MI = [I('m_body', 'm_body', 'black'), I('m_tip', 'm_tip', 'tip')];
const NO = I('nose', 'nose', 'iron'), TA = I('table', 'table', 'bed'), CH = [I('chips1', 'chips', 'chip2', -1, [VX[1], 273.6, 0]), I('chips2', 'chips', 'chip2', -1, [VX[2], 273.6, 0])], WD = [I('win1', 'window', 'iron', 1, [WIN, 228.6, 14]), I('win2', 'window', 'iron', -1, [-WIN, 228.6 - SL, 14])];
const CAPS = Array.from({ length: 8 }, (_, i) => I('cap' + i, 'cap', 'print')), PARTS = Array.from({ length: 24 }, (_, i) => I('part' + i, 'blank', 'stock'));
export { inst };

const none = () => [];
export const ITEMS = [
  { g: 'On the table', n: 'Vise 1, for Op 1', ids: V1, q: 1, spec: 'Your Kurt DX6 with step jaws', ex: none },
  { g: 'On the table', n: 'Vise 2, for Op 2', ids: V2, q: 1, spec: 'A second DX6 with step jaws', ex: none },
  { g: 'On the table', n: 'Vise drives', ids: DR, q: 2, spec: 'Battery, radio, clamp sensor', shop: 'See the Vise drive view.', buy: 'about $530 each', ex: none },
  { g: 'On the table', n: 'Trays', ids: [...TR1, ...TR2], q: 2, spec: '6061 pan, 22 steel rods', shop: '14.1 in front to back, 11.6 in across, plus 1.6 in of handle. Twelve blanks of 4 x 6 x 1.5 in, three high.', ex: none },
  { g: 'On the table', n: 'Stack caps', ids: CAPS, q: 8, spec: '3D printed, or cut from 6061', shop: 'The top is the size of a blank, so the gripper can hold it like a part.', ex: none },
  { g: 'On the table', n: 'Tray stations', ids: ST, q: 2, spec: 'Two runners, an end stop, a latch pin', shop: 'The right one bolts to the first and last T-slots. The left one sits one slot closer to the door, so its front runner hangs 1.6 in over the edge of the table. The trays slide in from the side windows against their stops.', ex: none },
  { g: 'On the table', n: 'Splash walls', ids: WA, q: 2, spec: '2 mm sheet, 6 in high', shop: 'Between the vises and the trays.', ex: none },
  { g: 'On the table', n: 'Flip shoe', ids: SH, q: 1, spec: 'Acetal shoe on a 10 mm shaft', shop: 'Swings half a turn with the part. A light spring brings it back.', ex: none },
  { g: 'On the table', n: 'Blanks and parts', ids: PARTS, q: 12, spec: '4 x 6 x 1.5 in, my assumption', shop: 'Tell me your size and I’ll redraw the trays and caps for it.', ex: none },
  { g: 'On the table', n: 'Chips', ids: CH, q: 1, spec: 'Just for show', ex: none },
  { g: 'In the spindle', n: 'Gripper', ids: GR, q: 1, spec: 'Tool 20', shop: 'See the Gripper view.', buy: 'about $590', ex: none },
  { g: 'In the spindle', n: 'End mill holder', ids: [HO], q: 1, spec: 'CAT40, 3/4 in', ex: none },
  { g: 'In the spindle', n: 'Chip fan', ids: FA, q: 1, spec: 'Tool 21, 260 mm, 5,000 to 8,000 rpm', shop: 'Lang Clean-Tec 260 or one like it. The wings fold down when it stops.', buy: '$243', ex: none },
  { g: 'In the spindle', n: 'Face mill', ids: MI, q: 1, spec: 'An example. Your cutting goes here', ex: none },
  { g: 'Machine', n: 'Spindle', ids: [NO], q: 1, spec: 'Shown moving over a table that stands still', ex: none },
  { g: 'Machine', n: 'Table', ids: [TA], q: 1, spec: 'VF-4SS, 52 x 18 in', ex: none },
  { g: 'Machine', n: 'Tool setter', ids: [TS], q: 1, spec: 'An example, 2.5 in across and 5 in tall', shop: 'The left tray leaves the back left corner of the table free for it.', ex: none },
  { g: 'Machine', n: 'Side windows', ids: WD, q: 2, spec: 'Where the trays go in and out', ex: none },
];

const FOF = Object.fromEntries(inst.map(i => [i.id, i.fin])); for (const it of ITEMS) it.fin = id => FOF[id];

// ---------------------------------------------------------------- words for what is going on
const SAY = ['Takes the cap off the blanks', 'Takes the cap off the finished parts', 'Takes the top blank', 'Loads vise 1', 'Loads vise 2', 'Puts the cap back on the blanks', 'Puts the cap back on', 'Takes the part out of vise 1', 'Takes the finished part out of vise 2', 'Turns the part over', 'Chip fan blows everything clean', 'Sets the finished part in the left tray', 'Right window: full tray goes in', 'Cuts Op 1 in vise 1', 'Cuts Op 2 in vise 2', 'Left window: finished tray comes out', 'Picks up the gripper'];
const ORDER = ['wiring test', 'vise 1 clamp', 'vise 1 open', 'vise 2 clamp', 'vise 2 open', 'grip', 'let go', 'close the jaws'];
export const JUMPS = [['Start', 16, 0], ['Load', 3, 0], ['Cut', 13, 0], ['Chip fan', 10, 0], ['Unload', 7, 0], ['Turn over', 9, 0], ['Both vises', 13, 1], ['Finished part', 11, 0], ['Swap trays', 12, 0]];

// ---------------------------------------------------------------- the run
const sum = a => { let v = 0; return Float64Array.from(a, x => v += x); }, ease = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export class Run {
  constructor(r) {
    const k = r.k; this.end = r.end; this.T = sum(k.t); this.X = sum(k.x).map(v => v / 10); this.Y = sum(k.y).map(v => v / 10); this.Z = sum(k.z).map(v => v / 10); this.J = sum(k.jaw).map(v => v / 100); this.P = sum(k.press).map(v => v / 100); this.A = sum(k.pad).map(v => v / 1000); this.tools = k.tool.map(([i, v]) => [this.T[i], v]); Object.assign(this, { orders: r.orders, vise: r.vise, spin: r.spin, steps: r.steps, chips: r.chips, swap: r.swap, flip: r.flip }); this.i = 0;
    this.things = r.objs.map(o => { const h = []; let at = [...o.p.map(v => v / 10), 0], st = 0; for (const e of o.e) { if (e[1] === 0) { const s = this.state(e[0]), g = [0, at[1] - s.y, at[2] - (s.z - TIP + PADUP + s.press)]; h.push({ t: e[0], g, turned: at[3], a: s.a }); } else if (e[1] === 1) { at = [e[2] / 10, e[3] / 10, e[4] / 10, e[5]]; h.push({ t: e[0], at }); } else st = e[2]; } return { cap: o.k, start: [...o.p.map(v => v / 10), 0], h, stage: o.e.filter(e => e[1] === 2).map(e => [e[0], e[2]]), born: o.born ?? -1, gone: o.gone ?? 1e9 }; });
  }
  state(t) { // where the spindle is at time t (hundredths of a second)
    const T = this.T; let a = this.i; if (T[a] > t || a + 1 < T.length && T[a + 1] <= t && T[Math.min(a + 40, T.length - 1)] <= t) { let lo = 0, hi = T.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; T[m] <= t ? lo = m : hi = m - 1; } a = lo; } while (a + 1 < T.length && T[a + 1] <= t) a++; this.i = a;
    const b = Math.min(a + 1, T.length - 1), k = T[b] > T[a] ? Math.min(1, (t - T[a]) / (T[b] - T[a])) : 0, m = q => q[a] + (q[b] - q[a]) * k; return { x: m(this.X), y: m(this.Y), z: m(this.Z), jaw: m(this.J), press: m(this.P), a: m(this.A) };
  }
  tool(t) { let v = 0, n = 1e9; for (const [s, k] of this.tools) { if (s <= t) v = k; else { n = s; break; } } return n - t < 130 && n - t > 0 ? -1 : v; }
  open(i, t) { let v = 1; for (const [a, b, k, o] of this.vise) { if (k !== i) continue; if (t < a) break; v = o ? ease(a, b, t) : 1 - ease(a, b, t); } return v; }
  step(t) { let s = this.steps[0]; for (const q of this.steps) { if (q[0] > t) break; s = q; } return s; }
  when(code, nth = 0) { const q = this.steps.filter(s => s[1] === code); return q[Math.min(nth, q.length - 1)][0]; }
  order(t) { let o = null; for (const q of this.orders) { if (q[0] > t) break; o = q; } return o; }
  say(t) { return SAY[this.step(t)[1]]; }
  signal(t) { const o = this.order(t); if (!o) return 'No orders yet'; const n = `Order ${o[2]}, ${ORDER[o[2]]}: `; return n + (t < o[0] + 62 ? 'sending' : t < o[1] ? 'the Haas waits' : `done in ${((o[1] - o[0]) / 100).toFixed(1)} s`); }
  slide(side, t) { for (const [s, a, b] of this.swap) if (s === side && t > a && t < b) { const u = (t - a) / (b - a); return side * OUT * (ease(.06, .34, u) - ease(.64, .94, u)); } return 0; }
  near(side, t) { return this.swap.some(([s, a, b]) => s === side && t > a - 150 && t < b + 100); }
}

// ---------------------------------------------------------------- puts every part where it belongs at time t. now = clock for the things that just spin
export function pose(run, byId, meshes, t, now, on) {
  const s = run.state(t), tool = run.tool(t), T = (id, x, y, z) => { const p = byId[id], c = p.c; p.mtx.set([c, 0, 0, 0, 0, c, 0, 0, 0, 0, 1, 0, x, y, z, 1]); }, show = (ids, v) => { for (const id of ids) byId[id].vis = v && on(byId[id]); };
  const spin = (id, a, k = 1) => { const C = Math.cos(a), S = Math.sin(a); byId[id].mtx.set([C * k, S * k, 0, 0, -S * k, C * k, 0, 0, 0, 0, 1, 0, s.x, s.y, s.z, 1]); };
  T(NO, s.x, s.y, s.z); T(HO, s.x, s.y, s.z); show([HO], tool > 0); show(GR, tool === 20); show(FA, tool === 21); show(MI, tool === 99);
  if (tool === 20) { for (const id of ['g_alu', 'g_win', 'g_steel']) T(id, s.x, s.y, s.z + (id === 'g_steel' ? 0 : s.press)); for (const [q, d] of [['A', 1], ['B', -1]]) { for (const m of ['j_alu', 'j_steel']) T(m + q, s.x + d * s.jaw, s.y, s.z + s.press); const p = byId['j_pad' + q], C = Math.cos(s.a), S = Math.sin(s.a), zp = -TIP + PADUP; p.mtx.set([d, 0, 0, 0, 0, d * C, d * S, 0, 0, -S, C, 0, s.x + d * s.jaw, s.y + S * zp, s.z + s.press + zp - C * zp, 1]); } }
  if (tool === 21) { let on_ = 0, at = 0; for (const [a, rpm] of run.spin) { if (a > t) break; on_ = rpm > 0; at = a; } const k = on_ ? ease(0, 90, t - at) : at ? 1 - ease(0, 70, t - at) : 0; spin('f_hub', on_ ? now * .02 : 0); spin('f_blade', on_ ? now * .02 : 0, .25 + .75 * k); }
  if (tool === 99) { const a = now * .03; spin('m_body', a); spin('m_tip', a); }
  for (const i of [1, 2]) { const o = run.open(i, t) * 6.35; for (const m of ['v_mov', 'v_jawM']) T(m + i, VX[i], -o, VZ); T('v_pin' + i, VX[i], -o + Math.min(1.2, o), VZ); }
  const sl = { 1: run.slide(1, t), [-1]: run.slide(-1, t) }, lift = side => Math.min(60, Math.abs(sl[side]) * 3); for (const m of ['t_alu', 't_rods']) { T(m + 1, TX + sl[1], TY, 0); T(m + 2, -TXL + sl[-1], YM - SL - TY, 0); } T('r_pin1', 0, 0, lift(1)); T('r_pin2', PIN2, -SL, lift(-1)); show(['win1'], run.near(1, t)); show(['win2'], run.near(-1, t));
  // the flip shoe turns with the part and springs back
  let sa = 0; for (const [a, b, c] of run.flip) { if (t < a) break; sa = t < b ? s.a - run.stateA(a) : t < c + 15 ? Math.PI : Math.PI * (1 - ease(c + 15, c + 85, t)); } { const C = Math.cos(sa), S = Math.sin(sa); byId.s_shoe.mtx.set([1, 0, 0, 0, 0, C, S, 0, 0, -S, C, 0, ...FLIP, 1]); }
  // caps and parts
  let nc = 0, np = 0; for (const o of run.things) {
    const p = byId[o.cap ? 'cap' + nc++ : 'part' + np++]; if (!p) continue; const live = t >= o.born && t < o.gone; p.vis = live && on(p); if (!live) continue; let st = 0; for (const [a, v] of o.stage) if (a <= t) st = v; if (!o.cap) { p.mesh = meshes[['blank', 'part1', 'part2'][st]]; p.mat = FIN[st ? 'stock2' : 'stock']; }
    let h = null; for (const q of o.h) { if (q.t > t) break; h = q; } const H = [38.1, 36.576, 35.052][st];
    if (h && h.g) { const a = s.a - h.a + (h.turned && st < 2 ? Math.PI : 0), C = Math.cos(s.a - h.a), S = Math.sin(s.a - h.a), py = s.y, pz = s.z - TIP + PADUP + s.press, g = h.g, up = h.turned && st < 2 ? H : 0, cy = py + C * g[1] - S * (g[2] + up), cz = pz + S * g[1] + C * (g[2] + up), c2 = Math.cos(a), s2 = Math.sin(a); p.mtx.set([1, 0, 0, 0, 0, c2, s2, 0, 0, -s2, c2, 0, s.x, cy, cz, 1]); }
    else { const q = h ? h.at : o.start, dx = Math.abs(q[0]) > 300 ? sl[Math.sign(q[0])] : 0; if (q[3] && st < 2) p.mtx.set([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, -1, 0, q[0] + dx, q[1], q[2] + H, 1]); else p.mtx.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, q[0] + dx, q[1], q[2], 1]); }
  }
  // chips pile up during a cut and fly off under the fan
  for (const i of [1, 2]) { const p = byId['chips' + i]; let v = false; for (const [k, a, b, c, d] of run.chips) if (k === i && t > a && t < d) { const g = ease(a, b, t), f = ease(c, d, t), r = .35 + .65 * g + 1.1 * f; p.mtx.set([-r, 0, 0, 0, 0, -r, 0, 0, 0, 0, Math.max(.05, g), 0, VX[i], 273.6, -130 * f * f, 1]); v = true; } p.vis = v && on(p); }
  return s;
}
Run.prototype.stateA = function (t) { const i = this.i, a = this.state(t).a; this.i = i; return a; };

export const D = {
  file: 'cell.json', bytes: 896621, run: 'run.json', size: 'Two vises, two trays, one gripper', front: 'table', tabs: ['run', 'parts', 'checks'],
  shell: [], home: { az: -1.22, el: .62 }, open: { az: -1.22, el: .62 }, homeTall: { az: -1.16, el: .74 }, openTall: { az: -1.16, el: .74 },
  views: { top: [-Math.PI / 2, Math.PI / 2], front: [-Math.PI / 2, 0.02], side: [0, 0.02], under: [-Math.PI / 2, -Math.PI / 2] },
  fitPts: [[-660, -115, -40], [660, -115, -40], [-660, 457, 0], [660, 457, 0], [-560, 60, 190], [560, 60, 190], [-560, 400, 190], [560, 400, 190], [0, 228, 330]], viseFit: [],
  bound: { c: [0, 190, 250], r: 900, lo: [-860, -115, -42], hi: [860, 457, 840], floor: -42 }, call: [], cuts: {}, note: 'Simplified for speed. Open the Vise drive and Gripper views for every part.',
};

// ---------------------------------------------------------------- notes. at = [step, which one, seconds into it] stops the run there
export const NOTES = [
  { t: 'What one round does', at: [8, 1, 5], p: ['Fan off the chips. Finished part from vise 2 into the left tray. Part from vise 1, turned over, into vise 2. New blank into vise 1. Then both cuts.', 'The handling takes about 3.6 minutes a part in my simulation with the probe check, 2.8 without it, plus your cutting time. The machine does it alone until the right tray is empty.'],
    look: { az: -1.2, el: .5, at: [-120, 220, 120], r: 290 }, marks: [] },
  { t: 'How the blanks stay clean', at: [5, 1, 3.5], p: ['Every stack wears a cap that hangs down over the top blank. Before a blank comes out, the gripper lifts the cap and parks it on the stack beside it. Before any cutting starts, the cap goes back on.', 'The trays stand behind splash walls, and the blanks sit 3/4 in above the tray floor, so chips that fall in have room. The chip fan passes over the caps before they are lifted.'],
    look: { az: -1.05, el: .55, at: [430, 230, 130], r: 210 }, marks: [{ k: 'tag', c: [510, 311, 188], t: 'Caps', o: [0, -50] }, { k: 'tag', c: [284, 200, 140], t: 'Splash wall', o: [-10, 120] }] },
  { t: 'How it turns a part over', at: [9, 0, 5.4], p: ['The shoe between the vises is a channel on a shaft. The gripper slides the edge of the part into it and drives a half circle over the top. The part swings between the pads, the shoe swings with it, and it comes out upside down.', 'No extra motor and no second gripper. A spring turns the shoe back for the next part.'],
    look: { az: -1.42, el: .5, at: [0, 215, 120], r: 175 }, marks: [{ k: 'tag', c: [14, 200, 62], t: 'Flip shoe', o: [40, 96] }] },
  { t: 'How it knows the part is clamped', at: [3, 1, 13], p: ['A spring pin in each moving jaw has to feel the part, and the screw has to reach its torque. Only then does the box send the finish signal and let the program go on.', 'The gripper holds the part down on the jaw steps with its closed fingertips while the vise clamps.', 'The Vise drive view shows the pin and the switch.'],
    look: { az: -1.0, el: .3, at: [179, 250, 110], r: 130 }, marks: [] },
  { t: 'Swapping the trays', at: [12, 0, 7], p: ['When the blanks run out, the table drives to the right window and the program stops. Pull the empty tray out, slide the full one in against its stop and drop the pin in. Then the same on the left with the finished parts.', 'Measure your side windows first. A tray is 14.1 in wide, front to back, and 13.1 in long with its handle. With parts and caps its top is 7.5 in above the table.'],
    look: { az: -1.12, el: .5, at: [700, 200, 60], r: 420 }, marks: [] },
  { t: 'What happens if something goes wrong', at: [3, 1, 12.6], p: ['No finish signal. The Haas waits with the program stopped, the box shows what went wrong on your phone and beeps.', 'With control software 100.19.000.1400 or newer, RESET, E-STOP or an alarm drops the relays, and a move stops within about half a second. Anything already clamped or gripped stays that way.', 'After a stop in the middle of handling, the program won’t start again until you have told it what is where. The manual has the steps.'],
    look: { az: -1.2, el: .5, at: [60, 220, 120], r: 290 }, marks: [] },
  { t: 'What isn’t proven yet', at: [16, 0, 0], p: ['All of it has only run on a simulated machine: 12 parts, 292 orders, and nothing touched anything it shouldn’t. The closest the gripper came to anything it wasn’t holding was 4.6 mm.', 'Coolant and chips don’t behave in a simulation. Watch the caps, the jaw steps and the flip shoe on the first real tray.', 'Everything is drawn for 4 x 6 x 1.5 in blanks.'],
    look: { az: -1.22, el: .62, at: [0, 200, 90], r: 560 }, marks: [] },
];
