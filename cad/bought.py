"""Everything that is bought, in one place. docs/build-list.md and the Parts to buy section of the 3D page come from here.
row = key, name, how many, price each (None = not in the total), 1 if the price is an estimate, size or number, [(shop, address), ...], note, 1 if it is in the first order"""
MC = 'https://www.mcmaster.com/'; MP = MC+'products/'; M5 = 'https://shop.m5stack.com/products/'; DK = 'https://www.digikey.com/en/products/detail/'; RQ = 'https://www.racedayquads.com/products/'; FX = 'https://store.foxtech.com/'
HA = 'https://www.haascnc.com/content/haascnc/en/service/troubleshooting-and-how-to/how-to/m-finin---option---installation---ad0549.html'; HN = 'https://haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---robot-and-automation'
ATOM = [('M5Stack', M5+'atom-lite-esp32-development-kit')]; CANB = [('M5Stack', M5+'atomic-canbus-base-ca-is3050g')]; BUCK = [('Pololu', 'https://www.pololu.com/product/2831')]; PSW = [('Pololu', 'https://www.pololu.com/product/2813')]
PACK = [('RaceDayQuads', RQ+'auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60')]; BMS = [('Walmart', 'https://www.walmart.com/ip/6S-20A-BMS-22-2V-Lithium-Battery-Protection-Board-Balanced-25-2V-18650-Protection-Board/17786862253')]
FUSE = ('Fuse, DigiKey', DK+'littelfuse-inc/0251015-MXL/776752'); GROVE = ('Grove cable, M5Stack', M5+'4pin-buckled-grove-cable'); RES = ('Resistors, McMaster', MP+'resistors/'); CAP = ('Capacitor, McMaster', MP+'circuit-board-capacitors/')
XT = ('XT60, RaceDayQuads', RQ+'xt60-connector-1pc-choose-your-version'); BAL = ('Balance plugs, RaceDayQuads', RQ+'6s-balance-lead-jst-xh-10pcs-6s1p-balance-connector-male-female-plug'); WIR = ('Silicone wire, McMaster', MP+'silicone-wire/')
MOUSER = 'https://www.mouser.com/c/connectors/power-connectors/dc-power-connectors/?m=Rosenberger'; HOLD = 'https://www.carbidecart.com/products/cat40-end-mill-holder-3-4'
BUY = {
'Vise drives (two of them)': [
 ('joint', 'Robot joint', 2, 265.00, 0, 'DAMIAO DM-J6248P-2EC, 24 V, 48:1, 97 Nm peak', [('Robotics Center', 'https://www.roboticscenter.ai/store/product/damiao-dm-j6248p-2ec')], 'Motor, gearbox, driver, encoders and output bearing in one unit. Comes with a short power and CAN lead.', 1),
 ('atom', 'Radio controller', 2, 7.50, 0, 'M5Stack ATOM Lite, C008', ATOM, 'Load the program before it goes into the housing.', 1),
 ('canb', 'CAN base', 2, 7.50, 0, 'M5Stack Atomic CAN Base, A103', CANB, 'The controller plugs into it. Put a 120 ohm resistor across its two CAN screws.', 1),
 ('buck', '5 V converter', 2, 13.95, 0, 'Pololu 2831, 36 V input, 5 V at 1 A, 0.5 x 0.7 in', BUCK, 'Runs the controller from the battery. Out of stock on Dec 20, but Pololu takes back orders. No. 2858, 2.5 A, fits too and costs $26.95.', 1),
 ('psw', 'Power switch', 2, 8.95, 0, 'Pololu 2813, up to 40 V and about 16 A, 0.8 x 1.0 in', PSW, 'Shuts the joint off between clamps.', 1),
 ('pack', 'Battery pack', 2, 68.79, 0, 'Auline 6S 18650 pack, 22.2 V, 3 Ah, XT60. The bay takes up to 72 x 60 x 40 mm', PACK, 'Check its size before you order. The shop does not list one.', 1),
 ('bms', 'Battery protection', 2, 15.00, 1, '6S Li-ion board with balancing, 20 A or more', BMS, 'I could not confirm the size of this one. It has to be 64 x 38 x 5 mm or smaller, so ask before you order.', 1),
 ('sw', 'Clamp sensor switch', 2, 6.87, 0, 'Omron D2HW-BR203M, sealed, with leads', [('DigiKey', DK+'omron-electronics-inc-emc-div/D2HW-BR203M/1811864')], 'A spring pin in the moving jaw presses it when the jaw is on a part.', 1),
 ('sensor', 'Clamp sensor small parts', 2, 18.00, 1, 'Spring 0.36 in across, 0.5 in long, 39 lb/in, McMaster 9657K275. O-ring 6 x 1 mm. Cable gland M12 x 1.5. 14 in of 2-wire cable', [('Spring, McMaster', MC+'9657K275/'), ('O-ring, McMaster', MP+'o-rings/system-of-measurement~metric/id~6-mm/width~1-mm/'), ('Gland, McMaster', MP+'cord-grips/thread-size~m12-3/'), ('Cable, McMaster', MP+'security-cable/number-of-wires~2/')], 'The spring sets the trip force, about 8 lb. It comes 12 to a pack.', 0),
 ('small', 'Small electrical parts', 2, 8.00, 1, '15 A fuse, Grove cable, 100 nF capacitor, resistors: 120 ohm, 1k, 3.3k, 10k, 100k', [FUSE, GROVE, CAP, RES], 'One set for each drive. Get the 50 cm Grove cables, two in a bag, and cut a plug off.', 1),
 ('button', 'Button and vent', 2, 25.20, 1, 'Sealed 12 mm push button, McMaster 8185K14. M12 breather, Amphenol VENT-PS1NBK-O8001', [('Button, McMaster', MP+'push-button-switches/panel-cutout-diameter~12-mm/'), ('Vent, DigiKey', DK+'amphenol-ltw/VENT-PS1NBK-O8001/7898275')], 'The cover is 8 mm thick there, with room 19 mm across and 21 mm deep behind it. Check the button against that before you order.', 0),
 ('port', 'Power port', 2, 34.00, 1, 'Rosenberger MagCode 24 V port, M2S112-3XX, 28 mm hole', [('Mouser', MOUSER), ('Nakatanenga', 'https://nakatanenga.de/en/magcode-powersystem-and-powersystem-pro-plugs/MAG-PS24V-PORT')], 'Contacts stay dead until the clip is on.', 0),
 ('seal', 'Shaft seal', 2, 7.72, 0, 'McMaster 1199N324, 40 x 52 x 7 mm, Buna-N', [('McMaster', MC+'1199N324/')], 'Spring side faces the vise. Buna-N is fine with water-based coolant.', 0),
 ('oring', 'Cover seal', 2, 2.81, 0, 'O-ring, 160 x 2 mm, McMaster 1302N146', [('McMaster', MC+'1302N146/')], 'Comes as a pair. Or 510 mm of 2 mm cord, glued.', 0),
 ('side', 'Side clamp screws', 4, 6.96, 0, 'M8 x 13 set screw with a ball tip, McMaster 93339A223', [('McMaster', MC+'93339A223/')], 'Two for each drive. Turn a brass pad for each, 16 mm across and 5 mm thick, with a drill point for the ball. About 5 Nm is enough.', 0),
 ('hw', 'Screws, washers, dowels', 2, 15.00, 1, 'See Screws and pins below', [], '', 0),
 ('wire', 'Wire and plugs', 2, 10.00, 1, 'XT60, 7-pin balance plug, silicone wire from 16 to 28 AWG', [XT, BAL, WIR], 'Lengths are in Wires below.', 1)],
'Charging and setup': [
 ('charger', 'Charger', 1, 17.20, 0, 'SuPower 25.2 V, 2 A, for 6S Li-ion', [('Battery Supports', 'https://www.batterysupports.com/Li-Ion-Li-Po-25-2V-22-2V-2A-6S-Wall-Socket-Battery-Charger-AC-DC-P-488-1')], "One does everything. Don't use one over 3 A, that is the recommended charge rate for this pack.", 1),
 ('clip', 'Power clip', 1, 28.00, 1, 'Rosenberger MagCode 24 V clip, M2K212-1AE', [('Mouser', MOUSER), ('DigiKey', DK+'rosenberger/M2K212-1AE/19477491')], 'Charges the vise drives, by hand or from a robot. Only IP42 while connected, so dock with the coolant off.', 0),
 ('cord', 'Charger cord for the gripper', 1, 15.79, 0, 'M8, 3 pins, male, 2 m with bare wires. Murrelektronik 7000-08001-2100200', [('Zoro', 'https://www.zoro.com/murrelektronik-cordset-pvc-cable-jacket-2-m-l-cable-7000-08001-2100200/i/G811207367/')], 'Put the same plug on this cord and on the clip, so both fit the charger.', 0),
 ('can', 'Joint setup adapter', 1, 19.00, 0, 'DAMIAO USB to CAN adapter', [('Foxtech', FX+'can-debugger-usb-to-can-communication-debug-tool-for-mit-servo-motors/')], "Sets each joint's address and torque limit from a PC.", 1)],
'Gripper': [
 ('gjoint', 'Robot joint, small', 1, 120.00, 0, 'DAMIAO DM-J4310-2EC V1.1, the 24 V version', [('Foxtech', FX+'dm-j4310-2ec-v1-1-mit-driven-brushless-servo-joint-motor-with-dual-encoders-gear-reduction-for-robotic-arms/')], 'Pick 24 V. The same page sells a 48 V one.', 0),
 ('holder', 'End mill holder', 1, 66.00, 0, 'CAT40, 3/4 in bore, 2.5 in gage length', [('CarbideCart', HOLD)], 'Plus your usual pull stud. Up to 3 in gage length keeps the tool under 13 in. Grizzly dropped the H8386 that was on this list before.', 0),
 ('screw', 'Left and right screw', 1, 88.88, 0, 'T8, 2 mm lead, left hand on one side, 200 mm long, with 2 brass nuts', [('VXB', 'https://vxb.com/products/8mm-lead-screw-200mm-length-bi-directional-with-2')], 'It is a Coavoo screw that Amazon sells too, number B0B711ZD85, so compare first. Cut out the plain middle and join the halves with a 4 mm spigot. Or turn the whole screw, part G11.', 0),
 ('gears', 'Gears', 1, 30.00, 1, 'Module 1, steel, 48 and 33 teeth, one of each', [('eBay', 'https://www.ebay.com/itm/146752485843')], 'They come 10 mm wide, so face them down to 6. Hardly anyone stocks 33 teeth. This seller lists it.', 0),
 ('rails', 'Rails and blocks', 1, 60.00, 1, '2 MGN12 rails cut to 99 mm, 4 MGN12C blocks', [('Amazon', 'https://www.amazon.com/MGN-Miniature-Linear-Rail-Blocks/dp/B0HBV9QWBD'), ('Hiwin, cut to length', 'https://motionconstrained.com/store/hiwin-linear-guides/mgn-series/mgn-rails-only/hiwin-mgn12-linear-guides/')], 'The price is for no-name rails. Real Hiwin costs more.', 0),
 ('thrust', 'Thrust bearings', 2, 13.26, 0, 'McMaster 5909K11 with two 5909K71 washers, 10 x 24 x 4 mm together', [('Bearing, McMaster', MC+'5909K11/'), ('Washer, McMaster', MC+'5909K71/')], 'They let the part swing between the pads.', 0),
 ('plunger', 'Ball plungers', 2, 5.08, 0, 'M4, 9 mm long, McMaster 3391A31', [('McMaster', MC+'3391A31/')], 'They click the pads into place every half turn.', 0),
 ('float', 'Shoulder screws and springs', 1, 24.44, 0, '4 shoulder screws 6 x 12 mm, McMaster 92981A101. 4 springs 0.3 in across and 0.75 in long, 9657K674', [('Screws, McMaster', MC+'92981A101/'), ('Springs, McMaster', MC+'9657K674/')], 'They let the body rise a quarter inch.', 0),
 ('gatom', 'Radio controller', 1, 7.50, 0, 'M5Stack ATOM Lite, C008', ATOM, 'Same program as the vises. One line in it says GRIPPER.', 0),
 ('gcanb', 'CAN base', 1, 7.50, 0, 'M5Stack Atomic CAN Base, A103', CANB, '', 0),
 ('gbuck', '5 V converter', 1, 13.95, 0, 'Pololu 2831', BUCK, '', 0),
 ('gpsw', 'Power switch', 1, 8.95, 0, 'Pololu 2813', PSW, '', 0),
 ('gpack', 'Battery pack', 1, 68.79, 0, 'Same 6S pack as the vises. This bay takes up to 71 x 57 x 38 mm', PACK, 'Measure the pack before you cut the body.', 0),
 ('gbms', 'Battery protection', 1, 15.00, 1, 'Same board as the vises', BMS, 'Here it has to be 64 x 38 x 4.5 mm or smaller.', 0),
 ('socket', 'Charging socket', 1, 22.41, 0, 'M8, 3 pins, female, front mounting with an M8 x 0.5 thread. Phoenix Contact 1500350. Plus a cap', [('RSP Supply', 'https://rspsupply.com/p-158755-phoenix-contact-1500350-device-connector-front-mounting-sacc-e-m-8fs-3con-m805.aspx')], 'Rated 4 A. Screws into the top of the body.', 0),
 ('gsmall', 'Small electrical parts', 1, 8.00, 1, 'Same set as a vise drive, without the 3.3k', [FUSE, GROVE, CAP, RES], '', 0),
 ('ghw', 'Screws', 1, 5.00, 1, 'See Screws and pins below', [], '', 0),
 ('gwire', 'Wire and plugs', 1, 8.00, 1, 'XT60, 7-pin balance plug, silicone wire from 16 to 26 AWG', [XT, BAL, WIR], '', 0)],
'Relay box and Haas': [
 ('box', 'Machine relay box', 1, 49.99, 0, 'Waveshare ESP32-S3-POE-ETH-8DI-8RO, 8 inputs, 8 relays', [('Waveshare', 'https://www.waveshare.com/esp32-s3-eth-8di-8ro.htm?sku=30838')], 'Takes the orders from the Haas, passes them on by radio and gives the finish signal back. The phone page comes from it too.', 1),
 ('usb', 'Power for the box', 1, 8.74, 0, 'USB-C supply, 5.1 V, 3 A. Or 7 to 36 V DC', [('Adafruit', 'https://www.adafruit.com/product/4298')], 'Any USB-C phone charger works. Not from the Haas.', 1),
 ('toggle', 'Manual switch', 1, 8.00, 1, 'Small on-off toggle switch', [('McMaster', MP+'toggle-switches/number-of-circuits-controlled~1/')], 'The phone page can only move things while it is on.', 1),
 ('cable', 'Cable to the box', 1, 15.00, 1, 'Shielded, 4 wires, 22 AWG, about 15 ft, with a cable gland', [('Cable, McMaster', MP+'security-cable/number-of-wires~4/american-wire-gauge-awg~22/'), ('Glands, McMaster', MP+'cord-grips/')], 'For M22 and M25.', 0),
 ('relays', 'User relay kit', 1, None, 0, 'Haas 93-2889, $174.95', [('Haas', HN), ('Gimbel Automation, $189', 'https://gimbelautomation.com/products/haas-ngc-i-o-kit-relays-terminal-plugs')], 'Relays and green plugs for the I/O board. Only if yours are missing. Not in the total.', 0),
 ('mfin', 'M-FIN connector', 1, None, 0, 'Haas 93-MFININ', [('Haas', HA)], 'Only if there is no round 4-pin plug on the side of the cabinet. Ask your Haas dealer for the price. Not in the total.', 0),
 ('mfincable', 'M-FIN cable', 1, None, 0, 'Haas part CNC, 15 ft, or CNC30, 30 ft', [('Haas', HN)], 'From that plug to the relay box. Ask your Haas dealer for the price. Not in the total.', 0)],
'Trays and fan': [
 ('fan', 'Chip fan', 1, 242.99, 0, 'Garant, 260 mm, 20 mm shank. Or Lang Clean-Tec 260, item 34260, 3/4 in shank', [('Garant, Zoro', 'https://www.zoro.com/garant-cnc-machine-cleaning-fan-for-automated-chip-removal-diameter-260mm-358950-260/i/G916296853/'), ('Lang', 'https://lang-technik-usa.com/en/products/34260-clean-tec-260-chip-fan-shaft-34')], 'The price is for the Garant.', 0),
 ('fanholder', 'Holder for the fan', 1, 66.00, 0, 'CAT40, 3/4 in, the same holder as the gripper', [('CarbideCart', HOLD)], "Fits the Lang fan. The Garant needs a 20 mm one. Skip it if you have one free.", 0),
 ('tnuts', 'Table screws and T-nuts', 1, 40.00, 1, 'See Screws and pins below', [], '', 0),
 ('tscrews', 'Tray screws', 1, 15.00, 1, 'See Screws and pins below', [], '', 0),
 ('rod', 'Steel rod, 8 mm', 1, 40.00, 1, '17 ft in all, for 44 rods of 4.29 in', [('McMaster', MP+'rods/diameter~8-mm/material~steel-2/')], '', 0),
 ('flip', 'Flip station parts', 1, 32.00, 1, '2 bronze bushings 10 x 12 x 10 mm. Roll pin 4 x 22 mm, 97161A151. Torsion spring 9271K615. Rubber stop with an M4 stud, 20 mm high, 3810N118', [('Bushings, McMaster', MP+'sleeve-bearings/od~12-mm/shaft-diameter~10-mm/length~10-mm/'), ('Roll pin, McMaster', MC+'97161A151/'), ('Spring, McMaster', MC+'9271K615/'), ('Stop, McMaster', MC+'3810N118/')], 'Tap the hole under the stop M4.', 0),
 ('asa', 'Filament for the caps', 2, 24.99, 0, 'ASA, 1 kg. ABS or PETG work too', [('Polymaker', 'https://us.polymaker.com/products/asa')], '8 caps of about 160 g.', 0)]}
