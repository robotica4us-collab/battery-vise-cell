# Build list

Everything to buy comes to about **$2,548**, without the metal, without the Haas kits and without the mill. Prices were looked up on December 19 to 22, 2026, without tax or shipping. Every row links to a shop. Where it also says estimate, the price is my guess, because the shop didn’t list one for that exact part. Nothing here has been ordered or tried yet.

| For | Total |
|---|---:|
| Vise drives (two of them) | $1,171.04 |
| Charging and setup | $193.98 |
| Gripper | $615.30 |
| Relay box and Haas | $81.73 |
| Trays and fan | $485.97 |

Rows marked **first** are one of each for the [bench test](../firmware/README.md#bench-test-with-no-vise-and-no-machine) of a single vise drive, about $561.78. Buy those, make one hub (part B3), run the test, and order the rest once it passes.

The parts to cut are in [parts-and-stock.md](parts-and-stock.md).

## Vise drives (two of them)

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Robot joint **(first)** | 2 | $265.00 | DAMIAO DM-J6248P-2EC, 24 V, 48:1, 97 Nm peak | [Torque Micro](https://torquemicro.com/products/damiao-dm-j6248p-2ec-motor), [Foxtech, $267](https://store.foxtech.com/dm-j6248p-2ec-mit-driven-brushless-servo-joint-motor-for-robotic-arms/) | Motor, gearbox, driver, encoders and output bearing in one unit. Comes with a short power and CAN lead. Compare prices: on December 22 another shop, Robotics Center, asked $520 for it. |
| Radio controller **(first)** | 2 | $7.50 | M5Stack ATOM Lite, C008 | [M5Stack](https://shop.m5stack.com/products/atom-lite-esp32-development-kit) | Load the program before it goes into the housing. |
| CAN base **(first)** | 2 | $7.50 | M5Stack Atomic CAN Base, A103 | [M5Stack](https://shop.m5stack.com/products/atomic-canbus-base-ca-is3050g) | The controller plugs into it. Put a 120 ohm resistor across its two CAN screws. |
| 5 V converter **(first)** | 2 | $13.95 | Pololu 2831, 36 V input, 5 V at 1 A, 0.5 x 0.7 in | [Pololu](https://www.pololu.com/product/2831) | Runs the controller from the battery. Out of stock on Dec 20, but Pololu takes back orders. No. 2858, 2.5 A, fits too and costs $26.95. |
| Power switch **(first)** | 2 | $8.95 | Pololu 2813, up to 40 V and about 16 A, 0.8 x 1.0 in | [Pololu](https://www.pololu.com/product/2813) | Shuts the joint off between clamps. |
| Battery pack **(first)** | 2 | $92.99 | Auline 6S 18650 pack, 22.2 V, 3 Ah, XT60 | [RaceDayQuads](https://www.racedayquads.com/products/auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60) | Every pack gets its own protection board, taped to its big face, with the XT60 on the board’s output. With the board on it has to fit 70 x 58 x 46 mm, tape and all. The shop doesn’t list the size. Put a pull strap on its plug: one cable tie tight round the body, and a second one under it as a loop. Two layers of tape on the end that goes in first keep the wrap off the metal. |
| Battery protection **(first)** | 2 | $15.00 | 6S Li-ion board with balancing, 20 A or more | [Walmart](https://www.walmart.com/ip/6S-20A-BMS-22-2V-Lithium-Battery-Protection-Board-Balanced-25-2V-18650-Protection-Board/17786862253), estimate | One on every pack, the spare too. On the pack’s big face it can be up to 66 x 52 mm and 6 mm thick. I could not confirm the size of this one. |
| Battery plug **(first)** | 2 | $3.40 | Amass XT60E-M, panel mount, 2 x M2.5 | [AndyMark](https://www.andymark.com/products/xt60-panel-mount-m) | The only fixed part in the bay. Check its screw spacing, about 20.4 mm, before you drill the housing. AndyMark’s stock was unclear on Dec 20. |
| 9 V backup cell **(first)** | 2 | $18.19 | Energizer Ultimate Lithium 9 V, L522BP | [Zoro](https://zoro.com/energizer-ultimate-lithium-9v-lithium-battery-9v-dc-l522bp/i/G5233886) | Runs the controller while the pack is out. Any 9 V works. An alkaline one costs about $5 but can leak, so change it every year. |
| 9 V snap **(first)** | 2 | $1.00 | Keystone 233 snap with 6 in leads | [DigiKey](https://www.digikey.com/en/products/detail/keystone-electronics/233/68726), estimate | The cell stands beside the pack and a foam block on the cover holds it, so it needs no clip. |
| Clamp sensor switch **(first)** | 2 | $6.87 | Omron D2HW-BR203M, sealed, with leads | [DigiKey](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/D2HW-BR203M/1811864) | A spring pin in the moving jaw presses it when the jaw is on a part. |
| Clamp sensor small parts | 2 | $18.00 | Spring 0.36 in across, 0.5 in long, 39 lb/in, McMaster 9657K275. O-ring 6 x 1 mm. Cable gland M12 x 1.5. 14 in of 2-wire cable | [Spring, McMaster](https://www.mcmaster.com/9657K275/), [O-ring, McMaster](https://www.mcmaster.com/products/o-rings/system-of-measurement~metric/id~6-mm/width~1-mm/), [Gland, McMaster](https://www.mcmaster.com/products/cord-grips/thread-size~m12-3/), [Cable, McMaster](https://www.mcmaster.com/products/security-cable/number-of-wires~2/), estimate | The spring sets the trip force, about 8 lb. It comes 12 to a pack. |
| Small electrical parts **(first)** | 2 | $8.50 | 15 A fuse, Grove cable, 100 nF capacitor, resistors: 120 ohm, 1k, 3.3k, 10k, 100k. Diodes 1N5819 and 1N4001 | [Fuse, DigiKey](https://www.digikey.com/en/products/detail/littelfuse-inc/0251015-MXL/776752), [Grove cable, M5Stack](https://shop.m5stack.com/products/4pin-buckled-grove-cable), [Capacitor, McMaster](https://www.mcmaster.com/products/circuit-board-capacitors/), [Resistors, McMaster](https://www.mcmaster.com/products/resistors/), [1N5819, DigiKey](https://www.digikey.com/en/products/detail/vishay-general-semiconductor-diodes-division/1N5819-E3-73/4764824), [1N4001, DigiKey](https://www.digikey.com/en/products/detail/diotec-semiconductor/1N4001/13164614), estimate | One set for each drive. Get the 50 cm Grove cables, two in a bag, and cut a plug off. The diodes go at the converter’s input, band toward the converter. |
| Button and vent | 2 | $25.20 | Sealed 12 mm push button, McMaster 8185K14. M12 breather, Amphenol VENT-PS1NBK-O8001 | [Button, McMaster](https://www.mcmaster.com/products/push-button-switches/panel-cutout-diameter~12-mm/), [Vent, DigiKey](https://www.digikey.com/en/products/detail/amphenol-ltw/VENT-PS1NBK-O8001/7898275), estimate | The cover is 8 mm thick there, with room 19 mm across and 21 mm deep behind it. Check the button against that before you order. |
| Power port | 2 | $34.00 | Rosenberger MagCode 24 V port, M2S112-3XX, 28 mm hole | [Mouser](https://www.mouser.com/c/connectors/power-connectors/dc-power-connectors/?m=Rosenberger), [Nakatanenga](https://nakatanenga.de/en/magcode-powersystem-and-powersystem-pro-plugs/MAG-PS24V-PORT), estimate | Contacts stay dead until the clip is on. |
| Shaft seal | 2 | $7.72 | McMaster 1199N324, 40 x 52 x 7 mm, Buna-N | [McMaster](https://www.mcmaster.com/1199N324/) | Spring side faces the vise. Buna-N is fine with water-based coolant. |
| Cover seal | 2 | $3.83 | O-ring, 125 x 2 mm, Buna-N | [Tameson](https://tameson.com/products/s276y-x10-nbr-o-ring-125-x-2mm-od-129mm-70-shore-a-10-pieces) | Ten in a pack for $7.66, so you get spares. Or 407 mm of 2 mm cord, glued. |
| Side clamp screws | 4 | $6.96 | M8 x 13 set screw with a ball tip, McMaster 93339A223 | [McMaster](https://www.mcmaster.com/93339A223/) | Two for each drive. Turn a brass pad for each, 16 mm across and 5 mm thick, with a drill point for the ball. About 5 Nm is enough. |
| Screws, washers, dowels | 2 | $18.00 | See Hardware below | estimate |  |
| Battery cover seal and pad | 2 | $6.00 | Buna-N O-ring, 80 x 2 mm. Closed-cell foam for inside the cover, 3 mm and 19 mm | [O-rings, McMaster](https://www.mcmaster.com/products/o-rings/system-of-measurement~metric/width~2-mm/), estimate | Or 260 mm of 2 mm O-ring cord, glued. |
| Wire and plugs **(first)** | 2 | $10.00 | XT60, 7-pin balance plug, silicone wire from 16 to 28 AWG | [XT60, RaceDayQuads](https://www.racedayquads.com/products/xt60-connector-1pc-choose-your-version), [Balance plugs, RaceDayQuads](https://www.racedayquads.com/products/6s-balance-lead-jst-xh-10pcs-6s1p-balance-connector-male-female-plug), [Silicone wire, McMaster](https://www.mcmaster.com/products/silicone-wire/), estimate | Lengths are in Wires below. |

## Charging and setup

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Charger **(first)** | 1 | $17.20 | SuPower 25.2 V, 2 A, for 6S Li-ion | [Battery Supports](https://www.batterysupports.com/Li-Ion-Li-Po-25-2V-22-2V-2A-6S-Wall-Socket-Battery-Charger-AC-DC-P-488-1) | One does everything: packs on the bench, the drives through their port, and the gripper. Don't use one over 3 A, that is the recommended charge rate for this pack. |
| Spare battery pack | 1 | $92.99 | One more of the same Auline pack | [RaceDayQuads](https://www.racedayquads.com/products/auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60) | Build it like the others, with its own board. It charges on the bench while the drives run. |
| Board for the spare | 1 | $15.00 | The same protection board | [Walmart](https://www.walmart.com/ip/6S-20A-BMS-22-2V-Lithium-Battery-Protection-Board-Balanced-25-2V-18650-Protection-Board/17786862253), estimate |  |
| Charger lead for the packs | 1 | $6.00 | An XT60 male on a short lead, with the charger’s plug on the other end | [XT60, RaceDayQuads](https://www.racedayquads.com/products/xt60-connector-1pc-choose-your-version), estimate | Charges a pack out of the drive. |
| Power clip | 1 | $28.00 | Rosenberger MagCode 24 V clip, M2K212-1AE | [Mouser](https://www.mouser.com/c/connectors/power-connectors/dc-power-connectors/?m=Rosenberger), [DigiKey](https://www.digikey.com/en/products/detail/rosenberger/M2K212-1AE/19477491), estimate | Charges the vise drives, by hand or from a robot. Only IP42 while connected, so dock with the coolant off. |
| Charger cord for the gripper | 1 | $15.79 | M8, 3 pins, male, 2 m with bare wires. Murrelektronik 7000-08001-2100200 | [Zoro](https://www.zoro.com/murrelektronik-cordset-pvc-cable-jacket-2-m-l-cable-7000-08001-2100200/i/G811207367/) | Put the same plug on this cord and on the clip, so both fit the charger. |
| Joint setup adapter **(first)** | 1 | $19.00 | DAMIAO USB to CAN adapter | [Foxtech](https://store.foxtech.com/can-debugger-usb-to-can-communication-debug-tool-for-mit-servo-motors/) | Sets each joint's address and torque limit from a PC. |

## Gripper

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Robot joint, small | 1 | $120.00 | DAMIAO DM-J4310-2EC V1.1, the 24 V version | [Foxtech](https://store.foxtech.com/dm-j4310-2ec-v1-1-mit-driven-brushless-servo-joint-motor-with-dual-encoders-gear-reduction-for-robotic-arms/) | Pick 24 V. The same page sells a 48 V one. |
| End mill holder | 1 | $66.00 | CAT40, 3/4 in bore, 2.5 in gage length | [CarbideCart](https://www.carbidecart.com/products/cat40-end-mill-holder-3-4) | Plus your usual pull stud. Up to 3 in gage length keeps the tool under 13 in. Grizzly dropped the H8386 that was on this list before. |
| Left and right screw | 1 | $88.88 | T8, 2 mm lead, left hand on one side, 200 mm long, with 2 brass nuts | [VXB](https://vxb.com/products/8mm-lead-screw-200mm-length-bi-directional-with-2) | It is a Coavoo screw that Amazon sells too, number B0B711ZD85, so compare first. Cut out the plain middle and join the halves with a 4 mm spigot. Or turn the whole screw, part G11. |
| Gears | 1 | $30.00 | Module 1, steel, 48 and 33 teeth, one of each | [eBay](https://www.ebay.com/itm/146752485843), estimate | They come 10 mm wide, so face them down to 6. Hardly anyone stocks 33 teeth. This seller lists it. |
| Rails and blocks | 1 | $60.00 | 2 MGN12 rails cut to 99 mm, 4 MGN12C blocks | [Amazon](https://www.amazon.com/MGN-Miniature-Linear-Rail-Blocks/dp/B0HBV9QWBD), [Hiwin, cut to length](https://motionconstrained.com/store/hiwin-linear-guides/mgn-series/mgn-rails-only/hiwin-mgn12-linear-guides/), estimate | The price is for no-name rails. Real Hiwin costs more. |
| Thrust bearings | 2 | $13.26 | McMaster 5909K11 with two 5909K71 washers, 10 x 24 x 4 mm together | [Bearing, McMaster](https://www.mcmaster.com/5909K11/), [Washer, McMaster](https://www.mcmaster.com/5909K71/) | They let the part swing between the pads. |
| Ball plungers | 2 | $5.08 | M4, 9 mm long, McMaster 3391A31 | [McMaster](https://www.mcmaster.com/3391A31/) | They click the pads into place every half turn. |
| Shoulder screws and springs | 1 | $24.44 | 4 shoulder screws 6 x 12 mm, McMaster 92981A101. 4 springs 0.3 in across and 0.75 in long, 9657K674 | [Screws, McMaster](https://www.mcmaster.com/92981A101/), [Springs, McMaster](https://www.mcmaster.com/9657K674/) | They let the body rise a quarter inch. |
| Radio controller | 1 | $7.50 | M5Stack ATOM Lite, C008 | [M5Stack](https://shop.m5stack.com/products/atom-lite-esp32-development-kit) | Same program as the vises. One line in it says GRIPPER. |
| CAN base | 1 | $7.50 | M5Stack Atomic CAN Base, A103 | [M5Stack](https://shop.m5stack.com/products/atomic-canbus-base-ca-is3050g) |  |
| 5 V converter | 1 | $13.95 | Pololu 2831 | [Pololu](https://www.pololu.com/product/2831) |  |
| Power switch | 1 | $8.95 | Pololu 2813 | [Pololu](https://www.pololu.com/product/2813) |  |
| Battery pack | 1 | $92.99 | Same 6S pack as the vises. This bay takes up to 71 x 57 x 38 mm | [RaceDayQuads](https://www.racedayquads.com/products/auline-22-2v-6s-3000mah-10c-li-ion-battery-xt60) | Measure the pack before you cut the body. |
| Battery protection | 1 | $15.00 | Same board as the vises | [Walmart](https://www.walmart.com/ip/6S-20A-BMS-22-2V-Lithium-Battery-Protection-Board-Balanced-25-2V-18650-Protection-Board/17786862253), estimate | Here it has to be 64 x 38 x 4.5 mm or smaller. |
| Charging socket | 1 | $22.41 | M8, 3 pins, female, front mounting with an M8 x 0.5 thread. Phoenix Contact 1500350. Plus a cap | [RSP Supply](https://rspsupply.com/p-158755-phoenix-contact-1500350-device-connector-front-mounting-sacc-e-m-8fs-3con-m805.aspx) | Rated 4 A. Screws into the top of the body. |
| Small electrical parts | 1 | $8.00 | Same set as a vise drive, without the 3.3k | [Fuse, DigiKey](https://www.digikey.com/en/products/detail/littelfuse-inc/0251015-MXL/776752), [Grove cable, M5Stack](https://shop.m5stack.com/products/4pin-buckled-grove-cable), [Capacitor, McMaster](https://www.mcmaster.com/products/circuit-board-capacitors/), [Resistors, McMaster](https://www.mcmaster.com/products/resistors/), estimate |  |
| Screws | 1 | $5.00 | See Hardware below | estimate |  |
| Wire and plugs | 1 | $8.00 | XT60, 7-pin balance plug, silicone wire from 16 to 26 AWG | [XT60, RaceDayQuads](https://www.racedayquads.com/products/xt60-connector-1pc-choose-your-version), [Balance plugs, RaceDayQuads](https://www.racedayquads.com/products/6s-balance-lead-jst-xh-10pcs-6s1p-balance-connector-male-female-plug), [Silicone wire, McMaster](https://www.mcmaster.com/products/silicone-wire/), estimate |  |

## Relay box and Haas

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Machine relay box **(first)** | 1 | $49.99 | Waveshare ESP32-S3-POE-ETH-8DI-8RO, 8 inputs, 8 relays | [Waveshare](https://www.waveshare.com/esp32-s3-eth-8di-8ro.htm?sku=30838) | Takes the orders from the Haas, passes them on by radio and gives the finish signal back. The phone page comes from it too. |
| Power for the box **(first)** | 1 | $8.74 | USB-C supply, 5.1 V, 3 A. Or 7 to 36 V DC | [Adafruit](https://www.adafruit.com/product/4298) | Any USB-C phone charger works. Not from the Haas. |
| Manual switch **(first)** | 1 | $8.00 | Small on-off toggle switch | [McMaster](https://www.mcmaster.com/products/toggle-switches/number-of-circuits-controlled~1/), estimate | The phone page can only move things while it is on. |
| Cable to the box | 1 | $15.00 | Shielded, 4 wires, 22 AWG, about 15 ft, with a cable gland | [Cable, McMaster](https://www.mcmaster.com/products/security-cable/number-of-wires~4/american-wire-gauge-awg~22/), [Glands, McMaster](https://www.mcmaster.com/products/cord-grips/), estimate | For M22 and M25. |
| User relay kit | 1 |  | Haas 93-2889, $174.95 | [Haas](https://haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---robot-and-automation), [Gimbel Automation, $189](https://gimbelautomation.com/products/haas-ngc-i-o-kit-relays-terminal-plugs) | Relays and green plugs for the I/O board. Only if yours are missing. Not in the total. |
| M-FIN connector | 1 |  | Haas 93-MFININ | [Haas](https://www.haascnc.com/content/haascnc/en/service/troubleshooting-and-how-to/how-to/m-finin---option---installation---ad0549.html) | Only if there is no round 4-pin plug on the side of the cabinet. Ask your Haas dealer for the price. Not in the total. |
| M-FIN cable | 1 |  | Haas part CNC, 15 ft, or CNC30, 30 ft | [Haas](https://haascnc.com/service/online-manuals/next-gen-control-electrical---service-manual/ngc---robot-and-automation) | From that plug to the relay box. Ask your Haas dealer for the price. Not in the total. |

## Trays and fan

| Part | Qty | Each | Size or number | Price from | Notes |
|---|---:|---:|---|---|---|
| Chip fan | 1 | $242.99 | Garant, 260 mm, 20 mm shank. Or Lang Clean-Tec 260, item 34260, 3/4 in shank | [Garant, Zoro](https://www.zoro.com/garant-cnc-machine-cleaning-fan-for-automated-chip-removal-diameter-260mm-358950-260/i/G916296853/), [Lang](https://lang-technik-usa.com/en/products/34260-clean-tec-260-chip-fan-shaft-34) | The price is for the Garant. |
| Holder for the fan | 1 | $66.00 | CAT40, 3/4 in, the same holder as the gripper | [CarbideCart](https://www.carbidecart.com/products/cat40-end-mill-holder-3-4) | Fits the Lang fan. The Garant needs a 20 mm one. Skip it if you have one free. |
| Table screws and T-nuts | 1 | $40.00 | See Hardware below | estimate |  |
| Tray screws | 1 | $15.00 | See Hardware below | estimate |  |
| Steel rod, 8 mm | 1 | $40.00 | 17 ft in all, for 44 rods of 4.29 in | [McMaster](https://www.mcmaster.com/products/rods/diameter~8-mm/material~steel-2/), estimate |  |
| Flip station parts | 1 | $32.00 | 2 bronze bushings 10 x 12 x 10 mm. Roll pin 4 x 22 mm, 97161A151. Torsion spring 9271K615. Rubber stop with an M4 stud, 20 mm high, 3810N118 | [Bushings, McMaster](https://www.mcmaster.com/products/sleeve-bearings/od~12-mm/shaft-diameter~10-mm/length~10-mm/), [Roll pin, McMaster](https://www.mcmaster.com/97161A151/), [Spring, McMaster](https://www.mcmaster.com/9271K615/), [Stop, McMaster](https://www.mcmaster.com/3810N118/), estimate | Tap the hole under the stop M4. |
| Filament for the caps | 2 | $24.99 | ASA, 1 kg. ABS or PETG work too | [Polymaker](https://us.polymaker.com/products/asa) | 8 caps of about 160 g. |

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
| Speed | 40 rpm rated, 60 rpm no load |  |  | About 5 seconds from order to clamped, in simulation |
| Supply | 24 V, 16 A peak |  |  | Needs at least 15 V |

## Hardware

McMaster sells screws by the pack, 25 to 100 at a time and roughly $10 a pack. The prices above count only the pieces you use, so a full pack of every size costs a lot more. Look in your own drawers first.

### Vise drives

| Size | Qty | Where | Notes | Shop |
|---|---:|---|---|---|
| M4 x 30 cap head | 16 | Housing to joint | Don't go longer. The joint's holes are 6 mm deep and these use 5. | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/length~30-mm/) |
| Bonded sealing washer, 4.5 x 7 x 1 mm | 16 | Under those M4 heads | Keeps coolant out of the screw holes. | [McMaster](https://www.mcmaster.com/products/sealing-washers/screw-size~m4/) |
| Dowel 4 x 12 mm | 4 | Housing to joint | 68 mm circle, 180° apart. | [McMaster](https://www.mcmaster.com/products/dowel-pins/diameter~4-mm/length~12-mm/) |
| M4 x 10 cap head | 12 | Hub to joint | Threadlocker. The joint's holes are 7 mm deep. | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/length~10-mm/) |
| Dowel 4 x 10 mm | 6 | Hub to joint | 24 mm circle. These carry the torque. | [McMaster](https://www.mcmaster.com/products/dowel-pins/diameter~4-mm/length~10-mm/) |
| M4 x 16 flat head | 10 | Cover to housing | Five for each drive. | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m4-1/length~16-mm/) |
| M6 x 8 set screw | 4 | Height screws | Rest on the vise bed. | [McMaster](https://www.mcmaster.com/products/set-screws/thread-size~m6-2/length~8-mm/) |
| M3 x 6 flat head | 4 | Sensor cover to jaw |  | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m3/length~6-mm/) |
| M4 x 12 set screw | 2 | Clip in its holder | Only for charging from a robot. | [McMaster](https://www.mcmaster.com/products/set-screws/thread-size~m4-1/length~12-mm/) |
| M4 x 16 cap head, stainless | 12 | Battery covers | Slip a 3 x 1 mm O-ring over each one behind the cover, so it stays in the cover. | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m4-1/length~16-mm/) |
| O-ring 3 x 1 mm | 12 | On the battery cover screws |  | [McMaster](https://www.mcmaster.com/products/o-rings/system-of-measurement~metric/id~3-mm/width~1-mm/) |
| M2.5 x 6 cap head | 4 | Battery plug |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m2-5/length~6-mm/) |
| M8 x 1.25 thread insert, 16 mm long | 4 | Side clamps, in the housing | Steel threads in the aluminum arms. Drill 8.4 mm, use the tap for the insert, and set it just below the outside. | [McMaster](https://www.mcmaster.com/products/helicoils/thread-size~m8-2/) |
| 3/8 NPT plug, nylon | 2 | Side hole in the battery end | McMaster 3736K233, 13/16 in long, 21/32 in hex. PTFE tape on the thread. Its end has to stay flush inside, or it touches the pack. | [McMaster](https://www.mcmaster.com/3736K233/) |
| M6 cap head | 4 | Clip holder to robot | Length to suit your robot flange. | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m6-2/) |

### Gripper

| Size | Qty | Where | Notes | Shop |
|---|---:|---|---|---|
| M3 x 10 flat head | 14 | 6 body to joint, 8 slides to rail blocks |  | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m3/length~10-mm/) |
| M3 x 10 cap head | 16 | 8 rails to body, 8 slides to rail blocks |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m3/length~10-mm/) |
| M3 x 14 flat head | 2 | Nut blocks to slides |  | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m3/length~14-mm/) |
| M3 x 16 flat head | 3 | Big gear and its hub to the joint | Countersink the gear. Shorten the screws if they bottom out in the joint. | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m3/length~16-mm/) |
| Dowel 2 x 6 mm | 1 | Small gear on the end of the screw | Drill it half in the gear, half in the shaft, along the shaft. Add retaining compound. | [McMaster](https://www.mcmaster.com/products/dowel-pins/diameter~2-mm/length~6-mm/) |
| M2.5 x 8 button head | 4 | Gear cover |  | [McMaster](https://www.mcmaster.com/products/button-head-screws/thread-size~m2-5/length~8-mm/) |
| M2.5 x 8 flat head | 6 | Clear cover | Thin bead of silicone under the cover. | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m2-5/length~8-mm/) |
| M5 x 10 low head cap | 4 | Fingers to slides | DIN 7984, head 3.5 mm high, 3 mm key. A normal cap head sticks out of the slot. | [McMaster](https://www.mcmaster.com/products/din-7984-socket-head-cap-screws/) |
| M4 x 8 flat head | 2 | Pad washers | Threadlocker. | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m4-1/length~8-mm/) |

### Trays and fan

| Size | Qty | Where | Notes | Shop |
|---|---:|---|---|---|
| 3/8-16 x 3/4 cap head | 12 | Runners to the table |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~3-8-16/) |
| 3/8-16 x 1 cap head | 4 | Flip base to the table |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~3-8-16/) |
| T-nut, 3/8-16, for 5/8 in slots | 16 | Under those 16 screws | Measure your slots before you order. | [McMaster](https://www.mcmaster.com/products/t-slot-nuts/thread-size~3-8-16/slot-width~5-8/) |
| M6 x 16 cap head | 4 | End stops to runners |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m6-2/length~16-mm/) |
| M4 x 10 flat head | 76 | Rods and bars, from under the trays | 44 for the rods, 32 for the bars. | [McMaster](https://www.mcmaster.com/products/flat-head-screws/thread-size~m4-1/length~10-mm/) |
| M5 x 12 cap head | 4 | Tray handles, from inside the tray |  | [McMaster](https://www.mcmaster.com/products/socket-head-screws/thread-size~m5/length~12-mm/) |
| M5 x 8 button head | 6 | Splash walls to end stops |  | [McMaster](https://www.mcmaster.com/products/button-head-screws/thread-size~m5/length~8-mm/) |

## Wires

Lengths have an inch or more to spare.

### Vise drives, two sets

| From | To | AWG | Color | Cut to, in | Notes |
|---|---|---|---|---:|---|
| Battery plug, + | Switch VIN | 16 | Red | 12 | 15 A fuse right behind the plug, inside the wire hole. Then up beside the joint and over its back. |
| Battery plug, - | Switch GND | 16 | Black | 14 | Same way. |
| 9 V snap, - | Battery plug, - | 26 | Black | 4 | The snap’s own lead, soldered on with the black 16 AWG. |
| 9 V snap, + | Backup wire | 26 | Red | 4 | The snap’s own lead, spliced in the wire hole. |
| Backup wire | Converter IN | 26 | Red | 12 | Goes over the joint with the two thick ones. 1N4001 at the converter, band toward it. |
| Switch VOUT | Joint plug, + | 16 | Red | 4 |  |
| Switch GND | Joint plug, - | 16 | Black | 4 |  |
| Switch VIN | Power port, + | 18 | Red | 2 |  |
| Switch GND | Power port, - | 18 | Black | 3 |  |
| Joint plug, CAN H | CAN base, H | 26 | White | 7.5 | 120 ohm between H and L at the base. |
| Joint plug, CAN L | CAN base, L | 26 | Green | 8 |  |
| Switch CTRL | Grove plug, yellow | 26 | Yellow | 4.5 | 1k in the line. |
| Power port, + | Converter IN | 24 | Red | 3.5 | 1N5819 at the converter, band toward it. |
| Power port, - | Converter GND | 24 | Black | 2.5 |  |
| Converter 5 V | Grove plug, red | 26 | Red | 4 |  |
| Converter GND | Grove plug, black | 26 | Black | 4 |  |
| Converter IN, after both diodes | Sense board | 28 | Red | 3 | 100k in the line. The sense board is a bit of perfboard. |
| Power port, - | Sense board, ground | 28 | Black | 2.5 | 10k and 100 nF go from the white wire to this ground. |
| Sense board | Grove plug, white | 26 | White | 3.5 | Reads the pack, or the 9 V cell when the pack is out, and the push button. |
| Push button | Sense board, white wire | 28 | Blue | 4 |  |
| Push button | Sense board, ground | 28 | Blue | 4 |  |
| Clamp sensor in the jaw | Gland in the top of the housing | 2 x 24 | Gray cable | 18 | Leave a loop for all the jaw travel you use. |
| Clamp sensor cable | Controller pin G33 | 28 | Brown | 3.5 | 3.3k from G33 up to 3V3. |
| Clamp sensor cable | Controller ground | 28 | Blue | 4 |  |

### Each swap pack

| From | To | AWG | Color | Cut to, in | Notes |
|---|---|---|---|---:|---|
| Pack board P+ | XT60, female | 14 | Red | 3 | The protection board’s output. Long enough for the plug to reach the socket in the bay. |
| Pack board P- | XT60, female | 14 | Black | 3 |  |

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
