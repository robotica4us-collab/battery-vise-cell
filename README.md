# Battery vise cell

Two Kurt DX6 vises that clamp themselves on battery power, a radio gripper that rides in the tool carousel, and the G-code to load, flip and unload parts on a Haas VF-4SS. No air line or cable runs into the enclosure: the vises and the gripper run on batteries and take their orders by radio.

![The table with both vises, the trays, the flip shoe and the gripper setting a part into vise 1](docs/img/cell.jpg)

**Status: designed and simulated, not built.** No part has been cut, nothing has been wired, and none of the code has run on a real board or a real machine. If you build some of it, please open an issue and say what was wrong.

[Look around in 3D](https://claude.ai/artifact/PVu9YRQqBryYun8jJcrXEu): play back a run, open up the drive and the gripper, turn and section all 35 machined parts.

## How it works

1. Blanks sit in a tray on the right, stacked under caps that keep the chips off.
2. A chip fan blows the vises clean. Then the gripper comes out of the carousel, takes a blank and sets it in vise 1 for Op 1.
3. The gripper turns the part over on a spring-back shoe between the vises and sets it in vise 2 for Op 2.
4. Finished parts go into a tray on the left. Both trays slide out of the side windows.

The Haas sends each order with three M-code relays to a box on the outside of the enclosure. The box passes it on by radio and closes the finish signal only when the vise or the gripper says the move is done. Each vise has a switch in its moving jaw that feels whether the jaw is really on a part. Torque alone never counts as clamped.

| | |
|---|---|
| ![Vise drive with its housing drawn clear](docs/img/drive.jpg) | ![Gripper in its CAT40 holder with its housing drawn clear](docs/img/gripper.jpg) |
| **Vise drive.** A robot joint turns the vise screw. 20 in-lb to 25 ft-lb. Two clamp screws hold it on the front of the vise. The battery pack sits in the same housing behind its own sealed cover, and comes out at the front. A 9 V cell keeps the controller on meanwhile. | **Gripper.** A smaller joint, a left and right screw and two fingers, in a CAT40 end mill holder. Sized for parts up to 10 lb. |

## A vise with the drive inside it

![The powered vise with its jaws open](docs/img/powered-vise.png)

New, and separate from the cell above: a complete 6 in vise with the same motor, battery and electronics built in, so nothing clamps onto a DX6. Same bed height and jaw bolt pattern. Its jaws also take bolt-on jaws on top, with an optional center pin. 20 parts to make on a 3-axis mill and a lathe. **Also designed and simulated only, not built.** Numbers, limits, parts, machining and assembly are in [The powered vise](docs/powered-vise.md).

## Numbers

| | | Where it comes from |
|---|---|---|
| Part, as drawn | 4 x 6 x 1.5 in blank, 10 lb at most | trays, caps and flip shoe are drawn for this blank |
| Gripper range | parts 0.1 to 4.7 in wide, in 29 finger positions 1/8 in apart, each good for 1.1 in | drawing |
| Handling time | about 3.6 minutes a part with the probe check, 2.8 without it, plus cutting | simulated |
| Order to clamped | about 5 seconds | simulated |
| Clamps on one pack | about 1,280 at 15 ft-lb | estimated |
| Vise drive | 9.6 x 4.5 x 3.5 in, 8.5 lb, with its battery | drawing |
| Grip | 106 lb a side | calculated |
| Gripper with its holder | 12.5 in below the gage line, 8.8 lb | drawing |
| Things to buy | about $2,550, plus metal and the Haas kits | shop prices and estimates, December 2026 |

## What's here

| Folder | What's in it |
|---|---|
| [`docs`](docs) | [The powered vise](docs/powered-vise.md), [install manual](docs/manual.md), [build list](docs/build-list.md), [parts to make with material and stock](docs/parts-and-stock.md) |
| [`step`](step) | STEP files of the 35 parts to make for the cell, the 20 of the powered vise, the camera box, and an assembly for each group |
| [`print`](print) | STL files of every part for 3D printing, to check the fit before you cut metal, and a [vise drive made for a 10 in printer](print/8_vise_drive_for_a_10_inch_printer) to try it out |
| [`gcode`](gcode) | The pick-and-place programs, with macros and without, for the relay box and for the camera box |
| [`firmware`](firmware) | Programs for the vise drives, the gripper, the relay box and the camera box, with tests that run on a PC |
| [`web`](web) | The 3D page |
| [`cad`](cad) | The Python scripts that draw all of it, check it for collisions and run the G-code on a simulated mill |

## Where to start

1. Read [Check these first](docs/manual.md#check-these-first). Eight things about your machine decide whether this fits.
2. Look through the [parts to make](docs/parts-and-stock.md).
3. Buy the rows marked **first** in the [build list](docs/build-list.md), about $562, and do the [bench test](firmware/README.md#bench-test-with-no-vise-and-no-machine). It shows whether the idea holds up before you cut the big parts. The hub is the only one you have to make for it.

## Not settled yet

- The vise drives stick out 4.5 in past the front of the vises. That is 3 in past the tip of the vise’s hex. Measure from there to the door, and try the [fit gauge](step/fit_gauge/DX6_fit_gauge.stl) on your vises, before you cut the housings.
- Each drive is 9.6 in wide with its battery and the plug in its end. Between the two drives that leaves 4.5 in. Batteries come out at the front.
- The joint maker's drawings don't label the hole angles. Check them on the part, along with the 24.3 mm circle on the gripper's joint.
- The battery shop doesn't list the size of its pack. With its protection board taped on it has to fit 70 x 58 x 46 mm. Measure it before you cut the housing, because the bay is only that deep.
- Nobody knows yet how long the gripper runs on a charge.
- Every radio message is signed with your own key since version 4.0 of the program. Older versions could be fooled by a stranger's message, so don't use them.
- A [camera box](firmware/README.md#the-camera-box) could take the place of the relays and the wires into the Haas's cabinet. It is a first draft.
- Coolant and chips are guessed at. Seals are drawn, not tested.

## Safety

This moves vises and a 9 lb tool by itself, inside a machine that can kill you. The door interlock and E-STOP keep you safe. The relay box, the sensors and this code don't, and they aren't safety devices. Keep the door closed while it runs, never spin the gripper, lock out the main breaker before you open the control cabinet, and treat the lithium packs with respect. Prove everything out in single block with rapids at 5%.

You build and run this at your own risk.

## License

[MIT](LICENSE), for the drawings, the code and the documents. Use it, change it and sell it. Just keep the license notice with it.

Haas, Kurt, DAMIAO, M5Stack, Waveshare and the other names here belong to their owners. This project has no connection to any of them.
