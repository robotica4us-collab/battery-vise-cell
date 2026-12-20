# Build list

Everything to buy comes to about **$2,141**, without the metal, without the Haas kits and without the mill. Prices were looked up on December 19, 2026. Most are estimates, and the ones with a shop name or link are what that shop listed that day. Nothing here has been ordered or tried yet.

| For | Total |
|---|---:|
| Vise drives (two of them) | $1,042.22 |
| Charging and setup | $110.79 |
| Gripper | $478.14 |
| Relay box and Haas | $84.99 |
| Trays and fan | $424.99 |

Rows marked **first** are one of each for the [bench test](../firmware/README.md#bench-test-with-no-vise-and-no-machine) of a single vise drive, about $544.10. Buy those, run the test, and order the rest once it passes.

The parts to cut are in [parts-and-stock.md](parts-and-stock.md).

## Vise drives (two of them)

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Robot joint **(first)** | 2 | $265.00 | DAMIAO DM-J6248P-2EC, 24 V, 48:1, 97 Nm peak | [Robotics Center](https://www.roboticscenter.ai/store/product/damiao-dm-j6248p-2ec) | Motor, gearbox, driver, encoders and output bearing in one unit. Comes with a short power and CAN lead. |
| Radio controller **(first)** | 2 | $12.00 | M5Stack ATOM Lite | estimate | Load the program before it goes into the housing. |
| CAN base **(first)** | 2 | $7.50 | M5Stack Atomic CAN Base, A103 | [M5Stack](https://shop.m5stack.com/products/atomic-canbus-base-ca-is3050g) | The controller plugs into it. Put a 120 ohm resistor across its two CAN screws. |
| 5 V converter **(first)** | 2 | $12.00 | Step-down board, 36 V input, 5 V at 1 A or more, about 18 x 18 mm | estimate | Runs the controller from the battery. |
| Power switch **(first)** | 2 | $8.95 | Pololu 2813, up to 40 V and about 16 A, 0.8 x 1.0 in | [Pololu](https://www.pololu.com/product/2813) | Shuts the joint off between clamps. |
| Battery pack **(first)** | 2 | $68.79 | 6S 18650 pack, 22.2 V, 3 Ah, XT60. The bay takes up to 72 x 60 x 40 mm | [Auline at RaceDayQuads](https://www.racedayquads.com/products/auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60) | Check its size before you order. The shop does not list one. |
| Battery protection **(first)** | 2 | $15.00 | 6S Li-ion board with balancing, 20 A or more, up to 64 x 38 x 5 mm | estimate | Sits between the pack and the cover. |
| Clamp sensor switch **(first)** | 2 | $6.87 | Omron D2HW-BR203M, sealed, with leads | DigiKey | A spring pin in the moving jaw presses it when the jaw is on a part. |
| Clamp sensor small parts | 2 | $12.00 | Spring 3/8 in across and 0.35 in long, about 100 lb/in. O-ring 6 x 1 mm. Cable gland M12 x 1.5. 14 in of 2-wire cable | estimate | The spring sets the trip force, about 10 lb. |
| Small electrical parts **(first)** | 2 | $8.00 | 15 A fuse, Grove cable, 100 nF capacitor, resistors: 120 ohm, 1k, 3.3k, 10k, 100k | estimate | One set for each drive. |
| Button and vent | 2 | $22.00 | Sealed M12 push button, M12 breather | estimate |  |
| Power port | 2 | $35.00 | Rosenberger MagCode 24 V port, M2S112-3XX, 28 mm hole | estimate, [one shop](https://nakatanenga.de/en/magcode-powersystem-and-powersystem-pro-plugs/MAG-PS24V-PORT) | Contacts stay dead until the clip is on. |
| Shaft seal | 2 | $8.00 | FKM, 40 x 52 x 7 mm | estimate | Spring side faces the vise. |
| Cover seal | 2 | $3.00 | O-ring, 160 x 2 mm | estimate | Or 510 mm of 2 mm cord, glued. |
| Side clamp screws | 4 | $6.00 | M8 x 14 set screw with a 16 mm swivel pad | estimate | Two for each drive. About 5 Nm is enough. |
| Screws, washers, dowels | 2 | $15.00 | See Hardware below | estimate |  |
| Wire and plugs **(first)** | 2 | $10.00 | XT60, 7-pin balance plug, silicone wire from 16 to 28 AWG | estimate | Lengths are in Wires below. |

## Charging and setup

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Charger **(first)** | 1 | $30.00 | 25.2 V, 3 A or less, for 6S Li-ion | estimate | One does everything. Don't use a bigger one: 3 A is the recommended charge rate for this pack. |
| Power clip | 1 | $35.00 | Rosenberger MagCode 24 V clip, M2K212-1AE | estimate | Charges the vise drives, by hand or from a robot. Only IP42 while connected, so dock with the coolant off. |
| Charger cord for the gripper | 1 | $15.79 | M8, 3 pins, male, 2 m with bare wires. Murrelektronik 7000-08001-2100200 | [Zoro](https://www.zoro.com/murrelektronik-cordset-pvc-cable-jacket-2-m-l-cable-7000-08001-2100200/i/G811207367/) | Put the same plug on this cord and on the clip, so both fit the charger. |
| Joint setup adapter **(first)** | 1 | $30.00 | DAMIAO USB to CAN adapter | estimate | Sets each joint's address and torque limit from a PC. |

## Gripper

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Robot joint, small | 1 | $120.00 | DAMIAO DM-J4310-2EC, 24 V version | Foxtech | Shops list it from $116 to $125. |
| End mill holder | 1 | $30.91 | CAT40, 3/4 in bore, 2.63 in gage length. Grizzly H8386 | Grizzly | Plus your usual pull stud. Up to 3 in gage length keeps the tool under 13 in. |
| Left and right screw | 1 | $39.99 | T8, 2 mm lead, left hand on one side, 200 mm long, with 2 brass nuts | VXB | Cut out the plain middle and join the halves with a 4 mm spigot. Or turn the whole screw, part G11. |
| Gears | 1 | $35.00 | Module 1, 48 and 33 teeth, 6 mm wide, one of each | estimate | Stock gears are wider, so face them down. |
| Rails and blocks | 1 | $60.00 | 2 MGN12 rails cut to 99 mm, 4 MGN12C blocks | estimate |  |
| Thrust bearings | 2 | $4.00 | AXK1024 with two 1 mm washers, 10 x 24 x 4 mm together | estimate | They let the part swing between the pads. |
| Ball plungers | 2 | $3.00 | M4, about 8 mm long | estimate | They click the pads into place every half turn. |
| Shoulder screws and springs | 1 | $16.00 | 4 shoulder screws 6 x 12 mm, 4 springs 7 mm across and about 16 mm long | estimate | They let the body rise a quarter inch. |
| Radio controller | 1 | $12.00 | M5Stack ATOM Lite | estimate | Same program as the vises. One line in it says GRIPPER. |
| CAN base | 1 | $7.50 | M5Stack Atomic CAN Base, A103 | [M5Stack](https://shop.m5stack.com/products/atomic-canbus-base-ca-is3050g) |  |
| 5 V converter | 1 | $12.00 | Step-down board, 36 V input, 5 V at 1 A or more, about 18 x 18 mm | estimate |  |
| Power switch | 1 | $8.95 | Pololu 2813 | [Pololu](https://www.pololu.com/product/2813) |  |
| Battery pack | 1 | $68.79 | Same 6S pack as the vises. This bay takes up to 71 x 57 x 38 mm | [Auline at RaceDayQuads](https://www.racedayquads.com/products/auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60) | Measure the pack before you cut the body. |
| Battery protection | 1 | $15.00 | 6S Li-ion board with balancing, 20 A or more, up to 64 x 38 x 4.5 mm | estimate |  |
| Charging socket | 1 | $17.00 | M8, 3 pins, female, front mounting with an M8 x 0.5 thread, and a cap. Phoenix Contact 1500350 | estimate | Rated 4 A. Screws into the top of the body. |
| Small electrical parts | 1 | $8.00 | Same set as a vise drive, without the 3.3k | estimate |  |
| Screws | 1 | $5.00 | See Hardware below | estimate |  |
| Wire and plugs | 1 | $8.00 | XT60, 7-pin balance plug, silicone wire from 16 to 26 AWG | estimate |  |

## Relay box and Haas

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Machine relay box **(first)** | 1 | $49.99 | Waveshare ESP32-S3-POE-ETH-8DI-8RO, 8 inputs, 8 relays | [Waveshare](https://www.waveshare.com/esp32-s3-eth-8di-8ro.htm?sku=30838) | Takes the orders from the Haas, passes them on by radio and gives the finish signal back. The phone page comes from it too. |
| Power for the box **(first)** | 1 | $12.00 | USB-C phone charger, or 7 to 36 V DC | estimate | Not from the Haas. |
| Manual switch **(first)** | 1 | $8.00 | Small on-off switch | estimate | The phone page can only move things while it is on. |
| Cable to the box | 1 | $15.00 | Shielded, 4 wires, 22 AWG, about 15 ft, with a cable gland | estimate | For M22 and M25. |
| User relay kit | 1 |  | Haas 93-2889 | ask Haas | Relays and green plugs for the I/O board. Only if yours are missing. Not in the total. |
| M-FIN connector | 1 |  | Haas 93-MFININ | ask Haas | Only if there is no round 4-pin plug on the side of the cabinet. Not in the total. |
| M-FIN cable | 1 |  | Haas part CNC, 15 ft, or CNC30, 30 ft | ask Haas | From that plug to the relay box. Not in the total. |

## Trays and fan

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Chip fan | 1 | $242.99 | Garant, 260 mm, 20 mm shank. Or Lang Clean-Tec 260, item 34260, 3/4 in shank | Zoro | The price is for the Garant. |
| Holder for the fan | 1 | $31.00 | CAT40, to suit the fan's shank | estimate | If you don't have one free. |
| Table screws and T-nuts | 1 | $40.00 | See Hardware below | estimate |  |
| Tray screws | 1 | $15.00 | See Hardware below | estimate |  |
| Steel rod, 8 mm | 1 | $40.00 | 17 ft in all, for 44 rods of 4.29 in | estimate |  |
| Flip station parts | 1 | $12.00 | 2 bronze bushings 10 x 12 x 10 mm, 4 mm roll pin, torsion spring of 1 mm wire, rubber stop 12 x 20 mm | estimate |  |
| Filament for the caps | 2 | $22.00 | 1 kg of ABS, ASA or PETG | estimate | 8 caps of about 160 g. |

## The vise drive's joint, where everything bolts on

Read off the [maker's drawing](https://rcdrone.top/products/damiao-dm-j6248p-2ec-motor). Angles aren't labeled there, so check them on the part.

| Feature | Size | Deep, mm | Circle, mm | Where |
|---|---|---:|---:|---|
| Housing screws | 8 x M4 | 6 | 68 | Every 45°, starting 22.5° off the dowels |
| Housing dowels | 4 x 4 mm, plus 0.02 to 0.04 | 6 | 68 | Every 90° |
| Hub screws | 6 x M4 | 7 | 25 | Every 60° |
| Hub dowels | 3 x 4 mm, plus 0.02 to 0.04 | 7 | 24 | Every 120°, 30° off the screws |
| Rear screws | 6 x M3 | 4 | 68 | Every 60° |
| Nose | 61 mm diameter, 20 mm long |  |  | Goes in the housing bore. The output stands 1.75 mm past it |
| Body | 76 mm diameter, 62.5 mm long |  |  | Sits 1.2 mm below the table top, so the front of the vise has to be flush with or past the table edge |
| Rear section | 57 mm diameter, 10 mm long |  |  | Power and CAN plugs come out the side here |
| Torque | 30 Nm rated, 97 Nm peak |  |  | 22 and 71 ft-lb. 25 ft-lb on the vise is about 35% of peak |
| Speed | 40 rpm rated, 60 rpm no load |  |  | About 6 seconds from order to clamped, in simulation |
| Supply | 24 V, 16 A peak |  |  | Needs at least 15 V |

## Hardware

### Vise drives

| Size | Qty | Where | Notes |
|---|---:|---|---|
| M4 x 30 cap head | 16 | Housing to joint | Don't go longer. The joint's holes are 6 mm deep and these use 5. |
| Bonded sealing washer, 4.5 x 7 x 1 mm | 16 | Under those M4 heads | Keeps coolant out of the screw holes. |
| Dowel 4 x 12 mm | 4 | Housing to joint | 68 mm circle, 180° apart. |
| M4 x 10 cap head | 12 | Hub to joint | Threadlocker. The joint's holes are 7 mm deep. |
| Dowel 4 x 10 mm | 6 | Hub to joint | 24 mm circle. These carry the torque. |
| M4 x 16 flat head | 12 | Cover to housing |  |
| M6 x 20 cap head | 12 | Arms to housing |  |
| M6 x 8 set screw | 4 | Height screws | Rest on the vise bed. |
| M3 x 6 flat head | 4 | Sensor cover to jaw |  |
| M4 x 12 set screw | 2 | Clip in its holder | Only for charging from a robot. |
| M6 cap head | 4 | Clip holder to robot | Length to suit your robot flange. |

### Gripper

| Size | Qty | Where | Notes |
|---|---:|---|---|
| M3 x 10 flat head | 14 | 6 body to joint, 8 slides to rail blocks |  |
| M3 x 10 cap head | 16 | 8 rails to body, 8 slides to rail blocks |  |
| M3 x 14 flat head | 2 | Nut blocks to slides |  |
| M3 x 16 flat head | 3 | Big gear and its hub to the joint | Countersink the gear. Shorten the screws if they bottom out in the joint. |
| Dowel 2 x 6 mm | 1 | Small gear on the end of the screw | Drill it half in the gear, half in the shaft, along the shaft. Add retaining compound. |
| M2.5 x 8 button head | 4 | Gear cover |  |
| M2.5 x 8 flat head | 6 | Clear cover | Thin bead of silicone under the cover. |
| M5 x 12 flat head | 4 | Fingers to slides |  |
| M4 x 8 flat head | 2 | Pad washers | Threadlocker. |

### Trays and fan

| Size | Qty | Where | Notes |
|---|---:|---|---|
| 3/8-16 x 3/4 cap head | 12 | Runners to the table |  |
| 3/8-16 x 1 cap head | 4 | Flip base to the table |  |
| T-nut, 3/8-16, for 5/8 in slots | 16 | Under those 16 screws | Measure your slots before you order. |
| M6 x 16 cap head | 4 | End stops to runners |  |
| M4 x 10 flat head | 76 | Rods and bars, from under the trays | 44 for the rods, 32 for the bars. |
| M5 x 12 cap head | 4 | Tray handles, from inside the tray |  |
| M5 x 8 button head | 6 | Splash walls to end stops |  |

## Wires

Lengths have an inch or more to spare.

### Vise drives, two sets

| From | To | AWG | Color | Cut to, in | Notes |
|---|---|---|---|---:|---|
| Battery board P+ | Switch VIN | 16 | Red | 2 | 15 A fuse in the middle. |
| Battery board P- | Switch GND | 16 | Black | 2 |  |
| Switch VOUT | Joint plug, + | 16 | Red | 2 |  |
| Switch GND | Joint plug, - | 16 | Black | 2 |  |
| Switch VIN | Power port, + | 18 | Red | 10 | Runs behind the joint. |
| Switch GND | Power port, - | 18 | Black | 12 | Runs behind the joint. |
| Joint plug, CAN H | CAN base, H | 26 | White | 11.5 | 120 ohm between H and L at the base. |
| Joint plug, CAN L | CAN base, L | 26 | Green | 12 |  |
| Switch CTRL | Grove plug, yellow | 26 | Yellow | 12.5 | 1k in the line. |
| Power port, + | Converter IN | 24 | Red | 3.5 |  |
| Power port, - | Converter GND | 24 | Black | 2.5 |  |
| Converter 5 V | Grove plug, red | 26 | Red | 4 |  |
| Converter GND | Grove plug, black | 26 | Black | 4 |  |
| Power port, + | Sense board | 28 | Red | 3 | 100k in the line. The sense board is a bit of perfboard. |
| Power port, - | Sense board, ground | 28 | Black | 2.5 | 10k and 100 nF go from the white wire to this ground. |
| Sense board | Grove plug, white | 26 | White | 3.5 | Reads the battery and the push button. |
| Push button | Sense board, white wire | 28 | Blue | 4 |  |
| Push button | Sense board, ground | 28 | Blue | 4 |  |
| Clamp sensor in the jaw | Gland in the top of the housing | 2 x 24 | Gray cable | 18 | Leave a loop for all the jaw travel you use. |
| Clamp sensor cable | Controller pin G33 | 28 | Brown | 3.5 | 3.3k from G33 up to 3V3. |
| Clamp sensor cable | Controller ground | 28 | Blue | 4 |  |

### Gripper

| From | To | AWG | Color | Cut to, in | Notes |
|---|---|---|---|---:|---|
| Battery board P+ | Switch VIN | 16 | Red | 4 | 15 A fuse in the middle. |
| Battery board P- | Switch GND | 16 | Black | 4 |  |
| Switch VOUT | Joint plug, + | 16 | Red | 2.5 |  |
| Switch GND | Joint plug, - | 16 | Black | 3 |  |
| Joint plug, CAN H | CAN base, H | 26 | White | 3 | 120 ohm between H and L at the base. |
| Joint plug, CAN L | CAN base, L | 26 | Green | 3.5 |  |
| Switch CTRL | Grove plug, yellow | 26 | Yellow | 3 | 1k in the line. |
| Switch VIN | Converter IN | 24 | Red | 4.5 |  |
| Switch GND | Converter GND | 24 | Black | 3 |  |
| Converter 5 V | Grove plug, red | 26 | Red | 3 |  |
| Converter GND | Grove plug, black | 26 | Black | 3 |  |
| Switch VIN | Grove plug, white | 28 | White | 4 | 100k in the line. 10k and 100 nF from the plug end to ground. Reads the battery. |
| Charging socket, pin 1 | Battery board P+ | 24 | Brown | 3 | The socket comes with its wires. On the charger cord, brown is + too. |
| Charging socket, pin 3 | Battery board P- | 24 | Blue | 3 | On the charger cord, blue is - too. |

## Haas to relay box

**Main breaker off and locked, and the voltage light on the vector drive fully out, before you reach into the cabinet.** The steps and the drawing are in the [manual](manual.md#1-wire-the-relay-box).

| At the Haas | At the relay box | Carries | What it does |
|---|---|---|---|
| M-FIN plug, pin 1 | Relay 1, NO | Finish signal | Closes when the move is done. The Haas waits for it. |
| M-FIN plug, pin 2 | Relay 1, COM | Finish signal, ground | A bare contact. Never put a voltage on pins 1 and 2. |
| M-FIN plug, pin 3 | Input 1 | M21 | Go. Stays on until the finish signal comes. |
| M-FIN plug, pin 4 | DGND | M21 common |  |
| Green plug TB3-A, screw 4 | Input 2 | M22 | Order number, a pulse for every 0. |
| Green plug TB3-A, screw 5 | DGND | M22 common |  |
| Green plug TB2, screw 1 | Input 3 | M25 | Order number, a pulse for every 1. |
| Green plug TB2, screw 2 | DGND | M25 common |  |
| nothing | Input 7 and DGND | Manual switch | The phone page can move things only while it is on. |

Relays 2 to 6 are spare outputs: vise 1 clamped, vise 2 clamped, gripper holds a part, fault, and battery low or a unit that stopped answering.
