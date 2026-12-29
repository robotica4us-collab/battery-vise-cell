# The powered vise

A complete 6 in vise with the drive inside it, in place of a Kurt DX6 with a drive clamped onto its front. It uses the same motor, battery and electronics as the [metal vise drive](build-list.md), the same radio messages and the same relay box.

![The powered vise with its jaws open](img/powered-vise.png)

**Status: designed and simulated, not built.** No part has been cut, nothing has been wired, and the program has never run on a real board. The strength figures are computer estimates. Have someone qualified check the design before you make or use it.

## How it works

- **The motor sits at the back,** behind and under the fixed jaw, and turns the screw directly. At 3 in across it doesn't fit under the bed at the front.
- **The front pod** holds the battery, the controller, the button and the charge port. The motor's wires run through a sealed tube under the bed.
- **Clamping pulls the moving jaw down.** The nut pushes on a 45 degree face, on a bar that is bolted into the jaw.
- **The clamp switch is inside,** behind the plate that takes the screw's push. No cable runs through the chips.
- **The screw is left-hand,** so a wrench at the front clamps clockwise. If the battery is flat, a 3/4 in hex behind the orange door takes a wrench. Stop at 35 ft-lb.

| | |
|---|---|
| ![Cut along the screw](img/powered-vise-cut.png) | ![From the back, with the motor cover off](img/powered-vise-motor.png) |
| Cut along the screw, front at the left | From the back, with the motor cover off |

## Numbers

| | | Where it comes from |
|---|---|---|
| Jaws | 6 in wide, Kurt 6 in bolt pattern, open 8.75 in | drawing |
| Bed height | 2.875 in, same as a DX6 | drawing |
| Size and weight | 8 x about 23.4 in with the knobs, 102 lb | drawing |
| Clamp force | about 1,800 lb at 15 ft-lb, if the screw turns a fifth of the torque into push | estimated |
| Torque | 15 in-lb to 22 ft-lb, set on the phone page. It opens with 28 ft-lb at most | program |
| Speed | about 0.1 in a second, 1/8 in for each turn | calculated |
| Reach | about 1.5 in past the back edge of an 18 in deep table, with the fixed jaw where a DX6 has it | drawing |

## Check these first

