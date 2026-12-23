# Install manual

How to put the relay box, the vise drives, the gripper and the trays on a Haas VF-4SS with the Next Gen control, and get to the first good part.

> **Everything here has only run in simulation.** Do the steps in order and don't skip the tests. They are there to catch mistakes in the design.

## Check these first

Ten things decide whether this works on your machine as drawn. Look inside the cabinet only with the power off, as in step 1.

| What | Where to look | If it isn't there |
|---|---|---|
| Relays for M21, M22 and M25, and their green screw plugs | On the I/O board in the control cabinet. Newer boards, 34-3490B, come without both. | Haas kit 93-2889 has the relays and the plugs. |
| M-FIN connector | A round 4-pin plug on the side of the cabinet. | Haas 93-MFININ, and the outside cable, part CNC, 15 ft long. |
| Control software 100.19.000.1400 or newer | From that version on, RESET, E-STOP and alarms drop these relays. | Ask your Haas dealer for the update before you run the cell. |
| Macros | In MDI, run `#500=1.` An alarm means the option is missing. | Use the [no_macros](../gcode/no_macros) folder of the G-code. |
| Room at the front | The vise drives stick out 4.5 in past the front of the vises, which is 3 in past the tip of the hex. Bring the table all the way forward and measure from that tip to the inside of the door. With 6.5 in there, 3.4 in is left. | Don't cut the housings until it clears. |
| Room beside each drive | Each drive is 9.6 in wide with the plug in its end. It reaches 5.6 in to your left of the vise screw and 4.0 in to your right. Between the two drives that leaves 4.5 in. Batteries come out at the front, so nothing has to fit in there. | Move the vises apart a little, and the offsets with them. |
| Room in front of the left tray | The left tray station hangs 1.6 in over the front edge of the table, at its left end. Bring the table all the way forward and through its whole left and right travel, and keep 2 in free there. | Without a tool setter in the back left corner, the left station can stand on the first and last T-slot like the right one. Then make a second C7 instead of C14, and put `Y-10.` back into O04336. |
| Tool setter on the table | The drawing keeps the back left corner free for one, in the middle of the last T-slot. It may reach 1.9 in toward the door from there. The one I drew is 2.5 in across and 5 in tall. | Anywhere else on the table a tray, a vise or the part being turned over needs the room. Then the layout has to change first. |
| Side windows | A loaded tray needs an opening 14.5 in wide, measured front to back, and 8 in high above the table. | Leave the trays in and load them through the front door. |
| Three tool pockets in a row | The gripper is a large tool. It needs an empty pocket on each side. | Move your other tools. |

## 1. Wire the relay box

> **Main breaker off and locked.** Wait at least 5 minutes, and until the voltage light on the vector drive is completely out, before you reach into the cabinet. If that cabinet isn't your job, have your Haas technician or an electrician do this step.

![The Haas sends an order to the relay box with three relays. The box passes it on by radio to a vise or the gripper, and closes the finish signal when that unit answers.](img/how-an-order-travels.svg)

*Every order goes out on three relays and comes back as one finish signal. If anything in between fails, the Haas simply keeps waiting.*

1. **Relays.** If you needed the kit, plug in the relays and the green plugs. Haas's sheet AD0411 shows which way round they go.
2. **M-FIN cable.** Fit it through the side of the cabinet as sheet AD0549 shows. One pair plugs onto P8. The red wire goes on M21's normally open screw, the black one on M21's common.
3. **M22 and M25.** Run a shielded 4-wire cable, 22 AWG, from plugs TB3-A and TB2 out through a cable gland.
4. **Relay box.** Connect it as drawn. All of these are bare contacts, so never put a voltage on the M-FIN pins. Leave the box's own COM screw empty.
5. **Power for the box.** A USB-C phone charger, or any 7 to 36 V DC supply. Don't take it from the Haas.
6. **Manual switch.** An on-off switch between input 7 and DGND. Your phone and the buttons on the drives can only move things while it is on.
7. **A place for the box.** Radio doesn't go through sheet metal. Mount it on the outside of the enclosure beside a window, with the antenna looking in.

![Wiring table as a drawing. M-FIN plug pin 1 goes to relay 1 NO, pin 2 to relay 1 COM, pin 3 to input 1, pin 4 to DGND. TB3-A screw 4 goes to input 2 and screw 5 to DGND. TB2 screw 1 goes to input 3 and screw 2 to DGND.](img/wiring.svg)

