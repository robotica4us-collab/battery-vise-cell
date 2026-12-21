# DX6 V2 · Integrated vise drive · Phase 2 · Rev B

**Design review only.** The stationary mounting gauge is the first physical check. Do not machine production pieces or operate a vise from this model. No clamp force, powered operation, battery safety, coolant resistance or unattended use has been qualified.

## Start here

1. Open **DX6-V2-Phase2-Review.pdf**. See page 3 for the two tight mounting areas, page 4 for the gauge, and page 5 for fillable measurement fields. Use the same units as each row.
2. Open **DX6-V2-Viewer.html** in a browser with JavaScript enabled. The mesh and renderer are embedded. Drag to rotate, tap to identify parts, use the buttons to isolate a piece, and select Cover off for the vise reference. The jaw slider displays only the last inch of nominal standard travel. Shift-drag pans on a desktop. Separation in the exploded view is illustrative.
3. Import **STEP/DX6-V2-Phase2-B.step** for the drive assembly. Import **reference/DX6-reference.step** at the same origin to show the truncated vise at full standard opening. H01, H02 and H03 are also separate STEP files in the assembly coordinate system. Do not superimpose the separate copies on the assembly for interference testing.
4. Read **DX6-V2-Engineering-Notes.md** for decisions, limits, previous supplier work and outstanding actions. The Rev B section takes precedence over the Phase 1 dimensions.

The model origin is on the vise screw axis at the vise front. X increases toward the operator’s left when facing the vise, Y toward the door and Z up. Geometry is in millimeters. All tolerances, hole positions, screw lengths, thread fits, heat treatment and finishing are provisional.

## Inert gauge only

**fit-gauge/DX6-Fit-Gauge-mm.stl** is the optional 204 × 88 × 39.5 mm mounting-side print. Import at 100% in mm with the broad flat face down. Verify the print is flat, the Ø23 sight hole is clear and the two Ø6 vertical windows are 176 mm apart. The mounting gauge is a separate check tool. It does not ship as a part of the drive. **fit-gauge/DX6-Fit-Gauge.step** retains the assembly origin, so replace H01 and hide the other drive parts before viewing it with the reference vise.

Use only on a safely isolated, stationary machine. Support the gauge by hand and locate it independently of the loose hole around the hex. Stop at any interference. Remove before any machine or jaw motion. Do not tighten, clamp, drive, or support work with it. Print accuracy cannot establish the submillimeter margins. Measure both ways, all four height screw contact locations across two vises, actual jaw travel and both machine envelopes independently.

## How to interpret this release

- H01, H02 and H03 are the three possible in-house machined pieces. Their complete chain of datums, tooling and inspection still requires review. The 50 drive solids include reference hardware and space allowances. The eight vise solids approximate only the immediate mounting area.
- The purchased 48:1 joint, fasteners and seals are simplified. The 160 × 80 × 42 mm green block reserves cartridge space. Two smaller blocks reserve motor connector space. The latch, positive retention, sealed battery contacts, cable details, vent, RF path, controls and indicator require later work.
- The full-load reaction path, fit of the adjuster feet, thread wear and pullout, strength of the 1.25 mm material beside the motor pilot, pin fits, bearing loads, seal interference and exposure to chips need validation. The projected front reach is 114.25 mm. The actual door gap and operating clearance are unknown.
- **checks/checks.csv** includes dimensional calculations and geometry screens. PASS means a modeled comparison succeeded or a reference quantity was computed. The discarded lip value describes a rejected configuration. REVIEW marks the base-edge allowance and the pilot web. No entry authorizes machining or use.
- **checks/axes.csv** lists 39 nominal approach positions, including separate mating features. The schedule omits tolerance classes and cannot drive CAM. **components.csv** lists each modeled solid. **parameters.json** is a generated snapshot. **gauge.json** records the stationary gauge results. **freecad-readback.txt** records the CAD application, filename, count, validity flag and volume in mm³.

## Regenerate the mechanical model

The recorded environment used Python 3.12, CadQuery 2.7.0 and cadquery-ocp 7.8.1.1.post1. The gauge uses Liberation Sans Bold for its recessed legend. Extract the package into a working copy. These commands overwrite generated CAD and numeric results in that copy.

```bash
python -m pip install -r requirements.txt
python dx6_phase2.py
python fit_gauge.py
```

Edit the Inputs class and related feature definitions in **dx6_phase2.py**. Some mating features, access probes and validation thresholds are fixed to the reviewed components. Review **interfaces.py** and **validate.py** for dependent changes. Regenerating CAD does not automatically update the static report, HTML, notes or FreeCAD readback. Treat these as a record of Rev B.

## Reference material

- [Original project, commit 7d21376](https://github.com/robotica4us-collab/battery-vise-cell/tree/7d21376c7bde6813bd79a73da0929d712b976de9) supplied the datum scheme, initial machine-side dimensions, joint layout and comparison quantities. The upstream MIT license is retained in **reference/UPSTREAM-LICENSE.txt**.
- [Kurt DX6 product page](https://www.kurtworkholding.com/product/kurt-dx6-crossover-vise/) and [manual](https://www.kurtworkholding.com/wp-content/uploads/2024/05/Kurt-DX6_Manual_2024-05-30.pdf). The actual castings and installed jaw plates control fit.
- See the linked DAMIAO drawing on page 1 of the report. Obtain the controlled supplier print for the selected motor revision before release.
