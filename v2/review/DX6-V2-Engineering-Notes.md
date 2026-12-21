# DX6 battery vise cell V2 • Engineering notes

**Current revision L · 21 December 2026 · Review status**

Proceed with an inert fixture and obtain a guaranteed lock curve before committing to production shells. The CAD reflects design studies. The instructions and price figures below apply to the specified revisions. Historical recommendations are preserved for traceability. The Phase 9 force decision and Phases 10–12 installation, battery and gripper conditions supersede earlier assumptions.

**Project archive.** The [Phase 8 archive](https://github.com/robotica4us-collab/battery-vise-cell/tree/f6fc17481fa9387dd2284a8987844e443a23a1eb/v2/phase-8), [Phases 9 and 10](https://github.com/robotica4us-collab/battery-vise-cell/tree/8cd3ab97a37d49a8db7b5038550aebbbc20d8da4/v2) and [Phase 11 gripper](https://github.com/robotica4us-collab/battery-vise-cell/tree/47cae6e18cedd6894b82ac3d0aee0c4b0408a318/v2/phase-11) are on the same design branch. See the [review directory](https://github.com/robotica4us-collab/battery-vise-cell/tree/v2-hot-swap/v2/review) for the latest design summary.

## Phase 12 · Engineering decision and shop review · Rev L

**Recommendation for 21 December 2026.** Build the inert strip and qualify one lock on a captured test stand first. Check both actual DX6 mounting positions before machining either shell. Keep the bought 48:1 joint, integral mounting ears, one-piece hub and top-loading vise battery concept for evaluation. The present release actuator fails the preliminary pickup screen. Reserve energy, positive retention, the gripper tooling envelope and actual holding forces remain open. The engineering review ends here. All twelve physical acceptance records start pending.

### First article

Use fixture/START-HERE.md. The blind plate replaces the older through-hole slide. Its CAD was checked against the Rev J plate with a two-way solid difference. The assembly cleared eleven nominal poses. Verify both pocket depths and the printed roof before assembly. Print A, B, C and H once, D, E, F, G and J twice each, plus four loose filament keepers. Use manual support. No part of this print is rated for a machine, a battery, a clamping force or a suspended load. A closed slide can still mask a missing stud when its follower sticks. Require a direct head check and independent confirmation of attachment and engagement. Record the failure challenge even when it behaves exactly as predicted.

Measure the actual front, lower, upper and service space for each installed vise using verified machine geometry or a supervised survey under site procedures. The estimate of less than six inches does not establish a positive margin. Nominal forward reach is 114.25 mm (4.498 in), lower extension 7.22 mm, docked height 131.78 and trial raised height 211.78 before hands or tools. Add travel, guard, hose, deformation, servicing and tolerance allowances. Use records/clearance.csv. The 4.50 in design target leaves only 0.05 mm relative to the design envelope. It has no relation to actual available clearance until measured.

### Power architecture

Specify a regulated control reserve and separately budget the energy needed to release both stops. Compare that with a single larger reserve on the same monitored stand. The first option protects supervision when release current is uncertain. Account for every extra energy store, isolation device and fault state. It must never leave an active exposed source at separation. Avoid a shared mechanical crossbar until common-cause release is resolved. Reducing preload, deleting direct sensing or using a timed unlock to save parts would undermine the required function.

At the Rev J stress point with 4.30 V initial voltage, 108 mΩ and 75% efficiency, the assumed 401.84 mA supervisory load exhausts 28.35 effective F in 60.035 s even with no release draw on that bank. Around 34.0 F is needed just to reach 72 s. A **38 effective F** example gives 80.465 s. A shared bank needs 41.21 effective F for two reference pulses. A **46 effective F** example gives 82.175 s. Values are for the whole bank after derating. None is a catalog cell choice. The second pulse is a fault stress and must not enable an automatic retry. Extra cells may require new packaging. The isolated example excludes the entire release branch, which still requires its own full-power proof. Use measured cold and hot behavior, actual pulse duration, aging, voltage sag, capacitor balance, recovery and duty before sizing either branch.

A swap means maintaining diagnostics and state at a verified controlled stop with drive torque inhibited and verified unloaded contacts. Require known support and independent machine and workholding safety. Never rely on a battery, servo command, network response or software timing to hold a workpiece. A failed swap or uncertain signal leaves the job stopped for controlled recovery and renewed verification. The separate gripper remains a service-only 6S design study.

### Budget for two drives and one gripper

Three 8S vise modules include one shared spare. One 6S gripper module, a vise charger and one setup adapter are included. The 17 carried vise-drive references total $1,580.65–$1,605.40. The gripper estimate is $423.35–$432.35 before the finished gear and screw quotes. Combined references total **$2,004.00–$2,037.75**. Of 86 scope lines, 51 have no price and two others carry comparisons only. Even the 33 included lines need confirmation. The range reflects the current assumptions and variant spread. It is neither a floor nor an upper bound for the project.

Using the unfitted $45.87 gear pair and $88.88 screw allowance instead gives $2,138.75–$2,172.50 for comparison. Replace both with complete supplier quotes. Include the matched nuts and integral hub work once. Two optional evaluation boards add $374.19 once. Stock, finishing, integration, controls, safety hardware, chargers not specifically listed, extra protection, machining, proving, shipping and tax require separate entries. The cost tool keeps a blank distinct from an entered zero. Do not order the previous lock, face down gears in the shop or pair a gripper charger with the vise packs.

For a shop estimate enter lot hours × burdened shop rate at L01 and actual quotes in the other rows. For scale only, 40 shop hours at $100 per hour would add $4,000 before integration, blanks and other gaps. This example is not a labor estimate. Prioritize the complete lock and gear quotations, safety-integration estimate and one-article machining time. Those decisions can change the architecture.

### In-house manufacturing

The stock schedule maps 19 modeled shapes to 43 proposed blanks, including 16 lock details. A further eight jaw and sensor pieces are budgeted separately from the user's list. All quoted shapes enclose their modeled spans. Excess in stock.csv is total, before tolerance, kerf, workholding, cleanup, straightness and coating. D means nominal diameter followed by cut length. For a turned part the transverse size check is a bounding span. Confirm the actual rotational envelope. An alloy or size is a quote target until the mill cert and tolerances are agreed. The clear cover has just 0.175 mm nominal excess in thickness. The 6061 gear cover now uses 0.100 in stock for the modeled 2 mm thickness. The earlier 0.080 in left 0.032 mm total. Ask for a finished gauge if thin sheet machining is uneconomic.

The integrated mounting group could remove two separate arms and six bolts per vise. The extra locks, guides, controllers and removable battery add work. No overall parts reduction is claimed. Compare total setup, cycle, deburr, inspection, scrap and assembly per conforming unit. Buy all gear work, including any width, boss and bore changes. Compare a complete supplier cartridge against local turning of Lock01–04 once the force and current limits are proven. Stock.csv assumes the custom carrier path, a supplied integral gear boss and matched screw/nuts. A bolt-on G12 or custom G8 changes that schedule. Keep the sensor jaw and cover removable pending evidence that the switch can be serviced and sealed without disturbing jaw alignment.

The compact DM-J6248P-2EC package has the fewest separate transmission interfaces of the fit candidates. The earlier AK80-64 (Ø98) and 110 mm BLV-R comparison require a taller package and renewed controller and power evaluation. A purchased offset belt drive remains a layout fallback only if actual front reach fails. It adds a shaft support, tension control and a sealed belt path. Do not use peak torque as a continuous rating.

### Operating target and scope

Validate each recipe on inexpensive representative stock under supervision. Use both vises, direct force evidence, measured release torque and the lowest permitted supply. Include 30 minutes or more and the longest intended hold plus recovery. The table in the [Kurt DX6 manual](https://www.kurtworkholding.com/wp-content/uploads/2024/05/Kurt-DX6_Manual_2024-05-30.pdf#page=4) is a starting reference only. At 20 ft·lbf, 27.12 N·m at the screw leaves 2.88 N·m before losses against the 30 N·m rating. Validate actual jaw force, relaxation, lift, part seating, cutting load and power-loss retention before considering machining. Check that the upper force bound also protects the part.

The proposed 504 exchanges distribute 84 over each of six combinations. They are empty test records. The count covers the earlier 500-cycle target. It supplies no automatic reliability or safety certification. Verify single faults separately. Use the safety and release criteria in prove-out.md, with a competent machine integrator and the [Haas guidance on unattended operation](https://haascnc.com/service/online-operator-s-manuals/mill-operator-s-manual/mill---safety.html). No production machining, machine motion, powered exchange, tool change or unattended run is approved.

The existing machine, vises, tray, flip station and workpiece stock are outside the two-drive and one-gripper budget. No purchase, supplier contact or modification to deployed firmware has occurred. No physical test result has been assumed.

---

## Phase 11 · Gripper and tool changer · Rev K

**Recommendation.** Keep one common finger design. Extend its existing diagonal cut through the foot. Buy the gears fully finished and ask for the output adapter to be part of the 48-tooth driver. Retain the existing bolt-on G12 as the fallback if price, proof load, serviceability or weight rules that out. The revised gripper is suitable for fit review only. It has no clearance or payload approval.

### What changed

The [Rev A2 assembly](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/step/gripper/Radio_gripper_revA2_assembly.step) represents each G6 as two touching solids. K fuses each pair and removes 46.49 mm³ at each outer corner. On the positive side at centered slide, follow X + Y = 81.5 from (71.5,10) through the foot, approximately Z −27 to −20.1. Rotate 180° about Z for the second side. Preserve the seating face, two mounting choices, spring float and rotating pads. Use the same 7075 blank and profile setup. Check the root section, fatigue, edge breaks, screw seat and tilt under load. The change adds no hardware. The CAD has two extra gear representations and one fewer separate hub.

| Outer position | A2 sampled diameter | K sampled diameter | K radial allowance to Ø127 |
|---|---:|---:|---:|
| 0.30 turn from closed stop | 126.716 | 125.845 | 0.578 mm |
| 0.45 turn from closed stop | 127.571 | 126.707 | 0.147 mm |

The Ø127 reference assumes the [standard US VF-4SS specifications](https://legacy-aem.haascnc.com/machines/vertical-mills/vf-series/models/medium/vf-4ss.html) with adjacent pockets empty. Confirm the actual machine, changer and options. The 0.578 is an available error budget, including the true holder offset, runout, park drift, springs, wires, manufacturing errors, screw lash and dynamic deflection. It is not a minimum guaranteed physical gap. The A2 sweep already crosses the reference by 0.35 turn. The gear cover limits K at Ø125.082 with the inner mount parked at 0.30. Neither setting is approved for a tool change. A nominal 193.2 mm gauge plane to Z −125 would give 318.2 mm overall below gauge, leaving just 11.8 to a 330 mm catalog reference. Establish the real gauge plane. Weigh the complete assembly with the actual holder, stud, retention, wiring, pack and fasteners against the applicable rating (12 lb standard). Verify moment, orientation, full pocket and arm path and loss of park with the machine supplier. Never spin this gripper. Require an independent spindle inhibit and empty, positively parked state. No workpiece in a tool change.

Opposing 2 mm leads give 2 × 48/33 mm per slide per joint turn. Mechanical openings span 90.5–130.5 mm outer and 66.5–106.5 inner. The original 3.60-turn open command yields 111.445 and 87.445 respectively. Therefore use the outer setting for the 101.6 mm study. The inner setting can reach the width mechanically but that same command cannot clear the part. Confirm approach allowance, actual limits, pad motion and position independently. No machine program has been changed.

### What the analysis establishes

K01 is parked at 0.30 turn. K02 shows outer pads at 101.6. K03 is a single common finger. CAD coordinates are in mm. Both 100-solid assemblies and the single finger passed CadQuery and FreeCAD readback. Sampled diameters use vertices and a tessellation with 0.012 linear and 0.06 angular settings. Fourteen slide poses passed the relative motion screen, omitting the two threadless nut/screw interfaces and separately logging four modeled screw OD versus tap drill overlaps per pose. The test excludes unchanged fixed joints, flexible effects, hardware motion inside threads, float, real tooth contact and the machine.

The 48 and 33 mm cylinders are pitch volumes. A separate Ø50 / Ø35 outside-diameter check found no new contact against the tested neighboring solids. It excludes the mating gear and intended mounting interface. Confirm backlash, tooth loading and clearance with the supplier's true rotating parts. The proposed 6.2 face invalidates direct use of catalog 10 mm ratings. See supplier-request.md.

At the project's provisional 106 lbf normal per pad the two threads together require 0.300 N·m ideally. At 90% mesh efficiency, joint demand is 1.94 N·m for 25% screw efficiency or 1.08 N·m for 45%. Measure both directions, temperature, screw backdrive and power-loss behavior. At 10 lbf, 2 g equivalent including gravity and a sample factor of two, simple symmetric friction requires μ ≥ 0.189 per contact at that full load. This omits overturning, surface variation and transients. No working load is assigned. Start with captured, inexpensive coupons and direct force, slip and retention measurements. A self-locking assumption is insufficient.

Keep the gripper's provisional 6S system electrically separate from the two vise drives and their three exchangeable packs. The legacy battery space is approximately 71 × 57 × 38. Connector access, battery tolerance, certified protection, runtime, environment, charger, restraint and service method remain open. Do not plug in a vise pack or exchange a live gripper battery.

### Reproduction

Use Python 3.12 with requirements.txt. Download the linked STEP in raw form. From this folder run the following on a working copy. The loader checks the pinned Git object ID. It also exports a large intermediate display mesh one directory above this folder. The optional FreeCAD 1.0 script uses the system FreeCAD Python path.

```
python -B source/grip.py /path/to/Radio_gripper_revA2_assembly.step
python -B source/diameters.py /path/to/Radio_gripper_revA2_assembly.step
python source/loads.py
/usr/bin/python3 source/freecad_check.py
```

---

## Phase 10 · Integrated drive and exchange · Rev J

One digital packaging model integrates the existing direct-drive joint, hub, cover, top battery cassette, control volumes, two independent stop cartridges and two stud sensor spaces. All dimensions are in mm. This geometry deliberately retains the rejected actuator envelope to identify a replacement. The mechanism remains on engineering hold.

### Changes for the first dry article

- H01J adds two Ø4.10 rear-entry sensor bores at X ±81, Z 40.45 terminating at Y 48.55. Lowering the axes by 0.85 increases the nominal roof from 0.65 to 1.50. Each [AC1-AP-3A](https://cdn.automationdirect.com/static/specs/prox4mmac1.pdf) envelope is Ø4 × 30.2 with 0.45 nominal side gap to the head. This approach has no adjustment mechanism, sealed strain relief or completed cable exit. Confirm that maintenance can reach the rear without instrument damage. Trial with a real 303 or 18-8 head and surrounding metal. Its presence cannot establish attachment or seating depth.
- P01J retains a round pilot at negative X, a transverse slot at positive X and both reverse-entry lands. Use Ø8.07 and 8.07 slot width on Ø7.99 guide proxies, nominal 0.04 radial play in the locating direction. A 1 mm lead-in helps the round pilot. A dry clean fit may seize in coolant or bind after coating. The ±0.06 total position budget at each assembled head includes this play and the guide mount, location, yaw and deflection. Verify across both vises and all three packs. Do not tighten the stud gap on an old loose tray.
- L01J keeps the centered Ø4.70 stop pockets but makes them blind, 3.15 deep on the underside of the 4.00 mm plate. This leaves a 0.85 roof and removes two direct paths for chips without adding parts. A 2.65 engagement leaves 0.50 nominal headroom. After 0.13 cartridge lift and 0.05 error, the trial gap at the roof is 0.32. Check burrs, thinning, trapped liquid, venting and edge deformation. No dynamic sealing is demonstrated. The Rev H hand strip retains visible through holes and cannot qualify this change.
- Keep the independent service request, electrically opened monitored pilot circuit while the pack is still seated, output isolation and residual energy proof. The physical pilot contacts separate later. A passive short between two pilot contacts cannot accomplish this on its own. Verify independent support, direct plate travel and the two stop states. No amount of delay can prove zero current or stable retention. Keep the source, motor branch and precharge independently inhibited during separation.

### What the digital checks cover

J00 contains 125 solids, including bought-component allowances and simplified internal parts. The locked pose was checked against the partial vise references as well as internally. Twenty-nine positions include pin withdrawal, plate travel, touch against the underside and lifts to 80. The test uses the original eight simplified vise reference shapes in memory. It omits those shapes from the exported unit. All nominal positions clear at the sampled coordinates. Twenty-eight intentional challenges include two followers stuck low, showing the false closure possible when a head is absent. Direct checks of both heads and positive mechanical attachment are still required. The reversed-tray tests use ±1 translation, with no tilt.

Current target projection is 114.25 from the vise face, 131.78 above the base and 211.78 at a trial lift before hand clearance. The underside extends 7.22 below the vise base. A report of less than six inches of available space does not confirm any of these. Obtain the actual installed sweep on both vises, including machine travels, door, table edge, covers, spindle, adjacent fixtures and operator access.

The independent offline exchange review describes 16 observations. It rejected 957 inconsistent events and stayed inhibited until a separate recovery review. It is a test specification sampled at transitions. It cannot monitor a real sensor, control the Haas or prove the safety of an ongoing cut. Acknowledgment ends in a stopped state. There is no automatic retry, motion or job completion output. Verify loss of signal during the intervals as well as at each observation. Apply machine-specific energy isolation for service, including the pack, reserve bank and springs.

### Reserve and timing

The Rev H comparison assumes two series 100 F cells derated to 31.5 F combined, 72 mΩ, 80% efficiency, 0.5 mA loss, 2.5 V loaded floor, and a 5 V control load of 301.84 mA plus diagnostics. Two coils use 12.48² / 59.47 W apiece through a 75% stage. This is a reference load even though Phase 9 rejected the actuator on force. Use measured replacement profiles before design release.

At 4.50 V initial bank voltage and +100 mA, an early two-second withdrawal lasts 76.89 seconds in the 5 ms model. Two such events starting at zero and 15 seconds give 69.54 seconds. A retry at 60 seconds collapses at 61.76 before finishing. Beginning at 4.30 V yields 65.93 seconds for one early event. An added aging stress at 28.35 F, 108 mΩ and 75% efficiency gives 61.70 at 4.50 V. Thus a timer and a pack voltage indicator alone are inadequate. The 72-second target starts at transfer and includes the exchange. Verify the separately agreed 60-second fault scenario, any required relocking work and cold restart. Do not create an operator race or restore motion after a timeout.

Reproduce with Python 3.12 and the supplied requirements. Run source/installed.py first, then source/exchange.py and source/reserve.py, using copies to preserve the reference outputs. The optional source/freecad_check.py uses FreeCAD 1.0. The geometry script writes an intermediate mesh in the parent directory. Static dimensions exclude wiring, thermal growth, flexible seals, retained coolant and dynamic effects. The Phase 8 hardware definition and source caveats still apply.

---

## Phase 9 · Actuator selection · Rev I

**Decision on 21 December 2026.** Reject the proposed 12 V continuous winding for the first powered article on present evidence. Keep the dry geometry. No actuator compared earns a production order. Get a guaranteed curve or change how the release is powered before machining a receiver. The supply and latch changes are confined to the pack. The bought 48:1 vise drive is unchanged.

### Why pickup governs

The [NSF Controls SDT1020L drawing, revision 02/25](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) gives the energized pose, a 10 mm nominal body diameter, 20 mm body length, the 38 AWG winding at 62.6 Ω ±5%, 1,372 turns, and a typical room-temperature chart. Cross-check the [earlier sheet with legible force axes](https://nsfcontrols.co.uk/wp-content/uploads/1020L-Datasheet.pdf). The 2.3 W curve around 3.2 mm reads below the 50 gf grid line. The chart supports a coarse screen only. There is no guaranteed minimum. Even 50 gf is only 0.490 N. A 300 gf seated holding value cannot establish pickup. Confirm model revision and cross-hole orientation, nose and actual lead dimensions. The older suffix convention is for inquiry only.

In the adverse free-length case, the required pull is 1.5 × [0.072 × (20.0 − 15.2 + pin drop) + 0.030] N. At drop 0, 1.60 and 3.20 mm it is 0.563, 0.736 and 0.909 N. At pickup this is 57.45 gf, already above that chart line. This assumes the linkage transmits motion one to one, the retained pin has taken up its play and no off-axis load exists. A nominal 3.20 mm pin stroke may require at least 3.30 mm of armature travel with 0.10 mm of lash. Confirm both gaps including residual air gap and overtravel. Recalculate the load with actual measured spring force and drag at each point. The 1.5 factor is only a prototype screen. Do not reduce the spring preload to compensate.

The [VD-005](https://www.federnshop.com/en/products/compression_springs/vd-005.html) at 17.60 mm free length produces 0.1728 N at the installed 15.20 length using constant nominal rate. Subtract 0.06173 N estimated weight and 0.030 N drag to obtain 0.0811 N return margin. With 0.12 N drag it stalls. Protect the moving guide and measure it after exposure. The dry fit has no wet rating. At 0.13 mm float, 0.10 reversal loss and 0.05 other error, the tip and fixed guide clear by 0.27 and 0.22 mm respectively. A further 0.05 would put the guide below the 0.20 trial criterion. The cases measure sensitivity. Yield and reliability remain unknown.

### Electrical and alternate checks

Use the [12 V ±4% regulator specification](https://www.pololu.com/product/4016). Assume copper at 0.00393/°C near room temperature, per the [NIST tables](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31.pdf#page=49). At 80 °C winding temperature, +5% resistance, 11.52 V rail and 0.20 V additional path loss, predicted current is 139 mA or 191 ampere-turns, versus 192 mA or 263 ampere-turns at nominal room conditions. Temperature and drop are trial assumptions. There is no direct conversion to guaranteed force. Confirm allowed heat sinking and duty in the closed housing.

With 401.84 mA assumed supervisory load, 75% conversion efficiency and a 2.5 A design ceiling at 5 V, two simultaneous pulls get at most 3.934 W apiece before more margin. The 17 V operating point would require a different supply and about 2.86 A total. The 35 AWG 12 V point needs about 5.32 A. Do not overdrive or trade away independent release supervision. Verify transient and sustained current limits separately.

The [S-10-38](https://www.solenoidcity.com/solenoid/tubular/S-10-38p1.htm) body adds 5.4 mm of length. The [SOTUL010025 seller table](https://www.electromechanicsonline.com/products/SOTUL010025.asp) lists 0.29 N continuous or 0.52 N intermittent at 2.5 mm. A 1:1 drive requires about 0.639 N there even in the ideal gap model. Higher-power variants exceed the budget. The listed $47.53 small-quantity price is excluded. No alternate is a drop-in purchase.

### Supplier request ready for review

Please quote one engineering sample and four production units. Provide exact revision, dimensional drawing, STEP, tolerances, plunger interface and wire exit. Supply minimum pull-versus-gap from the seated condition through 3.30 mm or more at 11.32 V at the winding, under the proposed closed-housing heat path. State permissible winding temperature, duty, plunger return friction, life, cooling, current, cold start, attachment and delivery. Indicate if a different winding can meet the attached force schedule and simultaneous input limit. The 2 s case is for comparison only. Please flag every condition outside your ratings.

This request has not been sent. In supplier-curve.csv the first seven columns are calculations. The remaining fields are blank. Enter measured or guaranteed values only. Require coverage over the entire travel including uncertainty. Nearest-point extrapolation and missing data are unacceptable. The script, invoked as `python screen.py`, regenerates the blank forms. Work on copies.

[Phase 8 backup](https://github.com/robotica4us-collab/battery-vise-cell/tree/f6fc17481fa9387dd2284a8987844e443a23a1eb/v2/phase-8) includes the reviewed package and its 70 files. Main is unchanged.

---

## Phase 8 reference record

**Rev H · 21 December 2026 · Phase 8 · Interchangeable lock cartridge**

**Recommendation.** Test one removable lock on a dry bench before making either receiver. Use the same assembly at both ends of each vise drive. Two drives would use four. The geometry works as a packaging study. The proposed solenoid still has to pull the highest spring load when hot, and the lightest spring still has to drive the pin home when dirty. Do not buy four sets or release the shell on these results.

[Phase 7 backup on v2-hot-swap](https://github.com/robotica4us-collab/battery-vise-cell/tree/a6989fea48ef547488ecd3501863083bb7b02ad5/v2/phase-7) contains the 51 additions under v2/phase-7. The original archive matches the returned Git blob. Main was unchanged. Rev H is posted for review first. No physical trials, emails, purchases, machine actions, firmware changes or unattended operation occurred.

### Machining and parts

Use four turned designs. The upper guide serves as the guide bearing, seal carrier, lifting collar and retainer shoulder. The lower cup locates the solenoid and spring, with an external passage for the sensor flex. A single shouldered stop replaces the need for a separate optical flag and spring mandrel. A short sleeve couples that stop to the purchased plunger. No gear work. Four pieces per lock means 16 custom pieces of four types for the two drives, in addition to bought parts, wiring and the custom flex. There is no verified net reduction against the previous placeholder. The purchased solenoid counts once even though its moving tip is visible separately in CAD. K and B numbers in this section are local to this module.

| Feature | Proposed dry dimensions in mm | Manufacturing concern |
|---|---|---|
| K01 upper guide | Ø13.90 body, Ø15.84 × 2.23 flange, Ø4.08 bore on two lands, Ø4.80 relief, Ø7.50 boss | Turn, bore and finish the nose from common datums. Ease and inspect the entries. The lifting groove is Ø6.20. Test galling, the thin wall, any coating buildup and fork access. |
| K02 cup | Ø13.90 exterior, Ø11.40 × 5.80 register, Ø10.10 coil seat, Ø2.12 pilot passage | A small second setup cuts the flex recess and Ø2.30 cross-pin access. Raising the integral seat saves a loose preload shim. Inspect the remaining wall, lead clearance and bond line. |
| K03 stop | Ø4.00 blocking tip, Ø7.40 × 1.80 target collar, Ø1.60 guided stem | The upper guide and housing take side load. A ground tip with a tough core is a candidate. A slender stem and M1.6 thread concept demand runout and fatigue checks. |
| K04 link | Ø6.50 sleeve, Ø4.20 assumed socket, Ø1.50 × 6 cross pin | The step, thread and axle attachment need supplier dimensions. The thread is a plain cylinder in CAD. Test retention in the sleeve, pin migration and freedom at the plunger. |

Prefer a replaceable preassembled unit. K01 and K02 are shown as slip registers with an assumed retained joint. Consider a qualified retaining compound for a dry mock-up. Keep it away from the guide, optics and lead passage. The cup needs to stay captive in extraction. Verify a positive mechanical alternative, pull-out, vibration, heating and liquid compatibility before production. Do not rely on the modeled fits alone. Plan the cross-pin through-hole operation before closing the assembly. The flex needs its own installation jig, window alignment, insulation and restraint. The STEP models omit actual threads, bond, tooling, lead transitions, final finish and tolerance zones. First test K01 with a ground gauge pin and K02 with a dummy of the actual purchased can. Delay the heat treatment and wet design decision.

### Receiver and dry assembly

Coordinates remain at the vise face on the screw axis with positive Y toward the door and positive Z up. All working dimensions here are in mm. The two lock axes move from X ±48, Y 46.85 to **X ±46.22, Y 47.66**. Move both matching Ø4.70 slide holes. Keep the studs, guide screws, travel and external envelope unchanged. This is a matched revision of H01H and L01H. The earlier plate and fixture base are incompatible with the new centers.

- Use the top setup for a Ø14 bore to Z −25 from Z 44, with an interrupted cut into the side bay. A Ø16 counterbore seats the flange at Z 39.20. The internal ring groove spans Z 41.40–42.50. The [DHO-16](https://www.rotorclip.com/product/dho-16/) catalog gives Ø16.80–16.91 and 0.94–1.00 ring thickness. The modeled lip above the groove is 1.50 against the catalog 1.20 minimum. Confirm lug clearance, tool nose, groove radius, burr removal and actual seating. The solid ring envelope is deliberately simplified.
- A full-size ring groove at the original centers leaves 0.238 to the guide counterbore. Moving the axes to ±46.75, 46.15 reaches the electrical face seal recess. At the final location the old drill point breaks into the proposed pocket. Use **11.50 deep flat-bottom holes** for the two inner upper M5 cover threads at X ±43, Z 37. Thread mill to suit. The nominal 9.60 screw insertion leaves 1.90 for bottom clearance and runout. Check the actual fastener stack, thread depth, finish, torque and pull-out before releasing these features.
- With the full Ø16.91 groove envelope, the nearest distances are 1.323 to the guide bore, 1.205 to the contact face seal recess and 1.264 to a conservative M5 major cylinder. These are modeled material distances, with no proof of strength or ability to seal. Check shell deflection under misuse, cyclic contact and pull-out of the cartridge. The nominal Ø14 cut stays 3.53 from the closest capacitor. It does not enlarge the provisional 4.498 in forward projection. Clearance below 6 in is an upper bound. Measure both vise locations over full machine travel. The Rev F independent stud sensors remain a separate unresolved fit problem and their bores are absent here.
- The static [12 × 1 FKM ring](https://www.theoringstore.com/store/index.php?main_page=product_info&products_id=2988) sits in a Ø12.40 × 1.35 groove. The nominal radial height is 0.80, about 20% squeeze and 73% rectangular gland fill before stretch and tolerances. ID stretch is about 3.3%. Protect it from the retaining groove with an installation sleeve. Verify material, coolant compatibility, compression, edges and extraction. This ring seals around the stationary body only. The exposed moving tip has 0.04 nominal radial guide clearance and **no validated coolant barrier**. Test a low-drag scraper or labyrinth with drainage. Repeat the force and contamination trials with the real barrier. The seal and ring spaces in CAD are placeholders.

### Force and recovery

Use a [Gutekunst VD-005](https://www.federnshop.com/en/products/compression_springs/vd-005.html) as a measurement candidate. Its nominal rate is 0.072 N/mm and free length is 18.8 ±1.2. The catalog lists 4.25 dynamic stroke, 4.45 minimum dynamic length and 14.43 buckling length. The guide pilot is Ø1.60 under the listed Ø2.00 maximum mandrel. Verify end seating and lateral stability at the 12.00 compressed length. The rate is held fixed for this sensitivity. The published maximum-load tolerance cannot establish a force tolerance at our working lengths.

The moving CAD volume of the stop, link and axle is 422.42 mm³. Assuming 7.8 g/cm³ and adding the manufacturer’s 3 g plunger gives 6.295 g or 0.06173 N opposing upward return. The spring's own mass, acceleration, capillary effects, misalignment and side loads are excluded. At 17.00 installed length the shortest spring produces 0.0432 N. It can stall under gravity even in a clean guide. Raise the seat by 1.80, without changing outside length.

| Assumed free length | Return at 15.20 | Load at 12.00 | Net return at home with 0.030 N drag |
|---|---:|---:|---:|
| 17.60 | 0.1728 N | 0.4032 N | +0.0811 N |
| 18.80 | 0.2592 N | 0.4896 N | +0.1675 N |
| 20.00 | 0.3456 N | 0.5760 N | +0.2539 N |

The short case stalls if drag reaches about 0.111 N, even before allowing manufacturing variation. Use a calibrated force gauge and record the two installed loads for each spring. Record breakout and running drag in both directions at known temperatures. Characterize sensor flex, off-axis drag, residue and the influence of the proposed wiper. For a dry sample use 0.030 N as a provisional drag budget. For pickup compare measured low-voltage, hot force throughout travel with 1.5 × (highest measured spring load + worst measured opposing drag), taking no gravity credit. Require separate return margin and speed checks. The 1.5 factor is a design screen, with no safety rating.

[NSF SDT1020L](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) in the 38 AWG 62.6 Ω ±5% winding remains unqualified. With the 20.0 spring case and 0.030 N trial drag, the proposed floor is 0.5634 N at initial pickup, 0.7362 halfway, and 0.9090 at full withdrawal. The curve is a **required load**, independent of the actuator's actual output. The catalog's typical 20 °C curve and seated holding rating cannot establish the hot minimum at the working gap. Obtain the exact energized and free geometries, armature play, lead routing, cooling requirement, thermal limits, operating voltage envelope, maximum duty, available stroke, pull curve and commercial lead time. Include the lost motion in this test. The Ø10 can, nose, cross hole, internal travel and heat path are approximations. Reject a short or weak sample. Do not increase coil voltage or weaken the return to make it pass.

### Position evidence and timing

- Measure actual tip height relative to the receiver deck independently of the plunger. With the prior +2.80 mm tip, a 3.20 mm pull left just 0.40 mm clearance. A 0.94 mm ring under the 2.23 mm flange stack can allow 0.13 mm float. A Ø1.50 cross pin secured in one member with 0.10 diametral play in the other can lose 0.10 on reversal. Deducting those losses left 0.17 mm, below the proposed 0.20 trial target.
- **Shorten only the tip of K03 by 0.15 mm.** The current CAD tip reaches Z 46.65. Nominal states are +2.65 engaged, 0.00 touching the displaced plate and −0.55 withdrawn. The same adverse losses leave 0.32 mm tip clearance, or 0.27 with 0.05 extra error. The fixed boss also needs checking. Its top sits 0.40 below the deck before 0.13 float, leaving 0.27, or 0.22 with the same 0.05 error. A loose pivot in both members can consume 0.20 instead of 0.10. Physical tolerances, guide lean and burrs still matter. The shorter engagement requires new checks of pin bending, bearing and wear. With 0.05 of adverse engagement error it leaves 2.60 before distortion or edge breaks. No increase in coil stroke is assumed.
- Trial record bands only, referenced directly to the deck. Screen engaged at ≥+2.50, true withdrawal at ≤−0.20 and contact near zero within ±0.05 when the slide covers the pin. Demand ≤0.05 total reference uncertainty and distinct, repeatable readings both ways. Treat every unclassified or inconsistent state as a fault. These are bench discrimination targets only. Minimum structural engagement and actual production thresholds still require analysis.
- Place two [Vishay VCNT2020](https://www.vishay.com/docs/80362/vcnt2020.pdf) packages per lock on a dry flex looking toward the collar at Z 35.95 and 32.75. The central radial gap is about 0.90. The maker's 1 mm flat mirror test does not predict return from a curved wet pin. Sample both directions across the stroke, check both emitters independently with dark readings, then test fouling, glare, stuck signals, shared supply loss and broken link. The optical pair can share a common failure. It may be unable to resolve the 0.55 touch gap and has no safety credit. Retain independent stud presence checks. No energized logic is included.
- For the separate slide position test use an external bench indicator parallel to +X on the left end face of C at Y 54 and Z 46. Its nominal X moves from −101.50 to −90.50. Zero against the actual closed stop. A bench indicator with at least 12 mm usable range and 0.01 mm graduation leaves room to compare 0, 6.50 and 11.00 in both directions. Locate the stand from A. Check actual backlash, seating and noise. A fixed production travel sensor remains open. Timing and coil current cannot establish these positions.
- Four 20 mA emitter branches use the full earlier 80 mA allowance if driven continuously and individually from 5 V. With the Rev G aged 100 F pair and two seconds of pull, reserve is 81.10 s at +80 mA, 76.88 at +100, 73.07 at +120 and 71.29 at +130. At +100 mA and four seconds it falls to 69.59 s. Include the reading electronics, travel sensor, faults and losses. The 72 s target is a design minimum. No timer is approved.

### Access, evidence and next decision

Keep service separate from a pack change. Review only under verified isolation with the battery absent, stored energy controlled and equipment secured. In the geometric access study the slide starts at +11.00 with both followers raised. Two shoulder-screw withdrawal volumes clear. Nine common plate lift positions clear as the two pins rise. The selected ring and its wire connection must be accessible before the cartridge can come out. Keep the other module installed. Use the guide collar to pull, never the moving pin. The rigid 66 mm upward swept envelope clears on either side with the other cartridge, motor, hub and seal in place. The lower flex edge finishes 2 mm above the deck and the highest tip at Z 112.65. Add working room for the operator and tools. The pack lift remains a separate clearance check.

Each 3 × 3 straight tail reservation near X ±50, Z −25 to −22 clears to Y 67. The disconnected plug, bend, heat shrink, bridge to that reservation, actual cover access and a safe extraction path for the harness remain unverified. A [JST GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) six-way plug is a dry trial candidate only. Plan two coil conductors and four for a shared optical supply, return and two readouts on an instrumented flex. Verify monitoring, removal, strain relief, connector cross-section and fault isolation. Neither electrical separation nor a wet connector is resolved.

- 18 STEP files round-tripped through CadQuery and FreeCAD. Ten internal poses each checked 78 solid pairs. The regenerated inert strip clears 11 poses. Interference challenges caught a retained ring, an installed slide and an individually raised stop at 0.50 travel on each side. These checks cannot establish strength, under-load clearance or reliable service. The STEP spring represents occupied space. The viewer uses a simplified helix.
- Rev G fixture owners replace A and C together and print two shorter F pins. Keep the H and J gauges. Check actual projection, since print resolution may mask the 0.15 mm change. The hand strip simulates geometry and uses no energized equipment. See the PDF record and source, procurement and test tables in the archive. The bench sensor candidates are alternatives to the earlier optical test parts. Avoid double-counting. Do not treat the previous priced subtotal as a complete price. Coil, flex, assembly, protective barrier and test costs remain open.
- **Next proposed phase.** Obtain or evaluate one exact actuator drawing and low-voltage force curve against this load line, then refine the end-play and moving seal design on a single dry test article. Require independent retention, full power-loss tests and measured clamp hold at least 30 minutes and the longest planned run. Retain the 15 s exchange goal, the 60 s fault case, the 72 s logic reserve and the 500-exchange validation target. Start with supervised, inexpensive parts. No live disconnect, automatic restart or unattended release.

---

## Phase 7 reference record

The previous plate travel study remains a reference. The Rev H lock axes, guided assembly, shorter upper cover holes and matched A, C and F supersede the corresponding Rev G geometry.

**Rev G · 21 December 2026 · Phase 7 · Release simplification and dry gauges**

**Recommendation.** Keep the two independent spring-applied stops. Try using the existing flat underside of the slide to hold them out of their holes after a short, separately verified withdrawal. This keeps one manual action, preserves the two blocking paths and avoids a crossbar, central pocket and extra guides. No new operating components have been added to the cartridge. No verified parts saving is claimed against Rev F. The two new gauges are only for the hand fixture.

**Record.** [Phase 6 is archived on v2-hot-swap](https://github.com/robotica4us-collab/battery-vise-cell/tree/d281531a944834124c2e7e3957f3715dca725fbc/v2/phase-6) at d281531. All 40 additions are confined to v2/phase-6. The returned ZIP blob matches the original. Main was unchanged. Phase 7 is presented for review first. No physical tests, supplier contact, purchase, powered release, control change or machining occurred.

### What gets simpler

| Vise-drive option | Proposed hardware and manufacturing impact | Decision |
|---|---|---|
| Hold both coils throughout a swap | Straight bores, two independent pins and two release channels. Holding for an illustrative 15 s consumes too much reserve in both 100 F cases. | Reject continuous hold through a normal exchange. |
| One actuator and a rigid bridge | Removes one actuator. Adds one bridge before guide, coupling, anti-rotation, sealing, independent protection and assembly details. Retains two guided stops. Adds a central pocket. | Reject for the first build. The primary piece count is unchanged even before adding supports. A stuck bridge can hold both stops down. |
| Two short pulls and the existing plate | Two independent stops run against the same flat underside after withdrawal. Zero added linkage pieces, no new plate features and no shell change for this idea. Verify actual slide position and pin position separately. | **Preferred bench concept.** The 6.50 mm position is a test point. No release timing or safety setting is approved. |

The proposed 102 × 6 × 3 mm bridge joins stops 96 mm apart. It translates down 3.2 mm. Its swept volume intersects the receiver by 3,159.78 mm³. That number describes overlap, not a finished pocket or measured machining time. Sufficient room for a cutter, guide, stops, linkage, seal, capture and assembly will take more space. The reviewed geometry uses the Rev E housing, Rev F reserve envelopes and no pre-existing stop cartridges. A centered pull overlaps the one-piece hub, motor, rear seal and two hub screws. Six of 25 mathematical pull positions at X = ±40, ±44 and ±48 mm avoid the other fixed components. All 25 require receiver changes. Pulling at one end also changes the guide reactions and can rack the bar. The actual spring and stroke loads remain unknown.

The [SDT1020L](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) remains a winding and space study. The two original stops can each accommodate the simplified body and tip proxy. That model omits the spring, captive guided load-bearing stop, coupling, sealing, wire exit and independent feedback. Require the supplier's minimum pull over 3.2 mm at low voltage with a hot coil. A seated holding force cannot establish pickup. A shared pull would have to overcome both returns, guide friction, seal drag and any off-axis loads. Its electrical comparison assumes that one coil can meet that demand.

### Plate travel and capture

1. In the centered model the two Ø4.00 mm pins extend 2.80 mm into separate Ø4.70 holes. One extended pin permits about 0.35 mm free travel before contact. Each side alone obstructs an imposed 0.50 mm position. Do not load the pins against the slide before retracting them. Verify both actual withdrawals and independent isolation before any controlled movement.
2. A 3.20 mm withdrawal puts each tip 0.40 mm below the nominal plate plane. The plate fully covers a centered pin at 2.35 + 2.00 = 4.35 mm travel. At this limit there is no spare edge distance. Use **6.50 mm** for the dry test. A nominal pin can rise 0.40 mm to touch the flat underside. This is a third position between retracted and extended. A two-state switch cannot establish all three states on its own. Logic and independent guarding must account for this intermediate condition and loss of evidence.
3. At 6.50 mm each head has about 6.61 mm² projected plate overlap compared with 23.77 mm² at home. The remaining overlap is only 28% of the initial projection. It is not a lifting capacity. At 9.00 mm only 0.53 mm² remains. Passage starts at 9.513 mm in the nominal centered model, before full alignment at 11 mm. **Support the pack before release and throughout exchange.** Test handle clearance, friction, metal pickup, galling, wear, edge break and loss of position at both stations.
4. On return, establish independent evidence of both actual seated studs, full slide closure, both stops engaged and correct guard and pilot states before permitting any restoration. If either stop rides the plate, there is no positive lock from that stop. Loss of power after the slide moves cannot be assumed to restore capture. A jam, ambiguous position, loss of support, stuck indication, broken link, missing head, contaminant, lost supply or timeout must maintain isolation, inhibit completion and require controlled local recovery. No automatic restart.

**Sensitivity model.** Each trial assumes ±0.20 mm local position error, ±0.25 mm indicated travel error, ±0.025 pin radius, ±0.05 bore radius and 0.10 mm edge relief. The ideal centered head passage is 11 − √(6.10² − 3.70²) + √(5.00² − 3.70²). For a permissive estimate use an effective 6.25 entry radius, 3.85 throat half-width and 4.85 head radius. Subtract 0.45 mm for adverse travel and registration. This gives 8.576 mm. Full flat contact is bounded from 4.975 mm. Allowing another 0.50 mm at either end yields a rounded-inward 5.48–8.07 mm test range. These are proposed sensitivities for a rigid square approach. Tilt, bow, distortion, clearance under force, uneven support, wear and actual sensor accuracy still need testing. The 256 corner combinations test the assumed geometry and do not represent statistical confidence or a production tolerance.

**Re-entry issue.** The current hole and pin have 0.35 mm nominal radial play. In the tight size case this becomes 0.275 mm. At ±0.20 mm simultaneous X and Y error, the possible diagonal displacement of 0.283 mm exceeds available play. At ±0.12 mm per axis, about 0.105 mm remains. Aim to locate both stop centers and holes from common datums, measure accumulated error at each end and check after service. Enlarging to 5 mm would add play, reduce edge material and increase impact travel. Keep Ø4.70 pending measurements. The dry fixture has its own clearance and cannot qualify production tolerances.

### Power and process timing

The [100 F Eaton pair](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-hv-supercapacitors-cylindrical-cells-data-sheet.pdf) stays inside the Rev F budget. Both cases use 31.5 F effective aged capacitance, 72 mΩ total, 0.5 mA assumed loss, 4.5 V initial voltage, 2.5 V loaded floor, 80% backup efficiency, 75% conversion, 12.48 V rail and 59.47 Ω per coil. The 5 V base includes 200 mA of supervision, the two probe channels and conversion overhead. The higher case adds 80 mA for possible diagnostics. The model uses a 5 ms integration step. Differences around 0.01 s from the earlier 10 ms model are numerical. Real delays and transfer transients require hardware measurements.

| Electrical case | Equivalent peak at 5 V with added diagnostics | Predicted reserve with added diagnostics |
|---|---:|---:|
| Two coils, 2 s | 1.779 A | 81.10 s |
| Two coils, 5 s | 1.779 A | 69.58 s |
| Two coils, 15 s | 1.779 A | 30.25 s |
| One coil pulling a hypothetical bridge, 2 s | 1.080 A | 84.99 s |

The shared actuator buys 3.89 seconds in the two-second illustration. Reducing the independent pair from five to two seconds buys 11.52 seconds. The modeled 72-second boundary lies between 4.37 and 4.38 seconds for two coils with the extra load. This is **not** a timer setting. A one-second combined delay and 6.50 mm/s of travel reaches the test point in two seconds. A two-second delay and 2 mm/s takes 5.25 seconds and gives only 68.62 seconds of reserve. Do not require an operator to rush. Test normal, slow, reversed, stalled and aborted motion, including retraction and all re-lock demands. If time or position is uncertain, retain physical support and verified isolation. Add independent travel measurement and its consumption to the budget unless suitable existing hardware is demonstrated.

### Test plan and next decision

- Use the printed strip away from the machine. Add H once and J twice. The 5.00 mm lip subtracts from the 11.50 mm home gap between base and slide ends. Each J sets 3.20 mm withdrawal. Measure all three dimensions. The assembly and recording sequence is in the review PDF. Prints have no springs or functional interlocks.
- Five STEP files reopened in CadQuery and FreeCAD. The dry model passed 11 nominal poses. The archive includes 46 two-sided pin and head coverage samples, 20 imposed pin-state challenges, 256 dimension cases and a 25-position actuator scan. A collision here means the rigid parts cannot occupy the proposed pose. It does not measure strength or stopping distance.
- Rev F pricing stands with both actuators unquoted. Avoiding the crossbar does not reduce the priced subtotal. The original one-stud sensor trial still precedes any choice of production guidance. No added gears, changes to the gripper or expansion beyond the provisional 4.498 in forward projection are proposed. Verify the actual space at both stations over full travel.
- **Next proposed phase.** Resolve one complete removable stop assembly and where travel is measured. Detail its independent return, guided load path, coupling, installed service access, switching thresholds and minimum pull test. Keep shell machining on hold. Preserve a 15 s swap goal, 60 s fault, minimum 72 s backup, 500 successful exchanges, independent loss-of-clamp safeguards and unpowered workholding for at least 30 minutes and the longest intended run. Supervised inexpensive cuts and a separate unattended-use review follow later.

---

## Phase 6 reference record

The following source and budget record remains in force except for the release comparison and explicit intermediate pin position added in Rev G.

**Rev F · 21 December 2026 · Phase 6 · Prototype sourcing and physical test plan**

**Recommendation.** First test one [AC1-AP-3A probe](https://www.automationdirect.com/adc/shopping/catalog/sensors_-z-_encoders/inductive_proximity_sensors/4mm_tubular/ac1-ap-3a) and one [Motion 11671827 shoulder screw](https://www.motion.com/products/sku/11671827) on the small printable saddle. The two catalog items total **$39.35**. Request a pull-force curve for the proposed actuator before committing to two guided stops. Preserve the purchased DAMIAO 48:1 drive, direct one-piece hub and captive slide. Keep all sensing, moving lock hardware and reserve cells fixed to the drive. Hold the receiver, cover, slide and pack blanks until sample, fit and safety reviews are complete.

**Status.** [Phase 5 is backed up](https://github.com/robotica4us-collab/battery-vise-cell/tree/ce64c7ef355c7a89950e42c929da9d36e3b434c8/v2/phase-5) at ce64c7e on v2-hot-swap. Its original engineering ZIP matches the archived Git blob. Main remains unchanged. Rev F is presented for review first. This is a desk study. No orders, vendor contacts, physical trials, machining, live exchanges or machine commands have been made for this phase.

### What to prove with the first $39.35

The Micro Detectors sensor is a 4 × 30.2 mm inductive cylinder with a normally open PNP output. The [supplier chart](https://cdn.automationdirect.com/static/specs/prox4mmac1.pdf) specifies 10–30 V DC and up to 10 mA unloaded. Use a protected, current-limited isolated 12 V fixture and compatible indicator or input. Keep the controller, 8S battery and machine disconnected. Full charge of the proposed 8S module is 33.6 V, above the sensor limit. A raw PNP signal also exceeds logic-level GPIO limits.

- The [sensing data](https://www.datasensing.com/eng/sensors/ac1/ac1-ap-3a/AC1-AP-3A-pm-3163.html) use a 4.5 mm square FE360 target. The rated 1.5 mm nominal distance becomes 1.21 mm operating distance for that target. Applying 0.66 × 0.90 for the low stainless factor gives a **0.719 mm estimate** for a flat target. A curved Ø10 × 5 mm 303 or 18-8 head, surface finish, roll, lateral error, surrounding 17-4 plate and aluminum bore can change the result. No guaranteed switching distance follows from this arithmetic.
- Evaluate lateral gaps at 0.30, 0.45 and 0.60 mm with the stud down and lifted 0.60 mm. Include 0.70 and 1.175 mm to characterize the existing tolerance problem. Confirm switch-on and switch-off, hysteresis, temperature, nearby chips and the empty well. Test the real head, without relying on the follower or a proxy attached to the tray. Verify the actual lot and socket dimensions. Check a completely removed head and a detached head left in the well. A sensor alone cannot prove that a head is attached.
- The old lateral play allowance ±0.325 mm plus proposed setting ±0.10 and radius ±0.05 gives a 0.225–1.175 mm gap at 0.70 mm nominal. Using a 0.45 mm set point on those guides risks 0.025 mm interference. **Any closer setting requires changed guidance.** A trial target of ±0.06 at the head, ±0.04 setting and ±0.05 radius gives 0.30–0.60 mm. Measure total displacement at the head including rotation. The estimates omit tip runout, yaw and variation in curved-target distance. Verify wear, temperature, debris and interchangeability. If adequate margin requires an impractical fit, change sensing method before revising the guide holes.
- Rev E has no probe bores. Each proposed probe interferes with the old receiver by 371.73 mm³. The proposed rear access at X = ±81, Z = 41.30, Y = 18.35 to 48.55 mm for the barrel leaves 0.65 mm above a Ø4.10 mm hole. A representative section clears the stud at nominal center. Test the web and drill reach, shielded field, retention, strain relief and sealing before any additional housing operation. The short lead is a placeholder. Prefer existing rear access over another setup if this survives testing.
- A nonconducting follower nose is a test option. Require both heads to disappear at removal, both to return on seating, correct pilot behavior and actual independent mechanical capture. A jammed follower, detached head, metal chip, shorted signal, disconnected wire or partial latch must never authorize motion. Continue independent workholding, stop and seating checks.

### Release actuator and connector decisions

| Function | Preferred trial | Outstanding evidence |
|---|---|---|
| Guided release | Two [NSF SDT1020L](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) pull samples per drive after a single force trial. Specify the **38 AWG, 62.6 Ω** winding, 12 V nominal at the continuous rating of 2.3 W at 20 °C. | Written availability, price, tolerances and minimum pull through 3.2 mm under hot and cold conditions. The holding rating of 300 gf applies seated. The 35 AWG winding would draw about 9.2 W at 12 V and is excluded. |
| Stop and return | Keep two separately guided, spring-applied Ø4 load-bearing stops and two passive followers. | A Ø10 × 20 body in the Ø11.6 seat leaves only 0.8 mm radial space. The 10 mm energized projection almost spans the distance to the slide. Prove linkage, return spring, stop shear, seal, feedback and capture at every partial stroke. The coil armature must carry no plate shear. |
| Alternate solenoid | Exclude [Adafruit 2776](https://www.adafruit.com/product/2776) as a direct substitute. | The [distributor](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2776/26744543) shows 4.2 mm stroke and an 11 × 12 mm section. The maker lists 3 mm at 80 g and 1.1 A at 5 V. Resolve before any redesign. The frame already exceeds the current bore. |
| Independent feedback | Try four [EE-SX1103 optical sensors](https://www.digikey.com/en/products/detail/aratas-formerly-omron-components/EE-SX1103/355306) on an externally powered, dry measuring rig. Use a separate [D2HW-BR203M](https://www.digikey.com/en/products/detail/aratas-formerly-omron-components/D2HW-BR203M/1811864) switch for the slide and one for jaw contact. | Two optical endpoints per guided stop. Measure the actual load-bearing member and compare to a displacement gauge. Neither the coil command nor an optical flag alone can establish safe retention. Check contamination, broken links and stuck signals. Final independent feedback is unpriced. |
| Pilot | Four [Mill-Max spring pins](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/0906-2-15-20-75-14-11-0/1147050) in two separate low-energy loops. | At 4.30 mm seating, ±0.15 mm error and 0.60 mm lift give a 5.05 mm worst case, past the 5.00 mm maximum. Test 4.00 mm seating for a 3.85–4.75 mm span inside the 3.60–5.00 mm catalog limits. Get approval for compression, preload, force, plating, wear and actual bounce. |
| Power | [SBS Mini](https://media.distrelec.com/Web/Downloads/_t/ds/B02265G3_eng_tds.pdf) B02265G1 and [1331-BK](https://www.digikey.com/en/products/detail/anderson-power-products-inc/1331-BK/10650602) for dry fit only. Use two contacts per housing. | No demonstrated blind-mate alignment, live breaking, sealing or early disconnect. Require positive isolation and no reverse current before either blocker can release. Keep the guard and physical support. Pilot contact separation comes too late to grant permission. |

### A longer reserve bank without a bigger shell

Choose a [Pololu 4016](https://www.pololu.com/product/4016) bench regulator as the common 12 V trial stage for the sensors and the 38 AWG coils. Budget and test independent monitored outputs, protective switching, input current limits, flyback, sag, startup, shorts and temperature. The module has input feedthrough when disabled. It cannot isolate either load. A single supply fault can impair both channels, so loss of valid power must force the inhibited state. The 2.5 A backup rating remains a preliminary independent screen.

The 60 F pair now gives only 63.81 seconds in the nominal 200 mA case with both probes, 5 mA input loads per channel, 85% intermediate conversion, 2 mA overhead and two seconds of release. At 150 mA base the nominal result is 77.74 seconds, but the higher-load trial gives 70.26. Never remove supervision to hit this current target.

Use two [Eaton HV1860-2R7107-R](https://www.newark.com/eaton-electronics/hv1860-2r7107-r/cap-100f-2-7v-edlc-th/dp/01T0106) cells as the next test candidate. The [Eaton envelope](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-hv-supercapacitors-cylindrical-cells-data-sheet.pdf#page=2) is Ø18.5 × 60.5 mm compared with Ø18.5 × 42 mm. Retain the axes at X = −66, Z = ±11 mm with Y = 18 to 78.5. Move E03, E04 and E05 forward 18.5 mm and reserve space for a headerless test boost module at Y = 95–100.59. These nominal bodies clear the existing shell and cover. Of 621 pairs checked, none had positive volume overlap. The 1.23 mm closest unintended clearance is at the upper cell and follower body. Verify actual vents, insulation, vibration supports, lead bend, heat, venting and removal path. Keep all cell forces off the boards.

| Both coils on | Additional 5 V load beyond 200 mA base | 60 F pair | 100 F pair |
|---|---:|---:|---:|
| 2 s | 0 mA | 58.26 s | 103.55 s |
| 5 s | 0 mA | 43.66 s | 89.02 s |
| 15 s | 0 mA | 10.33 s | 39.60 s |
| 2 s | 80 mA | 45.60 s | 81.10 s |
| 5 s | 80 mA | 34.01 s | 69.58 s |

The comparison uses 12.48 V, 59.47 Ω per winding, 75% intermediate conversion, 2 mA overhead, two 15 mA sensor channels, 4.5 V initial charge, 2.5 V loaded floor, 90% initial C, 70% retention, 72 mΩ total series resistance, 0.5 mA loss and 80% backup efficiency. The higher 80 mA case illustrates four optical emitters at the [20 mA test current](https://omronfs.omron.com/en_US/ecb/products/pdf/en-ee_sx1103.pdf) only. External instrument power is excluded from the baseline. Add any final feedback current. The 100 F pair reaches the 72 s boundary at 8.48 s coil time, or 4.37 s with the additional load. Neither value is an approved timeout. Measure the entire exchange waveform, power loss during motion and forced faults. Revalidate the regulator and cell voltages under all conditions.

A nominal 50 F equivalent bank stores **506 J** at 4.5 V. Obtain supplier approval before adapting a demo board. Verify safe charging, individual balancing and overvoltage control, overcurrent protection, transfer dynamics, thermal behavior, service isolation, verified discharge and containment. No energized battery test is authorized by these results.

### Prototype budget

Prices are US catalog observations through 21 December 2026. The controller retains the 20 December estimate. Stock counts can change. Recheck order quantities and terminal choices. The two larger cases use one shared charger, one setup adapter and the 100 F bank for each drive. The small trials are subsets and should not be added again.

| Scope | Priced items | Open rows |
|---|---:|---:|
| Single stud and probe | $39.35 | Fixture and instruments assumed available |
| One dry layout with four screws | $113.42 | 3 lock lines, additional tooling and fabrication |
| One DX6 drive, two packs | $922.89–$939.39 | 16 |
| Two DX6 drives, three packs | $1,580.65–$1,605.40 | 16 |
| Optional shared evaluation boards and four optical probes | $381.19 | Once only |

[Newark](https://www.newark.com/eaton-electronics/hv1860-2r7107-r/cap-100f-2-7v-edlc-th/dp/01T0106) showed 26 of the 100 F cells at $15.29 and a standard lead time of 20 weeks. A [UK-fulfilled listing](https://www.newark.com/eaton-electronics/hv1860-2r7107-r/supercapacitor-100f-2-7v-can/dp/89AK3215) showed $12.38 each before delivery costs. The US comparison uses $15.29. This adds $14.26 per drive over the earlier 60 F pair. The [8S pack](https://www.batteryspace.com/custom-li-ion-18650-battery-28-8v-3-0ah-86wh-20a-rated-1x8s-s-18650-hg2.aspx) was listed at $169.95–$178.20 with 5–10 business days lead time. Confirm the exact variant, approved charging method, behavior on faults and limits for current returned by the motor. The [servo listing](https://store.foxtech.com/dm-j6248p-2ec-mit-driven-brushless-servo-joint-motor-for-robotic-arms/) needs written confirmation of availability, electrical behavior and revision.

The purchasing file carries quantities, supplier links, overrides and unpriced groups for stock, controls, locks, pack integration and other hardware. The priced rows exclude engineering, shop time, machining, fixtures, gauges, filament, spares, freight, tax, commissioning, CNC integration and safeguards. Gripper and existing vises are outside this phase. No calculated figure is a complete installed price.

### What must pass next

1. Use the one-stud fixture, then the original inert two-stud strip. Reject false presence under jams, missing heads, chips and electrical faults. Prove separation and independent attachment evidence with worst-case tolerances.
2. Obtain a sample quote and test minimum pull, return, retention and timing. If adequate margin or a practical machining path is missing, revisit the lock before finalizing H01E and P01E.
3. Prove at least 72 seconds under the actual service load including relocking, a 60-second fault, 15-second normal exchange and 500 repeat exchanges. Maintain independent stop, source isolation, support and deliberate local re-arm. Preserve diagnostics and prohibit automatic restart.
4. Verify full travel at both stations and safe service access including the nominal 4.498 in front projection, 5.188 in installed height above the vise base and 8.338 in with a trial lift before hands. The assumed less-than-6-inch front space is unmeasured. Verify retained force unpowered for at least 30 minutes and the longest intended run. Prove inexpensive work under supervision first. No unattended use follows from this design review.

---

## Phase 5 reference record

The following Rev E notes describe the archived slide. Rev F supersedes the capacitor choice, pilot setting trial, sensing plan, actuator winding and prototype cost. The earlier geometry remains a fit reference.

**Rev E · 21 December 2026 · Phase 5 · Captive battery slide and release interlock**

**Recommendation.** Prove one straight captive slide on a full-size inert strip before cutting the drive or cartridge. Use two downward-facing studs on the pack. Reuse the same shoulder screw as both fixed slide guides. Put the moving lock equipment on the drive so that a replacement cartridge has no knobs or loose retainers. Retain the purchased 48:1 joint, drive coupling, guide cover and removable lid. The existing spindle gripper remains unchanged.

**Status.** The [Phase 4 archive](https://github.com/robotica4us-collab/battery-vise-cell/tree/7b2b76a9448b575bfc984faa4402a628a7909bbd/v2/phase-4) is backed up on `v2-hot-swap` and verified against the original ZIP. Main was unchanged. Phase 5 is here for review first. No production machining, purchases, hardware tests, controller changes, live swap, machine operation or unattended use have been authorized by this study.

### Why the slide is worth testing

The previous design used two knobs, two receptacles and twelve small screws per installed set. One slide plus two studs and two guides makes five primary retention pieces. Two proposed spring followers and two independent blocking assemblies add four functional units before their internal components, sensors, seals, attachment hardware and wiring. The reduction from 16 to 5 applies only to the core retention group. Count the complete assembly after selecting hardware.

| Scope | Earlier knobs, seats and screws | Slide, studs and guide screws | Additional proposed follower and blocker units |
|---|---:|---:|---:|
| Single drive, one pack | 16 | 5 | 4 |
| Single drive, two packs | 24 | 7 | 4 |
| Two drives, three packs | 40 | 12 | 8 |

A mechanically retained cartridge needs stable contact pressure, reliable isolation and an operator-supported lift. The flat plate only captures the heads. It has no ramp to generate a specified preload. Do not reuse the Rev C closing-force calculation. Verify the available hand force against return springs, seal reaction, connector insertion and retention friction. Keep the dual fasteners as a fallback if clearance, robustness or availability rules out the slide.

### Current geometry and manufacturing consequences

Coordinates are in assembly millimeters from the vise screw at the front face. X is across the vise, Y toward the door and Z upward. Positive X opens the plate. The seated deck is at Z = 44 mm.

| Part | Revision and shop intent | Points to check |
|---|---|---|
| H01E | Replace knob receptacles and their small tapped holes with vertical guide, follower and blocking bores. Reserve the pilot next to the dry power connector. Reuse the existing top setup. | The lock bores open toward the electronics bays. Detail cartridge retention, support, drainage, isolation, drill ends and seals. No unsealed path to the controls. |
| P01E | Mill one open transverse relief and two guide-head clearances from below. Leave the stud supports, grips and two low anti-reversal lands integral. Increase tray height 9 mm. | The nominal envelope is 198 × 109 × 47.5 mm. A 2 × 4.5 × 8.25 in starting blank is provisional. Verify the entrance radii, fixture allowance, bottom thickness and 6 mm thread engagement in aluminum. |
| L01 | One slide in proposed 17-4 PH stock, 192 × 21.25 mm with 4 mm web and 11.5 mm total height at the integral end pads. A 5/8 × 1 × 7.75 in blank leaves finishing allowance. | Support the thin web. Check end-pad access, pinching, debris, edge breaks, radii, lubrication and wear. Define heat treatment, straightness, surface finish and loading before making metal. |
| L02 | Place studs at X = ±81, Y = 54. Use the same nominal screw for guides at ±58, Y = 54. Shoulder Ø6 × 8, head Ø10 × 5, thread M5 × 0.8. | A simplified thread core is used in CAD. Check shoulder seat contact, fillets, shank hardness, thread pullout, repeatable retention, head shear and tool access. |
| H02C, H03, P02 | Retain the earlier cover, hub and lid shape. Raise the lid, seal, controller allowance and module with the taller tray. | The cover still locates both guides. Prove interchangeability after servicing it and across the two vises. Verify that the current pack and charging cradle remain compatible. |

- The front projection remains 114.25 mm or 4.498 in, measured from the vise face. Top height increases to 5.188 in from the vise base. With the trial 80 mm lift, allow at least 8.338 in plus hands, tilt and any additional hardware. Less than 6 in in front does not guarantee clearance. Check both stations through full travel and confirm safe access at each slide end.
- Estimated mass for the removable tray, lid, two studs and nominal module is **1.295 kg**, up from the 1.201 kg partial comparison in Rev C. Exclusions include seal, power contacts, control electronics, cables and lid hardware. The modeled subtotal has its Y centroid at 65.23 mm. At an illustrative net uplift of 3g about the rear edge at Y = 3.5, the required total stud reaction is about 46.6 N before seal reaction, follower force, off-axis load, shock or safety factor. This is a demand example only. Verify the actual support footprint and strength under multiple load directions.
- Both reversed guide positions cleared an early tray after the old knob mounts were removed. Retaining two low lands prevents that regression without adding components. The revised model obstructs both pins at a 12 mm stand-off in all nine centered and ±1 mm XY offset cases. Tilt, larger misalignment and first contact with real pins still require tests.
- The power board space E06 originally intersected the right follower by 267.55 mm³. E06 now occupies Y = 79–91 mm in the forward cavity, leaving 19.1 mm to that follower and 4 mm to the cover. The left follower has about 1.23 mm to the upper capacitor body. Verify leads, brackets, insulation and temperature before committing.

### Retention, trapped release and independent evidence

1. Confirm the machine is stopped by an independent means, retention of the work is proven, no motion is pending and the reserve is ready. Support the pack before releasing either side. Keep commands and M-Fin suppressed throughout service.
2. Inhibit both motor paths and prove decay of stored energy. Transfer controller power to backup. Open the monitored pilot electrically while the studs remain captured. Verify both contact halves, current, voltage, sensor health, output isolation and no reverse feeds. Actual limits, dwell and safety architecture remain to be validated.
3. Only after the proofs are valid may the two independently spring-applied blocks withdraw. A single pin still extended obstructs the plate at 0.5 mm travel in the rigid model. Verify both retracted states before permitting transfer. Account for loss of power at every position. A spring over a solid portion of the slide may bear on the surface without re-entering its hole. Keep isolation latched if the plate has moved. Provide a physical support and protection against early separation.
4. Translate the plate 11 mm. At nominal alignment a head can pass at about **9.51 mm**, before full travel. The 12.2 mm entries and 7.4 mm throats leave 1.1 mm radial entry clearance, 0.7 mm nominal neck clearance and 1.3 mm head overlap per side. Verify manufacturing tolerance, rotation, side load and guide play. A 0.70 mm transverse offset consumes all nominal neck clearance.
5. Lift vertically. Two Ø9.5 mm spring followers rise about 7.7 mm in separate wells. A raised follower in the opening blocks closure after roughly 1.87 mm of return. **Dangerous counterexample.** A missing stud and a follower jammed low allow apparent closure. Verify each actual head with evidence independent of follower position. Confirm return and transition plausibility every exchange. Missing, stuck or contradictory evidence prevents energization and automatic restart.
6. After supported insertion, require positive seating, full plate travel, actual head proof, both blocking pins extended, pilot health and dry intact contacts. Restore the source by limited start only after the physical guard conditions are met. Retain the Rev D inspection, reserve, force, position and deliberate re-arm requirements. Do not resume a previous job. A true maintenance action follows the site's [energy isolation procedure](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147).

The evidence study classifies 32,768 combinations of 15 assumed checks. It illustrates the initial release and seated-state conditions in isolation. It does not monitor the sequence, actuate hardware, certify safety or authorize source power. Independent supervision must continue before, during and after service. A machine safeguard is still required for loss of clamp integrity during cutting.

### Tolerances, commercial hardware and energy

- Nominal axial play is 0.20 mm at the retaining stud and 0.15 mm at the guide. With a catalog shoulder length from 8.00 to 8.05 mm and illustrative ±0.05 mm variations in stud seat, guide counterbore and slide thickness, 32 combinations give 0.20–0.60 mm total movement. Include slide bow, gasket forces, wear and contamination in a physical test. At the worst modeled corner, the illustrative pilot would have only 0.10 mm travel left. Reduce lift or change the contact before environmental qualification.
- **Shoulder screw.** The [Accu SSH-M5-8-A2 geometry](https://accu-components.com/us/metric-socket-shoulder-screws/10395-SSH-M5-8-A2) is the sizing reference. That listing indicated out of stock. [Motion 11671827, MFR 01672492](https://www.motion.com/products/sku/11671827) showed stock at $3.85 each with matching primary head and shoulder dimensions. [MSC](https://www.mscdirect.com/product/details/01672492) lists the same identifier. The Motion key-size entry appears inconsistent. Confirm socket, shoulder tolerances, fillets, thread reach and material from a drawing or sample. Allow $15.40 for four, $23.10 for six or $38.50 for ten before freight and tax. The amounts cover only the shoulder screws.
- **Pilot.** Four [Mill-Max 0906-2-15-20-75-14-11-0](https://www.mill-max.com/products/datasheet/pinsrecs/0906-2-15-20-75-14-11-0) spring pins are candidates for two low-energy diagnostic loops. [DigiKey](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/0906-2-15-20-75-14-11-0/1147050) and [Mouser](https://www.mouser.com/ProductDetail/Mill-Max/0906-2-15-20-75-14-11-0?qs=0Yv9N841VHWTMTRKhI9oxQ%3D%3D) showed stock. The nominal 4.30 mm working height is 0.70 mm below the 5.00 mm maximum. Keep the cartridge side to protected targets. The interface uses a 12 × 14 mm trial recess in each part, with 2.65 mm between the modeled pilot insert and power seal outline. The dry connector still has no verified sealing, first-break sequence, lead exit or qualification for blind mating. No reliance on late pilot separation to disconnect current.
- **Blockers.** The first socket crossed a cover tap. The second cleared the tap but an axial [NSF SDT1020L](https://nsfcontrols.co.uk/wp-content/uploads/SDT-1020L-REV02.25.pdf) body hit both motor fasteners by about 37.95 mm³ each. Revised axes at X = ±48, Y = 46.85 clear the cover tap proxy by 2.68 mm. The simplified energized Ø10 × 20 mm body with 10 mm projection has 0.8 mm radial space in the revised bore. This only screens the body and tip. The guided load-bearing stop, spring, coupler, seal, cable route, driver, independent feedback and physical retention remain open. The [family page](https://nsfcontrols.co.uk/products/solenoids/tubular-solenoid/) provides a sample drawing route. Confirm actual coil options and availability by quote. Do not put slide shear directly on a bare solenoid.
- **Energy.** The Rev D aged model used a 2.5 W extra pulse for two seconds. With 200 mA of controller load, two 2.3 W coils and an illustrative 85% intermediate converter, the equivalent peak is 1.282 A and the predicted duration becomes 92.39 s. Two 4.6 W coils give 2.365 A and 80.52 s. Two 9.2 W coils would exceed the [2.5 A backup screen](https://www.analog.com/en/products/ltc4041.html) at 4.529 A. At 250 mA logic load, the 4.6 W pair yields just 63.97 s. The two-second pulse and efficiencies remain assumptions. Check starting pull at 3.2 mm travel, temperature, supply droop and field duty. Rated holding force cannot establish pull-in performance.

### Test record and next decision

The package includes eight STEP files re-imported in two CAD engines, 47 collision-free nominal poses, 23 intentional challenges or counterexamples and seven checked printable mesh files. Tests in the archive are calculations and geometry checks. The fillable record has no physical results. Use the full-size strip on a desk. The loose filament keepers and manual pins are fixture aids only.

**Next phase proposal.** Qualify the two stud sensors and two independently guided locking assemblies against actual sample load, stroke and available current. Confirm whether hands can reach both slide ends on each machine station. Require direct seat evidence and a supported lift even if one return jams. Preserve the target of 15 seconds for normal exchange, fault at 60 seconds, demonstrate at least 72 seconds logic reserve on a test fixture and complete 500 successful exchanges. Later validate force retention with power off over 30 minutes and the longest run, then prove inexpensive parts under supervision. Unattended operation remains a separate review.

---

## Phase 4 reference record

The Rev D review below is archived. Rev E supersedes the two-knob release proposal, the pilot packaging conflict, the E06 board position and the earlier nominal release pulse estimate. Previous unresolved power, control and machine risks remain open.

**Rev D · 21 December 2026 · Phase 4 · Electrical architecture and fault recovery**

**Recommendation.** Keep the purchased 48:1 DAMIAO drive and the direct hub. Back up the fixed controller, radio, status sensors and required supervision from two series 60 F capacitors. Stop the machine for a pack exchange. Independently verify that the vise holds with the motor de-energized, the motor bus has discharged and the battery output is isolated before the operator can touch the knobs. Hold both mating parts for the pilot and guard review.

**Status.** The [Phase 3 package](https://github.com/robotica4us-collab/battery-vise-cell/tree/18079bc33e62a8a74dbec1d45fbd5fc1706f2297/v2/phase-3) is backed up on `v2-hot-swap`. Main is unchanged. Phase 4 is presented here before its GitHub backup. Work covers one DX6. The gripper and second drive are unchanged. Results are catalog reviews, geometry checks and software models. There are no hardware measurements, live controls, orders, machining release, production electrical drawings or unattended-operation approval.

### The decision that affects the shop

- **Keep the housing pockets.** The six new volumes fit the Rev C assembly without adding a pod. Two [Eaton HV1840-2R7606-R cells](https://www.eaton.com/us/en-us/skuPage.HV1840-2R7606-R.html) use the [maximum body sizes](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-hv-supercapacitors-cylindrical-cells-data-sheet.pdf#page=2) of Ø18.5 × 42 mm, with 3.5 mm between cans, 3 mm to the board and 3 mm minimum to the receiver. Keep a 36 × 48 × 1.6 mm board outline, 25.4 × 25.4 × 9.9 mm converter and a 32 × 8 × 8.4 mm backup allowance on the same side. The opposite bay reserves 34 × 44 × 12 mm for motor switching. Confirm capacitor lead strain, vent room, fastening, case insulation, spacings, cable bend, radio, controller, fuse, dissipation and repair access. The evaluation boards remain external test equipment.
- **Revise H01C and P01 together.** Removing power from the motor alone leaves a current path through the 5 V converter. The dry [SBS Mini](https://media.distrelec.com/Web/Downloads/_t/ds/B02265G3_eng_tds.pdf) model has only two power poles. Add a monitored pilot function that opens before release while the main contacts remain seated. Prefer one purchased, shrouded and keyed sealed connector with correctly sequenced auxiliary contacts if it fits. Keep a separate sealed insert as the alternative. Check sample tolerances, first/last contact timing, rating, strain relief, drainage and coolant protection.
- **No pocket geometry is authorized.** A 12 × 14 × 19 mm test volume at X = 27, Y = 26 and Z = 37 to 56 mm overlaps H01C by 1,151.96 mm³ and P01 by 658.27 mm³. The ideal lower bound to the Ø78 mm bore is 3.54 mm before wire clearance. Clearances to the seal outline, pack electronics and module are 2.5, 3.0 and 7.5 mm respectively. Recheck ligament, pilot terminal routing and sealing with a selected part. Use existing face setups if possible. The separate STEP overlay shows the conflict. The 525 clear body checks exclude this overlay.
- **Minimize release parts.** Study one captive spring-locked bar trapping both knob rotations. Include a retained lift support, independent proof of each lock and positive prevention of early release under credible single faults. Use the first guarded service action to open the pilot while access remains blocked. Check that no unexpected signal, lost power, software crash or contamination can allow unsafe separation. Revisit the moment and gasket calculations in Rev C for every added part. This guard and its actuator have yet to be designed. A two-second pulse in the energy model does not establish a safe latch.
- **Envelope.** Current drive reach stays 4.498 in before any new release hardware. The available minimum remains unknown despite the less-than-6-inch estimate. Check both stations, closed door, full travel, hand room above the pack and the tool and spindle sweep. Rev C service and interference checks still apply.

### Power paths and default behavior

1. In each cartridge, retain the [PR-CU-R484](https://www.batteryspace.com/custom-li-ion-18650-battery-28-8v-3-0ah-86wh-20a-rated-1x8s-s-18650-hg2.aspx) only as an 8S, 28.8 V nominal, 3 Ah candidate. Full charge is 33.6 V. The protection circuit limits maximum discharge to 20 A. Its listed 16 V cutoff is an emergency boundary. Confirm actual temperature, harness, protection and charging data. Add coordinated fuse protection, a local low-power supervisor upstream of the output disconnect, bidirectional current blocking, limited startup and independently verifiable isolation. A loose pack defaults off with protected terminals. A separate, keyed off-machine charger must respect pack limits and cannot leave exposed live power pins.
2. Route power through a verified, guarded contact pair to two fixed branches. Put the logic supply upstream of the motor switch. Check the [THN 15-4811WI](https://www.tracopower.com/model/thn-15-4811wi) isolated 18–75 V input, regulated 5 V, 3 A supply with temperature derating. Evaluate remote shutdown as a transfer request. Verify backup takeover under load before opening the pilot. Remote shutdown may still draw current. Confirm the actual pack-side switch state, current and both contact voltages separately. Prevent phantom power through USB, CAN and any sensing returns.
3. The [DC2642A-A](https://www.analog.com/media/en/technical-documentation/user-guides/dc2642a_ug-1320.pdf#page=1) requires a regulated 4.7–5.5 V supply. Keep all 8S conductors away from that input. The nominal power-fail level is 4.7 V and default input limit is 2.5 A. The nominal 5 V source therefore allows only 0.3 V or 120 mΩ at that current before including ripple, wiring drop, component tolerances and thermal drift. Characterize the [LTC4041](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4041.pdf), disconnect devices, reverse leakage, cell balancing, output voltage, thermal behavior and recharge time. Qualify an alternate cell pair on a protected fixture under the manufacturer’s limits. No direct connection of a charged bank to the board.
4. Use the [TPS48111Q1EVM](https://www.ti.com/lit/ug/sluuck8a/sluuck8a.pdf) in place of the TPS48110Q1EVM for a separate motor branch evaluation with a dedicated precharge input. Both paths must default off and remain independently inhibited during service. Select latched faults and prevent auto-retry. Verify high-side switch design, external MOSFET limits, reverse behavior, discharge time, regenerative energy absorption, thermal limits, surge protection, current feedback and short-circuit response. Specify independent shutdown and containment for a stuck switch. No evaluation board is a complete protective function.
5. Close the local low-energy, monitored pilot only after proper engagement, both mechanical locks and the guard are verified. Check for a short, bypass, broken conductor or contradictory indication. An independent, current-limited startup path must allow cold boot under these conditions while the motor stays inhibited. Avoid requiring the unpowered controller to authorize its own startup. On reset, discard previous permissions, treat workholding as unknown and require controlled inspection.

### Exchange sequence and operator experience

| Stage | Required condition | Operator feedback or response |
|---|---|---|
| Request service | No motion pending. Independent machine stop, independently proven retention, both locks secured and reserve sufficient. | Display the actual reason for a wait. Suppress new jobs and process completion. |
| Isolate drive | Block motor and precharge, verify no motion and discharge, check reverse paths, request converter shutdown and confirm stable backup. | Start the timer at transfer. Both knob rotations remain blocked. |
| Isolate pack | Open pilot while seated. Independently verify output isolation, no residual unsafe current or voltage, and valid sensors for a validated interval. | Only after all proof may the guard permit access. Require physical retention if proof fails. |
| Exchange | Pack supported, power path dead, contacts dry and intact. Maintain pilot isolation until replacement is seated and secured. | Aim for 15 s to stable source restoration. At 60 s latch a fault. Preserve isolation even if access is already open. |
| Restore | Confirm both locks, pilot and guard. Limit startup, confirm source, recharge and health, then recheck actual force and position. | Local re-arm is a separate deliberate action. No restart, movement or automatic completion. |
| New operation | Fresh matched station and job request, recipe and machine permission. Verify motion outcome, power-off state and fresh force and position evidence. | Record a single matched result. A timeout, duplicate or changed job must never complete a different request. |

A contradictory proof, brownout or stale request prevents automatic recovery. Preserve mechanical isolation or trap the seated pack as appropriate to the actual position. Release under fault needs an approved energy-control procedure. Establish physical voltage, current, dwell, residual-energy and sensor-failure thresholds with calibrated independent instruments. A lamp, elapsed time, CAN silence or zero load current by itself cannot demonstrate safety.

### Energy and current estimates

The offline study solves **I × (V − I × R) = P / efficiency** and subtracts **(I + losses) × Δt / C** from internal voltage in 0.01 s steps. Start at 4.5 V and stop at a provisional loaded stack level of 2.5 V. Each case below adds 500 mA at 5 V for the first 2 s. Replace the assumptions with measured controller, radio, sensor, release and diagnostic traces. Repeat at the lowest permitted reserve and across temperature. The pulse is a fixed example. Its actual timing and duration can alter the result.

| Storage pair | Series F | Pair ESR | Efficiency | 200 mA | 250 mA | 300 mA |
|---|---:|---:|---:|---:|---:|---:|
| Stock demo, optimistic | 5 | 0 mΩ assumed | 85% | 24.75 s | 19.80 s | 16.50 s |
| Two new 60 F cells | 30 | 36 mΩ | 85% | 171.49 s | 136.89 s | 113.81 s |
| Two aged 60 F cells | 18.9 | 72 mΩ | 80% | 98.46 s | 78.36 s | 64.95 s |

The stock board would deliver 29.75 s at 200 mA without the pulse in this simplified model. The aged case applies 90% initial capacitance and 70% retention with twice initial ESR. The 60 F cases include 0.5 mA extra loss. The target steady service load is 200 mA. The proposed acceptance screen adds 20% time reserve to 60 s. At 300 mA the aged case misses that 72 s goal. A fully charged 30 F bank at 4.5 V stores about 304 J, including energy below the assumed cutoff. Provide protected discharge and verify safe stored energy before handling. A ready indication needs cell balance, health and reserve validation. A timer alone cannot establish it.

At the [DAMIAO catalog](https://www.worldrobotconference.com/profile/robot/download/2025/06/30/%E8%BE%BE%E5%A6%99%E7%A7%91%E6%8A%80DAMIAO%20-%202025%E5%B9%B4%E4%BA%A7%E5%93%81%E9%80%89%E5%9E%8B%E6%89%8B%E5%86%8C_20250630192546A441.pdf#page=15) 24 V example, screen 16 A of assumed motor DC current plus 5 V × 2.5 A / (24 V × 0.87) for the converter. The resulting 16.60 A leaves only 3.40 A to the listed protection limit before other loads. Confirm the interpretation of the motor current with the vendor and a DC trace. At 120 mΩ total source and connection resistance, 28.8 V becomes 26.81 V. A 25.5 V open-circuit reading becomes 23.51 V and fails the provisional 24 V screen. The corresponding 25.99 V open-circuit crossover lacks design margin. Set no voltage threshold from this example. Measure peak and regenerative current, aged and cold resistance, precharge and auxiliary loads, release reserve, heating and PCM behavior.

The 30-minute machining objective is separate. At the assumed 1 W steady logic load, 30 minutes would consume 0.50 Wh at 5 V, or roughly 0.575 Wh at 87% conversion before other loads. Measure efficiency at the actual low load. Integrate battery-side power for clamp, longest cut, release, idle, recovery and cold reserve before making a cycle-count claim. The capacitors provide no sustained clamping power.

### Software and machine interface review

- [Drive I/O and power switching](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/drive.ino#L17-L49) share a pin between the pushbutton and battery measurement. The existing 100 kΩ and 10 kΩ divider gives about 3.055 V at 33.6 V before tolerances or transients. Separate service input, protected calibrated analog channels and independent checks. The old 20 ms control pulse followed by a floating input is unsuitable for a maintained, supervised motor inhibit.
- [Existing voltage settings](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/motion.h#L38-L47) of 20.4, 19.2 and 16.5 V cannot serve as the selected drive’s 8S limits. Preserve the [unknown state on interrupted motion](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/motion.h#L80) and invalidate stale clamping records on reset or service. The [shutdown query](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/motion.h#L168-L176) can detect an answering joint. It cannot prove disconnection.
- [Haas M-Fin](https://www.haascnc.com/service/codes-settings.type%3Dmcode.machine%3Dmill.value%3DM24.html) completes a waiting process request. Withholding a later reply cannot stop an ongoing cut. Confirm actual control options and an independently validated protective machine response to lost retention, power, communication or sensor validity. Follow [Haas machine guidance](https://www.haascnc.com/service/online-operator-s-manuals/mill-operator-s-manual/mill---safety.html) and the site’s [hazardous-energy procedure](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147). Do not treat a battery exchange as isolation for maintenance. No machine commands or firmware changes were made.

### Bench sourcing and evidence

| Shared trial item | Qty | Listing subtotal |
|---|---:|---:|
| [THN 15-4811WI](https://www.digikey.com/en/products/detail/traco-power/THN-15-4811WI/9383331) | 1 | $45.92 |
| [DC2642A-A](https://www.digikey.com/en/products/detail/analog-devices-inc/DC2642A-A/9557976) | 1 | $141.23 |
| [HV1840-2R7606-R](https://www.digikey.com/en/products/detail/eaton-electronics-division/HV1840-2R7606-R/3878070) | 2 | $16.32 |
| First logic trial | | **$203.47** |
| [TPS48111Q1EVM](https://www.digikey.com/en/products/detail/texas-instruments/TPS48111Q1EVM/17797894) | 1 | $232.96 |
| With motor-switch evaluation | | **$436.43** |

US distributor listing snapshot. Verify stock and price at order time. Shared bench items exclude tax, freight, battery, motor, protection and interface hardware, lock mechanism, fixtures, tools, enclosure production and labor. Keep the earlier whole-cell estimates separate. The test pair replaces the demo cells in a separately engineered qualification setup. It is never added in parallel without a design review.

- All three STEP files passed CadQuery and FreeCAD re-import. The six body checks cover 510 comparisons with existing geometry plus 15 internal pairs. The pilot has its own two-conflict record.
- The offline rehearsal passed 656 transition comparisons, including 14 steps on the complete route, missing proofs, reset and stale messages, invalid order, timeout and duplicate completion. Independent voltage-domain integration reproduced 42 time-domain cases within 0.008 s of the rounded data. The 15-case voltage sweep is a resistive approximation. All physical tests remain open.
- **Next phase proposal.** Confirm the connector and locks by sample, develop a physically captive release using inert mock-ups, and characterize 5 V transfer on an isolated instrumented fixture. Keep H01C and P01 on hold. Later gates include proving the full operating range and safe release, 500 fault-free controlled exchanges, physical clamp-force retention through 30 minutes and the longest planned job, and attended cutting on low-cost representative parts. Unattended use requires separate machine-level validation.

---

## Phase 3 reference record

The original Rev C text below records the earlier mechanical study. Its GitHub backup is complete. Use Rev D for current power, contact and release decisions.

**Rev C · 21 December 2026 · Phase 3 · Removable battery cartridge and fixed dock**

**Recommendation.** Try a vertical lift with two captive quarter-turn knobs and staggered guides on a dry bench. Machine a one-piece tray with integral flanges, grips and rear support, plus a simple flat lid. Retain the purchased 48:1 joint and the Rev B hub. Check fit with the four unpowered prints before ordering production material. The gripper remains outside this phase.

**Status.** Mechanical review. All results below are CAD checks, catalog inputs or planning estimates. There has been no physical fit, shock, seal, electrical or unattended-operation test. No purchases or external supplier messages. The [Phase 2 package is archived here](https://github.com/robotica4us-collab/battery-vise-cell/tree/c810510785d49882028a2980392653fd4d6539aa/v2/phase-2) on v2-hot-swap. Main was unchanged. Phase 3 is presented here for review before backup.

### Current parts and manufacturing decisions

| Item | Change for Rev C | Consequence |
|---|---|---|
| H01C | Twin recessed receivers and a contact opening in the upper face above the side bay | Add a top approach. Keep the two mounting ears and adjustment from B. Review the pilot ligament and the base contact spots on both machines. |
| H02C | Flat top with two blind guide seats, replacing Rev B guide islands and split stops | The fixed cover remains installed throughout the exchange. Control pin fit, overlap, location and retention. Register H02C to H01C repeatably. |
| H03 | Original V2 coupling retained | No shop-made gears. Verify the torque path as specified in Phase 1. |
| P01 | One 6061-T651 tray, 203.4 × 109 × 38.5 mm | Estimate 1.75 × 4.50 × 8.25 in stock. Pocket and drill from above, finish underside, then the grip scallops from both sides. |
| P02 | One 6061 service lid, 165 × 105 × 3 mm | Estimate 3/16 × 4.25 × 6.625 in stock if facing both sides. Eight recessed M3 screws remain installed for swaps. |

- Nominal P01 and P02 mass is 0.622 kg. With one 1.1 lb module and two 40 g knobs the known subtotal is 1.201 kg, excluding interfaces, gaskets, cables, hardware and controls. Check both lift ergonomics and the drive mounting moment when complete.
- Each cartridge requires two new machined metal pieces. Two drives plus a shared spare need three trays and three lids. The interface still requires purchased locks, guides, seals, connector retention, electrically insulating parts and sensing. The Phase 2 reduction of six pieces per vise remains confined to the drive mounting group.
- The chamber is 35 mm deep from floor to lid underside, including the 0.5 mm lid gasket gap. The milled depth to the P01 rim is 34.5 mm. Four Ø6 corner reliefs bring the minimum clearance around the 148 × 67 × 30 mm square pack envelope from 0.46 to 1.50 mm. Leave 1.5 mm below and 3.5 mm above the modeled module. The allowances must absorb insulation, mechanical support, lead tolerances, pack variation and approved expansion space. Confirm real pack and protective circuit geometry by sample. No bare terminal can touch an aluminum shell.
- The body and lid now span **203.4 × 109 × 42 mm**, replacing the 160 × 80 × 42 mm Rev B block. The lock spindles extend below the deck inside the receiver cavities. The installed front reach stays **4.498 in**, the top stays **4.834 in above the vise base** and the shell hangs **0.284 in below**. At the 80 mm trial lift the top is 7.983 in above the base before hands, tilt or overhead obstructions. Confirm both machine stations with the actual travel and service approach. The under-6-inch door assumption gives no minimum clearance.
- A round opening and an X relief slot receive two 8 mm nominal guide pins, staggered by 14 mm in Y. Each pin projects 15 mm or 5.5 mm beyond the nominal lock-stem entry distance. Real lead-in and contact sequence remain open. The round hole allows 0.325 mm of nominal radial movement. The purchased locks require significantly tighter spacing. Verify the complete datum stack and use a floating receiver if actual repeatability demands it. The removable cover is currently located by its fasteners and gasket, so H02C replacement and interchange across two drives require explicit trials.
- The two pressure relief grooves end outside the contact face seal. Validate actual drainage, lid gasket compression stops, insert bonding and seal integrity. A water-resistant pack, vent path, chemical compatibility, pressure relief, wire strain relief, case bonding or insulation, service caps, independent lock confirmation and positive prevention of unintended separation are open items. The concept has no proven anti-drop catch after both knobs are unlocked. Support it throughout service.

### Component and supply review

The quantities below cover either one drive with two cartridges, or two drives with three. Each system includes a separate off-machine charging connection. The sourcing CSV in the CAD archive also lists the other assumed items. Verify prices and dates before purchase.

| Item | Trial | Pair | Current disposition |
|---|---:|---:|---|
| [BatterySpace PR-CU-R484](https://www.batteryspace.com/custom-li-ion-18650-battery-28-8v-3-0ah-86wh-20a-rated-1x8s-s-18650-hg2.aspx) | 2 | 3 | Vendor lists a protected 8S1P, 28.8 V, 3 Ah pack with 20 A maximum discharge through the protection circuit. The listing shows $169.95–178.20 depending on lead option and 5–10 business days. Obtain the 14 AWG harness drawing, lead end, PCM limits and written charger compatibility. |
| [IMAO QCTH0525-10-SUS](https://www.imao.com/files/en/pdf/qcth_qcthl_qcthh-e.pdf) | 4 | 6 | Stainless knob with nominal 60 N clamp force. Six mm tabs use the direct mount. Confirm both cam states can be sensed. |
| [IMAO QCTH0525-B-SUS](https://www.imao.com/files/en/pdf/qcth-n_qcth-b-e.pdf) | 2 | 4 | Embedded receptacle. [Fixtureworks catalog](https://www.fixtureworks.com/store/pc/catalog/One_Touch_Fasteners.pdf) shows this family. Confirm US stock, matched pairs, current prints, angular orientation and service spares before machining. |
| [Ø8 × 25 guide candidate](https://us.misumi-ec.com/vona2/detail/110300257020/?HissuCode=MSY8-25) | 2 | 4 | Confirm tolerance segments, retention method, corrosion resistance and lead-in. The CAD cylinders are geometric proxies. |
| [Anderson B02265G1](https://www.digikey.com/en/products/detail/anderson-power-products-inc/B02265G1/10650609) and [1331-BK silver contacts](https://www.digikey.com/en/products/detail/anderson-power-products-inc/1331-BK/10650602) | 4 / 8 | 6 / 12 | Distributor listings showed stock at review. Evaluate only in a dry fixture. Require a physically keyed and electrically safe charge cradle. Hold the production interface until the feedthrough, contact protection and mating trial pass. |

The previous GN 831 latch remains an alternative. Two small quarter-turn fasteners give a balanced left and right hold and avoid a swing handle toward the door. The trade is two operations, tight hole-spacing control and more small screws. The earlier latch-switch count and system pricing do not apply to this revision. Reprice when hardware, isolation and sensing are selected.

### Retention, electrical interface and evidence

- The first layout used 18 mm between the rear edge and knob axes. Moving the axes from Y = 25.5 to 31 mm and the support edge from Y = 7.5 to 3.5 mm raises the ideal two-knob closing moment from 2.16 to 3.30 N·m. A rigid-body example with 1.201 kg at Y = 64.01 mm and net upward force of three times its weight gives 2.14 N·m. The 3g comparison is illustrative. With one knob the 1.65 N·m estimate falls short. Both lock states must be verified. No strength, shock or safety margin follows from this calculation.
- The modeled seal footprint is 249.6 mm². An additional 51.6 N upward seal reaction at Y = 26 mm would consume the entire remaining ideal moment in that example. This is a warning threshold with zero reserve. Include the actual seal force, friction, acceleration, lateral moments, attachment stiffness, vibration, tolerances, fatigue and required engineering margin when sizing retention.
- The [Anderson data sheet](https://media.distrelec.com/Web/Downloads/_t/ds/B02265G3_eng_tds.pdf) identifies an inline wire-to-wire connection and IP20 protection. Treat the red halves as a 22.5 × 12 × 49.7 mm mated allowance split at the deck. The source revisions have slight dimensional differences. The split masks the real overlapping noses. Obtain mating drawings. Confirm 14 AWG lead exit and bend in the 14.15 mm headroom. Do not assume blind-mating ability, insertion timing or sealing. Reject if the connector binds, remains live when exposed or fails the coolant exclusion test.
- Cartridge exchanges are controlled stops. Independently verify workholding and machine stop, remove and verify motor power and isolate all load at the contacts before release. Require a controlled release interlock, protection against accidental disconnects, energy management and a safe, protected loose pack. Logic hold-up of 60 seconds, a 15-second exchange and 500 fault-free swaps remain targets. A missing lock, interrupted exchange, wet connector, controller reset or inconsistent clamp state must prevent re-arm. Recheck position, actual clamp force and latch status before a deliberate operator re-arm. This CAD does not implement those functions.
- The 85-solid complete assembly and eight vise proxies passed the nominal seated check. The eight lift offsets were 0.5, 4, 8, 10, 14, 16, 25 and 80 mm. The full guide cylinders cleared P01. Centered reversed insertion interfered at a 12 mm stand-off as intended. Offset, tilted, contaminated or real connector approaches are unproven. All nine STEP files passed re-import checks. All four inert STLs passed paired-edge checks.
- Use the desk mock-up only, with the inert module block. It screens geometry, handling and orientation. Use the blank record on page 4 for measurements. The machine envelope and Rev B mounting concerns still apply. Keep the machine isolated during physical fit checks. No machining release, live swap, cutting trial or unattended operation.

### Phase boundary

The next review should resolve the physical lock and contact samples, independent lock-state detection, electrical isolation, ride-through, power reserve and recovery. Keep the 30-minute-plus dwell requirement and the longest planned cycle in the test plan. Prove retention and recovery on inexpensive representative jobs under supervision before any unattended use. No electronics or firmware have been implemented in this phase.

---

## Phase 2 reference record

The following Rev B text records the earlier housing study. The Rev C dock and cartridge take precedence wherever dimensions or purchased parts differ.

**Rev B · 20 December 2026 · Phase 2 · Integrated vise drive housing**

**Recommendation.** Keep the purchased DAMIAO DM-J6248P-2EC and a direct one-piece coupling. Check the open-top mounting ears against both DX6 castings with the stationary print before cutting metal. Use a fixed, sealed motor cover as the intended battery saddle. The top position is conditional on the actual machine envelope. Keep the side-pack option available.

**Status.** Phase 2 CAD review only. The gripper, second build, battery retention, electrical design and control system remain outside this revision. No parts ordered, no physical tests, no repository update and no manufacturing or operating release. The shop's less-than-6-inch statement gives no minimum door clearance.

### Current revision at a glance

The working files are DX6-V2-Phase2-Review.pdf, DX6-V2-Viewer.html and DX6-V2-Phase2-CAD.zip. The CAD package includes editable CadQuery source, STEP files in one assembly frame, the print gauge, a nominal axis schedule and individual check results. See page 4 of the review for the print and page 5 for the fillable two-vise inspection record. The baseline and supplier work below are retained for traceability. This section takes precedence for dimensions, mounting details and counts.

| Part | Nominal model, mm | Estimating blank, in | Estimated finished mass | Function |
|---|---|---|---:|---|
| H01 | 204 × 99.25 × 88 | 4 × 3.625 × 8.25, 6061-T651 | 2.082 kg | Open-top mounting ears, face stops, seal seat, motor pilot and two bays |
| H02 | 204 × 45.5 × 93 | 2 × 3.75 × 8.25, 6061-T651 | 0.942 kg | Fixed motor cover with integral side guides and split front stops |
| H03 | Ø39.98 × 41 | Ø1.625 × 1.75, 17-4 PH | 0.248 kg | Socket and rotary seal journal on one directly coupled hub |

- The three machined pieces total about 3.27 kg before the motor, battery and hardware. Validate support of the full cantilevered mass. The protected pack is represented only by a 160 × 80 × 42 mm case allowance. Its two side neighbors at the rear of the joint in CAD are motor plug allowances, unrelated to the battery contacts.
- The previous scope counted 11 parts against 3. Including the cover screws gives **17 against 11 per vise**. Two arms and six arm screws go away. The six cover screws become eight. That saves six pieces per vise or twelve on the pair in this group. Five custom parts become three per vise. Swivel pads, adjustment, dowels, seals, electronics, the cartridge, inserts and service hardware must be reconciled separately. Integrated guides incur extra machining. No total cost saving has been established.
- The original 102.25 mm combined depth would not clean up from a 4 in blank. Moving the pad axes to Y = −17.5 mm and the hook ends to Y = −31 mm brings H01 to 99.25 mm. The 4 in direction has 2.35 mm total for squaring, including saw variation. H02 has 2.25 mm total in the 3.75 in direction. Choose a larger blank where needed for workholding or cleanup.
- H01 has five feature approach directions on a three-axis mill. Plan the pilot and pocket side, the vise side, the two side taps and the underside adjuster taps. Check fixture reach and stiffness. The side bays have R10 corners and 53.25 mm depth. A 3/4 in end mill reaches 2.80 diameters in H01 and 2.24 in H02. Check root radii and burr removal before programming. CNC code and cutting parameters remain outside this review.
- H02 has a 2.75 mm front wall, 4.5 mm roof and 2.5 mm axial clearance to the nominal motor tail. Allow for real plug bodies and strain relief. Side guides and forward stops leave a nominal 0.65 mm gap to the gauge. The guides alone do not retain the battery. Study the rear catch, captive removal, glove recess, drainage, latch and sealed contact path in Phase 3. Protect the motor cavity throughout a swap. No coolant rating is claimed.
- H03 uses six Ø7.30 screw recesses as corner relief for the 19.25 mm across-flats socket. The assumed vise hex is 19.05 mm across flats. There is 31.584 mm nominal axial overlap before lead-ins and 1.216 mm from screw tip to recessed heads. Check heat treatment, runout, seal finish, bearing load, socket wall/contact, corner relief machining and breakaway fatigue.

### Preserve the carrier travel

The [DX6 catalog](https://www.kurtworkholding.com/product/kurt-dx6-crossover-vise/) gives a 9 in standard opening. Using the [reference jaw stack](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/cad/vise.py), the front setback at full opening is 16.810 − 2.312 − 2 × 0.725 − 4.000 − 9.000 = 0.048 in, or 1.2192 mm. A 12 mm upper lip would overlap the carrier by 10.78 mm along Y. A near-open trial at a 12.7 mm setback hid this conflict. The revised ears are open on top. Their upper surfaces lie 1.746 mm below the nominal bed, giving **2.129 mm** minimum modeled separation to the carrier at full standard opening.

The stock list calls for two 0.922 in jaw plates per vise. If these replace two 0.725 in plates on unchanged seats, the maximum opening becomes **8.606 in** at the same carrier travel. Verify actual plates and their seating offsets. Recheck the workpiece, gripper approach, chip room and loading stroke.

| Local fit | Nominal result | Physical evidence needed |
|---|---:|---|
| Hook below way | 0.771 mm | Measure the underside and radii on both sides and allow for chips, tilt and tolerances |
| Inner cheek to cast web | 1.50 mm each side | Measure at the full insertion depth, including draft and fillets |
| Height adjuster landing | 0.907 mm beyond the Ø6 footprint | Confirm continuous flat material at X = ±88, Y = −8 mm. The base uses an assumed R10 corner and 1.5 mm top chamfer |
| Pilot to nearest fastener hole | 1.25 mm | Review local stress, fatigue, tolerance stack and dowel fits before approval |
| Joint pilot radial clearance | 0.10 mm | Check vendor datum and locator strategy to avoid overconstraint |
| Thread insertion, nominal | 5.0 / 5.8 / 9.6 mm | M4 × 30 housing, M4 × 10 hub and M5 × 50 cover respectively. Verify usable depths, head and washer geometry, pin bottoms and sealing |

The M6 × 20 flat-point height screws install from the underside with sockets facing up. The Ø5 access bores are outside the carrier. The proposed feet bear on the base instead of the bed. The two M8 side studs and replaceable pad shapes are provisional. Validate the swivel joint, captive retention, travel, adjustment, anti-loosening, wear, base support and reaction under reversing torque. If the foot lands on a rough or sloped casting, relocate it or revert to the reversible steel arm option. Verify that the lower hooks limit lift without rocking or binding. Verify quick removal and manual recovery with residual clamp load handled safely.

### Nominal checks and service envelope

The model origin lies on the screw at the vise front. X is positive to the operator's left when facing the vise, Y toward the door and Z up. The active CAD uses the original 1.448 in screw center height as a reference. Neither of these two vises has been measured. The purchased joint is an envelope based on the maker's drawing and the inherited layout. Fasteners, thread cores, seal and motor internals are simplified.

- Of 1,225 drive pairs and 400 drive-to-vise pairs, 144 needed solid intersection after bounding-box filtering. No positive overlap was found at the aligned, nominal pose. The 32 straight access probes cleared the tested solids. These checks exclude holder and fixture sweep, deflection, actual wire routes, thread form, contact preload and accumulated tolerances. The 50 solids in the drive STEP include reference hardware and space allowances. They are not a purchasing count.
- The nominal installed reach is **114.25 mm / 4.498 in**, only 0.05 mm inside the preliminary packaging target. The shell extends 7.22 mm below the base. A seated gauge reaches 122.78 mm / 4.834 in above the base. Check closed-door running margins, table edge, guards, way covers, all tools, gripper and recovery moves on both stations. The shell must clear the table below.
- A 50 mm aligned withdrawal clears the modeled vise. The nominal stroke to tangency is 31.584 mm. The 50 mm trial needs **164.25 mm / 6.467 in** of open-door reach from the vise face, plus hand and handling room. The 80 mm trial lift puts the top of the gauge **202.78 mm / 7.983 in** above the base. These are trial paths. The final latch, contacts and operator determine the actual requirement.
- All six STEP files passed solid validity and count checks on re-import in CadQuery and FreeCAD 1.0. The print mesh has paired, oppositely directed triangle edges. The stationary gauge copies only the mounting side with an oversized Ø23 sight hole, Ø6 landing windows and a reduced front wall. It does not establish precise centering, alignment, available door clearance or structural performance. Print in millimeters at 100%, flat face down, 204 × 88 × 39.5 mm. Verify dimensions, include print error and support by hand on an isolated stationary machine. Remove before any motion. No load, torque, clamping or cutting with the print.
- Before a production trial, confirm both castings, supplier print, pin clocking and motor limits. Then validate the force and load path on a controlled fixture. Confirm clamp force after power loss through at least 30 minutes and the longest planned job, verify release at low charge and prove safe recovery. Begin with inexpensive representative parts under supervision. The current work does not establish unattended operation.

### Phase boundary

Review this housing and the contact locations here before committing to tooling. Phase 3 will address the removable cartridge and fixed dock, subject to the machine envelope and actual component drawings. Keep the controlled-stop exchange, logic hold-up and deliberate re-arm requirements from Phase 1. Post revisions here before a GitHub backup to the separate v2-hot-swap branch. Leave main unchanged.

---

## Phase 1 reference record

The following supplier screen and first-pass estimates are historical where superseded above. Supplier discussions, physical tests and orders remain open.

## 1. Decisions and changes

| Record | Direction | Reason and condition for changing it |
|---|---|---|
| 01 · Production | Preserve function first. Minimize parts, joints and assembly operations, then compare total manufacturing cost. | Additional three-axis work is worthwhile when it removes hardware without losing stiffness, access, sealing or recovery. Count fixtures, cycle minutes, inspection, scrap and assembly together. |
| 02 · Mount | Machine the motor pilot, seal seat, reaction shoulders, mounting ears and control bosses into the load-bearing body. | Two 4140 arms disappear only if the replacement passes structural and wear checks. Use one reversible steel arm design twice as the fallback. |
| 03 · Transmission | Keep the bought 48:1 servo on the screw axis. Machine a one-piece 17-4 hub with an internal hex and seal journal. | No shop-made gears, separate socket insert or universal adapter plate. The custom hub is a coupling. Confirm engagement, dowels and release torque. |
| 04 · Door | The shop says to assume **less than 6 in**. Use **4.50 in maximum installed projection** as a preliminary packaging target. | Neither value is measured. Front stacking is off the shortlist. The door, way covers and table edge govern actual clearance. |
| 05 · Swap | Use the fixed motor cover as the cartridge saddle, with integral guides, stops, drainage, latch catch geometry and a glove recess. | Keep a sealed dry wall in place during a swap. Use one bought latch with a safety catch plus a captive anti-drop feature. Do not rely on the plug for retention. |
| 06 · Power | Exchange the pack at a controlled stop. Keep logic and communications alive for 60 s while motor power stays off. | Target an exchange within 15 s. Recheck physical clamp state, position and latch, then require deliberate re-arm. An interrupted or uncertain move invalidates the saved state. |
| 07 · Scope | Same cartridge for both vises. One shared spare for the pair. Off-machine charging. | The optional robotic charging clip and B6 holder are excluded. In-place robot charging would require a separate option. Gripper interchangeability is undecided. |

### Count the same functions on both designs

| Scope per vise | Existing design | Integrated concept | Change |
|---|---:|---:|---:|
| Main body and separate steel arms | 3 | 1 | −2 |
| Fixed cover and rotating hub | 2 | 2 | 0 |
| Arm-to-housing M6 × 20 screws | 6 | 0 | −6 |
| **Comparable group** | **11** | **3** | **−8** |

Both drives together could lose four machined arms and twelve screws. **This count covers the mounting and drive group only.** It excludes the new removable cartridge, its closures, electrical contacts, latch, seals and any required inserts. The original drive already has a direct motor and a one-piece hub. No savings are claimed there. Keep height adjustment, replaceable swivel pads, torque dowels, mechanical recovery and positive stops. The finished total will be reconciled against the complete assembly.

### Machining trade

The old body stock is 2.75 × 3.625 × 8.25 in. Its arms reach 34 mm behind the datum and the body extends to 68.25 mm forward, a combined span of 102.25 mm or 4.026 in. A 4 in block is short even before cleanup if both end planes stay put. For estimating only, a 4.25 × 3.625 × 8.25 in blank has 127.1 in³ versus 82.2 in³ for the old aluminum body plus 12.5 in³ of separate steel arm stock. Ask for a saw-cut quote and compare a 4.5 in blank as well. No stock should be cut from this estimate.

- Use 6061-T651 as the first housing material to assess. Compare a higher-strength alloy or steel arms if proof loading, fatigue, pad wear or thread life rules it out. Keep generous roots and avoid transferring the original thin pad walls into aluminum.
- Check if the ears clear the vise during installation. Establish the motor pilot and seal bore from one datum. Prefer open pockets and straight drill access. Allow an extra side setup for the clamping features.
- Check motor screw head access, the existing thin ligament by the pilot, seal changeout, manual drive removal and repeatable mount alignment. Retain an RF-transparent path and local status access on the sealed fixed side.
- Keep the same jaw contact function. Prefer a one-piece pin if its extra setup costs less than inspection and assembly of a split pin.

Evidence from the [original housing and arms](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/cad/drive_b.py#L7-L46), [assembly hardware](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/cad/drive_b.py#L55-L77), [mount schedule](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/docs/build-list.md#L95-L129) and [stock and machining notes](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/cad/parts/notes.py#L15-L50).

## 2. Package the battery before cutting the housing

The inherited body is 204 mm wide by 88 mm high. Its most forward surface is 114.25 mm from the vise face, about 4.50 in. The modeled screw axis is 1.448 in above the base. A centered 88 mm shell therefore reaches about 0.284 in below the base. Check the table edge, ways and guards over the complete travel envelope. The [original installation checks](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/docs/manual.md#L7-L19) and [Kurt DX6 dimensions on pages 8–9](https://www.kurtworkholding.com/wp-content/uploads/2024/05/Kurt-DX6_Manual_2024-05-30.pdf) are starting references.

| Layout | Dimensional screen | Disposition |
|---|---|---|
| Across the front | 114.25 + 30 = 144.25 mm or 5.68 in before retaining or sealing hardware. Even at exactly 6 in only 8.15 mm would remain. | Reject for this revision. |
| Top of fixed cover | The 148 × 67 × 30 mm protected pack fits inside the old 204 × 114.25 mm plan rectangle. A provisional **160 × 80 × 42 mm** dummy represents cells plus preliminary case space. | **First fit study.** Keep the complete assembly, including latch, within the provisional 4.50 in projection. Recess the contact pocket beside the pack. |
| Side of motor | The original 72 × 60 × 40 mm internal bay is too small. A 76 × 67 × 48 mm pack in a redesigned wing provides a useful size reference. Only 58.4 mm gross remains between the modeled 43.6 mm motor cover radius and each outer edge. | **Alternate.** Request a protected 20 A or better configuration with an actual drawing. The [12 A catalog example](https://www.batteryspace.com/custom-li-ion-18650-battery-28-8v-3-0ah-86wh-12a-rated-2x4-inr18650hg2.aspx) is prototype-only and undersized for the 16 A peak screen. |

The rectangular dummy is an interference check, not a case design. Including a 42 mm top addition, the provisional high point is 1.448 + (44 + 42) / 25.4 = **4.83 in above the vise base**. Check both vises for the lowest swept tool, holder, spindle nose, gripper, stock, chip fan and coolant hardware. Allow room to remove the pack in the service position. The dummy excludes unresolved connector and latch protrusions. An intrusion rules this layout out unless the housing changes. Keep running clearance separate from open-door service space.

### Shop inputs to record

| Measurement | Vise 1 | Vise 2 | Datum or evidence |
|---|---|---|---|
| Least closed-door or guard distance over the full travel range, in | Unknown | Unknown | DX6 front face to nearest obstruction |
| Required running margin, in | Unknown | Unknown | Machine and shop risk review |
| Lowest swept height over proposed pack, in | Unknown | Unknown | Above vise base, all programmed and recovery moves |
| Rearward room around case and clear space below front lip, in | Unknown | Unknown | Base edge, table, ways and covers |
| Open-door service path, in | Unknown | Unknown | Pack lift, glove access and latch travel |
| Actual screw axis, hex across flats, engagement and front casting width | Unknown | Unknown | Both vises, including model and serial revision |

Use machine drawings, an offline sweep and an inert gauge during a controlled setup. Never put a person or a loose gauge into a moving work envelope. Record the measurement source and date.

## 3. Sourcing register

Listings checked 20 December 2026. Prices are USD before freight, tax and discounts. Availability is a supplier-page observation and must be confirmed when ordering. “One” means one drive, two packs and a shared charger for a genuine exchange test. “Pair” means two drives, three packs, one charger and one setup adapter. The same shared lab equipment is counted once per scenario. Only the selected vise items below are priced.

| Group | Part and vendor | One | Pair | Unit USD | Evidence and hold point |
|---|---|---:|---:|---:|---|
| Motion | Vise servo · [DM-J6248P-2EC · R2509261](https://store.foxtech.com/dm-j6248p-2ec-mit-driven-brushless-servo-joint-motor-for-robotic-arms/) · Foxtech | 1 | 2 | $267.00 | Order page lists a motor, driver and leads. Get a dated stock count and revision. Verify both setup software and the supply range in writing. |
| Motion | Setup interface · [DAMIAO 2610101](https://store.foxtech.com/damiao-dual-channel-usb-to-can-fd-adapter-for-can-fd-communication-sdk-development/) · Foxtech | 1 | 1 | $23.90 | Shared dual-channel USB to CAN FD tool. Confirm it works with the motor utility before paying. Omit if an existing compatible adapter is available. |
| Fit | Rotary seal · [OSVDL40527](https://oringsandmore.com/fkm-oil-shaft-seal-40-x-52-x-7mm-dbl-lip-price-for-1-pc/) · Orings and More | 1 | 2 | $8.10 | Stock shown. Double lip FKM, 40 × 52 × 7 mm. Check the journal, lip direction, surface finish and coolant compatibility. |
| Fit | Contact and latch switches · [D2HW-BR203M](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/D2HW-BR203M/1811864) · DigiKey | 2 | 4 | $7.29 | Stock shown. One at the jaw and one at the latch for evaluation. Verify stroke, minimum load and wiring fault detection. Neither is a safety interlock. |
| Fit | Short latch with safety catch · [GN 831-100-S-NI-2](https://www.freertool.com/products/101enh5-s) · Freer Tool | 1 | 2 | $35.90 | Supplier requests lead-time confirmation. Check reach, closed height, keeper wear and full glove travel. Retain the supplied keeper until the integrated lip passes tests. |
| Power | Protected pack · [PR-CU-R484 · 8S1P](https://www.batteryspace.com/custom-li-ion-18650-battery-28-8v-3-0ah-86wh-20a-rated-1x8s-s-18650-hg2.aspx) · BatterySpace | 2 | 3 | $169.95–$178.20 | 5–10 business days listed. Range covers terminal options. Request the 14 AWG lead version from a pack integrator with a finished, insulated harness. Require a drawing, temperature limits and protection data. |
| Power | Off-machine charger · [CH-L2961 · 2783](https://www.batteryspace.com/smartcharger10afor296vli-ionpolymerrechargeablebatterypack.aspx) · BatterySpace | 1 | 1 | $57.44 | Stock shown. Pack vendor lists this 8S, 1 A charger. Require written confirmation of 33.6 V termination, keying and polarity for the finished charge dock. |
| Power | Two-pole housing · [B02265G1 · SBS Mini](https://www.digikey.com/en/products/detail/anderson-power-products-inc/B02265G1/10650609) · DigiKey | 4 | 6 | $2.11 | Stock shown. One housing per pack, drive and shared charge dock. Dry-pocket evaluation only. Mechanical keys must separate service and charging functions. |
| Power | Silver contact · [1331-BK](https://www.digikey.com/en/products/detail/anderson-power-products-inc/1331-BK/10650602) · DigiKey | 8 | 12 | $0.45 | Stock shown. Two per housing. Check 14 AWG lead and insulation fit with a qualified harness supplier. Pricing uses individual units. |
| Controls | Logic supply · [THN 15-4811WI](https://www.mouser.com/en/ProductDetail/TRACO-Power/THN-15-4811WI?qs=ckJk83FOD0WN3fQUDxszeA%3D%3D) · Mouser | 1 | 2 | $42.15 | Stock shown. 18–75 V in, 5 V at 3 A out. Check hot ambient derating, available charging current, isolation and grounding. |
| Controls | Prototype controller · [C008 ATOM Lite](https://www.digikey.com/en/products/detail/m5stack-technology-co-ltd/C008/12088545) · DigiKey | 1 | 2 | $8.00 | Stock shown. Baseline compatibility trial only. Check I/O, power, radio window and lifecycle before integration. |
| Controls | Prototype CAN interface · [A103 ATOMIC CANBus](https://shop.m5stack.com/products/atomic-canbus-base-ca-is3050g) · M5Stack | 1 | 2 | $7.50 | Stock shown separately. Verify classic CAN mode, connector, termination and bus behavior with the exact joint firmware. |
| Lab | Logic backup evaluation · [DC2642A-A · LTC4041](https://www.digikey.com/en/products/detail/analog-devices-inc/DC2642A-A/9557976) · DigiKey | 1 | 1 | $141.23 | Stock shown. Optional shared demonstration board, for a 5 V logic rail only. Verify actual supercapacitors populated. |
| Lab | Motor supply evaluation · [TPS48110Q1EVM](https://www.digikey.com/en/products/detail/texas-instruments/TPS48110Q1EVM/17748476) · DigiKey | 1 | 1 | $199.20 | Stock shown. Optional shared high-side switch evaluation. Check fault latching and energy absorption separately. This board alone cannot guarantee safe isolation. |

| Purchasing scope | One drive | Two drives |
|---|---:|---:|
| Actuator and setup adapter only | $290.90 | $557.90 |
| Priced drive and swap components, including motion | $816.51–$833.01 | $1,375.71–$1,400.46 |
| Optional shared evaluation boards | $340.43 | $340.43 |
| All priced items including lab boards | $1,156.94–$1,173.44 | $1,716.14–$1,740.89 |

**Do not add the motion line twice.** Excludes metal, machining, crimp services, control PCB, final backup and switching circuits, pack integration and harnesses, independent safety equipment, fasteners, seals beyond the shaft seal, instrument rental, regulated test supply, test fixture, shipping, tax and the gripper. This is not an installed price. For custom side packs, replace the catalog pack line with an actual quote. The 8S options are not compatible with the original 6S charger.

### Alternatives and source checks

- **Drive.** [Foxtech’s storefront](https://store.foxtech.com/dm-j6248p-2ec-mit-driven-brushless-servo-joint-motor-for-robotic-arms/) shows $267. Its [other listing](https://www.foxtechrobot.com/dm-j6248p-2ec-mit-driven-brushless-servo-joint-motor-for-robotic-arms.html) shows $257. [ZennixTek](https://www.zennixtek.com/products/damiao-dm-j6248p-2ec-integrated-joint-motor) lists $259 with the driver, a V1.1 manual and a V1.0 STEP link. [Robotics Center](https://www.roboticscenter.ai/store/product/damiao-dm-j6248p-2ec) listed $265 on backorder. Confirm which files match the shipped unit. The catalog drawing was reviewed. Downloadable solid models could not be validated.
- **Larger motors.** The [CubeMars AK80-64](https://www.cubemars.com/product/ak80-64-kv80-robotic-actuator.html) is rated 48 N·m and measures Ø98 × 61.9 mm. It exceeds the present 88 mm body height and the [store](https://store.cubemars.com/products/ak80-64) showed sold out. The [51.6 N·m Oriental Motor BLV-R 100:1](https://catalog.orientalmotor.com/en-us/item/blv-r-series-brushless-dc-motor-speed-control/shop-blv-r-series-brushless-dc-motors/blmr6200sk-gfv-b-gfv6g100-blvd-krd) has a 110 mm frame and separate driver. Both require a new housing and controller review. Neither is a substitute for the selected joint.
- **Pack supply.** [Nexus 8S1P P30B](https://nexusbatterysystems.com/products/8s1p-p30b) is a 159 × 22 × 67 mm candidate before packaging, leads and chosen protection. Require discharge and charge protection, temperature monitoring and a final drawing. For the side option request equivalent packages from [BatterySpace](https://www.batteryspace.com/custom-battery-pack.aspx) and [Nexus](https://nexusbatterysystems.com/pages/custom-battery-form). Avoid charge-only protection. A [Bosch 36 V 2 Ah tool pack](https://www.bosch-professional.com/gb/en/products/gba-36v-2-0ah-1600Z0003B) integrates a case and latch but requires more height and a supported OEM discharge interface.
- **Dock.** The [SBS Mini data sheet](https://www.andersonpower.com/content/dam/ideal-anderson-power-dotcom/product-assets/default/data-sheets/DS-SBSMINI.pdf#page=1) gives a 49.7 mm mated length and IP20 protection. Silver contacts on 14 AWG are rated for 8,000 no-load cycles. The switch must interrupt motor power before withdrawal. Require a sealed, drained perimeter, dry protected contacts even during service, polarity control and a guided-mating wear trial. Do not assume the connector can blind-mate on its own. If the contact pocket cannot stay dry, reject this interface.
- **Sealed dock alternative.** The [Amphenol DuraSwap AU10171110-B26BALF and AU10171111-B26BALF](https://www.digikey.com/en/product-highlight/a/amphenol-fci/duraswap-connectors) pair is listed at about $83. It supports [sealed blind mating](https://cdn.amphenol-cs.com/media/wysiwyg/files/documentation/datasheet/inputoutput/duraswap.pdf#page=1). The [battery socket drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10171110.pdf) and [drive plug drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10171111.pdf) show a large flange and cable routing requirement. The 88 × 58 mm drive flange cannot sit flat beside the 148 mm pack in the remaining 56 mm strip. Retain only for a repackaged alternative.
- **Control consolidation.** A [Waveshare ESP32-S3-RS485-CAN](https://www.waveshare.com/product/esp32-s3-rs485-can.htm) combines radio and CAN, but [its two exposed GPIOs](https://docs.waveshare.com/ESP32-S3-RS485-CAN) leave limited capacity for the sensors and power controls. A production PCB can combine these functions once requirements are proven. Separate bench boards are reusable test equipment.


## 4. Compatibility and acceptance criteria

### Direct drive

The [DAMIAO drawing, page 15](https://www.worldrobotconference.com/profile/robot/download/2025/06/30/%E8%BE%BE%E5%A6%99%E7%A7%91%E6%8A%80DAMIAO%20-%202025%E5%B9%B4%E4%BA%A7%E5%93%81%E9%80%89%E5%9E%8B%E6%89%8B%E5%86%8C_20250630192546A441.pdf#page=15) specifies Ø76 × 62.5 mm, 48:1 reduction, 40 rpm rated, 30 N·m rated and 97 N·m peak. Catalog mounting groups include eight M4 holes on a 68 mm circle and six output M4 holes on 25 mm. Verify the actual pilot, clocking, pin fits, thread depths and side cable routing against the sample before releasing geometry.

The [Kurt DX6 manual, page 4](https://www.kurtworkholding.com/wp-content/uploads/2024/05/Kurt-DX6_Manual_2024-05-30.pdf) gives approximately 500, 1,450 and 2,450 lbf at 10, 20 and 30 ft·lbf respectively. The 20 ft·lbf reference requires 27.12 N·m, leaving just 2.88 N·m to the continuous rating before losses. The 30 ft·lbf reference requires 40.67 N·m. The [legacy settings](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/motion.h#L38-L47) allow up to 41 N·m and a 75 N·m breakaway ceiling. The [legacy release calculation](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/firmware/drive/motion.h#L190-L196) can exceed rated torque even from a lower clamping setpoint. None of these values is an approved job setting.

1. Use an instrumented fixture and regulated supply capable of the tested transient and handling returned energy. Establish a safe test range with the motor and workholding suppliers. Check torque reaction in both directions, mounting slip, manual recovery, thread pullout margin and repeatability after removal.
2. Record jaw force directly with a calibrated load cell, screw torque, actual release torque, current, voltage and temperature on both vises. [Allmatic PocketSense 70 kN, 6953018000155](https://www.allmatic.de/shop/en/Products/All_vices/PocketSense_70_kN.html) is one possible gauge for a 61 mm or larger opening. Verify low-range accuracy and jaw contact before choosing it.
3. Establish the cutting-load requirement for an inexpensive representative part. Confirm actual clamp force and power-off retention after at least the intended 30-minute dwell and the longest planned job. Verify low-battery opening and safe recovery. No cut is authorized by a torque value or contact switch alone.
4. Qualify each recipe. A larger actuator or a restricted recipe is required if the measured demand exceeds the validated limits for the motor, mount, hub or vise. Validate all peak pulses with the vendor's duration, duty and thermal limits.

### Power and service

- The motor family supports 24–48 V. Rated and peak supply currents at 24 V are 7 A and 16 A. Motor phase current is different. Confirm the purchased voltage variant and permitted regenerative energy. The pack rating is 28.8 V nominal, 33.6 V fully charged and 20 A maximum through its protection circuit. Four amps of nominal difference from the motor peak is only a screening comparison. Include electronics, cold sag, inrush and protection trip curves.
- Use 24 V at the motor as the lower screening boundary pending written vendor limits. The 16 V pack protection cutoff is an emergency limit. Establish the normal low-charge stop and reserve from loaded tests. Do not carry over the old 20.4, 19.2 or 16.5 V thresholds. Validate energy absorption if the battery is full or disconnects while braking.
- The [Pololu 2813](https://www.pololu.com/product/2813/specs) has a recommended 32 V maximum. Remove it from the 8S selection. Recheck the original fuse, ADC scaling, CAN interface power, wiring, transient protection and charge dock. The [D2HW reference minimum load](https://components.omron.com/us-en/datasheet_pdf/B105-E1.pdf#page=5) is 5 V at 1 mA. The [old 3.3 V pull-up circuit](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/docs/build-list.md#L174-L185) needs a suitable signal interface or a different sensing part. Keep the logic input within its own ratings.
- Evaluate [TI TPS4811-Q1](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf) and its [evaluation board](https://www.ti.com/lit/ug/sluuco3a/sluuco3a.pdf#page=1) for fault-latched motor switching and current monitoring. Engineer separate fusing, inrush management, reverse-current behavior and transient handling. Validate actual isolation and current decay before unlatching. A single auxiliary switch cannot provide that assurance.
- Evaluate the [THN supply](https://www.tracopower.com/model/thn-15-4811wi) and [DC2642A-A logic backup](https://www.analog.com/media/en/technical-documentation/user-guides/dc2642a_ug-1320.pdf#page=1) separately. The backup board has a 2.5 A default input limit, which rules out casually substituting a 1 A converter. Keep the backup on the regulated logic side only.
- **60 s energy check.** Two nominal 10 F capacitors in series yield 5 F. With a 4.5 to 2.5 V screening window and 85% assumed efficiency, available energy is 0.5 × 5 × (4.5² − 2.5²) × 0.85 = 29.75 J. This permits about 0.496 W or 99 mA at 5 V for 60 s before margins. At 1 W the same estimate gives under 30 s. Measure radio bursts, leakage, low temperature, aging and ESR. Reduce consumption during the exchange or resize storage if necessary.
- **Runtime.** Nominal capacity is 86.4 Wh. A shift claim needs usable energy above the validated loaded stop, watts at idle, measured watt-hours per clamp/release pair, shift duration and a safe recovery reserve. Count the idle time during long cuts. Verify with a depleted, aged pack.
- **Service sequence.** A deliberate service request suspends automatic moves. Confirm mechanical retention and a safe machine state. Isolate motor power and verify zero load before freeing the captive cartridge. Keep logic online, change packs, validate latch, battery, sensors and actual jaw position, then request operator re-arm. A timeout, reset or stale state must block motion until recovery. A removable pack does not replace hazardous-energy isolation for maintenance.

## 5. Open actions and next review

| ID | Evidence needed | Status |
|---|---|---|
| M1 | Both DX6 clearances, service paths and swept envelope with the top gauge, including operating margin | Open · shop |
| M2 | Confirm motor mechanical revision, dimensioned print, pin clocking and voltage variant | Open · supplier |
| M3 | Fit, fastener access, stiffness, reaction shoulders, fatigue and material choice for integral ears | Nominal Rev B geometry checked · casting fit and physical proof open |
| B1 | Pack drawing including PCM, insulated terminals, temperature protection, test limits and approved charger | Open · supplier |
| B2 | Latch retention, pilot sequence, cover sealing, wet-chip exclusion, connector force and wear | Pending component test |
| E1 | Force and breakaway at hot and low charge, power-off retention after long dwell | Pending bench test |
| E2 | 60 s ride-through, fault response, pack reserve, no automatic resume and 500 controlled swaps | Pending bench test |
| P1 | Updated full count including the new cartridge, alternate prices, total shop minutes and material use | Rev B comparison includes cover fasteners · final count, time and costs open |

**Supplier questions ready to send.** No messages or orders have been sent.

- Motor vendor — Quote one sample and two production units with the driver and correct setup adapter. Identify the exact electrical and mechanical revision. Supply a matching STEP and controlled print, approved bus window under load, reverse-energy limits, output bearing limits, rated torque at 24 V, allowable short-duration torque versus time, duty limits and current US lead time.
- Pack vendor — Quote two sample and three operating 8S packs. Compare a flat 148 × 67 × 30 mm class assembly and a folded 76 × 67 × 48 mm class assembly. Target 3 Ah and at least 20 A protected discharge subject to load validation. Include final dimensions, tolerances, strain relief and lead exits, temperature sensing, protection trip and reset behavior, permitted return current when full, compatible charger and connector, transport documentation, minimum order, price and replacement lead time.
- Latch and contact vendors — Confirm short stainless catch geometry, whether a machined keeper is permitted, engagement travel and release force. Request connector retention, permitted mating offset and harness drawings. Verify suitability for the shop coolant and the proposed dry compartment.

### Revision history

| Date | Rev | Record |
|---|---|---|
| 20 Dec 2026 | A | Started with one vise. Prioritized fewer parts, adopted a provisional 4.50 in projection after the under-6-in guidance, identified top and recessed options and recorded electrical incompatibilities. |
| 20 Dec 2026 | B | Modeled the integrated housing, fixed dock cover and one-piece hub. Removed the travel-limiting lip, relocated the height adjusters, corrected the part count for cover screws and added the fit print and inspection record. |
| 21 Dec 2026 | C | Modeled lift-out cartridge, lock receivers, staggered guides and seal envelopes. Checked the lift and updated the support after a retention comparison. Archived Rev B on v2-hot-swap. |
| 21 Dec 2026 | D | Added isolated logic backup, two 60 F cell allowances, a pilot interference study, the power and exchange model and a physical test plan. Archived Rev C on v2-hot-swap. |
| 21 Dec 2026 | E | Replaced the paired knobs with a captive slide study. Added independent blocker and return challenges, pilot clearances, dry test strip, supplier screens and updated reserve cases. Backed up Phase 4 on v2-hot-swap. |
| 21 Dec 2026 | F | Added direct stud and release sample tests, an editable purchasing file and a two-cell 100 F reserve study. Preserved external dimensions. Backed up Phase 5 on v2-hot-swap. |
| 21 Dec 2026 | G | Compared one shared pull with two short independent releases. Added the travel stop, pin gauges, fault checks and revised reserve timing. Backed up Phase 6 on v2-hot-swap. |
| 21 Dec 2026 | H | Developed a common removable pin cartridge, revised two M5 bores and shortened the pin. Added force, travel, access and dry fixture checks. Backed up Phase 7 on v2-hot-swap. |
| 21 Dec 2026 | I | Screened the lock at hot and low voltage. Rejected the 12 V continuous reference and recorded required force by gap. |
| 21 Dec 2026 | J | Integrated the vise assembly, blind pockets and sensor positions. Checked exchange sequence, faults and reserve sensitivity. |
| 21 Dec 2026 | K | Revised the gripper finger and vendor gear interface, checked park and travel, and prepared the supplier brief. |
| 21 Dec 2026 | L | Added the revised inert fixture, blank schedule, reserve sizing, partial budget and staged physical acceptance plan. |

Baseline is the [original project at 7d21376](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/README.md), including the [existing purchasing list](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/docs/build-list.md#L17-L46). All fit checks are calculations or proposed measurements. No hardware has been tested.
