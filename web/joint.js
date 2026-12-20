// The vise drive: what it is made of and how it moves. Geometry lives in joint.json; everything a person reads is here.
import { R, to, arm } from './common.js';

// ---------------------------------------------------------------- what turns and what slides. mm, +X is your left as you face the vise, +Y towards you, +Z up
const HUB = { o: [0, 0, 0], a: 1, k: 1 };
export const rot = {}, slide = {};
for (const i of ['hub', 'jstar', 'jring', 'vscrew', ...R('hs', 6), ...R('hd', 3)]) rot[i] = HUB;
for (const i of ['vjawM', 'vmov', 'vjb0', 'vjb1', 'ssw', 'sswp', 'scov', 'scs0', 'scs1', 'sspr']) slide[i] = 'jaw'; for (const i of ['spin', 'soring']) slide[i] = 'pin'; for (const i of ['clip', 'cable', 'holder', 'hseta', 'hsetb']) slide[i] = 'dock';

// ---------------------------------------------------------------- at each torque setting, from sizing_b.py : ft-lb, % of joint peak, s to clamp from 1/4 in, s to release, J per cycle, cycles per charge, s of plug contact at 3 A, -, Kurt manual lb, Kurt catalog lb
export const RUN = [
  [2, 3, 3.64, 3.64, 155, 1241, 2.4, 0, null, null], [3, 4, 3.64, 3.64, 156, 1230, 2.4, 0, null, null], [4, 6, 3.64, 3.64, 157, 1219, 2.4, 0, null, null], [5, 7, 3.64, 3.64, 159, 1208, 2.4, 0, null, null], [7.5, 10, 3.64, 3.64, 163, 1180, 2.5, 0, null, null], [10, 14, 3.64, 3.64, 166, 1152, 2.6, 0, 512, 786], [12.5, 17, 3.64, 3.64, 171, 1123, 2.6, 0, 756, 1040], [15, 21, 3.64, 3.64, 175, 1094, 2.7, 0, 1000, 1293], [20, 28, 3.64, 3.64, 185, 1036, 2.9, 0, 1487, 1800], [25, 35, 3.64, 3.64, 196, 978, 3.0, 0, 1976, 2154], [30, 42, 3.64, 3.64, 208, 921, 3.2, 0, 2464, 2508],
];

