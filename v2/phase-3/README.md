# DX6 V2 · Phase 3 · Rev C · 21 December 2026

**First use is an isolated desk mock-up.** Do not energize this assembly, hold work, cut production parts from these models, or use the prints in a moving machine. There are no approved load ratings, control circuits or coolant ratings for this assembly.

## Read and inspect

1. Start with DX6-V2-Phase3-Review.pdf. Page 4 contains a fillable bench record. Review the current section of DX6-V2-Engineering-Notes.md before the historical sections.
2. Open DX6-V2-Phase3-Viewer.html in a browser after extracting the archive. It runs offline. Drag to rotate and tap a part for identification. Select Lift out and move the lift slider. Select Fixed dock to see the two pins and cam seats. Select Inside pack to show the module and reserved electronics space. The viewer is a mesh for inspection. Use the STEP geometry for measurement.
3. STEP/DX6-V2-Phase3-C.step contains the complete assembly, with 85 solids including all proxy hardware. Fixed-drive.step and Removable-cartridge.step are separate subsets in the same frame. Pick the complete model or the two subsets. Add DX6-vise-reference.step to show the reference mounting region. H01C and H02C supersede H01 and H02 only for this study. H03 is unchanged.
4. sourcing.csv distinguishes catalog candidates from items to specify. The prototype column assumes one vise and two interchangeable cartridges. The pair column assumes two vises, three cartridges and one shared charger. These are incremental Phase 3 quantities. The system is not ready to order.

## Inert desk prints

All STLs in fit are in millimeters, with the intended flat side on Z = 0. Use 100% scale. Confirm bed size including brims, support needs, material shrinkage and the measured output.

| File | Size, mm | Use |
|---|---|---|
| Desk-dock-mm.stl | 204 × 112.75 × 21 | Desk fixture with integral guide replicas. No electrical or lock hardware |
| Trial-shell-mm.stl | 203.4 × 109 × 38.5 | Check the grip, guide opening, slot and module clearances |
| Module-block-mm.stl | 148 × 67 × 30 | Inert module substitute. Center by measurement. Temporary nonconductive spacers can simulate the 1.5 mm floor allowance |
| Trial-lid-mm.stl | 165 × 105 × 3 | Lay on top for fit only. The 0.5 mm compressed seal gap requires a separate shim |

Support the shell throughout the test. Check orientation and measure fit before sliding it down. Never force it. Mark the guides that touch. Check the grip with the gloves used at the machine. Do not lift an unsecured lid or block. The printed guide features do not retain the pack. Printed fits do not establish actual cam accuracy, force, ingress protection or electrical sequencing.

## Geometry and limitations

The origin is at the vise front on the screw axis. Positive X is left when facing the vise, Y points toward the door, and Z is up. The mating deck is Z = 44 mm. The case dimensions exclude the downward clamp spindles and the fixed guide pins. Measured machine limits are unknown. The case height on the base is 122.7792 mm. Height after the illustrative 80 mm lift is 202.7792 mm. Add room to grip the unit. Check the complete table, tool and recovery envelopes separately on each machine.

The green block is reserved space. The red shapes split a mated connector envelope at the deck. The actual connector noses, power timing, terminal geometry, lead strain relief, internal moisture barriers, safety catch, lock sensing, anti-drop protection, cable routing, BMS variation, insulation and logic hold-up are unresolved. The copper-colored knobs and cam seats approximate catalog hardware. Internal cam geometry and locking are excluded. The two fasteners must be interlocked and the installed cartridge must be supported against credible faults. The contact must never hold the case in place.

The nominal interface geometry uses the measured frame of the model, including provisional thread cores, fastener heads, cylindrical pilot shapes, simplified glands and a compressed seal allowance. Release requires supplier drawings, tool access and stock verification, actual fits including gasket and fastener tolerances, proof loads, measured dynamic accelerations, chip and coolant trials, electrical isolation and fault testing. No machining tolerances, fastener torques or safety factors are assigned.

## Files and verification

- checks/results.csv lists geometric tests. REVIEW indicates a dimension or assumption to validate. A positive collision in the centered reversed trial is the desired result. The eight lift positions are samples along an ideal vertical path with locks released. They do not prove tilted insertion or connector timing.
- checks/booleans.csv lists candidate solids whose bounding boxes required actual intersection checks. checks/model.csv lists each solid and group. checks/datums.csv gives nominal interface axes. checks/freecad.txt records the independent STEP application, count, validity and volume in mm³.
- checks/first-layout.json and checks/retention.json compare an idealized rear-edge pivot before and after moving the locks and support. A net upward acceleration equivalent to 3g is an example only. Actual dynamics, gasket force and safety margin have not been established. Do not use those numbers for release.
- checks/print.json gives print sizes and edge consistency. The bench script removes any triangles collapsed by binary STL rounding before verifying edge pairing.
- The [Rev B project archive](https://github.com/robotica4us-collab/battery-vise-cell/tree/c810510785d49882028a2980392653fd4d6539aa/v2/phase-2) preserves the original V2 study. The [baseline project](https://github.com/robotica4us-collab/battery-vise-cell/tree/7d21376c7bde6813bd79a73da0929d712b976de9) supplied mounting datums, initial dimensions and the drive concept. See UPSTREAM-LICENSE.txt.

## Regenerate in an extracted working copy

The checked environment used Python 3.12 with the versions in requirements.txt. The first command after installation rebuilds the nine STEP files and the geometric test tables. The next rebuilds the inert prints and retention screen. Both overwrite generated files only in the working copy.

```bash
python -m pip install -r requirements.txt
python source/test_fit.py
python source/bench.py
```

Modify source/cartridge.py for the new design. source/revb.py provides the earlier geometry functions and datum set. Review any dependent, fixed dimensions and tests after editing. The PDF, viewer, notes, preliminary comparison and FreeCAD readback remain snapshots of the reviewed revision.
