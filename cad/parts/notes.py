"""what the parts page says about each part. sizes in inches, checked against the solids by check.py
up, right : which way of the assembly points up and to the right when the part lies on the bench
stock : ('bar', thick, wide, long), ('round', dia, long), ('sheet', name, thick, wide, long)   ; keep : sides that can stay as the stock comes
notes : (kind, text, faces to light up, side to look from).  kind : 'cut' takes care, 'save' could be easier, 'fit' has to fit something"""
from math import hypot
AL, SS, PH, AS = '6061-T6 aluminum', '17-4 PH stainless', '4140 prehard steel', '7075-T6 aluminum'
# ---- ways to pick faces : functions of a face record q with k, R, hole, full, lo, hi, n, c (all in assembly mm)
near = lambda a, b, t=.06: abs(a-b) < t
def cyl(R, hole=True, full=None, where=None): return lambda q: q.k == 'cyl' and q.hole == hole and near(q.R, R) and (full is None or q.full == full) and (where is None or where(q))
def hole(*D, where=None): return lambda q: q.k in ('cyl', 'cone') and q.hole and q.full and any(near(2*q.R, d) for d in D) and (where is None or where(q))
def flat(ax, at, where=None): return lambda q: q.k == 'plane' and abs(q.n[ax]) > .999 and near(q.lo[ax], at) and near(q.hi[ax], at) and (where is None or where(q))
def any_(*F): return lambda q: any(f(q) for f in F)
DRIVE, JAWS, GRIP, TRAY, FLIP = 'Vise drive', 'Jaws and clamp sensor', 'Gripper', 'Trays', 'Flip station'
P = [
dict(k='B1', n='Housing', g=DRIVE, q=2, mat=AL, up='+Y', right='-X', stock=('bar', 2.75, 3.625, 8.25), cuts='TBK', how='Mill', notes=[
  ('cut', 'Both bays are 2.45 in deep. The corners are R 0.260, so a 1/2 in end mill fits, with 2.5 in of reach.', cyl(6.6), 'T'),
  ('cut', 'Only 0.046 in of metal is left between the joint bore and the eight M4 screw holes. The robot joint sets that spacing.', any_(hole(4.4), cyl(30.65)), 'T'),
  ('cut', 'The O-ring groove is 0.110 in wide and 0.059 in deep. A 3/32 in end mill fits.', flat(1, 66.75), 'T'),
  ('fit', 'Seal bore 52 mm H8, which is 2.0472 in, +0.0018, -0. Joint bore 61.3 mm. Two 4 mm dowel holes, 34.00 mm each side of center.', any_(cyl(26), cyl(30.65), hole(4.0)), 'B'),
  ('save', 'It finishes 3.465 in wide. A 3-1/2 in bar would leave only 0.017 in a side. Trim the part to 3.44 in and 3-1/2 bar works.', any_(flat(2, 44), flat(2, -44)), 'F'),
  ('fit', 'The battery end is square, so the battery box sits flush. A slot with round ends, 0.55 x 1.46 in, goes through to the box, and four M4 holes hold it.', any_(cyl(6.9), hole(3.3, where=lambda q: q.c[0] > 90)), 'L')]),
dict(k='B2', n='Cover', g=DRIVE, q=2, mat=AL, up='+Y', right='-X', stock=('bar', 2, 3.625, 8.25), cuts='TB', how='Mill', notes=[
  ('cut', 'The two side pods are 1.6 in deep with R 0.157 corners. A 5/16 in end mill only just fits. A 1/4 in one turns them better, at 6.4 diameters of reach.', cyl(4.0), 'B'),
  ('cut', '{chips}% of the block turns into chips and the flange ends up 0.315 in thick. Rough both sides before you finish the sealing face.', flat(1, 68.25), 'B'),
  ('fit', 'Can bore 77.2 mm, 1.65 in deep. The sealing face has to be flat.', any_(cyl(38.6), flat(1, 68.25)), 'B'),
  ('save', 'Where the pods meet the round can outside, the corners are drawn sharp. Leave your cutter’s radius.', cyl(43.6, hole=False), 'T'),
  ('fit', 'Square on the battery end, like the housing, so the battery box sits flush against both.', flat(0, 102), 'L')]),
dict(k='B3', n='Hub', g=DRIVE, q=2, mat=SS.replace(' stainless', ' stainless'), up='-Y', right='+X', stock=('round', 1.625, 1.75), cuts='TB', how='Lathe, then mill', notes=[
  ('cut', 'Drill the six 7.2 mm holes first. They take out the corners of the hex, so a 5/16 in end mill can finish the flats, 1.28 in deep.', any_(hole(7.2), lambda q: q.k == 'plane' and abs(q.n[1]) < .01 and hypot(q.c[0], q.c[2]) < 11), 'T'),
  ('fit', 'Hex 19.25 mm across the flats, for the 3/4 in vise screw.', lambda q: q.k == 'plane' and abs(q.n[1]) < .01 and hypot(q.c[0], q.c[2]) < 11, 'T'),
  ('fit', 'The outside runs in a shaft seal: 40 mm h11, which is 1.5748 in, +0, -0.0063. Polish it with no tool spiral.', cyl(20.0, hole=False), 'F'),
  ('fit', 'Three 4 mm dowel holes carry the torque. Ream them.', hole(4.0), 'B')]),
dict(k='B4', n='Clamp arm, left', g=DRIVE, q=2, mat=PH, up='-X', right='+Z', stock=('bar', 1.5, 1.75, 2.375), cuts='TFR', how='Mill', notes=[
  ('fit', 'Drawn for a vise screw 1.448 in above the bottom of the vise. The inside face clears the vise by 0.008 in.', flat(0, 76.4), 'T'),
  ('cut', 'The pocket for the swivel pad leaves a 0.074 in wall.', hole(16.6), 'T'),
  ('save', 'It finishes 1.496 in on one side. Take 0.03 in off and it comes out of 1-1/2 in square bar.', flat(0, 102), 'B')]),
dict(k='B5', n='Clamp arm, right', g=DRIVE, q=2, mat=PH, up='+X', right='+Z', stock=('bar', 1.5, 1.75, 2.375), cuts='TKR', how='Mill', notes=[
  ('fit', 'Mirror of the left arm.', flat(0, -76.4), 'T'),
  ('save', 'Same trim as the left arm: 0.03 in off, and 1-1/2 in square bar works.', flat(0, -102), 'B')]),
dict(k='B6', n='Clip holder', g=DRIVE, q=1, mat=AL, up='-Y', right='+X', stock=('round', 2.5, 1.5), keep='outside', cuts='TRLK', how='Lathe, then mill', notes=[
  ('fit', 'Only for charging from a robot. Measure your power clip first: 37 mm for its outside is a guess.', cyl(18.8), 'T'),
  ('cut', 'The two M4 set screws sit a quarter turn apart, so each one is its own setup.', hole(3.3), 'K')]),
dict(k='B7', n='Battery box', g=DRIVE, q=2, mat=AL, up='+X', right='+Y', stock=('bar', 2.25, 3.625, 4.625), cuts='TBK', how='Mill', notes=[
  ('cut', 'The bay is 1.97 in deep with R 0.236 corners. A 3/8 in end mill with 2 in of reach does it.', cyl(6.0), 'T'),
  ('fit', 'The door face seals. The O-ring groove is 0.110 in wide and 0.059 in deep, 0.118 in outside the bay. Keep the face flat.', any_(flat(0, 158), flat(0, 156.5)), 'T'),
  ('fit', 'Cut-out for an Amass XT60E-M plug, 0.65 x 0.34 in, with two M2.5 holes 20.4 mm apart. Check that spacing on your plug before you drill.', any_(cyl(1.5), hole(2.05)), 'T'),
  ('cut', 'The four M4 holes are countersunk into the bay floor, so the pack slides over the screw heads.', hole(4.5), 'T'),
  ('fit', 'The inside face seals on the housing with a 32 x 2 mm O-ring round the slot. Groove 0.110 in wide, 0.059 in deep.', flat(0, 103.5), 'B'),
  ('save', 'The M3 hole for the 9 V clip goes through the 0.236 in back wall from outside. Put thread sealant on the screw.', hole(2.5), 'K')]),
dict(k='B8', n='Battery door', g=DRIVE, q=2, mat=AL, up='+X', right='+Y', stock=('sheet', '1/4 in', .25, 3.625, 4.625), keep='thickness', cuts='T', how='Mill', notes=[
  ('fit', 'Six M4 clearance holes, counterbored 0.295 in across and 0.173 in deep. Drill them from the same layout as the tapped holes in the box.', hole(4.5), 'T'),
  ('save', 'A 1/4 in plate as it comes: only the outline, the holes and a small chamfer round the outside.', flat(0, 164.35), 'T')]),
dict(k='S1', n='Moving jaw with sensor', g=JAWS, q=2, mat=AL, alt='or steel', up='+Y', right='-X', stock=('bar', 1, 2, 6.125), cuts='TB', how='Mill', notes=[
  ('fit', 'Pin hole 8.06 mm. A 0.317 in reamer does it.', hole(8.06), 'B'),
  ('cut', 'The cable groove is one pass with a 3/16 in end mill, 0.27 in deep.', lambda q: q.k == 'plane' and q.lo[0] < -70 and 71.4 < q.lo[2] and q.hi[2] < 76.4, 'T'),
  ('save', '1.735 in tall, like Kurt’s own jaw. 1-3/4 in bar works if one edge stays as the bar comes.', any_(flat(2, 80.319), flat(2, 36.25)), 'F')]),
dict(k='S4', n='Fixed jaw', g=JAWS, q=2, mat=AL, alt='or steel', up='+Y', right='-X', stock=('bar', 1, 2, 6.125), cuts='TB', how='Mill', notes=[
  ('fit', 'The step holds the part 1 in above the vise bed. Cut the steps to suit your parts.', lambda q: q.k == 'plane' and q.hi[2] < 61.7 and abs(q.c[0]) < 37 and q.n[1] > -.5 and q.lo[1] > -350.9, 'T')]),
dict(k='S2', n='Sensor pin', g=JAWS, q=2, mat=SS, up='-Y', right='+X', stock=('bar', .375, .75, 1.5), cuts='TB', how='Lathe, then mill', notes=[
  ('cut', 'The pin sits 0.354 in off the middle of its plate, so it’s a four-jaw job.', cyl(3.98, hole=False), 'T'),
  ('cut', 'The O-ring groove is 0.051 in wide and 0.035 in deep.', cyl(3.1, hole=False), 'F'),
  ('save', 'Easier in two pieces: a turned pin pressed into a flat plate.', lambda q: q.k == 'plane' and abs(q.n[1]) > .9 and q.hi[0]-q.lo[0] > 20, 'T'),
  ('fit', 'Pin 7.96 mm, so it slides in the 8.06 mm hole.', cyl(3.98, hole=False), 'F')]),
dict(k='S3', n='Sensor cover', g=JAWS, q=2, mat='6061 sheet', up='+Y', right='-X', stock=('bar', .09375, 1, 1.875), cuts='T', how='Mill or saw', notes=[
  ('save', '0.080 in sheet works as it comes. It just sits a little deeper in its pocket.', lambda q: q.k == 'plane' and abs(q.n[1]) > .9, 'T')]),
dict(k='G1', n='Body', g=GRIP, q=1, mat=AL, up='-Y', right='+X', stock=('bar', 2.75, 4.375, 4.375), cuts='TLKF', how='Mill', notes=[
  ('cut', 'The chamber is 2.4 in deep with R 0.197 corners. They take a 3/8 in end mill at 6.4 diameters of reach.', cyl(5.0), 'T'),
  ('cut', 'The two 9 mm bush holes have to line up across 3.9 in. Drill and ream both from the gear side.', cyl(4.5), 'L'),
  ('fit', 'Check the robot joint’s six M3 holes, on a 50 mm circle, before you drill.', hole(3.3, 6.18), 'L'),
  ('save', 'It finishes 2.520 in thick, 0.020 in over 2-1/2 in plate.', any_(flat(1, 32), flat(1, -32)), 'F')]),
dict(k='G2', n='Gear cover', g=GRIP, q=1, mat='6061 sheet', up='-X', right='+Z', stock=('sheet', '0.080 in', .0808, 2.5, 3.375), keep='thickness', cuts='T', how='Mill or laser', notes=[]),
dict(k='G3', n='Clear cover', g=GRIP, q=1, mat='Polycarbonate', up='-Y', right='+X', stock=('sheet', '1/8 in', .118, 3.75, 3.875), keep='thickness', cuts='T', how='Mill', notes=[
  ('fit', 'The radio signal goes out through this one, so it can’t be metal.', flat(1, -32), 'T')]),
dict(k='G4', n='Shank', g=GRIP, q=1, mat=PH, up='+Z', right='-X', stock=('round', 2.5, 2.5), cuts='TBF', how='Lathe, then mill', notes=[
  ('fit', '3/4 in shank, +0, -0.0005, like an end mill.', cyl(9.525, hole=False), 'F'),
  ('cut', 'Cut the flat last. Mark it in the machine with M19 first, so the jaws open left and right.', flat(1, 7.3), 'F'),
  ('cut', 'The four spring pockets have flat bottoms, 0.346 in across and 0.157 in deep.', hole(8.8), 'B')]),
dict(k='G5', n='Slide', g=GRIP, q=2, mat=AL, up='-Z', right='-X', stock=('bar', .625, 1.75, 4), cuts='TB', how='Mill', notes=[
  ('cut', 'Three of the countersinks come within about 0.02 in of the edge.', lambda q: q.k == 'cone' and near(q.c[1], 8.5, .3) and q.c[0] < 12, 'T'),
  ('fit', 'The nut block pushes on both ends of the shallow pocket. It’s drawn 15.1 mm long for a 15.0 mm block.', any_(flat(0, 12.95), flat(0, 28.05)), 'B'),
  ('save', 'It finishes 1.488 in wide. Trim it to 1.47 in and 1-1/2 in bar works.', any_(flat(1, -4.6), flat(1, 33.2)), 'F')]),
dict(k='G6', n='Finger', g=GRIP, q=2, mat=AS, up='-Y', right='+Z', stock=('bar', 1.25, 1.75, 4.25), cuts='TFKL', how='Mill', notes=[
  ('cut', 'Three bores share one line: 24.8 mm from one side, 10.04 and 16.4 mm from the other.', any_(hole(24.8), hole(10.04), hole(16.4)), 'K'),
  ('cut', 'The wall round the big bore is 0.063 in.', hole(24.8), 'K'),
  ('fit', 'Run the 45 degree corner all the way up through the foot. With the jaws parked it is what keeps the gripper under the tool changer’s 5 in.', lambda q: q.k == 'plane' and abs(q.lo[0]+q.hi[1]-81.4) < .12 and q.hi[2] > -26, 'T')]),
dict(k='G7', n='Pad', g=GRIP, q=2, mat=PH, up='-X', right='+Y', stock=('round', 1, .75), cuts='TFK', how='Lathe, then mill', notes=[
  ('cut', 'Seven grooves, 0.047 in wide and 0.031 in deep. Use a 3/64 in end mill or a slitting saw.', lambda q: q.k == 'plane' and q.lo[0] > 55.6 and q.hi[0] < 56.5 and q.hi[0] > 56.2, 'T'),
  ('save', '1/16 in wide grooves would do the same job.', lambda q: q.k == 'plane' and q.lo[0] > 55.6 and q.hi[0] < 56.5 and q.hi[0] > 56.2, 'T'),
  ('fit', 'Stem 9.96 mm, so it turns in the finger’s 10.04 mm bore.', cyl(4.98, hole=False), 'F')]),
dict(k='G8', n='Nut block', g=GRIP, q=2, mat='C932 bronze', up='+X', right='+Z', stock=('bar', .625, .75, 1.25), cuts='TL', how='Mill, then tap', notes=[
  ('cut', 'Tr8 x 2 thread: one right hand, one left hand. Or bore it 10.2 mm and glue in the brass nuts that come with the bought screw.', cyl(3.1), 'T')]),
dict(k='G9', n='Pad washer', g=GRIP, q=2, mat='1018 steel', up='+X', right='+Y', stock=('round', .75, .25), cuts='T', how='Lathe', notes=[
  ('save', '0.630 in across, 0.005 in over 5/8 in bar. Make it 5/8 and it’s one countersunk slice.', cyl(8.0, hole=False), 'F')]),
dict(k='G10', n='Stop ring', g=GRIP, q=1, mat=PH, up='+X', right='+Y', stock=('round', .5625, .375), cuts='T', how='Lathe', notes=[
  ('save', '0.512 in across, just over 1/2 in bar. The outside touches nothing, so 1/2 in works as it comes.', cyl(6.5, hole=False), 'F')]),
dict(k='G11', n='Screw', g=GRIP, q=1, mat='303 stainless', up='+Z', right='+X', stock=('round', .375, 4.25), cuts='F', how='Lathe', notes=[
  ('cut', 'Drawn without its thread: Tr8 x 2, left hand on one half and right hand on the other. It’s 13 diameters long, so support it.', cyl(4.0, hole=False), 'F'),
  ('save', 'Or join the halves of the bought screw with a 4 mm spigot and turn only the ends, to 5.96 mm.', cyl(2.98, hole=False), 'F')]),
dict(k='G12', n='Gear hub', g=GRIP, q=1, mat=AL, up='+X', right='+Y', stock=('round', 1.5, .375), cuts='TB', how='Lathe, then drill', notes=[
  ('fit', 'Check the 24.3 mm circle on the real robot joint before you drill.', hole(3.4), 'T')]),
dict(k='C1', n='Stack cap', g=TRAY, q=8, mat='ABS, ASA or PETG', up='+Z', right='+Y', stock=('print', 2.25, 4.625, 6.625), cuts='', how='3D print', notes=[
  ('save', 'Not worth machining. The inside corners are R 0.079 and 1.9 in deep.', cyl(2.0), 'B')]),
dict(k='C2', n='Tray pan', g=TRAY, q=2, mat=AL, up='+Z', right='+Y', stock=('bar', .625, 11.625, 14.25), cuts='TBF', how='Mill', notes=[
  ('cut', 'The floor is 0.118 in thick over 14 x 11.5 in, and {chips}% of the plate turns into chips. Expect it to bow.', flat(2, 17), 'T'),
  ('save', 'Easier: 1/8 in sheet for the floor, with strips screwed on for the rim.', flat(2, 14), 'B')]),
dict(k='C3', n='Blank bar', g=TRAY, q=16, mat=AL, up='+Z', right='+X', stock=('bar', .625, .75, 3.75), keep='3/4 in side', cuts='TB', how='Saw, drill, tap', notes=[
  ('fit', 'Leave the 3/4 in side as the bar comes on all 16, so the blanks sit level. It’s drawn 0.748.', any_(flat(2, 36), flat(2, 17)), 'F')]),
dict(k='C4', n='Tray rod', g=TRAY, q=44, mat='8 mm cold drawn steel rod', up='+X', right='+Z', stock=('round', 8/25.4, 4.5), keep='outside', cuts='', how='Lathe', notes=[
  ('cut', 'M4 thread in one end, a long lead on the other. All 44 take 16-1/2 ft of rod.', any_(hole(3.3), lambda q: q.k == 'cone'), 'L')]),
dict(k='C5', n='Tray handle', g=TRAY, q=2, mat=AL, up='+Z', right='+Y', stock=('bar', .5, 1.75, 7.5), keep='1/2 in thickness', cuts='TK', how='Mill', notes=[
  ('save', 'The two inside corners are drawn square. Leave your cutter’s radius.', lambda q: q.k == 'plane' and abs(q.n[2]) < .1 and near(q.lo[0], 613.4, .2) and near(q.hi[0], 613.4, .2), 'K')]),
dict(k='C6', n='Front runner', g=TRAY, q=2, mat=AL, up='+Z', right='+X', stock=('bar', 1.25, 1.75, 14.5), cuts='TL', how='Mill', notes=[
  ('save', 'Make it 1.000 x 1.500 in and it’s standard bar with only the step to mill. It’s drawn 1.024 x 1.598.', any_(flat(2, 26), flat(2, 14)), 'T')]),
dict(k='C7', n='Back runner', g=TRAY, q=2, mat=AL, up='+Z', right='+X', stock=('bar', 1.25, 1.75, 14.5), cuts='TL', how='Mill', notes=[
  ('save', 'Same trim as the front runner.', any_(flat(2, 26), flat(2, 14)), 'T')]),
dict(k='C8', n='End stop', g=TRAY, q=2, mat=AL, up='-X', right='+Y', stock=('bar', .375, 1, 13.25), keep='3/8 in thickness', cuts='T', how='Saw, drill, tap', notes=[
  ('save', 'Leave the 3/8 in thickness as the bar comes. It’s drawn 0.354.', any_(flat(0, 284.8), flat(0, 293.8)), 'T')]),
dict(k='C9', n='Latch pin', g=TRAY, q=2, mat='12L14 steel', up='+X', right='+Z', stock=('round', .75, 2.25), cuts='F', how='Lathe', notes=[
  ('fit', 'The end is 9.96 mm, so it drops into the 10.06 mm holes.', cyl(4.98, hole=False), 'F')]),
dict(k='C10', n='Splash wall', g=TRAY, q=2, mat='304 stainless sheet', up='+X', right='+Y', stock=('sheet', '14 gauge', .0781, 6, 17.25), keep='thickness', cuts='T', how='Shear and drill', notes=[
  ('fit', 'Three 5.5 mm holes for M5 screws.', hole(5.5), 'T')]),
dict(k='C11', n='Flip base', g=FLIP, q=1, mat=AL, up='+Z', right='+X', stock=('bar', 3, 4, 4.875), cuts='TR', how='Mill', notes=[
  ('cut', 'The uprights are 0.394 in thick and 2.3 in tall, and {chips}% of the block turns into chips.', lambda q: q.k == 'plane' and abs(q.n[0]) > .9 and q.lo[2] > 11 and q.hi[2] > 40, 'R'),
  ('save', 'Easier in three pieces: a 1/2 in plate with two uprights screwed on from below.', flat(2, 12), 'T'),
  ('fit', 'Bore both bushing holes, 12 mm, in one pass so they line up.', cyl(6.0), 'R')]),
dict(k='C12', n='Flip shoe', g=FLIP, q=1, mat='Acetal', alt='Delrin', up='+Y', right='+X', stock=('bar', 1.5, 2, 2.375), cuts='TRF', how='Mill', notes=[
  ('cut', 'Drill the 4 mm pin hole with the shaft in place.', hole(4.0), 'F')]),
dict(k='C13', n='Flip shaft', g=FLIP, q=1, mat='10 mm ground steel rod', up='+Z', right='+X', stock=('round', 10/25.4, 3.625), keep='outside', cuts='T', how='Lathe, then drill', notes=[
  ('fit', 'Runs in two 10 mm bronze bushings. It’s drawn 9.96 mm.', cyl(4.98, hole=False), 'F')]),
]