*The M-FIN plug already carries M21 and the finish signal. Only M22 and M25 need wires of their own.*

### Spare outputs

Relay 2 closes while vise 1 is clamped, relay 3 while vise 2 is clamped, and relay 4 while the gripper holds a part. Relay 5 is a fault, relay 6 a low battery or a unit that stopped answering. Use them for a light if you like.

## 2. Load the programs

1. **Boards.** Put the program on the relay box, both vise drives and the gripper, the way the [firmware read-me](../firmware/README.md) says. Use the same version on all four, because different versions ignore each other.
2. **Bench test.** Do the whole test in that read-me on a table, torque wrench included, before anything goes on the machine. The hub is the only part you have to make for it.
3. **G-code.** Copy the folder that fits your control from a USB stick: [with_macros](../gcode/with_macros) or [no_macros](../gcode/no_macros).

## 3. Try the wiring

1. **Power up.** The lamp in the relay box turns green. Blue means the Manual switch is on, yellow that a battery is low or a unit doesn't answer, red a fault. On your phone, join the Wi-Fi called Vise cell with the password you put in config.h, and open `192.168.4.1`.
2. **Send order 0.** In MDI run `G65 P4326 C0.` or, without macros, `M98 P4340`. Nothing moves. The Haas waits about a second and goes on.
3. **Do it five more times.** It has to work every time.
4. **Now make it fail.** Unplug the box and send order 0 again. The Haas has to wait. Press RESET, and the wait has to end.

![Order 5 as pulses. Start: M22 on, then M25 as well, then both off. Then three pulses: M25, M22, M25. Then M21 stays on until the finish signal comes.](img/order-pulses.svg)

*Order 5, grip. Both relays on is the start. Then three pulses, M22 for a 0 and M25 for a 1. M21 stays on until the finish signal comes back.*

### If it doesn't go on

| Your phone says | Look at |
|---|---|
| Nothing, and no order number | Plug pins 3 and 4, and input 1. |
| The order did not come through whole | M22 on input 2, M25 on input 3, and their commons on DGND. |
| The wires on inputs 2 and 3 are swapped | Swap them. |
| Finish signal on, but the Haas still waits | Plug pins 1 and 2, and relay 1. Input 18, M_FIN_INPUT, on the Haas's diagnostics page has to change. |

## 4. Mount the vises and their drives

1. **Fit gauge, before you cut any metal.** Print DX6_fit_gauge.stl, front face down. Slide it on each vise with the notch to your left, until its two pads stand on the bed. It should go on with a little play and touch nothing else, and the hex should sit in the middle of the round hole. The bottom edge is as low as the drive goes. The real drive goes on another 1.5 in to your left for the battery and its plug, so look for hoses there. The print is only for looking. Never clamp with it.
2. **Vises.** Fronts flush with the table edge or just past it, 7.05 in left and right of the middle of the table, fixed jaws at the back. Indicate the fixed jaws.
3. **Step jaws.** The jaw with the pin goes on the moving side. The pin has to slide freely and spring back out about 0.05 in.
4. **Drive.** Slide the hub over the hex of the vise screw and the arms over the bed. Set the two M6 height screws so that the hub turns freely with Nudge, then tighten the side clamps to about 4 ft-lb. With the drive on, don't open the vise past 8 in: at 8.2 in the moving jaw runs into the arms.
5. **Sensor cable.** Through the gland in the top of the housing. Leave a loop for all the jaw travel you use, and keep it out of the chips.
6. **Battery.** A charged pack and a 9 V cell in each drive, as in Swapping a battery below.
7. **Settings.** Manual switch on. Press Nudge out eight times on each vise: the jaw has to open a quarter inch. Set Opens by to 0.25 in for both. Then set the torque: 5 to 20 ft-lb is usual for Op 1, and Op 2 can be in inch-pounds.
8. **Teach the part.** Put a real part in, hold it down on the steps and press Learn part. Do it on each vise with the part that belongs there.
9. **Test the sensor.** Take the part out and press Clamp. It has to report a fault. If it says Clamped with nothing in the jaws, stop and find out why.
10. **Try the button.** With the Manual switch on, press the button on the drive: it clamps. Press it again: it unclamps. Then press it while the jaws are closing: they have to turn round at once. Turn the switch off and press again: nothing may move.

