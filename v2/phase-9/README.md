# Phase 9 · Actuator selection · Rev I

**Decision on 21 December 2026.** Reject the proposed 12 V continuous winding for the first powered article on present evidence. Keep the dry geometry. No actuator compared earns a production order. Get a guaranteed curve or change how the release is powered before machining a receiver. The supply and latch changes are confined to the pack. The bought 48:1 vise drive is unchanged.

## Why pickup governs

The [NSF Controls SDT1020L drawing, revision 02/25](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) gives the energized pose, a 10 mm nominal body diameter, 20 mm body length, the 38 AWG winding at 62.6 Ω ±5%, 1,372 turns, and a typical room-temperature chart. Cross-check the [earlier sheet with legible force axes](https://nsfcontrols.co.uk/wp-content/uploads/1020L-Datasheet.pdf). The 2.3 W curve around 3.2 mm reads below the 50 gf grid line. The chart supports a coarse screen only. There is no guaranteed minimum. Even 50 gf is only 0.490 N. A 300 gf seated holding value cannot establish pickup. Confirm model revision and cross-hole orientation, nose and actual lead dimensions. The older suffix convention is for inquiry only.

In the adverse free-length case, the required pull is 1.5 × [0.072 × (20.0 − 15.2 + pin drop) + 0.030] N. At drop 0, 1.60 and 3.20 mm it is 0.563, 0.736 and 0.909 N. At pickup this is 57.45 gf, already above that chart line. This assumes the linkage transmits motion one to one, the retained pin has taken up its play and no off-axis load exists. A nominal 3.20 mm pin stroke may require at least 3.30 mm of armature travel with 0.10 mm of lash. Confirm both gaps including residual air gap and overtravel. Recalculate the load with actual measured spring force and drag at each point. The 1.5 factor is only a prototype screen. Do not reduce the spring preload to compensate.

The [VD-005](https://www.federnshop.com/en/products/compression_springs/vd-005.html) at 17.60 mm free length produces 0.1728 N at the installed 15.20 length using constant nominal rate. Subtract 0.06173 N estimated weight and 0.030 N drag to obtain 0.0811 N return margin. With 0.12 N drag it stalls. Protect the moving guide and measure it after exposure. The dry fit has no wet rating. At 0.13 mm float, 0.10 reversal loss and 0.05 other error, the tip and fixed guide clear by 0.27 and 0.22 mm respectively. A further 0.05 would put the guide below the 0.20 trial criterion. The cases measure sensitivity. Yield and reliability remain unknown.

## Electrical and alternate checks

Use the [12 V ±4% regulator specification](https://www.pololu.com/product/4016). Assume copper at 0.00393/°C near room temperature, per the [NIST tables](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31.pdf#page=49). At 80 °C winding temperature, +5% resistance, 11.52 V rail and 0.20 V additional path loss, predicted current is 139 mA or 191 ampere-turns, versus 192 mA or 263 ampere-turns at nominal room conditions. Temperature and drop are trial assumptions. There is no direct conversion to guaranteed force. Confirm allowed heat sinking and duty in the closed housing.

With 401.84 mA assumed supervisory load, 75% conversion efficiency and a 2.5 A design ceiling at 5 V, two simultaneous pulls get at most 3.934 W apiece before more margin. The 17 V operating point would require a different supply and about 2.86 A total. The 35 AWG 12 V point needs about 5.32 A. Do not overdrive or trade away independent release supervision. Verify transient and sustained current limits separately.

The [S-10-38](https://www.solenoidcity.com/solenoid/tubular/S-10-38p1.htm) body adds 5.4 mm of length. The [SOTUL010025 seller table](https://www.electromechanicsonline.com/products/SOTUL010025.asp) lists 0.29 N continuous or 0.52 N intermittent at 2.5 mm. A 1:1 drive requires about 0.639 N there even in the ideal gap model. Higher-power variants exceed the budget. The listed $47.53 small-quantity price is excluded. No alternate is a drop-in purchase.

## Supplier request ready for review

Please quote one engineering sample and four production units. Provide exact revision, dimensional drawing, STEP, tolerances, plunger interface and wire exit. Supply minimum pull-versus-gap from the seated condition through 3.30 mm or more at 11.32 V at the winding, under the proposed closed-housing heat path. State permissible winding temperature, duty, plunger return friction, life, cooling, current, cold start, attachment and delivery. Indicate if a different winding can meet the attached force schedule and simultaneous input limit. The 2 s case is for comparison only. Please flag every condition outside your ratings.

This request has not been sent. In supplier-curve.csv the first seven columns are calculations. The remaining fields are blank. Enter measured or guaranteed values only. Require coverage over the entire travel including uncertainty. Nearest-point extrapolation and missing data are unacceptable. The script, invoked as `python screen.py`, regenerates the blank forms. Work on copies.

[Phase 8 backup](https://github.com/robotica4us-collab/battery-vise-cell/tree/f6fc17481fa9387dd2284a8987844e443a23a1eb/v2/phase-8) includes the reviewed package and its 70 files. Main is unchanged.
