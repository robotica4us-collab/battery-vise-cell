# DX6 V2 engineering review · 21 December 2026

Open **DX6-V2-Design-Review.pdf** first. Page 7 is a fillable survey sheet. Use **DX6-V2-Budget.html** locally to enter prices. The budget has an explicit save function. Its default scope includes two vise drives, three vise packs, one gripper and one gripper pack. The CSV alternative is phase-12/records/cost-register.csv. **DX6-V2-Engineering-Notes.md** contains the cumulative record of Phases 1–12. Newer revisions govern. This package contains the active Phases 9–12, the current hand fixture, selected carryover evidence forms, the pinned original gripper input and the cumulative notes. Earlier work is preserved on the [project branch](https://github.com/robotica4us-collab/battery-vise-cell/tree/v2-hot-swap/v2).

## File map relative to the root of the extracted package

| Review goal | First file | Limit |
|---|---|---|
| Decide what can be tried | phase-12/README.md | Engineering study only |
| Check dry assembly | phase-12/fixture/START-HERE.md | One supported inert strip, no machine use |
| View complete drive | phase-10/cad/J00-installed-study.step | One of two identical studies, simplified internals |
| View gripper | phase-11/cad/K01-parked.step and K02-four-inch.step | Pitch volumes, no certified tool envelope |
| Quote shop blanks | phase-12/records/stock.csv | Sizes include total nominal excess only, add grip and kerf |
| Check actuator sourcing | phase-9/README.md and supplier-curve.csv | Rejected reference actuator, no released replacement |
| Obtain matched gear set | phase-11/supplier-request.md | Unsent draft, no in-house gear work |
| Plan validation | phase-12/prove-out.md and records/gates.csv | All physical tests pending |
| Review stress model | phase-12/records/reserve-limits.csv | Effective capacitance, no vendor power design |
| Record trials | phase-12/records/exchanges.csv | 504 blank records, 84 per combination |

Lock01–04 in phase-12/cad/detail correspond to K01–04 of the Phase 8 lock, unrelated to the gripper's K file names. Their geometry is extracted in place from the left cartridge. H02C, H03 and P02 are the retained cover, hub and lid. J00 includes the complete packaging comparison. The standalone gripper detail files are in their outer four-inch position except the separate finger profile. All STEP studies use mm and simplified joints. Do not generate production toolpaths from them. The original Rev A2 reference is supplied only as a reproducible input.

## Recheck the digital evidence

Use copies outside this directory before entering or regenerating any evidence. The desktop scripts do not issue equipment commands. Python 3.12 with CadQuery 2.7.0 and the pinned Open CASCADE version in phase-10/requirements.txt was used. See each phase README for additional steps. After extraction, from the package root the following commands recheck the study. The geometry scripts may create large intermediate meshes and replace analysis tables in that working copy.

```
python -B phase-9/screen.py
python -B phase-10/source/installed.py
python -B phase-10/source/exchange.py
python -B phase-10/source/reserve.py
python -B phase-11/source/grip.py phase-12/reference/Radio_gripper_revA2_assembly.step
python -B phase-11/source/diameters.py phase-12/reference/Radio_gripper_revA2_assembly.step
python -B phase-11/source/loads.py
python -B phase-12/source/reserve_limits.py
python -B phase-12/source/fixture.py
python -B phase-12/source/stock.py
python -B phase-12/source/forms.py new-blank-forms
node phase-12/source/test_budget.js
python -B phase-12/source/audit.py
```

The optional verify_freecad.py check uses a local FreeCAD 1.0 system Python installation. The Node test uses a simulated page to check the budget calculations and data handling. Full browser rendering was not tested. The forms generator creates new files exclusively. The included blank test_register and force_and_position_blank are carried forward separately from Phase 8. To verify the original download, run the following from the extracted root before editing or regenerating any files.

```
sha256sum -c checksums.sha256
```

The repository's MIT license for the upstream design is preserved beside the adapted models. The manufacturer links in the notes and price register identify references for review. No availability reservation, machine validation or hardware purchase is implied.
