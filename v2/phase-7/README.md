# DX6 V2 • Phase 7 release study

Rev G, 21 December 2026. First read the illustrated PDF and use the fillable record on page 5. Open the standalone HTML viewer in a browser with JavaScript enabled. Select Pin section, then Pins down, 6.50 mm and Pins touch. The slider represents positions, not elapsed time. The time control below the model changes only the separate backup estimate. One stuck and Both down are static challenges. The crossbar view is a rejected concept. The engineering notes preserve the earlier decisions.

## Build the inert aid

See fit/START-HERE.md. Existing Rev E strip owners need only one H and two J prints. The other seven print files are unchanged. H and J must be held in place by hand. The test uses no powered actuators. The fixture, section, clearances and intended movements cannot establish a safe release, control design, fatigue life or machine installation.

The five STEP files are in mm. The two small gauges use print orientation. G1 shows both J spacers beneath the strip at 6.50 mm travel. G2 shows the same travel with J removed and both simulated pins touching the slide. G3 shows 11 mm travel, 15 mm lift and no gauges. All assembly coordinates use the original dry strip frame.

## Evidence

- analysis/bridge.csv separates receiver material conflicts from clashes with other bodies. Individual intersections are recorded separately. A simple sum of overlaps is not a union volume.
- analysis/overlap.csv gives projected areas over both heads and pins. The comparison uses a 1 mm slice of the slide and ideal cylindrical targets. The pin interference column imposes a fully extended stop at the indicated travel.
- analysis/registration.csv studies four hole sizes. No dimension in the file is approved for manufacture. motion_window.csv and corners.csv describe the assumed sensitivity limits, not measured distributions.
- analysis/faults.csv and dry_poses.csv record rigid combinations and fixture positions. The case with both pins trapped down is deliberate.
- analysis/reserve.csv and delay.csv use the Rev F assumed electrical load. Columns refer to added demand beyond the controller, probe and conversion overhead. Integrated current, temperature, controller behavior, brownout, attachment sensing and machine safety require independent validation.
- records/fault_review.csv contains physical challenges and provisional responses. All hardware results are pending. Sources appear in the notes and the PDF. [Phase 6 repository backup](https://github.com/robotica4us-collab/battery-vise-cell/tree/d281531a944834124c2e7e3957f3715dca725fbc/v2/phase-6) includes earlier sourcing and wiring concerns.

## Reproduce the checks

Use an extracted copy in a new empty parent directory. The geometry scripts write temporary mesh data to that parent and recreate files inside the copy. Run sequentially. Check the delivered hashes before regenerating geometry. CAD timestamps and tessellation can vary. CadQuery 2.7 and FreeCAD 1.0 were used. The FreeCAD check uses a system Python installation with its Part module. Node is required for the offline energy and viewer checks. No hardware interface or machine program is supplied.

```sh
sha256sum -c checksums.sha256
python -B source/bridge.py
python -B source/fixture.py
python -B source/land.py
python -B source/sections.py
/usr/bin/python3 source/freecad_check.py
node source/power.js
node source/check_viewer.js
```

The reference files support the current scripts. The viewer includes its own renderer and embedded mesh. Its automated checks exercise the render and input functions in a simulated 380 × 334 display. The browser layout and touch behavior have not been physically verified on a phone.
