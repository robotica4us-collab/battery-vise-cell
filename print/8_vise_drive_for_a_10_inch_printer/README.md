# Vise drive for a 10 inch FDM printer

The vise drive drawn again for filament, with the same motor, battery and boards in the same places. Since December 23 the clamp arms are part of the housing, as on the metal one, the pack sits against a 0.125 in wall, and the battery cover is a flat plate. The top is a quarter inch higher than on the metal drive, because the ledge over the vise bed carries the whole torque and plastic needs more of it. No part needs supports, the longest is 9.0 in, and one drive takes about 1.9 lb (850 g) of PETG.

**It is a prototype.** Use it to try the fit, the wiring, the radio and light clamping. Not for cutting, and not near coolant: it has no seals. Nobody has built one yet. Have somebody who knows machine design look it over before you put power on it. Even 6 ft-lb on the screw puts several hundred pounds on the jaws, so keep your fingers out of them.

## Print

| File | Print | What | Inside | Weight, g |
|---|---:|---|---|---:|
| P0 | 1 | Fit test plate, **print it first** | 25% | 13 |
| P0b | 1 | Arm fit test, the top of the housing with both arms. **Print it second** | 15%, 3 walls | 40 |
| P1 | 1 | Housing with the clamp arms | **40%** | 601 |
| P2 | 1 | Cover | 25% | 107 |
| P3 | 1 | Cover cap | 25% | 23 |
| P4 | 1 | Battery cover | 25% | 43 |
| P5 | 1 | Hub, hex half | 100% | 61 |
| P6 | 1 | Hub, joint half | 100% | 15 |
| P7 | 2 | Side pads. TPU if you have it, PETG works too | 100% | 1 each |

- **PETG.** A flame-retardant one is the better choice for P1 to P4, because the battery sits in there. ASA comes out a little under the strength I aim for.
- **PLA is fine for trying it on the bench**, with the same walls and infill. It is stiffer and stronger than PETG at first, but it sags under a steady load and gets soft early. So: indoors, out of the sun, not left clamped on a machine, and with `PRINTED_DRIVE 2` in the program, which stops when the motor reports 110 °F.
- 0.4 mm nozzle, 0.2 mm layers, **5 walls**, supports off. Two walls and 15%, what most slicers start with, is too weak in both plastics. A 5 mm brim on the housing.
- The files already lie the right way. The housing prints lying on its top. Lying on its front it is about as strong, but then it needs supports under the motor's seat. Don't stand it on its end: the ledge over the vise bed then splits between two layers, at about two thirds of the torque. Leave the hub as it lies too. In the bays the printer bridges up to 1.6 in. A little sag there doesn't matter. If your printer can't bridge that far, turn supports on for the housing. The bays are open at the front, so they come out again.
- `all_parts_plate_1.3mf` and `plate_2.3mf` hold P1 to P7 laid out on a 250 mm bed, with walls and infill set for each part. The STL files follow the settings of your slicer.

No motor or battery yet? [`6_dummies_of_bought_parts`](../6_dummies_of_bought_parts) has stand-ins to print.

## Order

1. **P0.** Try the vise's hex, the M12 gland, an insert and a flat head screw, and tap the small hole M6. If the hex is tight, open it 0.1 mm in the slicer and print it again.
2. **P0b.** It should slide over the vise bed by hand, with 0.04 in of room on each side. If it doesn't, your filament shrinks more than most: scale all parts up by half a percent and print it again.
3. The rest.

## Hardware for one drive

Only what differs from the metal drive. Motor, battery, boards, plugs, port, button, vent, gland and foam are in the [build list](../../docs/build-list.md).

