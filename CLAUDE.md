# CLAUDE.md – prototyping.rc.leanbuild

Conrad's engineering project: a 1:7 on-road RC speedrun car, designed from scratch in code-CAD.

## Brief
- **Donor:** ARRMA Limitless V2 roller – diffs, centre spool, centre driveshafts, CVD driveshafts, cup joints,
  shocks, hex hubs. Part numbers: `docs/donor_parts.md`.
- Screws and other generic parts are bought (Conrad's shops: tamico, berlinski, rcfox, monster hopups).
  Everything else is designed here.
- **Design goal:** simplicity, clarity, as few modules and screws as possible.
- **Manufacturing:** plates in carbon; 3D parts in MJF PA12 or metal 3D print.

## Scope: one part at a time
Conrad wants to go step by step. Current step: **the front bulkhead, its wishbones and the steering knuckles**. Do not design the rest
of the car until asked.

## Front bulkhead – Conrad's requirements
- Rectangular shape throughout: rectangular diff housing, rectangular ears, rectangular openings.
- The diff housing is closed by a carbon top brace with an opening that shows the diff from above.
- Rectangular ears on the housing carry the upper and lower wishbone hinge pins. Each ear has a stabilising
  rectangle at its foot (no sharp inside corner at the root).
- Shocks sit on the FRONT FACE of the housing, on ball heads. Upper end: the upper hinge pin is prolonged and has a
  thread, a ball head is screwed onto it. Lower end: a ball head screw in the lower wishbone (no pin). No shock tower.
- Housing walls thick enough for M3 screws; the housing is fixed with M3 countersunk screws from below the chassis plate.
- Hinge pins are 4 mm and must be secured (current solution: head at the rear, M3 thread with shoulder at the front).
- Wishbones follow the same design idea: rectangular and triangular shapes. Their dimensions are estimated from
  the ARRMA Limitless arms, track width and wheel size (derivation in `scripts/params.py` and the README).
- Diff dimensions: the Carten T410R diff measured in Conrad's repo `kleinnconrad/prototyping.rc.speedrun`
  (`cad/speedrun_parts/bulkhead/bulkhead_lower_parameters.json`), scaled by 1.25 (`DIFF_SCALE` in `scripts/params.py`).
- CVD driveshafts are 3 mm in diameter.
- Steering knuckle like the ARRMA pivot ball upright (Conrad's reference photo): a tall plate with the axle in the
  middle and a socket at each end; the pivot balls are screwed horizontally into the wishbone tips and held in the
  sockets by retainer caps. Built from rectangles and triangles.
- The knuckle must allow sufficient steering angle: 30 deg both ways (`STEER_LOCK`), also with the shocks fully
  compressed (`TRAVEL_BUMP`) and fully extended (`TRAVEL_DROOP`). The build checks all of these.
  Do not close the stud grooves of the sockets or widen the inboard face of the plate without re-checking.
- Every sharp edge gets a chamfer, every sharp (inside) corner gets a stabilising triangle. Build parts from
  chamfered blocks (`chbox`) and add `tri_prism` gussets (`scripts/cqkit.py`); the build prints the sharp edges left.
- Top brace and chassis plate in carbon, everything else MJF PA12.

## Repository layout
- `cad/` – CAD files only: `cad/front_bulkhead/step/` (STEP per part + assembly), `cad/front_bulkhead/dxf/`
  (carbon cutting outlines), `cad/front_bulkhead/parts.json` (part list, masses, check results).
- `scripts/` – all Python code (below). `renders/` – images. `docs/` – donor part list.

## Code (`scripts/`)
- `scripts/params.py` – every dimension, with its source. ARRMA values are placeholders until the roller is measured.
- `scripts/bulkhead.py` – diff housing, bearing cap, top brace, chassis plate section (CadQuery, exact solids).
- `scripts/wishbones.py` – lower and upper wishbone. `scripts/knuckle.py` – steering knuckle and retainer cap.
- `scripts/context.py` – diff, driveshafts, axles, pivot balls, pins, bolts, shocks, wheels. Context only.
- `scripts/cqkit.py` – small CadQuery helpers. `scripts/build.py` – export + checks. `scripts/render.py` – Cycles renders (bpy).
- Coordinates: X right, Y forward, Z up. Origin = diff centre in X/Y, z = 0 = underside of the chassis plate.

```bash
pip install -r requirements.txt
python3 scripts/build.py out                                        # ~5 min; must end with ALL CHECKS PASSED (incl. steering lock)
python3 scripts/render.py out/stl out/hero.png hero 1600x1070 56    # views: hero rear top front wheels knuckle detail exploded
```
After a geometry change: rebuild, check the output, look at a render, then copy STEP/DXF to
`cad/front_bulkhead/` and renders to `renders/front_bulkhead/`.

## History
Two earlier attempts were rejected and removed: the front-section designs v0.1–v0.3, and a whole-car concept.
Do not revive them.
