# The scripts that draw it

Python 3 with numpy and scipy, plus gcc and g++ for four small C files. There is no CAD program behind this. `brep.py`, `solidkit.py`, `meshkit.py` and the C files are a small solid modeler written for the project, and `stepwrite.py` writes real STEP solids from it.

```
pip install -r requirements.txt
sh build_libs.sh
python3 make_step.py            writes ../step
python3 parts/make_parts.py     writes the parts list, and the parts page in ../web
python3 make_web.py             writes the solids for the other 3D views
python3 cellsim.py              runs the G-code from nine starting points, and with parts that slipped
```

The comments and names are terse. The code was written fast, for one machine.

## Drawing

| File | What it draws |
|---|---|
| `vise.py` | the Kurt DX6, simplified, and helper shapes. Change `SCREW_H` here if your vise screw sits at another height |
| `drive_b.py`, `wires_b.py`, `sensor_b.py` | the vise drive, its wires, the jaws with the clamp sensor |
| `print_b.py` | the vise drive drawn again for a 10 in FDM printer. Runs after the three above |
| `gripper.py` | the gripper and its tool holder |
| `cell.py` | trays, caps, flip shoe, and where everything stands on the table. The blank size is here, and the place and size of a tool setter on the table |
| `model2.py` | puts one drive or one gripper together |

Units are mm. The vise drive's origin is the axis of the vise screw at the front end of the vise, with Y pointing at you and Z up.

## Checking

| File | What it checks |
|---|---|
| `check_drive.py drive` or `gripper` | every pair of parts that come near each other, cut against each other |
| `check_print.py` | the same for the printed vise drive, and for every part what hangs in the air on the printer and which walls are thin |
| `check_travel.py` | the gripper's jaws over their whole travel |
| `check_fixtures.py` | trays, flip station, vises, drives, tool setter and table, and whether the left tray gets past the tool setter |
| `haas.py`, `cellsim.py` | a strict stand-in for the Haas control, and the table it works on. Stops on any code it doesn't know |
| `check_clearance.py` | the room round the gripper and the part it carries, every few millimeters along the whole program. Takes 10 minutes or more, and a lot of memory |
| `parts/check.py` | every note on the parts page points at real faces, and every stock size is big enough |
| `parts/features.py`, `reach.py`, `sides.py` | inside corners with their reach, what an end mill can't get to, how few sides a part can be cut from |

`bool: gave up` from `check_drive.py gripper` is expected. Those pairs touch over a large area, so it samples points instead and prints the result.

## Writing

| File | What it writes |
|---|---|
| `make_step.py` | `../step` |
| `make_print_drive.py` | the printed vise drive, `../print/8_vise_drive_for_a_10_inch_printer` and `../step/vise_drive_print` |
| `fit_gauge.py` | `../step/fit_gauge`, a print of the drive's mounting side to try on the vise |
| `make_web.py` | `joint.json`, `gripper.json` and `cell.json` in `../web` |
| `make_run.py` | `run.json`, the recorded run the page plays back |
| `make_no_macros.py` | `../gcode/no_macros`, from the macro version |
| `make_plan.py` | the plan of the table in the manual and on the page |
| `parts/make_parts.py` | the parts page, `docs/parts-and-stock.md` and `step/PARTS_AND_STOCK.txt`, from `parts/notes.py` and the STEP files |
