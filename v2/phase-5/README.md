# DX6 V2 • Phase 5 • Captive slide

Rev E · 21 December 2026 · Unpowered design study for one DX6. The [Rev D electrical review](https://github.com/robotica4us-collab/battery-vise-cell/tree/7b2b76a9448b575bfc984faa4402a628a7909bbd/v2/phase-4) remains the power reference.

## Start here

1. Read **DX6-V2-Phase5-Review.pdf**. Page 5 covers the printable strip and page 6 has editable results fields.
2. Open **DX6-V2-Phase5-Viewer.html** locally in a browser with JavaScript enabled. Try Latch only, drag the motion control, then compare Missing stud with Stuck down. The viewer includes the mesh and has no machine or network connection. The motion control represents positions and does not model real time or coil duty.
3. Print **fit** at 1:1 in mm. See **fit/ASSEMBLY.md**. These gauges are for a desk demonstration only.
4. See **DX6-V2-Engineering-Notes.md** for the retained and superseded decisions. **records** contains candidates and the open test list. **analysis** contains calculated results and source checks.

## CAD and scope

The **cad** folder holds eight STEP files. All parts share one assembly origin in mm. Positive X opens the slide, positive Y points toward the door, and positive Z is up. The locked and open assemblies are mutually exclusive poses. The open STEP shows 25 mm lift with both pins retracted. The viewer can show up to 80 mm. Surfaces named SPACE or REF include unqualified envelopes. Never add the latch-only subassembly twice. H01E, P01E and L01 are the three shop changes under review. No machining drawings, toleranced interfaces or live controls are released.

The geometry samples the named positions. It cannot prove every position, load path, actual pin sequence or tolerance combination. In particular, a stuck return and a missing stud can create a false lock. The two extra independent head sensors, pilot sealing, wiring, service support, spring return, block guidance and qualified operator protection remain open. Electronics and fastener threads are simplified. Physical trials are pending.

## Recreate the checks

Use Python 3.12 with **requirements.txt** for the geometry. The JavaScript studies use Node 22. Run from the extracted directory. Preserve the original ZIP before regenerating files.

```sh
python source/export.py
python source/check.py
python source/strip.py
python source/solenoid_check.py
python source/margins.py
python source/evidence.py
node source/power.js
node source/check_viewer.js
```

The optional **source/freecad_check.py** uses a separate FreeCAD Python environment and may need the local FreeCAD path. **source/reference** holds the preceding model inputs. The viewer contains the saved Rev E mesh. Rebuilding STEP does not rewrite its embedded mesh. The viewer check exercises an in-memory canvas. No physical device compatibility test has been performed.

The actuator screen compares an approximate energized cylinder and tip to the surrounding solids, replacing the spring-blocker proxies for that calculation. The true manufactured interface is unresolved. The reserve comparison assumes a 2 s pulse at the start of transfer. The energy result alone cannot qualify force, transient load or safety. The 15-bit evidence review tests static logic assumptions and saves selected cases only. It is not controller firmware.

The assembly requires engineering review, independent machine protection and a demonstrated safe exchange. Workholding must be tested through loss of power for the intended dwell and longest job before attended cuts. No unattended operation is authorized.
