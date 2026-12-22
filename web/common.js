// Shared by the three models: finishes and small helpers.
import { rgb } from './engine.js';

// ---- finishes: color, metal, roughness, specular, pattern (1 brushed, 2 print layers, 3 plastic), edge color
const DK = [0.010, 0.014, 0.012, 0.62], LT = [0.20, 0.24, 0.22, 0.62];
const f = (hex, m, r, s = 0.04, k = 0, e = DK) => ({ c: rgb(hex), m, r, s, k, e, hex });
export const FIN = {
  alu: f('#c9ccd0', 1, 0.38, 0.04, 1), alu2: f('#bfc3c8', 1, 0.32), steel: f('#9fa2a8', 1, 0.34), ground: f('#d4d6da', 1, 0.16), tool: f('#6d7077', 1, 0.42), ss: f('#b9b6b1', 1, 0.28), bronze: f('#c98a35', 1, 0.30), brass: f('#d8b25a', 1, 0.28),
  black: f('#35363b', 0.75, 0.38, 0.05, 0, LT), can: f('#1d1e22', 0.4, 0.30, 0.05, 0, LT), core: f('#8b8d92', 1, 0.5), copper: f('#c2662b', 1, 0.34), gold: f('#e6ac3c', 1, 0.24), rubber: f('#1a1a1c', 0, 0.82, 0.03, 0, LT), seal: f('#5a2f22', 0, 0.6, 0.04, 0, LT),
  cell: f('#1f7a55', 0, 0.34), comb: f('#26282c', 0, 0.55, 0.04, 2, LT), pcb: f('#0d5a3a', 0, 0.42, 0.05, 0, LT), chip: f('#17181b', 0, 0.40, 0.05, 0, LT), xt30: f('#f2b705', 0, 0.40), acetal: f('#26282c', 0, 0.42, 0.045, 3, LT), white: f('#efede4', 0, 0.45, 0.045, 3),
  joint: f('#3d4046', 0.55, 0.40, 0.05, 0, LT), pack: f('#1f5f93', 0, 0.36), term: f('#2f8f4e', 0, 0.45),
  wred: f('#c4261d', 0, 0.42), wblack: f('#1b1b1e', 0, 0.45, 0.05, 0, LT), wwhite: f('#e9e7df', 0, 0.45), wgreen: f('#1f8f4a', 0, 0.42), wyellow: f('#eec21a', 0, 0.42), wblue: f('#2d6fd0', 0, 0.42),
  iron: f('#565d63', 0.25, 0.55, 0.04, 0, DK), ways: f('#aeb2b7', 1, 0.24), stock: f('#e3e5e8', 1, 0.30, 0.04, 1), stock2: f('#d9dce0', 1, 0.20), smoke: f('#33423c', 0.1, 0.14, 0.08, 0, LT), print: f('#3f7f8f', 0, 0.55, 0.04, 2), bed: f('#7d858b', 1, 0.42, 0.04, 1, DK), fanblue: f('#2b64a8', 0, 0.45), tip: f('#e0b13a', 1, 0.3), chip2: f('#cfd3d8', 1, 0.25), clear: f('#7c9aa2', 0, 0.12, 0.08), natural: f('#b9b4a4', 0, 0.48, 0.045, 3), grey: f('#858b92', 0, 0.6, 0.04, 2),
};
// part names with numbers, and ways to move a part when the model opens up
export const R = (p, n, a = 0) => Array.from({ length: n }, (_, i) => p + (a + i));
export const to = (x, y, z, a = 0, b = 1) => [[[x, y, z], a, b]], arm = (id, x, y, z) => to((id.includes('L') ? 1 : -1) * x, y, z);
export const OPEN = 6.35, LEAD = 3.175; // the vise jaw backs off 1/4 in, and its 1"-8 screw moves it 1/8 in a turn