// ---------------------------------------------------------------- parts
const WC = { wb1: 'wred', wb2: 'wblack', wb3: 'wred', wb4: 'wblack', wc1: 'wred', wc2: 'wblack', wc3: 'wwhite', wc4: 'wgreen', wc5: 'wyellow', wd1: 'wred', wd2: 'wblack', wd3: 'wred', wd4: 'wblack', wd5: 'wwhite', wd6: 'wred', wd7: 'wblack', we1: 'wblue', we2: 'wblue', fuse: 'wred', sleevea: 'wred', sleeveb: 'wblack', gplug: 'white', r1k: 'wyellow', rterm: 'comb', sens: 'pcb', sensr: 'chip', sensc: 'chip' }, wired = id => WC[id];
const JP = ['jbody', 'jring', 'jstar', ...R('jn', 8), ...R('jr', 8), 'jsocka', 'jsockb', 'jplug'];
export const ITEMS = [
  { g: 'Robot joint', n: 'Robot joint', ids: JP, fin: id => id === 'jbody' ? 'joint' : id === 'jring' ? 'steel' : id === 'jstar' ? 'alu2' : id[1] === 's' || id === 'jplug' ? 'xt30' : 'black', q: 1, spec: 'DAMIAO DM-J6248P-2EC', shop: 'Motor, 48:1 gearbox, driver and encoders in one unit. 97 Nm peak. Drawn from the maker’s drawing, without its insides.', w: 633, buy: '$265', ex: id => id === 'jplug' ? to(24, 150, 0) : to(0, 150, 0) },
  { g: 'Robot joint', n: 'Joint screws', ids: [...R('js', 8), ...R('jw', 8), 'jd0', 'jd1'], fin: id => id[1] === 's' ? 'black' : id[1] === 'w' ? 'rubber' : 'ground', q: 8, whole: true, spec: 'M4 x 30 with sealing washers, and 2 dowels', shop: 'They go in from the vise side.', w: 35.8, buy: 'about $12', ex: id => id[1] === 'd' ? to(0, 48, 0) : to(0, id[1] === 'w' ? -44 : -66, 0) },

  { g: 'Output', n: 'Hub', ids: ['hub'], fin: 'ss', q: 1, spec: '17-4 stainless, 3/4 hex socket', shop: 'Hex 19.25 mm across flats, 32.6 deep. Drill the six Ø7.2 screw holes first. They take out the corners, so an end mill can finish the flats.', w: 251.8, ex: () => to(0, 92, 0) },
  { g: 'Output', n: 'Hub screws', ids: [...R('hs', 6), ...R('hd', 3)], fin: id => id[1] === 's' ? 'black' : 'ground', q: 6, whole: true, spec: 'M4 x 10 cap head, and 3 dowels Ø4 x 10', w: 15.2, buy: 'about $3', ex: id => to(0, id[1] === 's' ? 40 : 110, 0) },
  { g: 'Output', n: 'Shaft seal', ids: ['seal'], fin: 'seal', q: 1, spec: 'FKM, 40 x 52 x 7', shop: 'Spring side faces the vise, to keep coolant out.', w: 9.2, buy: 'about $8', ex: () => to(0, -48, 0) },

  { g: 'Housing', n: 'Housing', ids: ['body'], fin: 'alu', q: 1, spec: '6061-T6, one block', shop: 'Two setups. Joint bore Ø61.3, seal bore Ø52 H8. Two dowel holes set the joint on center.', w: 1449.6, ex: () => [] },
  { g: 'Housing', n: 'Cover', ids: ['cover'], fin: 'alu', q: 1, spec: '6061, one piece', shop: 'Bore Ø77.2, 42 deep. Port hole Ø28.2. The pocket on the battery side holds the power switch.', w: 421.7, ex: () => to(0, 255, 0) },
  { g: 'Housing', n: 'Cover seal', ids: ['oring'], fin: 'rubber', q: 1, spec: 'O-ring, 160 x 2 mm, in a 1.5 mm groove', w: 2.1, buy: 'about $3', ex: () => to(0, 232, 0) },
  { g: 'Housing', n: 'Cover screws', ids: R('ls', 6), fin: 'black', q: 6, whole: true, spec: 'M4 x 16, flat head', w: 10.9, ex: () => to(0, 292, 0) },
  { g: 'Housing', n: 'Button and vent', ids: ['button', 'vent'], fin: 'ss', q: 2, spec: 'Sealed M12 push button, M12 breather', w: 19.3, buy: 'about $22', ex: () => to(0, 302, 0) },

  { g: 'Mounting', n: 'Clamp arms', ids: ['armL', 'armR'], fin: 'tool', q: 2, spec: '4140 prehard, left and right', shop: 'The inside faces clear the sides of the vise by 0.2 mm.', w: 516, ex: id => arm(id, 48, -20, 0) },
  { g: 'Mounting', n: 'Side clamps', ids: ['clampL', 'clampR', 'padL', 'padR'], fin: id => id[0] === 'p' ? 'brass' : 'black', q: 2, spec: 'M8 set screw with a Ø16 swivel pad', w: 26.4, buy: 'about $12', ex: id => id[0] === 'p' ? arm(id, 22, -20, 0) : arm(id, 76, -20, 0) },
  { g: 'Mounting', n: 'Height screws', ids: ['heightL', 'heightR'], fin: 'black', q: 2, whole: true, spec: 'M6 set screw, rests on the vise bed', w: 3.1, ex: id => arm(id, 48, -20, 26) },
  { g: 'Mounting', n: 'Arm screws', ids: [...R('asL', 3), ...R('asR', 3)], fin: 'black', q: 6, whole: true, spec: 'M6 x 20 cap head', w: 45.2, ex: id => arm(id, 48, -50, 0) },

  { g: 'Power and control', n: 'Battery pack', ids: ['pack'], fin: 'pack', q: 1, spec: '6S 18650 drone pack, 22.2 V, 67 Wh', w: 297, buy: '$69', ex: () => to(0, 120, 0) },
  { g: 'Power and control', n: 'Battery protection', ids: ['bms', ...R('bf', 8)], fin: id => id === 'bms' ? 'pcb' : 'chip', q: 1, spec: '6S board with balancing, 20 A or more', w: 25, buy: 'about $15', ex: () => to(0, 150, 0) },
  { g: 'Power and control', n: 'Radio controller', ids: ['atom', 'canb', 'term'], fin: id => id === 'atom' ? 'comb' : id === 'term' ? 'term' : 'white', q: 1, spec: 'M5Stack ATOM Lite on its CAN base', w: 27, buy: 'about $20', ex: () => to(0, 112, 0) },
  { g: 'Power and control', n: '5 V converter', ids: ['buck', 'buckl'], fin: id => id === 'buck' ? 'pcb' : 'chip', q: 1, spec: 'Runs the controller from the battery', w: 4, buy: 'about $12', ex: () => to(0, 112, 0) },
  { g: 'Power and control', n: 'Power switch', ids: ['psw', 'pswf'], fin: id => id === 'psw' ? 'pcb' : 'chip', q: 1, spec: 'Pololu 2813, 40 V, 16 A', shop: 'Shuts the joint off between clamps. It sits in the cover, between the battery and the joint plug.', w: 2.7, buy: '$9', ex: () => to(0, 112, 0) },
  { g: 'Power and control', n: 'Power port', ids: ['port', 'portnut', 'pad_a', 'pad_b', 'taba', 'tabb'], fin: id => id[0] === 'p' && id[1] === 'o' ? 'acetal' : 'gold', q: 1, spec: 'Rosenberger MagCode 24 V, magnetic', shop: 'Its contacts stay dead until the clip is on. Outside diameter is my guess.', w: 31.9, buy: 'about $35', ex: id => to(0, id === 'portnut' ? 215 : 302, 0) },
  { g: 'Power and control', n: 'Sense board', ids: ['sens', 'sensr', 'sensc'], fin: wired, q: 1, spec: 'Two resistors and a capacitor on a scrap of board', shop: '100k from battery plus, 10k and 100 nF to ground. One pin reads the battery and the push button.', w: 1, buy: 'about $1', ex: () => to(0, 112, 0) },

  { g: 'Wiring', n: 'Power wires', ids: ['wb1', 'wb2', 'wb3', 'wb4', 'fuse'], fin: wired, q: 4, spec: '16 AWG silicone, 15 A fuse in the red one', shop: 'Battery board to switch to joint. Each piece is about an inch, so the heavy current never crosses the box.', w: 4, buy: 'about $6', ex: () => to(0, 190, 0) },
  { g: 'Wiring', n: 'Charging wires', ids: ['wc1', 'wc2', 'sleevea', 'sleeveb'], fin: wired, q: 2, spec: '18 AWG silicone, red and black', shop: 'From the port, behind the joint, to the battery side of the switch. Push-on connectors at the port.', w: 8, buy: 'about $3', ex: () => to(0, 190, 0) },
  { g: 'Wiring', n: 'Signal wires', ids: ['wc3', 'wc4', 'wc5', 'wd1', 'wd2', 'wd3', 'wd4', 'wd5', 'wd6', 'wd7', 'we1', 'we2', 'gplug', 'r1k', 'rterm'], fin: wired, q: 12, spec: '24 to 28 AWG', shop: 'White and green are CAN. Twist them together, and fit the 120 ohm resistor at the CAN base. One 4-pin Grove plug feeds the controller.', w: 8, buy: 'about $6', ex: () => to(0, 190, 0) },

  { g: 'On the robot', n: 'Power clip', ids: ['clip', 'cable'], plug: true, fin: id => id === 'clip' ? 'acetal' : 'rubber', q: 1, spec: 'Rosenberger MagCode 24 V, fed by a 25.2 V charger', w: 23.6, buy: 'about $35', ex: () => to(0, 330, 0) },
  { g: 'On the robot', n: 'Clip holder', ids: ['holder', 'hseta', 'hsetb'], plug: true, fin: id => id === 'holder' ? 'alu' : 'black', q: 1, spec: '6061, four M6 holes on a 50 mm circle', shop: 'Redrawn. It is longer and cut away on one side, so it clears the round cover.', w: 196, ex: () => to(0, 350, 0) },

  { g: 'Clamp sensor', n: 'Sensor jaw', ids: ['vjawM'], bg: true, fin: 'alu', q: 1, spec: 'Moving jaw, 6061, with a 1 in step for the part', shop: 'Ream 8.06 mm for the pin. The pocket and the cable slot are cut from the back.', w: 306, ex: () => [] },
  { g: 'Clamp sensor', n: 'Sensor pin', ids: ['spin', 'soring'], bg: true, fin: id => id === 'spin' ? 'ss' : 'rubber', q: 1, spec: '17-4 stainless, 8 mm, with an O-ring', shop: 'It stands 1.2 mm out of the jaw until a part pushes it flush.', w: 8.3, ex: () => [] },
  { g: 'Clamp sensor', n: 'Sensor spring', ids: ['sspr'], bg: true, fin: 'steel', q: 1, spec: '3/8 in outside, about 10 lb when the pin is in', w: 1.5, buy: 'about $2', ex: () => [] },
  { g: 'Clamp sensor', n: 'Sealed switch', ids: ['ssw', 'sswp'], bg: true, fin: id => id === 'ssw' ? 'comb' : 'white', q: 1, spec: 'Omron D2HW-BR203M, IP67, wires molded in', shop: 'Normally open. It closes when the pin is pushed in.', w: 3, buy: '$7', ex: () => [] },
  { g: 'Clamp sensor', n: 'Pocket cover', ids: ['scov', 'scs0', 'scs1'], bg: true, fin: id => id === 'scov' ? 'alu' : 'black', q: 1, spec: '6061, 2 screws M3, sealed with silicone', w: 6, ex: () => [] },
  { g: 'Clamp sensor', n: 'Cable and gland', ids: ['scab', 'sgl', 'wsa', 'wsb'], bg: true, fin: id => id === 'sgl' ? 'ss' : id === 'scab' ? 'rubber' : id === 'wsa' ? 'wred' : 'wblue', q: 1, spec: 'Two-wire cable through an M12 gland', shop: 'Leave a loop long enough for all the jaw travel you use.', w: 20, buy: 'about $12', ex: () => [] },

  { g: 'Vise', n: 'Kurt DX6', ids: ['vbase', 'vways', 'vsup', 'vsups0', 'vsups1', 'vscrew', 'vfix', 'vmov'], bg: true, fin: id => ({ vways: 'ways', vscrew: 'ground', vsups0: 'black', vsups1: 'black', vsup: 'steel' })[id] || 'iron', q: 1, spec: 'Simplified from Kurt’s catalog drawing', ex: () => [] },
  { g: 'Vise', n: 'Fixed step jaw', ids: ['vjawF'], bg: true, fin: 'alu', q: 1, spec: '6061, same step as the sensor jaw', shop: 'The steps replace loose parallels, which would fall over when the gripper lifts the part.', w: 331, ex: () => [] },
  { g: 'Vise', n: 'Jaw screws', ids: R('vjb', 4), bg: true, fin: 'black', q: 4, whole: true, spec: '1/2-13 cap head', w: 220, ex: () => [] },
  { g: 'Vise', n: 'Part in the vise', ids: ['vpart'], bg: true, fin: 'stock', q: 1, spec: 'A 4 x 6 x 1.5 in block', ex: () => [] },
];