| Part | Qty |
|---|---:|
| M4 heat-set insert, 8 mm long, for a 5.6 mm hole | 17 |
| M4 x 16 flat head screw, for the covers and the hub | 17 |
| M4 x 30 socket head screw with M4 washer, for the motor | 8 |
| M4 x 10 socket head screw | 6 |
| M3 x 12 flat head screw | 4 |
| M6 x 12 set screw, flat point | 4 |
| 4 mm dowel pin, 12 mm long | 2 |
| 4 mm dowel pin, 10 mm long | 3 |
| M2.5 x 8 screw, for the battery plug | 2 |
| 5 A slow fuse, in place of the 15 A one | 1 |

## Load the gentle program first

Do it before the controller goes into the housing, because the USB plug doesn't fit in there. Never have the USB cable and the battery connected at the same time. In `drive.ino`, choose `PRINTED_DRIVE 1`, or `PRINTED_DRIVE 2` for PLA. The drive then clamps with 6 ft-lb at most, turns at 15 rpm, and is meant never to pull harder than 10 ft-lb, not even to break a tight vise loose. It is also meant to stop when the motor reports 160 °F, before PETG gets soft, and with `PRINTED_DRIVE 2` already at 110 °F.

The program for the metal drive pulls up to 55 ft-lb and would break the plastic. Leave out the 25 ft-lb test in its [bench test](../../firmware/README.md#bench-test-with-no-vise-and-no-machine). Don't tighten the vise with a wrench before you let the drive open it.

## Put it together

1. Melt the inserts in, 11 in the front of the housing and 6 in P6. Stop when they are flush.
2. Run a 4 mm drill through the five pin holes, and tap four holes M6: two in the ledge from the top, one through each arm from the outside. Go slowly, so the plastic doesn't melt onto the tap.
3. P6 onto the joint: 3 pins, 6 screws M4 x 10.
4. Joint into the housing from the front: 2 pins, then 8 screws M4 x 30 with washers from the back. Use all eight, the torque goes through them.
5. P5 onto P6 from the back: 6 flat head screws.
6. Boards, wires and battery as in the [manual](../../docs/manual.md). The wires to the battery side lie in the open trench beside the joint, and go under the plug at its end.
7. Cover, cap, battery cover. The cap's M3 screws cut their own thread, so go easy.
8. A pad into each arm, with a dab of grease. Then the four set screws, only until they catch.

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

**Strength.** The motor's torque goes in at its eight screws and turns the drive onto one arm. That arm stands on the vise bed with its height screw, and the hub pushes back at the hex. Clamping loads the arm on the battery side, opening the other one.

| At 10 ft-lb, times stronger than needed | PETG | PLA | I aim for |
|---|---:|---:|---:|
| Housing, clamping and opening | 3.6 | 6.9 | 3 |
| Hub | 3.3 | 5.7 | 3 |
| Side screw a quarter turn tight, for weeks | 3.7 | 2.2 | 2 |

| Breaks at about, ft-lb | PETG | PLA |
|---|---:|---:|
| Housing, 40% infill | 36 | 68 |
| Housing, 90% infill, 0.8 lb more filament | 43 | 72 |
| Hub, solid | 33 | 57 |

![Where the housing works hardest under the motor's torque, and the torque that breaks housing and hub](strength.png)

| Housing, 40% infill, by the way it is printed, breaks at about, ft-lb | PETG | PLA |
|---|---:|---:|
| On its top, as the file lies | 36 | 68 |
| On its front | 35 | 62 |
| Standing on its end | 23 | 46 |

![The housing on the printer bed, lying on its top, on its front and standing on its end](direction.png)

So the hub gives first, and more infill in the housing doesn't make the drive stronger. If you turn P6 out of aluminum, the housing is the limit. **Don't use these figures as working torque.** They are for a typical print, dry and at room temperature. If the layers bond poorly, it can break at a third of that: 11 ft-lb in PETG. The program clamps with 6 ft-lb at most and never pulls harder than 10. Heat, coolant, knocks and wear aren't in it, and nobody has broken a real one yet.

**Changed on December 23.** The arms used to be parts of their own. Earlier that day this page still said 25% for the housing and half a turn on the side screw, which was too weak. If you have printed that version in PETG, use it with a quarter turn.
