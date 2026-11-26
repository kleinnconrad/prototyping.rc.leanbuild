# CLAUDE.md – prototyping.rc.leanbuild

Conrad's engineering project: a unique 1:7 RC speedrun car, designed from scratch in code-CAD.
It is an engineering endeavour, not a cheap/fast build – favour clean engineering over shortcuts.
We are still in the design phase; the reality check (tolerances, FEA, test prints) comes later.

## Fixed decisions
- **Donor:** ARRMA Limitless V2 roller (diffs, spool, outdrives, CVDs, hexes, hinge pins, bearings, motor mount
  parts). Everything else is designed here. Part numbers: `docs/donor_parts.md`.
- **Manufacturing:** MJF PA12 (or SLS) for housings, carbon plate for plates/braces. 7075 CNC is too expensive
  but every part must stay 3-axis-CNC-able (shapes on the main axes, inside corners ≥ R3).
- **Shops:** Conrad only buys from tamico, berlinski, rcfox and monster hopups.
- **Architecture (v0.3, current): sandwich.** Carbon chassis plate at the bottom; diff housings, motor mount,
  centre-spool housing and the wishbone mounts are screwed onto it from below; a carbon top-brace system
  ties all their tops together; alu posts where a brace has to reach a part or the plate.
  - Front diff housing = one part carrying diff bearings, input-shaft bearings and BOTH hinge-pin pairs
    (upper + lower, pivot-ball suspension).
  - Bearings are top-loaded into U-slots; caps are clamped by the top brace. Upper hinge pins sit in open
    U-slots and are clamped by the brace as well.
  - Openness is a feature: the diff must stay visible (brace window, crossbeam window, wall windows).

## Design language (Conrad's feedback – please respect it)
- Technical, machined look: straight edges, R3 inside corners, edge breaks, triangulated (N-truss) windows,
  gussets/radii instead of sharp corners.
- Each part should look carved from ONE block – not pieces glued onto a plate.
- NOT brutalist solid blocks (v0.1), NOT organic/bionic (v0.2a), NOT one-piece chassis tubs (v0.2c).
  See `docs/design_log.md` and `docs/history/` for what was rejected and why.

## Code layout
- `cad/sdflib.py` – small signed-distance-field CAD kit (numpy + shapely + scikit-image + trimesh):
  `prof()` extrudes shapely 2D shapes on a main axis, `cyl/box/rcone/...` primitives, `D/U/I` booleans,
  `SU` smooth union for fillets, `MX/MY` mirroring, `mesh()` → watertight STL via marching cubes.
  Functional features (bores, slots, mating faces) are exact; meshes are concept quality.
- `cad/front_section_v03.py` – the current front section. All interfaces are named constants at the top
  (diff axis height, bearing sizes, pin positions, brace height, screw lists). Donor dimensions are
  PLACEHOLDERS until the Limitless parts are measured.
- `cad/plate_stl.py` – exact low-poly STLs for the 2D carbon parts (plate, brace).
- `cad/check_interference.py` – voxel overlap check of every part against the donor/ghost parts.
- `cad/render.py` – Blender (Cycles) renders.
- `archive/` – earlier explorations (v0.1 OpenSCAD, v0.2 variants). Do not continue them.

## Commands
```bash
pip install -r requirements.txt
python3 cad/front_section_v03.py 0.8 out          # quick build (~10 s); 0.35 = final quality
python3 cad/plate_stl.py out                       # exact plate + brace STLs
python3 cad/check_interference.py                  # must report 0 overlapping pairs
blender -b -P cad/render.py -- out renders/x.png hero 1500x1030 56   # views: hero nobrace exploded housing rear top
```
After a geometry change: rebuild, check every part is watertight with 1 body (stats.json), run the
interference check, and look at a render before calling it done.

## Coordinates
X left/right, Y forward (+Y = front), Z up. z = 0 is the underside of the chassis plate (4 mm),
origin = diff axis in X/Y. Diff axis z = 35, top brace underside z = 54.

## Next steps
1. Measure the Limitless V2 donor parts and replace the placeholders (bearing ODs/widths, diff inner span,
   ring/pinion mesh distance, hinge-pin Ø/length, arm inner widths, Safe-D cup length).
2. Centre section: spool housing + motor mount on the same plate and brace system; then the rear diff.
3. Real wishbones + hub carriers (pivot-ball), steering linkage (bellcranks on the posts, drag link).
4. PA12 details: heat-set inserts instead of tapped M3, wall thickness check, FEA of housing + brace.
