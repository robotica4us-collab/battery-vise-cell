// The radio gripper: what it is made of and how it moves. Geometry lives in gripper.json; everything a person reads is here.
import { R } from './common.js';
const to = (x, y, z, a = 0, b = 1) => [[[x, y, z], a, b]], jaw = id => id[1] === 'A' ? 1 : -1, out = (id, x, y, z) => to(jaw(id) * x, y, z), two = (...a) => a.flatMap(k => ['gA' + k, 'gB' + k]);

// ---------------------------------------------------------------- how it moves. mm. X = the way the jaws move, Z = up to the spindle, the clear cover faces -Y
// g.turns = turns of the joint from fully closed, g.flip = angle of the pads, g.tooth = how many 1/16 in teeth in the fingers sit
export const GRIP = { base: 90.5, per: 5.818, mid: 111, step: 3.175, last: 28, full: 6.87, closed: .3, pad: -111 };
export const opening = g => GRIP.base + GRIP.per * g.turns - GRIP.step * g.tooth;
export const range = n => [1, GRIP.per * 6.7 - 10.16].map(d => (GRIP.base + d - GRIP.step * n) / 25.4); // how wide a part can be, in inches. The open jaws need 0.2 in of room on each side of it
export const held = n => [['gpart', 101.6], ['gpart3', 76.2], ['gpart2', 50.8]].find(p => range(n)[1] * 25.4 > p[1]) || ['gpart1', 25.4]; // the widest block shown that fits
const HOLES = [-17, 0, 17, 34, 51], bolt = (i, n) => HOLES.filter(x => x > 19.49 - n * 1.5875 && x < 53.51 - n * 1.5875).slice(-2)[i]; // the two tapped holes a finger's slot sits over
const JAWS = new Set(two('blk0', 'blk1', 'slide', 'nut', 'nsc0', ...R('bsc', 8), 'fing', 'pad', 'thr', 'ret', 'rsc', 'plg', 'fsc0', 'fsc1')), FING = new Set(two('fing', 'pad', 'thr', 'ret', 'rsc', 'plg')), PADS = new Set(two('pad', 'rsc'));
export function pose(id, g) {
  if (id.startsWith('gpart')) return { d: [0, 0, 0], a: 0, o: [0, 0, GRIP.pad], ang: g.flip };
  if (JAWS.has(id)) { const d = [jaw(id) * ((GRIP.base + GRIP.per * g.turns - GRIP.mid) / 2 - (FING.has(id) ? g.tooth * GRIP.step / 2 : 0) + (id.includes('fsc') ? bolt(+id.at(-1), g.tooth) - [34, 51][+id.at(-1)] : 0)), 0, 0]; return PADS.has(id) ? { d, a: 0, o: [0, 0, GRIP.pad], ang: g.flip } : { d, a: 0, o: [0, 0, 0], ang: 0 }; }
  if (id === 'gg1' || id === 'ghub' || id === 'gout') return { d: [0, 0, 0], a: 0, o: [0, 0, 47], ang: 2 * Math.PI * g.turns };
  if (id === 'gg2' || id === 'gscr') return { d: [0, 0, 0], a: 0, o: [0, 0, 6.5], ang: -2 * Math.PI * g.turns * 48 / 33 };
  return null;
}