## 5. Get the gripper ready

1. **Square the jaws.** Before you cut the flat on the shank, put it in its end mill holder with the set screw just snug. Run M19. Turn the gripper until the jaws open left and right, indicate a finger along X, and mark the shank at the set screw. Cut the flat there.
2. **Tool table.** Tool 20, GRIPPER. Mark it Large and Heavy, and leave the pockets on both sides empty.
3. **Find zero.** With nothing in the jaws, press Find zero on your phone. The jaws close until they meet the stop ring, then park 3.60 in apart.
4. **Widths.** For a 4 in blank: Finger tooth 0, Opens to 4.4 in, Smallest part 3.85 in, Largest part 4.15 in. Then grip a blank you have measured. The opening on your phone should match it to about 0.02 in.
5. **Another part width.** With the gripper out of the machine, pick the tooth: 3.9 in minus the part's width, times 8. A 3 in part goes on tooth 7, and anything from 3.9 to 4.7 in on tooth 0. Wider doesn't fit. Take both M5 screws out of each finger, brush the teeth, line the finger up with its number and put the screws back in the two holes you see through the slot, 3 ft-lb. Both fingers go on the same tooth. Then type the tooth number and the new widths in on your phone. Tooth 28 is the last one.
6. **Length offset.** Touch off on the fingertips with the jaws closed.
7. **Charge it.** Unscrew the cap on top and plug the charger cord in, 25.2 V and 3 A or less. Put the cap back on before the gripper goes into the machine.
8. **Grip.** Squeeze a small load cell or a spring scale between the pads. It should read about 106 lb. Correct it with Torque correction.

> **Never spin it.** The gripper isn't balanced and carries a battery. Check that no program of yours calls tool 20 and then M03.

## 6. Set up the trays and the flip shoe

![Plan of the table seen from above, to scale. From left to right: finished tray, vise 2, flip shoe, vise 1, rough tray. A tool setter stands in the back left corner. Dots mark the five work offsets.](img/table-plan.svg)

*The table from above, to scale. The dots are the five work offsets.*

1. **Runners.** On the right, bolt the front and back runner to the first and last T-slot with 3/8-16 screws and T-nuts, and the end stop between them. The end stop goes toward the vise. On the left, the wide runner goes on the first T-slot with its rail over the edge of the table, and the second front runner, turned round, on the fourth. The left end stop stands 12.46 in from the middle of the table, the right one 11.21 in.
2. **Trays.** Slide each tray in until it meets the stop, and drop the pin in at the front. It should go in without a hammer. Slide the left one out once and watch that it passes the tool setter.
3. **Splash walls.** They screw to the end stops, between the vises and the trays.
4. **Flip shoe.** Bolt its base to the second and third T-slot, in the middle between the vises. The shoe has to swing half a turn freely and come back by itself.
5. **Touch off.** Set these five offsets.

| Offset | X and Y zero | Z zero | Drawn at, from the middle and the front edge of the table |
|---|---|---|---|
| G154 P21, right tray | Middle of the front stack nearest the vise | Top of the bars | X 14.60, Y 5.75, 1.42 in up |
| G154 P22, vise 1 | Middle of the jaws, face of the fixed jaw | Top of the jaw steps | X 7.05, Y 13.77, 3.87 in up |
| G154 P23, flip shoe | Middle of the shoe, center of its shaft | Center of its shaft | X 0, Y 8.46, 2.36 in up |
| G154 P24, vise 2 | Middle of the jaws, face of the fixed jaw | Top of the jaw steps | X -7.05, Y 13.77, 3.87 in up |
| G154 P25, left tray | Middle of the front stack nearest the vise | Top of the bars | X -15.85, Y 2.60, 1.42 in up |

## 7. Run the first parts

These steps are for the macro version. Without macros, send the orders with `M98 P4341` to `P4347`, check the offsets by jogging, and run O04322. It always runs one full tray of 12 and has nothing to set.