1. **Behind the table.** The motor cover hangs over the back edge. Check it against the column and the way covers at full Y travel, before you run any program.
2. **The battery pack.** The shop doesn't list its size. With its protection board it has to fit 70 x 58 x 46 mm. Measure a real one before you cut the pod. One side has only 0.008 in to spare as drawn.
3. **The radio.** It has to get out of an aluminum pod through the opening of the charge port. Try the range early.
4. **The door switch.** With the wrench door off, it is meant to keep the motor dead. It works through the power switch board, and [its maker](https://www.pololu.com/product/2813) warns against using that board as an emergency cutoff where a failure could hurt somebody. Test it on the bench, and pull the battery plug before you put a wrench on.
5. **The clamp switch.** Its working window leaves about 0.004 to 0.007 in. Check it when you put the vise together.
6. **The relief valve** on the battery bay is sold for air. Its maker says nothing about coolant, and it sticks out 0.3 in at the left side of the pod.

## The button

Hold it in to clamp. The jaws close only while it is in, and go back out if you let go too early. One press unclamps. The ring around it is on when a part is clamped, blinks on a fault, and is dark for everything else. **Dark means don't cut.** More in the [program notes](../firmware/README.md#on-the-vise-with-the-drive-inside-it).

The vise opens by 0.15 in, for loading by hand. **For the gripper programs set Opens by to 0.25 in.**

**Keep fingers out of the jaws.** The clamp switch can't tell a finger from a part, and the Haas and the phone page close the jaws without anybody at the button.

## Jaws on top

![Top jaws bolted on](img/powered-vise-top-jaws.png)

Both jaws have the same holes in their tops, so one blank fits either: two 1/2-13, 1 in deep and 5.000 apart, 0.875 behind the jaw seat. Midway between them is a reamed hole, 0.3755 to 0.3760 and 0.6 deep, for an optional center pin: a 3/8 x 1 pull-out dowel that stands 0.4 out. Make the hole in your jaw 0.376. The plates in front stay on.

- **Grip no more than 0.9 in above the vise's own jaws.** Higher up the moving jaw starts to lift, at any torque. That is a hand calculation.
- Put the pins in for repeat work, and for anything over 10 ft-lb. The friction of the bolts alone may not hold.
- Turn 1/2-13 set screws into the holes when you don't use them, to keep the chips out.

## How strong it is

Computer estimates. Bolts, bearings, pins and repeated loads are not in them.

| Part and load | Load | Safety factor | Asked for |
|---|---|---|---|
| Nut | 7,000 lb | 2.02 | 2 |
| Moving jaw | 7,000 lb | 2.72 | 2 |
| Bar with the 45 degree face | 7,000 lb | 3.46 | 2 |
| Fixed jaw | 7,000 lb | 2.42 | 2 |
| Motor mount, jammed while opening | 5,500 lb | 2.01 | 2 |
| Moving jaw, jammed | 5,500 lb | 4.0 | 2 |
| Motor hub | 71 ft-lb | 7.65 | 2 |
| Fixed jaw, part held 0.9 in up in top jaws | 4,300 lb | 3.29 | 2 |
| Moving jaw, part held 0.9 in up in top jaws | 4,300 lb | 3.89 | 2 |
| Pod, 15 lb block dropped 12 in onto it | 2,000 lb | 1.58 | 1.25 |

The program can't clamp with more than about 4,300 lb, on a screw that runs very easily. 7,000 lb is about what 35 ft-lb on a wrench could give on the same screw. **The nut and the motor mount have nothing to spare.** Don't make the nut out of 954 bronze: it came out at 0.82.

## Parts to make

The STEP files are in [`step/powered_vise`](../step/powered_vise). Threads are drawn at the tap drill, or as plain rods on the screw. All of it can be cut on a 3-axis mill and a lathe.

| File | Part | Make | Material | Finished size, in | Stock, in |
|---|---|---|---|---|---|
| [`base`](../step/powered_vise/machined/base.step) | Base | 1 | 4140 steel | 8 x 13.35 x 2.875 | 8.25 x 13.6 x 3 bar |
| [`headstock`](../step/powered_vise/machined/headstock.step) | Headstock | 1 | 4140 steel | 6 x 2.9 x 4.36 | 6.25 x 3 x 4.5 bar |
| [`carriage`](../step/powered_vise/machined/carriage.step) | Moving jaw | 1 | 4140 steel | 6 x 4.5 x 1.86 | 6.25 x 4.75 x 2 bar |
| [`hook_bar`](../step/powered_vise/machined/hook_bar.step) | Hook bar | 1 | 4140 steel | 4.2 x 2.25 x 0.86 | 4.5 x 2.5 x 1 bar |
| [`nut`](../step/powered_vise/machined/nut.step) | Screw nut, 1-8 left-hand | 1 | Ductile iron 100-70-02 | 2.95 x 3.8 x 2.39 | 3.25 x 4 x 2.5 block |
| [`screw`](../step/powered_vise/machined/screw.step) | Vise screw, 1-8 left-hand | 1 | 4140 steel | 1.5 dia x 19.08 | 1-5/8 dia x 19.4 bar |
| [`motor_mount`](../step/powered_vise/machined/motor_mount.step) | Motor mount | 1 | 4140 steel | 6 x 2.15 x 3.79 | 6.25 x 2.25 x 4 bar |
| [`motor_cover`](../step/powered_vise/machined/motor_cover.step) | Motor cover | 1 | 6061-T6 | 6 x 1.9 x 3.79 | 6.25 x 2 x 4 bar |
| [`pod`](../step/powered_vise/machined/pod.step) | Front pod | 1 | 6061-T6 | 8 x 3.5 x 2.78 | 8.25 x 3.75 x 3 bar |
| [`battery_cover`](../step/powered_vise/machined/battery_cover.step) | Battery cover | 1 | 6061-T6 | 4 x 0.375 x 2.78 | 4.25 x 3/8 x 3 bar |
| [`electronics_cover`](../step/powered_vise/machined/electronics_cover.step) | Electronics cover | 1 | 6061-T6 | 4 x 0.375 x 2.78 | 4.25 x 3/8 x 3 bar |
| [`wrench_door`](../step/powered_vise/machined/wrench_door.step) | Wrench door | 1 | 6061-T6 | 2 x 0.85 x 2.08 | 2.25 x 1 x 2.25 bar |
| [`jaw_plate`](../step/powered_vise/machined/jaw_plate.step) | Jaw plate | 2 | 4140 steel, about 45 HRC | 6 x 0.75 x 1.73 | 6.25 x 1 x 2 bar |
| [`hub`](../step/powered_vise/machined/hub.step) | Motor hub | 1 | 17-4 PH stainless | 1.575 dia x 0.94 | 1-5/8 dia x 1.1 bar |
| [`screw_bushing`](../step/powered_vise/machined/screw_bushing.step) | Screw bushing | 1 | 954 aluminum bronze | 1.75 dia x 1.42 | 2 dia x 1.75 bar |
| [`thrust_plate`](../step/powered_vise/machined/thrust_plate.step) | Thrust plate | 1 | 4140 steel, 50 HRC or more | 2.11 dia x 0.188 | 2-1/4 dia x 0.75 bar |
| [`wire_tube`](../step/powered_vise/machined/wire_tube.step) | Wire tube | 1 | 304 stainless | 5/8 dia x 14.17 | 5/8 dia x 14.7 seamless tube |
| [`table_key`](../step/powered_vise/machined/table_key.step) | Table key | 2 | 1018 steel | 1.2 x 0.624 x 0.38 | 1.4 x 0.75 x 0.5 bar |
| [`floor_sheet`](../step/powered_vise/machined/floor_sheet.step) | Battery floor sheet | 1 | G10 fiberglass | 2.46 x 2.14 x 1/16 | 3 x 3 x 1/16 sheet |
| [`top_jaw`](../step/powered_vise/machined/top_jaw.step) | Top jaw blank, optional | 2 | 6061-T6 | 6 x 2.5 x 1.5 | 6 x 2-1/2 x 1-1/2 bar, saw cut a little long |

## Parts to buy

Prices and shops of the motor and the electronics are in the [build list](build-list.md) of the clamp-on drive.

| Part | Buy | What |
|---|---|---|
| Robot joint motor | 1 | DAMIAO DM-J6248P-2EC robot joint, 24 V, 48:1 |
| Screw seal | 1 | Shaft seal 1.000 x 1.500 x 0.250 inch, double lip, Buna-N |
| Thrust bearing | 2 | Needle thrust bearing NTA-1625 with two TRA-1625 washers, 1.000 x 1.562 x 0.142 inch |
| Hub seal | 1 | Shaft seal 40 x 52 x 7 mm, McMaster 1199N324 |
| Front bushing | 1 | Sleeve bushing 13/16 ID x 1 OD x 1/2 inch, SAE 841 |
| Mount O-ring cord | 1 | O-ring cord 0.070 inch Buna-N, 12.5 inch, ends glued |
| Motor cover O-ring cord | 1 | O-ring cord 0.070 inch Buna-N, 12.5 inch, ends glued |
| Pod O-ring cord | 2 | O-ring cord 0.070 inch Buna-N, 9.5 inch, ends glued |
| Sensor spring | 3 | Spring 0.36 x 0.5 inch, 39 lb/in, McMaster 9657K275 |
| Clamp sensor switch | 1 | Sealed switch Omron D2HW-BR203M |
| Thrust plate pin | 1 | Dowel pin 1/8 x 3/8 inch |
| Battery relief valve | 1 | Pressure relief valve 1/4 NPT male, nylon, opens at 1 psi (blue), McMaster 4277T52 |
| Battery pack with its board | 1 | 6S 18650 pack, 22.2 V, 3 Ah, XT60, Auline, with a 6S 20 A protection board |
| Battery plugs | 1 | XT60 plug pair |
| Radio controller on its CAN base | 1 | M5Stack ATOM Lite C008 on an Atomic CAN Base A103 |
| Power switch and 5 V converter | 1 | Pololu 2813 power switch and Pololu 2831 converter |
| 9 V backup battery | 1 | Energizer L522 9 V battery with snap |
| Charge port | 1 | Rosenberger MagCode 24 V port M2S112 |
| Lighted push button | 1 | E-Switch PV0H240SS-331, 12 mm, momentary, green ring light, IP67 |
| Vent | 1 | M12 x 1.5 breather Amphenol VENT-PS1NBK-O8001 |
| Door switch | 1 | Reed switch, changeover (SPDT, form C), 14 mm, potted |
| Door magnet | 1 | Magnet 1/4 x 1/4 inch, N42, glued in |
| Pipe plug | 1 | Pipe plug 3/8 NPT, socket head, stainless |
| Body bolt | 4 | Socket head cap screw 1/2-13 x 3-1/4 inch, alloy steel |
| Jaw bolt | 4 | Socket head cap screw 1/2-13 x 1-1/4 inch, alloy steel |
| Mount bolt | 4 | Socket head cap screw 3/8-16 x 1-1/4 inch, alloy steel |
| Pod bolt | 4 | Low-head socket screw 3/8-16 x 1 inch, alloy steel, McMaster 92220A253, each with a sealing washer 93783A031 |
| Hook bar bolt | 4 | Socket head cap screw 3/8-16 x 1 inch, alloy steel |
| Motor cover screw | 4 | Socket head cap screw 1/4-20 x 1-1/2 inch, stainless |
| Pod cover screw | 8 | Socket head cap screw 8-32 x 1/2 inch, stainless |
| Motor screw | 8 | ISO 4762 M4 x 30, 12.9 |
| Hub screw | 6 | ISO 4762 M4 x 12, 12.9 |
| Door thumb screw | 2 | Captive thumb screw 10-32 x 1 inch, stainless |
| Headstock dowel | 2 | Dowel pin 3/8 x 1 inch |
| Pod dowel | 2 | Dowel pin 1/4 x 5/8 inch |
| Motor dowel | 2 | ISO 8734 4 x 12 mm |
| Hub dowel | 3 | ISO 8734 4 x 10 mm |
| Stop pin | 2 | Dowel pin 5/8 x 1-1/2 inch, hardened |
| Center pin for top jaws, optional | 2 | Pull-out dowel pin 3/8 x 1 inch, hardened, with a tapped end |
| Top jaw bolt, optional | 4 | Socket head cap screw 1/2-13 x 1-3/4 inch, alloy steel |
| Chip plugs for the top holes | 4 | Set screw 1/2-13 x 1/2 in, stainless |
| O-ring for the wire tube | 2 | -014, Buna-N |
| O-ring for the wrench door | 1 | -026, Buna-N |
| Table key screw | 2 | Flat head socket screw 1/4-20 x 3/4 in |
| Hoist rings for the headstock's top holes | 2 | 1/2-13, rated 1,000 lb or more, base no wider than 1-3/4 in |
| Hoist ring for the moving jaw | 1 | 3/8-16, rated 1,000 lb or more, thread no longer than 0.65 in |
| Shim stock | 1 | 0.002 to 0.010 in |
| Fuse with inline holder | 1 | 15 A |
| Silicone wire | 1 | 16, 18, 24 and 26 AWG: 6 ft of 16 AWG in red and in black, 3 ft of the others |
| Motor plug | 1 | XT30 2+2, mates with the motor |
| Grove cable | 1 | any |
| Resistors, 1/4 W | 9 | 120 x1, 220 x1, 1k x2, 3.3k x1, 10k x3, 100k x1 |
| Schottky diode | 1 | 1N5819 |
| Diode | 2 | 1N4001 |
| Transistor | 1 | 2N3904 |
| Capacitor | 1 | 100 nF |
| Perfboard | 1 | Scrap |
| Closed-cell foam | 1 | 1/16, 1/8 and 3/4 in |
| Charger | 1 | 25.2 V, 2 A, for 6S Li-ion, no more than 3 A |
| Charger clip | 1 | MagCode M2K212-1AE |
| USB to CAN adapter | 1 | DAMIAO |
| Retaining compound, medium threadlocker, pipe sealant, PTFE tape | 1 | any |
| Moly grease and O-ring grease | 1 | any |
| Two-part epoxy | 1 | any |

## Machining

![The moving jaw and its bar, from below](img/powered-vise-jaw.png)

Sizes in inches unless they say mm. "Up" and "back" are as the vise stands on the table, with the pod toward you.

### Base

1. **Mill the base from below.** Hold it by the top 3/4 in. Face it, then mill the feet to 8 in and the length to 13.350 in. Cut the four 11/16 in clamp slots, the 5/8 in key groove and the groove for the wire tube.
2. **Drill the bottom holes.** Ream the two 5/8 in stop pin holes for a press fit, 1.05 in deep. Tap 1/4-20 for the keys.
3. **Rough the ways and the slot.** Leave 0.015 in on the ways and on the slot's sides. Unclamp it and let it rest overnight. A bar with a slot this deep moves.
4. **Undercut the ways.** Finish the slot 2.250 to 2.251 wide first. Run a 1 in T-slot cutter in from the end of the slot. It reaches 0.406 past its neck, and each way needs 0.375. Two passes: the floor, then the undersides. Those carry the nut's upward push, so get them flat and parallel to the top within 0.001.
5. **Cut the drain windows.** Three from each side, 1/2 in end mill, 1.5 in deep.
6. **Drill and tap both ends.** Stand it on end against an angle plate. Back: four 1/2-13 and two 3/8 in dowel holes. Front: four 3/8-16 and two 1/4 in dowel holes. Take X and Z from the same edges as the headstock and the pod.
7. **Grind the ways.** Leave the last 0.002 in for when the headstock is bolted on. No surface grinder? Take a light finishing pass in the mill.

### Headstock

1. **Square up the headstock.** All six sides, 6 x 2.90 x 4.36 in.
2. **Mill the ledge and the slope.** Upright in the vise. The ledge for the bed is 0.75 wide and 1.485 deep. Use the cutter with the 1/8 in corner radius: the root of the jaw needs it. A 45 degree chamfer mill cuts the slope at the back, 0.51 x 0.51.
3. **Drill and tap the front.** Two 1/2-13 for the jaw plate, on a Kurt 6 in pattern. Two 3/8 in dowel holes, and 0.627 in for the end of the wire tube. Leave that bore smooth, an O-ring runs on it.
4. **Bore the back in one setup.** 1.250 through, then 3.100 to 1.270 deep. Hold 3.1000 to 3.1014: it lines up the motor. Drill the 0.17 in wire hole now, 2.4 deep from the back face, while there is solid metal around it. Then 2.125 to 2.060 deep. Its floor takes all of the clamp force, so leave it flat and square to the bores.
5. **Finish the back.** Same setup: three spring pockets with a 3/8 end mill, and the switch slot with a 1/4 end mill, 1-1/4 in out of the holder. The slot is 0.3945 deep, within 0.002: that sets when the clamp switch clicks. Drill the 1/8 in pin hole and all bolt holes. Last, the O-ring groove with a 3/32 end mill, 0.052 deep.
6. **Drill the top for bolt-on jaws.** Two 1/2-13, 1 in deep, 5.000 apart and 0.875 behind the jaw seat. The hoist rings go in here too. Between them, a 3/8 hole for the optional center pin: drill, then ream 0.3755 to 0.3760, 0.6 deep. Put it on the center line of the screw within 0.001.
7. **Grind the bed ledge and the jaw seat.** Keep them 0.002 in high. They get finished together with the base.

### Motor mount

1. **Mill the back of the motor mount.** Bore 61.03 mm for the motor's nose and 52 mm for the seal. Drill the bolt holes and tap four 1/4-20. Ream the two motor pins 4 mm.
2. **Turn the pilot.** Four-jaw chuck. Indicate the 61.03 mm bore within 0.0005 in. Turn 3.0985 to 3.0990 in, so it slides into the headstock without play. Leave a 1.65 in land standing 0.010 proud for the thrust bearing. Face it last: it sets the bearing play.
3. **Drill the front of the motor mount.** Eight 4.5 mm holes on 68 mm, with 7.3 mm counterbores. Leave 24.5 mm of metal under the screw heads, within 0.2, or the M4 screws bottom out in the motor. Drill the 4.5 mm holes from the other side if your drill is short. Then the wire groove along the pilot with a 1/4 end mill, and the slit to the wire hole with a 3/16.

### Motor cover

1. **Hollow out the motor cover.** 3.13 in bore, 1.68 deep, and the plug room beside it with a 3/8 end mill, 1.66 deep. The O-ring groove goes in last, 0.052 deep, with a 3/32 end mill.
2. **Mill its outside.** Turn it over. Round the back corners and break the rim. Four 1/4 in screw holes.
3. **Anodize the motor cover.** Teal, type II.

### Front pod

1. **Mill the front of the pod.** Two bays, 2.95 in deep, and the 1.4 in tunnel between them. A 5/8 end mill with 3 in of flute does both bays. The walls beside the tunnel are 0.3 in at the thinnest, so rough both bays before you finish either.
2. **Grooves and holes in the front.** O-ring grooves 0.052 deep, no nicks. Tap eight 8-32 and two 10-32. The four 3/8 in bolt holes go through the bay floors, heads sunk 0.70 wide and 0.28 deep. The screw heads have to end below the floor.
3. **Drill the back of the pod.** 1.000 in for the bushing, through to the tunnel. Two 1/4 in dowel holes. 0.627 in bore for the wire tube, smooth, then 0.4 in on into the right bay.
4. **Drill the crossing for the battery wires.** From the left side, 1/2 in, 5.3 in deep, under the tunnel and into the right bay. Peck it: it crosses the open bay. A long 1/2 in drill does it. Tap the first half inch 3/8-18 NPT. Then 7/16 in into the battery bay, near the top, tapped 1/4-18 NPT for the relief valve.
5. **Anodize the pod.** Teal, type II. Plug the bushing bore, the tube bore and both pipe threads.

### Battery cover

1. **Mill the battery cover.** Take the back as it comes off the bar if it is flat. It seals on the O-ring. Then turn it over for the shallow pocket, 0.09 deep, that makes room for foam.
2. **Engrave the battery cover.** 0.012 in deep.
3. **Anodize the battery cover.** In one batch with the other parts, so the color matches.

### Electronics cover

1. **Mill the electronics cover.** Measure the charge port, the button and the vent before you cut their holes. The vent screws into the cover: M12 x 1.5. At the back, sink 0.80 in round, 0.18 deep, for the button's nut. Its thread takes 6 mm of panel at most.
2. **Engrave the electronics cover.** 0.012 in deep. The charger line has 0.1 in letters, so use a fine V cutter, and check that you can read it at arm's length.
3. **Anodize the electronics cover.** In the same batch.

### Wrench door

1. **Turn the plug of the wrench door.** In the four-jaw chuck: 1.390 in round, 0.6 long. Cut the O-ring groove there too, 1.290 in across its floor. Then the front and the outline in the mill.
2. **Drill the door.** Magnet hole 0.251 in, 0.26 deep, in the end of the plug. Two holes for the thumb screws.
3. **Engrave the door.** 0.012 in deep.
4. **Anodize the door.** Orange.

### Moving jaw

1. **Mill the top of the moving jaw.** Square it up, then cut the front slope with a 45 degree chamfer mill, 0.55 x 0.55. Four 0.397 in bolt holes, heads sunk 0.40, and a 3/8-16 hole for a hoist ring, 0.68 deep. For bolt-on jaws, the same pattern as on the headstock: two 1/2-13, 1 in deep, 5.000 apart and 0.875 behind the jaw seat. Between them the pin hole, reamed 0.3755 to 0.3760, 0.6 deep.
2. **Mill the underside of the moving jaw.** Leave the tongue standing, 2.235 wide, 0.5 long and 0.375 high. Then the pocket, straight down with a 1/2 end mill: 0.625 deep from the slide. 4.22 wide, and 2.25 at its front end, where it guides the nut. Take 2.250 to 2.252 there. The back wall carries the clamp force, so leave it square to the slide.
3. **Tap for the jaw plate.** Two 1/2-13, on the same pattern as the headstock.
4. **Grind the slide and the top.** Flat within 0.0005 where it rides on the bed. The jaw's face has to be square to it.

### Hook bar

1. **Mill the hook bar's outline.** Upside down: 4.2 x 2.25 in, corners cut off 0.28. The middle, 2.2 wide, stands 0.29 above the two legs. Leave the corners beside it as a 1/2 end mill makes them.
2. **Mill the 45 degree face.** Tip it up 45 degrees in the vise and face it with an end mill, or run a 1/2 ball end mill over it from above. The nut slides on it under full load, so finish it smooth. Its place from the back face sets the play: 5.90 in, height plus distance.
3. **Tap the hook bar.** Four 3/8-16 through, on the same places as the holes in the jaw.

### Screw nut, 1-8 left-hand

1. **Bore and thread the nut left-hand.** Do this first, while the block is square: 7/8 in drill, then 1-8 left-hand, class 2B, right through. Bore the back end out to 1.06 in, 0.45 deep. With the jaws closed, the plain part of the screw reaches in there. Left-hand on purpose: a wrench at the front then clamps clockwise, as on other vises.
2. **Mill the nut's side view.** On its side. Rough the notch, then a 3/8 end mill, half from each side: 0.33 radius where the hook starts, 0.19 at the bottom. Leave no step there. This is the most loaded spot of the vise. The 45 degree face matches the hook bar. Blue the two and see that they touch all over.
3. **Mill the nut's width.** 2.235 wide above, 2.95 across the wings. The front corners are cut off 0.28. The wings should slide under the ways with 0.004 to 0.006 in of play.

### Jaw plate

1. **Mill two jaw plates.** Leave 0.010 in on the thickness and the bottom for grinding. Chamfer the lower back edge 0.14: it clears the radius at the root of the jaw seat. Do the same to plates that you buy.
2. **Drill the jaw plates.** 0.531 in through, heads sunk 0.51.
3. **Harden the jaw plates.** To about 45 HRC, by your heat treater. Leave them soft if you cut steps into them.
4. **Grind the jaw plates.** Both together, to the same thickness and height.

### Vise screw, 1-8 left-hand

1. **Turn the back end of the screw.** In the chuck, with a center. The journal behind the collar is 0.9960 to 0.9965, for the bearing. The collar's two faces run true within 0.0005: the thrust bearings sit on them.
2. **Turn the front.** Turn it round and hold it by the collar, with a center and a steady rest. 0.996 in for the thread, then 0.812 for the front bushing and 0.800 for the hex. At the back, 0.9990 to 0.9995 and polished for the bushing and the seal, with the groove in front of it.
3. **Cut the thread left-hand.** 1-8 left-hand, class 2A, 0.125 in to a turn. Start at the front journal and run out in the groove, 0.95 in in front of the jaw face. Keep the tool off the polished journal behind it.
4. **Mill the two hexes.** 3/4 in across at the front, 1.5 long. 0.623 in across at the back, 0.645 long. It should slide into the hub without play you can feel. Hold the shaft in a collet block or an indexer.

### Motor hub

1. **Turn the hub.** 40 mm, polished, where the seal runs. No tool marks that spiral.
2. **Drill the hub.** Six screw holes first, heads sunk 0.65. Then the three 4 mm pins from the back, reamed.
3. **Mill the hex socket.** Drill the six corner holes, 3/32 in, then mill the flats between them with a 3/16 end mill, 0.628 in across and 0.65 deep.

### Screw bushing

1. **Turn the screw bushing.** 1.249 in outside, a slip fit that the retaining compound fills. 1.002 bore, and 1.4995 to 1.5000 for the seal. All in one chucking.

### Thrust plate

1. **Turn the thrust plate.** Leave 0.010 in on each face. Drill the 0.13 in pin hole now, while it is soft. It goes 0.12 deep from the front.
2. **Harden the thrust plate.** To 50 HRC or more.
3. **Grind it to 0.188 in.** Both faces, parallel within 0.0003.

### Wire tube

1. **Cut the wire tube.** To 14.17 in, ends square.
2. **Turn two O-ring grooves.** 0.055 in deep, 0.095 wide, with their middles 0.2 in from each end. Round the inside edges of the tube well, so they can't cut the wires.

### Battery floor sheet

1. **Cut the battery floor sheet.** 2.46 x 2.14 in, corners rounded to about 0.3. Wear a dust mask: G10 dust is glass.
2. **Smooth its edges.** No splinters or sharp corners. It should drop to the bottom of the battery bay.

### Table key

1. **Saw two table keys.** From the 1/2 x 3/4 in bar.
2. **Mill the keys.** Measure your table's T-slots first. These are 0.624 in wide for a 5/8 in slot.
3. **Drill the keys.** For a 1/4 in flat head screw, sunk flush.

## Putting it together

1. **Bond the bushing into the headstock.** Clean both, then retaining compound on the 1.249 in body only. Push the flange home and let it cure.
2. **Press the screw seal in.** Grease the lips. The spring side faces out, toward the coolant.
3. **Bed the clamp switch in its pocket.** Solder 24 in leads of 26 AWG to it first, and feed them out through the small hole. Clip off its two small posts, seat it flat on the pocket's floor and epoxy it. With a depth gauge on the plunger and a meter on the wires, it should close about 0.02 in above the chamber floor. The data sheet allows 0.008 either way, so set it with shim if yours is off.
4. **Set the springs and the thrust plate.** Grease holds the three springs. The pin goes into the plate's blind hole. The plate should float 0.040 in and spring back when you press on it.
5. **Bolt the headstock to the base.** Two 3/8 in dowels, four 1/2-13 bolts, oiled. Go up in three rounds to about 75 ft-lb, crosswise.
6. **Finish the bed in one pass.** Grind or skim the base and the headstock's ledge together, so there is no step where a parallel sits. In the same setup, skim the fixed jaw's seat square to the bed. Mask the bushing and the slot, and wash everything after.
7. **Slide the hook bar into the nut.** On the bench. Grease the 45 degree faces with moly. The bar goes into the notch from the back of the nut, legs forward, until the two faces meet.
8. **Bolt them into the moving jaw.** Jaw upside down. Lower the nut and the bar in together, with the bar tight against the pocket's back wall. Four 3/8-16 x 1 from above, threadlocker, about 35 ft-lb, crosswise. The nut has to slide about 0.010 in between the bar and the front wall. That play lets the jaw pull down when it clamps. File the nut's front if it has none.
9. **Slide the jaw onto the ways.** From the front end, with the nut's wings under the ways. Oil both. It should slide by hand over the whole length and not rock.
10. **Fit the stop pins and table keys.** Clamp the jaw down and lay the vise on its side with a hoist. It weighs about 72 lb. Press the two 5/8 in pins in from below, just under flush. They stop the jaw before it can reach the front pod. Screw the keys on with two 1/4-20 flat heads.
11. **Check the bearing play.** Stack thrust plate, both bearings and the screw's collar, and measure: about 0.768 in. From the chamber's floor to the front of the motor mount it should be 0.040 to 0.045 more. Too little and the clamp switch can't feel. Face the mount's pilot to correct it.
12. **Turn the screw in from the back.** Clamp bearing first: washer, needles, washer, packed with grease. Tape over the threads so they can't nick the seal, and push the screw through. Take the tape off, then turn it into the nut with a 5/8 in wrench on the small hex. It is left-hand, so turn it counterclockwise. The second bearing goes on behind the collar.
13. **Bolt the jaw plates on.** Run the jaw to about 8 in open for room. Wipe the seats. 1/2-13, about 45 ft-lb.
14. **Screw the hub to the motor.** Three 4 x 10 pins, then six M4 x 12 with threadlocker, about 26 in-lb. The holes in the motor are 7 mm deep: check that no screw bottoms out.
15. **Press the seal and pins into the mount.** The seal's spring side faces the bearings. Two 4 x 12 pins for the motor.
16. **Bolt the motor to its mount.** Grease the seal and ease the hub through it. The plug side of the motor sits next to the wire hole. Eight M4 x 30 from the front, about 22 in-lb. They go 5.5 mm into the motor, and 6 is all it takes.
17. **Bolt the motor unit to the headstock.** Lay the O-ring cord in the headstock's groove with grease, and the switch's leads in their slit. The hub slides over the screw's hex. If it won't, turn the screw a little. Four 3/8-16, about 35 ft-lb. The screw should still turn by hand.
18. **Push the wire tube in.** One O-ring -014 in each groove, greased. Slide it along its groove under the base until it stops in the headstock.
19. **Get the front pod ready.** Retaining compound on the bronze bushing, flush with the back. Pipe sealant on the pipe plug. Turn it below the surface. PTFE tape on the blue relief valve, then hand tight and a quarter turn: it's nylon. If a cell ever fails, its gas is meant to leave here, so never plug it.
20. **Bolt the pod to the base.** Guide it over the screw, the tube and the dowels at once. Four low-head 3/8-16 x 1 from inside the bays, each with its sealing washer, about 15 ft-lb. Lay a straightedge on the floor of the battery bay: every head has to be below it, about 0.04 in. Then drop the G10 sheet in over them. Turn the screw with a 3/4 in socket through the tunnel. It should feel no different.
21. **Load the program on the bench.** Before the controller goes in, since the USB plug doesn't fit in there. Near the top of `drive.ino` choose VISE1 or VISE2, `PRINTED_DRIVE 0`, and take the `//` off `BUILT_IN_VISE 1`. That sets the closing direction to -1, 0.15 in to open, 22 ft-lb at most, and closing only while the button is held. For the gripper programs, set Opens by to 0.25 in on the phone page. That program hasn't run on real boards yet, so do its bench test first, with the battery plug within reach.
22. **Fit the boards and the 9 V battery.** Foam tape, on the walls. Leave the 9 V battery unplugged for now.
23. **Glue the door switch in.** It is a changeover reed switch. Epoxy it to the right bay's inner wall, 1.95 in up and just behind the front face, across from the magnet in the door.
24. **Fit port, button and vent in the cover.** The port and the button have their own nuts and gaskets. The button's nut goes in the pocket at the back. The vent screws straight into the cover, hand tight, on its O-ring. Leave 6 in of wire on each, so the cover can hang open.
25. **Pull the motor's wires through.** Fish them from the motor end: two 16 AWG and a twisted pair of 26 AWG, 30 in long, along with the switch's leads. Plug on at the motor, bare ends in the right bay. Red to the power switch's VOUT, black to its GND. The pair goes to H and L on the CAN base, with 120 ohm across.
26. **Wire the battery side.** Two 16 AWG from the battery plug, through the crossing under the tunnel, to VIN and GND on the power switch. The 15 A fuse goes in the red one, within 3 in of the plug. Keep the battery unplugged for now.
27. **Wire the port, converter and sensors.** As in the [wire list](build-list.md#wires) of the clamp-on drive: charge port, 5 V converter, sense board and Grove cable. One change there: the 9 V battery feeds the converter through two 1N4001 in a row, both bands toward the converter. If one fails, the other should still keep the pack from charging it. The sense wire stays on G32, with only its divider: 100k, 10k and 100 nF. The button is no longer on it. Clamp switch: G33 and ground, with 3.3k from G33 to 3V3.
28. **Wire the door switch.** Its common wire goes to CTRL on the power switch. The contact that the magnet closes goes to the controller's yellow wire, after the 1k. The other contact goes to ground. Put no resistor from CTRL to ground. The controller gives a short pulse and lets go, and the switch's maker wants the pin left floating then. A resistor there could switch the motor's power off again. With the door off, CTRL is grounded and cut off from the controller, which is meant to keep the motor dead.
29. **Wire the lighted button.** Contact: G25 to one side, ground to the other, and 10k from G25 to 3V3. A broken wire then looks like a button that nobody presses. Light: 5 V through 220 ohm to its +. Its - goes to the 2N3904's collector, and the emitter to ground. G23 goes to the base through 1k. Put 10k from the base to ground, so the light stays off while the controller has no power. The ring is on only once the vise has confirmed a clamp. It blinks on a fault.
30. **Close the back.** O-ring cord with grease, no wire across the groove. Four 1/4-20, about 60 in-lb.
31. **Put the wrench door together.** Epoxy the magnet into the end of the plug. O-ring -026 in the groove. Try the door: the switch in the pod should close with the last 1/8 in. If you ever clamp with a wrench, stop at 35 ft-lb. Nothing past 7,000 lb of clamping was checked.
32. **Put the battery in.** Measure the pack with its board first: at most 70 x 58 x 46 mm. Hold the pack with 3/4 in wide foam strips, two behind it, 1/16 thick, and two in front, 1/8 thick. Use strips, not sheets, so that gas from a failed cell can get past them. Leave the space above the pack open. The relief valve is up there, on the left.
33. **Plug in, and check the 9 V wires.** Jaws empty, door off, hands clear. Leave the 9 V battery off its snap and plug the pack in. Measure across the snap with a meter. It has to read 0 V. If it doesn't, unplug the pack: a diode is backwards or bad. Only then clip the 9 V battery on.
34. **Try the door switch before anything else.** Door off, hands clear of the jaws. Hold CLAMP. The motor should stay dead. If it moves, pull the battery plug and check that the door switch grounds CTRL. Then hold the door in place and hold CLAMP again. Now it should run. Let go, and it should back off.
35. **Jog it both ways.** Door on, torque set to 5. Jog out a little first, then in. If it goes the wrong way, check that you chose the built-in vise. Push the jaw against a scrap block and see that the clamp switch closes. If it doesn't, check the bearing play again.
36. **Close the electronics bay.** Foam behind the cover, so nothing can rattle. O-ring cord with grease, and no wire across it. Four 8-32, about 15 in-lb.
37. **Close the battery bay and the door.** Foam pad on the pack. Four 8-32, about 15 in-lb. Then the door with its two thumb screws.
38. **Lift it onto the table.** Three hoist rings: two in the headstock's top holes, the small one in the middle of the moving jaw. Open the jaws about 6 in first, as shown. Its balance point is then between the rings. With the jaws closed it lies in front of all three, and the vise would tip. Lift by all three with a sling on each, never by the covers. It weighs about 102 lb. Take the rings out before you cut.
39. **Clamp it down and indicate it.** Keys in a T-slot, four clamps in the 11/16 in slots. Check that the motor cover clears whatever is behind your table. The fixed jaw should indicate within 0.0005 across. Shim the keys, not the jaw.
40. **Clamp nothing, and it has to fault.** Do this before you first use it, and after any repair. Jaws empty and at least 2 in open, torque 5. Hold CLAMP until it stops by itself. It has to end in a fault: the ring blinks, and the phone page says so. If the ring stays on, or the page says clamped, the vise isn't ready. Set the clamp switch again.
41. **Teach it, starting gently.** Scrap block in the jaws, torque 5, then learn. Go up in steps to the 5 to 20 ft-lb that your parts need. Pull on the block. Don't cut unless the phone page says clamped and the button's ring is on. Keep fingers out of the jaws: they crush even at 20 in-lb.
42. **Bolt on top jaws, if you need them.** Any blank with the same holes fits both jaws: two 1/2-13, 5.000 apart, and a 0.376 pin hole midway. Relieve it 0.27 in over the jaw plates, or take the plates off. Pins in for repeat work and for anything over 10 ft-lb: they stop the jaws from sliding back. Bolts about 75 ft-lb. Then cut the jaws in place, under light clamping. Grip the part no more than 0.9 in above the vise's own jaws. Higher up, the moving jaw starts to lift, at any torque.
