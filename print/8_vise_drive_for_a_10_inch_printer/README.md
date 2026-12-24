# Vise drive for a 10 inch FDM printer

The vise drive drawn again for filament. Same outside size as the metal one, and the same motor, battery and boards in the same places. No part needs supports, the longest is 9.0 in, and one drive takes about 2 lb (930 g) of PETG.

**It is a prototype.** Use it to try the fit, the wiring, the radio and light clamping. Not for cutting, and not near coolant: it has no seals. Nobody has built one yet. Have somebody who knows machine design look it over before you put power on it. Even 6 ft-lb on the screw puts several hundred pounds on the jaws, so keep your fingers out of them.

## Print

| File | Print | What | Inside | Weight, g |
|---|---:|---|---|---:|
| P0 | 1 | Fit test plate, **print it first** | 25% | 13 |
| P1 | 1 | Housing | **40%** | 527 |
| P2, P3 | 1 each | Clamp arms, battery side and controller side | 100% | 57 each |
| P4 | 1 | Cover | 25% | 102 |
| P5 | 1 | Cover cap | 25% | 23 |
| P6 | 1 | Battery cover | 25% | 74 |
| P7 | 1 | Hub, hex half | 100% | 61 |
| P8 | 1 | Hub, joint half | 100% | 15 |
| P9 | 2 | Side pads. TPU if you have it, PETG works too | 100% | 1 each |

- **PETG.** A flame-retardant one is the better choice for P1, P4, P5 and P6, because the battery sits in there. ASA comes out a little under the strength I aim for.
- **PLA is fine for trying it on the bench**, with the same walls and infill. It is stiffer and stronger than PETG at first, but it sags under a steady load and gets soft early. So: indoors, out of the sun, not left clamped on a machine, and with `PRINTED_DRIVE 2` in the program, which stops when the motor reports 110 °F.
- 0.4 mm nozzle, 0.2 mm layers, **5 walls**, supports off. Two walls and 15%, what most slicers start with, is too weak in both plastics. A 5 mm brim on the housing.
- The files already lie the right way. Don't turn the arms or the hub: the layers have to run along the pull.
- `all_parts_plate_1.3mf` and `plate_2.3mf` hold P1 to P9 laid out on a 250 mm bed, with walls and infill set for each part. The STL files follow the settings of your slicer.

No motor or battery yet? [`6_dummies_of_bought_parts`](../6_dummies_of_bought_parts) has stand-ins to print.

## Order

1. **P0.** Try the vise's hex, an M6 nut, the M12 gland, an insert and a flat head screw. If the hex or the nut is tight, open the holes 0.1 mm in the slicer and print it again.
2. **The arms and pads.** Hang them on the vise bed. They have 0.024 in of room on each side.
3. The rest.

## Hardware for one drive

Only what differs from the metal drive. Motor, battery, boards, plugs, port, button, vent, gland and foam are in the [build list](../../docs/build-list.md).

| Part | Qty |
|---|---:|
| M4 heat-set insert, 8 mm long, for a 5.6 mm hole | 25 |
| M4 x 16 flat head screw, for the covers and the hub | 17 |
| M4 x 30 flat head screw, for the arms | 8 |
| M4 x 30 socket head screw with M4 washer, for the motor | 8 |
| M4 x 10 socket head screw | 6 |
| M3 x 12 flat head screw | 4 |
| M6 x 16 set screw | 4 |
| M6 nut | 4 |
| 4 mm dowel pin, 12 mm long | 2 |
| 4 mm dowel pin, 10 mm long | 3 |
| M2.5 x 8 screw, for the battery plug | 2 |
| 5 A slow fuse, in place of the 15 A one | 1 |

## Load the gentle program first

Do it before the controller goes into the housing, because the USB plug doesn't fit in there. Never have the USB cable and the battery connected at the same time. In `drive.ino`, choose `PRINTED_DRIVE 1`, or `PRINTED_DRIVE 2` for PLA. The drive then clamps with 6 ft-lb at most, turns at 15 rpm, and is meant never to pull harder than 10 ft-lb, not even to break a tight vise loose. It is also meant to stop when the motor reports 160 °F, before PETG gets soft, and with `PRINTED_DRIVE 2` already at 110 °F.