1. **Settings.** Open O04323 and put in your part size. It is set for 4 x 6 x 1.5 in blanks. Trays, caps and the flip shoe are drawn for that size, and a 1.5 in thick part longer than 6.4 in can't be turned over. Put your probe's tool number in `#10027`, or 0 for no probe check.
2. **Orders, one at a time.** Door closed, gripper high above the table. In MDI: `G65 P4326 C6.` opens the jaws, `C5.` grips, `C7.` closes them for the carousel. `C1.` and `C2.` clamp and open vise 1, `C3.` and `C4.` vise 2.
3. **Look at every offset.** With the gripper in the spindle, run `G65 P4323`, then `G154 P21`, then `G65 P4327 X0 Y0`. It stops high above the first stack. Jog down and look. Repeat for P22 to P25.
4. **A full tray without cutting.** Run O04321 in single block with rapids at 5% and your hand on FEED HOLD. Nothing is counted yet, so it starts with the tray swap. If a tray doesn't line up with its window, change X and Y in O04336. Put a cap on every stack. The cutting programs are still empty and only stop with M00. Set `#10027` to 0 for this one, because uncut parts are too tall for the probe check.
5. **Watch these spots.** The cap settles on the stack. The part lands flat on the jaw steps. Its edge goes into the flip shoe without lifting it.
6. **Add your cutting.** Op 1 goes in O04324, Op 2 in O04325. End each one with the spindle and coolant off and M99.
7. **Turn the probe check on.** After the chip fan and before the gripper reaches in, the probe touches the left and right side of each part and two spots on top. A part more than 0.02 in off the middle, or 0.005 in off in height, stops the cell with the vise still clamped. Pick flat, finished spots with `#10030` and `#10031`. The probe has to be calibrated, with 2 in of bare stylus. To try it, let one part be cut, then set `#10004` 0.02 in too big. It has to stop.

## Every day

- **Trays.** When the program stops at a side window: pin out, tray out, new tray in against the stop, pin in, window closed, CYCLE START. Right tray first, then the left.
- **Caps.** One on every stack, also on the empty left tray.
- **Sensor pins.** Push each one with a finger. Your phone has to change from "is off" to "feels a part".
- **Cleaning.** Wipe the jaw steps and the pads. Blow out the gripper's screw channel and the flip shoe.
- **Batteries.** Your phone shows all three. A vise drive's pack should last for days. Swap it at about 20%. Charge the gripper every night until you know how long it runs, out of the machine, through the socket on its top. Use a charger of 3 A or less, and put the cap back on.

## Swapping a battery

Each drive runs on a pack in a sealed bay in the left end of its housing, behind its own cover. A 9 V cell keeps the controller on while the pack is out, so nothing restarts and the vise screw holds the part.

1. **When.** When your phone shows a drive at about 20%, or the lamp in the relay box turns yellow. Swap with the program stopped and the vise at rest: at a side-window stop, at an M00, or after the last part.
2. **Battery cover off.** It's the small cover on the left. The big one stays on. Wipe the chips off, loosen the six M4 screws with a 3 mm key and pull the cover toward you. The screws stay in it.
3. **Pack out.** Pull the plug off by its strap, not by the wires, and slide the pack out by its tab. Your phone now says Battery out, running on the 9 V backup.
4. **Pack in.** Slide a charged pack in, tab toward you, plug it in and tuck the lead in beside the pack. Your phone shows the new voltage within a few seconds.
5. **Cover on.** Wipe the face and the O-ring in the housing, and check that it sits in its groove all the way round. Tighten the screws in a cross pattern, snug, about 2 ft-lb.
6. **Charge the other one.** On the bench, with the charger lead, 25.2 V and 3 A or less. Every pack has its own protection board, so it can charge on its own.
7. **The 9 V cell.** Change it once a year, or when your phone shows less than 6.8 V while a pack is out. Do it with a pack plugged in, so the controller stays on. A lithium cell lasts longest.

## If something stops

The box beeps, and your phone shows the reason in words.