// ---------------------------------------------------------------- parts
const WC = { gwa: 'wred', gwb: 'wblack', gwc: 'wred', gwd: 'wblack', gwe: 'wwhite', gwf: 'wgreen', gwg: 'wyellow', gwh: 'wred', gwi: 'wblack', gwj: 'wred', gwk: 'wblack', gfuse: 'wred' };
export const ITEMS = [
  { g: 'Body', n: 'Body', ids: ['gbody'], fin: 'alu', q: 1, spec: '6061, one block', shop: 'The joint bolts to the inside wall, the gears sit outside it. Check the joint’s holes before you drill: six M3 on 50 mm.', w: 597, ex: () => [] },
  { g: 'Body', n: 'Gear cover', ids: ['gcover'], fin: 'alu', q: 1, spec: '6061, 2 mm thick', w: 21, ex: () => to(-95, 0, 0) },
  { g: 'Body', n: 'Clear cover', ids: ['gwin'], fin: 'smoke', q: 1, spec: 'Polycarbonate, so you can see the battery light', shop: 'Radio goes through it. Keep it on the operator’s side.', w: 31, ex: () => to(0, -215, 0) },
  { g: 'Body', n: 'Cover screws', ids: [...R('gcs', 4), ...R('gws', 6)], fin: 'black', q: 10, whole: true, spec: '4 button head and 6 flat head, M2.5', w: 6, ex: id => id[1] === 'c' ? to(-112, 0, 0) : to(0, -240, 0) },

  { g: 'In the spindle', n: 'Shank', ids: ['gshank'], fin: 'tool', q: 1, spec: '4140, 3/4 in with a flat', shop: 'Cut the flat last. Put the shank in its holder, orient the spindle with M19, and mark it so the jaws open left and right.', w: 320, ex: () => to(0, 0, 62) },
  { g: 'In the spindle', n: 'Float screws and springs', ids: [...R('gsh', 4), ...R('gsp', 4)], fin: id => id[2] === 'h' ? 'black' : 'steel', q: 8, whole: true, spec: '4 shoulder screws 6 x 12 mm, 4 springs', shop: 'They let the body rise a quarter inch, so the gripper can press a part down without crashing.', w: 29, buy: '$24', ex: id => id[2] === 'h' ? to(0, 0, 84) : to(0, 0, 30) },
  { g: 'In the spindle', n: 'CAT40 end mill holder', ids: ['gcat', 'gknob', 'gweld'], fin: id => id === 'gweld' ? 'black' : 'tool', q: 1, spec: '3/4 in bore, 2.5 to 3 in gage length, with your usual pull stud', shop: '3 in is the longest that keeps the whole tool under the 13 in limit.', w: 1306, buy: '$66', ex: id => id === 'gknob' ? to(0, 0, 168) : id === 'gweld' ? to(0, 46, 132) : to(0, 0, 132) },

  { g: 'Drive', n: 'Robot joint', ids: ['gmot', 'gout'], fin: id => id === 'gmot' ? 'joint' : 'alu2', q: 1, spec: 'DAMIAO DM-J4310-2EC, 24 V version', shop: 'The small brother of the one on the vises. Drawn from the maker’s drawing.', w: 300, buy: '$120', ex: () => to(0, -118, 0) },
  { g: 'Drive', n: 'Joint screws', ids: R('gms', 6), fin: 'black', q: 6, whole: true, spec: 'M3 x 10, flat head', w: 4, ex: () => to(-42, 0, 0) },
  { g: 'Drive', n: 'Gears', ids: ['gg1', 'gg2', 'ghub'], fin: id => id === 'ghub' ? 'alu' : 'steel', q: 2, spec: '48 and 33 teeth, module 1, on a 6061 hub', shop: 'Bought gears. Three M3 screws on a 24.3 mm circle hold the hub to the joint.', w: 141, buy: 'about $30', ex: id => id === 'ghub' ? to(-50, 0, 0) : to(-68, 0, 0) },
  { g: 'Drive', n: 'Left and right screw', ids: ['gscr', 'gbu0', 'gbu1', 'gstop'], fin: id => id === 'gscr' ? 'ss' : id === 'gstop' ? 'steel' : 'bronze', q: 1, spec: '8 mm, 2 mm lead, left hand on one side', shop: 'It can’t be pushed backwards, so the jaws stay shut without power. The loose ring in the middle is the stop for finding zero.', w: 44, buy: '$89', ex: id => id === 'gbu0' ? to(-30, 0, 0) : id === 'gbu1' ? to(34, 0, 0) : to(0, 0, -34) },
  { g: 'Drive', n: 'Nut blocks', ids: two('nut', 'nsc0'), fin: id => id.endsWith('nut') ? 'bronze' : 'black', q: 2, spec: 'Bronze, TR8 x 2, one left and one right', shop: 'Or bore them 10.2 mm and glue in the brass nuts that come with the screw.', w: 88, ex: () => to(0, 0, -50) },

  { g: 'Jaws', n: 'Rails and blocks', ids: ['grailA', 'grailB', ...R('grsA', 4), ...R('grsB', 4), ...two('blk0', 'blk1')], fin: id => id.startsWith('grs') ? 'black' : 'ground', q: 2, spec: 'MGN12, 99 mm long, two MGN12C blocks on each', w: 290, buy: 'about $60', ex: id => id.startsWith('gr') ? to(0, 0, -22) : to(0, 0, -44) },
  { g: 'Jaws', n: 'Slides', ids: two('slide'), fin: 'alu', q: 2, spec: '6061, both the same part', shop: '1/16 x 90° teeth across the bottom, like a lathe’s top jaws, and five tapped holes for the fingers.', w: 143, ex: id => out(id, 6, 0, -76) },
  { g: 'Jaws', n: 'Slide screws', ids: two(...R('bsc', 8)), fin: 'black', q: 16, whole: true, spec: 'M3 x 10', w: 14, ex: id => out(id, 6, 0, -96) },
  { g: 'Jaws', n: 'Fingers', ids: two('fing', 'fsc0', 'fsc1', 'plg'), fin: id => id.endsWith('fing') ? 'alu2' : 'black', q: 2, spec: '7075, both the same part', shop: 'Teeth on top lock into the slide in 29 places, 1/16 in apart. Two low-head M5 x 10 screws each, in a slot. Put both fingers on the same number.', w: 194, ex: id => id.includes('fsc') ? out(id, 18, 0, -132) : out(id, 18, 0, -108) },
  { g: 'Jaws', n: 'Pads', ids: two('pad', 'thr', 'ret', 'rsc'), fin: id => id.endsWith('pad') ? 'tool' : id.endsWith('rsc') ? 'black' : 'ground', q: 2, spec: '4140, 1 in round, on a thrust bearing', shop: 'They turn with the part. A spring ball clicks into them every half turn.', w: 62, buy: 'about $37', ex: id => id.endsWith('pad') ? out(id, -4, 0, -108) : id.endsWith('thr') ? out(id, 6, 0, -108) : out(id, id.endsWith('rsc') ? 46 : 34, 0, -108) },

  { g: 'Power and control', n: 'Battery pack', ids: ['gpack', 'gbms', ...R('gbf', 8)], fin: id => id === 'gpack' ? 'pack' : id === 'gbms' ? 'pcb' : 'chip', q: 1, spec: 'The same 6S pack and protection board as the vises', w: 322, buy: '$84', ex: id => id === 'gpack' ? to(14, -130, 0) : to(52, -130, 0) },
  { g: 'Power and control', n: 'Radio controller', ids: ['gatom', 'gcanb', 'gterm'], fin: id => id === 'gatom' ? 'comb' : id === 'gterm' ? 'term' : 'white', q: 1, spec: 'M5Stack ATOM Lite on its CAN base', shop: 'Same program as the vises. One line tells it that it is the gripper.', w: 27, buy: '$15', ex: () => to(-26, -140, 44) },
  { g: 'Power and control', n: 'Switch and converter', ids: ['gpsw', 'gpswf', 'gbuck', 'gbuckl', 'gplug'], fin: id => id === 'gplug' ? 'xt30' : id === 'gpsw' || id === 'gbuck' ? 'pcb' : 'chip', q: 1, spec: 'Same parts as the vises', w: 7, buy: '$23', ex: () => to(0, -165, 52) },
  { g: 'Power and control', n: 'Charging socket', ids: ['gchg', 'gchgc'], fin: id => id === 'gchg' ? 'steel' : 'black', q: 1, spec: 'M8, 3 pins, sealed, with a cap', shop: 'Phoenix Contact 1500350 or the same thing from another maker. Screws into an M8 x 0.5 hole in the top of the body. Rated 4 A.', w: 20, buy: '$22', ex: id => to(0, 0, id === 'gchg' ? 34 : 54) },
  { g: 'Power and control', n: 'Wires', ids: ['gwa', 'gwb', 'gwc', 'gwd', 'gwe', 'gwf', 'gwg', 'gwh', 'gwi', 'gwj', 'gwk', 'gfuse'], fin: id => WC[id], q: 11, spec: '16 AWG for power, 24 and 26 for signals', w: 20, buy: 'about $8', ex: () => to(0, -165, 40) },

  { g: 'Part', n: 'Part in the jaws', ids: ['gpart', 'gpart3', 'gpart2', 'gpart1'], bg: true, fin: 'stock', q: 1, spec: 'A blank 6 in long and 1.5 in high, as wide as the fingers are set for', ex: () => [] },
];

