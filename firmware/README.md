# Programs for the vise drives, the gripper, the relay box and the camera box

Version 5.4, December 28, 2026.

| Folder | Goes in | Board |
|---|---|---|
| `drive` | each vise drive, and the gripper | M5Stack ATOM Lite on its CAN base (A103) |
| `relay_box` | the box at the Haas | Waveshare ESP32-S3-POE-ETH-8DI-8RO, 8 inputs and 8 relays |
| `camera_box` | the camera box on top of the Haas's control, which takes the place of the relay box. A first draft | M5Stack ATOM Lite |
| `camera_pi` | the computer in the camera box | Raspberry Pi 4. Python, not Arduino |
| `camera_test` | your PC | tries out any cheap camera at the Haas |

Load the same version on every board. Boards with different versions ignore each other. Use the relay box or the camera box, never both at once.

**It has never run on the real boards.** It compiles against stand-ins for the board libraries, and the logic runs against a simulated joint, vise, sensor, gripper, radio and Haas. Expect to fix small things on the first day, and do the bench test below before it goes near a machine.

What changed:

- **5.4:** `BUILT_IN_VISE`, for the [vise with the drive inside it](../docs/powered-vise.md). Its button closes the jaws only while you hold it in, and a light in the button shows a real clamp. One fix for every vise drive came out of its tests: a press on the button while the jaws were closing at full speed could stop them where they were, with "stuck", instead of sending them back out. In simulation it happened in 33 of 200 tries, with the heavier motors. Now it happens in none. The radio messages are the same as in 5.0 to 5.2.
- **5.2:** `PRINTED_DRIVE 2`, for a printed vise drive out of PLA. It stops when the motor reports 110 °F, because PLA gives way early. Nothing else has changed, so a board with 5.1 on it can stay as it is.
- **5.1:** the gripper checks the width of what it holds. It only reports done when the motor has reached its torque, the jaws stand still, and the pads met something between Smallest part and the new setting Largest part. The fingers bend a little under a full grip, so it works out where the pads first met the part instead of using where the jaws end up. In simulation that is within 0.01 in, and your phone shows it as the opening. Something too wide, such as a chip or a crooked part, is a fault before it squeezes hard. If your gripper already ran an older version, type Largest part in yourself. It stays off until you do.
- **5.0:** the push button on a vise drive clamps and unclamps, and does nothing else. See [The button](#the-button). And there is a switch for a vise drive out of a 3D printer, `PRINTED_DRIVE` in `drive.ino`: 6 ft-lb at most, slow, and never harder than 10 ft-lb. The radio messages have changed, so load it on every board. Two things that came out of the tests: a short press was missed when the drive was asleep, and the page only showed that a battery was out after the next move. Both are mended.
- **4.0:** every radio message is signed and counted, and the camera box is new. **Don't use an older version.** Up to 3.4 a receiver took any message that looked right, also one from a stranger. In simulation a made-up order opened a clamped vise. If you have loaded 3.4 or older on any board, replace it on all of them.
- **3.4:** six fixes for the vise drives. The first five came out of simulation.
  - A sensor pin that trips closer to the part than expected could make Learn part time out, or a light clamp come out much too tight. Now the jaw backs off, meets the part again slowly and remembers the distance.
  - After you turned the torque down with a part clamped, Open could get stuck. Now it pulls harder if the screw doesn't come loose.
  - Learn part on a part that was already tight left it at the old torque. Now it loosens it first.
  - A clamp under 30 in-lb could stop with a fault because the joint starts slowly. It doesn't anymore.
  - One false reading from the sensor, from motor noise for example, could make a light clamp fail. Now it takes three in a row.
  - The phone page counted 0.100 in of jaw travel a turn. The DX6's screw, Kurt part DX6-5, is 1"-8, so it's 0.125 in. The openings on the page are right now, and Opens by starts at 0.25 in.
- **3.3:** a 9 V cell keeps the controller on while the battery is out, and the page says so. The gripper got its Finger tooth setting.
- **3.2:** it won't compile until you pick your own key and password.

## Load it

1. Install the Arduino IDE. In Boards Manager install "esp32 by Espressif Systems", version 3.
2. Open `config.h`. Pick your own `CELL_KEY` (exactly 16 characters) and `PHONE_PASS`. All the Arduino folders need the same `config.h`.
3. Open `drive/drive.ino`. Set `THIS_UNIT` near the top to `VISE1`, `VISE2` or `GRIPPER`. Below it, choose `PRINTED_DRIVE`: 0 for a machined drive or the gripper, 1 for the [3D printed vise drive](../print/8_vise_drive_for_a_10_inch_printer), 2 for one printed in PLA. It won't compile until you do. With 0, a printed drive can break its own hub and housing. For the vise with the drive inside it, leave `PRINTED_DRIVE` at 0 and take the `//` off `BUILT_IN_VISE` too. Board: M5Atom (some versions call it M5Stack-ATOM). Plug in the USB cable and press Upload. Do this before the board goes into the housing, because the USB plug doesn't fit in there. Never have the USB cable and the battery connected at the same time.
4. Open `relay_box/relay_box.ino`. Set `UNITS_IN_USE` to what you have built. Board: ESP32S3 Dev Module, "USB CDC On Boot" enabled, flash size 16 MB. Upload.

## Bench test, with no vise and no machine

You need one joint, one swap pack with its battery plug, a 9 V cell, one drive board, the power switch, the converter and the relay box. The torque test in step 5 also needs the hub, part B3, with its screws and dowels. It is the only part you have to make first.

| From | To |
|---|---|
| battery plug +, through the 15 A fuse | power switch VIN, and the converter's input through a 1N5819, band toward the converter |
| battery plug - | power switch GND, the converter's ground, and the 9 V cell's - |
| 9 V cell + | the converter's input through a 1N4001, band toward the converter |
| power switch VOUT and GND | the joint's red and black |
| joint CAN H and CAN L | H and L on the CAN base, with a 120 ohm resistor across them |
| Grove plug red and black | the converter's 5 V output and ground |
| Grove plug yellow | CTRL on the power switch, through 1k |
| Grove plug white | the converter's input, after both diodes, through 100k, and ground through 10k and 100 nF. The push button connects this wire to ground |
| pin G33 on the CAN base | one wire of the clamp sensor, and 3V3 through 3.3k. The sensor's other wire goes to ground. Vises only |

Clamp the joint down firmly. Keep hands and sleeves away from the hub whenever it has power.

With the joint unplugged, load the program, then open the Serial Monitor at 115200 baud. The controller needs 5 V to talk, so use the USB cable with the battery off for this first look. After that, use the phone page through the relay box while it runs on the battery.

1. **Battery reading.** It should match a meter within 0.3 V. If not, change `BATTERY_TRIM` in `drive.ino`.
2. **Clamp sensor.** Press the pin with a finger. The page has to change from "is off" to "feels a part". To test without a sensor, set "Clamp sensor" to 0, and set it back to 1 before real parts.
3. **Direction.** Press Nudge in. Looking at the back of the joint, the hub should turn clockwise. If it turns the other way, set Closing direction to -1.
4. **Stop.** Press Learn part with nothing in the hub, then pull the CAN plug while it turns. It has to stop at once. If it doesn't, go no further and open an issue.
5. **Torque.** Put a short piece of 3/4 in hex bar in the hub with a torque wrench on it, and the wrench handle against something solid. Never hold it by hand. Set Clamp sensor to 0 for this test.
   - Set 10 ft-lb, press Learn part, and write down what the wrench says and what the page says. Do it again at 25 ft-lb.
   - Torque correction = (wrench at 25 - wrench at 10) / (page at 25 - page at 10)
   - Drag in the joint, in Nm = 1.356 x (page at 10 - wrench at 10 / correction)
   - Type both in and check once more at 15 ft-lb.
   - For light clamps check again at 40 in-lb with an inch-pound wrench. The drag number matters most down there. Adjust it until the wrench agrees.
6. **Battery swap.** With the joint at rest, pull the battery plug. The controller has to stay on, and the page has to say "Battery out, running on the 9 V backup". Press Open: it must refuse. Plug the pack back in and press Open again: it has to open.
7. **Power cut.** Nudge it, wait 5 seconds, unplug the pack and the 9 V cell and put them back, then press Open. If it says every time that it doesn't know where the jaws are, something is wrong.
8. **Button.** Nothing in the hub, Manual switch on. Press the button on the drive: the hub turns. Press it again: it has to turn round at once and go back. Turn the Manual switch off and press it once more: nothing may move.
9. **Range.** Put the controller inside a closed metal box with a 1.1 in hole, at the distance it will have in the machine. The phone page should still call the signal good or fair.

## The button

One press clamps, the next unclamps. That is all it does.

- **While the jaws close**, a press sends them back at once. If they have stopped on something that isn't the part, it opens them. Both always work, whoever had them close. If it was the Haas, it gets no finish signal and stays stopped, and the page says why. While they open, more presses change nothing.
- **With a relay box or a camera box in reach**, everything else needs the Manual switch. The box is the only one that can know a program is running, and nothing may open a clamped vise in the middle of a cut. If the box goes off, the button still clamps, but it doesn't unclamp until the box is back.
- **A drive that has heard no box since it got power** works by itself. It then clamps a part of any size within an inch of travel. It can't know whether the machine is cutting, so take its battery pack out before you cut. The screw stays tight without it.
- **If the button sticks, its wires touch, or the wire that reads the battery breaks**, it looks as if somebody held the button down. That starts nothing. After five seconds the drive says its battery is out, and won't move until it is mended.

The gripper has no button.

### On the vise with the drive inside it

With `BUILT_IN_VISE 1` the button works differently, because that vise's clamp sensor feels any pull on the screw, so it can't tell a finger from a part.

- **Hold it in to clamp.** The jaws close only while it is in. Let go before the part is tight and they go back out. A short press does nothing.
- **One press unclamps.** So does a press while the Haas or the phone page is closing the jaws.
- **The light in the button** is on when a part is clamped and the sensor feels it. It blinks on a fault. Dark means not clamped, or nobody knows, so don't cut.
- **The button has its own wire,** to G25. If that wire breaks, or the button is stuck in when the power comes on, nothing moves. If the wire gets pinched to ground later on, it looks like somebody holding the button in.
- **The phone page and the Haas** still close the jaws by themselves. Keep hands out when either is in charge.

| From | To |
|---|---|
| G25 | the push button, and 3V3 through 10k. The button's other side goes to ground |
| G23 | the light in the button, on when G23 is high |
| G33 | the clamp switch behind the screw's thrust plate, wired as above |
| Grove plug white | battery reading only, as above without the push button |

It starts with Closing direction -1, Opens by 0.15 in and 10 ft-lb. It takes 25 ft-lb at most and opens with 33 ft-lb at most. **For the gripper programs set Opens by to 0.25 in,** because the gripper needs that room.

## The clamp sensor

Before a clamp the sensor must be off, and after a clamp it must be on. Anything else is a fault, and the Haas gets no finish signal. While the vise is clamped the drive looks at it about twice a second. If it lets go, the "vise is clamped" relay opens and the box beeps. The sensor says the jaw is touching a part. The torque setting says how hard. You need both.

## The gripper

Same board, same program, with `THIS_UNIT` set to `GRIPPER`.

1. With nothing in the jaws, press Find zero. The jaws close until both nuts meet the stop ring, then park. Do this once, and again whenever the page says it doesn't know where the jaws are.
2. Put both fingers on the same tooth and type its number, 0 to 28, into "Finger tooth". That sets "Fully closed": 3.563 in on tooth 0, 1/8 in less for each tooth in. The other widths on the page depend on it, so set them after it.
3. Opens to: the part's width plus about 0.4 in. Smallest part: the width minus about 0.15 in. Largest part: the width plus about 0.15 in.
4. Grip a blank you have measured and compare it with the opening on your phone. If they differ by more than about 0.02 in, look at the finger tooth first, then press Find zero again.
5. A grip of 106 lb a side is worked out, not measured. Check it once between the jaws with a small load cell or a spring scale, and correct it with Torque correction.

It stays shut without power. It only lets go when the Haas or the phone page tells it to.

## The relay box

Run each pair of wires from the Haas relay's NO and COM screws to an input and DGND on the box. Leave the box's own COM screw empty.

| On the box | Meaning |
|---|---|
| Input 1 | go, from the M21 relay (plug TB3-A, screws 1 and 2 at the Haas) |
| Input 2 | from the M22 relay (plug TB3-A, screws 4 and 5) |
| Input 3 | from the M25 relay (plug TB2, screws 1 and 2) |
| Input 6 | OK to open. Not used unless you turn it on in `relay_box.ino` |
| Input 7 | Manual switch. The phone page and the buttons on the drives can only move things while this is on |
| Relay 1 | finish signal to the Haas (M-FIN). It is a bare contact. Put no voltage on M-FIN |
| Relays 2 and 3 | vise 1 is clamped, vise 2 is clamped |
| Relay 4 | the gripper holds a part |
| Relay 5 | fault |
| Relay 6 | battery low, or something stopped answering |

On your phone, join the box's Wi-Fi and open `http://192.168.4.1`.

## The radio

The boxes, the drives and the gripper talk over ESP-NOW, the radio built into the boards. Each message ends with a signature that only somebody with your `CELL_KEY` can make (HMAC-SHA-256, `sign.h`), and with a count that only goes up. So a made-up message is ignored, and so is a real one that was recorded and sent again. A lost or repeated message can't clamp twice or report the wrong vise. `cell_link.h` has the details.

What a signature can't stop is jamming. Without radio a vise finishes nothing new, stays as it is, and the Haas stays stopped.

## The camera box

A first draft of a box that needs no wire to the Haas, only power. The Haas shows a QR code for each order (`M130`) and stops (`M00`). The box reads the code, sends the order by radio, waits for the vise or the gripper to report, and a small finger presses CYCLE START. The programs for the Haas are in [`gcode/camera_box`](../gcode/camera_box).

- **The computer only passes on what the camera reads.** The radio board checks the signature of every code and decides. It is the only one that knows `CELL_KEY`.
- **No network.** The setup script switches off Wi-Fi and Bluetooth, and no service listens on a network. The USB port takes sticks only.
- **When something is missing nothing happens.** No code, no light, no answer from a vise: the finger stays out and the Haas stays stopped.

| On the ATOM | Goes to |
|---|---|
| USB | the Raspberry Pi |
| Grove socket (G26 data, G32 clock) | color sensor that looks at the light on top of the Haas. Its own lamp has to be off or covered |
| G33 | signal wire of the finger's servo, a DYNAMIXEL XL330-M288-T, through a 3.3 to 5 V level shifter. Set the servo to 57,600 baud and number 1 |
| G23 | VISE STOP, normally closed, to ground |

Setting it up:

1. Load `camera_box.ino` on the ATOM: `UNITS_IN_USE` near the top, and the same `config.h` as in the drives.
2. Set up the Raspberry Pi with `camera_pi/install.sh`. The steps are at the top of that file. **It has not run on a real one yet.**
3. On the touchscreen, under Set up: show the finger where out and in are, let it learn how the light flashes, and check that it reads the code.
4. Under USB, write the pictures and programs for the Haas on a stick. The pictures are signed with your key, so every cell has its own.

Before you build any of it, try a cheap camera with [`camera_test`](camera_test/README.txt). It shows whether the codes can be read off your control and how its light flashes.

## Orders from the Haas

| Macro option | No macros | Order |
|---|---|---|
| `G65 P4326 C0.` | `M98 P4340` | wiring test. Nothing moves, and the Haas goes on after about a second |
| `G65 P4326 C1.` | `M98 P4341` | vise 1, clamp |
| `G65 P4326 C2.` | `M98 P4342` | vise 1, open |
| `G65 P4326 C3.` | `M98 P4343` | vise 2, clamp |
| `G65 P4326 C4.` | `M98 P4344` | vise 2, open |
| `G65 P4326 C5.` | `M98 P4345` | gripper, grip |
| `G65 P4326 C6.` | `M98 P4346` | gripper, let go |
| `G65 P4326 C7.` | `M98 P4347` | gripper, close for the carousel |

Run the wiring test first. If the Haas waits instead, the phone page says which wire to look at.

## Tests on a PC

```
sh test/run.sh          needs g++, takes about ten minutes
sh test/run.sh long     many more random moves
sh test/serve.sh        the phone page with simulated vises behind it, at http://127.0.0.1:8123
python3 camera_pi/test_pi.py            the computer of the camera box. Needs OpenCV, Pillow and ffmpeg too
python3 camera_pi/test_pi.py --serve    its touchscreen with a simulated cell behind it, at http://127.0.0.1:8000
```

What they cover: 130 checks of everyday cycles and of the button on the drives, 30 more of the vise with the drive inside it, 96 tries with broken, swapped or shorted wires, 1,734 stops at every moment of the start of a move, and random moves with RESETs, lost radio, power cuts, joint errors and presses of the button thrown in. The rule they hold it to is that the box never reports "clamped" when the simulated vise is loose or empty, or "holding" when the simulated gripper isn't. The longest run so far was 228,000 random moves without breaking it. Simulated clamps from 20 in-lb to 25 ft-lb land within about 7 in-lb of the setting, with the sensor pin tripping anywhere from 0.01 to 0.04 in before the jaw meets the part.

The camera box: 74,000 orders at a simulated Haas, with RESETs, blocked views and late pictures thrown in. The finger never pressed CYCLE START before an order was done, and never pressed it for the wrong order. In 21 of 75,000 presses somebody hit RESET less than a sixth of a second before. Then a press can start the program again, and it stops at its first M00 before anything moves. Strangers on the radio: 13 kinds of attack, none got through.
