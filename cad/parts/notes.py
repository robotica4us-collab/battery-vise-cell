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
def tooth(z0, z1): return lambda q: q.k == 'plane' and .6 < abs(q.n[0]) < .8 and abs(q.n[1]) < .01 and z0 < q.lo[2] and q.hi[2] < z1      # flanks of the 1/16 in serrations
DRIVE, JAWS, GRIP, TRAY, FLIP = 'Vise drive', 'Jaws and clamp sensor', 'Gripper', 'Trays', 'Flip station'
P = [
dict(k='B1', n='Housing', g=DRIVE, q=2, mat=AL, up='+Y', right='-X', stock=('bar', 4, 3.625, 9.125), cuts='TBLKR', how='Mill', notes=[
  ('fit', 'The two clamp arms are part of it now, 6.016 in apart inside. That leaves 0.008 in a side on a 6 in vise. Measure yours first.', any_(flat(0, 76.4), flat(0, -76.4)), 'B'),
  ('cut', 'The arms stand 1.26 in off the back, so the block has to be 4 in thick and {chips}% of it turns into chips. Clear out between them from the back with a big cutter first.', any_(flat(1, -31.5), flat(1, 2.5)), 'B'),
  ('cut', 'Each arm has a slot for its brass pad, 0.65 in wide and open at the back, and a groove that makes room for the corner of the vise bed. One 1/4 in end mill does both, with 1.3 in of reach.', any_(lambda q: q.k == 'cyl' and abs(q.R-3.2) < .01 and q.lo[1] < -13, flat(1, -13.7)), 'B'),
  ('fit', 'Put 16 mm steel thread inserts in the two M8 holes. Shorter ones leave the screw too little thread. You loosen these screws every time the drive comes off, and bare aluminum threads wear out. Drill for the insert, 8.4 mm, not for the thread.', hole(6.8), 'R'),
  ('cut', 'Both bays, controller and battery, have the same R 0.260 corners. One 1/2 in end mill cuts them, with 2.6 in of reach. The battery bay is 2.54 in deep, the other 2.45 in.', cyl(6.6), 'T'),
  ('cut', 'Only 0.125 in of metal is left behind the battery, over 2.6 x 2.4 in. Put something under that wall when you finish it from the second side, or it pushes away from the cutter.', flat(1, 3.675), 'T'),
  ('cut', 'Only 0.046 in of metal is left between the joint bore and the eight M4 screw holes. The robot joint sets that spacing.', any_(hole(4.4), cyl(30.65)), 'T'),
  ('cut', 'Both O-ring grooves are 0.110 in wide and 0.059 in deep. A 3/32 in end mill fits.', flat(1, 66.75), 'T'),
  ('fit', 'Seal bore 52 mm H8, which is 2.0472 in, +0.0018, -0. Joint bore 61.3 mm. Two 4 mm dowel holes, 34.00 mm each side of center.', any_(cyl(26), cyl(30.65), hole(4.0)), 'B'),
  ('cut', 'The wires come up beside the joint through a 5/16 in hole, 1.62 in deep. It passes the hub’s cavity with 0.07 in of metal between them, so start it with a spot drill.', hole(7.94), 'T'),
  ('cut', 'The two notches into the controller bay are 0.56 in deep. A 1/4 in end mill fits.', lambda q: q.k == 'cyl' and abs(q.R-3.2) < .01 and q.lo[1] > 30, 'T'),
  ('fit', 'Pocket for an Amass XT60E-M plug, 0.65 x 0.34 in with R 0.094 corners, and two M2.5 holes 20.4 mm apart. Check that spacing on your plug before you drill. The bottom of the pocket is 1.69 in below the front, so a 3/16 in end mill has to reach that far.', any_(cyl(2.4), hole(2.05)), 'T'),
  ('cut', 'A 3/8 in hole goes in 3.59 in from the battery end, for the wires. Drill it before you cut the battery bay, or the drill has to cross the open bay.', hole(9.525), 'L'),
  ('fit', 'Tap the outer wall 3/8 NPT for the plug. The wall is only 0.256 in thick, so stop the tap about two turns short. The plug has to get tight with its end flush inside. Any deeper and it touches the battery.', hole(14.68), 'L'),
  ('save', 'The arms are flush with the top of the housing, and the one at the controller end is flush with that end too. Square up the block first, and those faces are done.', any_(flat(2, 44), flat(0, -102)), 'B'),
  ('save', 'It finishes 3.465 in wide. A 3-1/2 in bar would leave only 0.017 in a side. Trim the part to 3.44 in and 3-1/2 bar works.', any_(flat(2, 44), flat(2, -44)), 'F')]),
dict(k='B2', n='Cover', g=DRIVE, q=2, mat=AL, up='+Y', right='-X', stock=('bar', 2, 3.625, 6), cuts='TB', how='Mill', notes=[
  ('cut', 'The plug pocket beside the can is 1.59 in deep with R 0.157 corners, and the two wire pockets are 1.57 in with R 0.126. A 1/4 in end mill does all three, at 6.4 diameters of reach.', any_(cyl(4.0), cyl(3.2)), 'B'),
  ('cut', '{chips}% of the block turns into chips and the flange ends up 0.315 in thick. Rough both sides before you finish the sealing face.', flat(1, 68.25), 'B'),
  ('fit', 'Can bore 77.2 mm, 1.65 in deep. The sealing face has to be flat.', any_(cyl(38.6), flat(1, 68.25)), 'B'),
  ('save', 'Where the bumps meet the round can outside, the corners are drawn sharp. Leave your cutter’s radius.', cyl(43.6, hole=False), 'T'),
  ('fit', 'The battery end is square with a small 0.08 in corner. It stops 0.02 in short of the battery cover, so each cover comes off alone.', flat(0, 46.5), 'L')]),
dict(k='B3', n='Hub', g=DRIVE, q=2, mat=SS.replace(' stainless', ' stainless'), up='-Y', right='+X', stock=('round', 1.625, 1.75), cuts='TB', how='Lathe, then mill', notes=[
  ('cut', 'Drill the six 7.2 mm holes first. They take out the corners of the hex, so a 5/16 in end mill can finish the flats, 1.28 in deep.', any_(hole(7.2), lambda q: q.k == 'plane' and abs(q.n[1]) < .01 and hypot(q.c[0], q.c[2]) < 11), 'T'),
  ('fit', 'Hex 19.25 mm across the flats, for the 3/4 in vise screw.', lambda q: q.k == 'plane' and abs(q.n[1]) < .01 and hypot(q.c[0], q.c[2]) < 11, 'T'),
  ('fit', 'The outside runs in a shaft seal: 40 mm h11, which is 1.5748 in, +0, -0.0063. Polish it with no tool spiral.', cyl(20.0, hole=False), 'F'),
  ('fit', 'Three 4 mm dowel holes carry the torque. Ream them.', hole(4.0), 'B')]),
dict(k='B6', n='Clip holder', g=DRIVE, q=1, mat=AL, up='-Y', right='+X', stock=('round', 2.5, 1.5), keep='outside', cuts='TRLK', how='Lathe, then mill', notes=[
  ('fit', 'Only for charging from a robot. Measure your power clip first: 37 mm for its outside is a guess.', cyl(18.8), 'T'),
  ('cut', 'The two M4 set screws sit a quarter turn apart, so each one is its own setup.', hole(3.3), 'K')]),
dict(k='B7', n='Battery cover', g=DRIVE, q=2, mat=AL, up='+Y', right='-X', stock=('bar', .625, 3.625, 3.25), cuts='TB', how='Mill', notes=[
  ('fit', 'The back face seals on the O-ring in the housing. Keep it flat.', flat(1, 68.25), 'B'),
  ('cut', 'The pocket is 0.36 in deep with the same R 0.260 corners as the bay, and leaves the front 0.125 in thick. A 1/2 in end mill fits.', cyl(6.6), 'B'),
  ('fit', 'Six M4 clearance holes, counterbored 0.295 in across and 0.173 in deep. Drill them from the same layout as the tapped holes in the housing.', hole(4.5), 'T')]),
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
dict(k='G5', n='Slide', g=GRIP, q=2, mat=AL, up='-Z', right='-X', stock=('bar', .625, 1.5, 4.125), cuts='TB', how='Mill', notes=[
  ('cut', 'Teeth 1/16 in apart, 90 degrees, 0.024 in deep, like a lathe’s top jaws. A 90 degree V cutter with a 0.007 in flat makes one groove a pass and runs out over the open side. What it can’t reach in the last 1/16 in beside the wall can stay. The finger has no teeth there.', tooth(-20.6, -19.9), 'T'),
  ('fit', 'Cut the teeth of both slides from the same zero, with a groove 2.185 in from the middle of the eight block screws. Then both fingers sit the same distance from center.', tooth(-20.6, -19.9), 'T'),
  ('fit', 'Engrave 29 lines 1/16 in apart on the strip beside the slot, 0 to 28, the first one 1.437 in from the same middle. The line on the finger points at them.', lambda q: q.k == 'plane' and abs(q.c[2]+27) < .01, 'T'),
  ('cut', 'Three of the countersinks come within about 0.02 in of an edge or the teeth.', lambda q: q.k == 'cone', 'T'),
  ('fit', 'The nut block pushes on both ends of the shallow pocket. It’s drawn 15.1 mm long for a 15.0 mm block.', any_(flat(0, 12.95), flat(0, 28.05)), 'B')]),
dict(k='G6', n='Finger', g=GRIP, q=2, mat=AS, up='-Y', right='+Z', stock=('bar', 1.25, 2.5, 4.25), cuts='TFKLR', how='Mill', notes=[
  ('cut', 'Teeth on top of the foot, 1/16 in apart and 90 degrees, to match the slide. They stop 0.075 in short of the edge that goes against the slide’s wall.', tooth(-20.7, -19.9), 'R'),
  ('fit', 'Cut both fingers from the same zero, so the pads come out the same distance from the teeth. Engrave one line across the edge of the foot, in the middle of the slot.', tooth(-20.7, -19.9), 'R'),
  ('cut', 'The slot is 5.5 mm wide, with a 9.2 mm step 3.6 mm deep for low M5 heads. Its outer end comes within 0.016 in of the leg, so use a cutter with a long neck.', any_(cyl(2.75), cyl(4.6)), 'L'),
  ('fit', 'Leave a 1/16 in radius where the leg meets the foot. That is where the finger works hardest, about 17,000 psi by hand calculation.', lambda q: q.k == 'plane' and abs(q.n[0]) > .99 and abs(q.c[0]-58.5) < .01, 'K'),
  ('cut', 'Three bores share one line: 24.8 mm from one side, 10.04 and 16.4 mm from the other.', any_(hole(24.8), hole(10.04), hole(16.4)), 'K'),
  ('cut', 'The wall round the big bore is 0.063 in.', hole(24.8), 'K'),
  ('fit', 'Run the 45 degree corner all the way up through the foot. With the jaws parked it is what keeps the gripper under the tool changer’s 5 in.', lambda q: q.k == 'plane' and q.n[0] > .6 and q.n[1] > .6, 'T')]),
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
dict(k='C6', n='Front runner', g=TRAY, q=2, mat=AL, up='+Z', right='+X', stock=('bar', 1.25, 1.75, 13.25), cuts='TL', how='Mill', notes=[
  ('fit', 'Two alike: the front one of the right tray, and turned round the back one of the left tray.', hole(10.3), 'T'),
  ('save', 'Make it 1.000 x 1.500 in and it’s standard bar with only the step to mill. It’s drawn 1.024 x 1.598.', any_(flat(2, 26), flat(2, 14)), 'T')]),
dict(k='C7', n='Back runner', g=TRAY, q=1, mat=AL, up='+Z', right='+X', stock=('bar', 1.25, 1.75, 13.25), cuts='TL', how='Mill', notes=[
  ('fit', 'Only for the right tray. The left tray has its own front runner, C14.', hole(10.3), 'T'),
  ('save', 'Same trim as the front runner.', any_(flat(2, 26), flat(2, 14)), 'T')]),
dict(k='C8', n='End stop', g=TRAY, q=2, mat=AL, up='-X', right='+Y', stock=('bar', .375, 1, 13.25), keep='3/8 in thickness', cuts='T', how='Saw, drill, tap', notes=[
  ('save', 'Leave the 3/8 in thickness as the bar comes. It’s drawn 0.354.', any_(flat(0, 284.8), flat(0, 293.8)), 'T')]),
dict(k='C9', n='Latch pin', g=TRAY, q=2, mat='12L14 steel', up='+X', right='+Z', stock=('round', .75, 2.25), cuts='F', how='Lathe', notes=[
  ('fit', 'The end is 9.96 mm, so it drops into the 10.06 mm holes.', cyl(4.98, hole=False), 'F')]),
dict(k='C10', n='Splash wall', g=TRAY, q=2, mat='304 stainless sheet', up='+X', right='+Y', stock=('sheet', '14 gauge', .0781, 6, 13.75), keep='thickness', cuts='T', how='Shear and drill', notes=[
  ('fit', 'Three 5.5 mm holes for M5 screws.', hole(5.5), 'T')]),
dict(k='C14', n='Left front runner', g=TRAY, q=1, mat=AL, up='+Z', right='+X', stock=('bar', 1.25, 5, 13.25), cuts='TR', how='Mill', notes=[
  ('fit', 'The rail hangs over the front edge of the table, because the left tray sits 3.15 in closer to the door. The three feet bolt to the first T-slot.', hole(10.3), 'T'),
  ('save', '{chips}% of the bar turns into chips. Easier in two pieces: a 5/8 in plate, with a 3/8 x 1 in strip screwed to its front edge for the rail.', any_(flat(2, 26), flat(2, 14)), 'T')]),
dict(k='C11', n='Flip base', g=FLIP, q=1, mat=AL, up='+Z', right='+X', stock=('bar', 3, 4, 4.875), cuts='TR', how='Mill', notes=[
  ('cut', 'The uprights are 0.394 in thick and 2.3 in tall, and {chips}% of the block turns into chips.', lambda q: q.k == 'plane' and abs(q.n[0]) > .9 and q.lo[2] > 11 and q.hi[2] > 40, 'R'),
  ('save', 'Easier in three pieces: a 1/2 in plate with two uprights screwed on from below.', flat(2, 12), 'T'),
  ('fit', 'Bore both bushing holes, 12 mm, in one pass so they line up.', cyl(6.0), 'R')]),
dict(k='C12', n='Flip shoe', g=FLIP, q=1, mat='Acetal', alt='Delrin', up='+Y', right='+X', stock=('bar', 1.5, 2, 2.375), cuts='TRF', how='Mill', notes=[
  ('cut', 'Drill the 4 mm pin hole with the shaft in place.', hole(4.0), 'F')]),
dict(k='C13', n='Flip shaft', g=FLIP, q=1, mat='10 mm ground steel rod', up='+Z', right='+X', stock=('round', 10/25.4, 3.625), keep='outside', cuts='T', how='Lathe, then drill', notes=[
  ('fit', 'Runs in two 10 mm bronze bushings. It’s drawn 9.96 mm.', cyl(4.98, hole=False), 'F')]),
]