export const D = {
  file: 'gripper.json', bytes: 479407, size: '12.5 in from the gauge line, 8.8 lb', front: 'gwin', tabs: ['grip', 'explode', 'section', 'parts', 'measure', 'checks'],
  shell: ['gwin', 'gcover', ...R('gws', 6), ...R('gcs', 4)], shellAll: ['gbody'],
  home: { az: -1.02, el: 0.20 }, open: { az: -1.02, el: 0.22 }, homeTall: { az: -1.0, el: 0.20 }, openTall: { az: -1.0, el: 0.24 },
  views: { top: [-Math.PI / 2, Math.PI / 2], front: [-Math.PI / 2, 0], side: [0, 0], under: [-Math.PI / 2, -Math.PI / 2] }, bgName: 'Part',
  viseFit: [[-72, -60, -125], [72, -60, -125], [-72, 60, -125], [72, 60, -125]],
  call: [['gcat', 'CAT40 holder'], ['gshank', 'Shank'], ['gbody', 'Body'], ['gcover', 'Gear cover'], ['gg1', 'Gears'], ['gmot', 'Robot joint'], ['gpack', 'Battery'], ['gwin', 'Clear cover'], ['gscr', 'Left and right screw'], ['gAslide', 'Slide'], ['gAfing', 'Finger'], ['gApad', 'Pad'], ['grailA', 'Rail']],
  cuts: {
    front: { n: 'Front', ax: 1, at: 0, side: -1, az: -Math.PI / 2, el: .04, vise: true, look: { at: [0, 0, 70], r: 104, h: 202 }, marks: [['r', [14, 0, 215], 'Holder'], ['r', [0, 0, 140], 'Shank'], ['l', [-18, 0, 60], 'Robot joint'], ['r', [26, 0, 60], 'Battery'], ['l', [-48.8, 0, 14], 'Gears'], ['r', [30, 0, 6.5], 'Screw'], ['l', [-58, 0, -111], 'Pad'], ['r', [62, 0, -60], 'Finger']] },
    pad: { n: 'Pad', ax: 1, at: 0, side: -1, az: -Math.PI / 2, el: .04, vise: true, look: { at: [56, 0, -108], r: 27 }, marks: [['l', [56.5, 0, -103], 'Pad'], ['r', [60.5, 0, -100], 'Thrust bearing'], ['r', [65, 0, -122], 'Spring ball'], ['r', [70, 0, -106], 'Washer']] },
    gears: { n: 'Gears', ax: 0, at: -48.8, side: -1, az: Math.PI, el: .04, vise: false, look: { at: [-48, 0, 36], r: 54 }, marks: [['r', [-48.8, -8, 64], '48 teeth'], ['r', [-48.8, -8, 2], '33 teeth']] },
  },
  note: 'Prices marked “about” are my estimates or what shops listed on Dec 19. The joint is simplified from its maker’s drawing.',
};

