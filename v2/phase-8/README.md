# DX6 V2 • Phase 8 • Interchangeable stop study

Start with DX6-V2-Phase8-Review.pdf. Page 5 is a fillable bench sheet. The first section in DX6-V2-Engineering-Notes.md supersedes the earlier dimensions. Open DX6-V2-Phase8-Viewer.html in a browser with JavaScript enabled. It works offline. Choose Section, Pin return, Installed, Service L or Service R. The spring calculator changes the force comparison only.

This is a dimensional and force study for one dry sample. There are no machine programs, production drawings, approved interlocks or supplier quotations. No lock has been built or proven. Never use the models as toolpaths or put the prints on a machine. No physical trial results have been entered.

## Files and scope

- **cad/** contains 18 STEP files in mm. H-Installed-pair is the matching H01H, L01H, two shoulder screws and both cartridges. K01 through K04 are individual parts in the module frame. Lock-high, Lock-touch and Lock-down use a solid annulus for the spring. The seal and retaining ring are fit envelopes. The plunger, internal nose and attachment are assumptions. The heat path, coating, bond, cross-pin fit, moving-tip protection, cabling and safety provision are unresolved.
- **fit/** contains the nine inert STL designs and assembly instructions. Replace A and C and both F pins if upgrading Rev G. Verify measured tip height because the 0.15 mm change is small for printing. Use the hand fixture only for geometry. The five loose fixture STEP files are in print orientation. H1 to H3 show the assembled dry strip at different positions.
- **records/** lists buying candidates, custom pieces and unresolved functions. It excludes the rest of the cell and trial tools. Do not sum U allowances as discrete parts. The proposed six-way instrument lead needs detailed electrical design. The optical pair is a test option. Its maker's data are at https://www.vishay.com/docs/80362/vcnt2020.pdf . The test register and force sheet await measurements.
- **analysis/** contains nominal CAD checks, clearance sweeps, load cases and backup estimates. Positive volumes in service.csv are intentional obstruction challenges. Only the clear tests should read zero. The left position is negative X. The separate access tests start with an absent pack, raised followers and the slide at +11 mm. The larger assembly only exists in the checks. The exported installed pair omits the drivetrain for visibility. Neither swept envelopes nor nominal clearance prove strength.
- **source/** includes the geometry, checks and viewer generator. The earlier component geometry is preserved under reference. Run the scripts below in order from an extracted copy. They create intermediate meshes in the parent directory and may replace generated files. Use an empty parent and retain the original archive. Re-exported STEP metadata can differ. The review PDF and written notes are standalone.

## Reproduce on the tested setup

Use Python 3.12 with requirements.txt, Node 24 and optionally FreeCAD 1.0. The independent checker uses Debian's FreeCAD Python path. Adjust the import path for other installations. Avoid Python optimization flags that disable assertions.

```sh
python -B source/export.py
python -B source/evalfit.py
python -B source/access.py
python -B source/force.py
node source/energy.js
python -B source/scenes.py
python source/viewer.py
node source/check_viewer.js
/usr/bin/python3 source/freecad_check.py
```

The viewer test uses the embedded mesh with an in-memory canvas. The geometry, calculations and physical test needs are described separately in the notes. The prior archive is [Phase 7](https://github.com/robotica4us-collab/battery-vise-cell/tree/a6989fea48ef547488ecd3501863083bb7b02ad5/v2/phase-7). Units are mm, N and s unless indicated otherwise.