| It says | Do this |
|---|---|
| Tight, but the clamp sensor does not feel a part | Open the vise, clean the jaw and the steps, clamp again. If it comes back, check the pin and its cable. |
| The clamp sensor is on when it should be off | A chip or a burr holds the pin in. Clean it and push it in and out a few times. |
| The clamp sensor let go while the vise was clamped | The part moved. Look at it before you cut another chip. The Haas finishes the cutting program first. Then the probe check stops it before the gripper reaches in. For a warning during the cut, wire relay 5 to a light or a horn. |
| No part found, or stopped early | Wrong size, or a chip behind the part. After changing parts, teach it again with Learn part. On the gripper, look at Smallest part. |
| The jaws met something wider than the largest part | Only the gripper says this. A chip on the part or a pad, a part that sits crooked, or the wrong blank. It stopped before it squeezed hard. |
| It does not know where the jaws are | Learn part for a vise, Find zero for the gripper. |
| Battery out, running on the 9 V backup | A pack is unplugged or flat. Put a charged one in and send the order again. |
| Somebody pressed the button on the drive while the jaws were closing | They opened again, and the Haas is still waiting. Press RESET, look at the part, and follow the steps below. |
| Battery out, although a charged pack is in | The button on that drive is stuck, its wires touch, or the wire that reads the battery is broken. |
| No answer by radio | The pack and the 9 V cell first, then the antenna and the window in front of it. |
| PART MOVED SIDEWAYS, or PART LIFTED OR TILTED, on the Haas | The probe check found a part out of place. The vise is still clamped. Look at the part, the tool and the jaws. If it's scrap, open the vise, take it out and count that vise as 0. Then follow the steps below. |
| PATH OBSTRUCTED, or another probe alarm | A part stands too high or is gone, or the probe has a problem. Jog the probe up and look. Then follow the steps below. |
| CELL STOPPED PARTWAY, on the Haas | You pressed RESET in the middle of handling, or the probe check stopped it. Follow the steps below. |

### Starting again after a stop

1. **Free the gripper.** Hold the part, turn the Manual switch on and press Release on your phone. Then turn the switch off again.
2. **Tidy up.** Caps back on both stacks, jaws closed with `C7.`, gripper back in the carousel.
3. **Count.** Put what you see into these variables: `#10050` blanks left on the right, `#10051` parts on the left, `#10052` vise 1 and `#10053` vise 2. For a vise, 0 is empty, 1 is loaded and 2 is finished.
4. **Clear the flag.** Set `#10054` to 0 and start O04321 again.

The version without macros can't remember where it was. Finish the parts in the vises by hand, empty both, reload the trays and start O04322 from the top.

## Stay safe

- The door interlock and E-STOP keep you safe. The relay box, the sensors and this program don't, and they aren't safety devices.
- Run the cell with the door closed. Before you reach in, press RESET. That drops the relays, and a move stops within about half a second.
- A jaw can crush a finger even at 20 in-lb. Keep the Manual switch off unless you are using the phone page or the buttons on the drives, turn it off again before you press CYCLE START, and tell whoever is near. If the jaws catch something while they close, press the button on that drive: they open again, also with the switch off. A clamp that is finished only opens with the switch on.
- The battery packs are lithium. Use the right charger, don't charge them unattended, and take a pack out if it swells, gets hot or got wet.
- Swap packs only with the program stopped and the vise at rest. Keep coolant out of the open bay, and don't short the plug of a loose pack.

## What isn't proven yet

None of this has run on a real machine. The G-code carried 12 parts through both vises on a simulated table without touching anything it shouldn't. The program went through 228,000 random moves with the radio, the power and the joints failing at random, and never reported a clamp that wasn't there. Real coolant, chips, friction and radio will find things a simulation can't. That is what the tests above are for.

### Sources

- [Haas RD0041, M-code relays](https://www.haascnc.com/content/haascnc/en/service/troubleshooting-and-how-to/reference-documents/m-code-relay-function---ngc.html)
- [Haas AD0411, user relays and plugs](https://www.haascnc.com/service/troubleshooting-and-how-to/how-to/ngc---i-o-pcb---user-relays-and-terminal-block-connectors---inst.html)
- [Haas AD0549, M-FIN cable](https://www.haascnc.com/content/haascnc/en/service/troubleshooting-and-how-to/how-to/m-finin---option---installation---ad0549.html)
- [Haas, what RESET does to the relays](https://www.haascnc.com/service/service-content/guide-procedures/8m-pcb-reset-behavior.html)
- [Haas, electrical safety](https://haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---vector-drive.html)
- [Lang Clean-Tec 260 chip fan](https://lang-technik.de/en/products/34260-clean-tec-260-chip-fan-shaft-34)