SC, FH, BH, SS, DP = 'socket-head-screws', 'flat-head-screws', 'button-head-screws', 'set-screws', 'dowel-pins'
T = {'M2.5': 'm2-5', 'M3': 'm3', 'M4': 'm4-1', 'M5': 'm5', 'M6': 'm6-2', '3/8-16': '3-8-16'}
th = lambda kind, t, l=None: MP+kind+'/thread-size~'+T[t]+'/'+('length~%s/' % l if l else '')
HARD = {
'Vise drives': [('M4 x 30 cap head', 16, 'Housing to joint', "Don't go longer. The joint's holes are 6 mm deep and these use 5.", th(SC, 'M4', '30-mm')), ('Bonded sealing washer, 4.5 x 7 x 1 mm', 16, 'Under those M4 heads', 'Keeps coolant out of the screw holes.', MP+'sealing-washers/screw-size~m4/'), ('Dowel 4 x 12 mm', 4, 'Housing to joint', '68 mm circle, 180° apart.', MP+DP+'/diameter~4-mm/length~12-mm/'), ('M4 x 10 cap head', 12, 'Hub to joint', "Threadlocker. The joint's holes are 7 mm deep.", th(SC, 'M4', '10-mm')), ('Dowel 4 x 10 mm', 6, 'Hub to joint', '24 mm circle. These carry the torque.', MP+DP+'/diameter~4-mm/length~10-mm/'), ('M4 x 16 flat head', 12, 'Cover to housing', '', th(FH, 'M4', '16-mm')), ('M6 x 20 cap head', 12, 'Arms to housing', '', th(SC, 'M6', '20-mm')), ('M6 x 8 set screw', 4, 'Height screws', 'Rest on the vise bed.', th(SS, 'M6', '8-mm')), ('M3 x 6 flat head', 4, 'Sensor cover to jaw', '', th(FH, 'M3', '6-mm')), ('M4 x 12 set screw', 2, 'Clip in its holder', 'Only for charging from a robot.', th(SS, 'M4', '12-mm')), ('M6 cap head', 4, 'Clip holder to robot', 'Length to suit your robot flange.', th(SC, 'M6'))],
'Gripper': [('M3 x 10 flat head', 14, '6 body to joint, 8 slides to rail blocks', '', th(FH, 'M3', '10-mm')), ('M3 x 10 cap head', 16, '8 rails to body, 8 slides to rail blocks', '', th(SC, 'M3', '10-mm')), ('M3 x 14 flat head', 2, 'Nut blocks to slides', '', th(FH, 'M3', '14-mm')), ('M3 x 16 flat head', 3, 'Big gear and its hub to the joint', 'Countersink the gear. Shorten the screws if they bottom out in the joint.', th(FH, 'M3', '16-mm')), ('Dowel 2 x 6 mm', 1, 'Small gear on the end of the screw', 'Drill it half in the gear, half in the shaft, along the shaft. Add retaining compound.', MP+DP+'/diameter~2-mm/length~6-mm/'), ('M2.5 x 8 button head', 4, 'Gear cover', '', th(BH, 'M2.5', '8-mm')), ('M2.5 x 8 flat head', 6, 'Clear cover', 'Thin bead of silicone under the cover.', th(FH, 'M2.5', '8-mm')), ('M5 x 12 flat head', 4, 'Fingers to slides', '', th(FH, 'M5', '12-mm')), ('M4 x 8 flat head', 2, 'Pad washers', 'Threadlocker.', th(FH, 'M4', '8-mm'))],
'Trays and fan': [('3/8-16 x 3/4 cap head', 12, 'Runners to the table', '', th(SC, '3/8-16')), ('3/8-16 x 1 cap head', 4, 'Flip base to the table', '', th(SC, '3/8-16')), ('T-nut, 3/8-16, for 5/8 in slots', 16, 'Under those 16 screws', 'Measure your slots before you order.', MP+'t-slot-nuts/thread-size~3-8-16/slot-width~5-8/'), ('M6 x 16 cap head', 4, 'End stops to runners', '', th(SC, 'M6', '16-mm')), ('M4 x 10 flat head', 76, 'Rods and bars, from under the trays', '44 for the rods, 32 for the bars.', th(FH, 'M4', '10-mm')), ('M5 x 12 cap head', 4, 'Tray handles, from inside the tray', '', th(SC, 'M5', '12-mm')), ('M5 x 8 button head', 6, 'Splash walls to end stops', '', th(BH, 'M5', '8-mm'))]}
PACKS = 'McMaster sells screws by the pack, 25 to 100 at a time and roughly $10 a pack. The prices above count only the pieces you use, so a full pack of every size costs a lot more. Look in your own drawers first.'
tot = {g: sum(r[2]*(r[3] or 0) for r in L) for g, L in BUY.items()}; ALL = sum(tot.values()); FIRST = sum(r[3] for L in BUY.values() for r in L if r[8] and r[3])
ROW = {r[0]: r for L in BUY.values() for r in L}; assert len(ROW) == sum(map(len, BUY.values()))
money = lambda x, est=0: '' if x is None else ('about ' if est else '')+('$%s' % format(x, ',.2f') if not est or x % 1 else '$%d' % x)
if __name__ == '__main__': print(round(ALL, 2), round(FIRST, 2), {g: round(v, 2) for g, v in tot.items()}, len(ROW), 'rows', sum(map(len, HARD.values())), 'sizes')