export const D = {
  file: 'joint.json', bytes: 629295, size: '8.03 x 4.48 x 3.46 in, 8.5 lb', peak: 'of joint peak', front: 'cover', tabs: ['clamp', 'explode', 'section', 'parts', 'measure', 'checks'],
  shell: ['body', 'cover', 'oring', ...R('ls', 6)],
  home: { az: 1.02, el: 0.50 }, open: { az: 0.62, el: 0.34 }, homeTall: { az: 1.10, el: 0.62 }, openTall: { az: 1.22, el: 0.80 },
  viseFit: [[-94, -8, -37], [94, -8, -37], [-76, -188, 80], [76, -188, 80]],
  call: [['cover', 'Cover'], ['port', 'Power port'], ['jbody', 'Robot joint'], ['hub', 'Hub'], ['body', 'Housing'], ['pack', 'Battery'], ['canb', 'Radio controller'], ['armR', 'Clamp arm'], ['oring', 'Cover seal']],
  cuts: {
    side: { n: 'Side', ax: 0, at: 0, side: 1, az: 0, el: .08, vise: true, look: { at: [0, 46, 0], r: 80 }, marks: [['t', [0, -16, 5], 'Vise screw'], ['t', [0, 22, 17], 'Hub'], ['t', [0, 41, 23], 'Seal'], ['t', [0, 84, 20], 'Robot joint'], ['b', [0, 9, -41], 'Drain slot'], ['b', [0, 56, -38], 'Housing'], ['b', [0, 104, -41], 'Cover']] },
    top: { n: 'Top', ax: 2, at: 0, side: 1, az: Math.PI / 2, el: Math.PI / 2, vise: false, marks: [['t', [66, 30, 0], 'Battery'], ['t', [0, 24, 0], 'Hub'], ['t', [-70, 12, 0], 'Radio controller'], ['b', [52, 86, 0], 'Power switch'], ['b', [0, 88, 0], 'Robot joint'], ['b', [-69.5, 70, 0], 'Power port']] },
    sensor: { n: 'Clamp sensor', ax: 2, at: 69.5, side: 1, az: Math.PI / 2, el: Math.PI / 2, vise: true, look: { at: [-8, -192, 69.5], r: 34 }, own: true, marks: [['t', [0, -197, 69.5], 'Pin'], ['t', [-18, -186, 69.5], 'Switch'], ['b', [0, -184.5, 69.5], 'Spring'], ['b', [10, -180, 69.5], 'Cover'], ['t', [30, -205, 69.5], 'Part']] },
    hub: { n: 'Hub', ax: 1, at: 20, side: 1, az: Math.PI / 2, el: .06, vise: true, marks: [['t', [66, 20, 20], 'Battery'], ['t', [0, 20, 17], 'Hub'], ['t', [-70, 20, 0], 'Controller'], ['b', [0, 20, -4], 'Vise hex'], ['b', [70, 20, -40], 'Housing']] },
  },
  note: 'Prices marked “about” are my estimates. The joint is simplified from its maker’s drawing, the vise from Kurt’s.',
};

