# STEP files

The 35 parts to make for the cell and the 20 of the powered vise, one file each in the `machined` folders, and an assembly for each group. Material, smallest stock and finished size of every part are in [PARTS_AND_STOCK.txt](PARTS_AND_STOCK.txt), and with notes for machining in [docs/parts-and-stock.md](../docs/parts-and-stock.md).

Drawn in millimeters. Threads are drawn at the tap drill. Sizes below are in inches unless they say mm. Wires, springs, the cable and the gears are left out of the assemblies. Nothing has been cut yet.

## fit_gauge

Print `DX6_fit_gauge.stl` before you cut any metal: 204 x 88 x 40 mm, front face down. It is the mounting side of the vise drive, standing at the height the drive will sit. How to use it is step 1 of [Mount the vises](../docs/manual.md#4-mount-the-vises-and-their-drives).

## vise_drive

Make two sets, one for each vise.

| Part | Notes |
|---|---|
| B1, B2, B3, B6 | The drive. The two clamp arms, B4 and B5 before, are part of the housing, B1, now. B6 is only for charging from a robot. |
| B7 | Battery cover. The battery bay is part of the housing, B1, right beside the joint. It takes the swap pack, its plug and a 9 V cell, and has its own cover beside the main one. |
| S1 | Moving jaw with the sensor pocket. 6061 or steel. Ream 8.06 mm for the pin. The pin sits 0.31 in above the step, so the part has to cover that spot. |
| S2 | Sensor pin, 17-4. 7.96 mm, with a groove for a 6 x 1 mm O-ring. It stands 1.2 mm out of the jaw and moves in flush. |
| S3 | Cover for the pocket, two M3 flat screws. Seal it with a thin bead of silicone. |
| S4 | Fixed jaw with the same step. |

The steps hold the part 1 in above the vise bed and leave 0.74 in of grip. Cut them to suit your parts.

The drive is drawn for a Kurt DX6 with the center of its screw 1.448 in above the bottom of the vise. Measure yours.

## powered_vise

The complete vise with the drive inside it: 20 parts to make, and `self_powered_vise.step` with the jaws 6 in open. One set makes one vise. Quantities, material, stock, machining and assembly are in [docs/powered-vise.md](../docs/powered-vise.md). These files come out of a CAD model, not out of `cad/make_step.py`. The thread of the screw and its nut is **1-8 left-hand**, and a STEP file doesn't show that.

## vise_drive_print

The vise drive drawn again for a 10 in FDM printer, one file for each part, where it sits in the drive. Its clamp arms are part of the housing, as on the metal one. How to print it and put it together is in [print/8_vise_drive_for_a_10_inch_printer](../print/8_vise_drive_for_a_10_inch_printer).

## gripper

One set.

| Part | Notes |
|---|---|
| G1 | Body, 6061. Check the robot joint's six M3 holes (50 mm circle) before you drill. The M8 x 0.5 hole in the top is for the charging socket. |
| G2, G3 | Gear cover, and the clear cover over the battery. The radio goes through the clear one. |
| G4 | Shank, 4140, 3/4 in with a flat. Goes in a CAT40 end mill holder. |
| G5 | Slide, 6061, make 2. 1/16 x 90° teeth across the bottom, like the top jaws on a lathe. Cut both from the same zero. |
| G6 | Finger, 7075, make 2. Matching teeth on top. It fits in 29 places, 1/16 in apart. Cut both from the same zero. |
| G7 | Pad, 4140, make 2. It turns on the thrust bearing. A ball clicks it every half turn. |
| G8 | Nut block, bronze, make 2. One Tr8 x 2 right hand, one left hand. Or bore it 10.2 mm and glue in the brass nuts that come with the screw. |
| G9, G10 | Pad washers, and the stop ring. The ring stays loose on the screw. |
| G11 | Screw, Tr8 x 2, left hand one side and right hand the other, plain in the middle. Cut it on the lathe, or join the halves of a bought one with a 4 mm spigot and retaining compound. Turn the ends to 5.96 mm. |
| G12 | Gear hub, 6061. Holds the 48-tooth gear on the joint with three M3 on a 24.3 mm circle. Check that circle on the real joint first. |

## trays_and_flip

The right tray and the flip station are in the assembly. The left tray is the same parts turned half round, except for its front runner, C14. That one is drawn where it stands: the left station sits 3.15 in closer to the door and 1.25 in further out than the right one, so a tool setter keeps the back left corner.

| Part | Notes |
|---|---|
| C1 | Stack cap, make 8, or 4 if only the blanks get caps. 3D print it in ABS, ASA or PETG. The web in the middle takes the gripper's squeeze. |
| C2, C3, C4 | Tray pan, the bars the blanks sit on (make 16), the rods round them (make 44). M4 flat screws from below hold the bars and rods. |
| C5, C9 | Handle, and the pin that locks the tray. |
| C6, C7, C8 | Front runner, make 2: the second one is the back runner of the left tray. Back runner, make 1. End stop, make 2. |
| C14 | Left front runner, make 1. Its rail hangs over the front edge of the table, and three feet reach back to the first T-slot. |
| C10 | Splash wall, 2 mm sheet, make 2. |
| C11, C12, C13 | Flip base, the shoe the part turns in, its shaft. The shoe is pinned to the shaft and a light torsion spring turns it back. |

Drawn for 4 x 6 x 1.5 in blanks, three high. Another size changes C1 to C4 and C12.

## camera_box

A first draft, one set. It sits on two of the screws along the top of the Haas's control, and the finger block on two at the bottom left. **It is drawn from a photo of a control.** Check the spacing of those screws and how far CYCLE START stands out before you make anything.

| Part | Notes |
|---|---|
| E1, E2 | Housing, 6061, because the computer gets rid of its heat through it. Back cover, plastic, because the radio goes out through it. |
| E3, E4, E5 | Camera arm, its lid, and the camera's cover. Print them or cut them from 6061. |
| E6, E7 | Cover of the SD card slot. Bars that hold the touchscreen, make 2. |
| E8, E9 | Finger block and the cover of its servo. |
| E10, E11, E12 | Plunger, acetal. Its green button cap, so CYCLE START can still be pressed by hand. The lever on the servo. |

The other files are written by [`cad/make_step.py`](../cad/make_step.py).
