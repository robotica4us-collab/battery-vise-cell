# DX6 V2 • Phase 4 • Power and recovery

21 December 2026 · Rev D · Engineering proposal for one vise. The [Rev C cartridge](https://github.com/robotica4us-collab/battery-vise-cell/tree/18079bc33e62a8a74dbec1d45fbd5fc1706f2297/v2/phase-3) supplies the reference geometry. No manufacturing or operating release.

## Review order

1. Open **DX6-V2-Phase4-Review.pdf**. Page 2 shows the functional power paths. Page 4 shows where the pilot interferes. Page 6 is a fillable record.
2. Save **DX6-V2-Phase4-Bench.html** locally, then open in a JavaScript-enabled browser. No network, machine connection or live input is used. Compare the demo board to the 60 F pair. Try 300 mA, then rehearse a missing proof or a 60-second timeout. Resetting the example starts a new fictional trial. The model assumes an initially secured stationary drive. An actual cold boot requires inhibited recovery.
3. Use **DX6-V2-Engineering-Notes.md** for decisions, assumptions, upstream code review and open items. Rev D takes precedence on the power architecture. Preserve the earlier mechanical issues.
4. In **records**, the four listed lines in the bench budget are shared evaluation components. The pricing excludes all unpriced interfaces. Every physical test is open. Use a separate record per setup. The 500-row log is blank.
5. **analysis** contains computed results. The sequence tests challenge each listed guard condition, incorrect transitions, resets, stale requests, timing boundaries and duplicate completion. The tests validate example behavior only. The sequence samples transitions and assumes all unchallenged evidence is good. It cannot validate mechanical enforcement, continuous supervision, firmware timing or fault coverage.

## CAD references

All dimensions use millimeters. The origin is the vise screw axis at the front face. X runs across the vise, Y toward the door and Z upward.

- **cad/DX6-Logic-Fit-D.step** contains 62 fixed reference bodies and six electronic sizes or volume reservations. The moving cartridge is intentionally hidden.
- **cad/Electronics-envelopes-only.step** contains the same six objects in place. Use this file with the original Rev C assembly to view cartridge clearance. Avoid adding them twice.
- **cad/Pilot-study-overlap-only.step** intentionally overlaps H01C and P01 when imported at the common origin. This geometric test volume is neither a production cut nor a connector drawing. It is excluded from the 525 electronics checks. See **analysis/pilot_study.json**.
- The [Rev C archive](https://github.com/robotica4us-collab/battery-vise-cell/tree/18079bc33e62a8a74dbec1d45fbd5fc1706f2297/v2/phase-3) contains the full mechanical design and previous lift tests. The release bar, sealed connector, termination and installed control boards have yet to be designed. No CAD is approved for toolpath generation.

## Reproduce the calculations

Use the commands below from the extracted package directory. The supplied HTML already includes its own copy of the JavaScript model. A change to the separate model file does not update the HTML automatically.

```sh
node source/test.js
node source/check_page.js
python source/check_energy.py
```

Node 22 and Python 3.12 were used. The page check runs a document fixture in Node and exercises the controls. Actual phone and desktop rendering remains unverified. The Python integral is a separate check of the same physical assumptions and rounded outputs.

For the geometry only, use the pinned CadQuery environment in **requirements.txt**, then run `python source/packaging_check.py`. The optional **source/freecad_check.py** checks STEP imports in a separate FreeCAD Python environment. The Python library path may vary. These scripts regenerate analysis or geometry on disk. Keep the original ZIP before changing files.

## Boundaries

A supervised exchange requires proven retained workholding, machine stop, isolation of both contact halves and a mechanical restraint. The controller backup cannot hold a vise or protect an active cut. Electrical thresholds, fault response, guard design, component limits, machine integration and energy control require independent validation. Use only inert samples until appropriate engineering reviews and test safeguards are in place.
