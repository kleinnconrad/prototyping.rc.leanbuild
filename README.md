# prototyping.rc.leanbuild

A 1:7 on-road RC speedrun car, designed from scratch in code-CAD on top of an ARRMA Limitless V2 roller
(diffs, centre spool, driveshafts, cup joints, shocks, hex hubs). We start with one part: **the front bulkhead**.

![front bulkhead](renders/front_bulkhead/1_assembly.png)

## Front bulkhead – first sketch

| | |
|---|---|
| ![](renders/front_bulkhead/2_bulkhead_only.png) | ![](renders/front_bulkhead/3_exploded.png) |
| ![](renders/front_bulkhead/4_top.png) | ![](renders/front_bulkhead/5_rear.png) |

Beige wishbones, shocks, pins, driveshafts and the diff are context only – the wishbones are placeholders.

**How it works**
- **Diff housing** (MJF PA12): a rectangular frame, open at the top and at the bottom. The carbon chassis plate
  closes it below, the carbon **top brace** closes it above. The brace has a rectangular opening over the diff.
- **Diff bearings** sit in the side walls. The upper half of each seat is a rectangular **bearing cap** that drops
  into a rectangular notch and is clamped by the top brace. Brace off → caps out → diff lifts out.
- **Four M4 through-bolts**, one on each side of each diff bearing, clamp chassis plate, housing, caps and brace.
  These are the only screws of the bulkhead; nothing is threaded into the printed parts.
- **Ears:** the front and rear walls continue sideways as four rectangular ears. Each ear carries the lower and the
  upper hinge pin. A stabilising rectangle (8 × 8 mm, full height) fills the corner at the foot of every ear.
  The top brace has a tab over every ear.
- **Shocks:** no shock tower. The upper eye sits on the upper hinge pin, between the wishbone bosses; the lower eye
  sits on a cross pin through the lower wishbone.
- **Pinion:** a rectangular block on the rear wall holds both pinion bearings (inner one from inside, outer one
  from outside, shoulder in between).

**Parts** (`models/front_bulkhead/`)

| file | part | material | size | mass |
|---|---|---|---|---|
| step/diff_housing.step | diff housing with ears and pinion block | MJF PA12 | 122 × 108 × 81 | 232 g |
| step/bearing_cap.step (×2) | bearing cap, same part left and right | MJF PA12 | 10 × 44 × 47 | 17 g |
| step/top_brace.step, dxf/top_brace.dxf | top brace | 3 mm carbon | 122 × 88 | 23 g |
| step/chassis_plate.step | chassis plate, front section only (outline is a placeholder) | 4 mm carbon | – | – |

**What you should know about this sketch**
- **The shock is not exactly in the middle of the wishbones.** The driveshaft runs through the middle, at shock
  height. The shock therefore sits 17.5 mm in front of it, still between the wishbone legs, on the same two pins.
  To make room for both, the ears are 76 mm apart (60 mm between the wishbone bosses).
- **The shock length sets the height of the bulkhead.** The Limitless shock is 87 mm long (ARA330628); I assumed
  78 mm at ride height. With the lower pin just above the chassis plate, the upper hinge pin lands 78 mm above the
  plate underside, so the housing is 81 mm tall. The top of the ring gear sits about 18 mm below the brace. A shorter shock or a
  lower-arm cross pin further out would lower everything.
- **The upper wishbone sits high** (64 mm above the lower one). The upright has to be tall, with the upper ball
  joint inboard of the wheel.
- **The housing is heavy** (232 g) because all walls are solid. Rectangular pockets in the walls are the obvious next step.
- **All ARRMA dimensions are placeholders** until the roller is measured (bearing sizes, diff width, ring gear,
  pinion bearing positions, cup sizes, shock length at ride height).
- Not designed yet: wishbones, uprights, steering, pin retention, how the plate continues.

Checks run by the build: every part is one valid solid; no overlap between the bulkhead and the diff, pinion,
driveshafts, pins, placeholder wishbones or shocks.

## Working on it
```bash
pip install -r requirements.txt
python3 cad/build.py out                                        # STEP, DXF, STL + checks
python3 cad/render.py out/stl out/hero.png hero 1600x1070 56    # views: hero rear top front bulkhead exploded
```
All dimensions are in `cad/params.py`. See [CLAUDE.md](CLAUDE.md) and [docs/donor_parts.md](docs/donor_parts.md).