// ---------------------------------------------------------------- notes. look: az, el, at = point to center, r = mm that must fit around it. marks are in assembled mm
export const NOTES = [
  { t: 'How does it know it has a part?', vise: true, p: ['A pin stands 1.2 mm out of the moving jaw. The part pushes it flush against a light spring, about 10 lb, and the sealed switch behind it closes.', 'The finish signal needs both: the pin in, and the screw at its torque. If the jaw closes on nothing, the Haas stays stopped and the box reports a fault.', 'While the part is clamped the drive looks at the pin about twice a second. If it lets go, the “vise is clamped” contact opens and the box beeps.'],
    cut: { n: [0, 0, 1], d: 69.5 }, look: { az: Math.PI / 2, el: 1.12, at: [-14, -192, 69.5], r: 36 }, hideDrive: true, marks: [{ k: 'tag', c: [0, -196, 69.5], t: 'Pin', o: [-34, -62] }, { k: 'tag', c: [-18, -186, 69.5], t: 'Switch', o: [44, -76] }, { k: 'tag', c: [4.5, -186, 69.5], t: 'Spring', o: [-62, 70] }] },
  { t: 'Light clamps for Op 2', vise: true, p: ['Set the torque on your phone, in inch-pounds or foot-pounds, from 20 in-lb to 30 ft-lb. In my simulation, clamps from 20 in-lb to 25 ft-lb landed within about 7 in-lb.', 'The drive runs the jaw fast until the pin trips, then creeps the last bit. That keeps the weight of the turning parts from overtightening a light clamp.', 'It learns each part once. A jaw that stops somewhere else is reported as no part.'],
    look: { az: .86, el: .5, at: [0, -60, 30], r: 150 }, marks: [{ k: 'tag', c: [0, -197, 99], t: 'Creeps the last 0.05 in', o: [84, 4] }] },
  { t: 'What turns the screw?', vise: false, p: ['A ready-made robot joint: motor, 48:1 gearbox, driver and encoders in one can. It sits on the center line of the vise screw and turns the hub directly, so there are no gears to cut.', 'That leaves six parts to machine for the drive: housing, cover, hub, two arms and the robot’s clip holder.'],
    look: { az: .72, el: .30, at: [0, 58, 0], r: 56 }, only: [...JP, 'hub', ...R('hs', 6), ...R('hd', 3)], marks: [{ k: 'tag', c: [0, 84, 38], t: 'Robot joint', o: [40, -44] }, { k: 'tag', c: [14, 18, 14], t: 'Hub', o: [-40, -60] }] },
  { t: 'Will it clear the table and the door?', vise: true, p: ['The front of the vise has to be flush with or past the table edge. The housing hangs 0.28 in below the table top.', 'It sticks out 4.5 in past the vise. Check your door and front sheet metal with the table all the way forward.'],
    look: { az: 0, el: .04, at: [0, 30, 6], r: 100 }, marks: [{ k: 'dim', a: [0, 0, 50], b: [0, 114.25, 50], t: '4.50 in', o: [0, -34] }, { k: 'dim', a: [0, -52, 0], b: [0, -52, -36.78], t: '1.448 in', o: [-20, 70] }] },
  { t: 'What holds the part if power dies?', vise: true, p: ['The vise screw does, the same as when you take the handle off. The joint only turns the screw.', 'To open it with a dead battery, snap the charger clip on and press the button. Or loosen the two side clamps, slide the drive off and use your handle.'],
    look: { az: .62, el: .56, at: [84, -8, 20], r: 50 }, sel: ['armL'], marks: [{ k: 'tag', c: [102, -22, 21.7], t: 'M8 side clamp', o: [-40, 76] }, { k: 'tag', c: [70, -5.75, 45.7], t: 'M6 height screw', o: [60, -40] }] },
  { t: 'How it’s wired', vise: false, p: ['The battery, power switch and joint plug sit next to each other, so the 16 A path is only a few inches long. Five thin wires cross behind the joint to the port and the radio controller.', 'One 4-pin plug connects the controller: 5 V, ground, the switch, and one wire that reads both the battery and the push button. The clamp sensor goes to pin G33 on the CAN base, with a 3.3k resistor up to 3V3.', 'Fit a 120 ohm resistor across the two CAN screws. The CAN base doesn’t have one.'],
    look: { az: 1.42, el: 1.02, at: [0, 58, 0], r: 82 }, only: ['w*', 'fuse', 'sleeve*', 'gplug', 'r1k', 'rterm', 'sens*', 'psw', 'pswf', 'bms', 'bf*', 'pack', 'atom', 'canb', 'term', 'buck*', 'jplug', 'port', 'pad_*', 'button', 'tab*'], marks: [{ k: 'tag', c: [54, 86, 8], t: 'Power switch', o: [-34, 70] }, { k: 'tag', c: [-64, 12, 22], t: 'Controller', o: [0, -50] }, { k: 'tag', c: [66, 24, 35.5], t: 'Battery', o: [10, -28] }, { k: 'tag', c: [4, 103, 36], t: 'Thin wires', o: [26, 66] }] },
  { t: 'How it sleeps and wakes', vise: false, p: ['Between clamps the joint is switched off and the radio naps, waking about twice a second to listen. The vise screw holds the part the whole time.', 'In my simulation it takes about 6 seconds from the Haas’s order to clamped, 8 for a very light clamp, and 5 to open.', 'If the signal, the radio or the controller drops out in the middle of a move, the joint stops and the box reports a fault.'],
    look: { az: 1.28, el: .42, at: [-66, 40, 0], r: 46 }, hide: ['cover', 'oring', 'ls*', 'port*', 'pad_*', 'tab*', 'button', 'vent', 'sleeve*'], sel: ['atom', 'canb'], marks: [{ k: 'tag', c: [-70, 24.6, -4], t: 'Radio controller', o: [-58, -92] }] },
  { t: 'How it knows the torque', vise: false, p: ['The joint reports its motor current, and torque follows from that. 25 ft-lb takes about 35% of what it can do.', 'Gear drag blurs the reading, so check it against a torque wrench and type the correction in. For light clamps, check it again with an inch-pound wrench.'],
    look: { az: .9, el: .34, at: [0, 70, 0], r: 58 }, sel: ['jbody'], hide: ['cover', 'oring', 'ls*', 'port*', 'pad_*', 'tab*', 'button', 'vent', 'psw', 'pswf', 'w*', 'fuse', 'sleeve*'], marks: [{ k: 'tag', c: [0, 84, 38], t: 'Robot joint', o: [56, -40] }] },
  { t: 'How long does the battery last?', vise: false, power: 'plug', p: ['At 12 parts an hour, about 65 hours on a charge if it sleeps between clamps. The sleep power is my guess.', 'The magnetic port tops it up, by hand or from a robot. Use a charger of 3 A or less.', 'The port’s contacts stay dead until the clip is on. Its maker rates it for 4,000 switchings under load, so top up now and then instead of docking for every part.'],
    look: { az: 2.12, el: .34, at: [-66, 108, 0], r: 66 }, marks: [{ k: 'tag', c: [-69.5, 79.8, 0], t: 'Power port', o: [-52, 84] }, { k: 'tag', c: [-69.5, 150, 18], t: 'Power clip', o: [0, -70] }] },
  { t: 'Cutting the hub', vise: false, p: ['Drill the six 7.2 mm screw holes first. They land on the corners of the hex, so an ordinary end mill can finish the six flats. No broach.', 'Three 4 mm dowels carry the torque into the joint, and the six M4 screws only hold it on.'],
    look: { az: -1.15, el: .30, at: [0, 26, 0], r: 27 }, only: ['hub', ...R('hs', 6)], marks: [{ k: 'tag', c: [11, 5.5, 6.2], t: 'Screw hole at each corner', o: [30, -84] }] },
  { t: 'What isn’t proven yet', vise: false, p: ['Nothing here has been built or tested. Friction, the drag in your vise screw, the power it uses asleep and the joint’s start-up time are assumptions.', 'The program has only run against a simulated joint, vise and radio. Radio range out of an aluminum housing is untested. The joint has no stated sealing, so the housing has to keep the coolant out.', 'DigiKey’s US store no longer lists the power port, so it may have to come from Germany.'],
    look: { az: 1.02, el: .50, at: [0, 52, 0], r: 112 }, marks: [] },
];
