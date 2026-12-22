# G-code for a Haas mill with the Next Gen control

The right tray holds the blanks, the left tray gets the finished parts. Vise 1 is Op 1, vise 2 is Op 2. The gripper loads, turns the part over and unloads. The chip fan cleans off first.

**None of this has run on a real machine.** Both versions ran on a simulated control and a simulated table: a full tray of 12 parts, and eight other starting points for the macro version. Nothing ran into anything. Prove it out like any new program: single block, rapids at 5%, a hand on FEED HOLD.

## Which folder

| Folder | For | Start with |
|---|---|---|
| [`with_macros`](with_macros) | Controls with the Macros option. It remembers what is loaded, so it can carry on after you swap a tray. | O08100 |
| [`no_macros`](no_macros) | Everybody else. Plain code for one full tray of 12 blanks, 4 x 6 x 1.5 in. No memory and no options. | O08150 |
| [`camera_box`](camera_box) | The same two, for the [camera box](../firmware/README.md#the-camera-box) in place of the relay box. An order is a QR code on the screen instead of three relays. | O08100 or O08150 |

To find out which you have, type `#500=1.` in MDI and press CYCLE START. An alarm about macros means you don't have the option.

`no_macros` is written by [`cad/make_no_macros.py`](../cad/make_no_macros.py) from the macro version. For another blank size, change the settings in O08101 and the same sizes at the top of `cad/cell.py`, run `cad/cellsim.py` to see that nothing complains, then run that script.

## Put your cutting in

- O08001 is Op 1 in vise 1, work offset G154 P22. End it with M99.
- O08002 is Op 2 in vise 2, work offset G154 P24. End it with M99.

Use your own offsets if you like. Leave the spindle and coolant off at the end. As they are, they only stop with M00, so you can run the whole cell without cutting.

## Tools

| Tool | What | Notes |
|---|---|---|
| T20 | gripper | Length offset to the fingertips, jaws closed. Mark it Large and Heavy in the tool table, and keep the pockets on both sides of it empty. **Never turn it with M03.** |
| T25 | probe | For the check below. The Haas probe with Renishaw Inspection Plus, calibrated, with 2 in of bare stylus. No probe: set `#10027=0`. |
| T21 | chip fan | Length offset to its bottom. 5,000 to 8,000 rpm. |

Other numbers: change `#10020`, `#10021` and `#10027` in O08101.

## Work offsets

| Offset | X0 | Y0 | Z0 |
|---|---|---|---|
| G154 P21, right tray | middle of the front stack nearest the vises | the same | top of the bars the blanks sit on |
| G154 P22, vise 1 | middle of the jaws | face of the fixed jaw | top of the jaw steps |
| G154 P23, flip shoe | middle of the shoe | center of its shaft | center of its shaft |
| G154 P24, vise 2 | middle of the jaws | face of the fixed jaw | top of the jaw steps |
| G154 P25, left tray | middle of the front stack nearest the vises | the same | top of the bars |

## Settings

All in O08101, in inches, with a note beside each one. Part size first, then trays, then speeds. The fingers hold parts 3.6 to 4.7 in wide on tooth 0. Each tooth in takes 1/8 in off both numbers, down to 0.1 to 1.2 in on tooth 28. A 1.5 in thick part longer than 6.4 in can't be turned over. The trays, caps and flip shoe are drawn for a 4 x 6 x 1.5 in blank. Another size needs those redrawn too.

On the phone page, before the first part:

- **Both vises:** Opens by 0.25 in. The gripper leaves 0.1 in at the fixed jaw when it sets a part down.
- **Torque:** Op 1 is usually 5 to 20 ft-lb. Op 2 can be in inch-pounds.
- **Gripper:** Opens to 4.4 in and Smallest part 3.85 in, for a 4 in blank.

## Probe check

After the cutting and the chip fan, and before the gripper reaches in, O08123 probes every part that was just cut. It touches the left and right side and two opposite corners of the top. If a part moved, the Haas stops with an alarm, the vise stays clamped and the gripper stays in the carousel. The next start stops too, until somebody has looked and set `#10054` back to 0.

| Setting | What |
|---|---|
| `#10027` | tool number of the probe, 0 = no check |
| `#10028` | how far a part may sit off the middle, 0.02 in |
| `#10029` | how far the top may be off, 0.005 in |
| `#10030`, `#10031` | where the top is touched, from the middle of the part. Pick flat, finished spots |
| `#10032` | how high above the jaw steps the sides are touched, 0.4 in. That part of the side has to stay uncut, or be cut evenly on both sides |

- It finds a slip after the cut, not during it. The cutting program runs to its end first.
- It reads the results in `#185` and `#187`, where the Haas version of the software puts them. If yours uses other numbers, the check stops with an alarm and never passes by mistake.
- It takes about 45 seconds a round in the simulation, for both vises together.
- Turn it off for a dry run. Uncut parts are taller than it expects.
- `no_macros` doesn't have it. The probe software needs macros.

## First run

1. Wiring test: `G65 P8110 C0.` Nothing moves and the Haas goes on after about a second.
2. Orders, one at a time, hands clear. `G65 P8110 C6.` lets go, `C5.` grips, `C7.` closes. `C2.` and `C1.` open and clamp vise 1, `C4.` and `C3.` vise 2.
3. Offsets: `G65 P8101`, then `G154 P21`, then `G65 P8111 X0 Y0`. The gripper stops high above the first stack. Jog down and look. Do the same for P22 to P25.
4. Load the trays and run O08100 in single block, with the cutting programs still empty.
5. Put in your cutting programs.

## If it stops

The relays drop on RESET, so the gripper keeps its part and the vises stay as they are. RESET in the middle of a move brings up "CELL STOPPED PARTWAY" at the next start. Then:

1. Look at what is really in each vise and tray. Take a part out of the gripper by hand: hold it, turn the Manual switch on and press Release on the phone page.
2. Put both caps on, close the gripper (`C7.`) and put it away.
3. Set these to what you see, then start again:

| Variable | Set it to |
|---|---|
| `#10050` | blanks left on the right |
| `#10051` | finished parts on the left |
| `#10052` | vise 1: 0 empty, 1 loaded, 2 Op 1 done |
| `#10053` | vise 2: 0 empty, 1 loaded, 2 Op 2 done |
| `#10054` | 0 |

The blanks have to be where the count says. Each stack is used up before the next one starts, in this order: front near, back near, front far, back far.

## Files

| Program | Does | Program | Does |
|---|---|---|---|
| O08100 | main | O08116 | load a vise |
| O08101 | settings | O08117 | unload a vise |
| O08110 | send an order | O08118 | flip |
| O08111 | travel | O08119 | chip fan |
| O08112 | pick up | O08120 | tray swap |
| O08113 | put down | O08121 | into the left tray |
| O08114 | cap off | O08122 | take a blank |
| O08115 | cap back on | O08001, O08002 | your cutting |
| O08123, O08124 | probe check | | |

`no_macros` has the main program O08150, your cutting in O08001 and O08002, and the orders O08130 to O08137.