# ---- links for the parts lists in the 3D views, by view and item name
HW = {r[0]: r[4] for L in HARD.values() for r in L}
def h(name, label): return (label, HW[name])
def s(key, label=None): return [(label, u) for _, u in ROW[key][6]] if label else list(ROW[key][6])
PAGE = {
'drive': {'Robot joint': s('joint'), 'Joint screws': [h('M4 x 30 cap head', 'Screws'), h('Bonded sealing washer, 4.5 x 7 x 1 mm', 'Washers'), h('Dowel 4 x 12 mm', 'Dowels')], 'Hub screws': [h('M4 x 10 cap head', 'Screws'), h('Dowel 4 x 10 mm', 'Dowels')],
  'Shaft seal': s('seal'), 'Cover seal': s('oring'), 'Cover screws': [h('M4 x 16 flat head', 'McMaster')], 'Button and vent': s('button'), 'Side clamps': s('side'), 'Height screws': [h('M6 x 8 set screw', 'McMaster')], 'Arm screws': [h('M6 x 20 cap head', 'McMaster')],
  'Battery pack': s('pack'), 'Battery protection': s('bms'), 'Radio controller': s('atom', 'ATOM Lite') + s('canb', 'CAN base'), '5 V converter': s('buck'), 'Power switch': s('psw'), 'Power port': s('port'), 'Sense board': [RES, CAP],
  'Power wires': [WIR, FUSE], 'Charging wires': [WIR], 'Signal wires': [WIR, GROVE, RES], 'Power clip': s('clip'), 'Sensor spring': [('McMaster', MC+'9657K275/')], 'Sealed switch': s('sw'), 'Cable and gland': ROW['sensor'][6][2:]},
'grip': {'Cover screws': [h('M2.5 x 8 button head', 'Button heads'), h('M2.5 x 8 flat head', 'Flat heads')], 'Float screws and springs': s('float'), 'CAT40 end mill holder': s('holder'), 'Robot joint': s('gjoint'), 'Joint screws': [h('M3 x 10 flat head', 'McMaster')],
  'Gears': s('gears'), 'Left and right screw': s('screw'), 'Rails and blocks': s('rails'), 'Slide screws': [h('M3 x 10 cap head', 'Cap heads'), h('M3 x 10 flat head', 'Flat heads')], 'Pads': s('thrust') + s('plunger', 'Ball plunger, McMaster'),
  'Battery pack': s('gpack') + s('gbms', 'Protection board, Walmart'), 'Radio controller': s('gatom', 'ATOM Lite') + s('gcanb', 'CAN base'), 'Switch and converter': s('gpsw', 'Switch, Pololu') + s('gbuck', 'Converter, Pololu'), 'Charging socket': s('socket'), 'Wires': [XT, BAL, WIR, FUSE]},
'cell': {'Trays': s('rod', 'Rod, McMaster') + [h('M4 x 10 flat head', 'Screws')], 'Stack caps': s('asa'), 'Tray stations': [h('T-nut, 3/8-16, for 5/8 in slots', 'T-nuts'), h('3/8-16 x 3/4 cap head', 'Screws')], 'Splash walls': [h('M5 x 8 button head', 'Screws')],
  'Flip shoe': s('flip'), 'End mill holder': s('holder'), 'Chip fan': s('fan')}}
def shops_js(path):
    import json
    out = {v: {n: [[a, u] for a, u in L] for n, L in d.items()} for v, d in PAGE.items()}
    for v, d in out.items():
        for n, L in d.items(): assert L and all(u.startswith('https://') for _, u in L), (v, n)
    open(path, 'w').write('// Where to buy the bought parts in each 3D view. Written by cad/bought.py, do not edit.\nexport const BUYAT = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')

if __name__ == '__main__':  # python3 cad/bought.py also rewrites web/shops.js
    import os; shops_js(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'shops.js'))
