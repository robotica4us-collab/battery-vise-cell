# DX6 V2 • Phase 6 • Prototype sourcing and test package

Rev F · 21 December 2026. Read DX6-V2-Phase6-Review.pdf first. This package presents a proposal for one drive. The second drive is a budget comparison. The prior slide is preserved in the [Phase 5 archive](https://github.com/robotica4us-collab/battery-vise-cell/tree/ce64c7ef355c7a89950e42c929da9d36e3b434c8/v2/phase-5).

## Files to use

- DX6-V2-Engineering-Notes.md contains current decisions followed by the archived records. The Phase 6 text takes precedence where choices differ.
- DX6-V2-Phase6-Purchasing.html opens locally in a browser. Choose a scenario and enter unit quotes. Save a priced copy to keep entries. Supplier links use the internet. No order or data submission occurs. If a preview blocks scripts, use the PDF and records/parts.csv. Blank amounts need prices. Shared lab equipment is optional. The same switch has separate quantities for the jaw and the slide. One price edit changes both.
- records contains the unsent supplier questions, source links, parts and cost breakdown. The prices in parts.json are integer US cents. Quantities run in the order first sample, dry layout, one drive, two drives. Summaries exclude unpriced amounts. The two smallest scopes assume a shop test setup. All four scopes overlap.
- fit/F01-sensor-saddle-mm.stl is the only printable aid in this phase. Units are mm. Print one full size with its 24 × 56 mm face down. Overall height is 7.5 mm. Use a nonmetallic material. Check scale and the V before use. The fixture has no calibrated stops. Use independent metrology for each trial.
- cad contains the saddle, the populated sample, a local housing section, the paired probe layout and the proposed reserve volume. All are STEP files in mm. The fixture frame differs from the machine assembly frame. Nominal head and shoulder geometry uses a simplified thread and socket. The lead and sensing end colors are illustrative. The housing section and board volumes cannot define production parts.
- analysis contains calculated comparisons only. Record actual tests on a separate copy of page 6 of the PDF. No result in this archive represents tested hardware.

## First trial

1. Seat one actual screw head flat on the low shelf against the inside of the fence. Align its axis with the middle of the V. The screw points up. Lay the 4 mm probe in the V with its face toward the curved side of the head. Thread loose nonmetallic straps through the slot pairs. Avoid crushing the probe. The CAD gap is 0.45 mm.
2. Verify the actual gap at the nearest point with a nonmetallic gauge or optical comparator. Remove gauges before reading the sensor. Test both approach and withdrawal at measured offsets. The holder cannot set a 0.04 mm tolerance on its own. Use a micrometer stage if required. Start with the stand-alone fixture away from the machine. Use suitable current-limited instrumentation for the isolated sensor. Do not connect a pack, controller or machine.
3. Repeat with no head, varying height, the metal environment and contamination. The plastic saddle cannot characterize the installed magnetic field. A passing sample establishes only a reason to continue. Check worst-case production parts, independent attachment, anti-release and loss of signal before further design work.

## Reproduce the desk checks

Use a copy of the extracted package. The scripts overwrite only generated analysis and CAD outputs in the copy, plus temporary mesh descriptions in the parent directory for review rendering. Use a clean parent directory. The supplied STEP files were checked in CadQuery 2.7.0 and FreeCAD 1.0.0. The Python scripts require the pinned CadQuery dependencies. FreeCAD needs the system Python configured for its Part module. Node runs the budget checks and reserve model without network access.

```sh
python -B source/sample.py
python -B source/bank.py
node source/screen.js
node source/check_bill.js
/usr/bin/python3 source/freecad_check.py
```

Use sha256sum -c checksums.sha256 before regeneration to verify the original files. CAD kernels may write different identifiers on regeneration. The re-import check uses the greater of 0.001 mm³ or one part per million of solid volume to accommodate numerical integration. The housing section differed by 0.0107 mm³ out of 14,543 mm³. The numerical tolerance is unrelated to machining tolerance.

The inherited modeling and backup routines are retained under source and source/reference. The current entry points are sample.py, bank.py and screen.js. The analysis uses rigid bodies, static nominal placements and simplified electrical loading. It omits compliance, dynamic load, detailed conductors, board mounting, sealing, fault hardware and real thermal behavior. No firmware or machine-control program is included. Do not use these models as CAM input or as approval for powered release or unattended machining.
