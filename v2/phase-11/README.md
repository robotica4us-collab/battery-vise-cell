# Phase 11 · Gripper and tool changer · Rev K

**Recommendation.** Keep one common finger design. Extend its existing diagonal cut through the foot. Buy the gears fully finished and ask for the output adapter to be part of the 48-tooth driver. Retain the existing bolt-on G12 as the fallback if price, proof load, serviceability or weight rules that out. The revised gripper is suitable for fit review only. It has no clearance or payload approval.

## What changed

The [Rev A2 assembly](https://github.com/robotica4us-collab/battery-vise-cell/blob/7d21376c7bde6813bd79a73da0929d712b976de9/step/gripper/Radio_gripper_revA2_assembly.step) represents each G6 as two touching solids. K fuses each pair and removes 46.49 mm³ at each outer corner. On the positive side at centered slide, follow X + Y = 81.5 from (71.5,10) through the foot, approximately Z −27 to −20.1. Rotate 180° about Z for the second side. Preserve the seating face, two mounting choices, spring float and rotating pads. Use the same 7075 blank and profile setup. Check the root section, fatigue, edge breaks, screw seat and tilt under load. The change adds no hardware. The CAD has two extra gear representations and one fewer separate hub.

| Outer position | A2 sampled diameter | K sampled diameter | K radial allowance to Ø127 |
|---|---:|---:|---:|
| 0.30 turn from closed stop | 126.716 | 125.845 | 0.578 mm |
| 0.45 turn from closed stop | 127.571 | 126.707 | 0.147 mm |

The Ø127 reference assumes the [standard US VF-4SS specifications](https://legacy-aem.haascnc.com/machines/vertical-mills/vf-series/models/medium/vf-4ss.html) with adjacent pockets empty. Confirm the actual machine, changer and options. The 0.578 is an available error budget, including the true holder offset, runout, park drift, springs, wires, manufacturing errors, screw lash and dynamic deflection. It is not a minimum guaranteed physical gap. The A2 sweep already crosses the reference by 0.35 turn. The gear cover limits K at Ø125.082 with the inner mount parked at 0.30. Neither setting is approved for a tool change. A nominal 193.2 mm gauge plane to Z −125 would give 318.2 mm overall below gauge, leaving just 11.8 to a 330 mm catalog reference. Establish the real gauge plane. Weigh the complete assembly with the actual holder, stud, retention, wiring, pack and fasteners against the applicable rating (12 lb standard). Verify moment, orientation, full pocket and arm path and loss of park with the machine supplier. Never spin this gripper. Require an independent spindle inhibit and empty, positively parked state. No workpiece in a tool change.

Opposing 2 mm leads give 2 × 48/33 mm per slide per joint turn. Mechanical openings span 90.5–130.5 mm outer and 66.5–106.5 inner. The original 3.60-turn open command yields 111.445 and 87.445 respectively. Therefore use the outer setting for the 101.6 mm study. The inner setting can reach the width mechanically but that same command cannot clear the part. Confirm approach allowance, actual limits, pad motion and position independently. No machine program has been changed.

## What the analysis establishes

K01 is parked at 0.30 turn. K02 shows outer pads at 101.6. K03 is a single common finger. CAD coordinates are in mm. Both 100-solid assemblies and the single finger passed CadQuery and FreeCAD readback. Sampled diameters use vertices and a tessellation with 0.012 linear and 0.06 angular settings. Fourteen slide poses passed the relative motion screen, omitting the two threadless nut/screw interfaces and separately logging four modeled screw OD versus tap drill overlaps per pose. The test excludes unchanged fixed joints, flexible effects, hardware motion inside threads, float, real tooth contact and the machine.

The 48 and 33 mm cylinders are pitch volumes. A separate Ø50 / Ø35 outside-diameter check found no new contact against the tested neighboring solids. It excludes the mating gear and intended mounting interface. Confirm backlash, tooth loading and clearance with the supplier's true rotating parts. The proposed 6.2 face invalidates direct use of catalog 10 mm ratings. See supplier-request.md.

At the project's provisional 106 lbf normal per pad the two threads together require 0.300 N·m ideally. At 90% mesh efficiency, joint demand is 1.94 N·m for 25% screw efficiency or 1.08 N·m for 45%. Measure both directions, temperature, screw backdrive and power-loss behavior. At 10 lbf, 2 g equivalent including gravity and a sample factor of two, simple symmetric friction requires μ ≥ 0.189 per contact at that full load. This omits overturning, surface variation and transients. No working load is assigned. Start with captured, inexpensive coupons and direct force, slip and retention measurements. A self-locking assumption is insufficient.

Keep the gripper's provisional 6S system electrically separate from the two vise drives and their three exchangeable packs. The legacy battery space is approximately 71 × 57 × 38. Connector access, battery tolerance, certified protection, runtime, environment, charger, restraint and service method remain open. Do not plug in a vise pack or exchange a live gripper battery.

## Reproduction

Use Python 3.12 with requirements.txt. Download the linked STEP in raw form. From this folder run the following on a working copy. The loader checks the pinned Git object ID. It also exports a large intermediate display mesh one directory above this folder. The optional FreeCAD 1.0 script uses the system FreeCAD Python path.

```
python -B source/grip.py /path/to/Radio_gripper_revA2_assembly.step
python -B source/diameters.py /path/to/Radio_gripper_revA2_assembly.step
python source/loads.py
/usr/bin/python3 source/freecad_check.py
```