The program for the metal drive pulls up to 55 ft-lb and would break the plastic. Leave out the 25 ft-lb test in its [bench test](../../firmware/README.md#bench-test-with-no-vise-and-no-machine). Don't tighten the vise with a wrench before you let the drive open it.

## Put it together

1. Drill through the eight thin skins in the joint's screw holes, 4.5 mm. Run a 4 mm drill through the five pin holes.
2. Melt the inserts in, 11 in the front of the housing, 8 in the back, 6 in P8. Stop when they are flush.
3. P8 onto the joint: 3 pins, 6 screws M4 x 10.
4. Joint into the housing from the front: 2 pins, then 8 screws M4 x 30 with washers from the back.
5. P7 onto P8 from the back: 6 flat head screws.
6. Two M6 nuts and two set screws in each arm. Then each arm on the back of the housing with 4 flat head screws M4 x 30. An arm comes off again without opening anything, but **take the battery out first**: it sits right behind these screws. Never use longer ones here.
7. Boards, wires and battery as in the [manual](../../docs/manual.md). The wires to the battery side lie in the open trench beside the joint.
8. Cover, cap, battery cover. The cap's M3 screws cut their own thread, so go easy.

Snug is enough for every screw, about 9 in-lb for the M4s. Go over them again after a day, because plastic settles.

## Onto the vise

1. Slide the hub over the hex and hang the arms on the bed.
2. Turn the two height screws until the hub sits centered on the hex and turns freely.
3. Turn the side screws until both pads touch, then **a quarter turn more on one side**. No tighter: they bend the arms outward, and that costs more strength than the clamping does. The torque in the manual is for the metal drive.

## The button

One press clamps, the next unclamps. Press it while the jaws are closing and they open again.

- **You don't need the relay box to try it.** Without one the drive works by itself. It opens a quarter inch, and closes up to an inch until it finds a part.
- **With a relay box in reach** the button only works while the Manual switch is on.
- **No clamp sensor in the jaw yet?** Type `sensor 0` on the USB cable while you load the program. The jaws then creep, and the first clamp can take two minutes.
- **The first press has to close the jaws.** If they open instead, the motor turns the other way round: type `direction -1` on the USB cable. Try that on the bench, before the controller goes into the housing.
- On its own the drive can't know whether the machine is cutting. Take the battery pack out before anybody starts the spindle.

## What the rest costs

For one drive, without tax and shipping, December 19 to 22, 2026. Links are in the [build list](../../docs/build-list.md).

| Part | About |
|---|---|
| Motor, gearbox and motor driver in one unit | $265 |
| Battery pack, protection board, plug, 9 V backup | $131 |
| Radio controller, power boards, small parts, wire | $56 |
| Charge port, button, vent | $59 |
| Clamp sensor | $25 |
| Inserts, screws, pins, foam | $25, or $90 if you buy full packs of every size |
| **Together** | **$560 to $630** |
| Once for all drives: charger, charging clip, setup adapter for the motor | $64 |
| To run it from the Haas or a phone: relay box, its supply and switch | $67 |

## Checked, on the computer only

| Check | Result |
|---|---|
| Printed parts against the bought parts, wires and vise | no clashes |
| Supports | none needed |
| Pull of the motor in 1,200 simulated moves with things going wrong | never over 9 ft-lb |
| Hardest knock on the hub when the turning motor runs into something | about 12 ft-lb |

**How many times stronger than needed**, with the walls and infill above. The first three rows are 10 ft-lb, all of it on one arm, with a side screw half a turn tight, so tighter than it should be. The program clamps with 6 ft-lb at most.

| | PETG | PLA | I aim for |
|---|---:|---:|---:|
| Arms | 3.1 | 5.3 | 3 |
| Hub | 3.3 | 5.7 | 3 |
| Housing | 3.4 | 4.3 | 3 |
| Side screw a quarter turn tight, for weeks | 4.3 | 2.4 | 2 |

![Where the housing, an arm and the hub work hardest, and how strong they are with less infill](strength.png)

What less infill does, in PETG: arms 1.8 at 25% and 2.1 at 50%. Housing 1.9 at 25%.

**Changed on December 23.** This page used to say 25% for the housing and half a turn on the side screw. That is too weak. A PETG housing you have already printed at 25% comes out at 3.0 with a quarter turn, so use it like that.

These are estimates for a typical print, dry and at room temperature. Heat, coolant, knocks and wear aren't in them. A poor print can break at the first full pull.