// ---------------------------------------------------------------- notes
export const NOTES = [
  { t: 'How does it know it has a part?', vise: true, p: ['By the motor’s torque and by where the jaws are. It reports done when the motor has reached its torque, the jaws stand still, and the pads met something between Smallest part and Largest part. For a 4 in blank that is 3.85 to 4.15 in.', 'If the jaws close past that, nothing was there. If they meet something sooner, it’s a chip, a crooked part or the wrong size. Either way the Haas gets no finish signal and your phone shows why.', 'While it holds a part, your phone shows the width it measured. If a part slips out on the way to a vise, that vise closes on nothing and reports it.'],
    look: { az: -1.2, el: .3, at: [0, 0, -96], r: 84 }, marks: [{ k: 'dim', a: [-50.8, 0, -84], b: [50.8, 0, -84], t: '3.85 to 4.15 in', o: [0, -58] }] },
  { t: 'How hard does it hold?', vise: true, p: ['About 106 lb on each side of the part. That holds roughly 42 lb of smooth, wet steel, so a 10 lb part has four times the grip it needs.', 'The number is worked out, not measured. Check it once between the jaws with a small load cell and type the correction in on your phone.'],
    look: { az: -1.4, el: .2, at: [0, 0, -90], r: 80 }, marks: [{ k: 'tag', c: [-56, -10, -104], t: '106 lb', o: [-34, 74] }, { k: 'tag', c: [56, -10, -104], t: '106 lb', o: [34, 74] }] },
  { t: 'Can it drop the part?', vise: true, p: ['Not from losing power. The screw moves the jaws 2 mm a turn, too fine for the part to push it back, so the jaws stay shut with the battery out.', 'It opens only on an order from the Haas or from your phone. RESET doesn’t open it.'],
    look: { az: -1.35, el: -.30, at: [0, 0, 0], r: 62 }, hide: ['gpart', 'gwin', 'gws*'], sel: ['gscr'], ghost: ['gbody', 'gAslide', 'gBslide'], marks: [{ k: 'tag', c: [30, 0, 6.5], t: '8 mm screw', o: [40, 80] }] },
  { t: 'How it turns a part over', vise: true, flip: Math.PI / 2, p: ['The pads sit on thrust bearings, so the part can swing between them like a wheel. A spring ball in each finger clicks into the pad every half turn and keeps it from swinging by itself.', 'The gripper slides one edge of the part into a shoe on the table and drives a half circle over it. The shoe does the turning.', 'Try it with the Turn over button on the Grip tab.'],
    look: { az: -1.0, el: .2, at: [0, 0, -100], r: 96 }, marks: [{ k: 'tag', c: [62, 0, -111], t: 'Turns here', o: [20, 80] }] },
  { t: 'What sizes can it pick up?', vise: true, p: ['From about 0.1 to 4.7 in wide. The fingers sit on 1/16 in teeth like the top jaws on a lathe. At tooth 0 they hold 3.6 to 4.7 in, and every tooth in takes 1/8 in off both numbers, down to tooth 28.', 'To pick the tooth, take the part’s width from 3.9 in and multiply by 8. A 3 in part goes on tooth 7. Anything over 3.9 in goes on tooth 0.', 'Two screws in each finger. Put both fingers on the same tooth, then type the number in on your phone.', '4.7 in is the most, because the parked jaws have to stay inside the tool changer’s 5 in and the open ones need 0.2 in of room on each side. The pads are 1 in round, so a part needs about an inch of height. It can turn over a 1.5 in thick part up to 6.4 in long.'],
    look: { az: -1.15, el: -.35, at: [24, 0, -30], r: 56 }, hide: ['gpart'], sel: ['gAfing', 'gBfing'], marks: [{ k: 'tag', c: [37.5, 2, -27], t: 'Teeth', o: [30, 80] }] },
  { t: 'Does it fit the VF-4SS carousel?', vise: false, p: ['Yes, as a large and heavy tool. With the jaws parked it is 4.92 in across. The limit is 5 in, and the pockets on both sides have to stay empty. Mark it L and H in the tool table.', 'It is 12.53 in below the gauge line and weighs 8.8 lb with the holder. The limits are 13 in and 12 lb.', 'The program closes the jaws before every tool change, so it goes into the pocket at its smallest.'],
    look: { az: -1.0, el: .12, at: [0, 0, 72], r: 110, h: 204 }, marks: [{ k: 'dim', a: [0, -70, 193.2], b: [0, -70, -125], t: '12.53 in', o: [96, 0] }] },
  { t: 'It must never spin', vise: false, p: ['The battery and the jaws are not balanced and not made for it. Nothing in my G-code turns the spindle with the gripper in it.', 'Name it GRIPPER in the tool table, and never run a cutting program with its tool number.'],
    look: { az: -1.0, el: .2, at: [0, 0, 70], r: 110, h: 212 }, marks: [] },
  { t: 'What gives when it sets a part down?', vise: true, p: ['The body hangs on four springs and can rise a quarter inch. The program goes 0.02 in past the table when it sets a part down, and the springs take it up.', 'After letting go it closes, comes back down and presses on the part with its fingertips while the vise clamps. That keeps the part down on the jaw steps.'],
    look: { az: -1.0, el: .12, at: [0, 0, 118], r: 48 }, sel: [...R('gsp', 4)], ghost: ['gbody', 'gshank'], hide: ['gwin', 'gws*'], marks: [{ k: 'tag', c: [23, 0, 112], t: 'Springs', o: [60, 30] }] },
  { t: 'How do you charge it?', vise: false, p: ['Take it out of the machine. Unscrew the cap on top, beside the holder, and plug the charger cord in. It can stay in its holder.', 'It takes the same 25.2 V charger as the vises, 3 A or less. Put the cap back on before it goes into the machine.', 'I don’t know yet how long it runs on a charge. Charge it every night until you do.'],
    look: { az: -.85, el: .55, at: [30, -8, 108], r: 52 }, sel: ['gchg', 'gchgc'], marks: [{ k: 'tag', c: [44, -12, 122], t: 'Charging socket', o: [26, -52] }] },
  { t: 'What isn’t proven yet', vise: true, p: ['Nothing here has been built. The grip force, the battery life and the half turn have only run in simulation.', 'Coolant is the part I’d watch. The covers need a thin bead of silicone, and the screw channel is open at the bottom, so blow it out now and then.'],
    look: { az: -1.0, el: .2, at: [0, 0, 70], r: 110, h: 212 }, marks: [] },
];
